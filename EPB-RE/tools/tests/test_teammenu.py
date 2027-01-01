"""Pin the team menu, gun dispatch, menu transfers and ordered loader sites."""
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


class TeamMenuTests(unittest.TestCase):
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


    def verify(self, target, address, hashes, callers):
        parts = self.layout[target]
        sections = sorted((p for p in parts if p['source'] == 'game_player_input_helpers'),
                          key=lambda p: p['address'])
        menu = sections[0]
        placement = self.units['teammenu']['targets'][target]
        self.assertEqual((placement['source'], placement['address']), (menu['source'], address))
        self.assertEqual((menu['address'], menu['size']), (address, 2353))
        binding = placement['bindings']
        for unit in self.units.values():
            if target not in unit['targets'] or not unit['source'].startswith('game/'):
                continue
            other = unit['targets'][target]['bindings']
            for key in other.keys() & binding.keys():
                if not key.startswith('@segment:'):
                    self.assertEqual(other[key], binding[key], (unit['name'], key))

        # Rejoin the old boundaries. The menu starts after a short stub
        # and contains an internal pointer table between two entries.
        stub, = [p for p in parts if p['address'] == address - 40]
        self.assertEqual(stub['size'], 40)
        defs = {k: v for p in sections for k, v in p['bindings'].items()
                if k not in ('START_ADDRESS', 'PART')}
        defs['START_ADDRESS'] = hex(address)
        full = build_epb.assemble(self.nasm, self.tmp, menu['source'], defs)
        self.assertEqual(full, b''.join(self.read(target, p) for p in sections))
        self.assertEqual(sha256(self.read(target, stub) + full).hexdigest(), hashes[2])
        image = self.read(target, menu)
        self.assertEqual(sha256(image).hexdigest(), hashes[0])
        sites = menu['relocations']
        serial = json.dumps([address, len(image), sites], separators=(',', ':'))
        self.assertEqual((len(sites), sha256(serial.encode()).hexdigest()), (87, hashes[1]))
        for i, entry in enumerate(struct.unpack_from('<4I', image, 288)):
            self.assertEqual(entry + 0x10000, address + 416 + 7 * i)
            self.assertIn([288 + 4 * i, 7, 16, 1, entry], sites)
        self.assertIn([412, 7, 16, 1, address + 288 - 0x10000], sites)

        expected = [
            [0, 127], [128, 158], [304, 228], [544, 193], [752, 174], [928, 119],
            [1056, 155], [1216, 48], [1264, 48], [1312, 105], [1424, 105], [1536, 63],
            [1600, 32], [1632, 52], [1696, 313], [2016, 337],
        ]
        self.assertEqual(placement['instruction_ranges'], expected)
        audit = assemble_audit(self.nasm, self.tmp, menu['source'], menu['bindings'])
        self.assertEqual((audit['assembly'], audit['data_or_padding']), (2257, 96))
        span, = placement['inline_assembly']['ranges']
        off = span['offset']
        self.assertEqual(image[off:off+6], bytes.fromhex('85c07902f7d8'))
        self.assertEqual(dict(retained_counts(placement, {'authored_inline_assembly': 6})),
                         {'src/game/actabs.h:klabs': 6})

        def transfer(pc, symbol):
            src, = [p for p in parts if p['address'] <= pc < p['address'] + p['size']]
            raw = self.read(target, src)
            off = pc - src['address']
            self.assertEqual(raw[off], 0xe8)
            disp, = struct.unpack_from('<i', raw, off + 1)
            self.assertEqual(binding[symbol], [1, pc + 5 + disp - 0x10000])

        entries = ('setup_roster_rows_', 'draw_roster_rows_', 'draw_guns_', 'draw_roster_',
                   'draw_reserves_', 'draw_surplus_', 'buy_gun_', 'reset_stat2_', 'reset_stat0_',
                   'adjust_stat2_', 'adjust_stat0_', 'find_member_', 'cmenu_', 'savetemp_',
                   'getangplayers_', 'loadpheader_')
        for symbol, (off, _) in zip(entries, expected):
            self.assertEqual(binding[symbol], [1, address + off - 0x10000])
        for symbol, sites in callers.items():
            for pc in sites:
                transfer(pc, symbol)
        calls = {
            'menutextc_': (0xb0, 0x170, 0x1c2, 0x267, 0x315, 0x3ba, 0x3f6),
            'tag_number_': (
                0xc2, 0xd4, 0xe9, 0xfe, 0x27e, 0x290, 0x2a5, 0x2ba,
                0x327, 0x339, 0x34e, 0x363, 0x378, 0x3e4, 0x40a,
            ),
            'draw_surplus_': (0x206,),
            'fopen_': (0x66d,),
            'fwrite_': (0x683,),
            'fclose_': (0x68a,),
            'getangle_': (0x714,),
            'rotatesprite_': (0x7b6,),
            'kopen4load_': (0x7fe,),
            'kdfread_': (0x826, 0x87c, 0x892, 0x8a7, 0x8bc, 0x8cf, 0x91a),
            'FTA_': (0x856,),
            'kclose_': (0x85d, 0x921),
            'allocache_': (0x8ec,),
        }
        for symbol, offsets in calls.items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.verify('retail-1.0', 0x3ec80, (
            '6b8b87466f6a931c65913f6be2d0614e3ac436a0b695373fdbd2795be31d1e7a',
            '07a37fde04ebd85671f6c96057739aa9c199c6086c19ad1509deb4db5ec3c764',
            '2628cc4ac8973d64cc0ec8142f02f0a5451ac5408e7bbf0537cffddc0ec39274',
        ), {
            'cmenu_': (
                0x17987, 0x20a0c, 0x222c8, 0x3c9e0, 0x42c33, 0x42cb9, 0x42f35, 0x42f6e,
                0x42fa0, 0x430ed, 0x4319a, 0x431b1, 0x43225, 0x43236, 0x43283, 0x432cc,
                0x432e7, 0x43304, 0x4332d, 0x43345, 0x433a8, 0x434fd, 0x4350c, 0x4351b,
                0x43538, 0x43603, 0x43612, 0x4368d, 0x437df, 0x438f2, 0x43a05, 0x43b18,
                0x43e03, 0x440b4, 0x4415e, 0x4422e, 0x442be, 0x447b8, 0x44de2, 0x44e3d,
                0x4501b, 0x45402, 0x4562e, 0x4563e, 0x4584b, 0x459a3, 0x459d3, 0x45bc1,
                0x45e94, 0x45ea0,
            ),
            'draw_roster_': (0x43567,),
            'draw_reserves_': (0x4358f,),
            'draw_guns_': (0x4363f,),
            'buy_gun_': (0x437a2, 0x438b5, 0x439c8, 0x43adb),
            'reset_stat2_': (0x43d50,),
            'reset_stat0_': (0x44030,),
            'savetemp_': (0x44e0e,),
            'loadpheader_': (0x451f4, 0x452e4),
        })

    def test_update(self):
        self.verify('update', 0x3bfb0, (
            'b223d243f77a01c859faa1128e66fcb69ee96fa3c71b24df7dfd5ff3d0bbf104',
            '90da88dff935ce8f29c70efc53acef2b693975e921705af7653560eb1b2fe5c5',
            '58e7f6ded5154eff1186c257aff5008940801122120e6334418c9a1cc9ecff2c',
        ), {
            'cmenu_': (
                0x172b8, 0x1743f, 0x17544, 0x17c77, 0x20d7c, 0x22610, 0x2ce2e, 0x2cf62,
                0x39cec, 0x3ff6f, 0x3fff3, 0x4026e, 0x402a7, 0x402d9, 0x40426, 0x404d3,
                0x404ea, 0x4055e, 0x4056f, 0x405bc, 0x40605, 0x40620, 0x4063d, 0x40666,
                0x4067e, 0x406e1, 0x40836, 0x40845, 0x40854, 0x40871, 0x4093c, 0x4094b,
                0x409c6, 0x40b18, 0x40c2b, 0x40d3e, 0x40e51, 0x4113d, 0x413ef, 0x41499,
                0x41569, 0x415f9, 0x41af3, 0x42120, 0x42176, 0x42353, 0x4273a, 0x42975,
                0x42985, 0x42ab9, 0x42d77, 0x42ecf, 0x42eff, 0x430ed, 0x433be, 0x433ca,
            ),
            'draw_roster_': (0x408a0,),
            'draw_reserves_': (0x408c8,),
            'draw_guns_': (0x40978,),
            'buy_gun_': (0x40adb, 0x40bee, 0x40d01, 0x40e14),
            'reset_stat2_': (0x4108a,),
            'reset_stat0_': (0x4136b,),
            'savetemp_': (0x42147,),
            'loadpheader_': (0x4252c, 0x4261c),
        })


if __name__ == '__main__':
    unittest.main()
