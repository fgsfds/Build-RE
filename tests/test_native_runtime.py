"""Qualification of shared decimal assembly and WLINK runtime calls."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from struct import pack
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf
import verify_native as native
from test_c_note_field import module


class NativeRuntime(unittest.TestCase):
    def test_stored_runtime_and_zero_fill(self):
        self.assertEqual(sha256(native.RT_INITIAL[:257]).hexdigest(),
                         "b82b50ac02333075690f9a8b85e8b817da47b71ca2b8dfb427e253dc9dc18523")
        self.assertEqual(native.RT_INITIAL[257:], bytes(7) + pack("<I", 256))
        self.assertEqual(native.RT_STATE, {
            "_lot7p_character_class": 1008, "_lot7p_console_lookahead": 1268,
            "_lot7p_default_stream_translation": 1272, "_lot7p_stream_list": 8828})
        records = native.data_state_records("rtstate", native.RT_DATA, native.RT_BSS, native.RT_INITIAL, 4)
        omf_leaf.check_legacy_flat_records(module(records), records, ())
        for index in (3, 4, 6, 7, 9):
            kind, data = records[index]
            for i in range(len(data)):
                damaged = records.copy()
                damaged[index] = kind, data[:i] + bytes([data[i] ^ 1]) + data[i+1:]
                with self.assertRaises(ValueError):
                    omf_leaf.check_legacy_flat_records(module(damaged), records, ())

    def test_mixed_calls_and_data_require_their_own_publics(self):
        entry = build_c.REPLACEMENTS["src/game/runtime_platform_373f0.asm"]
        fields = omf_leaf.mixed32_bindings(entry["mixed32"])
        data = bytearray(entry["size"])
        for field in fields[1:]:
            data[field.offset-1] = 0xe8
        fragment = omf_leaf.Mixed32Fragment(bytes(data), fields)
        table = {"rtstate": native.RT_STATE, "erraddr": {"lot7p_errno_address_": 40},
                 "radix": {"lot7p_runtime_platform_37530_": 2048}}

        def resolve(f, owners=table):
            return native.runtime_operands("string_to_integer", f, 500, owners)

        operands, writes = resolve(fragment)
        self.assertEqual(writes, [(534, 1008)])
        self.assertEqual([v for _, _, v in operands], [1008, 40-618, 2048-674, 40-747])
        for owner in table:
            with self.assertRaises(ValueError):
                resolve(fragment, {k: v for k, v in table.items() if k != owner})
        for field in (replace(fields[0], kind="rel16"), replace(fields[0], symbol_addend=1),
                      replace(fields[0], target_source="src/game/sound_driver_data.asm"),
                      replace(fields[1], target_source=fields[2].target_source)):
            with self.assertRaises(ValueError):
                resolve(replace(fragment, bindings=(field,)))
        for site in (34, 113, 173, 242):
            bad = data.copy()
            bad[site] ^= 1
            with self.assertRaises(ValueError):
                resolve(replace(fragment, data=bytes(bad)))

    def test_lookahead_and_math_fields(self):
        entry = build_c.REPLACEMENTS["src/game/read_console_byte.asm"]
        fields = omf_leaf.abs32_bindings(entry["abs32"])
        console = omf_leaf.Abs32Fragment(bytes(entry["size"]), fields)
        table = {"rtstate": native.RT_STATE.copy()}
        _, writes = native.runtime_operands("read_console_byte", console, 80, table)
        self.assertEqual(writes, [(81, 1268), (87, 1268)])
        table["rtstate"]["_lot7p_console_lookahead"] += 4
        with self.assertRaises(ValueError):
            native.runtime_operands("read_console_byte", console, 80, table)
        math = omf_leaf.MathFragment(*omf_leaf.MATH_UNITS["math_errno"])
        owners = {"erraddr": {"lot7p_errno_address_": 50}}
        ops, writes = native.runtime_operands("math_errno", math, 300, owners)
        self.assertEqual((ops, writes), (((16, "lot7p_errno_address_", -270),), []))
        with self.assertRaises(ValueError):
            native.runtime_operands("math_errno", console, 300, owners)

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

    def test_cs_digit_tables_have_separate_owners(self):
        for stem, (module, table, public) in native.DIGIT_TABLES.items():
            entry, = (e for e in build_c.REPLACEMENTS.values() if e["source"] == f"src/c/{stem}.c")
            binding, = omf_leaf.abs32_bindings(entry["abs32"])
            data = bytearray(entry["size"])
            data[33:36] = b"\x2e\x8a\x92"
            fragment = omf_leaf.Abs32Fragment(bytes(data), (binding,))
            symbols = {module: {public: 512}}
            field = native.digit_operand(stem, fragment, symbols)
            self.assertEqual(field, (36, public, 512))
            span = native.LinkedSpan(700, fragment.bind({binding.define: 512}), (field,))
            original = fragment.bind({binding.define: 1024})
            self.assertTrue(span.covers(fragment, {binding.define: 1024}, original))
            self.assertFalse(span.covers(fragment, {binding.define: 512}, original))
            for wrong in ({}, {"other": {public: 512}}, {module: {public: 512, "extra": 1024}},
                          {module: {public: True}}, {module: {public: 6}}):
                with self.assertRaises(ValueError):
                    native.digit_operand(stem, fragment, wrong)
            for name in ("offset", "symbol", "define", "target_source"):
                bad = replace(binding, **{name: 35 if name == "offset" else "other"})
                with self.assertRaises(ValueError):
                    native.digit_operand(stem, replace(fragment, bindings=(bad,)), symbols)
            for i in range(33, 40):
                bad = data.copy()
                bad[i] ^= 1
                with self.assertRaises(ValueError):
                    native.digit_operand(stem, replace(fragment, data=bytes(bad)), symbols)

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
