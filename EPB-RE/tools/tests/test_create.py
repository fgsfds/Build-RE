"""Pin both locator paths, sprite allocation and the wall-switch classifier."""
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
from restoration_coverage import assemble_audit


class CreationTests(unittest.TestCase):
    def test_creation(self):
        cases = {
            'retail-1.0': (
                '5750bb1e8a76bd9591caf5d820f3c2bacedb31ce404e756c3e7bf0e8764e4d59',
                'bb7a874575678e703191badd527595dd9abeef8ad1ca92eee0ff556c50168428',
                [
                    ('LocateTheLocator_', [
                        0x2eec4, 0x2ef05, 0x32860, 0x328e4, 0x32903, 0x3308d, 0x33cc7,
                    ]),
                    ('EGS_', [
                        0x19366, 0x265e7, 0x266d0, 0x26868, 0x26925, 0x26a53, 0x26b2f, 0x26caf,
                        0x2885e, 0x288de, 0x2895e, 0x28ac7, 0x28c06, 0x2a4f2, 0x2add4, 0x2b3b8,
                        0x2b873, 0x2c3a0, 0x2e088, 0x2e8d8, 0x2e9f0, 0x2f1ef, 0x2f44e, 0x2f89c,
                        0x30339, 0x309ab, 0x30a86, 0x30b97, 0x34925, 0x371cf, 0x3c840, 0x48074,
                        0x48b96, 0x521a7, 0x56517, 0x56642, 0x572dd, 0x573ab, 0x574ef, 0x575de,
                        0x57e3e, 0x58f42,
                    ]),
                    ('wallswitchcheck_', [
                        0x19510, 0x35ade,
                    ]),
                ]),
            'update': (
                '9426b46d532d35a60e500ea6ff12467e3557ec25d7fdadeb5ed749a0b8822187',
                '101581190bf9cdea2e5d45f98f6cf6fd97d969a24e1c0e1f91e771caafb5732e',
                [
                    ('LocateTheLocator_', [
                        0x2fdd0, 0x2fe54, 0x2fe73, 0x305fd, 0x31237, 0x39124, 0x391b3,
                    ]),
                    ('nearest_locator_', [
                        0x3b734,
                    ]),
                    ('EGS_', [
                        0x196c6, 0x26927, 0x26a10, 0x26ba8, 0x26c65, 0x26d93, 0x26e6f, 0x26fef,
                        0x28c2e, 0x28cae, 0x28d2e, 0x28e97, 0x28fd6, 0x2a8c2, 0x2b1a4, 0x2b788,
                        0x2bc43, 0x2c770, 0x31e95, 0x3473f, 0x453c4, 0x46059, 0x4f557, 0x538c7,
                        0x539f2, 0x54697, 0x54766, 0x548ba, 0x549ab, 0x54e26, 0x552e2, 0x56402,
                    ]),
                    ('wallswitchcheck_', [
                        0x19870, 0x3304e,
                    ]),
                ]),
        }
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, parts in layout.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                update = target == 'update'
                base = 0x19210 if update else 0x18f20
                size, count, pad = (976, 44, 30) if update else (864, 41, 19)
                ranges = ([[0, 55], [64, 118], [192, 613], [816, 160]] if update else
                          [[0, 72], [80, 613], [704, 160]])
                code_hash, sites_hash, callers = cases[target]
                cache = {}

                def assemble(part):
                    at = part['address']
                    if at not in cache:
                        cache[at] = build_epb.assemble(nasm, scratch, part['source'], part['bindings'])
                    return cache[at]

                def window(pc, length):
                    part, = [r for r in parts if r['address'] <= pc < r['address'] + r['size']]
                    off = pc - part['address']
                    return assemble(part)[off:off + length]

                def check_call(pc, dest):
                    call = window(pc, 5)
                    self.assertEqual(call[0], 0xe8)
                    self.assertEqual(pc + 5 + struct.unpack_from('<i', call, 1)[0], dest)

                row, = [r for r in units if r['source'] == 'game/create' and target in r['targets']]
                place = row['targets'][target]
                symbols = place['bindings']
                section, = [r for r in parts if r['address'] == base]
                self.assertEqual(place['address'], base)
                self.assertEqual(place['source'], section['source'])
                self.assertEqual(place['instruction_ranges'], ranges)
                sites = section['relocations']
                code = assemble(section)
                self.assertEqual((len(code), len(sites)), (size, count))
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                serial = json.dumps([base, size, sites], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                tally = assemble_audit(nasm, scratch, section['source'], section['bindings'])
                self.assertEqual(tally['assembly'], sum(n for a, n in ranges))
                self.assertEqual(tally['data_or_padding'], pad)
                self.assertEqual(sum(len(pcs) for _, pcs in callers), 42 if update else 51)
                for (symbol, pcs), (off, n) in zip(callers, ranges, strict=True):
                    self.assertEqual(symbols[symbol], [1, base + off - 0x10000])
                    for pc in pcs:
                        check_call(pc, base + off)
                    if symbol == 'EGS_':
                        self.assertEqual(code[off + n - 3:off + n].hex(), 'c22400')
                    else:
                        self.assertEqual(code[off + n - 1], 0xc3)
                adjust = 112 if update else 0
                for key, offset in (('insertsprite_', 0x5e), ('gameexit_', 0x71)):
                    check_call(base + offset + adjust, symbols[key][1] + 0x10000)
                msg = 0x2a4 if update else 0x2a8
                self.assertEqual(symbols['_sprite_limit'], [3, msg])
                self.assertIn([0x6d + adjust, 7, 0, 3, msg], sites)
                strings = build_epb.assemble(nasm, scratch, 'game_strings', {'UPDATE': int(update)})
                self.assertTrue(strings.startswith(b' Too many sprites spawned.\0', msg))
                if update:
                    # The only nearest-marker caller supplies -1 in DX.
                    self.assertEqual(window(0x3b70c, 5).hex(), 'baffffffff')
                    self.assertEqual(code[0x46:0x4b].hex(), 'b9410d0300')
                    self.assertEqual(code[0x9d:0xa3].hex(), '81f9214e0000')
                    self.assertEqual(code[0xaf:0xb1].hex(), '89f8')
                    check_call(base + 0x87, symbols['ldist_'][1] + 0x10000)
                for game in units:
                    if target not in game['targets'] or not game['source'].startswith('game/'):
                        continue
                    related = game['targets'][target]['bindings']
                    for key in related.keys() & symbols.keys():
                        self.assertEqual(symbols[key], related[key], (game['name'], key))


if __name__ == '__main__':
    unittest.main()
