"""Protect both original NASM spans and the ACTORS.C boundary between them."""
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


class CombatTests(unittest.TestCase):
    def test_original_spans_and_loader_records(self):
        # Pre-split setup, helper code and ordered LE records for both spans.
        hashes = {
            'retail-1.0': (
                'c48af6f3071933671d6c12c24ca387fb0f4b4cb159f550955164f467eda40855',
                '28e99d375d77f10676a3ddcd907b8f905eb31ee9f36621b67c1c8ff433bdb344',
                '072816d39f1015a2145edbf743a766da1f42fe2c3ae34cdec749b1443accdf66'),
            'update': (
                'ec4ee9c72ea636aed901eb8a866b8a2b66fcde902584950158a9af0ed04170e1',
                '565983344d276865e506bbce1db6fa2cdd28803b6f19c04d64c96b26acd9b70c',
                '500a8c9da460603dbe5e6998e1b9bb9094cf8cb6f38cc7097a96e25fff293ccf'),
        }
        names = ('updateinterpolations setinterpolation stopinterpolation dointerpolations '
                 'restoreinterpolations ceilingspace floorspace addammo addweapon checkavailinven '
                 'checkavailweapon ifsquished hitradius movesprite').split()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        versions = json.loads((INPUTS / 'versions.json').read_bytes())
        sources = ('game_sprite_state_setup', 'game_sprite_render_helpers')
        for target, (first_hash, second_hash, le_hash) in hashes.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                retail = target == 'retail-1.0'
                pieces = [s for s in layout[target] if s['source'] in sources]
                first, tables, code, tail = pieces
                sizes = [975, 33, 5019, 5] if retail else [1103, 17, 5046, 10]
                self.assertEqual([s['size'] for s in pieces], sizes)
                self.assertEqual([len(s['relocations']) for s in pieces],
                                 [33 if retail else 43, 0, 142, 0])
                for left, right in zip(pieces, pieces[1:]):
                    self.assertEqual(left['address'] + left['size'], right['address'])
                chunks = [build_epb.assemble(nasm, scratch, s['source'], s['bindings'])
                          for s in pieces]
                self.assertEqual([len(b) for b in chunks], sizes)

                # The original label divided updateinterpolations after 13 bytes.
                cut = 13
                original = []
                for part, delta in ((first, 0), (code, cut)):
                    bindings = dict(part['bindings'])
                    del bindings['PART']
                    bindings['START_ADDRESS'] = hex(part['address'] + delta)
                    original.append(build_epb.assemble(nasm, scratch, part['source'], bindings))
                self.assertEqual([sha256(b).hexdigest() for b in original],
                                 [first_hash, second_hash])
                self.assertEqual(b''.join(chunks), b''.join(original))
                sites = [list(first['relocations']), []]
                for pos, *site in code['relocations']:
                    if pos < cut:
                        sites[0].append([code['address'] - first['address'] + pos, *site])
                    else:
                        sites[1].append([pos - cut, *site])
                spans = [[first['address'], len(original[0]), sites[0]],
                         [code['address'] + cut, len(original[1]), sites[1]]]
                packed = json.dumps(spans, separators=(',', ':')).encode('ascii')
                self.assertEqual(sha256(packed).hexdigest(), le_hash)

                row, = [u for u in registrations() if u['source'] == 'game/combat'
                        and target in u['targets']]
                place = row['targets'][target]
                self.assertEqual((place['source'], place['address']), (sources[1], code['address']))
                base = versions[target]['objects'][0][1]
                offset = code['address'] - base
                for name, (start, _) in zip(names, place['instruction_ranges'], strict=True):
                    self.assertEqual(place['bindings'][name + '_'], [1, offset + start])

                # A code-object relocation addresses the status order, not an entry point.
                gap = 32 if retail else 16
                self.assertEqual(place['bindings']['_blast_order'], [1, offset - gap])
                self.assertEqual([r for r in code['relocations'] if r[3] == 1],
                                 [[1625, 7, 16, 1, offset - gap]])
                self.assertEqual(chunks[1][-gap:][:7], bytes((0, 1, 6, 10, 12, 2, 5)))
                if retail:
                    self.assertEqual(struct.unpack_from('<8h', chunks[1], -24),
                                     (5, 5, 6, 6, 7, 7, 6, 5))

                self.assertEqual(assemble_audit(nasm, scratch, code['source'], code['bindings']),
                                 {'assembly': code['size'] - 106, 'data_or_padding': 106})
                self.assertEqual(assemble_audit(nasm, scratch, tail['source'], tail['bindings']),
                                 {'data_or_padding': tail['size']})
                for span in place['inline_assembly']['ranges']:
                    pos = span['offset']
                    data = bytes.fromhex(span['bytes'])
                    self.assertEqual(chunks[2][pos:pos + len(data)], data)
                kept = retained_counts(place, {'authored_inline_assembly': 42})
                self.assertEqual(kept, {'src/game/actabs.h:klabs': 36,
                                        'src/game/actmul.h:mulscale16': 6})
                self.assertEqual(instruction_count(place, code['size']) - sum(kept.values()),
                                 4871 if retail else 4898)


if __name__ == '__main__':
    unittest.main()
