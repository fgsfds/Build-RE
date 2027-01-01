"""Check the demo and movement section, transfers, inline sites and loader records."""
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


class GameLoopTests(unittest.TestCase):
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
        parts = self.layout[target]
        loop, = [p for p in parts if p['address'] == address]
        pad, = [p for p in parts if p['address'] == address + 9373]
        self.assertEqual((loop['size'], pad['size'], pad['relocations']), (9373, 3, []))
        self.assertEqual(assemble_audit(self.nasm, self.tmp, pad['source'], pad['bindings']),
                         {'data_or_padding': 3})

        whole = build_epb.assemble(self.nasm, self.tmp, loop['source'], dict(loop['bindings'], PART=0))
        image = self.read(target, loop)
        self.assertEqual(image + self.read(target, pad), whole)
        self.assertEqual(sha256(whole).hexdigest(), hashes[0])
        self.assertEqual(sha256(image).hexdigest(), hashes[1])
        sites = loop['relocations']
        serial = json.dumps([address, len(image), sites], separators=(',', ':'))
        self.assertEqual((len(sites), sha256(serial.encode()).hexdigest()), (645, hashes[2]))

        update = target == 'update'
        placement = self.units['gloopu' if update else 'gameloop']['targets'][target]
        self.assertEqual((placement['source'], placement['address']), (loop['source'], address))
        binding = placement['bindings']
        names = ('opendemoread_', 'opendemowrite_', 'record_', 'closedemowrite_', 'playback_',
                 'moveloop_', 'fakedomovethingscorrect_', 'fakedomovethings_', 'domovethings_')
        offsets = (0, 688, 1232, 1488, 1632, 3040, 3216, 3680, 7776)
        lengths = (679, 540, 251, 138, 1400, 165, 456, 4090, 1597)
        self.assertEqual(placement['instruction_ranges'], [list(p) for p in zip(offsets, lengths)])
        for symbol, off, n in zip(names, offsets, lengths, strict=True):
            self.assertEqual(binding[symbol], [1, address + off - 0x10000])
            if symbol == 'fakedomovethingscorrect_':
                self.assertEqual(image[off + n - 2:off + n], bytes.fromhex('ebda'))
            else:
                self.assertEqual(image[off + n - 1], 0xc3)
        self.assertEqual(image[0x194a], 16 if update else 13)
        for unit in self.units.values():
            if target not in unit['targets'] or not unit['source'].startswith('game/'):
                continue
            other = unit['targets'][target]['bindings']
            for key in other.keys() & binding.keys():
                self.assertEqual(other[key], binding[key], (unit['name'], key))

        audit = assemble_audit(self.nasm, self.tmp, loop['source'], loop['bindings'])
        self.assertEqual((audit['assembly'], audit['data_or_padding']), (9316, 57))
        spans = placement['inline_assembly']['ranges']
        positions = {
            'copybufbyte': (61, (0x517, 0x8d5, 0x2159)),
            'klabs': (6, (0x1021, 0x1114, 0x123b, 0x12e2, 0x170a, 0x20a8)),
            'mulscale16': (6, (0x112a, 0x1a6b, 0x1aa0, 0x1ac9, 0x1adf, 0x1b40, 0x1b6c)),
            'sgn': (9, (0x198b, 0x19aa)),
            'ksgn': (8, (0x20c8,)),
        }
        for key, (n, wanted) in positions.items():
            found = [s for s in spans if s['declaration'].endswith(':' + key)]
            self.assertEqual(tuple(s['offset'] for s in found), wanted)
            for span in found:
                off = span['offset']
                self.assertEqual(image[off:off + n], bytes.fromhex(span['bytes']))
        self.assertEqual(dict(retained_counts(placement, {'authored_inline_assembly': 287})), {
            'src/game/copybyte.h:copybufbyte': 183, 'src/game/actabs.h:klabs': 36,
            'src/game/actmul.h:mulscale16': 42, 'src/game/gameloop.c:sgn': 18,
            'src/game/actsign.h:ksgn': 8,
        })

        def transfer(pc, symbol):
            src, = [p for p in parts if p['address'] <= pc < p['address'] + p['size']]
            raw = self.read(target, src)
            off = pc - src['address']
            self.assertEqual(raw[off], 0xe8)
            disp, = struct.unpack_from('<i', raw, off + 1)
            self.assertEqual(binding[symbol], [1, pc + 5 + disp - 0x10000])

        for symbol, addresses in incoming.items():
            for pc in addresses:
                transfer(pc, symbol)
        calls = {
            'kopen4load_': (0x48, 0x68),
            'kread_': (
                0x8d, 0x9e, 0xce, 0xe2, 0xf6, 0x10a, 0x11e, 0x132,
                0x146, 0x15a, 0x16e, 0x182, 0x19b, 0x1af, 0x1c3, 0x1d7,
                0x228,
            ),
            'kclose_': (0xae, 0x2d1, 0xb89, 0xb9f),
            'newgame_': (0x296,),
            'fopen_': (0x2e3,),
            'fwrite_': (
                0x303, 0x319, 0x330, 0x347, 0x35e, 0x375, 0x38c, 0x3a6,
                0x3c0, 0x3da, 0x3f4, 0x40e, 0x428, 0x442, 0x45c, 0x4a4,
                0x639,
            ),
            'dfwrite_': (0x59d, 0x60f),
            'fseek_': (0x61d,),
            'fclose_': (0x64f,),
            'flushperms_': (0x6b1,),
            'opendemoread_': (0x6c7,),
            'palto_': (0x6f9, 0x747),
            'drawbackground_': (0x706, 0x954),
            'menus_': (0x70b, 0xab8),
            'nextpage_': (0x738, 0xb4b),
            'enterlevel_': (0x787,),
            'KB_KeyWaiting_': (0x79c,),
            'FX_StopAllSounds_': (0x7af, 0xa39),
            'clearsoundlocks_': (0x7b4, 0xa3e),
            'KB_FlushKeyboardQueue_': (0x7e6, 0xad9),
            'kdfread_': (0x870,),
            'domovethings_': (0x880, 0x943, 0xc70),
            'nonsharedkeys_': (0x95e,),
            'displayrooms_': (0x9c0,),
            'displayrest_': (0x9c7,),
            'getpackets_': (0x9f6, 0xb46, 0xc11),
            'intomenusounds_': (0xa62,),
            'typemode_': (0xa88,),
            'CONTROL_GetInput_': (0xac8,),
            'CONTROL_ClearButton_': (0xae3,),
            'operatefta_': (0xb19,),
            'fakedomovethings_': (0xc0a, 0xe51),
            'getzrange_': (0xfe2,),
            'getflorzofslope_': (0xff7, 0x10e0, 0x110d),
            'updatesector_': (0x10c9, 0x133a),
            'getceilzofslope_': (0x11b0,),
            'badguy_': (0x1208,),
            'getangle_': (0x1268,),
            'clipmove_': (0x1325, 0x1bc2),
            'pushmove_': (0x1369, 0x1bef),
            'floorspace_': (0x161e,),
            'ceilingspace_': (0x1629,),
            'integer_abs_': (0x1aef, 0x1b00),
            'saveplayer_': (0x1ec9,),
            'strcpy_': (0x1eff, 0x1f4c, 0x1fbe, 0x1fde),
            'strcat_': (0x1f0e, 0x1fcd),
            'FTA_': (0x1f38, 0x1f76, 0x2008),
            'loadplayer_': (0x1f83,),
            'updateinterpolations_': (0x21b9,),
            'closedemowrite_': (0x21e7,),
            'gameexit_': (0x21fa, 0x230e),
            'sound_': (0x228e,),
            'vscrn_': (0x22a4,),
            'sprintf_': (0x22be,),
            ('setpal_' if update else 'quickkill_'): (0x22e0,),
            'deletesprite_': (0x22ec,),
            'adduserquote_': (0x22f6,),
            'record_': (0x23dc,),
            'krand_': (0x23eb,),
            'movedummyplayers_': (0x23f6,),
            'cheatkeys_': (0x2409,),
            'processinput_': (0x241a,),
            'checksectors_': (0x2421,),
            'movefta_': (0x2440,),
            'moveweapons_': (0x2445,),
            'movetransports_': (0x244a,),
            'moveplayers_': (0x244f,),
            'movefallers_': (0x2454,),
            'moveexplosions_': (0x2459,),
            'moveactors_': (0x245e,),
            'moveeffectors_': (0x2463,),
            'movestandables_': (0x2468,),
            'doanimations_': (0x246d,),
            'movefx_': (0x2472,),
            'fakedomovethingscorrect_': (0x2477,),
            'animatewalls_': (0x2485,),
            'movecyclers_': (0x248a,),
            'pan3dsound_': (0x248f,),
        }
        for symbol, offsets in calls.items():
            for off in offsets:
                transfer(address + off, symbol)

    def test_retail(self):
        self.verify('retail-1.0', 0x22460, (
            '6d5f1ea5a73474a2f9888b79c36ebd928886d02fb40244de4d32be67928bd609',
            '8313d41dd40be3738e233ac186501ea7de44cc1c873b0dfeac44e345762cdf1c',
            'b8059d7703dfed6c301d895d7e7c07b95304b24b8d2ee39fe2fb027e87a2c95a',
        ), {
            'closedemowrite_': (0x16078, 0x2225f, 0x442e6, 0x45844, 0x4b6bf, 0x4b96b),
            'playback_': (0x2216d,),
            'moveloop_': (0x22204,),
            'opendemowrite_': (0x53002,),
        })

    def test_update(self):
        self.verify('update', 0x227a0, (
            '3302c95cb3825a75d1392b892f8153d3c8e565715a82a72f6977317107948e6f',
            'bd019d7d95031389e07bb1b32b6fa76c35a666f25de9c2525f45721f1f6c9ea1',
            'f4246a18087444565ced50b37e88d8567caab20979c08db8b1b11fc84a221e7a',
        ), {
            'closedemowrite_': (0x16038, 0x225a4, 0x41621, 0x42d70),
            'playback_': (0x224b0,),
            'moveloop_': (0x22549,),
            'opendemowrite_': (0x503a7,),
        })


if __name__ == '__main__':
    unittest.main()
