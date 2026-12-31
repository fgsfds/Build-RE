"""Pin the retail interpreter tables and both entry paths from the actor loops."""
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


class ExecuteTests(unittest.TestCase):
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

    def verify(self, name, target, base, size, start, count, hashes, helpers, incoming, outgoing):
        parts = self.layout[target]
        unit = self.units[name]
        place = unit['targets'][target]
        sections = {p['address']: p for p in parts}
        section = sections[base]
        symbols = place['bindings']
        self.assertEqual(unit['source'], 'game/' + name)
        self.assertEqual((place['address'], place['source']), (base, section['source']))
        self.assertEqual(place['instruction_ranges'], [[start, size - start]])
        image = self.read(target, section)
        sites = section['relocations']
        self.assertEqual((len(image), section['size'], len(sites)), (size, size, count))
        serial = json.dumps([base, size, sites], separators=(',', ':'))
        self.assertEqual((sha256(image).hexdigest(), sha256(serial.encode()).hexdigest()), hashes)
        audit = assemble_audit(self.nasm, self.tmp, section['source'], section['bindings'])
        self.assertEqual((audit['assembly'], audit['data_or_padding']), (size - start, start))
        costs = {'authored_inline_assembly': sum(helpers.values())}
        self.assertEqual(dict(retained_counts(place, costs)), helpers)
        for span in place['inline_assembly']['ranges']:
            off, raw = span['offset'], bytes.fromhex(span['bytes'])
            self.assertEqual(image[off:off + len(raw)], raw)
        for other in self.units.values():
            if target not in other['targets'] or not other['source'].startswith('game/'):
                continue
            related = other['targets'][target]['bindings']
            for key in related.keys() & symbols.keys():
                if not key.startswith('@segment:'):
                    self.assertEqual(related[key], symbols[key], (key, other['name']))

        def transfer(pc, destination, opcode=0xe8):
            row, = [p for p in parts if p['address'] <= pc < p['address'] + p['size']]
            raw = self.read(target, row)
            offset = pc - row['address']
            self.assertEqual(raw[offset], opcode)
            disp, = struct.unpack_from('<i', raw, offset + 1)
            self.assertEqual(pc + 5 + disp, destination)

        for pc in incoming:
            transfer(pc, base + start, 0xe9 if pc in (0x3ac7b, 0x3ac9a) else 0xe8)
        for key, offsets in outgoing.items():
            obj, dest = symbols[key]
            self.assertEqual(obj, 1)
            for off in offsets:
                transfer(base + off, dest + 0x10000)
        return image, section, sections[base + size], symbols

    def test_execute(self):
        calls = {
            'badguy_': (0x89, 0x1ac,),
            'deletesprite_': (0xb8, 0x18b,),
            'parse_': (0x140,),
            'move_': (0x194,),
            'changespritestat_': (0x237, 0x2df,),
        }
        for target, base, incoming, hashes in (
            ('retail-1.0', 0x3e970, (0x29a15, 0x2c3f7, 0x30c4d, 0x31a5d),
             ('939dcb914aeea36a7a5cbf98387bc7b1bdfd4a64767c22c8775d19c1d2eb80bf',
              '96b03bfe22799a04078970121c36ef2dc3cdee4956a8c1bfe822c165e29a8ee1')),
            ('update', 0x3bca0, (0x29de5, 0x2c7c7, 0x2e1b4, 0x2efcd),
             ('2a08da9e7662b72eabee2beb8b8978610290ae40770d4bfef68b15569a56c7df',
              'cb95e2382d63d46edf984d4a26b04f461523c2c4acd4418f076368dc9028a8e1')),
        ):
            with self.subTest(target=target):
                image, part, rest, symbols = self.verify(
                    'execute', target, base, 744, 0, 39, hashes,
                    {'src/game/actabs.h:klabs': 12}, incoming, calls)
                self.assertEqual(symbols['execute_'], [1, base - 0x10000])
                self.assertEqual(symbols['parse_'], [1, 0x28140 if target == 'update' else 0x2aed0])
                defs = dict(rest['bindings'], **part['bindings'])
                defs['PART'] = 0
                full = build_epb.assemble(self.nasm, self.tmp, part['source'], defs)
                self.assertEqual(full, image + self.read(target, rest))
                self.assertEqual(full[744:752], bytes(8))

    def test_retail_interpreter(self):
        target, base = 'retail-1.0', 0x3aca0
        self.assertEqual(set(self.units['conparse']['targets']), {target})
        calls = {
            'krand_': (
                0x26d, 0x4ad, 0x5bd, 0x65c, 0x90f, 0x1922, 0x1ae0, 0x1afd, 0x1b0a,
                0x1b1a, 0x1b24, 0x1b31, 0x1b57, 0x1b63, 0x1b78,
            ),
            'parseifelse_': (
                0x28d, 0x2fa, 0x394, 0x3f3, 0x40b, 0x4dd, 0x543, 0x7f7, 0x81f,
                0x84e, 0x884, 0x996, 0xa00, 0xb6b, 0xc19, 0x19c3, 0x19f0, 0x1a1d,
                0x1a4f, 0x1cdb, 0x24b4, 0x24e8, 0x2519, 0x254c, 0x2a44, 0x2a85, 0x2aac,
                0x2ae9, 0x2b26, 0x2b75, 0x2bb2, 0x2bf0, 0x2c46, 0x2c90, 0x2cd0, 0x2d1b,
                0x2d5b, 0x2dba, 0x2e05, 0x2f12, 0x2f27, 0x2f5b, 0x2fd7, 0x308a, 0x30b7,
                0x30e7, 0x3107, 0x32bd, 0x336f, 0x3394, 0x33b9, 0x33cf, 0x342a, 0x3486,
                0x355c, 0x37ac, 0x3a3a, 0x3aa4, 0x3ae7, 0x3c01, 0x3c61, 0x3caa,
            ),
            'badguy_': (0x2b3, 0x3385,),
            'hitasprite_': (0x2e9, 0x353, 0x3b9,),
            'cansee_': (0x4d6, 0x5e2, 0x67a, 0x38d8,),
            'furthestcanseepoint_': (0x76e,),
            'ifhitbyweapon_': (0x80f,),
            'ifsquished_': (0x83e,),
            'checkweapons_': (0xcd6,),
            'play_sprite_sound_': (0xd16, 0xf52, 0xfea, 0x101a, 0x1826,),
            'shoot_': (0xf16,),
            'stop_last_voice_': (0xf82,),
            'addammo_': (0x115d, 0x1438,),
            'addweapon_': (0x11da, 0x13c0, 0x147a,),
            'lotsofmoney_': (0x1202,),
            'lotsofmail_': (0x1229,),
            'lotsofpaper_': (0x1295,),
            'spriteglass_': (0x132f,),
            'printf_': (0x14a4,),
            'updatesector_': (0x16e4, 0x1f58, 0x399d, 0x39cf, 0x39f8, 0x3a1e,),
            'setpal_': (0x1709, 0x2448,),
            'parse_': (0x1891, 0x18b5,),
            'spawn_': (0x196f,),
            'EGS_': (0x1ba0,),
            'cmenu_': (0x1d40,),
            'pickrandomspot_': (0x1d79,),
            'setsprite_': (0x1fde,),
            'resetinventory_': (0x2407,),
            'resetweapons_': (0x2415,),
            'hitradius_': (0x2981,),
            'getangle_': (0x2e88, 0x2ecd,),
            'getincangle_': (0x2ef6, 0x3c45,),
            'guts_': (0x2f88,),
            'forceplayerangle_': (0x3017,),
            'neartag_': (0x319a,),
            'isanearoperator_': (0x31c3,),
            'operatesectors_': (0x329e,),
            'ceilingspace_': (0x32b8,),
            'dodge_': (0x3360,),
            'sprite_trigger_': (0x33aa,),
            'FTA_': (0x3a7e,),
            'floorspace_': (0x3a9f,),
            'operaterespawns_': (0x3ba8, 0x3bce,),
        }
        image, part, rest, symbols = self.verify(
            'conparse', target, base, 15566, 560, 1007,
            ('a44de7d9e7b390e6e6e6aa220b34989c78110ec1930e0918de4ce79e3e5d965e',
             '41a3e7f05c6e969e95d4a06336cfd24a2f823ea8f82002049f427088609629cf'),
            {'src/game/actabs.h:klabs': 42, 'src/game/actsign.h:ksgn': 16},
            (0x3ac7b, 0x3ac9a, 0x3c531, 0x3c555, 0x3eab0), calls)
        self.assertEqual(symbols['parse_'], [1, 0x2aed0])
        self.assertEqual(symbols['@segment:_TEXT'], [1, base - 0x10000])
        table = build_epb.assemble(self.nasm, self.tmp, 'game_player_use_table', {'GAME_UPDATE': 0})
        old = build_epb.assemble(self.nasm, self.tmp, part['source'],
                                 {'START_ADDRESS': hex(base + 552), 'GAME_UPDATE': 0})
        self.assertEqual(image + self.read(target, rest), table + old)
        self.assertEqual((image[552:560].hex(), old[-2:].hex()), ('8d80000000008bd2', '8bc0'))
        # Each table reference has a CODE relocation. Check every indexed
        # destination and exclude the leading data and alignment from C.
        slots = struct.unpack('<138I', table)
        sites = part['relocations']
        self.assertEqual(sites[:138], [[4 * i, 7, 16, 1, dst] for i, dst in enumerate(slots)])
        for offset, first, count in ((0x25c, 0, 116), (0x2598, 116, 11), (0x358d, 127, 11)):
            self.assertEqual(image[offset:offset + 2], b'\x2e\xff')
            self.assertIn([offset + 4, 7, 16, 1, base - 0x10000 + 4 * first], sites)
            for dest in slots[first:first + count]:
                self.assertTrue(560 <= dest + 0x10000 - base < len(image))


if __name__ == '__main__':
    unittest.main()
