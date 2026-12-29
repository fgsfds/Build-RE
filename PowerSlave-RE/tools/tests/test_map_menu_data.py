from hashlib import sha256
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from map_menu_data import packed_records, gas_source
from source_modules import module_data_ranges


class MapMenuData(unittest.TestCase):
    def setUp(self):
        self.span = dict(offset=0, size=933, relocations=[], data_ranges=[
            dict(offset=0, size=932, kind="map_menu_data")])

    def test_independent_dos_prefix_digest(self):
        records = packed_records()
        self.assertEqual(len(records), 932)
        self.assertEqual(sha256(records).hexdigest(),
                         "0ffdc25891adaab27817fe8acb4db4264f1a4f551651137a67b6b4ee7cb76fcc")
        module_data_ranges(self.span, records + b"\xc3")

    def test_corrupted_or_truncated_records_rejected(self):
        records = bytearray(packed_records())
        records[460] ^= 1
        with self.assertRaisesRegex(ValueError, "Map records"):
            module_data_ranges(self.span, records + b"\xc3")
        self.span["data_ranges"][0]["size"] = 931
        with self.assertRaisesRegex(ValueError, "Map records"):
            module_data_ranges(self.span)

    def test_relocation_straddling_records_rejected(self):
        self.span["relocations"] = [[930, 7, 16, 1, 123, 0]]
        with self.assertRaisesRegex(ValueError, "immutable map records"):
            module_data_ranges(self.span)

    def test_named_fields_use_packed_directives(self):
        source = gas_source()
        for name in ("MapLevelOffsets", "mapNamePlaques", "FireTiles", "MapLevelFires"):
            self.assertIn(name + ":", source)
        self.assertNotIn(".align", source)
        self.assertEqual(source.count("    .short "), 43)
