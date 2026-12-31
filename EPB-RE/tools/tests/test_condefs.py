"""Check GAMEDEF.C loading, movement and parseifelse in both releases."""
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


class ConDefsTests(unittest.TestCase):
    def test_spans(self):
        incoming = {
            'condefs': {
                'loadefs_': (0x21719, 0x2173f,),
                'copydefaultcons_': (0x3997b,),
                'furthestangle_': (0x3a286, 0x3a2d0, 0x4d2f1,),
                'dodge_': (0x3a66b, 0x3e000,),
                'alterang_': (0x3a681,),
                'parseifelse_': (
                    0x3af2d, 0x3af9a, 0x3b034, 0x3b093, 0x3b0ab, 0x3b17d, 0x3b1e3, 0x3b497,
                    0x3b4bf, 0x3b4ee, 0x3b524, 0x3b636, 0x3b6a0, 0x3b80b, 0x3b8b9, 0x3c663,
                    0x3c690, 0x3c6bd, 0x3c6ef, 0x3c97b, 0x3d154, 0x3d188, 0x3d1b9, 0x3d1ec,
                    0x3d6e4, 0x3d725, 0x3d74c, 0x3d789, 0x3d7c6, 0x3d815, 0x3d852, 0x3d890,
                    0x3d8e6, 0x3d930, 0x3d970, 0x3d9bb, 0x3d9fb, 0x3da5a, 0x3daa5, 0x3dbb2,
                    0x3dbc7, 0x3dbfb, 0x3dc77, 0x3dd2a, 0x3dd57, 0x3dd87, 0x3dda7, 0x3df5d,
                    0x3e00f, 0x3e034, 0x3e059, 0x3e06f, 0x3e0ca, 0x3e126, 0x3e1fc, 0x3e44c,
                    0x3e6da, 0x3e744, 0x3e787, 0x3e8a1, 0x3e901, 0x3e94a,
                ),
                'furthestcanseepoint_': (0x3b40e,),
                'move_': (0x3eb04,),
            },
            'condefsu': {
                'loadefs_': (0x21a89, 0x21aaf,),
                'copydefaultcons_': (0x36eeb,),
                'furthestangle_': (0x3768e, 0x376d5, 0x4a4b2,),
                'alterang_': (0x37903,),
                'parseifelse_': (
                    0x3819d, 0x3820a, 0x382a3, 0x38304, 0x3831c, 0x383eb, 0x38451, 0x387c5,
                    0x387ed, 0x3881c, 0x38852, 0x38968, 0x389d2, 0x38b37, 0x38be8, 0x39b01,
                    0x39b33, 0x39b65, 0x39b92, 0x39c89, 0x3a45a, 0x3a48e, 0x3a4ba, 0x3a4ed,
                    0x3a9c5, 0x3aa05, 0x3aa2b, 0x3aa67, 0x3aaa3, 0x3aaf1, 0x3ab2d, 0x3ab69,
                    0x3abbd, 0x3ac05, 0x3ac43, 0x3ac8c, 0x3acca, 0x3ad28, 0x3ad71, 0x3ae7e,
                    0x3ae93, 0x3aec7, 0x3af45, 0x3aff8, 0x3b025, 0x3b055, 0x3b075, 0x3b224,
                    0x3b2d6, 0x3b2fb, 0x3b320, 0x3b336, 0x3b391, 0x3b3ed, 0x3b4bb, 0x3b6fb,
                    0x3b880, 0x3b8e9, 0x3b92c, 0x3ba4c, 0x3baac, 0x3baf5,
                ),
                'furthestcanseepoint_': (0x3873c,),
                'dodge_': (0x3b2c7,),
                'move_': (0x3be34,),
            },
        }
        # Relative to the compiler object. The final pair tail-calls parse.
        outgoing = {
            'condefs': {
                'kopen4load_': (0x1f, 0x11a,),
                'fopen_': (0x32,),
                'kclose_': (0x4f, 0x82, 0x179,),
                'kfilelength_': (0x5d, 0x156,),
                'kread_': (0x6a, 0x172,),
                'fwrite_': (0x7b,),
                'fclose_': (0x89,),
                'SafeFileExists_': (0xb9,),
                'puts_': (
                    0xd0, 0xda, 0x106, 0x285, 0x28f, 0x2c2, 0x32f, 0x339,
                    0x367,
                ),
                'KB_FlushKeyboardQueue_': (0xdf, 0x294, 0x33e,),
                'KB_KeyWaiting_': (0xe4, 0x299, 0x343,),
                'KB_Getch_': (0xed, 0x2a2, 0x34c,),
                'copydefaultcons_': (0x10b,),
                'gameexit_': (0x133, 0x2fc, 0x37d,),
                'printf_': (0x14a, 0x23e, 0x278, 0x322, 0x3c2,),
                'passone_': (0x215,),
                'sprintf_': (0x2ef,),
                'krand_': (0x4d5, 0x663, 0x6b3, 0x787, 0x985,),
                'hitscan_': (0x5c5, 0x6f7,),
                'cansee_': (0x767, 0x89f,),
                'getangle_': (0x93f, 0xb0e, 0xbdd, 0xccc, 0x114f,),
                'getincangle_': (0x969, 0xb21, 0xbf0, 0xcdd,),
                'hits_': (0x9a6,),
                'furthestangle_': (0xa16, 0xa60,),
                'badguy_': (0xd1a, 0xe36,),
                'setsprite_': (0xda0,),
                'dodge_': (0xdfb,),
                'alterang_': (0xe11,),
                'getflorzofslope_': (0xeac, 0xf67,),
                'getceilzofslope_': (0xf02, 0xfb2, 0x1060,),
                'movesprite_': (0x134f,),
                'deletesprite_': (0x13e3,),
                'parse_': (0x140b, 0x142a,),
            },
            'condefsu': {
                'kopen4load_': (0x1f, 0x11a,),
                'fopen_': (0x32,),
                'kclose_': (0x4f, 0x82, 0x179,),
                'kfilelength_': (0x5d, 0x156,),
                'kread_': (0x6a, 0x172,),
                'fwrite_': (0x7b,),
                'fclose_': (0x89,),
                'SafeFileExists_': (0xb9,),
                'puts_': (
                    0xd0, 0xda, 0x106, 0x285, 0x28f, 0x2c2, 0x321, 0x32b,
                    0x359,
                ),
                'KB_FlushKeyboardQueue_': (0xdf, 0x294, 0x330,),
                'KB_KeyWaiting_': (0xe4, 0x299, 0x335,),
                'KB_Getch_': (0xed, 0x2a2, 0x33e,),
                'copydefaultcons_': (0x10b,),
                'gameexit_': (0x133, 0x36f,),
                'printf_': (0x14a, 0x23e, 0x278, 0x314, 0x3b4,),
                'passone_': (0x215,),
                'sprintf_': (0x2ef,),
                'find_sound_owner_b_': (0x45e,),
                'find_sound_owner_a_': (0x47d,),
                'krand_': (0x529, 0x6c3, 0x713, 0x7e7,),
                'hitscan_': (0x625, 0x757,),
                'cansee_': (0x7c7,),
                'furthestangle_': (0x8ae, 0x8f5,),
                'map_tile_family_a_': (0x92f, 0xa75,),
                'getangle_': (0x994, 0xa2a, 0xe4d,),
                'getincangle_': (0x9a5, 0xa3d,),
                'map_tile_family_b_': (0x9cb, 0xa83,),
                'setsprite_': (0xb07,),
                'alterang_': (0xb23,),
                'getflorzofslope_': (0xbb2, 0xc6d,),
                'getceilzofslope_': (0xc08, 0xcb8, 0xd66,),
                'movesprite_': (0x1061,),
                'deletesprite_': (0x10f2,),
                'parse_': (0x110b, 0x112a,),
            },
        }
        cases = {
            'condefs': (0x39870, 5167, 247, 135,
                        [[0, 167], [176, 800], [976, 320], [1296, 268],
                         [1568, 417], [2000, 681], [2688, 2418], [5120, 47]],
                        '87774237be5c7992eaadd215acef78b1632fb46e2bed018277dc59610ecb343c',
                        '0314beec1c9527c7766760ca508ccba1a4dcee134c843f81861b11edc0b5553d'),
            'condefsu': (0x36de0, 4399, 204, 115,
                         [[0, 167], [176, 786], [976, 408], [1392, 268],
                          [1664, 417], [2096, 222], [2320, 2030], [4352, 47]],
                         '6ab41c920b8bd87968169fc7b8539f442e0c45b9ad9435d403f9cd287553ec23',
                         'b7e074520d56ee0b0fb9c174d20bf5abe05ff72d0e0edaf713149b7dffc7e6a0'),
        }
        entries = ('copydefaultcons_', 'loadefs_', 'dodge_', 'furthestangle_',
                   'furthestcanseepoint_', 'alterang_', 'move_', 'parseifelse_')
        layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
        units = registrations()
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        for target, parts in layout.items():
            with self.subTest(target=target), TemporaryDirectory() as directory:
                scratch = Path(directory)
                update = target == 'update'
                name = 'condefsu' if update else 'condefs'
                base, size, count, authored, ranges, code_hash, record_hash = cases[name]
                unit, = [r for r in units if r['name'] == name]
                place, = unit['targets'].values()
                self.assertIn(target, unit['targets'])
                self.assertEqual(unit['source'], 'game/' + name)
                self.assertEqual(place['instruction_ranges'], ranges)
                self.assertEqual(place['address'], base)
                syms = place['bindings']
                sections = {r['address']: r for r in parts}
                code = sections[base]
                self.assertEqual(code['source'], place['source'])
                cache = {}

                def read(section):
                    addr = section['address']
                    if addr not in cache:
                        cache[addr] = build_epb.assemble(nasm, scratch, section['source'],
                                                         section['bindings'])
                    return cache[addr]

                image = read(code)
                sites = code['relocations']
                self.assertEqual((len(image), code['size'], len(sites)), (size, size, count))
                self.assertEqual(sha256(image).hexdigest(), code_hash)
                encoded = json.dumps([base, size, sites], separators=(',', ':'))
                self.assertEqual(sha256(encoded.encode()).hexdigest(), record_hash)
                tally = assemble_audit(nasm, scratch, code['source'], code['bindings'])
                self.assertEqual(tally['assembly'], sum(length for off, length in ranges))
                self.assertEqual(tally['data_or_padding'], 54 if update else 49)
                self.assertEqual(tally['assembly'] - authored, 4230 if update else 4983)
                inline = retained_counts(place, {'authored_inline_assembly': authored})
                expected = {'src/game/mapclear.h:clearbufbyte': 61, 'src/game/conload.h:clearbuf': 2,
                            'src/game/actabs.h:klabs': 42 if update else 54, 'src/game/actshift.h:mulscale': 10}
                if not update:
                    expected['src/game/actsign.h:ksgn'] = 8
                self.assertEqual(dict(inline), expected)
                for span in place['inline_assembly']['ranges']:
                    off = span['offset']
                    raw = bytes.fromhex(span['bytes'])
                    self.assertEqual(image[off:off + len(raw)], raw)

                # The complete old blocks include four bytes before the first
                # entry and the single NOP after the last tail call.
                lead, end = read(sections[base - 4]), read(sections[base + size])
                self.assertEqual((lead.hex(), end.hex()), ('8d442000', '90'))
                old = dict(code['bindings'], PART=2, START_ADDRESS=hex(base - 4))
                copy = build_epb.assemble(nasm, scratch, 'game_sector_interactions', old)
                self.assertEqual(copy, lead + image[:176])
                at = 1392 if update else 1296
                for source, start, expected_body in (
                    ('game_sector_effects', 176, image[176:at]),
                    ('game_player_use_dispatch', at, image[at:] + end),
                ):
                    defs = {'GAME_UPDATE': int(update), 'START_ADDRESS': hex(base + start)}
                    self.assertEqual(build_epb.assemble(nasm, scratch, source, defs), expected_body)

                def transfer(pc, label, opcode=0xe8):
                    section, = [r for r in parts if r['address'] <= pc < r['address'] + r['size']]
                    raw = read(section)
                    offset = pc - section['address']
                    self.assertEqual(raw[offset], opcode)
                    disp, = struct.unpack_from('<i', raw, offset + 1)
                    self.assertEqual(syms[label], [1, pc + 5 + disp - 0x10000], label)

                for label, (off, length) in zip(entries, ranges, strict=True):
                    self.assertEqual(syms[label], [1, base + off - 0x10000])
                    for pc in incoming[name][label]:
                        transfer(pc, label)
                for label, offsets in outgoing[name].items():
                    for off in offsets:
                        transfer(base + off, label, 0xe9 if label == 'parse_' else 0xe8)
                for other in units:
                    if target not in other['targets'] or not other['source'].startswith('game/'):
                        continue
                    related = other['targets'][target]['bindings']
                    for key in syms.keys() & related.keys():
                        self.assertEqual(syms[key], related[key], (other['name'], key))

                strings, tables, *_ = build_epb.game_data_spans(nasm, scratch, 0, update)
                start = syms['_defaultcons'][1] - tables.offset
                addresses = struct.unpack_from('<3I', tables.payload, start)
                paths = [strings.payload[a:strings.payload.index(0, a)] for a in addresses]
                self.assertEqual(paths, [b'PAINT.CON', b'USER.CON', b'DEFS.CON'])
                offset = syms['_con_write_mode'][1]
                self.assertEqual(strings.payload[offset:offset + 3], b'wb\0')


if __name__ == '__main__':
    unittest.main()
