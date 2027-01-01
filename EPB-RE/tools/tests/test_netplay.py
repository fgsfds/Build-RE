"""Pin the game packet, timer, chat and recognition units and all direct calls."""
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
from link_omf import INPUTS, link_section, load_module
from restoration_coverage import assemble_audit, retained_counts


class NetplayTests(unittest.TestCase):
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
        # The last two sections already had a PART 2 control. Preserve
        # that complete fragment including its original alignment.
        layout = self.layout[target]
        controls = {
            'netrecv': (0, 0, 4324, 12, 231, [('getpackets_', 0, 4324)]),
            'nettick': (0, 0, 4184, 8, 294, [('faketimerhandler_', 0, 3941), ('caches_', 3952, 232)]),
            'checkfta': (2, 13, 196, 12, 5, [('check_fta_sounds_', 0, 196)]),
            'chat': (2, 12, 1120, 0, 82, [('typemode_', 0, 1120)]),
        }
        part, prefix, size, suffix, records, functions = controls[name]
        body, = [p for p in layout if p['address'] == address]
        self.assertEqual(body['size'], size)
        placement = self.units[name]['targets'][target]
        self.assertEqual((placement['source'], placement['address']), (body['source'], address))
        binding = placement['bindings']

        def padding(pc, n):
            if not n:
                return b''
            pad, = [p for p in layout if p['address'] == pc]
            self.assertEqual((pad['size'], pad['relocations']), (n, []))
            self.assertEqual(assemble_audit(self.nasm, self.tmp, pad['source'], pad['bindings']),
                             {'data_or_padding': n})
            return self.read(target, pad)

        start = address - prefix
        args = dict(body['bindings'], START_ADDRESS=hex(start), PART=part)
        whole = build_epb.assemble(self.nasm, self.tmp, body['source'], args)
        image = self.read(target, body)
        self.assertEqual(padding(start, prefix) + image + padding(address + size, suffix), whole)
        self.assertEqual(sha256(whole).hexdigest(), hashes[0])
        self.assertEqual(sha256(image).hexdigest(), hashes[1])
        sites = body['relocations']
        serial = json.dumps([address, len(image), sites], separators=(',', ':'))
        self.assertEqual((len(sites), sha256(serial.encode()).hexdigest()), (records, hashes[2]))

        self.assertEqual(placement['instruction_ranges'], [[p, n] for _, p, n in functions])
        for symbol, off, n in functions:
            self.assertEqual(binding[symbol], [1, address + off - 0x10000])
            if symbol == 'faketimerhandler_':
                self.assertEqual(image[n - 5:n], bytes.fromhex('e96ffbffff'))
            else:
                self.assertEqual(image[off + n - 1], 0xc3)
        for unit in self.units.values():
            if target not in unit['targets'] or not unit['source'].startswith('game/'):
                continue
            other = unit['targets'][target]['bindings']
            for key in other.keys() & binding.keys():
                self.assertEqual(other[key], binding[key], (unit['name'], key))

        audit = assemble_audit(self.nasm, self.tmp, body['source'], body['bindings'])
        code = sum(n for _, _, n in functions)
        self.assertEqual((audit['assembly'], audit['data_or_padding']), (code, size - code))
        positions = {
            'netrecv': {
                'copybyte.h:copybufbyte': (61, (0x2a6, 0x535, 0x64b, 0x8c6, 0xc3e, 0xdbf, 0xff7)),
            },
            'nettick': {
                'copybyte.h:copybufbyte': (61, (0x19a,)),
                'actabs.h:klabs': (6, (0x45c, 0x46d, 0x7c9, 0x7da)),
                'actsign.h:ksgn': (8, (0x47a, 0x7e7)),
            },
        }
        spans = placement.get('inline_assembly', {}).get('ranges', [])
        counts = {}
        for key, (n, wanted) in positions.get(name, {}).items():
            decl = 'src/game/' + key
            counts[decl] = n * len(wanted)
            found = [s for s in spans if s['declaration'] == decl]
            self.assertEqual(tuple(s['offset'] for s in found), wanted)
            for span in found:
                off = span['offset']
                self.assertEqual(image[off:off + n], bytes.fromhex(span['bytes']))
        retained = {'authored_inline_assembly': sum(counts.values())}
        self.assertEqual(dict(retained_counts(placement, retained)), counts)

        # Build calls the game timer directly. These callers belong to
        # ENGINE's OMF section and have no game runtime NASM span.
        if 'faketimerhandler_' in incoming:
            manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
            versions = json.loads((INPUTS / 'versions.json').read_bytes())
            engine, = [row for row in manifest['targets'][target]
                       if 'faketimerhandler_' in row['bindings']]
            digest = engine['sha256']
            path = INPUTS / 'omf' / manifest['inputs'][digest]['file']
            module = load_module(path, digest)
            index = module[2].index('faketimerhandler_')
            self.assertEqual(engine['bindings']['faketimerhandler_'], binding['faketimerhandler_'])
            callers = sorted(engine['address'] + fx.offset - 1 for fx in module[3]
                             if fx.relative and fx.segment == engine['section']
                             and fx.target == (2, index))
            self.assertEqual(tuple(callers), incoming.pop('faketimerhandler_'))
            linked, _ = link_section(engine, module, versions[target]['objects'])
            for pc in callers:
                off = pc - engine['address']
                self.assertEqual(linked[off], 0xe8)
                disp, = struct.unpack_from('<i', linked, off + 1)
                self.assertEqual(pc + 5 + disp, address)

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
            'netrecv': {
                'gameexit_': (0x3a, 0xa7d, 0x10d0),
                'getpacket_': (0x56,),
                'loadplayer_': (0x104,),
                'strcpy_': (0x936,),
                'adduserquote_': (0x94d,),
                'sound_': (0x959,),
                'resetweapons_': (0xa22, 0xc91),
                'resetinventory_': (0xa29, 0xc98),
                'newgame_': (0xa51, 0xcc0),
                'enterlevel_': (0xa65, 0xcca),
                'RTS_GetSound_': (0xb31,),
                'FX_PlayVOC3D_': (0xb56,),
                'FX_PlayWAV3D_': (0xb73,),
                'printf_': (0x106b,),
            },
            'nettick': {
                'gameexit_': (0x3a,),
                'getpackets_': (0x65,),
                'getoutputcirclesize_': (0x6a,),
                'getinput_': (0xba,),
                'computergetinput_': (0x315,),
                'sendpacket_': (0x773, 0xa38, 0xa80, 0xf15),
                'sprintf_': (0xfb6, 0x1022),
                'draw_text_': (0xfd8, 0x1043),
            },
            'checkfta': {
                'sound_': (0xb3, 0xbd),
            },
            'chat': {
                'strcat_': (0x8e, 0x9d, 0xac, 0xd2),
                'wrap_strlen_': (0xb6,),
                'sendpacket_': (0x10b, 0x153),
                'adduserquote_': (0x125,),
                'game_text_': (0x1a6, 0x2c1),
                'mini_text_shaded_': (0x1de, 0x22d, 0x281),
                'sprintf_': (0x20c,),
                'mini_text_': (0x242, 0x296),
                'KB_KeyWaiting_': (0x2c6,),
                'KB_Getch_': (0x2d3,),
                'strget_': (0x3e4,),
            },
        }
        for symbol, offsets in calls[name].items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.verify('retail-1.0', 'netrecv', 0x10800, (
            '69162a7994ae737acfeaf5503b817979242d4347a62edfabbe0a769f3aeec93c',
            '9db0b27ecfa47b6f0b8a384461defa4286607fc956c12128e8af2925ae3b98a7',
            '3c95018943cc5795d53a1c2a520716a8b5277e5e9a7788ef9626153ba7db8b68',
        ), {
            'getpackets_': (
                0x10749, 0x11955, 0x15fde, 0x21b78, 0x21eef, 0x22115, 0x22e56, 0x22fa6,
                0x23071, 0x249c4, 0x24a4f, 0x24ad9, 0x24b66, 0x24f6e, 0x2501b, 0x25140,
                0x252f0, 0x2533b, 0x253d7, 0x25430, 0x25457, 0x2547e, 0x254a5, 0x254c8,
                0x254ee, 0x259f2, 0x4232b, 0x42b81, 0x47a89, 0x50776, 0x50922, 0x52957,
            ),
        })
        self.verify('retail-1.0', 'nettick', 0x118f0, (
            '68b7cb592e23a278440bbbc02fbc00862be1b50c44b1600db1434ab0ff76bb39',
            'a78d6b321a0d2f30439492060b5742e7f1fe282b668ade8df8b36c845b683e92',
            'a429bcd212553ed6ab71caaf65a461cb926bcabb6e77808d62ee2e038f99d738',
        ), {
            'caches_': (0x22433,),
            'faketimerhandler_': (
                0x5da4e, 0x5dadd, 0x5db5f, 0x5dc1b, 0x5dcc5, 0x5ddb9, 0x5de57, 0x5df4b,
                0x5e0b5, 0x6124f, 0x626c5, 0x631cb, 0x632a7, 0x64347, 0x64810, 0x6492d,
                0x649a2, 0x649bd, 0x6a6ab, 0x6f810, 0x6f81a, 0x6f835, 0x6fdf6, 0x7032b,
                0x72aac, 0x72c21, 0x72d5e, 0x72e8c, 0x7305c, 0x731f6, 0x735c5, 0x76788,
                0x7690e, 0x769f3, 0x771f9, 0x7915f,
            ),
        })
        self.verify('retail-1.0', 'checkfta', 0x12ab0, (
            '4f8fe702f89d82d361545fbf66fe17d968202eb9f91dcf80c0ca1f3709940fa8',
            '6085c611cad0e44b756664272a7915a714940fa3d206001adf863ba470531e80',
            '7bd973cb47134c6aaa871f37470393c5fa7a2f4d42eef1516259e86f2f534541',
        ), {
            'check_fta_sounds_': (0x1bd3b, 0x2914a),
        })
        self.verify('retail-1.0', 'chat', 0x162a0, (
            '22705dcb7200c0095f46e2f22f5b90977088632200e156de136ff0d62452fbe3',
            'f11b4e09ace1b3d5722a8cf79b5ca9888bbe9e17015aef96c2e42aab8835d808',
            '9291658c70cb4f39ade440037dec48dde810c7dbbb66bc7bfbb36aa247885260',
        ), {
            'typemode_': (0x17a49, 0x22ee8),
        })

    def test_update(self):
        self.verify('update', 'netrecv', 0x10800, (
            '4048f95520a60e081489cb2408e2e036cb609c85d80059d70a35272c287b4bba',
            'f295de08e1985865b002af6a55dea59b5bfb77af31ab7b8841be0361771d59dc',
            'dca5e62ec314a12838d6bc9054c9bddb45d4d80bacd562b4a4f8e4856a5a3b15',
        ), {
            'getpackets_': (
                0x10749, 0x11955, 0x15f9e, 0x21ee8, 0x2225f, 0x22465, 0x23196, 0x232e6,
                0x233b1, 0x24d04, 0x24d8f, 0x24e19, 0x24ea6, 0x252ae, 0x2535b, 0x25480,
                0x25630, 0x2567b, 0x25717, 0x25770, 0x25797, 0x257be, 0x257e5, 0x25808,
                0x2582e, 0x25d32, 0x3f69b, 0x3febd, 0x44fb9, 0x4dad6, 0x4dc82, 0x4fd07,
            ),
        })
        self.verify('update', 'nettick', 0x118f0, (
            '9e9f6705e30dbac50f461b278218ea2262b2b9a1a257350feaee0cf8c3180ab1',
            'a357909d15a12b7e530a8d0230efcc59afb3434cdda782db2d378c431f2f44ea',
            'fca5ad07b55251980b811191f7b8b27f05fb61f607ab1c13967e0d6d795a22c2',
        ), {
            'caches_': (0x2277a,),
            'faketimerhandler_': (
                0x5af0e, 0x5af9d, 0x5b01f, 0x5b0db, 0x5b185, 0x5b279, 0x5b317, 0x5b40b,
                0x5b575, 0x5e70f, 0x5fb85, 0x6068b, 0x60767, 0x61807, 0x61cd0, 0x61ded,
                0x61e62, 0x61e7d, 0x67b6b, 0x6ccd0, 0x6ccda, 0x6ccf5, 0x6d2b6, 0x6d7eb,
                0x6ff6c, 0x700e1, 0x7021e, 0x7034c, 0x7051c, 0x706b6, 0x70a85, 0x73c48,
                0x73dce, 0x73eb3, 0x746b9, 0x7661f,
            ),
        })
        self.verify('update', 'checkfta', 0x12ab0, (
            'd560d21efc7d5567ab5c05a161cbe1d54ba6262efc3ff0f6929db874e21d12c0',
            'f74639b5f3afa906ae22940ce3dfc7b29d22b8058d8f50f62a8e9f8ed8021489',
            '3912e3d98b9713c2cc94c8ee7f4c5d9493363085a8b39d77475cd6660bdbb761',
        ), {
            'check_fta_sounds_': (0x1c09b, 0x2951a),
        })
        self.verify('update', 'chat', 0x16260, (
            'aa1e05fca55c80f6affa7f7136625d01f25d6aae52ee89d30eecd582b5dba2ff',
            '56fce4115521508ae39568cc76a0d99ef8f336af3d12286697767412648ddcb4',
            '93e49200502e5c1cd41543615070c71f76a8bcbcdfb5e229202e426e989d44c8',
        ), {
            'typemode_': (0x17d39, 0x23228),
        })


if __name__ == '__main__':
    unittest.main()
