"""Verify the local input, switching and inventory objects and their original assembly controls."""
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


class InputTests(unittest.TestCase):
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

    def controls(self, target, start, split, end, hashes):
        update = int(target == 'update')
        layout = self.layout[target]
        parts = sorted((p for p in layout if start <= p['address'] < end),
                       key=lambda p: p['address'])
        joined = b''
        for part in parts:
            self.assertEqual(part['address'], start + len(joined))
            joined += self.read(target, part)[:end - part['address']]
        self.assertEqual(len(joined), end - start)
        prefix = build_epb.assemble(self.nasm, self.tmp, 'game_playback_handlers',
                                    dict(START_ADDRESS=hex(start), GAME_UPDATE=update, PART=2))
        suffix = build_epb.assemble(self.nasm, self.tmp, 'game_final_event_state',
                                    dict(START_ADDRESS=hex(split), GAME_UPDATE=update))
        self.assertEqual([sha256(b).hexdigest() for b in (prefix, suffix)], hashes)
        self.assertEqual(prefix + suffix, joined)
        self.assertEqual(len(prefix), split - start)

        # The retained assembly swap uses ECX for the scratch address,
        # with two memory arguments passed in EAX and EDX.
        off = 1 if update else 5
        key = 'swplayu' if update else 'swplayer'
        helper = self.units[key]['targets'][target]['bindings']['swap_member_word_']
        self.assertEqual(helper, [1, start + off - 0x10000])
        self.assertEqual(joined[off:off + 15], bytes.fromhex('538b1889198b1a89188b0189025bc3'))

    def test_update_record_exchange(self):
        target, start = 'update', 0x4779f
        unit = self.units['swaprec']
        self.assertEqual(set(unit['targets']), {target})
        placement = unit['targets'][target]
        parts = sorted((p for p in self.layout[target] if start <= p['address'] < start + 65),
                       key=lambda p: p['address'])
        self.assertEqual([p['size'] for p in parts], [17, 40, 8])
        self.assertEqual([p['bindings']['PART'] for p in parts], [7, 8, 9])
        self.assertEqual([p['relocations'] for p in parts], [[], [], []])
        self.assertEqual([p['address'] for p in parts], [start, 0x477b0, 0x477d8])
        self.assertEqual(placement['address'], 0x477b0)
        self.assertEqual(placement['source'], parts[1]['source'])
        self.assertEqual(placement['bindings'], {'swap_records_': [1, 0x377b0]})
        self.assertEqual(placement['instruction_ranges'], [[0, 40]])
        self.assertNotIn('inline_assembly', placement)
        self.assertEqual([assemble_audit(self.nasm, self.tmp, p['source'], p['bindings'])
                          for p in parts], [{'assembly': 15, 'data_or_padding': 2},
                                           {'assembly': 40}, {'data_or_padding': 8}])
        images = [self.read(target, p) for p in parts]
        prior = build_epb.assemble(self.nasm, self.tmp, 'game_playback_handlers',
                                   dict(START_ADDRESS=hex(start), GAME_UPDATE=1, PART=3))
        self.assertEqual(b''.join(images), prior)
        self.assertEqual(sha256(prior).hexdigest(),
                         '341c2cf48a446f999ffa28be536db678a9656d40654147bd8ee70207e41bd333')
        self.assertEqual(sha256(images[1]).hexdigest(),
                         'd4c4ac4084140e80b6e95011eee50d68634b102b9eaabad979ad71cd93e0fdf5')
        self.assertEqual(images[1][-4:], bytes.fromhex('5f5e59c3'))

    def verify(self, target, name, address, hashes, incoming):
        layout = self.layout[target]
        sizes = {
            'swplayer': (365, 18, [('switch_to_player_', 0, 365)]),
            'swplayu': (439, 25, [('switch_to_player_', 0, 439)]),
            'getinput': (2607, 209, [('getinput_', 0, 2607)]),
            'getinpu': (2623, 211, [('getinput_', 0, 2623)]),
            'incr': (969, 8, [('doincrements_', 0, 865), ('checkweapons_', 880, 89)]),
            'incru': (993, 16, [('doincrements_', 0, 860), ('checkweapons_', 896, 97)]),
        }
        size, records, functions = sizes[name]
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

        if name == 'incru':
            base = address - 0x10000
            self.assertEqual(binding['@segment:_TEXT'], [1, base])
            self.assertEqual(image[965:969], bytes.fromhex('2eff2485'))
            targets = (973, 990, 973, 973, 973, 990, 973)
            pointers = []
            for i, off in enumerate(targets + (860,)):
                site = 860 + 4 * i if i < 7 else 969
                self.assertEqual(struct.unpack_from('<I', image, site)[0], base + off)
                pointers.append([site, 7, 16, 1, base + off])
            self.assertEqual([r for r in sites if r[3] == 1], pointers)

            table = build_epb.assemble(self.nasm, self.tmp, 'game_final_dispatch_tables',
                                       dict(GAME_UPDATE=1, TABLE=0))
            helper = build_epb.assemble(self.nasm, self.tmp, 'game_update_event_helper', {})
            pad, = [p for p in layout if p['address'] == address + size]
            self.assertEqual((pad['size'], pad['relocations']), (3, []))
            self.assertEqual(image[860:] + self.read(target, pad), table + helper)
            self.assertEqual(sha256(helper).hexdigest(), hashes[2])

        if name in ('getinput', 'getinpu'):
            offsets = (2464, 2491, 2518, 2554) if target == 'update' else (2429, 2473, 2499, 2538)
            spans = placement['inline_assembly']['ranges']
            self.assertEqual(tuple(r['offset'] for r in spans), offsets)
            for off in offsets:
                self.assertEqual(image[off:off + 6], bytes.fromhex('f7ea0facd009'))
            self.assertEqual(dict(retained_counts(placement, {'authored_inline_assembly': 24})),
                             {'src/game/mul9.h:mulscale9': 24})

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
            'swplayer': {
                'swap_member_word_': (0x5d, 0x77, 0x91, 0xab, 0xd1, 0x10a, 0x117),
            },
            'getinput': {
                'CONTROL_GetInput_': (0x29,),
                'FTA_': (0x113,),
                'switch_to_player_': (0x250, 0x291, 0x2d2, 0x313, 0x354, 0x395, 0x3c2, 0x3ef),
            },
            'incr': {
                'checkavailinven_': (0x9b, 0xcb, 0x100, 0x132, 0x353),
                'setpal_': (0xd2,),
                'stop_last_voice_': (0x13c, 0x146),
                'shoot_': (0x189,),
                'checkhitswitch_': (0x201, 0x256),
                'FTA_': (0x2fc,),
                'krand_': (0x38c,),
                'spawn_': (0x3c1,),
            },
            'swplayu': {
                'swap_member_word_': (0x75, 0x8d, 0xb3, 0xcb, 0xec, 0x10e, 0x14f),
                'resetweapons_': (0x11a,),
                'deletesprite_': (0x17b,),
            },
            'getinpu': {
                'CONTROL_GetInput_': (0x29,),
                'FTA_': (0x113,),
                'switch_to_player_': (0x250, 0x291, 0x2d2, 0x313, 0x354, 0x395, 0x3d6),
            },
            'incru': {
                'checkavailinven_': (0x9b, 0xcb, 0xfb, 0x12d, 0x34e),
                'stop_last_voice_': (0x137, 0x141),
                'shoot_': (0x184,),
                'checkhitswitch_': (0x1fc, 0x251),
                'FTA_': (0x2f7,),
                'krand_': (0x39c,),
                'spawn_': (0x3d9,),
            },
        }
        for symbol, offsets in calls[name].items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.controls('retail-1.0', 0x4a26b, 0x4ac0e, 0x4b1ec, [
            'cf6e473acc8ccf5e7cb27058c20796189986cc243390d17a475a42ca2a8a8992',
            '105eab907cba5fb12e58858f106aecee491f3045e12475ef47b39af30e4c9a63',
        ])
        self.verify('retail-1.0', 'swplayer', 0x4a280, [
            '3e9535da6f0488e8ca55e8137c58b0de022920070c623d5c3259ee00514ab62c',
            '2f63ca4c6ad8ac979927d80090e13762ef32781fec3a8f88edcffbc069c8ad86',
        ], {
            'switch_to_player_': (
                0x2c98e, 0x4a640, 0x4a681, 0x4a6c2, 0x4a703, 0x4a744, 0x4a785, 0x4a7b2,
                0x4a7df,
            ),
        })
        self.verify('retail-1.0', 'getinput', 0x4a3f0, [
            '3f70f33bf4d3d0549255201349f677a3738a3d876a0dc29b96123363dac86891',
            'b2f1aa61a844a02e38c54352062dbdc86fc1812889fcf87bca5d8c09b058acb5',
        ], {
            'getinput_': (0x119aa,),
        })
        self.verify('retail-1.0', 'incr', 0x4ae20, [
            '1b9b6a488089c7fcd1b0f35ca3f492311e7bb5c76da5761f0a081f3b201ef37c',
            '298a3778d2e7b691a3e208faee0899b6e8a15916bb2cb1ff5dec56898003d37d',
        ], {
            'checkweapons_': (0x3b976,),
            'doincrements_': (0x4d814,),
        })

    def test_update(self):
        self.controls('update', 0x4779f, 0x481d4, 0x4873c, [
            '084bf4987b057e4b2ef554e09180121ef2f3d2c5d02fae7eb42ba5d0f2b23e9a',
            '23dbad8ee054bc1cd9bd5c1db136b621e21c9984441dd3e4714240a9dff5ad08',
        ])
        self.verify('update', 'swplayu', 0x477e0, [
            'db926600ab517de9ff9df054a08b24db3f15c936eb4dec8f868587fed9e87b9b',
            '87bed4e1db9776512de0b844f4f108002615be71029b97ea0d2f1a344d01d01c',
        ], {
            'switch_to_player_': (
                0x2ce13, 0x42a7a, 0x47bf0, 0x47c31, 0x47c72, 0x47cb3, 0x47cf4, 0x47d35,
                0x47d76,
            ),
        })
        self.verify('update', 'getinpu', 0x479a0, [
            '8310638d2f9c6b971367d886e9553495d9d43932b99ea4e8149406fe3e00cd6e',
            '9e2c800e2f45c174f7cc12ecec19433a4e81c111536f451e58fe10c97f524ab3',
        ], {
            'getinput_': (0x119aa,),
        })
        self.verify('update', 'incru', 0x483e0, [
            '1bd10e9bfbb0ef42f0c91ad9e58542b698a679ff3654c7c21238eae948e523df',
            'd202abb482c0a8f9315880b074840f97463e8491096f801560c9d761a0b049ca',
            '39856503c75a106a480d69d961395549f1002ad4b0789b4fcf5b26a3f13c9ffd',
        ], {
            'doincrements_': (0x4a9d9,),
            'checkweapons_': (0x38ca5,),
        })


if __name__ == '__main__':
    unittest.main()
