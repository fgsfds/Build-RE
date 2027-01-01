"""Pin the EPB room-view callers, ordered sites, alignment and Build helpers."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_epb
from c_restoration import registrations
from link_omf import INPUTS
from restoration_coverage import assemble_audit, retained_counts


class RoomTests(unittest.TestCase):
    def test_views(self):
        cases = {
            ('retail-1.0', 'camera'): (
                0x17ad0,
                '9a9de98b639e19f422104b061ded5410f30c0b0f206fdcc6751d848285ad85f5',
                '9f2adf1b562d214b4d844c71b5f8ffe29a01c2e3a8b5db2ebb511d9753653439',
                [
                    ('updatesectorz_', (0x17cb9, 0x17f0b)),
                    ('view_', (0x18a91,)),
                    ('drawbackground_', (0x1845c, 0x22b66, 0x22db4, 0x3f7c9, 0x5318f)),
                ]),
            ('retail-1.0', 'fof'): (
                0x18020,
                'd8ec18d7fb51862bdf8ec4b6d441680fc60f8d1a67b4143929219ac9d1b6af0d',
                'de6a96c0dbbd4fcc6bc199f042f259c1b680bf9a567cc775aa8d31687766e9e9',
                [
                    ('SE40_Draw_', (0x18405,)),
                    ('se40code_', (0x185ca, 0x18c3a)),
                ]),
            ('retail-1.0', 'rooms'): (
                0x18420,
                'c1896a250ce6d9fe1409c1cf5cfc4a51f6e18f4ca4260fca9b1b00e3bb43f5ce',
                'e0bec8a215ca66dd4b40251ca31e52b39422eae40a2f9f1dde43f25eec0e0caa',
                [
                    ('displayrooms_', (0x223f9, 0x22e20, 0x44dfe, 0x531a0)),
                ]),
            ('update', 'camera'): (
                0x17dc0,
                '0e13a87cbe827eedc5064d2e9128b7421e5ca5794230a2cf98f6f50ea9b4edaf',
                '4fa1bf90074dcdc80656f1198e211f8688b3d5b69f39f33b6d6400d295db37d9',
                [
                    ('updatesectorz_', (0x17fa9, 0x181fb)),
                    ('view_', (0x18d81,)),
                    ('drawbackground_', (0x1874c, 0x22ea6, 0x230f4, 0x3caf9, 0x50534)),
                ]),
            ('update', 'fof'): (
                0x18310,
                'c1fae9325e8242b1e629ace5e7e1d1dd913317aec279dfbdb13be9721f81a96e',
                'a5e6558f13b64b32714cd8189569971d55331c7c96a7cdbbb22a49c92317c3d3',
                [
                    ('SE40_Draw_', (0x186f5,)),
                    ('se40code_', (0x188ba, 0x18f2a)),
                ]),
            ('update', 'rooms'): (
                0x18710,
                '1a34a2449cb493e70343a507eff1671b40e6a0fda26e47a2a1651f2c7be66fff',
                '064f4b280a2837cf10c469f337c67aaf76385b53f422447877758f089fbc7c0b',
                [
                    ('displayrooms_', (0x22740, 0x23160, 0x2cd2d, 0x42132, 0x50545)),
                ]),
        }
        calls = {
            'camera': {
                'getzsofslope_': (0x20, 0xb0, 0x120),
                'inside_': (0x3f, 0xcb, 0x13b),
                'updatesectorz_': (0x1e9, 0x43b),
                'hitscan_': (0x237,),
                'getangle_': (0x2e6,),
                'nextpage_': (0x509,),
                'palto_': (0x519,),
            },
            'fof': {
                'drawrooms_': (0x289,),
                'animatesprites_': (0x29c,),
                'drawmasks_': (0x2a1,),
                'SE40_Draw_': (0x3e5,),
            },
            'rooms': {
                'drawbackground_': (0x3c,),
                'dointerpolations_': (0x102,),
                'animatecamsprite_': (0x107,),
                'se40code_': (0x1aa, 0x81a),
                'drawrooms_': (0x1c9, 0x926, 0x986),
                'animatesprites_': (0x1d9, 0x943, 0x999),
                'drawmasks_': (0x1de, 0x950, 0x99e),
                'setaspect_': (0x21f, 0x3a9),
                'allocache_': (0x24e, 0x2c8),
                'setviewtotile_': (0x262, 0x305),
                'view_': (0x671,),
                'getzsofslope_': (0x7aa,),
                'preparemirror_': (0x8e7,),
                'completemirror_': (0x955,),
                'setviewback_': (0x9ac, 0x9f6),
                'rotatesprite_': (0xa99,),
                'restoreinterpolations_': (0xaa5,),
            },
        }
        sections = {
            'camera': ([[0, 339], [352, 757], [1120, 238]], 1358, 2, 45, 112),
            'fof': ([[0, 873], [880, 141]], 1021, 3, 61, 0),
            'rooms': ([[0, 2815]], 2815, 1, 103, 100),
        }
        helpers = {
            'actabs.h:klabs': '85c07902f7d8',
            'actmul.h:mulscale16': 'f7ea0facd010',
            'actscale.h:scale': 'f7eaf7f9',
            'viewmath.h:mulscale28': 'f7ea0facd01c',
            'viewmath.h:divscale16': '89c2c1fa10c1e010f7fb',
            'roomdiv.h:divscale22': '89c2c1fa0ac1e016f7fb',
        }
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, parts in layout.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                cache = {}
                shared = {}

                def assemble(part):
                    at = part['address']
                    if at not in cache:
                        cache[at] = build_epb.assemble(nasm, scratch, part['source'], part['bindings'])
                    return cache[at]

                def check_call(pc, dest):
                    caller, = [r for r in parts if r['address'] <= pc < r['address'] + r['size']]
                    image = assemble(caller)
                    pos = pc - caller['address']
                    self.assertEqual(image[pos], 0xe8)
                    self.assertEqual(pc + 5 + struct.unpack_from('<i', image, pos + 1)[0], dest)

                for name, (ranges, size, pad, count, inline) in sections.items():
                    base, code_hash, sites_hash, callers = cases[target, name]
                    row, = [r for r in units if r['source'] == 'game/' + name]
                    place = row['targets'][target]
                    body, = [r for r in parts if r['address'] == base]
                    tail, = [r for r in parts if r['address'] == base + size]
                    self.assertEqual(place['address'], base)
                    self.assertEqual(place['source'], body['source'])
                    self.assertEqual(place['instruction_ranges'], ranges)
                    self.assertEqual((body['size'], tail['size']), (size, pad))
                    self.assertEqual(tail['source'], body['source'])
                    self.assertEqual(tail['relocations'], [])
                    code = assemble(body)
                    sites = body['relocations']
                    self.assertEqual((len(code), len(sites)), (size, count))
                    self.assertEqual(sha256(code).hexdigest(), code_hash)
                    serial = json.dumps([base, size, sites], separators=(',', ':'))
                    self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                    full = build_epb.assemble(nasm, scratch, body['source'],
                                              dict(body['bindings'], PART='0'))
                    self.assertEqual(code + assemble(tail), full)
                    for part, n in ((body, sum(n for a, n in ranges)), (tail, 0)):
                        counts = assemble_audit(nasm, scratch, part['source'], part['bindings'])
                        self.assertEqual(counts['assembly'], n)
                        self.assertEqual(counts['data_or_padding'], part['size'] - n)

                    symbols = place['bindings']
                    for symbol, value in symbols.items():
                        self.assertEqual(shared.setdefault(symbol, value), value)
                    for (symbol, pcs), (off, n) in zip(callers, ranges, strict=True):
                        self.assertEqual(symbols[symbol], [1, base + off - 0x10000])
                        if symbol in ('SE40_Draw_', 'view_', 'se40code_'):
                            pop = 8 if symbol == 'se40code_' else 12
                            self.assertEqual(code[off + n - 3:off + n], struct.pack('<BH', 0xc2, pop))
                        else:
                            self.assertEqual(code[off + n - 1], 0xc3)
                        for pc in pcs:
                            check_call(pc, base + off)
                    for symbol, offsets in calls[name].items():
                        obj, dest = symbols[symbol]
                        self.assertEqual(obj, 1)
                        for off in offsets:
                            check_call(base + off, 0x10000 + dest)

                    spans = []
                    kept = Counter()
                    for helper, encoded in helpers.items():
                        key = 'src/game/' + helper
                        pattern = bytes.fromhex(encoded)
                        for match in re.finditer(re.escape(pattern), code):
                            spans.append(dict(offset=match.start(), declaration=key, bytes=encoded))
                            kept[key] += len(pattern)
                    self.assertEqual(sum(kept.values()), inline)
                    self.assertEqual(retained_counts(place, {'authored_inline_assembly': inline}), kept)
                    self.assertEqual(place.get('inline_assembly', {}).get('ranges', []),
                                     sorted(spans, key=lambda s: s['offset']))

                # Both signed divisions here and the two in SE40_Draw use
                # the same register-destination form of SBB, encoded as db.
                playback, = [r for r in parts if r['source'] == 'game_playback_handlers'
                             and r['bindings'].get('PART') == 6]
                counts = assemble_audit(nasm, scratch, playback['source'], playback['bindings'])
                self.assertEqual(counts['assembly'], 2623 if target == 'update' else 2607)


if __name__ == '__main__':
    unittest.main()
