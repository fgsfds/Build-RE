from hashlib import sha256
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fixed_tables import crc16_values, fixed_sine_values, packed_crc16, packed_fixed_sine
from source_modules import module_data_ranges


class FixedTables(unittest.TestCase):
    def test_sine_axes_signs_and_independent_reference_digest(self):
        values = fixed_sine_values()
        self.assertEqual(tuple(values[index] for index in (0, 1, 512, 1024, 1536, 2047)),
                         (0, 201, 65536, 0, -65536, -201))
        self.assertEqual(sha256(packed_fixed_sine()).hexdigest(),
                         "84dfe6902e4c8947b75f4ff0a54d82fced478dd9682255eaa973a88cbf76cf3c")

    def test_crc_entries_check_vector_and_independent_reference_digest(self):
        table = crc16_values()
        self.assertEqual((table[0], table[1], table[128], table[255]),
                         (0, 0xc0c1, 0xa001, 0x4040))
        checksum = 0
        for char in b"123456789":
            checksum = (checksum >> 8) ^ table[(checksum ^ char) & 255]
        self.assertEqual(checksum, 0xbb3d)
        self.assertEqual(sha256(packed_crc16()).hexdigest(),
                         "961656eaf43bdf70937151a003627324be86c28ca32285f58edd5f5c73c51b79")

    def test_formula_data_is_complete_immutable_and_has_no_fixups(self):
        for kind, value in (("fixed_sine_table", packed_fixed_sine()),
                            ("crc16_lookup", packed_crc16())):
            span = dict(offset=0, size=len(value), relocations=[], data_ranges=[
                dict(offset=0, size=len(value), kind=kind)])
            module_data_ranges(span, value)
            wrong = bytearray(value)
            wrong[-1] ^= 1
            with self.assertRaisesRegex(ValueError, "generated formula"):
                module_data_ranges(span, wrong)
            span["relocations"] = [[len(value) - 1, 2, 0, 3, 0, 0]]
            with self.assertRaisesRegex(ValueError, "generated lookup data"):
                module_data_ranges(span)
