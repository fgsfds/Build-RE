"""Pin both large menu text routines and the shared renderer return."""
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


class MenuTextTests(unittest.TestCase):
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


    def verify(self, target, address, incoming, code_hash, sites_hash):
        parts = self.layout[target]
        sections = [p for p in parts if p['source'] == 'game_ui_text']
        before, text, after = sections
        image = self.read(target, text)
        place = self.units['menutext']['targets'][target]
        self.assertEqual((text['address'], text['size'], place['address']), (address, 789, address))
        self.assertEqual(sha256(image).hexdigest(), code_hash)
        sites = text['relocations']
        self.assertEqual(len(sites), 12)
        serial = json.dumps([address, 789, sites], separators=(',', ':'))
        self.assertEqual(sha256(serial.encode()).hexdigest(), sites_hash)
        bindings = {k: v for part in sections for k, v in part['bindings'].items()
                    if k not in ('START_ADDRESS', 'PART')}
        bindings['START_ADDRESS'] = hex(before['address'])
        full = build_epb.assemble(self.nasm, self.tmp, 'game_ui_text', bindings)
        self.assertEqual(full, b''.join(self.read(target, p) for p in sections))

        def transfer(pc, dest, op=b'\xe8'):
            src, = [p for p in parts if p['address'] <= pc < p['address'] + p['size']]
            raw = self.read(target, src)
            off = pc - src['address']
            self.assertEqual(raw[off:off + len(op)], op)
            disp, = struct.unpack_from('<i', raw, off + len(op))
            self.assertEqual(pc + len(op) + 4 + disp, dest)

        for pc in incoming:
            transfer(pc, address)
        for offset, name in ((0x79, 'toupper_'), (0x209, 'toupper_'), (0x2f5, 'rotatesprite_')):
            transfer(address + offset, 0x10000 + place['bindings'][name][1])
        # The next renderer returns through this routine's final eleven bytes.
        transfer(address + 0x4de, address + 778, b'\x0f\x84')
        self.assertEqual(image[778:].hex(), '89f883c40c5d5f5ec20400')

    def test_retail(self):
        self.verify(
            'retail-1.0', 0x41610, (
                0x17a93, 0x220f0, 0x2525b, 0x25273, 0x2528b, 0x252a3, 0x252c0, 0x25aec,
                0x25b04, 0x25d9d, 0x25db5, 0x3f7da, 0x4294c, 0x42df8, 0x433db, 0x433f3,
                0x4341e, 0x43433, 0x43448, 0x43460, 0x43475, 0x434a7, 0x4411c, 0x441af,
                0x44327, 0x44352, 0x44392, 0x443aa, 0x443bf, 0x443d4, 0x443e9, 0x4442f,
                0x444be, 0x4450e, 0x44563, 0x445aa, 0x445d7, 0x445ef, 0x44607, 0x44649,
                0x4467b, 0x446f6, 0x4496c, 0x449dd, 0x44a02, 0x44a36, 0x44af9, 0x44b3f,
                0x44c2b, 0x44c5e, 0x44c92, 0x44cf7, 0x44d5c, 0x44ed9, 0x4529d, 0x45340,
                0x45932, 0x45a28, 0x45e30, 0x463a6, 0x463d4, 0x46402, 0x46417, 0x46440,
                0x46473, 0x46499, 0x464ce, 0x52ab5,
            ),
            'a9b45a3dc6668adaa40e8b2b0cdae8d0d43f734c78a17a5a0d5df30811e9fc48',
            '0c5517a31ad9634e8ee85eacf1d51b52edf70017cc35876fd8c4073c73aa034a')

    def test_update(self):
        self.verify(
            'update', 0x3e980, (
                0x17d83, 0x22440, 0x2559b, 0x255b3, 0x255cb, 0x255e3, 0x25600, 0x25e2c,
                0x25e44, 0x260dd, 0x260f5, 0x3cb0a, 0x3fc87, 0x40132, 0x40714, 0x4072c,
                0x40757, 0x4076c, 0x40781, 0x40799, 0x407ae, 0x407e0, 0x41457, 0x414ea,
                0x41662, 0x4168d, 0x416cd, 0x416e5, 0x416fa, 0x4170f, 0x41724, 0x4176a,
                0x417f9, 0x41849, 0x4189e, 0x418e5, 0x41912, 0x4192a, 0x41942, 0x41984,
                0x419b6, 0x41a31, 0x41ca7, 0x41d18, 0x41d3d, 0x41d71, 0x41e30, 0x41e77,
                0x41f60, 0x41f94, 0x41fc8, 0x4202e, 0x42094, 0x42212, 0x425d5, 0x42678,
                0x42e5e, 0x42f54, 0x4335c, 0x438d3, 0x43901, 0x4392f, 0x43944, 0x4396d,
                0x439a0, 0x439c6, 0x439fb,
            ),
            'fe23575a7dd55cd6ea7286956e967f0e356aa2363d25f618a675648517653bbb',
            '66c63322b124bb273e47923fabb3b78880325e2876cd02a54dabd0b60e362338')


if __name__ == '__main__':
    unittest.main()
