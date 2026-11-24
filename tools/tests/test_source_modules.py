"""Reject misplaced/retargeted fixups even when their counts still match."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from source_modules import module_data_ranges, verify_module_relocations


class ModuleRelocations(unittest.TestCase):
    def setUp(self):
        self.code = b"\x00\x34\x12\x00\x00\x00"
        self.span = dict(source="fixture.asm", offset=100, size=6,
                         relocations=[[1, 7, 16, 3, 0x1234]])
        self.image = SimpleNamespace(payload=bytes(100) + self.code,
                                     fixup_pages=(((7, 16, 101, 3),),))

    def test_matching_operands_and_reference(self):
        verify_module_relocations(self.code, self.span, self.image)

    def test_changed_generated_operand(self):
        with self.assertRaisesRegex(ValueError, "operand mismatch"):
            verify_module_relocations(bytes(6), self.span)

    def test_same_count_different_site_or_target_object(self):
        for record in ((7, 16, 102, 3), (7, 16, 101, 1)):
            with self.subTest(record=record):
                self.image.fixup_pages = ((record,),)
                with self.assertRaisesRegex(ValueError, "sites/targets differ"):
                    verify_module_relocations(self.code, self.span, self.image)

    def test_truncated_and_duplicate_sites(self):
        span = deepcopy(self.span)
        span["relocations"] *= 2
        with self.assertRaisesRegex(ValueError, "duplicate"):
            verify_module_relocations(self.code, span)
        with self.assertRaisesRegex(ValueError, "operand mismatch"):
            verify_module_relocations(self.code[:4], self.span)

    def test_cross_page_operand_preserves_both_le_records(self):
        span = deepcopy(self.span)
        span["offset"] = 4094
        span["relocations"] = [[1, 7, 16, 3, 0x1234, 0], [1, 7, 16, 3, 0x1234, 1]]
        image = SimpleNamespace(payload=bytes(4094) + self.code,
                                fixup_pages=(((7, 16, 4095, 3),), ((7, 16, -1, 3),)))
        verify_module_relocations(self.code, span, image)
        for mutation in ("drop_record", "wrong_page", "duplicate_record", "conflicting_object"):
            with self.subTest(mutation=mutation):
                candidate = deepcopy(span)
                if mutation == "drop_record":
                    candidate["relocations"].pop()
                elif mutation == "wrong_page":
                    candidate["relocations"][1][5] = 2
                elif mutation == "duplicate_record":
                    candidate["relocations"][1][5] = 0
                else:
                    candidate["relocations"][1][3] = 2
                    candidate["relocations"].sort()
                with self.assertRaises(ValueError):
                    verify_module_relocations(self.code, candidate, image)

    def test_external_code_pointer_cannot_target_zero_alignment(self):
        code = b"\xc3\x00\x00"
        span = dict(source="fixture.asm", offset=1, size=3, relocations=[],
                    data_ranges=[dict(offset=1, size=2, kind="zero_alignment", boundary=4)])
        image = SimpleNamespace(payload=b"\x00" + code + bytes(4) + b"\x02\x00\x00\x00",
                                fixup_pages=(((7, 16, 8, 1),),))
        with self.assertRaisesRegex(ValueError, "code pointer targets"):
            verify_module_relocations(code, span, image)
        image.fixup_pages = (((7, 16, 8, 3),),)
        verify_module_relocations(code, span, image)

    def test_selector_operand_has_two_bytes_and_no_target_offset(self):
        span = dict(source="selector.asm", offset=10, size=4,
                    relocations=[[0, 2, 0, 3, 0, 0]])
        code = b"\0\0\x8e\xdb"
        image = SimpleNamespace(payload=bytes(10) + code,
                                fixup_pages=(((2, 0, 10, 3),),))
        verify_module_relocations(code, span, image)
        verify_module_relocations(code[:2], span)
        with self.assertRaisesRegex(ValueError, "operand mismatch"):
            verify_module_relocations(code[:1], span)
        with self.assertRaisesRegex(ValueError, "operand mismatch"):
            verify_module_relocations(b"\1\0\x8e\xdb", span)
        image.fixup_pages = (((2, 0, 10, 2),),)
        with self.assertRaisesRegex(ValueError, "sites/targets differ"):
            verify_module_relocations(code, span, image)
        span["relocations"][0][2] = 16
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            verify_module_relocations(code, span)

    def test_selector_cross_page_uses_two_byte_extent(self):
        span = dict(source="selector.asm", offset=4095, size=2,
                    relocations=[[0, 2, 0, 3, 0, 0], [0, 2, 0, 3, 0, 1]])
        image = SimpleNamespace(payload=bytes(4097),
                                fixup_pages=(((2, 0, 4095, 3),), ((2, 0, -1, 3),)))
        verify_module_relocations(bytes(2), span, image)
        span["offset"] = 4094
        with self.assertRaisesRegex(ValueError, "unrelated page"):
            verify_module_relocations(bytes(2), span)

    def test_selector_width_does_not_overlap_next_data_field(self):
        span = dict(source="selector.asm", offset=0, size=4,
                    relocations=[[0, 2, 0, 3, 0, 0]],
                    data_ranges=[dict(offset=2, size=2, kind="watcom_saved_ds")])
        verify_module_relocations(bytes(4), span)
        span["relocations"][0][0] = 1
        with self.assertRaisesRegex(ValueError, "startup data fields"):
            module_data_ranges(span)

    def test_selector_is_not_a_dispatch_pointer(self):
        span = dict(source="selector.asm", offset=0, size=4,
                    relocations=[[0, 2, 0, 1, 0, 0]],
                    data_ranges=[dict(offset=0, size=4, kind="dispatch_targets")])
        with self.assertRaisesRegex(ValueError, "dispatch slot"):
            module_data_ranges(span)


if __name__ == "__main__":
    unittest.main()
