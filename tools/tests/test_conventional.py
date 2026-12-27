"""Exercise the conventional-link verifier without a DOS installation."""
from pathlib import Path
from struct import pack
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_conventional import compare_code, map_symbols


class ConventionalTests(unittest.TestCase):
    def setUp(self):
        self.map = (
            "_BSS  BSS  DGROUP  0002:00000210  0000000c\n"
            "0002:00000210+ _randA\n"
            "0002:00000214+ _randB\n"
            "0002:00000218+ _randC\n"
        )
        self.release = b"\xa1" + pack("<I", 98) + b"\xc3"
        self.linked = b"  \xa1" + pack("<I", 14) + b"\xc3"
        self.record = (1, 7, 0, 3, 98, 1)

    def test_map_checks_seed_order_size_and_duplicates(self):
        self.assertEqual(map_symbols(self.map)[1], 528)
        for bad in (self.map.replace("214+", "218+"), self.map.replace("0c", "10"),
                    self.map + "0002:00000210* _randA\n"):
            with self.assertRaises(ValueError):
                map_symbols(bad)

    def test_negative_symbol_addend_and_shifted_code(self):
        self.assertEqual(compare_code(self.linked, self.release, 4096, 2, [self.record], 100, 16), {3: 14})

    def test_mismatches_cannot_be_hidden_by_relocations(self):
        for field, error in enumerate((4, 2, 16, 1, 99, 0)):
            record = list(self.record)
            record[field] = error
            with self.subTest(field=field), self.assertRaises(ValueError):
                compare_code(self.linked, self.release, 4096, 2, [record], 100, 16)
        for records in ([], [self.record, self.record]):
            with self.assertRaises(ValueError):
                compare_code(self.linked, self.release, 4096, 2, records, 100, 16)
        for pos in (2, 3, 7):
            bad = bytearray(self.linked)
            bad[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                compare_code(bad, self.release, 4096, 2, [self.record], 100, 16)
