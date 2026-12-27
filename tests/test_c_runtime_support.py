"""Check Watcom support objects, callback offsets and hardware instruction credit."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_c
import omf_leaf as omf
import qualify_c as qc
import verify_native as native
from test_c_note_field import module


class RuntimeSupport(unittest.TestCase):
    def test_scanner_local_calls_survive_manifest_recording(self):
        from verify import ENGINE_HELPER_LAYOUTS

        manifest = json.loads((ROOT / "tools/game_build_manifest.json").read_text())
        for stem in ("scan_formatted_input", "scan_conversion_helpers"):
            block, = (row for row in ENGINE_HELPER_LAYOUTS if row["source"] == stem)
            names = {b.define for b in omf.SUPPORT_UNITS[stem][1] if b.define.startswith("SCAN_")}
            self.assertEqual(set(block["local_calls"]), names)
            flags = [f"-D{name}={value}" for name, value in block["local_calls"].items()]
            units = [e for e in manifest["assemblies"] if e["source"] == f"src/game/{stem}.asm"]
            self.assertEqual(len(units), 4)
            for entry in units:
                self.assertEqual(entry["defines"][-len(flags):], flags)

    def test_only_complete_objects_and_exact_references(self):
        self.assertEqual(set(qc.SUPPORT_STARTS), set(omf.SUPPORT_UNITS))
        self.assertEqual(set(qc.SUPPORT_STARTS), set(omf.SUPPORT_EXPORTS))
        for stem, (code, bindings) in omf.SUPPORT_UNITS.items():
            with self.subTest(stem=stem):
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                self.assertEqual(entry, build_c.support_entry(stem))
                records = omf.support_records(stem)
                obj = module(records)
                fragment = build_c.extract_compiled(obj, entry)
                self.assertEqual(omf.template_bytes(fragment), code)
                self.assertEqual(getattr(fragment, "bindings", ()), bindings)
                for index, (tag, body) in enumerate(records):
                    changed = records.copy()
                    changed[index] = tag, body[:-1] + bytes([body[-1] ^ 1])
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(module(changed), entry)
                for kind in ("rel32", "mixed32"):
                    for i, binding in enumerate(entry.get(kind, [])):
                        for field in binding:
                            bad = deepcopy(entry)
                            bad[kind][i][field] = True if type(binding[field]) is int else "other_"
                            with self.assertRaises(ValueError):
                                build_c.extract_compiled(obj, bad)

    def test_environment_selector_and_mask(self):
        stem = "runtime_platform_3774b"
        code, fields = omf.SUPPORT_UNITS[stem]
        self.assertEqual(omf.SUPPORT_CUTS[stem], (172,))
        self.assertEqual([(f.offset, f.symbol_addend) for f in fields if f.symbol == "_lot7p_environment_source"],
                         [(23, 4), (33, 0)])
        self.assertEqual(code[21:27], b"\x8e\x25\x04\x00\x00\x00")
        self.assertEqual([f.offset for f in fields if f.symbol == "_lot7p_environment_mask"], [185])
        self.assertEqual([f.offset for f in fields if f.kind == "rel32"], [68, 95, 211])
        self.assertEqual(build_c.c_byte_kinds(build_c.support_entry(stem)), b"\1" * 224)

    def test_main_tail_jump_and_exit_fallthrough(self):
        entry = build_c.support_entry("main_wrapper")
        src = (ROOT / entry["source"]).read_bytes()
        build_c.validate_inline_assembly(entry, src)
        with self.assertRaises(ValueError):
            build_c.validate_inline_assembly(entry, src.replace(b"sub esp,eax", b"sub esp,edx"))
        code, fields = omf.SUPPORT_UNITS["main_wrapper"]
        self.assertEqual(build_c.c_byte_kinds(entry), b"\1" * 27 + b"\3\3" + b"\1" * 45)
        self.assertEqual((code[27:29], code[69:]), (b"\x29\xc4", b"\xe9" + bytes(4)))
        self.assertEqual(fields[-1].symbol, "lot7p_exit_")
        manifest = qc.game_manifest()
        for image in manifest["images"][:4]:
            wrapper = qc.complete_placement(image, manifest, "src/game/main_wrapper.asm", 74)
            handler = qc.complete_placement(image, manifest, "src/game/shared_library_callback_ret.asm", 1)
            self.assertEqual(handler == wrapper + 74, image["version"] == "retail-1.00")
        stem = "terminate_process_chain"
        self.assertEqual(omf.SUPPORT_EXPORTS[stem], {"lot7p_exit_": 0, "lot7p_exit_after_hooks_": 16})
        code, fields = omf.SUPPORT_UNITS[stem]
        self.assertEqual([f.define for f in fields[:-1]], ["EXIT_CALLBACK_1", "EXIT_CALLBACK_2",
                                                           "EXIT_CALLBACK_2", "EXIT_CALLBACK_3"])
        self.assertEqual(code[14:18], b"\x89\xd0\x89\xc2")
        self.assertEqual(code[32:], b"\xe8" + bytes(4))

    def test_scanner_conversion_block_and_failure_paths(self):
        stem = "scan_conversion_helpers"
        code, refs = omf.SUPPORT_UNITS[stem]
        self.assertEqual(list(omf.SUPPORT_EXPORTS[stem].values()), [0, 109, 324, 386, 467, 661, 1353])
        self.assertEqual(len(code), 1820)
        self.assertEqual([(b.offset, b.define) for b in refs if b.kind == "abs32"], [
            (195, "CHARACTER_CLASS_TABLE"), (275, "CHARACTER_CLASS_TABLE"),
            (439, "STATE_15A4"), (593, "STATE_15A4"),
            *((site, "CHARACTER_CLASS_TABLE") for site in (703, 782, 816, 881, 929, 952, 1132, 1175)),
            (1235, "STATE_32C0"), (1395, "CHARACTER_CLASS_TABLE")])
        calls = [b for b in refs if b.kind == "rel32"]
        self.assertEqual(len(calls), 19)
        self.assertTrue(all(code[b.offset-1] == 0xe8 for b in calls))
        self.assertEqual([b.offset for b in calls if b.symbol == "lot7p_scan_make_set_"], [507])
        self.assertEqual([b.offset for b in calls if b.symbol == "__FDFS"], [1338])
        self.assertEqual(code[315:324], bytes.fromhex("89ec5d075f5e595bc3"))
        self.assertEqual(code[1348], 0xe9)
        self.assertEqual(int.from_bytes(code[1349:1353], "little", signed=True), 315 - 1353)
        # A failed conversion zeroes the double, leaving the fixed slot alone.
        self.assertEqual(code[1241:1253], bytes.fromhex("31c08945e08945e4f6411001"))
        self.assertEqual(code[1299:1304], bytes.fromhex("8b45f0eb26"))
        # Only the count adjustment depends on a positive digit count.
        self.assertEqual(code[1725:1745], bytes.fromhex("837df42d7503f75dfc85ff7e03037df8f6461001"))

    def test_scanner_input_callbacks_and_conversion_ordinals(self):
        stem = "scan_formatted_input"
        code, refs = omf.SUPPORT_UNITS[stem]
        self.assertEqual(code[18:22], b"\x80\x66\x10\xfd")
        self.assertEqual(build_c.support_entry(stem)["inline_ranges"], [[18, 4]])
        for site in (83, 445):
            self.assertEqual(code[site:site+2], b"\xff\x16")
        self.assertEqual(code[101:104], b"\xff\x56\x04")
        self.assertEqual([(b.offset, b.define) for b in refs], [
            (54, "CHARACTER_CLASS_TABLE"), (64, "SCAN_SKIP"), (125, "SCAN_PARSE"),
            (320, "SCAN_INTEGER"), (371, "SCAN_NUMBER"), (382, "SCAN_WORD"),
            (396, "SCAN_SET"), (407, "SCAN_CHARACTERS"), (437, "SCAN_POSITION"),
            (482, "SCAN_PARSE"), (502, "SCAN_POSITION")])
        records = omf.support_records(stem)
        self.assertEqual([d.hex() for t, d in records if t == 0x9d],
                         ["e4365601a4405602a47d5603", "a4955604",
                          "a41b5605a4265606a4345607a43f5608a45d5609a48a5603a49e5609"])
        for row in json.loads((ROOT / "tools/game_build_manifest.json").read_text())["assemblies"]:
            if row["source"] == f"src/game/{stem}.asm":
                fragment = omf.Mixed32Fragment(code, refs)
                bound = fragment.bind(row["defines"])
                for b, target in zip(refs[1:], (740, 535, 2142, 1450, 898, 1256, 789, 1113, 535, 1113),
                                     strict=True):
                    self.assertEqual(bound[b.offset-1], 0xe8)
                    distance = int.from_bytes(bound[b.offset:b.offset+4], "little", signed=True)
                    self.assertEqual(b.offset + 4 + distance, target)

    def test_formatter_writer_calls_and_external_ordinals(self):
        stem = "shared_library_2ddae"
        code, refs = omf.SUPPORT_UNITS[stem]
        self.assertEqual([(r.offset, r.symbol) for r in refs],
                         [(32, "lot7p_format_parse_specifier_"), (207, "lot7p_format_value_")])
        records = omf.support_records(stem)
        self.assertEqual([int.from_bytes(d[2:6], "little") for tag, d in records if tag == 0xa1],
                         [0, 172, 344])
        self.assertEqual([d for tag, d in records if tag == 0x9d],
                         [bytes.fromhex("a4205601"), bytes.fromhex("a4235602")])
        self.assertEqual([i for i in range(len(code)) if code[i:i+2] == b"\xff\xd1"],
                         [131, 244, 281, 303, 336, 376, 401, 424, 471])
        entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
        self.assertEqual(build_c.c_byte_kinds(entry), b"\1" * 485)

    def test_length_loops_share_the_narrow_return(self):
        records = omf.support_records("far_string_length")
        obj = module(records)
        narrow, wide = [build_c.extract_compiled(obj, build_c.REPLACEMENTS[f"src/game/shared_library_{n}.asm"])
                        for n in ("2e0d3", "2e0f5")]
        self.assertEqual((len(narrow), len(wide), narrow[30:]), (34, 33, b"\x07\x5e\x59\xc3"))
        for site in (24, 28):
            self.assertEqual(wide[site], 0x74)
            self.assertEqual(34 + site + 2 + int.from_bytes(wide[site+1:site+2], "little", signed=True), 30)
        for pos in (30, 34, 58, 63, 66):
            damaged = bytearray(omf.LENGTH_CODE)
            damaged[pos] ^= 1
            changed = [(t, d.replace(omf.LENGTH_CODE, damaged)) for t, d in records]
            for public in omf.LENGTH_PUBLICS:
                with self.assertRaises(ValueError):
                    omf.extract_leaf(module(changed), public)

    def test_format_conversions_keep_both_integer_owners(self):
        code, refs = omf.SUPPORT_UNITS["shared_library_2e250"]
        self.assertEqual((len(code), len(refs), len({r.symbol for r in refs})), (998, 13, 9))
        for r in refs:
            self.assertEqual(build_c.REPLACEMENTS[r.target_source]["symbol"], r.symbol)
            self.assertEqual(code[r.offset-1:r.offset+4], b"\xe8\0\0\0\0")
        self.assertEqual([r.offset for r in refs if r.symbol == "lot7p_signed_long_to_string_"], [384, 444])
        self.assertEqual([r.offset for r in refs if r.symbol == "lot7p_signed_integer_to_string_"], [486])
        for suffix in ("integer", "long"):
            stem = "unsigned_integer_to_ascii" if suffix == "integer" else "unsigned_integer_to_string_late"
            entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
            digits, = entry["abs32"]
            self.assertEqual(digits["symbol"], f"_lot7p_{suffix}_digits")
            self.assertEqual(build_c.REPLACEMENTS[digits["target_source"]]["symbol"], digits["symbol"])

    def test_float_fallback_requires_a_compiler_tail_jump(self):
        entry = build_c.REPLACEMENTS["src/game/fatal_memory_error.asm"]
        src = (ROOT / entry["source"]).read_bytes()
        build_c.validate_inline_assembly(entry, src)
        self.assertEqual(build_c.c_byte_kinds(entry), b"\1" * 16)
        with self.assertRaises(ValueError):
            build_c.validate_inline_assembly(entry, src.replace(b"aborts", b"= 0x90 aborts"))
        code, refs = omf.SUPPORT_UNITS["fatal_memory_error"]
        self.assertEqual([(r.kind, r.offset) for r in refs], [("abs32", 2), ("rel32", 12)])
        self.assertEqual(code[11], 0xe9)
        self.assertEqual(omf.SUPPORT_UNITS["shared_library_2e249"][0], b"\xff\x15\0\0\0\0\xc3")

    def test_private_x87_callbacks_and_reset(self):
        stem = "check_8087"
        code, bindings = omf.SUPPORT_UNITS[stem]
        self.assertEqual(omf.SUPPORT_EXPORTS[stem], {"__init_8087_": 9, "_fpreset_": 50, "__chk8087_": 60})
        self.assertEqual([(b.offset, b.symbol_addend) for b in bindings if b.symbol == "_TEXT"],
                         [(24, 0), (34, 5)])
        self.assertEqual(59 + int.from_bytes(code[58:59], "little", signed=True), 9)
        fields, = [data for kind, data in omf.support_records(stem) if kind == 0x9d]
        self.assertEqual([fields[i:i+4] for i in range(0, len(fields), 4) if fields[i+2] == 0x54],
                         [b"\xe4\x18\x54\x01", b"\xe4\x22\x54\x01"])
        changed = bytearray(code)
        changed[34] = 0
        with self.assertRaises(ValueError):
            omf.small_model_body(changed, bindings, (), omf.SUPPORT_EXPORTS[stem])

    def test_compiler_and_hardware_instruction_ownership(self):
        for stem, expected in (("allocate_memory", 105), ("release_memory", 34), ("check_8087", 105)):
            entry = build_c.support_entry(stem)
            src = (ROOT / entry["source"]).read_bytes()
            headers = [(ROOT / h).read_bytes() for h in entry.get("headers", [])]
            build_c.validate_inline_assembly(entry, src, headers)
            self.assertEqual(build_c.c_byte_kinds(entry).count(1), expected)
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, src.replace(b"= 0x", b"= 0x90 0x", 1), headers)
            bad = deepcopy(entry)
            bad["inline_ranges"][0][1] -= 1
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(bad)
        self.assertEqual(native.ASSEMBLY_SPANS["memalloc"][2], {"__MemAllocator": 0, "__MemFree": 176})
        with self.assertRaises(ValueError):
            omf.check_heap_module(bytes(443))

    def test_pair_copy_only_counts_compiler_save_restore_and_return(self):
        entry = build_c.REPLACEMENTS["src/game/string_copy.asm"]
        source = (ROOT / entry["source"]).read_bytes()
        build_c.validate_inline_assembly(entry, source)
        self.assertEqual(build_c.c_byte_kinds(entry), b"\1" + b"\3" * 30 + b"\1\1")
        code, bindings = omf.SUPPORT_UNITS["string_copy"]
        self.assertEqual((code[:1], code[-2:], bindings), (b"\x51", b"\x59\xc3", ()))
        with self.assertRaises(ValueError):
            build_c.validate_inline_assembly(entry, source.replace(b"cmp cl,0", b"test cl,cl"))
        with self.assertRaises(ValueError):
            build_c.c_byte_kinds(dict(entry, inline_ranges=[[1, 28]]))

    def test_break_public_and_shared_restore(self):
        self.assertEqual(omf.SUPPORT_EXPORTS["runtime_break"],
                         {"lot7p_allocate_runtime_region_": 0, "lot7p_adjust_program_break_": 150})
        code, refs = omf.SUPPORT_UNITS["runtime_break"]
        self.assertEqual([b.offset for b in refs if b.kind == "rel32"], [103, 116, 140, 261])
        self.assertEqual(code[144:150], bytes.fromhex("5f5e5a595bc3"))
        qc.direct_transfer(code, [[]], 0, 316, b"\xe9", 144)
        with self.assertRaises(ValueError):
            qc.direct_transfer(code, [[]], 0, 316, b"\xe9", 145)
        with self.assertRaises(ValueError):
            qc.direct_transfer(code, [[(317, 1, 144, 2)]], 0, 316, b"\xe9", 144)

    def test_heap_fields_and_record_cuts(self):
        for stem, cuts, addends in (
                ("heap_retry_allocation", [0, 177, 351], {420: 8, 428: 12, 436: 12, 462: 16, 472: 20}),
                ("runtime_break", [0, 171], {}),
                ("allocate_dpmi_region", [0], {48: 2})):
            records = omf.support_records(stem)
            offsets = [int.from_bytes(d[2:6], "little") for tag, d in records if tag == 0xa1]
            self.assertEqual(offsets, cuts)
            code, refs = omf.SUPPORT_UNITS[stem]
            self.assertEqual({b.offset: b.symbol_addend for b in refs if b.symbol_addend}, addends)
            for b in refs:
                self.assertEqual(int.from_bytes(code[b.offset:b.offset+4], "little"), addends.get(b.offset, 0))

    def test_heap_hardware_and_register_contracts(self):
        for stem, count, interrupts in (
                ("heap_retry_allocation", 483, [142]),
                ("runtime_break", 255, [64, 90, 207, 231, 250]),
                ("allocate_dpmi_region", 96, [20, 88, 107, 124, 139])):
            code, _ = omf.SUPPORT_UNITS[stem]
            entry = build_c.support_entry(stem)
            source = (ROOT / entry["source"]).read_bytes()
            headers = [(ROOT / h).read_bytes() for h in entry["headers"]]
            build_c.validate_inline_assembly(entry, source, headers)
            self.assertEqual(build_c.c_byte_kinds(entry).count(1), count)
            inline = {p for off, n in entry["inline_ranges"] for p in range(off, off+n)}
            self.assertEqual([p for p in sorted(inline) if code[p] == 0xcd], interrupts)
            for i, header in enumerate(headers):
                if b'"int ' not in header:
                    continue
                wrong = headers.copy()
                wrong[i] = header.replace(b'"int ', b'"nop" "int ', 1)
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, source, wrong)
            for i in range(len(entry["inline_ranges"])):
                wrong = deepcopy(entry)
                wrong["inline_ranges"][i][0] += 1
                with self.assertRaises(ValueError):
                    build_c.c_byte_kinds(wrong)

    def test_substring_search_intrinsics_and_shared_instruction_bytes(self):
        code, refs = omf.SUPPORT_UNITS["find_substring"]
        self.assertEqual((len(code), refs), (196, ()))
        self.assertEqual(code.count(b"\x66\xa9\x4e\x4e"), 1)
        self.assertEqual(code.count(b"\x66\xa9\x89\xcf"), 2)
        self.assertEqual(omf.SUPPORT_CUTS["find_substring"], (173,))
        entry = build_c.support_entry("find_substring")
        self.assertEqual(entry["profile"], "watcom-9.01")
        self.assertNotIn("inline_ranges", entry)

    def test_support_rejects_missing_destinations(self):
        for stem, (code, bindings) in omf.SUPPORT_UNITS.items():
            if not bindings:
                continue
            obj = module(omf.support_records(stem))
            fragment = build_c.extract_compiled(obj, build_c.support_entry(stem))
            defs = {b.define: 1200 for b in bindings}
            self.assertEqual(len(fragment.bind(defs)), len(code))
            for field in defs:
                with self.assertRaises(ValueError):
                    fragment.bind({k: v for k, v in defs.items() if k != field})


if __name__ == "__main__":
    unittest.main()
