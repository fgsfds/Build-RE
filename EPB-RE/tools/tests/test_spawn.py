"""Pin GAME.C spawn, all callers, the sector-effector table and LE records."""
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


class SpawnTests(unittest.TestCase):
    def test_spawn(self):
        cases = {
            'retail-1.0': (
                'db7b0abb59daf10e095bf570551590ebbd43673c8ae63ff40c429717a8f1d234',
                'dc8c8bdb1373b8a85d6eb0f0dd6b101d4242bfe8e16d1e5ab6bc66b09583ee0f',
                (
                    0x29d42, 0x2ac0c, 0x2ae17, 0x2aff8, 0x2b3e4, 0x2b485, 0x2b79d, 0x2c3c7,
                    0x2cc08, 0x2ce15, 0x2cf80, 0x2d488, 0x2d4ca, 0x2d755, 0x2d907, 0x2d918,
                    0x2e0c8, 0x2e5d0, 0x2e908, 0x2ea1c, 0x2f49c, 0x2f823, 0x2fe26, 0x2fe7e,
                    0x30081, 0x3027f, 0x30292, 0x303a8, 0x305f2, 0x31e00, 0x35ca5, 0x35d13,
                    0x36849, 0x37325, 0x37380, 0x3c60f, 0x4b1e1, 0x4c16d, 0x4c43d, 0x4c5cb,
                    0x4d694, 0x519b5, 0x519f0, 0x5500e, 0x57033, 0x571fe, 0x57529, 0x575fe,
                    0x57843, 0x57907, 0x5797a, 0x579af, 0x57b56, 0x57bb3, 0x57f7f,
                )),
            'update': (
                '97eab1c7faea4787d2efa2910e038389fd75cd19c44d25b30b987668615839fb',
                '65bfa4735c5504dfcfefd36da1b094418158ae6d52c2f9988be55d2413910550',
                (
                    0x2a112, 0x2afdc, 0x2b1e7, 0x2b3c8, 0x2b7b4, 0x2b855, 0x2bb6d, 0x2c797,
                    0x2d15c, 0x2d375, 0x2d4e0, 0x2d9e8, 0x2da2a, 0x2dcb5, 0x2de67, 0x2de78,
                    0x2f370, 0x33215, 0x33283, 0x33db9, 0x34895, 0x348f0, 0x39aad, 0x487b9,
                    0x4946f, 0x49741, 0x498bf, 0x4a85c, 0x4ed65, 0x4eda0, 0x523be, 0x543e6,
                    0x545b8, 0x548f4, 0x549ca, 0x54c19, 0x54ce6, 0x54d5e, 0x54d98, 0x54ff3,
                    0x5504f, 0x55428,
                )),
        }
        calls = {
            'EGS_': (0xe6,),
            'wallswitchcheck_': (0x290,),
            'changespritestat_': (
                0x37e, 0x5b2, 0x1254, 0x12a6, 0x137a, 0x1504, 0x1564, 0x1634, 0x16c2, 0x173a,
                0x1762, 0x1784, 0x17cf, 0x193f, 0x1977, 0x1a1c, 0x1a7b, 0x1aab, 0x1b5d, 0x1b84,
                0x1ba7, 0x1bd8, 0x1c0f, 0x1d8b, 0x1e3d, 0x1ea6, 0x1fa7, 0x2091, 0x20b9, 0x2242,
                0x2279, 0x2297, 0x235a, 0x23bb, 0x240f, 0x2427, 0x2492, 0x261b, 0x2750, 0x276e,
                0x2827, 0x2848, 0x289c, 0x28c8, 0x2a0c, 0x2acc, 0x2aff, 0x2b28, 0x2b6c, 0x2c23,
                0x2c92, 0x2cf1, 0x2d18, 0x2d9d, 0x2de7, 0x2e22, 0x2e3c, 0x2e85, 0x2ea1, 0x2ee6,
                0x2f34, 0x2f6e, 0x2fc1, 0x3134, 0x42ac, 0x42c4, 0x4311, 0x436e, 0x4390, 0x440c,
                0x4442, 0x445e,
            ),
            'makeitfall_': (0x12bb, 0x2a1f, 0x2e43, 0x43d5,),
            'setsprite_': (0x13f6, 0x164f, 0x25fb,),
            'krand_': (
                0x13fb, 0x1406, 0x1535, 0x1548, 0x1a30, 0x1a3c, 0x2009, 0x203e, 0x2066, 0x207d,
                0x2108, 0x211d, 0x21af, 0x22c5, 0x26cd, 0x271e, 0x2734, 0x2a2c, 0x2bb6, 0x2d55,
                0x4428,
            ),
            'getceilzofslope_': (0x1472,),
            'getflorzofslope_': (0x14a9, 0x2340,),
            'badguy_': (0x15f6,),
            'ssp_': (0x1640, 0x1ad9, 0x26e9, 0x2d50, 0x2fb4, 0x43a2,),
            'updatesector_': (0x17f6, 0x184b, 0x18a0, 0x18f0, 0x1c42, 0x1c97, 0x1cec, 0x1d3c,),
            'insertspriteq_': (0x1a74, 0x1e36, 0x2020, 0x2b5d,),
            'getangle_': (0x26c4,),
            'check_fta_sounds_': (0x2abb,),
            'getglobalz_': (0x2b85,),
            'setinterpolation_': (0x32da, 0x3721, 0x3740, 0x3a8a, 0x3b79,),
            'nextsectorneighborz_': (0x3652, 0x36b1,),
            'FindDistance2D_': (0x37bd, 0x382a,),
            'labs_': (0x3ca3,),
            'sprintf_': (0x3ecf, 0x3f8b, 0x408c,),
            'gameexit_': (0x3edc, 0x3f98, 0x4099,),
            'callsound_': (0x4236,),
            'setsectinterpolate_': (0x427a,),
        }
        offsets = (
            0x3dc7, 0x3144, 0x3dc7, 0x3893, 0x3b83, 0x3dc7, 0x3dc7, 0x303d,
            0x3cc5, 0x3c70, 0x41cc, 0x3d7f, 0x332c, 0x3393, 0x3dc7, 0x3dc7,
            0x3dc7, 0x35f9, 0x316f, 0x323b, 0x3759, 0x41cc, 0x41cc, 0x303d,
            0x374a, 0x3246, 0x3dc7, 0x3307, 0x3019, 0x41cc, 0x3dc7, 0x39c4,
            0x3a94, 0x41cc, 0x41cc, 0x32e4, 0x41cc,
        )
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, parts in layout.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                update = target == 'update'
                base = 0x195e0 if update else 0x19280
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

                row, = [r for r in units if r['source'] == 'game/spawn']
                place = row['targets'][target]
                symbols = place['bindings']
                body, = [r for r in parts if r['address'] == base]
                tail, = [r for r in parts if r['address'] == base + 17518]
                self.assertEqual(place['source'], body['source'])
                self.assertEqual(place['address'], base)
                self.assertEqual(place['instruction_ranges'], [[160, 17358]])
                self.assertEqual(symbols['spawn_'], [1, origin + 160])
                self.assertEqual(symbols['@segment:_TEXT'], [1, origin])
                sites = body['relocations']
                code = assemble(body)
                self.assertEqual((len(code), len(sites)), (17518, 482))
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                serial = json.dumps([base, len(code), sites], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)

                # Assemble the same table and function independently. The
                # final two bytes start beyond the replacement object.
                table = build_epb.assemble(nasm, scratch, 'game_sprite_initialization_table',
                                           {'BASE': '0x360' if update else '0'})
                old = build_epb.assemble(nasm, scratch, body['source'],
                                         dict(body['bindings'], START_ADDRESS=hex(base + 148), PART=0))
                self.assertEqual(table + old, code + assemble(tail))
                self.assertEqual(assemble(tail).hex(), '8bc0')
                self.assertEqual(tail['relocations'], [])
                self.assertEqual(code[148:160].hex(), '8d80000000008d9200000000')
                self.assertEqual(code[-1], 0xc3)
                for part, n in ((body, 17358), (tail, 0)):
                    tally = assemble_audit(nasm, scratch, part['source'], part['bindings'])
                    self.assertEqual(tally['assembly'], n)
                    self.assertEqual(tally['data_or_padding'], part['size'] - n)

                self.assertEqual(code[0x3002:0x3015].hex(),
                                 '663d24000f87c011000025ffff00002eff2485')
                self.assertEqual(struct.unpack_from('<I', code, 0x3015)[0], origin)
                self.assertEqual(struct.unpack('<37I', table), tuple(origin + n for n in offsets))
                pointers = [[4 * i, 7, 0, 1, origin + n] for i, n in enumerate(offsets)]
                self.assertEqual([s for s in sites if s[3] == 1], pointers + [[0x3015, 7, 0, 1, origin]])
                self.assertEqual(len(callers), 42 if update else 55)
                for pc in callers:
                    check_call(pc, base + 160)
                self.assertEqual(sum(map(len, calls.values())), 145)
                for name, positions in calls.items():
                    obj, offset = symbols[name]
                    self.assertEqual(obj, 1)
                    for pc in positions:
                        check_call(base + pc, offset + 0x10000)

                helper = 'src/game/actabs.h:klabs'
                self.assertEqual(retained_counts(place, {'authored_inline_assembly': 12}), {helper: 12})
                spans = place['inline_assembly']['ranges']
                for offset, span in zip((0x3426, 0x344b), spans, strict=True):
                    self.assertEqual(span, dict(declaration=helper, offset=offset, bytes='85c07902f7d8'))
                    self.assertEqual(code[offset:offset + 6].hex(), span['bytes'])
                strings = build_epb.assemble(nasm, scratch, 'game_strings', {'UPDATE': int(update)})
                for label, message in (
                        ('_lonely_effector', b'Found lonely Sector Effector (lotag 0) at (%ld,%ld)\n'),
                        ('_moving_overflow', b'Too many moving sectors at (%ld,%ld).\n'),
                        ('_missing_subway', b"Subway found no zero'd sectors with locators\n"
                                            b'at (%ld,%ld).\n')):
                    self.assertTrue(strings.startswith(message + b'\0', symbols[label][1]))
                for game in units:
                    if target not in game['targets'] or not game['source'].startswith('game/'):
                        continue
                    related = game['targets'][target]['bindings']
                    for key in related.keys() & symbols.keys():
                        if not key.startswith('@segment:'):
                            self.assertEqual(symbols[key], related[key], (game['name'], key))


if __name__ == '__main__':
    unittest.main()
