"""Pin overlay callers, original CODE, ordered LE sites and copied short arrays."""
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


class OverlayTests(unittest.TestCase):
    def test_overlays_and_tables(self):
        cases = {
            'retail-1.0': (
                0x48cb0, 0x1752f, 0x497df,
                (0x499e2, 0x49bb2, 0x49d5d, 0x49f08, 0x4a0b6, 0x4a25c),
                'aa201276f893f678bec894876d723053bdd0e668181766d32e4a25b1e3a547e6',
                'a5fe126b82af65af7bcb17ce146469c71145020672c25b4ac5f440ee45fc8750'),
            'update': (
                0x46140, 0x1781f, 0x46c71,
                (0x46e6a, 0x47066, 0x47249, 0x47424, 0x475dc, 0x47790),
                '623faa9dc6911e96b1f423153b45ee1ed5cb52618b0832f104c1c1f0a9ba99b3',
                'd78cf291d6b43d8464dd3d8fe9cde0444a143510390995cf90f45dacc6c440d8'),
        }
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, (base, mask, fist, spots, code_hash, sites_hash) in cases.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                cache = {}

                def placement(name):
                    row, = [r for r in units if r['name'] == name]
                    return row['targets'][target]

                def assemble(part):
                    at = part['address']
                    if at not in cache:
                        cache[at] = build_epb.assemble(nasm, scratch, part['source'], part['bindings'])
                    return cache[at]

                place = placement('overlays')
                symbols = place['bindings']
                parts = layout[target]
                body, = [p for p in parts if p['address'] == base]
                code = assemble(body)
                self.assertEqual((place['address'], len(code)), (base, 2652))
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                records = body['relocations']
                self.assertEqual(len(records), 110)
                serial = json.dumps([base, len(code), records], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                self.assertEqual(assemble_audit(nasm, scratch, body['source'], body['bindings']),
                                 {'assembly': 2615, 'data_or_padding': 37})

                names = ('displayloogie_', 'animatefist_', 'animateknee_', 'animateknuckles_',
                         'displaymasks_', 'animatetip_', 'animateaccess_')
                offsets = (0, 320, 704, 1056, 1392, 1792, 2128)
                lengths = (306, 379, 350, 333, 396, 327, 524)
                self.assertEqual(place['instruction_ranges'], [list(p) for p in zip(offsets, lengths)])
                callers = (spots, (fist,), (), (), (mask,), (fist + 17,), (fist + 34,))
                for name, pos, length, addresses in zip(names, offsets, lengths, callers, strict=True):
                    self.assertEqual(symbols[name], [1, base + pos - 0x10000])
                    self.assertEqual(code[pos + length - 1], 0xc3)
                    for at in addresses:
                        part, = [p for p in parts if p['address'] <= at < p['address'] + p['size']]
                        image = assemble(part)
                        off = at - part['address']
                        self.assertEqual(image[off], 0xe8)
                        disp, = struct.unpack_from('<i', image, off + 1)
                        self.assertEqual(at + 5 + disp, base + pos)

                # XOR AH,AH sets ZF. The intervening store preserves it, so JE
                # always skips the knuckle drawing path in both retail images.
                self.assertEqual(code[0x456:0x45a], bytes.fromhex('30e488a3'))
                self.assertEqual(code[0x45e:0x460], bytes.fromhex('7414'))
                self.assertIn([0x45a, 7, 16, 3, symbols['_ps'][1] + 1002], records)

                hand = (0, -8, -16, -32, -64, -84, *([-108] * 10), -96, -72, -64, -32, -16)
                tables = [
                    ('_knee_table', 749, (0, -8, -16, -32, -64, -84, -108, -108, -108, -72, -32, -8)),
                    ('_knuckle_table', 1100, (0, 1, 2, 2, 3, 3, 3, 2, 2, 1, 0)),
                    ('_tip_table', 1838, hand), ('_access_table', 2174, hand),
                ]
                table, = [p for p in parts if p['source'] == 'game_setup_helpers' and p['size'] == 151]
                at = 15  # Seven zeros and the four status priorities.
                for key, site, values in tables:
                    offset = table['address'] + at - 0x10000
                    self.assertEqual(symbols[key], [1, offset])
                    self.assertIn([site, 7, 16, 1, offset], records)
                    self.assertEqual(struct.unpack_from(f'<{len(values)}h', assemble(table), at), values)
                    at += 2 * len(values)
                self.assertEqual(at, 145)
                self.assertEqual(symbols['draw_pal_tile_'], [1, placement('hudtiles')['address'] - 0x10000])
                self.assertEqual(symbols['_sync'], placement('transprt')['bindings']['_sync'])
                for key in ('_ps', '_sector', '_sprite', '_sintable', '_xdim', '_ydim', '_tilesizy',
                            '_windowx1', '_windowx2', '_windowy1', '_windowy2', 'rotatesprite_'):
                    self.assertEqual(symbols[key], placement('overhead')['bindings'][key], key)
                for key in ('displaymasks_', '_screen_size'):
                    self.assertEqual(symbols[key], placement('frame')['bindings'][key], key)
                spans = place['inline_assembly']['ranges']
                self.assertEqual([s['offset'] for s in spans],
                                 [0x5b, 0x19a, 0x32f, 0x483, 0x751, 0x8bc])
                for span in spans:
                    pos = span['offset']
                    self.assertEqual(code[pos:pos + 6].hex(), span['bytes'])
                kept = retained_counts(place, {'authored_inline_assembly': 36})
                self.assertEqual(kept, {'src/game/actabs.h:klabs': 36})
                self.assertEqual(instruction_count(place, 2652) - sum(kept.values()), 2579)


if __name__ == '__main__':
    unittest.main()
