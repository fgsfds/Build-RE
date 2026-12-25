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
