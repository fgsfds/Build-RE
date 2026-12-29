"""Coverage must count distinct successfully reproduced file bytes."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from verify import VerifiedImage, compare
from restoration_coverage import ASM, HAND, OTHER, retained_assembly


class CoverageTests(unittest.TestCase):
    def test_dosfile_stops_before_the_errno_setter(self):
        source = "src/game/dos_close_open_helpers.asm"
        kinds = bytes([ASM]) * 36
        self.assertEqual(retained_assembly(source, kinds), bytes([HAND]) * 30 + bytes([ASM]) * 6)
        for wrong in (kinds[:-1], kinds + bytes([ASM]), kinds[:-1] + bytes([OTHER])):
            with self.assertRaises(ValueError):
                retained_assembly(source, wrong)
        self.assertEqual(retained_assembly("src/game/dos_buffer_read_write.asm", bytes([ASM, OTHER])),
                         bytes([HAND, OTHER]))

    def test_overlapping_nested_duplicate_and_adjacent_spans(self):
        image = VerifiedImage(bytes(range(40)))
        for start, end in ((20, 30), (4, 12), (8, 24), (10, 11), (4, 12), (30, 35)):
            compare(image, start, image[start:end], "test")
        self.assertEqual(image.restored_bytes(), 31)

    def test_gaps_and_empty_spans(self):
        image = VerifiedImage(b"abcdefgh")
        compare(image, 0, b"ab", "first")
        compare(image, 6, b"gh", "last")
        compare(image, 4, b"", "empty")
        self.assertEqual(image.restored_bytes(), 4)

    def test_failed_or_truncated_comparison_does_not_count(self):
        image = VerifiedImage(b"abcd")
        for start, expected in ((0, b"ax"), (3, b"de")):
            with self.assertRaises(ValueError):
                compare(image, start, expected, "mismatch")
        self.assertEqual(image.restored_bytes(), 0)

    def test_images_have_independent_coverage(self):
        first, second = VerifiedImage(b"abc"), VerifiedImage(b"abc")
        compare(first, 0, b"abc", "first")
        self.assertEqual(first.restored_bytes(), 3)
        self.assertEqual(second.restored_bytes(), 0)


if __name__ == "__main__":
    unittest.main()
