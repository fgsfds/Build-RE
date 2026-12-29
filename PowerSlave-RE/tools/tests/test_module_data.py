"""Keep dispatch pointers and inert alignment out of instruction attribution."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from source_modules import module_data_ranges
import restoration_coverage


class ModuleData(unittest.TestCase):
    def test_two_byte_link_alignment_is_minimal_and_zero(self):
        span = dict(offset=0, size=2, relocations=[],
                    data_ranges=[dict(offset=1, size=1, kind="zero_alignment", boundary=2)])
        module_data_ranges(span, b"\xc3\x00")
        with self.assertRaisesRegex(ValueError, "Nonzero bytes"):
            module_data_ranges(span, b"\xc3\x90")
        span["relocations"] = [[0,7,16,1,1,0]]
        with self.assertRaisesRegex(ValueError, "intersects alignment"):
            module_data_ranges(span)
        span["relocations"] = []
        span["size"] = 4
        span["data_ranges"][0]["size"] = 3
        with self.assertRaisesRegex(ValueError, "minimally reach"):
            module_data_ranges(span)

    def test_alignment_is_semantically_inert(self):
        for code in (b"\x90", b"\x8b\xc0", b"\x89\xc0", b"\x8d\x40\x00", b"\x90\x8b\xc0", b"\x8d\x00", b"\x8d\x80\x00\x00\x00\x00", b"\x8d\x54\x22\x00", b"\x8d\x24\x24"):
            span = dict(size=len(code), relocations=[], data_ranges=[dict(offset=0, size=len(code), kind="alignment")])
            module_data_ranges(span, code)
        for code in (b"\xcc", b"\x8b\xc1", b"\x8d\x41\x00", b"\x8d\x40\x01", b"\x8d\x80\x01\x00\x00\x00", b"\x8d\x80\x00\x00\x00", b"\x8d\x2d\x00\x00\x00\x00", b"\x8d\x54\x02\x00", b"\x8d\x54\x23\x00", b"\x8d\x54\x22"):
            span = dict(size=len(code), relocations=[], data_ranges=[dict(offset=0, size=len(code), kind="alignment")])
            with self.subTest(code=code), self.assertRaises(ValueError):
                module_data_ranges(span, code)

    def test_zero_alignment_geometry_and_contents(self):
        for boundary, size in ((4, 2), (16, 14)):
            span = dict(offset=1, size=size + 1, relocations=[],
                        data_ranges=[dict(offset=1, size=size, kind="zero_alignment", boundary=boundary)])
            module_data_ranges(span, b"\xc3" + bytes(size))
            with self.assertRaisesRegex(ValueError, "Nonzero"):
                module_data_ranges(span, b"\xc3\x01" + bytes(size - 1))
            span["data_ranges"][0]["size"] -= 1
            with self.assertRaisesRegex(ValueError, "minimally"):
                module_data_ranges(span)

    def test_dispatch_entries_need_code_relocations(self):
        span = dict(size=8, relocations=[[0, 7, 16, 1, 123, 0]],
                    data_ranges=[dict(offset=0, size=4, kind="dispatch_targets")])
        module_data_ranges(span)
        span["relocations"][0][3] = 3
        with self.assertRaisesRegex(ValueError, "code-pointer"):
            module_data_ranges(span)
        span["relocations"][0][3] = 1
        span["data_ranges"][0]["size"] = 6
        with self.assertRaisesRegex(ValueError, "code-pointer"):
            module_data_ranges(span)

    def test_reject_overlap_and_bounds(self):
        for ranges in (
            [dict(offset=0, size=2, kind="alignment"), dict(offset=1, size=2, kind="alignment")],
            [dict(offset=7, size=2, kind="alignment")],
            [dict(offset=-1, size=1, kind="alignment")],
            [dict(offset=0, size=0, kind="alignment")],
            [dict(offset=0, size=1, kind="opaque_bytes")],
        ):
            with self.subTest(ranges=ranges), self.assertRaises(ValueError):
                module_data_ranges(dict(size=8, relocations=[], data_ranges=ranges))

    def test_relocations_cannot_modify_alignment_or_partial_dispatch_slots(self):
        alignment = dict(size=8, relocations=[[0, 7, 16, 1, 0x90909090, 0]],
                         data_ranges=[dict(offset=0, size=4, kind="alignment")])
        with self.assertRaisesRegex(ValueError, "intersects alignment"):
            module_data_ranges(alignment, b"\x90" * 8)
        for extra_site in (1, 3, 5, 7):
            dispatch = dict(size=12, relocations=[[4, 7, 16, 1, 123, 0], [extra_site, 7, 16, 1, 123, 0]],
                            data_ranges=[dict(offset=4, size=4, kind="dispatch_targets")])
            with self.subTest(extra_site=extra_site), self.assertRaisesRegex(ValueError, "complete dispatch slot"):
                module_data_ranges(dispatch)

    def test_coverage_excludes_embedded_data_and_alignment(self):
        manifest = {"fixture": {
            "random.asm": [0, 10, "hash"], "angle.asm": [10, 10, "hash"],
            "engine_math.asm": [20, 10, "hash"], "angle_table.asm": [1000, 4, "hash"],
            "code_object_size": 100,
            "extra_sources": [dict(offset=40, size=20, relocations=[[0, 7, 16, 1, 123, 0]],
                data_ranges=[dict(offset=0, size=4, kind="dispatch_targets"), dict(offset=4, size=2, kind="alignment"),
                             dict(offset=17, size=3, kind="zero_alignment", boundary=4)])],
        }}
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "source-spans.json").write_text(json.dumps(manifest))
            with patch.object(restoration_coverage, "INPUTS", path), patch.object(restoration_coverage, "TARGETS", [("fixture",)]):
                result = restoration_coverage.coverage()["fixture"]
        self.assertEqual(result["instruction_source_bytes"], 41)
        self.assertEqual(result["instruction_percent"], 41)
        self.assertEqual(result["generated_dispatch_table_bytes"], 4)
        self.assertEqual(result["code_alignment_bytes"], 5)


if __name__ == "__main__":
    unittest.main()
