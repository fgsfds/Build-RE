"""Reject misplaced/retargeted fixups even when their counts still match."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from source_modules import verify_module_relocations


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


if __name__ == "__main__":
    unittest.main()
