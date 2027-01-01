"""Check the cache boundary, public entries, callers, and ordered loader operands."""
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


class PrecacheTests(unittest.TestCase):
    def setUp(self):
        self.scratch = TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.tmp = Path(self.scratch.name)
        self.nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        self.layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        self.units = {u['name']: u for u in registrations()}
        self.cache = {}

    def read(self, target, section):
        key = target, section['address']
        if key not in self.cache:
            self.cache[key] = build_epb.assemble(self.nasm, self.tmp, section['source'],
                                                 section['bindings'])
        return self.cache[key]

    def verify(self, target, start, address, hashes, incoming):
        parts = self.layout[target]
        cache, = [p for p in parts if p['address'] == address]
        pad, = [p for p in parts if p['address'] == address + 3323]
        self.assertEqual((cache['size'], pad['size'], pad['relocations']), (3323, 5, []))
        self.assertEqual(assemble_audit(self.nasm, self.tmp, pad['source'], pad['bindings']),
                         {'data_or_padding': 5})

        # Reassemble the pre-split player section in one pass.
        old = build_epb.assemble(self.nasm, self.tmp, cache['source'], dict(
            cache['bindings'], START_ADDRESS=hex(start), PART=2))
        joined = b''.join(self.read(target, p) for p in parts
                          if start <= p['address'] < address + 3328)
        self.assertEqual(joined, old)
        self.assertEqual(sha256(old).hexdigest(), hashes[0])
        image = self.read(target, cache)
        self.assertEqual(sha256(image).hexdigest(), hashes[1])
        sites = cache['relocations']
        serial = json.dumps([address, len(image), sites], separators=(',', ':'))
        self.assertEqual((len(sites), sha256(serial.encode()).hexdigest()), (131, hashes[2]))

        placement = self.units['precache']['targets'][target]
        self.assertEqual((placement['source'], placement['address']), (cache['source'], address))
        binding = placement['bindings']
        names = ('tloadtile_', 'cachespritenum_', 'cachegoodsprites_', 'getsound_',
                 'precachenecessarysounds_', 'cacheit_', 'xyzmirror_', 'vscrn_')
        offsets = (0, 32, 1536, 2064, 2304, 2368, 2864, 3040)
        lengths = (26, 1493, 525, 240, 64, 494, 172, 283)
        self.assertEqual(placement['instruction_ranges'], [list(p) for p in zip(offsets, lengths)])
        for symbol, off, n in zip(names, offsets, lengths, strict=True):
            self.assertEqual(binding[symbol], [1, address + off - 0x10000])
            self.assertEqual(image[off + n - 1], 0xc3)
        for unit in self.units.values():
            if target not in unit['targets'] or not unit['source'].startswith('game/'):
                continue
            other = unit['targets'][target]['bindings']
            for key in other.keys() & binding.keys():
                self.assertEqual(other[key], binding[key], (unit['name'], key))

        audit = assemble_audit(self.nasm, self.tmp, cache['source'], cache['bindings'])
        self.assertEqual((audit['assembly'], audit['data_or_padding']), (3297, 26))
        spans = placement['inline_assembly']['ranges']
        for span, off, n in zip(spans, (0xaeb, 0xc3d, 0xcc1, 0xcd2), (61, 4, 4, 4), strict=True):
            self.assertEqual(span['offset'], off)
            self.assertEqual(image[off:off + n], bytes.fromhex(span['bytes']))
        self.assertEqual(dict(retained_counts(placement, {'authored_inline_assembly': 73})), {
            'src/game/mapclear.h:clearbufbyte': 61, 'src/game/actscale.h:scale': 12,
        })

        def transfer(pc, symbol):
            src, = [p for p in parts if p['address'] <= pc < p['address'] + p['size']]
            raw = self.read(target, src)
            off = pc - src['address']
            self.assertEqual(raw[off], 0xe8)
            disp, = struct.unpack_from('<i', raw, off + 1)
            self.assertEqual(binding[symbol], [1, pc + 5 + disp - 0x10000])

        for symbol, addresses in incoming.items():
            for pc in addresses:
                transfer(pc, symbol)
        calls = {
            'badguy_': (0x38,),
            'tloadtile_': (
                0x332, 0x346, 0x36f, 0x383, 0x3ac, 0x3c0, 0x42f, 0x450,
                0x487, 0x51e, 0x566, 0x5d0, 0x618, 0x634, 0x64d, 0x664,
                0x678, 0x699, 0x6ba, 0x6db, 0x6fc, 0x71d, 0x73e, 0x75f,
                0x776, 0x78a, 0x7a1, 0x7b5, 0x7d6, 0x7fe, 0x981, 0x9a5,
                0x9d9, 0xa02, 0xa1d, 0xa27,
            ),
            'kopen4load_': (0x85b,),
            'kfilelength_': (0x870,),
            'allocache_': (0x8d5,),
            'kread_': (0x8eb,),
            'kclose_': (0x8f3,),
            'getpackets_': (0x926, 0xad2),
            'getsound_': (0x930,),
            'precachenecessarysounds_': (0x945,),
            'cachegoodsprites_': (0x94a,),
            'cachespritenum_': (0xa73,),
            'loadtile_': (0xac8, 0xb43),
            'setviewtotile_': (0xb63,),
            'drawrooms_': (0xb94,),
            'animatesprites_': (0xbb9,),
            'drawmasks_': (0xbc6,),
            'setviewback_': (0xbcb,),
            'squarerotatetile_': (0xbd2,),
            'flushperms_': (0xc15,),
            'setview_': (0xcde,),
        }
        for symbol, offsets in calls.items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.verify('retail-1.0', 0x4b214, 0x4fe50, (
            '8c807c76fe79d0bb77f077d3bd6a8f09ed4dc6e83c7509dccb50bb890ab4d5a0',
            '9912cedd24eb7f383470bf718ddd40fb0c3d58b544eb85c4ff1134888698d4cd',
            '617d893dd21788c797cd2ea6cc348f0562a11bc94ac166a268b48eaa22a82f49',
        ), {
            'vscrn_': (
                0x1741d, 0x178bd, 0x20abb, 0x20b79, 0x22158, 0x2227a, 0x24704, 0x3f7c4,
                0x40113, 0x42425, 0x464f7, 0x529fb, 0x52e28, 0x5317e,
            ),
            'cacheit_': (0x40076, 0x52f88),
            'tloadtile_': (0x51745, 0x51d6b, 0x51e39),
            'xyzmirror_': (0x53d8e,),
        })

    def test_update(self):
        self.verify('update', 0x48804, 0x4d1b0, (
            'fb8cda575055ca5f4041e60c5be9d684f9a39f7e486fd844ce12cfdc07c921c5',
            '6c7d1349029bb9b182740ae7b2ab98641a6460776ede6d80f4a78ed2f1096afb',
            '220e2a09dd2705213a7fe9ce847d748e729fd177e0bde30d1101271b12a33f59',
        ), {
            'vscrn_': (
                0x1770d, 0x17bad, 0x20e2b, 0x20ee9, 0x2249b, 0x225bf, 0x24a44, 0x3caf4,
                0x3d443, 0x3f795, 0x43a24, 0x4fdac, 0x4fdc0, 0x4fe28, 0x501c8, 0x50523,
            ),
            'cacheit_': (0x3d3a6, 0x5032d),
            'tloadtile_': (0x4eaf5, 0x4f11b, 0x4f1e9),
            'xyzmirror_': (0x5113e,),
        })


if __name__ == '__main__':
    unittest.main()
