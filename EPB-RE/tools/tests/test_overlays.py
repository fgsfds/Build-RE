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

                update = target == 'update'
                place = placement('overlayu' if update else 'overlays')
                symbols = place['bindings']
                parts = layout[target]
                body, = [p for p in parts if p['address'] == base]
                code = assemble(body)[:2652]
                self.assertEqual((place['address'], len(code)), (base, 2652))
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                records = [r for r in body['relocations'] if r[0] < 2652]
                self.assertEqual(len(records), 110)
                serial = json.dumps([base, len(code), records], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                self.assertEqual(assemble_audit(nasm, scratch, body['source'], body['bindings']),
                                 {'assembly': 5654, 'data_or_padding': 73} if update else
                                 {'assembly': 5506, 'data_or_padding': 57})

                names = ('displayloogie_', 'animatefist_', 'animateknee_', 'animateknuckles_',
                         'displaymasks_', 'animatetip_', 'animateaccess_')
                offsets = (0, 320, 704, 1056, 1392, 1792, 2128)
                lengths = (306, 379, 350, 333, 396, 327, 524)
                self.assertEqual(place['instruction_ranges'][:7],
                                 [list(p) for p in zip(offsets, lengths)])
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
                spans = place['inline_assembly']['ranges'][:6]
                self.assertEqual([s['offset'] for s in spans],
                                 [0x5b, 0x19a, 0x32f, 0x483, 0x751, 0x8bc])
                for span in spans:
                    pos = span['offset']
                    self.assertEqual(code[pos:pos + 6].hex(), span['bytes'])
                self.assertEqual(sum(lengths) - sum(len(bytes.fromhex(s['bytes'])) for s in spans),
                                 2579)

    def test_weapon_switch_and_original_span(self):
        cases = {
            'retail-1.0': (
                0x49720, 5358, 240, 0x1750a, 0x2e3,
                (0x64c, 0x9a5, 0x7f7, 0x2e7, 0x4a1),
                '6bb01b40bbc5e7070d123e59e193b55bbd7f34508397a8796c472f9424777e90',
                'b2160779e0a9beb8a902527a2fe8e2ec09299f5f753dd731e559d1907f72098a'),
            'update': (
                0x46bbc, 5656, 248, 0x177fa, 0x2cf,
                (0x6b2, 0x69c, 0xa2f, 0x877, 0x2ee, 0x2d3, 0x4d4, 0x4b9),
                'dfb2f8b4d266c600e89b938d392916405fa5a0ae99a17a26e079f6338a52eaf4',
                '665e8a3576a5e852e81327e933855b049e53b8d0627ae7891f06ed90fccc72af'),
        }
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, case in cases.items():
            start, extent, count, caller, operand, slots, body_hash, sites_hash = case
            update = target == 'update'
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)

                def place(name):
                    row, = [r for r in units if r['source'] == 'game/' + name
                            and target in r['targets']]
                    return row['targets'][target]

                def assemble(part):
                    return build_epb.assemble(nasm, scratch, part['source'], part['bindings'])

                overlay = place('overlays')
                base = overlay['address']
                symbols = overlay['bindings']
                body, = [r for r in layout[target] if r['address'] == base]
                code = assemble(body)
                records = body['relocations']
                self.assertEqual(len(records), 180 if update else 178)
                self.assertEqual(len(overlay['instruction_ranges']), 8)
                entry, length = overlay['instruction_ranges'][-1]
                self.assertEqual((entry, length), (2688, 3039) if update else (2672, 2891))
                self.assertEqual(len(code), entry + length)
                self.assertEqual(code[-1], 0xc3)
                self.assertEqual(symbols['displayweapon_'], [1, base + entry - 0x10000])
                self.assertEqual(symbols['@segment:_TEXT'], [1, base - 0x10000])
                frame, = [r for r in layout[target] if r['address'] == place('frame')['address']]
                offset = caller - frame['address']
                image = assemble(frame)
                self.assertEqual(image[offset], 0xe8)
                self.assertEqual(caller + 5 + struct.unpack_from('<i', image, offset + 1)[0],
                                 base + entry)
                for name, labels in [
                        ('frame', ('displayweapon_', '_myconnectindex', '_camerasprite')),
                        ('flags', ('draw_scaled_tile_', 'tag_number_')),
                        ('actors', ('sound_',))]:
                    for label in labels:
                        self.assertEqual(symbols[label], place(name)['bindings'][label])

                # The indirect jump reads one LE pointer per nonzero slot.
                # The update aligns the entry after those eight addresses.
                table = start - base
                self.assertEqual(table, 2652 + len(slots) * 4)
                self.assertEqual(code[table:entry], bytes.fromhex('8d442000') if update else b'')
                self.assertIn([table + operand, 7, 16, 1, base + 2652 - 0x10000], records)
                for i, dest in enumerate(slots):
                    pos = 2652 + 4 * i
                    target_offset = start + dest - 0x10000
                    self.assertEqual(struct.unpack_from('<I', code, pos)[0], target_offset)
                    self.assertIn([pos, 7, 16, 1, target_offset], records)

                # Rejoin the former handler section including its untouched
                # tail. Also assemble the original unsplit control directly.
                end = start + extent
                tail = sorted((r for r in layout[target] if base + len(code) <= r['address'] < end),
                              key=lambda r: r['address'])
                full = code[table:]
                for part in tail:
                    self.assertEqual(start + len(full), part['address'])
                    full += assemble(part)[:end - part['address']]
                self.assertEqual(len(full), extent)
                self.assertEqual(sha256(full).hexdigest(), body_hash)
                self.assertEqual(build_epb.assemble(
                    nasm, scratch, 'game_playback_handlers',
                    {'START_ADDRESS': hex(start), 'GAME_UPDATE': int(update)}), full)
                old = [[r['address'] - start + at, *fields] for r in (body, *tail)
                       for at, *fields in r['relocations'] if start <= r['address'] + at < end]
                self.assertEqual(len(old), count)
                serial = json.dumps([start, extent, old], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)

                inline = overlay['inline_assembly']['ranges']
                expected = ([0xab5, 0xbee, 0xca2, 0xcf9] if update else
                            [0xaa5, 0xbf2, 0xcaa, 0xd09])
                self.assertEqual([r['offset'] for r in inline[6:]], expected)
                for row in inline:
                    pos = row['offset']
                    self.assertEqual(code[pos:pos + 6].hex(), row['bytes'])
                kept = retained_counts(overlay, {'authored_inline_assembly': 60})
                self.assertEqual(kept, {'src/game/actabs.h:klabs': 60})
                self.assertEqual(instruction_count(overlay, len(code)) - sum(kept.values()),
                                 5594 if update else 5446)


if __name__ == '__main__':
    unittest.main()
