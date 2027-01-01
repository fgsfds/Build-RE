"""Verify the command, local key and HUD objects and their original assembly controls."""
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


class ControlTests(unittest.TestCase):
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
        update = target == 'update'
        key = {'cheats': 'cheatsu', 'hudindic': 'hudindu'}.get(name, name) if update else name
        controls = {
            'cheats': (4403, 13, 295, [('cheats_', 112, 4291)]),
            'keys': (2444, 0, 188, [('nonsharedkeys_', 0, 2182), ('comlinehelp_', 2192, 252)]),
            'hudindic': (5992, 8, 213, [
                ('draw_digital_number_', 0, 229), ('draw_inventory_', 240, 967),
                ('draw_frag_bar_', 1216, 518), ('coolgaugetext_', 1856, 4136),
            ]),
        }
        size, suffix, records, functions = controls[name]
        body, = [p for p in layout if p['address'] == address]
        self.assertEqual(body['size'], size)
        placement = self.units[key]['targets'][target]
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

        if name == 'cheats':
            table = assemble('game_command_table', TABLE=0, TARGET_SHIFT=args['TARGET_SHIFT'])
            original = dict(args, PART=0, START_ADDRESS=hex(address + 104))
            parts = [table, assemble(body['source'], **original)]
        elif name == 'hudindic':
            table = assemble('game_overlay_jump_table', FIRST_TABLE=args['FIRST_TABLE'],
                             SECOND_TABLE=args['SECOND_TABLE'])
            overlay = dict(args, START_ADDRESS=hex(address + 1848),
                           LINK_ADDRESS_1=args['GAUGE_PLAYERS'],
                           LINK_ADDRESS_6=args['GAUGE_MULTIMODE'],
                           LINK_ADDRESS_7=args['GAUGE_COOP'], LINK_ADDRESS_8=args['GAUGE_CHANGED'])
            parts = [assemble(body['source'], **dict(args, PART=part)) for part in (1, 2)]
            parts.extend([table, assemble('game_overlay_draw', **overlay)])
        else:
            parts = [image]
        self.assertEqual([sha256(b).hexdigest() for b in parts], hashes[2:])
        self.assertEqual(b''.join(parts), combined)

        self.assertEqual(placement['instruction_ranges'], [[p, n] for _, p, n in functions])
        for symbol, off, n in functions:
            self.assertEqual(binding[symbol], [1, address + off - 0x10000])
            if symbol == 'draw_digital_number_':
                self.assertEqual(image[off + n - 3:off + n], bytes.fromhex('c20400'))
            else:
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
        if name == 'hudindic':
            offsets = (
                0xef7, 0xf0a, 0xf1d, 0xf2f, 0xfd7, 0xfed, 0x1003, 0x1018,
                0x1092, 0x10a8, 0x10be, 0x10d3, 0x11f4, 0x120a, 0x1220, 0x1235,
                0x12d3, 0x12e9, 0x12ff, 0x1314, 0x137a, 0x1390, 0x13a6, 0x13bb,
                0x1451, 0x1467, 0x147d, 0x14a4, 0x14ba, 0x14d0, 0x14e5,
            )
            spans = placement['inline_assembly']['ranges']
            self.assertEqual(tuple(r['offset'] for r in spans), offsets)
            for off in offsets:
                self.assertEqual(image[off:off + 4], bytes.fromhex('f7eaf7f9'))
            self.assertEqual(dict(retained_counts(placement, {'authored_inline_assembly': 124})),
                             {'src/game/actscale.h:scale': 124})

        # Each switch uses CS-relative entries relocated in object 1.
        tables = {
            'cheats': [
                (0x239, 0x0, (
                    0x53b, 0x6bb, 0x831, 0xa42, 0xa84, 0xb2a, 0xb84, 0xc87,
                    0xcc7, 0xed7, 0x831, 0xf1b, 0xf7b, 0xfd5, 0x101a, 0x4a8,
                    0xe7d, 0xd8f, 0x53b, 0x4e0, 0x44f, 0x241, 0x2ed, 0x3b2,
                    0x415, 0x101a,
                )),
            ],
            'hudindic': [
                (0x9da, 0x6c8, (
                    0x9e2, 0x9eb, 0x9f4, 0x9fd, 0xa06, 0xa0f, 0xa18,
                )),
                (0xaaf, 0x6e4, (
                    0xab7, 0xac3, 0xad5, 0xafa, 0xb17, 0xb3a, 0xb49,
                )),
                (0x1537, 0x700, (
                    0x153f, 0x1548, 0x1551, 0x155a, 0x1563, 0x156c, 0x1575,
                )),
                (0x16c5, 0x71c, (
                    0x16cd, 0x16d6, 0x16e5, 0x16fd, 0x170c, 0x1721, 0x1730,
                )),
            ],
        }
        pointers = []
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
            'cheats': {
                'KB_KeyWaiting_': (0xbb,),
                'KB_Getch_': (0xca,),
                'tolower_': (0xda,),
                'addammo_': (0x274, 0x728),
                'KB_FlushKeyboardQueue_': (
                    0x2ab, 0x2ed, 0x3d3, 0x424, 0x45e, 0x4d1, 0x6ac, 0x803,
                    0x889, 0x8c4, 0x8fa, 0xa33, 0xa75, 0xb1b, 0xb75, 0xc78,
                    0xd80, 0xe6e, 0xec8, 0xf0c, 0xf6c, 0xfc6, 0x100b, 0x1041,
                    0x10f9,
                ),
                'FTA_': (
                    0x2de, 0x382, 0x406, 0x499, 0x505, 0x655, 0x7dd, 0xaf5,
                    0xb4f, 0xc52, 0xd5a, 0xe48, 0xea2, 0xf40, 0xfc1, 0x10c1,
                ),
                'sendpacket_': (0x9df,),
                'operatesectors_': (0xbf9,),
                'operateforcefields_': (0xc28,),
            },
            'keys': {
                'CONTROL_GetInput_': (0x13,),
                'screencapture_': (0x30,),
                'FTA_': (0x5a, 0x146, 0x1a0, 0x3aa, 0x712, 0x83d, 0x878),
                'CONTROL_ClearButton_': (0xb6, 0x103, 0x15c, 0x5c2, 0x6d1, 0x728),
                'strcpy_': (0x34c, 0x380),
                'strcat_': (0x367, 0x3f5),
                'playmusic_': (0x376,),
                'adduserquote_': (0x3db,),
                'wrap_strlen_': (0x3fc,),
                'sendpacket_': (0x431, 0x531),
                'RTS_NumSounds_': (0x48b,),
                'RTS_GetSound_': (0x4ba,),
                'FX_PlayVOC3D_': (0x4d7,),
                'FX_PlayWAV3D_': (0x4ec,),
                'KB_FlushKeyboardQueue_': (0x5b8,),
                'cmenu_': (0x60c,),
                'FX_StopAllSounds_': (0x611,),
                'clearsoundlocks_': (0x616,),
                'vscrn_': (0x6bb, 0x779),
                'setbrightness_': (0x7fe,),
                'printf_': (0x899, 0x982),
                'puts_': (
                    0x8a6, 0x8b0, 0x8ba, 0x8c4, 0x8ce, 0x8d8, 0x8e2, 0x8ec,
                    0x8f6, 0x900, 0x90a, 0x914, 0x91e, 0x928, 0x932, 0x93c,
                    0x946, 0x950, 0x95a, 0x964, 0x96e, 0x978,
                ),
            },
            'hudindic': {
                'ltoa_': (0x19,),
                'wrap_strlen_': (0x22,),
                'rotatesprite_': (
                    0xc4, 0x446, 0x49f, 0x516, 0x552, 0x58e, 0x5ca, 0x8b8,
                    0x8f1, 0x973, 0xa67, 0xf50, 0xf98, 0x1039, 0x10f4, 0x1133,
                    0x1172, 0x11b1, 0x1256, 0x1335, 0x13dc, 0x1506, 0x15b5,
                ),
                'mini_text_': (0x655, 0x6a6, 0xa8d, 0xbc2, 0xbf5, 0x15de, 0x1606, 0x16a1),
                'sprintf_': (0x675,),
                'draw_inventory_': (0x774,),
                'draw_frag_bar_': (0x7e2, 0x81a),
                'draw_digital_number_': (0x943, 0x9b0, 0x1068, 0x12ae, 0x1355, 0x1421),
                'draw_inventory_count_': (0xb76, 0x175a),
                'draw_weapon_amounts_': (0x11cf,),
            },
        }
        for symbol, offsets in calls[name].items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.verify('retail-1.0', 'cheats', 0x1f2c0, [
            '7ad1246479231822b773b7219619943dce1065f583cf9961f8d4ee09dd019e5e',
            '4600e0240b43a3e013b985b837a6a6ab8bc0e9bcaa1f1224b7ed26641692f456',
            '0ae0d51c5529840b36749b863310f6d4a4368238f1d98e62bf17173853af398b',
            'be0add0c7f9ffb590d1bf0133c089cfe8dc8a607bc3b253c2c32a198c700241a',
        ], {
            'cheats_': (0x22346,),
        })
        self.verify('retail-1.0', 'keys', 0x20400, [
            '6ee4a770a321e2ae60dfb357fa28e6f72e4165e7c691b6f3017a774e360a586f',
            'e0284b9349687d8b48acd73cef05d68810c058db8d9fbff15d08e89b7c0d9eef',
            '6ee4a770a321e2ae60dfb357fa28e6f72e4165e7c691b6f3017a774e360a586f',
        ], {
            'comlinehelp_': (0x20f51, 0x20f82, 0x210b7),
            'nonsharedkeys_': (0x2234b, 0x22dbe),
        })
        self.verify('retail-1.0', 'hudindic', 0x141c0, [
            '5ad785ecb34850d24948c771617a0a33d24f06d8b5a764b0f32391d19c994697',
            'b6fbe591582f38b47d3c10814b255886b64539626e12b79beffdbe2823ba84ff',
            '47e3dcd1bc30d83de76d667921f4d783ec0cc7853f50424daea9f673ca0e5492',
            '12c0cfa778b88a4292b39b4764612a6e7bf9ef8b3e1ba92526f50155f9716cf6',
            '449ccc106a4e9ce06df95942734e5954b861ed48b40f73f2a9b7d0253323f899',
            '83c21f4150ff53d522ee011acdbcaf2436ce413b8658d20f342f0e0bff1bb47c',
        ], {
            'draw_frag_bar_': (0x458da, 0x459d8, 0x45dda),
        })

    def test_update(self):
        self.verify('update', 'cheats', 0x1f630, [
            '0d81a6374b25d333f4a46293bbfe48fdbadd5da2d350708c763a1a251e1aff92',
            '6a383440d5423b20203cb37c712c85d4f41f17ccadbc71c4594c9e91ada12e66',
            '30adbc4df71d80a654dc47340915d1dfd78d63a6366c513941048a0de2f8a1cf',
            '8bd8e7c643834d1bf51a037bbfc1b8cf6af6304d3cded52dac5770e8781a73da',
        ], {
            'cheats_': (0x2268d,),
        })
        self.verify('update', 'keys', 0x20770, [
            'c2fa00449df1f2c82a02ba877946601b621fe9a04ae069aceb89fb2d18ec699c',
            '6f2c04f830dbafb6d1b0fa95fb017db28f0423ff204b1d9a9813c29f40322bbf',
            'c2fa00449df1f2c82a02ba877946601b621fe9a04ae069aceb89fb2d18ec699c',
        ], {
            'comlinehelp_': (0x212c1, 0x212f2, 0x21427),
            'nonsharedkeys_': (0x22692, 0x230fe),
        })
        self.verify('update', 'hudindic', 0x14180, [
            '23eda651760f000205b5948949b5b546a02f1af7187706880755ac08c55da289',
            '8dd5a9ca30fe273b7f9c40fcf31dd8f600d4b0f45c64d1450e2cfd9a95f2d508',
            '80cd09730997df2edcfe69fa31e6d1e37518e93a5aa9bf19fee4e7213528d719',
            '12c0cfa778b88a4292b39b4764612a6e7bf9ef8b3e1ba92526f50155f9716cf6',
            'a9cdd03f2789f566e83814a7cfd8b81ba08ca6885c634d931eeb383ea3fa627a',
            '5d6b14b5d16f36b43bbaee07f6deaa9da66b4979afa2dc790b4638b426597819',
        ], {
            'draw_frag_bar_': (0x42e06, 0x42f04, 0x43306),
        })


if __name__ == '__main__':
    unittest.main()
