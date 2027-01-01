"""Pin menu hit tests, signed digit handling and all direct callers."""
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


class MenuProbeTests(unittest.TestCase):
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

    def verify(self, target, name, address, size, hashes, incoming, calls):
        parts = self.layout[target]
        entry = 'probe_' if name == 'probe' else 'tag_number_'
        section, = [p for p in parts if p['address'] == address]
        placement = self.units[name]['targets'][target]
        self.assertEqual((placement['source'], placement['address']), (section['source'], address))
        self.assertEqual(section['size'], size)
        self.assertEqual(placement['instruction_ranges'], [[0, size]])
        binding = placement['bindings']
        self.assertEqual(binding[entry], [1, address - 0x10000])
        for unit in self.units.values():
            if target not in unit['targets'] or not unit['source'].startswith('game/'):
                continue
            other = unit['targets'][target]['bindings']
            for key in other.keys() & binding.keys():
                self.assertEqual(other[key], binding[key], (unit['name'], key))

        image = self.read(target, section)
        self.assertEqual(sha256(image).hexdigest(), hashes[0])
        sites = section['relocations']
        serial = json.dumps([address, size, sites], separators=(',', ':'))
        self.assertEqual(len(sites), 92 if name == 'probe' else 6)
        self.assertEqual(sha256(serial.encode()).hexdigest(), hashes[1])
        audit = assemble_audit(self.nasm, self.tmp, section['source'], section['bindings'])
        self.assertEqual(dict(audit), {'assembly': size})
        if name != 'tagnumu':
            pad, = [p for p in parts if p['address'] == address + size]
            self.assertEqual(pad['size'], 14 if name == 'probe' else 8)
            self.assertEqual(pad['relocations'], [])
            padding = assemble_audit(self.nasm, self.tmp, pad['source'], pad['bindings'])
            self.assertEqual(dict(padding), {'data_or_padding': pad['size']})

        def transfer(pc, symbol):
            src, = [p for p in parts if p['address'] <= pc < p['address'] + p['size']]
            raw = self.read(target, src)
            off = pc - src['address']
            self.assertEqual(raw[off], 0xe8)
            disp, = struct.unpack_from('<i', raw, off + 1)
            self.assertEqual(binding[symbol], [1, pc + 5 + disp - 0x10000])

        self.assertEqual(len(incoming), 24 if name == 'probe' else 40)
        for pc in incoming:
            transfer(pc, entry)
        for symbol, offsets in calls.items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_tagnum_retail(self):
        self.verify('retail-1.0', 'tagnum', 0x40e60, 280, (
            '83894957adf44005b11c03f83e0f6df4b2490d9277947d149e45989bebb589ce',
            '5aa397606d19d8aec5fab0a5efd7d55433b69e0849d4e64b598a94478523b08f',
        ), (
            0x16ffc, 0x17153, 0x3ed42, 0x3ed54, 0x3ed69, 0x3ed7e, 0x3eefe, 0x3ef10,
            0x3ef25, 0x3ef3a, 0x3efa7, 0x3efb9, 0x3efce, 0x3efe3, 0x3eff8, 0x3f064,
            0x3f08a, 0x42480, 0x43753, 0x4385b, 0x4396e, 0x43a81, 0x43b97, 0x43bc6,
            0x43beb, 0x43c02, 0x43e82, 0x43eb1, 0x43ed5, 0x43eec, 0x49b08, 0x49b1f,
            0x49cc2, 0x49cd9, 0x49e6d, 0x49e84, 0x4a01b, 0x4a032, 0x4a1c9, 0x4a1e0,
        ), {
            'rotatesprite_': (0x54, 0xfd),
        })

    def test_probe_retail(self):
        self.verify('retail-1.0', 'probe', 0x40f80, 1666, (
            '4556fb3f54bf912b45010bae12fec2a13b6f609c1ea7cf12e619aac03d5e1c8a',
            '7357e7abaf966c200858aab8d63614eeea7d6bb05c7e33f9dfc1b29582fdc93c',
        ), (
            0x426d6, 0x428c9, 0x42c78, 0x42d45, 0x42f8b, 0x430f5, 0x431d2, 0x434cf,
            0x435da, 0x43671, 0x4376c, 0x43874, 0x43987, 0x43a9a, 0x43c4d, 0x43f37,
            0x44135, 0x441f6, 0x44734, 0x45199, 0x4570f, 0x4585e, 0x45baf, 0x45e47,
        ), {
            'CONTROL_GetMouseSensitivity_': (0x3,),
            'MOUSE_GetPosition_': (0x30,),
            'menutextc_': (0x645,),
            'KB_FlushKeyboardQueue_': (0x64a,),
        })

    def test_tagnumu_update(self):
        self.verify('update', 'tagnumu', 0x3e190, 352, (
            '6f3e9fc3427e48c4df88903b6b74ba7d80bf7fe90b25f2fb6a69eb7ffa2bd561',
            '94e275744c4388e38d759f06677b0a7df7235342df60ef428698dc40e442a4b7',
        ), (
            0x17236, 0x17376, 0x2cd93, 0x3c072, 0x3c084, 0x3c099, 0x3c0ae, 0x3c22e,
            0x3c240, 0x3c255, 0x3c26a, 0x3c2d7, 0x3c2e9, 0x3c2fe, 0x3c313, 0x3c328,
            0x3c394, 0x3c3ba, 0x40a8c, 0x40b94, 0x40ca7, 0x40dba, 0x40ed0, 0x40eff,
            0x40f24, 0x40f3b, 0x411bc, 0x411eb, 0x4120f, 0x41226, 0x46fbc, 0x46fd3,
            0x4719f, 0x471b6, 0x4737a, 0x47391, 0x47532, 0x47549, 0x476ee, 0x47705,
        ), {
            'rotatesprite_': (0x57, 0x86, 0x145),
            'integer_abs_': (0xa5, 0xf6),
        })

    def test_probe_update(self):
        self.verify('update', 'probe', 0x3e2f0, 1666, (
            'f1c6a10dbff9dd970bfc2689e9c1a00329409111c2097af81e73d0fca1855d2e',
            'f798dd47fba975325046685b9e3d18eeec99c3e97d045691c5589d0d5062f450',
        ), (
            0x3fa11, 0x3fc04, 0x3ffb2, 0x4007f, 0x402c4, 0x4042e, 0x4050b, 0x40808,
            0x40913, 0x409aa, 0x40aa5, 0x40bad, 0x40cc0, 0x40dd3, 0x40f86, 0x41271,
            0x41470, 0x41531, 0x41a6f, 0x424d1, 0x42c3b, 0x42d8a, 0x430db, 0x43373,
        ), {
            'CONTROL_GetMouseSensitivity_': (0x3,),
            'MOUSE_GetPosition_': (0x30,),
            'menutextc_': (0x645,),
            'KB_FlushKeyboardQueue_': (0x64a,),
        })


if __name__ == '__main__':
    unittest.main()
