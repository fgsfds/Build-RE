from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from text2_data import CATALOG, LAYOUTS, complemented_line, restored_text2
from source_modules import module_data_ranges


class Text2Data(unittest.TestCase):
    def test_complement_leaves_nul_terminator_unencoded(self):
        self.assertEqual(complemented_line("A\n"), b"\xbe\xf5\0")
        self.assertEqual(complemented_line(""), b"\0")
        with self.assertRaisesRegex(ValueError, "printable ASCII"):
            complemented_line("A\0B")

    def test_all_release_sizes_aliases_and_independent_pins(self):
        expected = {
            "powerslave-us-retail": (5740, 1612, 296, "866582ae27efe33657c02a1f4123578b4a1a103f50fd4fd3804b4c49c58a91e9"),
            "exhumed-eu-retail": (5208, 1380, 260, "cf8a89d26c7edddbfd00170c7201c923369ce2a1d86f2fce9440a679711d6502"),
            "powerslave-1996-09-24-modified": (5708, 1612, 296, "cc5bb1621ed0b1fa5d67f44865653a09ed0d740803bb9cb78f938d3fe0b51d02"),
        }
        for release, (pool_size, table_size, distinct, digest) in expected.items():
            data = restored_text2(release)
            self.assertEqual((len(data.pool), len(data.pointers)), (pool_size, table_size))
            self.assertEqual(sha256(data.pool).hexdigest(), digest)
            addresses = unpack(f"<{table_size // 4}I", data.pointers)
            self.assertEqual(len(set(addresses)), distinct)
            self.assertEqual(set(addresses), set(data.string_offsets.values()))
            self.assertEqual(data.pool[data.text_size:], bytes((-(LAYOUTS[release][0] + data.text_size)) % 4))

    def test_catalog_rejects_unknown_fields_duplicate_ids_and_alias_loss(self):
        catalog = json.loads(CATALOG.read_text())
        for mutation in ("extra", "duplicate", "missing_alias", "changed_text"):
            candidate = deepcopy(catalog)
            fields = candidate["powerslave-us-retail"]
            if mutation == "extra":
                fields["strings"][0]["raw"] = "00"
            elif mutation == "duplicate":
                fields["strings"][1]["id"] = fields["strings"][0]["id"]
            elif mutation == "missing_alias":
                fields["entries"][-1] = "gstring_999"
            else:
                fields["strings"][0]["text"] += "!"
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                restored_text2("powerslave-us-retail", candidate)

    def test_pool_is_immutable_and_pointer_slots_require_exact_relocations(self):
        release = "powerslave-us-retail"
        data = restored_text2(release)
        pool = dict(offset=LAYOUTS[release][0], size=len(data.pool), relocations=[],
                    data_ranges=[dict(offset=0, size=data.text_size, kind="text2_pool", release=release)])
        module_data_ranges(pool, data.pool)
        pool["relocations"] = [[1, 7, 0, 3, 12, 1]]
        with self.assertRaisesRegex(ValueError, "intersects complemented text"):
            module_data_ranges(pool)
        values = unpack(f"<{len(data.pointers) // 4}I", data.pointers)
        table = dict(offset=LAYOUTS[release][1], size=len(data.pointers),
                     relocations=[[4 * i, 7, 0, 3, value, 10] for i, value in enumerate(values)],
                     data_ranges=[dict(offset=0, size=len(data.pointers), kind="text2_pointers", release=release)])
        module_data_ranges(table, data.pointers)
        for mutation in ("remove", "object", "target", "flags"):
            candidate = deepcopy(table)
            if mutation == "remove":
                candidate["relocations"].pop()
            else:
                column, value = {"object": (3, 1), "target": (4, 0), "flags": (2, 16)}[mutation]
                candidate["relocations"][0][column] = value
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                module_data_ranges(candidate, data.pointers)
