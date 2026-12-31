"""Pin GAME.C animatesprites, both dispatch tables, callers and LE records."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_epb
from c_restoration import registrations
from link_omf import INPUTS
from restoration_coverage import assemble_audit, retained_counts


class RenderTests(unittest.TestCase):
    def test_animatesprites(self):
        cases = {
            'retail-1.0': (
                'b53bbef8c87948f1969f1d76615898515c7ac4386cde04a57c1e19491bb6f576',
                '7de8e42df25cb677c9b87f42c83fd359a34b1dadcdab8987c9a5fb82742457e1',
                (0x182bc, 0x185f9, 0x18d63, 0x18db9, 0x50a09)),
            'update': (
                '6a32bbf594a822c0afb8c46e3653b574a19691aeeeac11118e7b190cdd6fcc81',
                '3f7c78255fe41c05641504daea81ef7f9ac543a7bba1048d3bbaeeb01f9f1daf',
                (0x185ac, 0x188e9, 0x19053, 0x190a9, 0x4dd69)),
        }
        # Offsets are relative to the retail block. The update inserts
        # three weapon pointers and four alignment bytes before entry.
        calls = {
            'badguy_': (0xff, 0x15da,),
            'getangle_': (0xa97, 0xaba, 0xba4, 0xcd8, 0xd3c, 0x14a1, 0x14f4,),
            'getincangle_': (0xac5,),
            'ldist_': (0xaea, 0xb28,),
            'rand_': (0xc77,),
            'memcpy_': (0xf6d, 0x1723,),
        }
        actors = (0x1436, 0x1459, 0x1459, 0x1492, 0x1558, 0x14e5, 0x1535)
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, parts in layout.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                update = target == 'update'
                base = 0x1da50 if update else 0x1d6f0
                origin = base - 0x10000
                code_hash, sites_hash, callers = cases[target]
                cache = {}

                def assemble(part):
                    at = part['address']
                    if at not in cache:
                        cache[at] = build_epb.assemble(nasm, scratch, part['source'], part['bindings'])
                    return cache[at]

                def check_call(pc, dest):
                    part, = [r for r in parts if r['address'] <= pc < r['address'] + r['size']]
                    off = pc - part['address']
                    image = assemble(part)
                    self.assertEqual(image[off], 0xe8)
                    self.assertEqual(pc + 5 + struct.unpack_from('<i', image, off + 1)[0], dest)

                weapons = ((0xff8, 0xff8, 0x100e, 0xfed, 0x1003, 0x1003, 0x1019, 0x1019)
                           if update else (0xff8, 0x100e, 0xfed, 0x1003, 0x1019))
                shift = 16 if update else 0
                size, entry = 7117 + shift, 48 + shift
                row, = [r for r in units if r['source'] == 'game/render' and target in r['targets']]
                self.assertEqual(row['name'], 'renderu' if update else 'render')
                place = row['targets'][target]
                symbols = place['bindings']
                body, = [r for r in parts if r['address'] == base]
                tail, = [r for r in parts if r['address'] == base + size]
                self.assertEqual(place['source'], body['source'])
                self.assertEqual(place['address'], base)
                self.assertEqual(place['instruction_ranges'], [[entry, 7069]])
                self.assertEqual(symbols['animatesprites_'], [1, origin + entry])
                self.assertEqual(symbols['@segment:_TEXT'], [1, origin])
                sites = body['relocations']
                code = assemble(body)
                self.assertEqual((len(code), len(sites)), (size, 207 if update else 204))
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                serial = json.dumps([base, len(code), sites], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)

                table = build_epb.assemble(nasm, scratch, 'game_sprite_render_table',
                                           {'BASE': '0x370' if update else '0',
                                            'GAME_UPDATE': int(update)})
                align = b''
                if update:
                    align = build_epb.assemble(nasm, scratch, 'game_sprite_render_alignment', {})
                    self.assertEqual(align.hex(), '8d442000')
                old = build_epb.assemble(nasm, scratch, body['source'],
                                         dict(body['bindings'], START_ADDRESS=hex(base + entry), PART=0))
                self.assertEqual(table + align + old, code + assemble(tail))
                self.assertEqual(assemble(tail).hex(), '8d4000')
                self.assertEqual(tail['relocations'], [])
                self.assertEqual(code[-1], 0xc3)
                for part, n in ((body, 7069), (tail, 0)):
                    tally = assemble_audit(nasm, scratch, part['source'], part['bindings'])
                    self.assertEqual(tally['assembly'], n)
                    self.assertEqual(tally['data_or_padding'], part['size'] - n)

                # Both guarded indirect jumps use the code segment. The
                # second in memory dispatches through the earlier table.
                self.assertEqual(code[0x844 + shift:0x854 + shift].hex(),
                                 '8d43fe83f8060f87080d00002eff2485')
                self.assertEqual(code[0xfd9 + shift:0xfe9 + shift].hex(),
                                 '48663d0' + ('7' if update else '4') + '00774225ffff00002eff2485')
                offsets = tuple(origin + shift + n for n in weapons + actors)
                self.assertEqual(struct.unpack('<' + 'I' * len(offsets), table), offsets)
                pointers = [[4 * i, 7, 0, 1, n] for i, n in enumerate(offsets)]
                for pos, dest in ((0x854, origin + 4 * len(weapons)), (0xfe9, origin)):
                    self.assertEqual(struct.unpack_from('<I', code, pos + shift)[0], dest)
                    pointers.append([pos + shift, 7, 0, 1, dest])
                self.assertEqual([s for s in sites if s[3] == 1], pointers)
                self.assertEqual(len(callers), 5)
                for pc in callers:
                    check_call(pc, base + entry)
                self.assertEqual(sum(map(len, calls.values())), 15)
                for name, positions in calls.items():
                    obj, offset = symbols[name]
                    self.assertEqual(obj, 1)
                    for pc in positions:
                        check_call(base + shift + pc, offset + 0x10000)

                absolute = 'src/game/actabs.h:klabs'
                multiply = 'src/game/actmul.h:mulscale16'
                self.assertEqual(retained_counts(place, {'authored_inline_assembly': 72}),
                                 {absolute: 12, multiply: 60})
                spans = place['inline_assembly']['ranges']
                abs_pos = (0xacb, 0xdac)
                mul_pos = (0x5fb, 0x62c, 0x65d, 0x6da, 0x6f1, 0x709, 0xe45, 0xe67, 0xe88, 0xec2)
                for pos, span in zip(sorted(abs_pos + mul_pos), spans, strict=True):
                    helper = absolute if pos in abs_pos else multiply
                    data = '85c07902f7d8' if pos in abs_pos else 'f7ea0facd010'
                    self.assertEqual(span, dict(declaration=helper, offset=pos + shift, bytes=data))
                    self.assertEqual(code[pos + shift:pos + shift + 6].hex(), data)
                for game in units:
                    if target not in game['targets'] or not game['source'].startswith('game/'):
                        continue
                    related = game['targets'][target]['bindings']
                    for key in related.keys() & symbols.keys():
                        if not key.startswith('@segment:'):
                            self.assertEqual(symbols[key], related[key], (game['name'], key))


if __name__ == '__main__':
    unittest.main()
