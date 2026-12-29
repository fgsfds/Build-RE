"""Exercise the conventional-link verifier without a DOS installation."""
from pathlib import Path
from struct import pack
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_conventional import numeric_fields, verify_data
from omf_fixups import Fixup
from wlink_verification import compare_operands, map_publics


class ConventionalTests(unittest.TestCase):
    def setUp(self):
        data = bytearray()
        self.symbols = {}
        for name, value in numeric_fields():
            self.symbols[name] = (2, len(data))
            data.extend(value)
        self.image = SimpleNamespace(payload=b"xx" + data, object_offset=lambda i: 2,
                                     objects=[(2,), (len(data),)])

    def test_all_fields_are_initialized_even_the_zero_seed(self):
        verify_data(self.image, self.symbols)
        self.assertEqual(self.image.payload[2:14], pack("<III", 0, 0x11111111, 0x01010101))
        self.assertEqual(self.symbols["_MySinTable"], (2, 12))
        self.assertEqual(self.symbols["_AngTable"], (2, 8204))
        self.assertEqual(self.symbols["_crc16tab"], (2, 12316))

    def test_rejects_missing_moved_duplicate_or_damaged_fields(self):
        original = self.image.payload
        for name, (_, at) in self.symbols.items():
            for change in (None, (1, at), (2, at + 4)):
                bad = self.symbols.copy()
                if change is None:
                    del bad[name]
                else:
                    bad[name] = change
                with self.subTest(name=name, change=change), self.assertRaises(ValueError):
                    verify_data(self.image, bad)
            self.image.payload = bytearray(original)
            self.image.payload[2 + at] ^= 1
            with self.subTest(field=name), self.assertRaises(ValueError):
                verify_data(self.image, self.symbols)
            self.image.payload = original
        with self.assertRaises(ValueError):
            map_publics("0002:00000000+ _randA\n0002:00000000* _randA\n")
        for data in (original[:-1], original + b"\0"):
            self.image.payload = data
            with self.assertRaises(ValueError):
                verify_data(self.image, self.symbols)
        self.image.payload = original
        self.image.objects[1] = (12840,)
        with self.assertRaises(ValueError):
            verify_data(self.image, self.symbols)

    def compare(self, records, code):
        image = SimpleNamespace(payload=code, fixup_pages=[records])
        reference = b"\xa1" + pack("<I", 98) + b"\xc3"
        raw = b"\xa1" + pack("<i", -2) + b"\xc3"
        fixup = Fixup(1, 1, 4, 9, False, (5, 0), (2, 1), 0)
        return compare_operands(image, {"_tab": (2, 16)}, {"_TEXT": (1, 2, 6)},
                                reference, raw, [fixup], [None, "_tab"], {1: "_TEXT"})

    def test_negative_symbol_addend_and_shifted_code(self):
        record = (7, 0, 3, 2)
        linked = b"  \xa1" + pack("<I", 14) + b"\xc3"
        self.assertEqual(self.compare([record], linked), (0, 1))
        for field, error in enumerate((4, 16, 4, 1)):
            bad = list(record)
            bad[field] = error
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.compare([tuple(bad)], linked)
        for records in ([], [record, record]):
            with self.assertRaises(ValueError):
                self.compare(records, linked)
        for pos in (2, 3, 7):
            bad = bytearray(linked)
            bad[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                self.compare([record], bad)
