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
