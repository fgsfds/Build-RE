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


if __name__ == "__main__":
    unittest.main()
