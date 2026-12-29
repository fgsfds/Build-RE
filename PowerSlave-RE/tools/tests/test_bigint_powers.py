from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from source_modules import module_data_ranges


class BigIntPowers(unittest.TestCase):
    def setUp(self):
        values = (0, *(10 ** exponent for exponent in range(20)), (1 << 64) - 1)
        self.table = b"".join(pack("<II", n >> 32, n & 0xffffffff) for n in values)
        self.span = dict(offset=0, size=176, relocations=[], data_ranges=[
            dict(offset=0, size=176, kind="bigint_powers")])

    def test_pinned_reference_digest_and_dword_order(self):
        self.assertEqual(sha256(self.table).hexdigest(),
                         "4bb57d68843c5f4bb22ea25577a6874104f245e55d191fd303b35d037d3a7e01")
        self.assertEqual(unpack_from("<II", self.table, 20 * 8),
                         (10 ** 19 >> 32, 10 ** 19 & 0xffffffff))
        module_data_ranges(self.span, self.table)

    def test_native_qword_order_rejected(self):
        wrong = b"".join(pack("<Q", 10 ** exponent) for exponent in range(20))
        with self.assertRaisesRegex(ValueError, "high/low dword"):
            module_data_ranges(self.span, bytes(8) + wrong + bytes([255]) * 8)

    def test_partial_table_rejected(self):
        self.span["data_ranges"][0]["size"] = 168
        with self.assertRaisesRegex(ValueError, "high/low dword"):
            module_data_ranges(self.span)

    def test_relocation_cannot_cross_table_start(self):
        self.span["size"] = 180
        self.span["data_ranges"][0]["offset"] = 4
        self.span["relocations"] = [[2, 7, 16, 1, 123, 0]]
        with self.assertRaisesRegex(ValueError, "immutable BigInt"):
            module_data_ranges(self.span)
