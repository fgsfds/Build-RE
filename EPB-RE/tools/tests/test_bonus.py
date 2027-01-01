"""Verify the bonus and update actor objects and their original assembly controls."""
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


class BonusTests(unittest.TestCase):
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

    def verify(self, target, name, address, hashes, incoming):
        layout = self.layout[target]
        controls = {
            'bonus': (6060, 4, 269, [('dobonus_', 64, 5996)]),
            'moveactu': (152, 8, 4, [('moveactors_', 0, 152)]),
        }
        size, suffix, records, functions = controls[name]
        body, = [p for p in layout if p['address'] == address]
        self.assertEqual(body['size'], size)
        placement = self.units[name]['targets'][target]
        self.assertEqual((placement['source'], placement['address']), (body['source'], address))
        binding = placement['bindings']
        args = body['bindings']
        image = self.read(target, body)
        self.assertEqual(sha256(image).hexdigest(), hashes[0])
        sites = body['relocations']
        serial = json.dumps([address, size, sites], separators=(',', ':'))
        self.assertEqual((len(sites), sha256(serial.encode()).hexdigest()), (records, hashes[1]))

        def assemble(source, **values):
            return build_epb.assemble(self.nasm, self.tmp, source, values)

        combined = image
        if suffix:
            pad, = [p for p in layout if p['address'] == address + size]
            self.assertEqual((pad['size'], pad['relocations']), (suffix, []))
            self.assertEqual(assemble_audit(self.nasm, self.tmp, pad['source'], pad['bindings']),
                             {'data_or_padding': suffix})
            combined += self.read(target, pad)

        if name == 'bonus':
            table = assemble('game_menu_table', MENU_SHIFT=args['MENU_SHIFT'])
            original = dict(args, PART=0, START_ADDRESS=hex(address + 56))
            parts = [table, assemble(body['source'], **original)]
        else:
            parts = [assemble(body['source'], **dict(args, PART=0))]
        self.assertEqual([sha256(b).hexdigest() for b in parts], hashes[2:])
        self.assertEqual(b''.join(parts), combined)

        self.assertEqual(placement['instruction_ranges'], [[p, n] for _, p, n in functions])
        for symbol, off, n in functions:
            self.assertEqual(binding[symbol], [1, address + off - 0x10000])
            self.assertEqual(image[off + n - 1], 0xc3)
        for unit in self.units.values():
            if target not in unit['targets'] or not unit['source'].startswith('game/'):
                continue
            other = unit['targets'][target]['bindings']
            for symbol in other.keys() & binding.keys():
                if not symbol.startswith('@segment:'):
                    self.assertEqual(other[symbol], binding[symbol], (unit['name'], symbol))

        audit = assemble_audit(self.nasm, self.tmp, body['source'], args)
        code = sum(n for _, _, n in functions)
        self.assertEqual((audit['assembly'], audit['data_or_padding']), (code, size - code))

        # Each switch uses CS-relative entries relocated in object 1.
        tables = {
            'bonus': [
                (0x10c, 0x0, (
                    0x114, 0x4df, 0x802, 0x5fe,
                )),
                (0x10a2, 0x10, (
                    0x10aa, 0x10ef, 0x1121, 0x1121, 0x10ef, 0x10ef,
                )),
                (0x10c8, 0x28, (
                    0x10d0, 0x10d7, 0x10de, 0x10e5,
                )),
            ],
        }
        pointers = []
        if name == 'bonus':
            # Fixed motion data are read-only objects in the code segment.
            for site, symbol, offset in [(93, '_bonus_breath', 0x100), (107, '_bonus_motion', 0x150)]:
                self.assertEqual(binding[symbol], [1, offset])
                self.assertEqual(struct.unpack_from('<I', image, site)[0], offset)
                pointers.append([site, 7, 0, 1, offset])
        for pc, offset, targets in tables.get(name, []):
            base = address - 0x10000
            self.assertEqual(binding['@segment:_TEXT'], [1, base])
            self.assertEqual(image[pc:pc + 3], bytes.fromhex('2eff24'))
            for site, dest in [(pc + 4, offset)] + [
                    (offset + 4 * i, t) for i, t in enumerate(targets)]:
                pointer = base + dest
                self.assertEqual(struct.unpack_from('<I', image, site)[0], pointer)
                pointers.append([site, 7, 16 if pointer > 65535 else 0, 1, pointer])
        self.assertEqual([r for r in sites if r[3] == 1], sorted(pointers))

        def transfer(pc, symbol):
            src, = [p for p in layout if p['address'] <= pc < p['address'] + p['size']]
            raw = self.read(target, src)
            off = pc - src['address']
            self.assertEqual(raw[off], 0xe8)
            disp, = struct.unpack_from('<i', raw, off + 1)
            self.assertEqual(binding[symbol], [1, pc + 5 + disp - 0x10000])

        for symbol, addresses in incoming.items():
            for pc in addresses:
                transfer(pc, symbol)
        calls = {
            'bonus': {
                'palto_': (
                    0x80, 0x190, 0x422, 0x497, 0x4bf, 0x530, 0x5bc, 0x5ed,
                    0x6cc, 0x765, 0x794, 0x7e9, 0x82c, 0xe69, 0xece, 0xff1,
                ),
                'setview_': (0xa0, 0x54e, 0x610),
                'clearview_': (
                    0xa7, 0x124, 0x1a9, 0x4e6, 0x50f, 0x61c, 0x64a, 0x665,
                    0x67b, 0x6d8, 0x7a9, 0x7d9, 0x809, 0x870, 0x996,
                ),
                'nextpage_': (
                    0xac, 0x158, 0x403, 0x487, 0x4eb, 0x514, 0x5ac, 0x621,
                    0x64f, 0x66a, 0x680, 0x755, 0x7ae, 0x7de, 0x80e, 0x875,
                    0xe4b, 0xfd0, 0x1795,
                ),
                'flushperms_': (0xb1,),
                'FX_StopAllSounds_': (0xb6, 0x4d0, 0x685, 0x7ee, 0x87a, 0x985, 0x9d0),
                'clearsoundlocks_': (0xbb, 0x4d5, 0x68a, 0x7f3, 0x87f, 0x98a, 0x9d5),
                'FX_SetReverb_': (0xc2,),
                'rotatesprite_': (
                    0x153, 0x1dc, 0x2ab, 0x316, 0x3ec, 0x482, 0x5a7, 0xa38,
                    0xa6b, 0xa9e, 0xf4b, 0x105f, 0x115b, 0x11fc,
                ),
                'KB_FlushKeyboardQueue_': (
                    0x19b, 0x42e, 0x508, 0x553, 0x62f, 0x699, 0x772, 0x7bd,
                    0x7f8, 0x846, 0x961, 0x98f, 0x9c0, 0xe74, 0xfd5, 0x1772,
                ),
                'sound_': (
                    0x262, 0x26e, 0x332, 0x3a6, 0x51e, 0x694, 0x8b2, 0x8d9,
                    0x900, 0x927, 0x94a, 0xa0b, 0xfcb, 0x10b5, 0x10ea, 0x12e2,
                    0x14af, 0x14d0, 0x1619,
                ),
                'getpackets_': (
                    0x3fe, 0x4ab, 0x5d0, 0x780, 0x7cb, 0x867, 0x8c0, 0x8e7,
                    0x90e, 0x935, 0x958, 0x97e, 0xe82,
                ),
                'KB_KeyWaiting_': (
                    0x408, 0x4a2, 0x5c7, 0x777, 0x7c2, 0x8a0, 0x8c7, 0x8ee,
                    0x915, 0x93c, 0x96c, 0xe79, 0x1733,
                ),
                'MUSIC_StopSong_': (0x4cb, 0x4df, 0x615, 0x802, 0x9cb),
                'playanm_': (0x503, 0x63e, 0x659, 0x674, 0x7b8, 0x841, 0x88e),
                'menutext_': (0x6eb, 0x703, 0x71b, 0x733, 0x750, 0xf7c, 0xf94, 0x122d, 0x1245),
                'game_text_': (
                    0xab6, 0xaea, 0xb02, 0xfaf, 0x1260, 0x1288, 0x12a0, 0x12b8,
                    0x1365, 0x13e4, 0x145e, 0x1486, 0x149e, 0x151e, 0x15b1, 0x15d9,
                    0x15f1, 0x1667, 0x170c,
                ),
                'mini_text_': (0xb24, 0xb6a, 0xbb9, 0xbf0, 0xc69, 0xcd6, 0xd82, 0xe18, 0xe46),
                'sprintf_': (
                    0xb3e, 0xb9d, 0xc4f, 0xcbc, 0xd28, 0xd69, 0xdec, 0x134a,
                    0x13c9, 0x1443, 0x1503, 0x1536, 0x1596, 0x164c, 0x16b0, 0x16f1,
                ),
                'sendscore_': (0xd35,),
                'screencapture_': (0xea1, 0x175c),
                'rand_': (0x10ba,),
            },
            'moveactu': {
                'deletesprite_': (0x3e,),
                'findplayer_': (0x75,),
                'execute_': (0x84,),
            },
        }
        for symbol, offsets in calls[name].items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.verify('retail-1.0', 'bonus', 0x24b70, [
            'fb41500b348705aa293cc8f4703b4093c22e7678583e843295d3bb7ff3c4c634',
            '20fe10b861559af37444ff7a3b17c2b33405144a2ddfcc6a85be9b5a3f16458f',
            '9afada9c62fe4a157018ab76becb46f872a1619aff22fad0b69a0f9d33e43574',
            'f6102a1aad3296913381d39482b946e25cf1eed91522e73e102e9b777f0328fe',
        ], {
            'dobonus_': (0x22287, 0x51fa8),
        })

    def test_update(self):
        self.verify('update', 'bonus', 0x24eb0, [
            '4ecea4cc3224cd3d901f3e1e49520cc0b929d771b5e28e6dc01e788ea49525a8',
            '3288a516c8f84f6e0f73a6e84e3978866e0c3d92c23d407776d2a20fef4b8632',
            'a652d0b40ed968fbd8aa782ace4dd18eb7cc2b27bc64aa0843827ad2ee4a2f27',
            'c60aafe4037500924ad2c402c797c44b48d9aa53d03a7adb11ce93ad50d8f9aa',
        ], {
            'dobonus_': (0x225cc, 0x4f358),
        })
        self.verify('update', 'moveactu', 0x2e130, [
            'ee72e57171765a20936e209560c9431ef05390174df69715ae474fd5394afa1f',
            '551ccebd2877255fcc41e10aa40f7782b178e01b2869564f024e8c363523ca5b',
            'ccec21e9d46a40f115b3905cc1233b56f02fbec3a932d960a14552daf09ed303',
        ], {
            'moveactors_': (0x24bfe,),
        })


if __name__ == '__main__':
    unittest.main()
