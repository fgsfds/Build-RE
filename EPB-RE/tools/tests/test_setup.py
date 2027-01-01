"""Check the EPB setup and RTS objects against the original session controls."""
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


class SetupTests(unittest.TestCase):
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

    def verify(self, target, address, prior, objects, incoming):
        layout = self.layout[target]
        update = int(target == 'update')
        pieces = sorted((p for p in layout if address <= p['address'] < address + 6446),
                        key=lambda p: p['address'])
        self.assertEqual([p['size'] for p in pieces], [869, 27, 786, 14, 140, 4, 1865, 7, 2734])
        self.assertEqual([p['bindings']['CONFIG_PART'] for p in pieces],
                         [1, 2, 3, 8, 9, 10, 5, 6, 7])
        images = [self.read(target, p) for p in pieces]
        arguments = dict(GAME_UPDATE=update, PART=22, START_ADDRESS=hex(address))
        original = build_epb.assemble(self.nasm, self.tmp, 'game_final_session_handlers',
                                      arguments)
        table = build_epb.assemble(self.nasm, self.tmp, 'game_final_dispatch_tables',
                                   dict(GAME_UPDATE=update, TABLE=5 + update))
        arguments = pieces[-1]['bindings'] | {'START_ADDRESS': hex(address + 3888)}
        setup = build_epb.assemble(self.nasm, self.tmp, 'game_final_setup', arguments)
        self.assertEqual([sha256(b).hexdigest() for b in (original, table, setup)], prior)
        self.assertEqual(b''.join(images), original + table + setup)
        self.assertEqual(images[1], bytes(11) + b'CommbatMacro# \0\x90')
        defaults = pieces[3]
        prior_defaults = build_epb.assemble(self.nasm, self.tmp, defaults['source'],
                                            dict(defaults['bindings'], CONFIG_PART=4))
        self.assertEqual(prior_defaults, b''.join(images[3:6]))
        for number in (1, 3, 5, 7):
            sec = pieces[number]
            counts = assemble_audit(self.nasm, self.tmp, sec['source'], sec['bindings'])
            self.assertEqual(counts, {'data_or_padding': sec['size']})
            self.assertEqual(sec['relocations'], [])
        entries = {}
        specs = {
            'rts': (
                [[0, 328], [336, 112], [448, 7], [464, 53], [528, 57], [592, 101], [704, 165]],
                (
                    'RTS_AddFile_',
                    'RTS_Init_',
                    'RTS_NumSounds_',
                    'RTS_SoundLength_',
                    'RTS_GetSoundName_',
                    'RTS_ReadLump_',
                    'RTS_GetSound_',
                ), {
                    'SafeOpenRead_': (0xf,),
                    'printf_': (0x2a, 0x172),
                    'SafeRead_': (0x37, 0xbc, 0x2ac),
                    'strncmp_': (0x49,),
                    'Error_': (0x58, 0xa0, 0x1e7, 0x227, 0x265, 0x277, 0x2db),
                    'IntelLong_': (0x63, 0x6e, 0x113, 0x122),
                    'stackavail_': (0x82,),
                    'lseek_': (0xb0, 0x29f),
                    'SafeRealloc_': (0xe7,),
                    'strncpy_': (0x12f,),
                    'SafeMalloc_': (0x163, 0x1a6),
                    'SafeFileExists_': (0x17c,),
                    'RTS_AddFile_': (0x187,),
                    'memset_': (0x1b0,),
                    'RTS_SoundLength_': (0x306,),
                    'allocache_': (0x317,),
                    'RTS_ReadLump_': (0x326,),
                }),
            'cfgname': (
                [[0, 600], [608, 60], [672, 16], [688, 98]],
                (
                    'CONFIG_GetSetupFilename_',
                    'CONFIG_FunctionNameToNum_',
                    'CONFIG_FunctionNumToName_',
                    'CONFIG_AnalogNameToNum_',
                ), {
                    'strcpy_': (0x15, 0x3a, 0x72, 0xa9, 0x1de, 0x201),
                    'wrap_strlen_': (0x1f,),
                    '_dos_findfirst_': (0x53,),
                    'SafeMalloc_': (0x66,),
                    '_dos_findnext_': (0x7e,),
                    'CheckParm_': (0x8e,),
                    'printf_': (
                        0xbc, 0xc9, 0xd6, 0xe5, 0x135, 0x147, 0x159, 0x19a,
                        0x1e8, 0x210,
                    ),
                    'stricmp_': (0x102, 0x27e, 0x2b9, 0x2c9, 0x2e1, 0x2f9),
                    'KB_FlushKeyboardQueue_': (0x166,),
                    'KB_ClearKeysDown_': (0x16b,),
                    'clock_': (0x170, 0x177, 0x182, 0x18b, 0x1ad, 0x218, 0x220),
                    'flush_buffer_': (0x1a8,),
                    'KB_KeyWaiting_': (0x1b5,),
                    'KB_Getch_': (0x1c0,),
                    'SafeFree_': (0x242,),
                }),
            'cfgdef': ([[0, 140]], ('CONFIG_SetDefaults_',), {}),
            'cfginput': (
                [[0, 230], [240, 583], [832, 444], [1280, 585]],
                (
                    'CONFIG_ReadKeys_',
                    'CONFIG_SetupMouse_',
                    'CONFIG_SetupGamePad_',
                    'CONFIG_SetupJoystick_',
                ), {
                    'SCRIPT_NumberEntries_': (0x16,),
                    'SCRIPT_Entry_': (0x35, 0x7b),
                    'CONFIG_FunctionNameToNum_': (
                        0x3a, 0x144, 0x197, 0x251, 0x2a6, 0x394, 0x3e7, 0x44e,
                        0x4a3, 0x550, 0x59f, 0x651, 0x6a2,
                    ),
                    'memset_': (
                        0x55, 0x63, 0x12d, 0x180, 0x1e7, 0x23a, 0x28f, 0x37d,
                        0x3d0, 0x437, 0x48c, 0x539, 0x588, 0x5eb, 0x63a, 0x68b,
                    ),
                    'SCRIPT_GetDoubleString_': (0x8f,),
                    'KB_StringToScanCode_': (0xa4, 0xb3),
                    'CONTROL_MapKey_': (0xc6,),
                    'sprintf_': (
                        0x11d, 0x170, 0x1d7, 0x22a, 0x27f, 0x2db, 0x36d, 0x3c0,
                        0x427, 0x47c, 0x52d, 0x57c, 0x5df, 0x62e, 0x67f, 0x6d7,
                    ),
                    'SCRIPT_GetString_': (
                        0x13b, 0x18e, 0x1f5, 0x248, 0x29d, 0x38b, 0x3de, 0x445,
                        0x49a, 0x549, 0x598, 0x5fb, 0x64a, 0x69b,
                    ),
                    'CONTROL_MapButton_': (0x159, 0x1af, 0x3a9, 0x3ff, 0x565, 0x5b7),
                    'CONFIG_AnalogNameToNum_': (0x1fe, 0x602),
                    'CONTROL_MapAnalogAxis_': (0x213, 0x617),
                    'CONTROL_MapDigitalAxis_': (0x268, 0x2c0, 0x465, 0x4bd, 0x668, 0x6bc),
                    'SCRIPT_GetNumber_': (0x2ea, 0x31a, 0x4df, 0x6e6, 0x716, 0x738),
                    'CONTROL_SetAnalogAxisScale_': (0x2f8, 0x6f4),
                    'CONTROL_SetMouseSensitivity_': (0x326,),
                }),
            'cfgfile': (
                [[0, 152], [176, 1701], [1888, 846]],
                (
                    'readsavenames_',
                    'CONFIG_ReadSetup_',
                    'CONFIG_WriteSetup_',
                ), {
                    'fopen_': (0x26,),
                    'dfread_': (0x3f, 0x58, 0x76),
                    'fclose_': (0x7d,),
                    'SafeFileExists_': (0xcb,),
                    'Error_': (0xde,),
                    'CONFIG_SetDefaults_': (0xe6,),
                    'SCRIPT_Load_': (0xf0,),
                    'SCRIPT_GetString_': (0x12f, 0x155, 0x1fe, 0x230),
                    'CheckParm_': (0x15f, 0x188),
                    'strcpy_': (0x17e, 0x1a7),
                    'strchr_': (0x1b6,),
                    'strcat_': (0x1c9,),
                    'printf_': (0x1d8,),
                    'SCRIPT_GetNumber_': (
                        0x217, 0x249, 0x262, 0x27b, 0x294, 0x2ad, 0x2c6, 0x2df,
                        0x2f8, 0x311, 0x32a, 0x350, 0x369, 0x42b, 0x451, 0x46a,
                        0x483, 0x49c, 0x4b5, 0x4ce, 0x4e7, 0x500, 0x519, 0x532,
                        0x54b, 0x564, 0x57d, 0x595, 0x5b6, 0x5d7, 0x5f8, 0x619,
                        0x63a, 0x65b, 0x67d, 0x696, 0x6af, 0x6c8, 0x6e1,
                    ),
                    'sprintf_': (0x403, 0xa22),
                    'CONTROL_ClearAssignments_': (0x6e6,),
                    'CONFIG_ReadKeys_': (0x6eb,),
                    'CONFIG_SetupMouse_': (0x708, 0x714),
                    'CONFIG_SetupJoystick_': (0x71e,),
                    'CONFIG_SetupGamePad_': (0x73c,),
                    'SCRIPT_PutNumber_': (
                        0x78a, 0x7c1, 0x7df, 0x7fd, 0x81b, 0x839, 0x857, 0x875,
                        0x893, 0x8b1, 0x8cf, 0x8ed, 0x90b, 0x929, 0x947, 0x965,
                        0x983, 0x9a1, 0x9bf, 0x9f5, 0xa5a, 0xa8b,
                    ),
                    'SCRIPT_PutString_': (0x7a3,),
                    'CONTROL_GetMouseSensitivity_': (0xa6e,),
                    'SCRIPT_Save_': (0xa9a,),
                    'SCRIPT_Free_': (0xaa4,),
                }),
        }
        for name, sec, data in zip(specs, pieces[::2], images[::2], strict=True):
            start = sec['address']
            size, count, body_hash, site_hash = objects[name]
            self.assertEqual((len(data), sha256(data).hexdigest()), (size, body_hash))
            sites = sec['relocations']
            serial = json.dumps([start, size, sites], separators=(',', ':'))
            self.assertEqual((len(sites), sha256(serial.encode()).hexdigest()), (count, site_hash))
            ranges, symbols, calls = specs[name]
            placement = self.units[name]['targets'][target]
            self.assertEqual((placement['source'], placement['address']), (sec['source'], start))
            self.assertEqual(placement['instruction_ranges'], ranges)
            audit = assemble_audit(self.nasm, self.tmp, sec['source'], sec['bindings'])
            self.assertEqual(audit['assembly'], sum(length for off, length in ranges))
            binding = placement['bindings']
            for symbol, (off, length) in zip(symbols, ranges, strict=True):
                self.assertEqual(binding[symbol], [1, start - 0x10000 + off])
                self.assertEqual(data[off + length - 1], 0xc3)
                entries[symbol] = binding[symbol]
            for symbol, offsets in calls.items():
                for off in offsets:
                    op, disp = struct.unpack_from('<Bi', data, off)
                    self.assertEqual(op, 0xe8)
                    self.assertEqual(binding[symbol], [1, start + off + 5 + disp - 0x10000])
            for unit in self.units.values():
                if target in unit['targets'] and unit['source'].startswith('game/'):
                    other = unit['targets'][target]['bindings']
                    for key in binding.keys() & other.keys():
                        if not key.startswith('@'):
                            self.assertEqual(binding[key], other[key], (unit['name'], key))
            if name == 'cfgfile':
                self.assertEqual(binding['_macro_template'], [1, address + 0x370 - 0x10000])
                self.assertEqual(struct.unpack_from('<6I', data, 152),
                                 tuple(start + off - 0x10000
                                       for off in (1795, 1817, 1807, 1847, 1817, 1817)))
                self.assertEqual(struct.unpack_from('<I', data, 1791), (start + 152 - 0x10000,))
            spans = placement.get('inline_assembly', {}).get('ranges', [])
            expected = {'rts': [(0x8d, '29c4')],
                        'cfginput': [(0x2ef, '8b9424a4000000'), (0x6eb, '8b9424a4000000')]}
            self.assertEqual([(span['offset'], span['bytes']) for span in spans],
                             expected.get(name, []))
            for span in spans:
                off, code = span['offset'], bytes.fromhex(span['bytes'])
                self.assertEqual(data[off:off + len(code)], code)
        for symbol, addresses in incoming.items():
            for pc in addresses:
                src, = [p for p in layout if p['address'] <= pc < p['address'] + p['size']]
                op, disp = struct.unpack_from('<Bi', self.read(target, src), pc - src['address'])
                self.assertEqual(op, 0xe8)
                self.assertEqual(entries[symbol], [1, pc + 5 + disp - 0x10000])

    def test_retail(self):
        self.verify('retail-1.0', 0x5b2e0, [
            '5b665ed2b810a65b9719a96217ad22b18a69f211958134b9a5f62ec60f8a92cf',
            '180096a0c04172e1c60d7bd1aeab3c3f24568dfc28b878dad4a5c36bc9497721',
            '0a49ce97ff8221cae22d845daf10bc5512d44cd1a2998f039cb8f1306e35422a',
        ], {
            'rts': (869, 39,
                'cf8b4a896b58b1f7f8f259a374193667f8dd3b48c9b1be54d3dac27a282597d8',
                'd27d420b1d8ddd1a16293e01d93618157038a4c93ebd77c9013afb3497113b3b'),
            'cfgname': (786, 30,
                'b9d4e635629f557570173d292881cb8dc84dae5490b8802fb67572c072858cb1',
                'e094a7cbe441df039bec5dffd7f7ba1e9904c909ffc376d6886497d431619014'),
            'cfgdef': (140, 17,
                '1df704fa2caca358a1f9fbc9301545ff9bb74f712f7384db3d699a4d3f81c414',
                '44f7f315a9ab98cae7254e21c4b46ee861d0039961a86867fbc40c9faa56ded9'),
            'cfginput': (1865, 51,
                '68071a4fedeedcaea82b419519a06e276dbbe8039c59cebb82b00c24fa6c5a04',
                'f63c1bf862bee9275b2f4eb069659f293658e0de2bd6008fac6f52dbda01aca6'),
            'cfgfile': (2734, 326,
                'c43a016e710b6f38a374e9454b724d59b1b3daa2d8fa374f3b68b87551c43894',
                '4c39a2adf384b12d9024c88396e810b1f47444dc3ef07815b8ec1a415d0a2094'),
        }, {
            'RTS_GetSound_': (0x11331, 0x208ba),
            'RTS_NumSounds_': (0x2088b,),
            'CONFIG_GetSetupFilename_': (0x2181e,),
            'CONFIG_WriteSetup_': (0x216de, 0x59fb7),
            'CONFIG_ReadSetup_': (0x21823,),
            'readsavenames_': (0x218bb,),
        })

    def test_update(self):
        self.verify('update', 0x587a0, [
            'e51082db53c8f6b4770c70798b3abc76618c43b84954ec30780b523dda88cada',
            '4d0c86516d968b3694fe6a9bdad2885c0b1e7373ed78816ba485831fea54a5c4',
            'aa2cf2b31e1111d29841a1a691c1c12d65ae9a60801c01c38469848cfd30c143',
        ], {
            'rts': (869, 39,
                '5ff5fb67ce5879aaf23ac9cf4b6fc3a73b5020fa35d584d621707548e49d66a2',
                '44865caf635e07684700ddf56f1aa76852c80c89ed742fb63b2f7a8eadce0ccf'),
            'cfgname': (786, 30,
                '117b6e94123dccc8ea1e07095d7e24df4129903e4b3a810a9eccd620a1da5422',
                'f2ecec116b8227b24c5301294a195735bb538c78d3877594e6c29628a9af86c1'),
            'cfgdef': (140, 17,
                '9388da9a4ad6d05e398d6ddc851f2b7a48d2eb991490fc725ec26e27ecb758a5',
                '61cc295484b6a110810498d3973f91871b663198a336c446a0ded4c0715fc660'),
            'cfginput': (1865, 51,
                '33a14a0dc1b525db1b06b4dc50007da1386ce3d26b05fe0edc7cb5bcc7027277',
                '9d7272539e5944accc159a8ced4b7457eb2f34b66bd7ce51d27b0e1b0f2d3042'),
            'cfgfile': (2734, 326,
                'e597052e1ca0c4ba8941f80a52ecdc23e7856f67f9c3e99453d41e75dcd8f238',
                'ef692b2bcbd2e23ffd871e5bc2a4aa523a64de6096ad17b2ccbda39ef4f4a904'),
        }, {
            'RTS_GetSound_': (0x11331, 0x20c2a),
            'RTS_NumSounds_': (0x20bfb,),
            'CONFIG_GetSetupFilename_': (0x21b8e,),
            'CONFIG_WriteSetup_': (0x21a4e, 0x57477),
            'CONFIG_ReadSetup_': (0x21b93,),
            'readsavenames_': (0x21c2b,),
        })
