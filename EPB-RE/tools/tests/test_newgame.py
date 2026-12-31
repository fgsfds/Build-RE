"""Pin EPB player setup, timing, palette loading and peer synchronization."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_epb
from c_restoration import instruction_count, registrations
from link_omf import INPUTS


class NewGameTests(unittest.TestCase):
    def test_newgame(self):
        cases = {
            'retail-1.0': (
                0x51570,
                '51bcb376afc34ad67970fabc0fa62b8433225ec17efd08f2da6d2ecfe4da7d83',
                '6dafafce06dec67f38f42b86118a05b65237430cab529cd367a16779e2010e0e',
                [(0x11251, 0x114c0, 0x22147, 0x226f6, 0x43715, 0x45d9e, 0x4612d, 0x46246),
                 (0x52f77,), (0x53208,), (0x403e3, 0x5320d), (0x218a5,),
                 (0x2160b, 0x21ad4, 0x3f7e4, 0x403de, 0x40449, 0x40e35, 0x51f73, 0x5316b)]),
            'update': (
                0x4e920,
                'f2b8b0a57d926374c676c90ebbef027be9949f9338243f28612df9b3fc8d3c7e',
                '11f7b1b2d1641fb4676793ecdba53dc12d9af573481eeb06d79b3691270b7a87',
                [(0x11251, 0x114c0, 0x2248a, 0x22a36, 0x40a4e, 0x432ca, 0x43659, 0x43773),
                 (0x5031c,), (0x505ad,), (0x3d713, 0x505b2), (0x21c15,),
                 (0x2197b, 0x21e44, 0x3cb14, 0x3d70e, 0x3d779, 0x3e165, 0x4f323, 0x50510)]),
        }
        names = ('newgame_', 'resetpspritevars_', 'clearfrags_', 'resettimevars_',
                 'genspriteremaps_', 'waitforeverybody_')
        starts = (2496, 3056, 4512, 4656, 4720, 5008)
        lengths = (547, 1452, 130, 61, 279, 152)
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, (base, code_hash, sites_hash, callers) in cases.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                cache = {}

                def place(name):
                    row, = [r for r in units if r['source'] == 'game/' + name
                            and target in r['targets']]
                    return row['targets'][target]

                def assemble(part):
                    at = part['address']
                    if at not in cache:
                        cache[at] = build_epb.assemble(nasm, scratch, part['source'], part['bindings'])
                    return cache[at]

                def check_call(pc, dest):
                    caller, = [r for r in layout[target]
                               if r['address'] <= pc < r['address'] + r['size']]
                    image = assemble(caller)
                    pos = pc - caller['address']
                    self.assertEqual(image[pos], 0xe8)
                    self.assertEqual(pc + 5 + struct.unpack_from('<i', image, pos + 1)[0], dest)

                pre = place('prelevel')
                symbols = pre['bindings']
                self.assertEqual(pre['address'], base)
                body, = [r for r in layout[target] if r['address'] == base]
                code = assemble(body)
                sites = body['relocations']
                self.assertEqual((len(code), len(sites)), (5160, 289))
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                serial = json.dumps([base, len(code), sites], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                self.assertEqual(pre['instruction_ranges'][1:], [list(p) for p in zip(starts, lengths)])
                self.assertEqual(instruction_count(pre, len(code)), 5106)

                for name, off, n, addresses in zip(names, starts, lengths, callers, strict=True):
                    self.assertEqual(symbols[name], [1, base + off - 0x10000])
                    self.assertEqual(code[off + n - 1], 0xc3)
                    for pc in addresses:
                        check_call(pc, base + off)

                for name, positions in [
                        ('waitforeverybody_', (0xa03,)), ('dobonus_', (0xa38,)),
                        ('playmusic_', (0xa6d,)), ('flushperms_', (0xa72,)), ('setview_', (0xa89,)),
                        ('clearview_', (0xa95, 0xab0, 0xad5)), ('nextpage_', (0xa9a, 0xab5, 0xada)),
                        ('playanm_', (0xaa4, 0xabf, 0xace)), ('FX_StopAllSounds_', (0xadf,)),
                        ('EGS_', (0xc37,)), ('resetplayerstats_', (0xd9c,)), ('memcpy_', (0xdc8,)),
                        ('gameexit_', (0xf85, 0x12a0)), ('updatesector_', (0x1162,)),
                        ('deletesprite_', (0x117e,)), ('kopen4load_', (0x127f,)),
                        ('kread_', (0x1294, 0x12b2, 0x12c5, 0x12f6, 0x1307, 0x1318, 0x1329, 0x133a)),
                        ('makepalookup_', (0x12db,)), ('kclose_', (0x1379,)),
                        ('sendpacket_', (0x13c9,)), ('getpackets_', (0x13e7,))]:
                    for pos in positions:
                        check_call(base + pos, symbols[name][1] + 0x10000)

                # The inline copy in clearfrags zeroes all 256 signed words.
                spans = pre['inline_assembly']['ranges']
                self.assertEqual(len(spans), 4)
                pos = spans[-1]['offset']
                self.assertEqual(pos, 0x11e0)
                self.assertEqual(code[pos:pos + 61].hex(), spans[-1]['bytes'])
                self.assertEqual(code[pos - 12:pos - 6], b'\xb9\x00\x02\x00\x00\xbf')
                self.assertIn([pos - 6, 7, 16, 3, symbols['_frags'][1]], sites)
                self.assertEqual(sum(lengths) - 61, 2560)

                for name, fields in [
                        ('premap', ('_ps', '_po', '_palette', '_numplayersprites', 'resetplayerstats_')),
                        ('actors', ('_max_player_health', '_hittype', '_sprite', 'EGS_')),
                        ('animplay', ('playanm_', 'getpackets_', '_tempbuf', 'kread_', 'kclose_')),
                        ('player', ('_ps', 'updatesector_')),
                        ('frame', ('_ready2send', '_totalclock', '_ototalclock', '_recstat')),
                        ('quotes', ('_connecthead', '_connectpoint2', '_myconnectindex'))]:
                    for field in fields:
                        self.assertEqual(symbols[field], place(name)['bindings'][field])

                strings = build_epb.assemble(nasm, scratch, 'game_strings',
                                             {'UPDATE': int(target == 'update')})
                for field, message in [('_too_many_players', b'\nToo many player sprites'),
                                       ('_lookup_file', b'lookup.dat\0'),
                                       ('_lookup_missing', b"\nERROR: File 'LOOKUP.DAT'")]:
                    self.assertTrue(strings.startswith(message, symbols[field][1]))


if __name__ == '__main__':
    unittest.main()
