"""Check the transporter call, original NASM span and ordered loader records."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_epb
from c_restoration import instruction_count, registrations
from link_omf import INPUTS
from restoration_coverage import assemble_audit, retained_counts


class TransportTests(unittest.TestCase):
    def test_transporter_and_gate_call(self):
        # Unsplit assembly and the loader record list at its original address.
        hashes = {
            'retail-1.0': (
                'bb1309fb6a8371197804499cb943c9a4edcae220c3aafe349a8e590f7dedccb4',
                '9bbcad80c3b80191f3292464f56f6c405e6e30a706993d784b62c0253e8295a9'),
            'update': (
                'e744f6c44ab0032de01fed698edaf6741d213bb5d7439b33dcab5840bc48ab92',
                'dea5a3666a106223b7155f233a308c9df03bbe0c8c23bf4f2dbef8830e7bac0f'),
        }
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        versions = json.loads((INPUTS / 'versions.json').read_bytes())
        row, = [r for r in registrations() if r['source'] == 'game/transprt']
        self.assertEqual(set(row['targets']), set(hashes))
        source = 'game_world_sprite_dispatch'
        for target, (digest, sites_digest) in hashes.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                code, tail = [s for s in layout[target] if s['source'] == source]
                start = code['address']
                self.assertEqual((code['size'], tail['size'], tail['address']), (3919, 1, start + 3919))
                self.assertEqual((len(code['relocations']), tail['relocations']), (216, []))
                restored = dict(code['bindings'])
                del restored['PART']
                full = build_epb.assemble(nasm, scratch, source, restored)
                self.assertEqual(sha256(full).hexdigest(), digest)
                sites = json.dumps([start, 3920, code['relocations']], separators=(',', ':'))
                self.assertEqual(sha256(sites.encode('ascii')).hexdigest(), sites_digest)
                chunks = [build_epb.assemble(nasm, scratch, source, s['bindings'])
                          for s in (code, tail)]
                self.assertEqual([len(data) for data in chunks], [3919, 1])
                self.assertEqual(b''.join(chunks), full)
                self.assertEqual(assemble_audit(nasm, scratch, source, code['bindings']),
                                 {'assembly': 3919})
                self.assertEqual(assemble_audit(nasm, scratch, source, tail['bindings']),
                                 {'data_or_padding': 1})

                place = row['targets'][target]
                self.assertEqual((place['source'], place['address']), (source, start))
                obj, offset = place['bindings']['movetransports_']
                self.assertEqual((obj, offset), (1, start - versions[target]['objects'][0][1]))
                caller, = [s for s in layout[target] if s['source'] == 'game_menu_flow'
                           and s['bindings']['PART'] == 1]
                tick = build_epb.assemble(nasm, scratch, caller['source'], caller['bindings'])
                op, displacement = struct.unpack_from('<Bi', tick, 0x244a)
                self.assertEqual((op, caller['address'] + 0x244f + displacement), (0xe8, start))

                spans = place['inline_assembly']['ranges']
                self.assertEqual([r['offset'] for r in spans], [0x36b, 0x8d0, 0x96a])
                for span in spans:
                    at = span['offset']
                    self.assertEqual(full[at:at + 6], bytes.fromhex(span['bytes']))
                kept = retained_counts(place, {'authored_inline_assembly': 18})
                self.assertEqual(kept, {'src/game/actabs.h:klabs': 18})
                self.assertEqual(instruction_count(place, len(chunks[0])) - sum(kept.values()), 3901)


if __name__ == '__main__':
    unittest.main()
