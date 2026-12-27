"""Check Watcom support objects, callback offsets and hardware instruction credit."""
from copy import deepcopy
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
