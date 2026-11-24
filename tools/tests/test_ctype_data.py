"""Default-locale semantics and exact source assembly of the Watcom class table."""
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ctype_data as ctype
from build_powerslave import assemble, select_nasm
from source_modules import module_data_ranges


class CtypeData(unittest.TestCase):
    def test_named_ascii_flags_and_high_bytes(self):
        expected = {-1: 0, 0: ctype.CONTROL, 9: ctype.CONTROL | ctype.SPACE,
                    32: ctype.PRINTABLE | ctype.SPACE, 33: ctype.PRINTABLE | ctype.PUNCTUATION,
                    ord("0"): ctype.PRINTABLE | ctype.DIGIT | ctype.HEX_DIGIT,
                    ord("A"): ctype.PRINTABLE | ctype.UPPER | ctype.HEX_DIGIT,
                    ord("Z"): ctype.PRINTABLE | ctype.UPPER,
                    ord("f"): ctype.PRINTABLE | ctype.LOWER | ctype.HEX_DIGIT,
                    ord("z"): ctype.PRINTABLE | ctype.LOWER, 127: ctype.CONTROL}
        for char, flags in expected.items():
            self.assertEqual(ctype.classification(char), flags)
        self.assertTrue(all(ctype.classification(char) == 0 for char in range(128, 256)))
        for bad in (-2, 256, True, "A"):
            with self.assertRaises(ValueError):
                ctype.classification(bad)

    def test_assembly_body_eof_and_padding_match_all_original_pins(self):
        table = ctype.packed_table()
        self.assertEqual((len(table), sha256(table).hexdigest()), (257, ctype.TABLE_SHA256))
        with TemporaryDirectory() as directory:
            for origin in (0x6350, 0x626c, 0x65b8):
                code = assemble(select_nasm(), Path(directory), "ctype_table.asm", CODE_ORG=origin)
                self.assertEqual(code, table + bytes(3))
                self.assertEqual(sha256(code).hexdigest(), "aa7c475e5906c860179043f51f1a7ff5272a28ed3526889b098ed8bcfafa41ce")

    def test_field_changes_and_relocation_overlap_fail(self):
        table = ctype.packed_table()
        span = dict(offset=0x6350, size=257, relocations=[],
                    data_ranges=[dict(offset=0, size=257, kind="watcom_ctype_table")])
        module_data_ranges(span, table)
        for site in (0, 1, 32, 128, 256):
            changed = bytearray(table)
            changed[site] ^= 1
            with self.assertRaisesRegex(ValueError, "ASCII rules"):
                module_data_ranges(span, changed)
        span["relocations"] = [[128, 7, 0, 3, 0, 6]]
        with self.assertRaisesRegex(ValueError, "intersects character classification"):
            module_data_ranges(span)


if __name__ == "__main__":
    unittest.main()
