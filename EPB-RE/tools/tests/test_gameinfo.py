"""Verify EPB sound initialization, player information and DOS service controls."""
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


class GameInfoTests(unittest.TestCase):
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
        placement = self.units[name]['targets'][target]
        binding = placement['bindings']
        body, = [p for p in layout if p['address'] == address]
        self.assertEqual((placement['source'], placement['address']), (body['source'], address))
        image = self.read(target, body)
        self.assertEqual(sha256(image).hexdigest(), hashes[1])
        if name == 'sndstart':
            size, lead, tail, site_count = 559, 41, 1, 30
            symbols = ('audio_abort_', 'SoundStartup_', 'SoundShutdown_', 'MusicStartup_')
            ranges = [[0, 67], [80, 272], [352, 38], [400, 159]]
            original = dict(AUDIO_PART=0, FIRST_PART=2)
            callback = self.units['sndpan']['targets'][target]['bindings']['release_sound_']
            self.assertEqual(binding['dos_release_sound_'], callback)
            self.assertEqual([r for r in body['relocations'] if r[3] == 1],
                             [[0x140, 7, 16, *callback]])
            self.assertEqual(struct.unpack_from('<I', image, 0x140)[0], callback[1])
            # Both short branches return through the last byte of SoundStartup.
            for off in (0x167, 0x170):
                op, disp = struct.unpack_from('<Bb', image, off)
                self.assertEqual((op, off + disp + 2), (0x74, 351))
            calls = {
                'SoundShutdown_': (0x3,),
                'uninittimer_': (0x8,),
                'uninitengine_': (0xd,),
                'CONTROL_Shutdown_': (0x12,),
                'CONFIG_WriteSetup_': (0x17,),
                'KB_Shutdown_': (0x1c,),
                'uninitgroupfile_': (0x21,),
                'unlink_': (0x2b,),
                'puts_': (0x32, 0x177),
                'exit_program_': (0x3c,),
                'FX_SetupSoundBlaster_': (0x96, 0x1f7),
                'FX_Init_': (0xff,),
                'FX_SetVolume_': (0x10f,),
                'FX_GetReverseStereo_': (0x11d,),
                'FX_SetReverseStereo_': (0x12c,),
                'audio_abort_': (0x13a, 0x152, 0x221),
                'FX_SetCallBack_': (0x144,),
                'FX_Shutdown_': (0x169,),
                'trigger_handler_': (0x181,),
                'MUSIC_Init_': (0x207,),
                'MUSIC_SetVolume_': (0x215,),
            }
        else:
            size, lead, tail, site_count = 914, 6, 2, 47
            symbols = ('getnames_', 'writestring_', 'testcd_', 'copyprotect_')
            ranges = [[0, 447], [448, 73], [528, 278], [816, 98]]
            original = dict(COMMAND_PART=4)
            self.assertEqual(image[518:521], bytes.fromhex('c20c00'))
            calls = {
                'toupper_': (0x10, 0x2f, 0x225),
                'sendpacket_': (0x89, 0x118, 0x183),
                'waitforeverybody_': (0xf4,),
                'getpackets_': (0x198,),
                'trigger_handler_': (0x1b5,),
                'fopen_': (0x1d5, 0x349),
                'fprintf_': (0x1f4,),
                'fclose_': (0x1fe, 0x367),
                'int386_': (0x241, 0x27a),
                'int386x_': (0x2c9,),
                'open_': (0x2ed,),
                'filelength_': (0x306,),
                'close_': (0x30f,),
                'fscanf_': (0x35d,),
                'strcat_': (0x373,),
                'testcd_': (0x37a,),
            }
        self.assertEqual((len(image), placement['instruction_ranges']), (size, ranges))
        for symbol, (off, length) in zip(symbols, ranges, strict=True):
            self.assertEqual(binding[symbol], [1, address - 0x10000 + off])
            if symbol not in ('SoundShutdown_', 'writestring_'):
                self.assertEqual(image[off + length - 1], 0xc3)
        sites = body['relocations']
        serial = json.dumps([address, size, sites], separators=(',', ':'))
        self.assertEqual((len(sites), sha256(serial.encode()).hexdigest()), (site_count, hashes[2]))
        audit = assemble_audit(self.nasm, self.tmp, body['source'], body['bindings'])
        self.assertEqual(audit['assembly'], sum(length for _, length in ranges))
        before, = [p for p in layout if p['address'] == address - lead]
        after, = [p for p in layout if p['address'] == address + size]
        self.assertEqual((before['size'], after['size']), (lead, tail))
        for p in before, after:
            self.assertEqual(p['relocations'], [])
            self.assertEqual(assemble_audit(self.nasm, self.tmp, p['source'], p['bindings']),
                             {'data_or_padding': p['size']})
        arguments = dict(body['bindings'], START_ADDRESS=hex(address - lead), **original)
        earlier = build_epb.assemble(self.nasm, self.tmp, body['source'], arguments)
        joined = self.read(target, before) + image + self.read(target, after)
        self.assertEqual(earlier, joined)
        self.assertEqual(sha256(earlier).hexdigest(), hashes[0])
        for unit in self.units.values():
            if target in unit['targets'] and unit['source'].startswith('game/'):
                other = unit['targets'][target]['bindings']
                for key in other.keys() & binding.keys():
                    self.assertEqual(binding[key], other[key], (unit['name'], key))

        def transfer(pc, symbol):
            src, = [p for p in layout if p['address'] <= pc < p['address'] + p['size']]
            op, distance = struct.unpack_from('<Bi', self.read(target, src), pc - src['address'])
            tail_jump = name == 'sndstart' and pc == address + 0x181
            self.assertEqual(op, 0xe9 if tail_jump else 0xe8)
            self.assertEqual(binding[symbol], [1, pc + 5 + distance - 0x10000])

        for symbol, pc in incoming.items():
            transfer(pc, symbol)
        for symbol, offsets in calls.items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.verify('retail-1.0', 'sndstart', 0x59fa0, (
            '77f1d0285c1ea638dc702b77239755c3967bbaeff8f3e14ae7a526cf60e56bf0',
            'ebedb69ed76490e276b9b097682b55f4f78d99f7e2196198573fd138c834a9a2',
            '6b58a53a11cf5be8d01bc9966de4f12f368d73bb199a253f327bc23d6f6a64ed',
        ), {
            'SoundShutdown_': 0x216c5,
            'MusicStartup_': 0x21940,
            'SoundStartup_': 0x2194f,
        })
        self.verify('retail-1.0', 'gameinfo', 0x219e0, (
            'fa3cfac8f2033c2f6344fe96dbe05bd78d6439dea71a2a84bfdb7aca20e95878',
            '434efdac39edadb0e88fcc1b4fece558146dd9c5b0a042f711f1e01252637528',
            '0fe63713375165b43d694ceaaa948a6c0bdf1d7a45700008bf64f0875297eba5',
        ), {
            'getnames_': 0x21999,
        })

    def test_update(self):
        self.verify('update', 'sndstart', 0x57460, (
            '1b05595b0d50e2acc9fc90945c098c6bfd485367f2fba13cdcc6d4f5072a8243',
            '86027a758b19081016b905bd14562e6add119bf5d125fa45b11a5e97e09d8872',
            'e44e83ca03af83e6acba38cd223d61b179e4a09c5feba705b8488671bca90f22',
        ), {
            'SoundShutdown_': 0x21a35,
            'MusicStartup_': 0x21cb0,
            'SoundStartup_': 0x21cbf,
        })
        self.verify('update', 'gameinfo', 0x21d50, (
            '0ff254df897a35e3de20ba225c2c3db14683113cd6bd0d1e3ef9c46b16900641',
            'ccac2cb554d997c24d3892d65e27145e98d5686eaf6a14a3ae6d62cc78191fff',
            '73906f469fc392c8ea334f2818a7cc73d89e9b9ba25268b999ca26c10defdec5',
        ), {
            'getnames_': 0x21d09,
        })

    def test_menu_sound_frame(self):
        cases = {
            'retail-1.0': (
                0x5a240, (0x17921, 0x22ec2),
                '71d98ac520776b7ea3d022ae857d2f63a88e7634e1f7e39d1b6fd7749f28d787',
                '4016b09ed1bee8e349d3d5a5c31f18e2e15544f5359bba7944e4ff42970777fd'),
            'update': (
                0x57700, (0x17c11, 0x23202),
                'e3400625cbf654c4b572a0911e09825b40bab8d3de4d45ccefe40cf845805815',
                '2fe757686f7ac6cef0a8fddfdc7dd9f2a626e9ef834efd168d9e8979c0cb8e7e'),
        }
        for target, (start, callers, digest, site_hash) in cases.items():
            layout = self.layout[target]
            unit = self.units['sndmenu']['targets'][target]
            body, = [p for p in layout if p['address'] == start]
            data = self.read(target, body)
            self.assertEqual(sha256(data).hexdigest(), digest)
            serial = json.dumps([start, 93, body['relocations']], separators=(',', ':'))
            self.assertEqual(sha256(serial.encode()).hexdigest(), site_hash)
            self.assertEqual((unit['address'], unit['instruction_ranges']), (start, [[0, 93]]))
            audit = assemble_audit(self.nasm, self.tmp, body['source'], body['bindings'])
            self.assertEqual(audit, {'assembly': 93})
            bindings = unit['bindings']
            self.assertEqual(bindings['intomenusounds_'], [1, start - 0x10000])
            table = bindings['_menu_samples'][1] + 0x10000
            lead, = [p for p in layout if p['address'] == table - 9]
            self.assertEqual(struct.unpack('<16h', self.read(target, lead)[9:]),
                             (17, 38, 200, 6, 69, 1, 2, 3, 109, 156, 9, 13, 14, 213, 7, 219))
            for p, _, _, obj, off in body['relocations']:
                symbol = '_menu_samples' if p == 24 else '_next_sample'
                self.assertEqual(bindings[symbol], [obj, off])
            self.assertEqual(bindings['sound_'],
                             self.units['sndplay']['targets'][target]['bindings']['sound_'])
            for pc in (*callers, start + 55):
                src, = [p for p in layout if p['address'] <= pc < p['address'] + p['size']]
                op, disp = struct.unpack_from('<Bi', self.read(target, src), pc - src['address'])
                symbol = 'sound_' if pc == start + 55 else 'intomenusounds_'
                self.assertEqual(op, 0xe8)
                self.assertEqual(bindings[symbol], [1, pc + 5 + disp - 0x10000])
