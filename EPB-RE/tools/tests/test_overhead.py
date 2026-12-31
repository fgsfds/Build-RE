"""Pin the palette and map entries, original NASM span and complete Build instruction inventory."""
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


class OverheadTests(unittest.TestCase):
    def test_original_block_and_retained_instructions(self):
        # Before splitting game_setup_helpers, hash its bytes and ordered LE records.
        cases = {
            'retail-1.0': (
                'cc9f5443315d52672b75741f548f0e551e86abb2618c78f551cb01d5347eba1e',
                '0fa6cfcb8dde5e1cd0dfe42c44cc1f37eb45bf7fe1e4b163e708deca6036f7c0'),
            'update': (
                '29502f83d3a53e0140cb0c3c7b2aae2d3920700289653c15eeec0b3ba3905f84',
                '62512ac11214334e01c42785f91b585c0dd578a0555090a691408ea16e7dd87d'),
        }
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        for target, (block_hash, sites_hash) in cases.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)

                def placement(name):
                    row, = [r for r in units if r['name'] == name]
                    return row['targets'][target]

                def assemble(part):
                    return build_epb.assemble(nasm, scratch, part['source'], part['bindings'])

                place = placement('overhead')
                start = place['address']
                source = place['source']
                symbols = place['bindings']
                body, *tail = [s for s in layout[target] if s['source'] == source]
                self.assertEqual((body['address'], body['size']), (start, 4324))
                self.assertEqual([p['size'] for p in tail], [12, 1497, 151])
                end = start + 4324
                for part in tail:
                    self.assertEqual(part['address'], end)
                    end += part['size']
                self.assertEqual(end, start + 5984)
                players, = [s for s in layout[target] if s['address'] == end]
                self.assertEqual(place['instruction_ranges'], [[0, 310], [320, 4004]])
                self.assertEqual(symbols['palto_'], [1, start - 0x10000])
                self.assertEqual(symbols['drawoverheadmap_'], [1, start + 320 - 0x10000])
                code = assemble(body)
                full = code + b''.join(assemble(p) for p in tail)
                original = dict(body['bindings'])
                del original['PART']
                self.assertEqual(build_epb.assemble(nasm, scratch, source, original), full)
                full += assemble(players)[:120]
                self.assertEqual(sha256(full).hexdigest(), block_hash)
                self.assertEqual((code[309], code[-1]), (0xc3, 0xc3))
                self.assertEqual(len(body['relocations']), 99)
                records = list(body['relocations'])
                for part in tail:
                    records.extend([part['address'] - start + offset, *fields]
                                   for offset, *fields in part['relocations'])
                records.extend([5984 + offset, *fields]
                               for offset, *fields in players['relocations'] if offset < 120)
                self.assertEqual(len(records), 138)
                serial = json.dumps([start, 6104, records], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)

                self.assertEqual(assemble_audit(nasm, scratch, source, body['bindings']),
                                 {'assembly': 4314, 'data_or_padding': 10})
                spans = place['inline_assembly']['ranges']
                self.assertEqual(len(spans), 39)
                for span in spans:
                    at = span['offset']
                    data = bytes.fromhex(span['bytes'])
                    self.assertEqual(code[at:at + len(data)], data)
                kept = retained_counts(place, {'authored_inline_assembly': 501})
                self.assertEqual(kept, {
                    'src/game/mapmath.h:limitrate': 14, 'src/game/actmul.h:mulscale16': 60,
                    'src/game/mapmath.h:dmulscale16': 396, 'src/game/actshift.h:mulscale': 25,
                    'src/game/actabs.h:klabs': 6,
                })
                self.assertEqual(instruction_count(place, 4324) - sum(kept.values()), 3813)

                for unit, at, entry in [('frame', 0x5a, 'palto_'), ('frame', 0xa9, 'palto_'),
                                        ('frame', 0x490, 'drawoverheadmap_'),
                                        ('quotes', 0x2c0, 'palto_'), ('quotes', 0x31c, 'palto_')]:
                    caller = placement(unit)
                    part, = [s for s in layout[target] if s['address'] == caller['address']]
                    text = assemble(part)
                    self.assertEqual(text[at], 0xe8)
                    disp, = struct.unpack_from('<i', text, at + 1)
                    destination = part['address'] + at + 5 + disp
                    self.assertEqual(symbols[entry], [1, destination - 0x10000])
                    self.assertEqual(symbols[entry], caller['bindings'][entry])

                frame = placement('frame')['bindings']
                for key in ('_ps', '_myconnectindex', '_show2dsector', '_scrollmode', '_sintable',
                            '_wall', '_sector', '_brightness', 'setbrightness_', 'rotatesprite_'):
                    self.assertEqual(symbols[key], frame[key], key)
                quotes = placement('quotes')['bindings']
                for key in ('_screenpeek', '_connecthead', '_connectpoint2', '_coop'):
                    self.assertEqual(symbols[key], quotes[key], key)


if __name__ == '__main__':
    unittest.main()
