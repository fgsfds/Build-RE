"""Verify complete player entries, their incoming calls and the original packed LE layout."""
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


class PlayerTests(unittest.TestCase):
    def test_player_entries_and_bindings(self):
        cases = {
            'retail-1.0': (
                0x47c80, 2745, 4144, 93, 141, 2635,
                '270f096ff3974a53d07f0f1616b9f49de458bc2efc1517616ac67d05d3ba6519',
                'afc56341f0974137b1b623c0eead2c36cf87d73a2e347b05e4b1cc32059c26fe',
                (0x17519, 0x2d46b, 0x4b656, 0x24740, 0x3dcb7, None,
                 0x3a216, 0x2afca, 0x5946e, 0x48a3f)),
            'update': (
                0x451b0, 2463, 3984, 79, 124, 2358,
                '317708373ea353a12a3f300a2620abb0be531bee96170f153cd12a9bbbbb8cd1',
                'cbf6399897fa4a1609636a2678f2fec872fcc5b33ab04eb2c251f1a312c13496',
                (0x17809, 0x24a80, 0x3af85, None, 0x5723c, 0x2b39a, 0x5692e, 0x45e81,
                 0x45f9e, 0x45fe6)),
        }
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, case in cases.items():
            base, size, extent, count, total, c_bytes, code_hash, sites_hash, callers = case
            update = target == 'update'
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                parts = layout[target]
                cache = {}

                def placement(name):
                    row, = [r for r in units if r['name'] == name]
                    return row['targets'][target]

                def assemble(part):
                    at = part['address']
                    if at not in cache:
                        cache[at] = build_epb.assemble(nasm, scratch, part['source'], part['bindings'])
                    return cache[at]

                place = placement('playeru' if update else 'player')
                self.assertEqual(place['address'], base)
                symbols = place['bindings']
                entries = [('display_panel', 120 if update else 121), ('setpal', 1 if update else 151)]
                if not update:
                    entries += [('incur_damage', 196), ('quickkill', 120)]
                entries += [('forceplayerangle', 62), ('tracers', 353), ('hits', 193),
                            ('hitasprite', 269), ('hitawall', 153), ('aim', 1049)]
                if update:
                    entries += [('nearest_b', 95), ('nearest_a', 95)]

                # The old span began with a 120-byte panel fragment followed by
                # version-specific setup and the complete player command section.
                body, *rest = [p for p in parts if base <= p['address'] < base + extent]
                self.assertEqual(body['size'], size)
                self.assertEqual(len(body['relocations']), count)
                code = assemble(body)
                full = code + b''.join(assemble(part) for part in rest)
                self.assertEqual(len(full), extent)
                self.assertEqual(sha256(full).hexdigest(), code_hash)
                records = [[p['address'] - base + off, *fields] for p in (body, *rest)
                           for off, *fields in p['relocations']]
                self.assertEqual(len(records), total)
                serial = json.dumps([base, extent, records], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                self.assertEqual(build_epb.assemble(nasm, scratch, body['source'],
                                                    dict(body['bindings'], PART=0)), full)

                expected = []
                start = 0
                for (name, length), caller in zip(entries, callers, strict=True):
                    expected.append([start, length])
                    self.assertEqual(symbols[name + '_'], [1, base + start - 0x10000])
                    if caller is not None:
                        part, = [p for p in parts if p['address'] <= caller < p['address'] + p['size']]
                        offset = caller - part['address']
                        image = assemble(part)
                        self.assertEqual(image[offset], 0xe8)
                        rel, = struct.unpack_from('<i', image, offset + 1)
                        self.assertEqual(caller + 5 + rel, base + start)
                    else:
                        self.assertEqual(name, 'tracers')
                        self.assertEqual(code[start + length - 3:start + length], b'\xc2\x0c\0')
                    start = (start + length + 15) & ~15
                self.assertEqual(place['instruction_ranges'], expected)
                if update:
                    self.assertEqual(code[120:129], bytes.fromhex('8d80000000008bd2c3'))
                else:
                    self.assertEqual(code[120], 0xc3)

                # The only code-object data reference copies four status IDs.
                self.assertEqual(symbols['_aim_priorities'], [1, base - 144 - 0x10000])
                self.assertEqual([r for r in body['relocations'] if r[3] == 1],
                                 [[expected[7 if update else 9][0] + 15, 7, 16, 1,
                                   base - 144 - 0x10000]])
                tables, = [p for p in parts if p['address'] == base - 151]
                self.assertEqual(struct.unpack_from('<4h', assemble(tables), 7), (10, 13, 1, 2))
                for name, keys in [
                    ('frame', ('_ps', '_sector', '_wall', 'display_panel_')),
                    ('actorsu' if update else 'actors',
                     ('_sprite', '_headspritestat', '_nextspritestat', '_coop', '_sintable',
                      'hitasprite_', 'krand_', 'EGS_', 'badguy_', 'FindDistance2D_', 'cansee_')),
                    ('transprt', ('setpal_',)), ('effects', ('updatesector_',)),
                    ('flagsu' if update else 'flags', ('draw_scaled_tile_',)),
                ]:
                    other = placement(name)['bindings']
                    for key in keys:
                        self.assertEqual(symbols[key], other[key], key)
                if update:
                    self.assertEqual(symbols['ldist_'], placement('actorsu')['bindings']['ldist_'])
                    for k in ('map_tile_family_a_', 'map_tile_family_b_'):
                        self.assertEqual(symbols[k], placement('combatu')['bindings'][k])
                else:
                    for k in ('guts_', '_god', '_myconnectindex'):
                        self.assertEqual(symbols[k], placement('actors')['bindings'][k])
                    self.assertEqual(symbols['_restorepalette'], placement('frame')['bindings']['_restorepalette'])

                instructions = instruction_count(place, size)
                self.assertEqual(assemble_audit(nasm, scratch, body['source'], body['bindings']),
                                 {'assembly': instructions, 'data_or_padding': size - instructions})
                spans = place['inline_assembly']['ranges']
                self.assertEqual(len(spans), 6)
                for span in spans:
                    pos = span['offset']
                    data = bytes.fromhex(span['bytes'])
                    self.assertEqual(code[pos:pos + len(data)], data)
                kept = retained_counts(place, {'authored_inline_assembly': 32})
                self.assertEqual(kept, {'src/game/actabs.h:klabs': 18,
                                        'src/game/actshift.h:mulscale': 10,
                                        'src/game/actscale.h:scale': 4})
                self.assertEqual(instructions - sum(kept.values()), c_bytes)


if __name__ == '__main__':
    unittest.main()
