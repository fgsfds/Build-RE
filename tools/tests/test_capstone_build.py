"""Independent EPB controls for the two Capstone source releases."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_raster
import qualify_shared_engine as build

# Original unlinked public bytes and ordered (site, relative, symbol, addend)
# from the shared ENGINE.OBJ and Witchaven's MULTI.OBJ. Keep the engine
# and network inputs independent of the two linked GAME.EXE addresses.
PUBLICS = {
    'clipinsidebox_': (235, 'ce81e84d4453f9d5f6b0a7671f2822742a70322c846241dfb10f472f91e47f2b',
                       [(19, False, '_wall', 0), (41, False, '_wall', 0)]),
    'clipinsideboxline_': (225, '0061274d37723e8ce92d7fcf4436fd5f2d5914310ab10d1078c926a96ea16123', []),
    'animateoffs_': (139, 'b852670c56a1c0cc3e2cb6969d04c37e2378cfaa30c95d074ffdbcff15f31353',
                     [(12, False, '_picanm', 0), (21, False, '_totalclocklock', 0),
                      (32, False, '_picanm', 0), (47, False, '_picanm', 0)]),
    'insertsprite_': (21, 'df7cbd15e13c0f1e6419ce1ae35705c341de787843bf8c77e544a5a7cf8c0fd3',
                      [(7, True, 'insertspritestat_', 0), (15, True, 'insertspritesect_', 0)]),
    'deletesprite_': (20, '0b5baeaad49a5e8296c3940013a5f2898c2d20b6160c7eb9d37c408d3853e63e',
                      [(7, True, 'deletespritestat_', 0), (14, True, 'deletespritesect_', 0)]),
    'lastwall_': (80, '594e86c5ceee2ab6503c9ea6c383bae4314a8ad5e2737cbf0cf2deb9fee6e915',
                  [(20, False, '_wall', -24), (51, False, '_wall', 8)]),
    'initmouse_': (22, 'a0ea66f84d9215051e90cb34230795a5e4d5f49bdb8efed0b3fee6452e8c3ac6',
                   [(12, False, '_moustat', 0)]),
    'getmousevalues_': (68, '30e33fcbdae6d0d8058986a93c273e3b9a388df40b5d579d61e9c524acf18f25',
                        [(8, False, '_moustat', 0)]),
    'clear2dscreen_': (98, '0019a5ba05554030f8330e29ab1ba98fa1de6215159b6422d79384fd5114fa36',
                       [(5, False, '_pageoffset', 0), (11, False, '_qsetmode', 0),
                        (43, False, '_ydim16', 0)]),
    'initcrc_': (89, 'b9f83188672f37b6a1ab0cd3b6a30e24a521e8fb0b8d6eaa4ded4e0ef3e991b3', [(72, False, '_crctable', -4)]),
    'getcrc_': (72, '315d92da4c1287818f8bb9947a59e0925334ca65ec10c799fb8fa68430fc0419', [(50, False, '_crctable', 0)]),
}


class CapstoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.omf = build.INPUTS / 'omf'
        cls.layout = json.loads((cls.omf / 'layout.json').read_bytes())
        cls.plan = json.loads((build.INPUTS.parent / 'data/capstone-build.json').read_bytes())

    def member(self, key):
        blob = (self.omf / self.layout['inputs'][key]['file']).read_bytes()
        self.assertEqual(sha256(blob).hexdigest(), key)
        sections, symbols = build.read_object(blob, include_locals=True)
        return (sections[1]['data'], {name: off for seg, off, name in symbols if seg == 1},
                build.read_externals(blob), [f for f in build.read_fixups(blob) if f.segment == 1])

    def test_engine_and_crc_intervals(self):
        checked = []
        for source, module in [('shared/ENGINE.OBJ', 'engine'), ('whaven/MULTI.OBJ', 'mmulti')]:
            code, offsets, ext, fixups = self.member(build.BUILD_MODULES[module][1])
            for name in self.plan['publics'][source]:
                with self.subTest(public=name):
                    size, digest, fields = PUBLICS[name]
                    start = offsets[name]
                    self.assertEqual(sha256(code[start:start+size]).hexdigest(), digest)
                    actual = []
                    for f in fixups:
                        if f.offset < start+size and f.offset+f.width > start:
                            self.assertEqual((f.width, f.target[0]), (4, 2))
                            addend = struct.unpack_from('<i', code, f.offset)[0] + f.displacement
                            actual.append((f.offset-start, f.relative, ext[f.target[1]], addend))
                    self.assertEqual(actual, fields)
                    checked.append(name)
        self.assertEqual(checked, list(PUBLICS))

    def test_early_spritevline_is_the_masked_loop(self):
        code, offsets, _, fields = self.member(build_raster.MEMBER)
        self.assertEqual(self.plan['publics']['shared/A.OBJ'], ['SPRITEVLINE_'])
        start = offsets['MSPRITEVLINE_']
        self.assertEqual(start, 2816)
        digest = 'af98a834c950a6d485c6752e56d18061605630407ab3858d72d5fda766660861'
        self.assertEqual(sha256(code[start:start+28]).hexdigest(), digest)
        plain = offsets['SPRITEVLINE_']
        self.assertNotEqual(sha256(code[plain:plain+28]).hexdigest(), digest)
        # Both jumps run back before the public label. Compare the entire
        # 60-byte loop including its masked pixel test, excluding alignment.
        self.assertEqual(sha256(code[start-32:start+28]).hexdigest(),
                         '38925b069d50b2ff0ba3283ccedbc31624c31347c447fd39696d862423709813')
        self.assertFalse(any(f.offset < start+28 and f.offset+f.width > start-32 for f in fields))
