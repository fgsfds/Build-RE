"""Pin both save entries, file transfers, pointer rebasing and ordered loader sites."""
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


class SaveGameTests(unittest.TestCase):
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
        head, gap, saved, padding = sections[:4]
        placement = self.units['savegame']['targets'][target]
        self.assertEqual((placement['source'], placement['address']), (saved['source'], address))
        self.assertEqual((saved['address'], saved['size']), (address, 6291))
        binding = placement['bindings']
        for unit in self.units.values():
            if target not in unit['targets'] or not unit['source'].startswith('game/'):
                continue
            other = unit['targets'][target]['bindings']
            for key in other.keys() & binding.keys():
                if not key.startswith('@segment:'):
                    self.assertEqual(other[key], binding[key], (unit['name'], key))

        self.assertEqual((gap['address'], gap['size'], gap['relocations']), (address - 15, 15, []))
        self.assertEqual((padding['address'], padding['size'], padding['relocations']),
                         (address + 6291, 13, []))
        defs = {k: v for p in sections for k, v in p['bindings'].items()
                if k not in ('START_ADDRESS', 'PART')}
        defs['START_ADDRESS'] = hex(head['address'])
        full = build_epb.assemble(self.nasm, self.tmp, saved['source'], defs)
        self.assertEqual(full, b''.join(self.read(target, p) for p in sections))
        self.assertEqual(sha256(full[head['size']:]).hexdigest(), hashes[2])
        image = self.read(target, saved)
        self.assertEqual(sha256(image).hexdigest(), hashes[0])
        sites = saved['relocations']
        serial = json.dumps([address, len(image), sites], separators=(',', ':'))
        self.assertEqual((len(sites), sha256(serial.encode()).hexdigest()), (341, hashes[1]))
        self.assertEqual(binding['loadplayer_'], [1, address - 0x10000])
        self.assertEqual(binding['saveplayer_'], [1, address + 3648 - 0x10000])
        self.assertEqual(placement['instruction_ranges'], [[0, 3639], [3648, 2643]])
        audit = assemble_audit(self.nasm, self.tmp, saved['source'], saved['bindings'])
        self.assertEqual((audit['assembly'], audit['data_or_padding']), (6282, 9))
        first, second = placement['inline_assembly']['ranges']
        self.assertEqual((first['offset'], second['offset']), (0xa74, 0xdca))
        self.assertEqual(first['bytes'], second['bytes'])
        for span in (first, second):
            off = span['offset']
            self.assertEqual(image[off:off + 61], bytes.fromhex(span['bytes']))
        self.assertEqual(dict(retained_counts(placement, {'authored_inline_assembly': 122})),
                         {'src/game/mapclear.h:clearbufbyte': 122})

        def transfer(pc, symbol):
            src, = [p for p in parts if p['address'] <= pc < p['address'] + p['size']]
            raw = self.read(target, src)
            off = pc - src['address']
            self.assertEqual(raw[off], 0xe8)
            disp, = struct.unpack_from('<i', raw, off + 1)
            self.assertEqual(binding[symbol], [1, pc + 5 + disp - 0x10000])

        for symbol, offsets in callers.items():
            for pc in offsets:
                transfer(pc, symbol)
        calls = {
            'kopen4load_': (0xd7,),
            'kdfread_': (
                0x104, 0x17a, 0x271, 0x287, 0x29d, 0x2b3, 0x324, 0x33a,
                0x350, 0x366, 0x37c, 0x392, 0x3a8, 0x3be, 0x3d4, 0x3ea,
                0x400, 0x416, 0x42c, 0x442, 0x458, 0x46e, 0x484, 0x49a,
                0x4b0, 0x4c6, 0x4dc, 0x4f2, 0x50a, 0x520, 0x536, 0x54c,
                0x562, 0x578, 0x58e, 0x5a4, 0x5ba, 0x5d0, 0x5e6, 0x5f9,
                0x60f, 0x64c, 0x68b, 0x6a1, 0x723, 0x739, 0x74f, 0x765,
                0x77b, 0x791, 0x7c9, 0x7df, 0x7f2, 0x808, 0x81e, 0x834,
                0x854, 0x874, 0x891, 0x8a7, 0x8bd, 0x8d3, 0x8f3, 0x906,
                0x91c, 0x93c, 0x95c, 0x97c, 0x992, 0x9a8, 0x9bb, 0x9d1,
                0x9e7, 0x9fd, 0xa13,
            ),
            'FTA_': (0x138, 0x1ce, 0x1869),
            'kclose_': (0x13f, 0x193, 0xa1a),
            'vscrn_': (0x204, 0xb53),
            'drawbackground_': (0x209,),
            'menutext_': (0x21a,),
            'nextpage_': (0x21f,),
            'waitforeverybody_': (0x224, 0xe1e, 0xe89, 0x1875),
            'FX_StopAllSounds_': (0x229,),
            'clearsoundlocks_': (0x22e, 0xab1),
            'MUSIC_StopSong_': (0x233,),
            'allocache_': (0x2f7,),
            'cacheit_': (0xab6,),
            'playmusic_': (0xae0,),
            'play_sprite_sound_': (0xb23,),
            'setpal_': (0xb4e,),
            'FX_SetReverb_': (0xb5a,),
            'setinterpolation_': (0xce6, 0xd1a, 0xd3e, 0xda2),
            'setsectinterpolate_': (0xd56,),
            'resetmys_': (0xe09,),
            'flushpackets_': (0xe14,),
            'clearfifo_': (0xe19,),
            'resettimevars_': (0xe23,),
            'fopen_': (0xf0f,),
            'dfwrite_': (
                0xf49, 0xf5f, 0xf80, 0xf96, 0xfac, 0xfc2, 0xfd8, 0xfee,
                0x1004, 0x101a, 0x1030, 0x1046, 0x105c, 0x1072, 0x1088, 0x109e,
                0x10b4, 0x10ca, 0x10e0, 0x10f6, 0x110c, 0x1122, 0x1138, 0x114e,
                0x1164, 0x117a, 0x1190, 0x11a6, 0x11be, 0x11d4, 0x11ea, 0x1200,
                0x1216, 0x122c, 0x1242, 0x1258, 0x126e, 0x1284, 0x129a, 0x12ef,
                0x1305, 0x1375, 0x14a6, 0x14bc, 0x1556, 0x156c, 0x1582, 0x1598,
                0x15ae, 0x15e5, 0x161c, 0x1632, 0x1645, 0x165b, 0x1671, 0x1687,
                0x169d, 0x16b3, 0x16c6, 0x16dc, 0x16f2, 0x1708, 0x171e, 0x1731,
                0x1747, 0x175d, 0x1773, 0x1789, 0x179f, 0x17b5, 0x17c8, 0x17de,
                0x17f4, 0x180a, 0x1820,
            ),
            'fclose_': (0x1827,),
            'strcpy_': (0x183f,),
        }
        self.assertEqual((len(calls['kdfread_']), len(calls['dfwrite_'])), (75, 75))
        for symbol, offsets in calls.items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.verify('retail-1.0', 0x3f5c0, (
            '46554f5dc1fdec7cb72fe785649017ab7e60a4696b19d33716ceb19527606d79',
            '4d5801fa8667c0f2e7a4ee1338562edb2a8119bd6555dcdadffc4581d76dc6cb',
            '6ac911e6aa60c44e007adb4db685095bf3b6f1a7f7188b96ade843cf738b9420',
        ), {
            'loadplayer_': (
                0x10904, 0x22104, 0x243e3, 0x42884, 0x42892, 0x42b0c, 0x42b8d, 0x42ba6,
            ),
            'saveplayer_': (0x24329, 0x45043),
        })

    def test_update(self):
        self.verify('update', 0x3c8f0, (
            '56778cada42baa5135321874082717e8779606562fc37d5bb80bdbcdef7a435b',
            '04a1ac880a5a11a152e5bbb5658c8e42b896224270d2aec912e8705b869ddf5d',
            'd59c369bc13ff50c06f7171c99cf0914478fb21ea10b797cd8333a1a99b69f39',
        ), {
            'loadplayer_': (
                0x10904, 0x22454, 0x24723, 0x3fbbf, 0x3fbcd, 0x3fe48, 0x3fec9, 0x3fee2,
            ),
            'saveplayer_': (0x24669, 0x4237b),
        })


if __name__ == '__main__':
    unittest.main()
