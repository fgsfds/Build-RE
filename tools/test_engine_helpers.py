"""Keep shared VESA header assembly separate from compiler output."""
import json
import unittest

from code_attribution import attribution_source, engine_helper_bytes
import link_enginera as engine
from rdh import ROOT
from verify_control import CODE


class EngineHelperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bindings = json.loads((ROOT / "tools/data/enginera-bindings.json").read_bytes())
        module = next(m for m in engine.MODULES if m.name == "ENGINE")
        code, _, _, _ = engine.link(ROOT / "tools/inputs/rides-again/enginera",
                                    module, bindings["ENGINE"])
        cls.cases = {}
        for name, address, size, _ in CODE:
            if name in ("ExitVBEBuf", "DPMI_int86", "DPMI_int86x", "krecip", "plotpixel"):
                start = address - module.base
                cls.cases[name] = attribution_source(name), code[start:start + size]

    def test_relocated_inline_sequences(self):
        self.assertEqual(set(self.cases), {"ExitVBEBuf", "DPMI_int86", "DPMI_int86x", "krecip", "plotpixel"})
        for name, (text, code) in self.cases.items():
            self.assertEqual(engine_helper_bytes(name, text, code, ()),
                             {"krecip": 55, "plotpixel": 2}.get(name, 42))

    def test_modified_helper_or_memory_operand_rejects(self):
        for name, (text, code) in self.cases.items():
            old, marker = ("fild", "db05") if name == "krecip" else ("mov ods", "668c1d")
            if name == "plotpixel":
                old, marker = "mov byte ptr", "01cf88"
            bad = bytearray(code)
            bad[bad.index(bytes.fromhex(marker)) + len(bytes.fromhex(marker))] ^= 1
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    engine_helper_bytes(name, text.replace(old, "nop"), code, ())
                with self.assertRaises(ValueError):
                    engine_helper_bytes(name, text, bad, ())
                with self.assertRaises(ValueError):
                    engine_helper_bytes(name, text, code, [(0, b"x")])

    def test_capstone_entry_points(self):
        """Compare original OMF bytes and symbolic fields before applying the RDH layout."""
        from hashlib import sha256
        cases = {
            "insertsprite_": ("df7cbd15e13c0f1e6419ce1ae35705c341de787843bf8c77e544a5a7cf8c0fd3",
                              [(7, True, "insertspritestat_", 0), (15, True, "insertspritesect_", 0)]),
            "deletesprite_": ("0b5baeaad49a5e8296c3940013a5f2898c2d20b6160c7eb9d37c408d3853e63e",
                              [(7, True, "deletespritestat_", 0), (14, True, "deletespritesect_", 0)]),
            "initmouse_": ("a0ea66f84d9215051e90cb34230795a5e4d5f49bdb8efed0b3fee6452e8c3ac6",
                           [(12, False, "_moustat", 0)]),
            "getmousevalues_": ("30e33fcbdae6d0d8058986a93c273e3b9a388df40b5d579d61e9c524acf18f25",
                                [(8, False, "_moustat", 0)]),
        }
        plan = json.loads((ROOT / "tools/data/capstone-build.json").read_bytes())
        self.assertEqual(plan["publics"]["shared/ENGINE.OBJ"], list(cases))
        module = next(m for m in engine.MODULES if m.name == "ENGINE")
        code, fields, entries, _ = engine.read_module(ROOT / "tools/inputs/rides-again/enginera", module)
        definitions = {name: offset for offset, name in entries}
        selected = {name + "_": (address - module.base, size, sites)
                    for name, address, size, sites in CODE if name + "_" in cases}
        self.assertEqual(set(selected), set(cases))
        self.assertEqual(sum(size for _, size, _ in selected.values()), 131)
        for name, (start, size, sites) in selected.items():
            with self.subTest(public=name):
                self.assertEqual(definitions[name], start)
                digest, expected = cases[name]
                self.assertEqual(sha256(code[start:start + size]).hexdigest(), digest)
                self.assertEqual([(off-start, rel, target, addend) for off, rel, target, addend in fields
                                  if start-3 <= off < start+size], expected)
                self.assertEqual(sites, {module.base+start+off: (7, 0, 3, 0xA09E)
                                         for off, rel, _, _ in expected if not rel})
