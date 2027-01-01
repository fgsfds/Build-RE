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
    def test_delay_reads_the_measured_word_and_the_thunk_tail_calls_it(self):
        table = {"rtstate": native.RT_STATE.copy(), "delay": {"lot7p_delay_milliseconds_": 700}}
        for stem, site in (("calibrate_delay", 41), ("delay_milliseconds", 11)):
            code, fields, _ = omf_leaf.DOS_SERVICES[stem]
            frag = omf_leaf.Abs32Fragment(code, fields)
            self.assertEqual(native.runtime_operands(stem, frag, 300, table),
                             (((site, "_lot7p_delay_iterations", 12736),), [(300 + site, 12736)]))
            table["rtstate"]["_lot7p_delay_iterations"] -= 4
            with self.assertRaises(ValueError):
                native.runtime_operands(stem, frag, 300, table)
            table["rtstate"]["_lot7p_delay_iterations"] += 4
        name = "delay_milliseconds_thunk"
        code, fields, _ = omf_leaf.DOS_SERVICES[name]
        jump = omf_leaf.Rel32Fragment(code, fields)
        self.assertEqual(native.runtime_transfer(name, jump, 100, table),
                         ((1, "lot7p_delay_milliseconds_", 595),))
        with self.assertRaises(ValueError):
            native.runtime_transfer(name, replace(jump, data=b"\xe8" + bytes(4)), 100, table)

    def test_dma_internal_dispatch_and_channel_references(self):
        from test_c_dma_ports import CODE
        symbols = {"rtstate": native.RT_STATE.copy()}
        for i, (name, (_, _, exports)) in enumerate(native.DMA_UNITS.items()):
            symbols[name] = {label: 512 * (i + 1) + off for label, off in exports.items()}
        objects = {"dmaerr": module(omf_leaf.dma_error_record_shape()),
                   "dmacheck": module(omf_leaf.dma_validate_record_shape()),
                   "dmaports": module(omf_leaf.dma_port_records(CODE))}
        fixups, code = [], []
        for name, obj in objects.items():
            stem, _, exports = native.DMA_UNITS[name]
            for label in exports:
                if label.endswith("_end_"):
                    continue
                entry = build_c.REPLACEMENTS["src/game/" + label[6:-1] + ".asm"]
                fragment = build_c.extract_compiled(obj, entry)
                start = symbols[name][label] - entry.get("entry_offset", 0)
                operands = native.dma_operands(name, stem, fragment, start, symbols, fixups, code)
                defines = {"CODE_BASE": start}
                for binding, (_, _, value) in zip(fragment.bindings, operands):
                    defines[binding.define] = value + binding.offset + 4 if binding.kind == "rel32" else value
                linked = fragment.bind(defines)
                span = native.LinkedSpan(start, linked, operands)
                self.assertTrue(span.covers(fragment, defines, linked))
                for i in range(len(linked)):
                    broken = linked[:i] + bytes([linked[i] ^ 1]) + linked[i+1:]
                    self.assertFalse(replace(span, code=broken).agrees(fragment))
                with self.assertRaises(ValueError):
                    native.dma_operands(name, stem, fragment, start,
                                        {**symbols, name: {**symbols[name], label: start + 1}}, [], [])
        self.assertEqual(code[:6], [(1024 + site, 1024 + target)
                                    for site, target in ((0, 30), (4, 49), (8, 55), (12, 61), (26, 0), (45, 0))])
        self.assertEqual(code[6:], [(1563, 512), (2090, 512), (2285, 512), (2390, 512), (2407, 512)])
        self.assertEqual(fixups, [(1055, 2380), (1074, 2384), (1080, 2400), (1086, 2432), (1092, 2460),
                                  (1582, 2380), (2453, 2380)])

    def test_dma_compiler_alignment_is_excluded(self):
        for stem, size in (("error_message", 57), ("validate_channel", 55), ("program_transfer", 213),
                           ("current_address", 91), ("remaining_count", 107), ("channel_descriptors", 0)):
            entry = build_c.REPLACEMENTS["src/game/dma_" + stem + ".asm"]
            self.assertEqual(build_c.c_byte_kinds(entry).count(1), size)

    def test_stored_runtime_and_zero_fill(self):
        self.assertEqual(sha256(native.RT_INITIAL[:257]).hexdigest(),
                         "b82b50ac02333075690f9a8b85e8b817da47b71ca2b8dfb427e253dc9dc18523")
        self.assertEqual(native.RT_INITIAL[257:304], bytes(7) + pack("<I", 256) + bytes(36))
        self.assertEqual(native.RT_INITIAL[304:328], pack("<II12sI", 0x330, 500, b"MPUDELAY", 1))
        self.assertEqual(native.RT_INITIAL[328:],
                         bytes(4) + b"DMA channel ok.\0DMA channel out of valid range.\0"
                         b"Unsupported DMA channel.\0\0\0\0Unknown DMA error code.\0")
        self.assertEqual(native.RT_STATE, {
            "_lot7p_character_class": 2052, "_lot7p_console_lookahead": 2312,
            "_lot7p_default_stream_translation": 2316, "_lot7p_raw_command_line": 2320,
            "_lot7p_program_name": 2324, "_lot7p_argument_count": 2328, "_lot7p_argument_vector": 2332,
            "_lot7p_environment_source": 2336, "_lot7p_dos_major_version": 2342,
            "_lot7p_environment_vector": 2344, "_lot7p_environment_mask": 2348, "_lot7p_temp_seed_value": 2352,
            "_lot7p_mpu_port": 2356, "_lot7p_mpu_delay": 2360, "_lot7p_mpu_delay_option": 2364,
            "_lot7p_random_state": 2376,
            "_lot7p_dma_error": 2380, "_lot7p_dma_ok_message": 2384,
            "_lot7p_dma_invalid_channel_message": 2400, "_lot7p_dma_reserved_channel_message": 2432,
            "_lot7p_dma_unknown_error_message": 2460,
            "_lot7p_stream_list": 12724, "_lot7p_game_argument_vector": 12728, "_lot7p_game_argument_count": 12732,
            "_lot7p_delay_iterations": 12736})
        records = native.data_state_records("rtstate", native.RT_DATA, native.RT_BSS, native.RT_INITIAL, 16)
        omf_leaf.check_legacy_flat_records(module(records), records, ())
        for index in (3, 4, 6, 7, 9):
            kind, data = records[index]
            for i in range(len(data)):
                damaged = records.copy()
                damaged[index] = kind, data[:i] + bytes([data[i] ^ 1]) + data[i+1:]
                with self.assertRaises(ValueError):
                    omf_leaf.check_legacy_flat_records(module(damaged), records, ())

    def test_mpu_local_transfers_external_calls_and_data(self):
        from test_c_audio_services import extract, MPU
        fragment = extract(MPU)
        owners = {"rtstate": native.RT_STATE, "getopt": {"lot7p_command_line_option_value_": 150},
                  "atoi": {"lot7p_ascii_to_integer_": 800}}
        operands, writes = native.runtime_operands("mpu401", fragment, 1000, owners)
        self.assertEqual(writes, [(1011, 2356), (1063, 2356), (1131, 2356), (1188, 2364),
                                  (1207, 2360), (1213, 2356), (1383, 2356), (1389, 2360)])
        self.assertEqual(operands[4:6], ((193, "lot7p_command_line_option_value_", 150 - 1197),
                                        (202, "lot7p_ascii_to_integer_", 800 - 1206)))
        self.assertEqual(list(native.MPU_PUBLICS.values()),
                         [0, 48, 116, 184, 248, 272, 292, 312, 332, 344, 356, 372])
        # REL32 uses offsets from the beginning of this contribution.
        values = {"STATE_2728": 2356, "STATE_272C": 2360, "STATE_F74": 2364,
                  "FUNCTION_2F4EC": 150 - 1000, "FUNCTION_3489D": 800 - 1000}
        span = native.LinkedSpan(1000, fragment.bind(values), operands)
        self.assertTrue(span.agrees(fragment))
        for offset in range(len(span.code)):
            changed = bytearray(span.code)
            changed[offset] ^= 1
            self.assertFalse(replace(span, code=bytes(changed)).agrees(fragment), offset)
        for site in (68, 136, 223, 232, 251, 258, 265, 275, 282, 295, 302, 315, 322, 335, 347, 359, 366):
            for pos in (site-1, site):
                broken = bytearray(fragment.data)
                broken[pos] ^= 1
                self.assertFalse(span.agrees(replace(fragment, data=bytes(broken))))
        for key in owners:
            with self.assertRaises(ValueError):
                native.runtime_operands("mpu401", fragment, 1000, owners | {key: {}})

    def test_initial_handles_and_twenty_packed_streams(self):
        data = native.io_initial(0)
        self.assertEqual(data[:20], bytes.fromhex("000901010b06040505050203ffff0708060801ff"))
        self.assertEqual(data[20:28], pack("<II", 0, 20))
        self.assertEqual(data[28:108], pack("<5I", 1, 2, 2, 3, 2) + bytes(60))
        self.assertEqual(data[108:112], pack("<I", 28))
        self.assertEqual(native.io_initial(native.IO_BASE), data[:108] + pack("<I", 2512) + data[112:])
        for handle in range(5):
            at = 112 + handle * 26
            mode = data[28+4*handle]
            self.assertEqual(data[at:at+26], bytes(12) + pack("<II", mode, handle) + bytes(6))
        self.assertEqual(data[242:], bytes(390) + b"a\0\0\0")
        start = native.IO_STATE["_lot7p_standard_streams"]
        self.assertEqual(native.IO_STATE["_lot7p_stderr_buffer_flags"], start + 2 * 26 + 13)
        self.assertEqual(native.IO_STATE["_lot7p_standard_streams_end"], start + 20 * 26)
        records = native.data_state_records("iostate", native.IO_DATA, native.IO_BSS, data, 4, native.IO_LINKS)
        self.assertEqual(records[-2], (0x9d, bytes.fromhex("e46c5402")))
        omf_leaf.check_legacy_flat_records(module(records), records, ())
        for index in (6, 7, 9, 10):
            tag, body = records[index]
            mutated = records.copy()
            mutated[index] = tag, body[:-1] + bytes([body[-1] ^ 1])
            with self.assertRaises(ValueError):
                omf_leaf.check_legacy_flat_records(module(mutated), records, ())

    def test_environment_pair_and_string_public(self):
        code, fields = omf_leaf.SUPPORT_UNITS["runtime_platform_3774b"]
        env = omf_leaf.Mixed32Fragment(code, fields)
        table = {"rtstate": native.RT_STATE, "malloc": {"lot7p_allocate_memory_": 120},
                 "free": {"lot7p_release_memory_": 700}}
        _, writes = native.runtime_operands("copy_environment", env, 200, table)
        self.assertEqual(writes[:3], [(210, 2344), (223, 2340), (233, 2336)])
        for bad in (replace(env, data=code[:23] + bytes(4) + code[27:]),
                    replace(env, bindings=(fields[0], replace(fields[1], symbol_addend=0), *fields[2:]))):
            with self.assertRaises(ValueError):
                native.runtime_operands("copy_environment", bad, 200, table)
        reader = omf_leaf.Mixed32Fragment(omf_leaf.ENVIRONMENT_TEMPLATE, omf_leaf.ENVIRONMENT_BINDINGS)
        table["strtail"] = {"lot7p_strchr_": 400, "lot7p_strlen_": 423, "lot7p_strcat_": 448}
        table["strnicmp"] = {"lot7p_compare_string_prefix_ignore_case_": 600}
        ops, writes = native.runtime_operands("find_environment_value", reader, 100, table)
        self.assertEqual(ops[1], (24, "lot7p_strlen_", 295))
        self.assertEqual(writes, [(111, 2344)])
        table["strtail"]["lot7p_strlen_"] += 1
        with self.assertRaises(ValueError):
            native.runtime_operands("find_environment_value", reader, 100, table)

    def test_file_data_owner_and_remove_tail_jump(self):
        entry = build_c.REPLACEMENTS["src/game/set_handle_flags.asm"]
        fields = omf_leaf.abs32_bindings(entry["abs32"])
        flags = omf_leaf.Abs32Fragment(bytes(entry["size"]), fields)
        _, writes = native.runtime_operands("set_handle_flags", flags, 300, {"iostate": native.IO_STATE})
        self.assertEqual(writes, [(300 + fields[0].offset, 2592)])
        with self.assertRaises(ValueError):
            native.runtime_operands("set_handle_flags", flags, 300, {"rtstate": native.IO_STATE})
        entry = build_c.REPLACEMENTS["src/game/shared_library_2dda9.asm"]
        fields = omf_leaf.rel32_bindings(entry["rel32"])
        thunk = omf_leaf.Rel32Fragment(b"\xe9" + bytes(4), fields)
        table = {"dropfile": {"lot7p_delete_file_": 260}}
        ops, writes = native.runtime_operands("remove_file", thunk, 128, table)
        self.assertEqual((ops, writes), (((1, "lot7p_delete_file_", 127),), []))
        with self.assertRaises(ValueError):
            native.runtime_operands("remove_file", replace(thunk, data=b"\xe8" + bytes(4)), 128, table)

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
        self.assertEqual(writes, [(534, 2052)])
        self.assertEqual([v for _, _, v in operands], [2052, 40-618, 2048-674, 40-747])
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
        self.assertEqual(writes, [(81, 2312), (87, 2312)])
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
