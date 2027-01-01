"""Check playback, panning and pickup scoring against both EPB controls."""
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


class PlaybackTests(unittest.TestCase):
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
        parts = self.layout[target]
        row, = [p for p in parts if p['address'] == address]
        if name == 'sndplay':
            size, gap, count = 2428, 4, 117
            names = ('loadsound_', 'play_xyz_', 'sound_')
            offsets = (0, 240, 1888)
            lengths = (230, 1633, 540)
            inline = ((824, 10), (867, 6), (2033, 6))
            helpers = {'src/game/actabs.h:klabs': 12, 'src/game/snddiv.h:divscale14': 10}
            start, end, original = address, address + 2432, 12
            calls = {
                'kopen4load_': (0x4d,),
                'sprintf_': (0x65,),
                'FTA_': (0x92,),
                'kfilelength_': (0xa2,),
                'allocache_': (0xc3,),
                'kread_': (0xd2,),
                'kclose_': (0xd9,),
                'FX_VoiceAvailable_': (0x158, 0x7c2),
                'sound_': (0x1c5,),
                'FindDistance3D_': (0x2d0,),
                'rand_': (0x378, 0x388, 0x804, 0x817),
                'cansee_': (0x3ff,),
                'badguy_': (0x525,),
                'stop_last_voice_': (0x53b,),
                'getangle_': (0x581,),
                'loadsound_': (0x5a2, 0x83e),
                'FX_PlayLoopedVOC_': (0x661, 0x8c9),
                'FX_PlayLoopedWAV_': (0x693, 0x909),
                'FX_PlayVOC3D_': (0x6c2, 0x936),
                'FX_PlayWAV3D_': (0x6e1, 0x958),
            }
        elif name == 'sndpan':
            size, gap, count = 1460, 12, 64
            names = ('stopenvsound_', 'pan3dsound_', 'release_sound_', 'clearsoundlocks_')
            offsets = (0, 128, 992, 1376)
            lengths = (113, 849, 380, 84)
            inline = ((598, 10),)
            helpers = {'src/game/snddiv.h:divscale14': 10}
            start, end, original = address, address + 5336, 17
            calls = {
                'FX_StopSound_': (0x5b,),
                'getangle_': (0x1cc,),
                'FindDistance3D_': (0x1ed,),
                'cansee_': (0x2b6,),
                'stop_last_voice_': (0x329,),
                'loadsound_': (0x347,),
                'FX_Pan3D_': (0x39e,),
            }
        else:
            size, gap, count = 1148, 4, 31
            names = ('getspritescore_',)
            offsets, lengths = (0,), (1148,)
            inline, helpers, calls = (), {}, {}
            start, end = (0x48804, 0x4d1b0) if target == 'update' else (0x4b214, 0x4fe50)
            original = None

        pad, = [p for p in parts if p['address'] == address + size]
        self.assertEqual((row['size'], pad['size'], pad['relocations']), (size, gap, []))
        self.assertEqual(assemble_audit(self.nasm, self.tmp, pad['source'], pad['bindings']),
                         {'data_or_padding': gap})
        # The settings reader now spans the old PART 17 boundary.
        # Compare exactly the original window, including its final partial row.
        joined = b''.join(self.read(target, p)[:end - p['address']]
                          for p in parts if start <= p['address'] < end)
        self.assertEqual(len(joined), end - start)
        self.assertEqual(sha256(joined).hexdigest(), hashes[0])
        if original is not None:
            old = build_epb.assemble(self.nasm, self.tmp, row['source'],
                                     dict(row['bindings'], PART=original))
            self.assertEqual(old, joined)
        image = self.read(target, row)
        self.assertEqual(sha256(image).hexdigest(), hashes[1])
        sites = row['relocations']
        serial = json.dumps([address, size, sites], separators=(',', ':'))
        self.assertEqual((len(sites), sha256(serial.encode()).hexdigest()), (count, hashes[2]))

        placement = self.units[name]['targets'][target]
        self.assertEqual((placement['source'], placement['address']), (row['source'], address))
        binding = placement['bindings']
        self.assertEqual(placement['instruction_ranges'], [list(p) for p in zip(offsets, lengths)])
        for symbol, off, n in zip(names, offsets, lengths, strict=True):
            self.assertEqual(binding[symbol], [1, address + off - 0x10000])
            if symbol == 'play_xyz_':
                self.assertEqual(image[off + n - 3:off + n], bytes.fromhex('c20400'))
            else:
                self.assertEqual(image[off + n - 1], 0xc3)
        for unit in self.units.values():
            if target not in unit['targets'] or not unit['source'].startswith('game/'):
                continue
            other = unit['targets'][target]['bindings']
            for key in other.keys() & binding.keys():
                self.assertEqual(other[key], binding[key], (unit['name'], key))

        audit = assemble_audit(self.nasm, self.tmp, row['source'], row['bindings'])
        self.assertEqual((audit['assembly'], audit['data_or_padding']),
                         (sum(lengths), size - sum(lengths)))
        spans = placement.get('inline_assembly', {}).get('ranges', [])
        for span, (off, n) in zip(spans, inline, strict=True):
            self.assertEqual(span['offset'], off)
            self.assertEqual(image[off:off + n], bytes.fromhex(span['bytes']))
        counts = {'authored_inline_assembly': sum(helpers.values())}
        self.assertEqual(dict(retained_counts(placement, counts)), helpers)

        def transfer(pc, symbol):
            src, = [p for p in parts if p['address'] <= pc < p['address'] + p['size']]
            raw = self.read(target, src)
            off = pc - src['address']
            # Most animation cues tail-call sound(). The double cue starts with a CALL.
            first = 0x44cb2 if target == 'update' else 0x47782
            tails = (0, 10, 60, 70, 80, 124, 134, 144, 154, 184, 208, 218, 272, 282,
                     292, 325, 345, 355)
            tail = symbol == 'sound_' and pc - first in tails
            self.assertEqual(raw[off], 0xe9 if tail else 0xe8, hex(pc))
            disp, = struct.unpack_from('<i', raw, off + 1)
            self.assertEqual(binding[symbol], [1, pc + 5 + disp - 0x10000])

        for symbol, addresses in incoming.items():
            for pc in addresses:
                transfer(pc, symbol)
        for symbol, offsets in calls.items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.verify('retail-1.0', 'sndplay', 0x5a320, (
            '70611a598d6d6f064cf6c6b92a0e5da0c8a79443ae7df448906302aad4765db8',
            'b90c9c2bda800e505cd8b20c9f19aedd1b1866ed5a7b5d1f4a4022add234bbe9',
            '3608c32f0016306ffa6eb2137691208abf8c97eb103d0981cd99d92bf611f838',
        ), {
            'sound_': (
                0x11159, 0x12b63, 0x12b6d, 0x2164d, 0x246ee, 0x24dd2, 0x24dde, 0x24ea2,
                0x24f16, 0x2508e, 0x25204, 0x25422, 0x25449, 0x25470, 0x25497, 0x254ba,
                0x2557b, 0x25b3b, 0x25c25, 0x25c5a, 0x25e52, 0x2601f, 0x26040, 0x26189,
                0x2a13f, 0x2dff1, 0x42c05, 0x42d2d, 0x42f78, 0x450ad, 0x4599c, 0x476bd,
                0x476c9, 0x476d5, 0x476e1, 0x4771b, 0x47727, 0x47733, 0x4773d, 0x47749,
                0x47755, 0x47761, 0x47782, 0x4778c, 0x477be, 0x477c8, 0x477d2, 0x477fe,
                0x47808, 0x47812, 0x4781c, 0x4783a, 0x47852, 0x4785c, 0x47892, 0x4789c,
                0x478a6, 0x478c7, 0x478d1, 0x478db, 0x478e5, 0x49b3f, 0x4b6c9, 0x4b82a,
                0x57d59, 0x5a277,
            ),
            'play_xyz_': (0x55f62, 0x55f9f, 0x561d6, 0x561f9, 0x56248, 0x5acd4),
            'loadsound_': (0x5b067,),
        })
        self.verify('retail-1.0', 'sndpan', 0x5ad20, (
            '3a480091f3aa5ec3e75fdbbdb5e3e068d6b7b262294c6ee836481c562dc2340a',
            'b8948800c5a9b23197bfa266ee0fc3a18685e0da2630abb4777eed05eed8a538',
            '1eed142ef8c0ca003f8d144c0bf4d7b51f4f8ff177087f252fcb00cd860d8f5b',
        ), {
            'clearsoundlocks_': (
                0x1791c, 0x20a16, 0x22054, 0x2217d, 0x22c14, 0x22e9e, 0x24c2b, 0x25045,
                0x251fa, 0x25363, 0x253ef, 0x254fa, 0x25545, 0x2d246, 0x2d32d, 0x3f7ee,
                0x40071, 0x447e8, 0x4b812, 0x52e08, 0x58690,
            ),
            'pan3dsound_': (0x248ef,),
            'stopenvsound_': (0x2a019, 0x2a09d),
            'release_sound_': (0x4b9d2, 0x590b7, 0x5ad16),
        })
        self.verify('retail-1.0', 'pickup', 0x4dd30, (
            'c9ce85d158bc87a2c89f45502dd07edfb369bdc7b160bb77bd8288413a808f65',
            '4c345434308170c7145c468ddbaea441b8b579b3dcceee89a9064744c09d1421',
            '9d23ee128343e2e72d26f2f2124255f54d3666b8c215e1581badfed2009dd948',
        ), {
            'getspritescore_': (0x4f740,),
        })

    def test_update(self):
        self.verify('update', 'sndplay', 0x577e0, (
            'db60848c599676b33323033b2f9500a590db1c47637fc3cc21da542648981298',
            '543fdee2500f9f053acefddd0ae63f2dea7272f8466a8f3adba5c9dff51d94f5',
            '5eb38866e0e532bb1d36d7468fd787f401bc8b14f68134fc7fa01c30ea57c5f1',
        ), {
            'sound_': (
                0x11159, 0x12b63, 0x12b6d, 0x219bd, 0x24a2e, 0x25112, 0x2511e, 0x251e2,
                0x25256, 0x253ce, 0x25544, 0x25762, 0x25789, 0x257b0, 0x257d7, 0x257fa,
                0x258bb, 0x25e7b, 0x25f65, 0x25f9a, 0x26192, 0x2635f, 0x26380, 0x264c9,
                0x2a50f, 0x3ff41, 0x40067, 0x402b1, 0x423e5, 0x42ec8, 0x44bed, 0x44bf9,
                0x44c05, 0x44c11, 0x44c4b, 0x44c57, 0x44c63, 0x44c6d, 0x44c79, 0x44c85,
                0x44c91, 0x44cb2, 0x44cbc, 0x44cee, 0x44cf8, 0x44d02, 0x44d2e, 0x44d38,
                0x44d42, 0x44d4c, 0x44d6a, 0x44d82, 0x44d8c, 0x44dc2, 0x44dcc, 0x44dd6,
                0x44df7, 0x44e01, 0x44e0b, 0x44e15, 0x46ff3, 0x471d6, 0x473b1, 0x47569,
                0x47721, 0x48de6, 0x551f6, 0x57737,
            ),
            'play_xyz_': (0x53312, 0x5334f, 0x53586, 0x535a9, 0x535f8, 0x58194),
            'loadsound_': (0x58527,),
        })
        self.verify('update', 'sndpan', 0x581e0, (
            '917dbabc1e67ab30c20ade80607b346226e24b962e983e7a7a882040de909951',
            'd6e8c2893c9982c0fa0afdf9d82208e589e237ef4e4264d39151726fa88ad5c3',
            '623398bf08df834d9c84ecd8a0e2e0dc45930d2f203275758967dfa09354fbef',
        ), {
            'clearsoundlocks_': (
                0x17c0c, 0x20d86, 0x223a4, 0x224c0, 0x22f54, 0x231de, 0x24f6b, 0x25385,
                0x2553a, 0x256a3, 0x2572f, 0x2583a, 0x25885, 0x2d7a6, 0x2d88d, 0x3cb1e,
                0x3d3a1, 0x41b23, 0x48dce, 0x501a8, 0x55b50,
            ),
            'pan3dsound_': (0x24c2f,),
            'stopenvsound_': (0x2a3e9, 0x2a46d),
            'release_sound_': (0x56577, 0x581d6),
        })
        self.verify('update', 'pickupu', 0x4b070, (
            '0a74ea59d41eeb42d34b338ea3439f6214c040734a89f637b0bdcfd4be9fd0cc',
            '151d7f30fa2aaff53b1ed9284d4fc96fbc9351398818e6801875c85b17b7e61e',
            '59b878ba53f286323213eccc0eee09b89e8d4745d43d399753d137f3aa0e9085',
        ), {
            'getspritescore_': (0x4caaa,),
        })



if __name__ == '__main__':
    unittest.main()
