"""Verify startup, shared command controls and all startup transfers."""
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


class StartupTests(unittest.TestCase):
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

    def verify(self, target, address, hashes, incoming):
        layout = self.layout[target]
        body, = [p for p in layout if p['address'] == address]
        self.assertEqual(body['size'], 1066)
        image = self.read(target, body)
        self.assertEqual(sha256(image).hexdigest(), hashes[0])
        sites = body['relocations']
        serial = json.dumps([address, len(image), sites], separators=(',', ':'))
        self.assertEqual((len(sites), sha256(serial.encode()).hexdigest()), (71, hashes[1]))
        placement = self.units['startup']['targets'][target]
        self.assertEqual((placement['source'], placement['address']), (body['source'], address))
        binding = placement['bindings']
        names = ('Logo_', 'loadtmb_', 'Shutdown_', 'compilecons_', 'game_defaults_',
                 'Startup_', 'sendscore_')
        ranges = [[0, 182], [192, 68], [272, 40], [320, 88], [416, 165],
                  [592, 432], [1024, 42]]
        self.assertEqual(placement['instruction_ranges'], ranges)
        for name, (start, size) in zip(names, ranges, strict=True):
            self.assertEqual(binding[name], [1, address + start - 0x10000])
            if name != 'Shutdown_':
                self.assertEqual(image[start + size - 1], 0xc3)
        audit = assemble_audit(self.nasm, self.tmp, body['source'], body['bindings'])
        self.assertEqual((audit['assembly'], audit['data_or_padding']), (1017, 49))

        # Reassemble the complete pre-split control, including the suffix
        # outside this object. The key object carries the first 0x6f7 bytes.
        prefix, = [p for p in layout if p['address'] == address - 4528]
        pad, = [p for p in layout if p['address'] == address - 5]
        at = address + len(image)
        tail = sorted((p for p in layout if at <= p['address'] < at + 922),
                      key=lambda p: p['address'])
        self.assertEqual([p['size'] for p in tail], [6, 914, 2])
        command = body['bindings'] | tail[1]['bindings']
        for key, value in prefix['bindings'].items():
            if key.startswith('OPTION_ADDRESS_'):
                command[key.replace('OPTION_ADDRESS_', 'LINK_ADDRESS_')] = value
            elif key in ('EXIT', 'STRCPY', 'SAFEFILEEXISTS', 'PRINTF', 'STRCAT', 'ATOL'):
                command[key] = value
        command.update(START_ADDRESS=hex(address - 0x6fc), COMMAND_PART=0)
        legacy = build_epb.assemble(self.nasm, self.tmp, 'game_command_dispatch', command)
        joined = (self.read(target, prefix)[2740:] + self.read(target, pad) + image
                  + b''.join(self.read(target, p) for p in tail))
        self.assertEqual(joined, legacy)
        self.assertEqual((len(legacy), sha256(legacy).hexdigest()), (3776, hashes[2]))
        self.assertEqual([r for r in sites if r[3] == 1],
                         [[0x2a2, 7, 16, 1, binding['GetTime_'][1]]])
        for unit in self.units.values():
            if target not in unit['targets'] or not unit['source'].startswith('game/'):
                continue
            other = unit['targets'][target]['bindings']
            for key in other.keys() & binding.keys():
                self.assertEqual(other[key], binding[key], (unit['name'], key))

        def transfer(pc, symbol):
            src, = [p for p in layout if p['address'] <= pc < p['address'] + p['size']]
            off = pc - src['address']
            op, disp = struct.unpack_from('<Bi', self.read(target, src), off)
            self.assertEqual(op, 0xe9 if symbol == 'KB_Shutdown_' else 0xe8)
            self.assertEqual(binding[symbol], [1, pc + 5 + disp - 0x10000])

        for symbol, addresses in incoming.items():
            for pc in addresses:
                transfer(pc, symbol)
        calls = {
            'KB_FlushKeyboardQueue_': (0xd,),
            'setview_': (0x22,),
            'clearview_': (0x2e, 0x67, 0xad),
            'palto_': (0x39, 0xa6),
            'flushperms_': (0x3e, 0x60),
            'nextpage_': (0x43, 0x56, 0x6c),
            'MUSIC_StopSong_': (0x48,),
            'waitforeverybody_': (0x5b,),
            'sound_': (0x9d,),
            'kopen4load_': (0xd0,),
            'kfilelength_': (0xdc,),
            'kread_': (0xe7,),
            'MUSIC_RegisterTimbreBank_': (0xee,),
            'kclose_': (0xf5,),
            'save_results_': (0x110,),
            'SoundShutdown_': (0x115,),
            'MusicShutdown_': (0x11a,),
            'uninittimer_': (0x11f,),
            'uninitengine_': (0x124,),
            'CONTROL_Shutdown_': (0x129,),
            'CONFIG_WriteSetup_': (0x12e,),
            'KB_Shutdown_': (0x133,),
            'loadefs_': (0x169, 0x18f),
            'printf_': (0x17c,),
            'puts_': (
                0x25a, 0x2bf, 0x2c9, 0x2e4, 0x2f0, 0x306, 0x34a, 0x38b, 0x39a,
                0x3a9, 0x3bf, 0x3d5, 0x3e4,
            ),
            'KB_Startup_': (0x25f,),
            'compilecons_': (0x264,),
            'game_defaults_': (0x269,),
            'CONFIG_GetSetupFilename_': (0x26e,),
            'CONFIG_ReadSetup_': (0x273,),
            'CONTROL_Startup_': (0x2ab,),
            'initengine_': (0x2b0,),
            'inittimer_': (0x2b5,),
            'loadpics_': (0x2d8,),
            'genspriteremaps_': (0x2f5,),
            'read_menu_palettes_': (0x2fa,),
            'readsavenames_': (0x30b,),
            '__STOSB': (0x32b,),
            'initmultiplayers_': (0x336,),
            'SetupGameButtons_': (0x371,),
            'MusicStartup_': (0x390,),
            'SoundStartup_': (0x39f,),
            'read_game_data_': (0x3b0,),
            'trigger_handler_': (0x3c9,),
            'loadtmb_': (0x3da,),
            'getnames_': (0x3e9,),
            'resetplayerstats_': (0x3f5,),
            'wrap_strlen_': (0x40f,),
            'genericmultifunction_': (0x421,),
        }
        for symbol, offsets in calls.items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.verify('retail-1.0', 0x215b0, [
            '7150d0d94f82b50a2d3aa95c66c5b61a3a2d30845ab33cb60e87e238580c76c8',
            '1910ed2e708e59b08c2fcf57edaf085d10579b23a52bdc2779369010c96d17fd',
            '28a6a38c7b2d398b64dfadf3b8e90fd54e651575f1ad9cf9395b37bebc62549a',
        ], {
            'Shutdown_': (0x1608e,),
            'Startup_': (0x21e33,),
            'Logo_': (0x22124,),
            'sendscore_': (0x258a5, 0x4bbb7),
        })

    def test_update(self):
        self.verify('update', 0x21920, [
            'a624f99d4c833a177d66e718b00fe9b3e22f60eb98aa893f601a1e9aa9eb5787',
            '3e4574cebb1e7d4169df6e6b170f7cb11bdc367e075102f22c7aed0bcfb6e5b2',
            'd2d19c83bc874a3b2456d03dd68eda0cbcda96d0d3247a7390fc17bc2336b9bf',
        ], {
            'Shutdown_': (0x1604e,),
            'Startup_': (0x221a3,),
            'sendscore_': (0x25be5,),
        })


if __name__ == '__main__':
    unittest.main()
