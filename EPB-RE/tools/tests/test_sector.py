"""Pin the EPB sector routines, callers, dispatch tables and ordered LE sites."""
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
from restoration_coverage import assemble_audit, retained_counts


class SectorTests(unittest.TestCase):
    def test_sector(self):
        names = (
            'callsound_', 'check_activator_motion_', 'isadoorwall_',
            'isanunderoperator_', 'isanearoperator_', 'checkcursectnums_',
            'ldist_', 'dist_', 'findplayer_',
            'findotherplayer_', 'doanimations_', 'getanimationgoal_',
            'setanimation_', 'animatecamsprite_', 'animatewalls_',
            'activatewarpelevators_', 'operatesectors_', 'operaterespawns_',
            'operateactivators_', 'operatemasterswitches_', 'operateforcefields_',
            'checkhitswitch_', 'activatebysector_', 'breakwall_',
            'checkhitwall_', 'checkplayerhurt_', 'checkhitceiling_',
            'checkhitsprite_', 'alignwarpelevators_', 'cheatkeys_', 'checksectors_',
        )
        common = [
            [0, 466], [480, 305], [800, 113], [976, 30], [1008, 47], [1056, 93],
            [1152, 35], [1200, 45], [1248, 343], [1600, 225], [1840, 712], [2560, 40],
            [2608, 137], [2752, 198], [2960, 325], [3296, 365],
            [3760, 3795], [7568, 129], [7712, 842], [8560, 76], [8640, 225],
            [8880, 3524], [12416, 94], [12512, 61],
            [12576, 1050], [13632, 589], [14224, 729],
        ]
        cases = {
            'retail-1.0': (
                0x53220,
                '6da3942b578336adca86c3a2fb703e8cbd8307d1fa0e8a95de7a734e84311050',
                '786b02735467fc668d127c5cba53d4fb2f6d7e2b0ae7e7f3f468a9e3573627cb',
                'c5295a55426ba34bd2aab3f87b4210ff2b524c919bee4d5dea301ba287c8d2e6',
                '4d3c5bdd671c5507ced5233793092debde393a613fcecbe042bb207ac31f397d',
                'f09524a06031dd60a8a9ae7471f62f0f49dfef5968aa2778001fae891bf63f68',
                '5bdf7831f501351f4a416b1d4b2d492efb25bb7c412fd4acf3e343493244a6b1',
                '09b30b1c956cc2b63c92d3e6320341ef4915fd93079d15630b4cdf32a3ecf91d',
                '92d84bb18267acd0e82739265d5a62e8de4060c5ddb564258e9157dc3a848892',
                '76bf4a33e11b83fbf48e0e2334374f89d27aff12e0860e7280f0f483130226d1',
                'e2f48f965c2fa820cecac14701567436906d0b3d4e26cc597984922a289a1665',
                [
                    (0x1d4b6, 0x32127, 0x32256, 0x34985, 0x349b8, 0x3562b, 0x36a19, 0x36b3f,
                     0x36c83, 0x36dc2, 0x36f24, 0x36fbf, 0x3707a, 0x370e4, 0x53a75, 0x54152,
                     0x541ba, 0x5462f, 0x547b2, 0x54864, 0x54966, 0x54a1b, 0x54aeb, 0x54bb8,
                     0x54d31, 0x54e05, 0x54e19, 0x54eec, 0x55309, 0x5534f),
                    (0x2c211, 0x557ff),
                    (0x55615, 0x55e47, 0x561b0, 0x59df4),
                    (0x4d366, 0x4d3db, 0x59813, 0x59ef8),
                    (0x3de63, 0x4d384, 0x59e63),
                    (0x2a808, 0x2c0ba, 0x2c171, 0x2c1d1, 0x2d7e6, 0x2d80c),
                    (0x1e1da, 0x1e218, 0x29de5, 0x2e201, 0x2ed72, 0x2fa0f, 0x2faa8, 0x31560,
                     0x323a6, 0x328a4, 0x330b5, 0x33d07, 0x33d5c, 0x36887, 0x48b0f),
                    (0x27d63, 0x27e63, 0x29f1b, 0x2a005, 0x2edd3, 0x327b3, 0x327dc, 0x4d653,
                     0x53d74),
                    (0x28e85, 0x2a7a6, 0x2aa03, 0x2ab4f, 0x2aef7, 0x2bb84, 0x2bc98, 0x2bd74,
                     0x2c3e3, 0x2e35c, 0x2e4d4, 0x2ea81, 0x2f0a7, 0x2fe98, 0x306fb, 0x30c3c,
                     0x31308, 0x31864, 0x31a4d, 0x329ff, 0x339b6, 0x33c23, 0x360b5, 0x363d2,
                     0x36852, 0x48a8b, 0xa5813),
                    (0x299ef,),
                    (0x248cd,),
                    (0x33fbb, 0x342b8, 0x3590b, 0x541cb, 0x54736, 0x547c3, 0x54a2c),
                    (0x543fc, 0x54419, 0x54448, 0x54493, 0x544b1, 0x54575, 0x54590, 0x545b8,
                     0x545dc, 0x545f6, 0x54621, 0x547a3, 0x54843, 0x54856, 0x5495a, 0x54a0f,
                     0x54ad7, 0x54b24, 0x54b6a, 0x54ba0),
                    (0x18527,),
                    (0x248e5,),
                    (0x34c52, 0x546b1, 0x546c1, 0x546d6, 0x546ea, 0x5470e, 0x54721),
                    (0x1feb9, 0x2b8cb, 0x3df3e, 0x541f7, 0x5420d, 0x55364, 0x562f5,
                     0x59eb5, 0x59f4f),
                    (0x3e848, 0x3e86e, 0x4d743, 0x5537c),
                    (0x2c24a, 0x2def5, 0x330ef, 0x33178, 0x56140, 0x562d3),
                    (0x2c241, 0x2df0c, 0x5616c),
                    (0x1fee8, 0x2df03, 0x331a0, 0x56161),
                    (0x4b021, 0x4b076, 0x598c8, 0x59f69),
                    (0x342ce, 0x4d396, 0x4d3e6),
                    (0x56740,),
                    (0x27c80, 0x2caf8, 0x3018d, 0x569a2),
                    (0x4d167,),
                    (0x27b45, 0x2cb5f, 0x2cb7f),
                    (0x27db3, 0x2811b, 0x2c840, 0x2e304),
                    (0x52f6e,), (0x24869,), (0x24881,),
                ]),
            'update': (
                0x505d0,
                'b6d0af9fe156fc570e6b910d9d512a85e9bf1d4427f90973cb193366c9283e0e',
                '73b97a240c576102193680b70946bdbfba2eac31f223c7b2e783d2a7ce6c1982',
                '58b85118b996b7e49d0a57178d1737fdfeaa0f2be4329913523c70a5ce6efb7f',
                '1dfeda6493121f676920f075b9ac22ab1b2ddb2853abd3b39029d53a571137c2',
                'a83a01d611b0240e351a380410700bb9f35bda99748430803cedf5f015da0a25',
                'd4d86bea042babff3135233b43a61bbf492d98fcfec80d87c85e6eec5fd75741',
                '041c4bc3b34b02dd168fe3a07da2c752b65697d912861309cb373d2682c5842b',
                'a9fd81543942366bb0b8f9c8e8cc0873f2f7b60035546e0e9112297aa34edcf8',
                '073a813143f7b4fd87f7137dfc6d24835f9f1761d78c37e5d24aed339ae19a8f',
                'e02b76a8eaadefdcd9b5b915a5a250f99bbebe7c24fe72a9731f7769a2b96a7e',
                [
                    (0x1d816, 0x2f697, 0x2f7c6, 0x31ef5, 0x31f28, 0x32b9b, 0x33f89, 0x340af,
                     0x341f3, 0x34332, 0x34494, 0x3452f, 0x345ea, 0x34654, 0x50e25, 0x51502,
                     0x5156a, 0x519df, 0x51b62, 0x51c14, 0x51d16, 0x51dcb, 0x51e9b, 0x51f68,
                     0x520e1, 0x521b5, 0x521c9, 0x5229c, 0x526b9, 0x526ff),
                    (0x2c5e1, 0x52baf),
                    (0x529c5, 0x531f7, 0x53560, 0x572b4),
                    (0x4a52b, 0x4a5a3, 0x56cd3, 0x573b8),
                    (0x3b130, 0x4a54d, 0x57323),
                    (0x2abd8, 0x2c48a, 0x2c541, 0x2c5a1, 0x2dd46, 0x2dd6c),
                    (0x19297, 0x1e54a, 0x1e588, 0x2a1b5, 0x2ead0, 0x2f916, 0x2fe14, 0x30625,
                     0x31277, 0x312cc, 0x33df7, 0x39172, 0x391d2, 0x3bc2e, 0x3bc67, 0x45ac2,
                     0x45b22),
                    (0x28113, 0x28213, 0x2a2eb, 0x2a3d5, 0x2fd23, 0x2fd4c, 0x4a81b, 0x51124),
                    (0x29255, 0x2ab76, 0x2add3, 0x2af1f, 0x2b2c7, 0x2bf54, 0x2c068, 0x2c144,
                     0x2c7b3, 0x2e1a5, 0x2e878, 0x2edd4, 0x2efbd, 0x2ff6f, 0x30f26, 0x31193,
                     0x33625, 0x33942, 0x33dc2),
                    (0x29dbf,),
                    (0x24c0d,),
                    (0x3152b, 0x31828, 0x32e7b, 0x5157b, 0x51ae6, 0x51b73, 0x51ddc),
                    (0x517ac, 0x517c9, 0x517f8, 0x51843, 0x51861, 0x51925, 0x51940, 0x51968,
                     0x5198c, 0x519a6, 0x519d1, 0x51b53, 0x51bf3, 0x51c06, 0x51d0a, 0x51dbf,
                     0x51e87, 0x51ed4, 0x51f1a, 0x51f50),
                    (0x18817,),
                    (0x24c25,),
                    (0x321c2, 0x51a61, 0x51a71, 0x51a86, 0x51a9a, 0x51abe, 0x51ad1),
                    (0x20229, 0x2bc9b, 0x3b205, 0x515a7, 0x515bd, 0x52714, 0x536a5,
                     0x57375, 0x5740f),
                    (0x3b9ed, 0x3ba13, 0x4a90b, 0x5272c),
                    (0x2c61a, 0x3065f, 0x306e8, 0x534f0, 0x53683),
                    (0x2c611, 0x5351c),
                    (0x20258, 0x30710, 0x53511),
                    (0x485dc, 0x48631, 0x56d88, 0x57429),
                    (0x3183e, 0x4a563, 0x4a5b0),
                    (0x53af0,),
                    (0x28030, 0x2d04b, 0x53d52),
                    (0x4a319,),
                    (0x27ef5, 0x2d0b3, 0x2d0d3),
                    (0x28163, 0x284cb, 0x2cc0f),
                    (0x50313,), (0x24ba9,), (0x24bc1,),
                ]),
        }
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, case in cases.items():
            base, code_hash, sites_hash, *prefixes, callers = case
            update = target == 'update'
            ranges = common + [[14960, 6231 if update else 5978], [21200 if update else 20944, 210]]
            keys = 21584 if update else 21312
            ranges += [[keys, 3052], [keys + 3056, 3623]]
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

                unit = place('sector')
                symbols = unit['bindings']
                self.assertEqual(unit['address'], base)
                body, = [r for r in layout[target] if r['address'] == base]
                code = assemble(body)
                sites = body['relocations']
                self.assertEqual((len(code), len(sites)),
                                 (28263, 1064) if update else (27991, 1055))
                previous = (21410, 825) if update else (21154, 819)
                for length, count in [previous, (14953, 595), (8865, 426), (3661, 191)]:
                    self.assertEqual(sha256(code[:length]).hexdigest(), prefixes.pop(0))
                    self.assertEqual(sum(r[0] < length for r in sites), count)
                    old = json.dumps([base, length, sites[:count]], separators=(',', ':'))
                    self.assertEqual(sha256(old.encode('ascii')).hexdigest(), prefixes.pop(0))
                self.assertFalse(prefixes)
                self.assertEqual(sha256(code).hexdigest(), code_hash)
                serial = json.dumps([base, len(code), sites], separators=(',', ':'))
                self.assertEqual(sha256(serial.encode('ascii')).hexdigest(), sites_hash)
                self.assertEqual(unit['instruction_ranges'], ranges)
                self.assertEqual(sum(map(len, callers)), 175 if update else 187)
                for name, (off, n), addresses in zip(names, ranges, callers, strict=True):
                    self.assertEqual(symbols[name], [1, base + off - 0x10000])
                    if name == 'operaterespawns_':
                        # The loop jumps back to its test and exits through
                        # the five-byte restore and return in animatewalls.
                        self.assertEqual(code[0x1e0f:0x1e11].hex(), 'eb8c')
                        self.assertEqual(code[0x1da0:0x1da2].hex(), '0f8c')
                        exit_pc = 0x1da6 + struct.unpack_from('<i', code, 0x1da2)[0]
                        self.assertEqual(exit_pc, 0xcd0)
                        self.assertEqual(code[exit_pc:exit_pc + 5].hex(), '5e5a595bc3')
                    elif name == 'checkhitwall_':
                        # Watcom's fifth and sixth arguments occupy eight stack bytes.
                        for pos in (0x334b, 0x33a6, 0x3470, 0x34e0, 0x3537):
                            self.assertEqual(code[pos:pos + 3].hex(), 'c20800')
                        self.assertEqual(off + n, 0x353a)
                    elif name == 'alignwarpelevators_':
                        # The empty-list branch reuses the restore/return
                        # at the end of checkhitceiling. The tail loops back.
                        pos = off + 15
                        self.assertEqual(code[pos:pos + 2].hex(), '0f8c')
                        exit_pc = pos + 6 + struct.unpack_from('<i', code, pos + 2)[0]
                        self.assertEqual(exit_pc, 0x3a63)
                        self.assertEqual(code[exit_pc:exit_pc + 6].hex(), '5f5e5a595bc3')
                        self.assertEqual(code[off + n - 5:off + n].hex(), 'e93affffff')
                    else:
                        self.assertEqual(code[off + n - 1], 0xc3)
                    for pc in addresses:
                        check_call(pc, base + off)

                for name, positions in [
                        ('play_sprite_sound_', (
                            0xab, 0x147, 0xddb, 0x305b, 0x30fb, 0x310c, 0x3340, 0x338f,
                            0x339b, 0x3465, 0x34c9, 0x34d5, 0x352c, 0x35c4, 0x36d3, 0x383e)),
                        ('stop_last_voice_', (0xcf, 0x184)),
                        ('FindDistance2D_', (0x499,)), ('FindDistance3D_', (0x4d2,)),
                        ('stopinterpolation_', (0x78a,)), ('callsound_', (0x855,)),
                        ('setinterpolation_', (0xaab,)), ('dist_', (0xb54,)),
                        ('xyzmirror_', (0xb6e,)), ('krand_', (0xc8a, 0xc99, 0x39db)),
                        ('nextsectorneighborz_', (0x1536, 0x154d, 0x15c3, 0x15dc,
                                                  0x1667, 0x168c, 0x1770, 0x1831,
                                                  0x1888, 0x1923, 0x195b)),
                        ('badguypic_', (0x1dd1,)), ('spawn_', (0x1dee,)),
                        ('FTA_', (0x1f98, 0x1fc3, 0x2584, 0x2efd)),
                        ('play_xyz_', (0x2d42, 0x2d7f, 0x2fb6, 0x2fd9, 0x3028)),
                        ('lotsofglass_', (0x3115, 0x31a4, 0x33d6)),
                        ('lotsofcolourglass_', (0x349a,)),
                        ('ceilingglass_', (0x3815,)),
                        ('updatesector_', (0x3272, 0x33b1, 0x347b)),
                        ('EGS_', (0x32f7, 0x3422)), ('getangle_', (0x3327,))]:
                    for pos in positions:
                        check_call(base + pos, symbols[name][1] + 0x10000)

                # Check every outgoing sprite-hit call in both layouts.
                for name, retail_sites, update_sites in [
                        ('spawn_',
                         (0x3e13, 0x3fde, 0x4309, 0x43de, 0x4623, 0x46e7, 0x475a, 0x478f, 0x4936,
                          0x4993, 0x4d5f),
                         (0x3e16, 0x3fe8, 0x4324, 0x43fa, 0x4649, 0x4716, 0x478e, 0x47c8, 0x4a23,
                          0x4a7f, 0x4e58)),
                        ('deletesprite_',
                         (0x3e1c, 0x3f3e, 0x41ac, 0x43e5, 0x44a7, 0x4563, 0x4b40, 0x4c37),
                         (0x3e20, 0x3f47, 0x41b8, 0x4401, 0x44c6, 0x4581, 0x4c2d, 0x4d2a)),
                        ('getangle_', (0x3eb4,), (0x3eb9,)),
                        ('play_sprite_sound_',
                         (0x3edc, 0x41a5, 0x4233, 0x4453, 0x447b, 0x44ca, 0x452f, 0x453b, 0x4550,
                          0x4592, 0x464e, 0x46f5, 0x4768, 0x479d, 0x47df, 0x4821, 0x4863, 0x4898,
                          0x4985, 0x4b8c),
                         (0x3ee1, 0x41b1, 0x4244, 0x4471, 0x449a, 0x44e9, 0x454c, 0x4558, 0x456e,
                          0x45b2, 0x4676, 0x4725, 0x479d, 0x487f, 0x48c4, 0x4909, 0x494e, 0x4983,
                          0x4a71, 0x4c7c)),
                        ('krand_',
                         (0x3eea, 0x404b, 0x405d, 0x406d, 0x407d, 0x408d, 0x4127, 0x4139, 0x4149,
                          0x4159, 0x4250, 0x425d, 0x426d, 0x427d, 0x4296, 0x42a2, 0x42b1, 0x4347,
                          0x4359, 0x4369, 0x4379, 0x4408, 0x4480, 0x46a7, 0x471a, 0x49c5, 0x49e0,
                          0x49fb, 0x4a16, 0x4a31, 0x4a4c, 0x4a67, 0x4a87, 0x4ba9, 0x4bb6, 0x4bc6,
                          0x4bd6, 0x4bef, 0x4bfb, 0x4c0b, 0x4db1),
                         (0x3eef, 0x4055, 0x4067, 0x4077, 0x4087, 0x4097, 0x4132, 0x4144, 0x4154,
                          0x4164, 0x426b, 0x4278, 0x4288, 0x4298, 0x42b1, 0x42bd, 0x42cc, 0x4364,
                          0x4376, 0x4386, 0x4396, 0x4425, 0x449f, 0x46d4, 0x474c, 0x47e4, 0x47f6,
                          0x4806, 0x4816, 0x4826, 0x4ab2, 0x4acd, 0x4ae8, 0x4b03, 0x4b1e, 0x4b39,
                          0x4b54, 0x4b74, 0x4c98, 0x4ca5, 0x4cb5, 0x4cc5, 0x4cde, 0x4cea, 0x4cf9,
                          0x4ea8)),
                        ('lotsofglass_',
                         (0x3f35, 0x446b, 0x44a0, 0x44d6, 0x455c, 0x45a0, 0x4682),
                         (0x3f3d, 0x4489, 0x44bf, 0x44f5, 0x457a, 0x45c1, 0x46ad)),
                        ('EGS_',
                         (0x40bd, 0x418b, 0x42cf, 0x43be, 0x4c1e),
                         (0x40c7, 0x4196, 0x42ea, 0x43db, 0x4856, 0x4d12)),
                        ('lotsofmoney_', (0x4422,), (0x443f,)),
                        ('lotsofcolourglass_', (0x4447,), (0x4465,)),
                        ('shoot_',
                         (0x44fa, 0x49db, 0x49f6, 0x4a11, 0x4a2c, 0x4a47, 0x4a62, 0x4a82, 0x4aa4,
                          0x4e38, 0x4e44, 0x4e50, 0x4e5c),
                         (0x4519, 0x4ac8, 0x4ae3, 0x4afe, 0x4b19, 0x4b34, 0x4b4f, 0x4b6f, 0x4b91,
                          0x4f2f, 0x4f3b, 0x4f47, 0x4f53)),
                        ('guts_',
                         (0x4ab7, 0x4acf, 0x4ae7, 0x4aff, 0x4b17, 0x4b2f),
                         (0x4ba4, 0x4bbc, 0x4bd4, 0x4bec, 0x4c04, 0x4c1c)),
                        ('sound_', (0x4b39,), (0x4c26,)),
                        ('badguy_', (0x4cbd,), (0x4db4,)),
                        ('pushmove_', (0x4f2f,), (0x5028,)),
                        ('changespritesect_', (0x4f51,), (0x5049,)),
                        ('changespritestat_', (0x4f6e,), (0x5067,)),
                        ('updatesector_', (0x510c,), (0x520a,)),
                        ('setpal_', (0x5113,), (0x5211,)),
                ]:
                    for pos in (update_sites if update else retail_sites):
                        check_call(base + pos, symbols[name][1] + 0x10000)

                # All 61 calls in the final pair have the same relative
                # position in both releases, starting at cheatkeys.
                for name, positions in [
                        ('FTA_', (0xa7, 0x21c, 0x263, 0x413, 0x965, 0xa34, 0xa66, 0xbc3, 0xc65)),
                        ('MUSIC_Pause_', (0x126,)), ('FX_StopAllSounds_', (0x12b,)),
                        ('clearsoundlocks_', (0x130,)), ('MUSIC_Continue_', (0x140,)),
                        ('setpal_', (0x1ea, 0x16c8, 0x1790)),
                        ('play_sprite_sound_', (
                            0x202, 0x250, 0xa45, 0xa51, 0xaf7, 0xb72, 0xb9a, 0xdc8, 0xf69,
                            0x1400, 0x14c5, 0x15e2, 0x15fc, 0x1754, 0x1849, 0x1863)),
                        ('addweapon_', (0x608, 0x8f3)), ('EGS_', (0x9e2,)),
                        ('checkavailinven_', (0xae6,)), ('FX_StopSound_', (0xb4d,)),
                        ('release_sound_', (0xb57,)), ('stop_last_voice_', (0xba4, 0xbb0)),
                        ('lotsofmoney_', (0xe37,)), ('hitawall_', (0xf0e, 0x14d7)),
                        ('neartag_', (0xfeb, 0x103b, 0x10b0, 0x1125, 0x11a6)),
                        ('isanunderoperator_', (0x12b3, 0x1998)), ('hitasprite_', (0x1338,)),
                        ('checkhitswitch_', (0x1368, 0x1a09)), ('krand_', (0x160b, 0x182e)),
                        ('updatesector_', (0x16c1,)), ('hits_', (0x181c,)),
                        ('isadoorwall_', (0x1894,)), ('isanearoperator_', (0x1903,)),
                        ('operatesectors_', (0x1955, 0x19ef))]:
                    for pos in positions:
                        check_call(base + keys + pos, symbols[name][1] + 0x10000)

                # The twelve entries cover tags 15 through 26. The CS override
                # reads the table in object 1. Every destination is in this function.
                text = base - 0x10000
                self.assertEqual(symbols['@segment:_TEXT'], [1, text])
                under = {15, 16, 17, 18, 19, 22, 26}
                targets = tuple(text + (0x3e8 if k in under else 0x3eb) for k in range(15, 27))
                self.assertEqual(struct.unpack_from('<12I', code, 916), targets)
                pointers = [[916 + 4 * i, 7, 16, 1, dest] for i, dest in enumerate(targets)]
                pointers.append([996, 7, 16, 1, text + 916])
                # Tags 9 through 31 use a second CS-relative table in
                # operatesectors. Unused types share the exit at 0x1d7a.
                doors = (0x1003, 0x1d7a, 0x1d7a, 0x1d7a, 0x1d7a, 0x1d7a, 0x1427,
                         0x150f, 0x150f, 0x15a0, 0x15a0, 0x177f, 0x1809, 0x18d9,
                         0x19a6, 0x1d7a, 0x1b2a, 0xfa8, 0x1c53, 0x1ce7, 0x1652,
                         0xefc, 0xf64)
                self.assertEqual(struct.unpack_from('<23I', code, 3664),
                                 tuple(text + off for off in doors))
                pointers.extend([3664 + 4 * i, 7, 16, 1, text + off] for i, off in enumerate(doors))
                pointers.append([0xef8, 7, 16, 1, text + 3664])
                self.assertEqual(code[0xef4:0xef8].hex(), '2eff2495')
                # Use, cycle and describe an inventory item, then select
                # a weapon. The update adds three empty slot targets.
                table = previous[0] + 2
                self.assertEqual(code[previous[0]:table].hex(), '8bc0')
                jumps = []
                for pc, register, offsets in [
                        (0x19d, 0x85, (0x1ba, 0x1c1, 0x1ac, 0x1a5, 0x1b3)),
                        (0x2e3, 0x8d, (0x371, 0x371, 0x329, 0x34a, 0x2eb, 0x38d, 0x30c, 0x3a9)),
                        (0x3da, 0x85, (0x3e2, 0x3e9, 0x3f0, 0x3f7, 0x3fe, 0x405, 0x40c)),
                        (0x71d, 0x8d, (0x725,) + (0x8f8,) * (8 if update else 5) +
                         (0x72e, 0x763, 0x798, 0x7cd, 0x8bf, 0x86c, 0x802, 0x8d9, 0x837,
                          0x89d, 0x86c))]:
                    op = struct.pack('<4BI', 0x2e, 0xff, 0x24, register, text + table)
                    self.assertEqual(code[keys + pc:keys + pc + 8], op)
                    jumps.append([keys + pc + 4, 7, 16, 1, text + table])
                    for off in offsets:
                        self.assertEqual(struct.unpack_from('<I', code, table)[0], text + keys + off)
                        pointers.append([table, 7, 16, 1, text + keys + off])
                        table += 4
                pointers.extend(jumps)
                self.assertEqual(code[table:keys].hex(),
                                 '8d80000000008d9200000000' if update else '8d80000000008bd2')
                self.assertEqual(code[keys + 3052:keys + 3056].hex(), '8d442000')
                self.assertEqual([r for r in sites if r[3] == 1], pointers)
                self.assertEqual(code[992:996].hex(), '2eff2485')
                self.assertEqual(code[1000:1006].hex(), 'b001c330c0c3')

                kept = retained_counts(unit, {'authored_inline_assembly': 78})
                self.assertEqual(kept, {'src/game/actabs.h:klabs': 78})
                self.assertEqual(instruction_count(unit, len(code)) - sum(kept.values()),
                                 27631 if update else 27378)
                self.assertEqual(assemble_audit(nasm, scratch, body['source'], body['bindings']),
                                 {'assembly': 27709 if update else 27456,
                                  'data_or_padding': 554 if update else 535})
                offsets = [0x51b, 0x546, 0x576, 0x5c9, 0x5da, 0x5f0, 0x6b9, 0x6cd, 0x6e1, 0xd71]
                offsets.extend(keys + delta for delta in (0xe5c, 0xe71, 0x1821))
                for span, off in zip(unit['inline_assembly']['ranges'], offsets, strict=True):
                    self.assertEqual(span['offset'], off)
                    self.assertEqual(code[off:off + 6].hex(), span['bytes'])
                    self.assertEqual(span['bytes'], '85c07902f7d8')

                for name, fields in [
                        ('actors', ('_soundm', 'play_sprite_sound_', 'findplayer_', 'findotherplayer_',
                                    'check_activator_motion_', 'checkcursectnums_', 'ldist_', 'dist_')),
                        ('actors', ('operateactivators_', 'operatemasterswitches_',
                                    'operatesectors_', '_cyclers', '_numcyclers')),
                        ('combat', ('_hittype', 'setinterpolation_', 'stopinterpolation_', 'FTA_')),
                        ('prelevel', ('spawn_', '_cyclers', '_numcyclers')),
                        ('entry', ('_monsters_off', 'alignwarpelevators_', '_sync',
                                   'FX_StopAllSounds_', 'clearsoundlocks_')),
                        ('session', ('_KB_KeyDown',)),
                        ('sndfile', ('_music_enabled',)),
                        ('quotes', ('_text_changed', '_status_changed')),
                        ('premap', ('_pause_on',)),
                        ('combat', ('addweapon_', 'checkavailinven_')),
                        ('player', ('hitawall_', 'hitasprite_', 'hits_')),
                        ('prelevel', ('_lockout', '_secretlevel', '_max_player_health', '_coop')),
                        ('sndstop', ('FX_StopSound_', 'release_sound_')),
                        ('actors', ('checkhitsprite_', 'changespritestat_', 'lotsofmoney_',
                                    'sound_', 'guts_', 'deletesprite_')),
                        ('combat', ('checkhitsprite_', '_actor_flags', 'badguy_', 'changespritesect_')),
                        ('prelevel', ('_player_skill', '_sample_state')),
                        ('premap', ('setpal_',)),
                        ('sndstop', ('_sample_state',)),
                        ('prelevel', ('_numwalls', '_volume_number', '_level_number', '_from_bonus')),
                        ('effects', ('lotsofglass_', 'lotsofcolourglass_', 'ceilingglass_',
                                     'EGS_', 'updatesector_')),
                        ('combat', ('checkhitwall_', 'checkhitceiling_', 'getangle_')),
                        ('sndpos', ('play_xyz_',)),
                        ('prelevel', ('_animwall', '_numanimwalls', '_sector', '_ps')),
                        ('premap', ('_animatecnt', '_camsprite', '_screenpeek')),
                        ('entry', ('_myz', '_myzvel', '_movefifoplc', '_myconnectindex'))]:
                    for field in fields:
                        self.assertEqual(symbols[field], place(name)['bindings'][field])
                self.assertEqual(symbols['stop_last_voice_'][1] + 0x10000, place('sndstop')['address'])

                self.assertEqual(symbols['badguypic_'][1] + 0x10000, place('picclass')['address'])
                self.assertEqual(symbols['nextsectorneighborz_'][1] + 0x10000,
                                 0x68245 if update else 0x6ad85)

                self.assertEqual(symbols['_m_level_number'], [3, 0x1261d7 if update else 0xe97d7])

                self.assertEqual(symbols['badguy_'][1] + 0x10000, place('sprclass')['address'])
                self.assertEqual(symbols['shoot_'], [1, (0x45b50 if update else 0x48740) - 0x10000])
                self.assertEqual(symbols['pushmove_'], [1, (0x6baa4 if update else 0x6e5e4) - 0x10000])
                self.assertEqual(symbols['_actorscrptr'], [3, 0xea3f8 if update else 0xab198])
                self.assertEqual(symbols['_freezerhurtowner'], [3, 0x8dbc if update else 0x8d60])

                for name, retail, patch in [
                        ('_cashman', 0xe8d7e, 0x12577e), ('_neartagsprite', 0xe8cbe, 0x1256c0),
                        ('_neartagwall', 0xe8cc2, 0x1256c4), ('_neartagsector', 0xe8cc4, 0x1256be),
                        ('_neartaghitdist', 0xe4450, 0x1213fc)]:
                    self.assertEqual(symbols[name], [3, patch if update else retail])
                for name, retail, patch in [('neartag_', 0x6c23c, 0x696fc),
                                            ('MUSIC_Continue_', 0x8bfb3, 0x89473),
                                            ('MUSIC_Pause_', 0x8bfb8, 0x89478)]:
                    self.assertEqual(symbols[name], [1, (patch if update else retail) - 0x10000])

                # Reassemble the seven original controls at their own origins,
                # including the padding right outside this Watcom object.
                left, = [r for r in layout[target] if r['address'] + r['size'] == base]
                at = base + len(code)
                right = sorted((r for r in layout[target] if at <= r['address'] < at + 601),
                               key=lambda r: r['address'])
                self.assertEqual([r['size'] for r in right], [41, 559, 1])
                suffix = b''.join(assemble(r) for r in right)
                self.assertEqual(assemble(left), bytes(13 if update else 2))
                self.assertEqual(code[3661:3664], bytes.fromhex('8d4000'))
                self.assertEqual(len(suffix), 601)
                for name, params, data in [
                        (left['source'], {'PART': 6, 'START_ADDRESS': hex(left['address'])},
                         assemble(left) + code[:916]),
                        ('game_final_dispatch_tables', {'TABLE': 3 if update else 2}, code[916:964]),
                        ('game_final_dispatch_handlers', {'START_ADDRESS': hex(base + 964)},
                         code[964:3664]),
                        ('game_final_dispatch_tables', {'TABLE': 4 if update else 3},
                         code[3664:3756]),
                        ('game_final_actor_handlers', {'START_ADDRESS': hex(base + 3756)},
                         code[3756:previous[0] + 2]),
                        ('game_final_dispatch_tables', {'TABLE': 5 if update else 4},
                         code[previous[0] + 2:table]),
                        (right[0]['source'], {'PART': 1, 'START_ADDRESS': hex(base + table)},
                         code[table:] + suffix)]:
                    params['GAME_UPDATE'] = int(update)
                    self.assertEqual(build_epb.assemble(nasm, scratch, name, params), data)


if __name__ == '__main__':
    unittest.main()
