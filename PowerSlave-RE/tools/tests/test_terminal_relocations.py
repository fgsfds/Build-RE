"""The implicit high zero is an object-3 EOF exception, never a short-read fallback."""
from copy import deepcopy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from object_sources import object_source_spans, physical_object_span
from source_modules import module_data_ranges, verify_module_relocations


class TerminalRelocations(unittest.TestCase):
    def setUp(self):
        self.target = 0x123456
        self.code = self.target.to_bytes(3, "little")
        self.span = dict(object=3, source="fixture.asm", offset=5, size=3,
                         terminal_implicit_high_zero=True, relocations=[[0, 7, 16, 1, self.target, 0]])
        self.registration = dict(other_object_sizes={"3": 100}, other_object_stored_sizes={"3": 8},
                                 bindings=dict(ANG_TABLE=0), **{"angle_table.asm": [0, 1, "hash"]},
                                 extra_object_sources=[self.span])

    def normalized(self):
        return object_source_spans(self.registration)[0]

    def test_source_and_physical_eof_are_checked_without_mutating_payload(self):
        span = self.normalized()
        self.assertNotIn("object_stored_size", self.span)
        self.assertEqual(span["object_stored_size"], 8)
        verify_module_relocations(self.code, span)
        image = SimpleNamespace(objects=[(2000000,), (100,), (100,)], object_offset=lambda obj: 8192,
                                payload=bytes(8197) + self.code,
                                fixup_pages=((), (), ((7, 16, 5, 1),)))
        original = image.payload
        mapped = physical_object_span(span, self.registration, image)
        verify_module_relocations(self.code, mapped, image)
        self.assertEqual(image.payload, original)
        image.payload += b"\0"
        with self.assertRaisesRegex(ValueError, "physical payload EOF"):
            verify_module_relocations(self.code, mapped, image)

    def test_ordinary_three_byte_operand_and_unvalidated_marker_are_rejected(self):
        ordinary = dict(self.span)
        del ordinary["terminal_implicit_high_zero"]
        with self.assertRaisesRegex(ValueError, "operand mismatch"):
            verify_module_relocations(self.code, ordinary)
        with self.assertRaisesRegex(ValueError, "EOF context"):
            verify_module_relocations(self.code, self.span)

    def test_registration_requires_explicit_stored_extent_and_derived_context(self):
        for mutation in ("not_eof", "wrong_object", "no_stored", "false", "forged_context"):
            reg = deepcopy(self.registration)
            span = reg["extra_object_sources"][0]
            if mutation == "not_eof":
                span["offset"] -= 1
            elif mutation == "wrong_object":
                reg["other_object_sizes"]["2"] = 100
                span["object"] = 2
            elif mutation == "no_stored":
                reg.pop("other_object_stored_sizes")
            elif mutation == "false":
                span["terminal_implicit_high_zero"] = False
            else:
                span["object_stored_size"] = 8
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                object_source_spans(reg)

    def test_only_three_stored_bytes_and_zero_high_byte_are_allowed(self):
        for count in (1, 2, 4):
            span = dict(self.normalized(), size=count, object_stored_size=5 + count)
            code = self.target.to_bytes(4, "little")[:count]
            with self.subTest(count=count), self.assertRaises(ValueError):
                verify_module_relocations(code, span)
        bad = deepcopy(self.normalized())
        bad["relocations"][0][4] |= 1 << 24
        with self.assertRaisesRegex(ValueError, "operand mismatch"):
            verify_module_relocations(self.code, bad)

    def test_selector_other_target_objects_and_nonobserved_flags_are_rejected(self):
        for changes in ((2, 0, 1), (7, 0, 1), (7, 16, 3)):
            span = deepcopy(self.normalized())
            span["relocations"][0][1:4] = changes
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                verify_module_relocations(self.code, span)
        span = dict(self.normalized(), relocations=[])
        with self.assertRaisesRegex(ValueError, "exactly one"):
            verify_module_relocations(self.code, span)

    def test_terminal_dispatch_does_not_relax_ordinary_dispatch_slot_rules(self):
        span = dict(self.normalized(), data_ranges=[dict(offset=0, size=3, kind="terminal_dispatch_targets")])
        verify_module_relocations(self.code, span)
        span["data_ranges"][0]["kind"] = "dispatch_targets"
        with self.assertRaises(ValueError):
            module_data_ranges(span, self.code)
        span["data_ranges"][0]["kind"] = "terminal_dispatch_targets"
        del span["terminal_implicit_high_zero"]
        with self.assertRaises(ValueError):
            module_data_ranges(span, self.code)


if __name__ == "__main__":
    unittest.main()
