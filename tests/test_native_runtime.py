"""Qualification of shared decimal assembly and WLINK runtime calls."""
from pathlib import Path
from struct import pack
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf
import verify_native as native


class NativeRuntime(unittest.TestCase):
    def test_x87_control_word_and_generation_test(self):
        for name, size, symbol in (("chp", 31, "__CHP"), ("ini87386", 45, "__init_80x87")):
            self.assertEqual(native.ASSEMBLY_SPANS[name][1:], (size, {symbol: 0}))
            code = omf_leaf.X87_ASSEMBLY[name]
            self.assertEqual(len(code), size)
            native.check_x87_member(name, code)
            for index in range(size):
                wrong = bytearray(code)
                wrong[index] ^= 1
                with self.assertRaises(ValueError):
                    native.check_x87_member(name, wrong)
        self.assertIn(b"\xc6\x44\x24\x01\x1f", omf_leaf.X87_ASSEMBLY["chp"])
        self.assertIn(b"\x0f\x84\x02\0\0\0\xb0\x03", omf_leaf.X87_ASSEMBLY["ini87386"])

    def test_shared_decimal_calls_and_power_table(self):
        fraction = bytearray(302)
        for site in (114, 201):
            fraction[site:site+5] = b"\xe8" + pack("<i", 219 - site - 5)
        integer = bytearray(467)
        integer[2:7] = b"\xe8" + pack("<i", 277)
        integer[284:289] = b"\xe8" + pack("<i", 176)
        for i in range(20):
            high, low = divmod(10**i, 1 << 32)
            integer[297+8*i:305+8*i] = pack("<II", high, low)
        integer[-10:] = b"\xff" * 8 + b"\x5f\xc3"
        for module, code, fields in (("amodf", fraction, [114, 115, 201, 202]),
                                     ("intdec", integer, [2, 4, *range(284, 467)])):
            native.check_decimal_module(module, code)
            with self.assertRaises(ValueError):
                native.check_decimal_module(module, code[:-1])
            for pos in fields:
                wrong = code.copy()
                wrong[pos] ^= 1
                with self.assertRaises(ValueError):
                    native.check_decimal_module(module, wrong)

    def test_runtime_transfers_resolve_map_and_original_separately(self):
        for stem, (module, public, offset, opcode) in native.RUNTIME_LINKS.items():
            entry, = (e for e in build_c.REPLACEMENTS.values() if e["source"] == f"src/c/{stem}.c")
            binding, = omf_leaf.rel32_bindings(entry["rel32"])
            data = bytearray(entry["size"])
            data[offset-1] = opcode
            fragment = omf_leaf.Rel32Fragment(bytes(data), (binding,))
            table = {module: {public: 120}}
            operands = native.runtime_transfer(stem, fragment, 4000, table)
            linked = fragment.bind({binding.define: 120 - 4000})
            original = fragment.bind({binding.define: 170})
            span = native.LinkedSpan(4000, linked, operands)
            self.assertTrue(span.covers(fragment, {binding.define: 170}, original))
            self.assertFalse(span.covers(fragment, {binding.define: 171}, original))
            self.assertFalse(native.LinkedSpan(4000, linked).covers(fragment, {}, linked))
            for pos in (offset - 1, offset, offset + 3):
                bad = bytearray(linked)
                bad[pos] ^= 1
                self.assertFalse(native.LinkedSpan(4000, bytes(bad), operands).agrees(fragment))
            for wrong in ({}, {"other": {public: 120}}, {module: {"other": 120}},
                          {module: {public: 120, "extra": 130}}):
                with self.assertRaises(ValueError):
                    native.runtime_transfer(stem, fragment, 4000, wrong)
            data[offset-1] ^= 1
            with self.assertRaises(ValueError):
                native.runtime_transfer(stem, omf_leaf.Rel32Fragment(bytes(data), (binding,)), 4000, table)


if __name__ == "__main__":
    unittest.main()
