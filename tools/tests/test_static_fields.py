from hashlib import sha256
import json
from pathlib import Path
from struct import pack
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from source_modules import module_data_ranges
import restoration_coverage


class StaticFields(unittest.TestCase):
    def span(self, kind, size, offset=0):
        return dict(offset=offset, size=size, relocations=[], data_ranges=[
            dict(offset=0, size=size, kind=kind)])

    def test_independent_title_initializer_digest(self):
        deadlines = pack("<20h", 6, 25, 43, 50, 68, 78, 101, 111,
                         134, 158, 173, 230, 6000, 1629, 2714, 3600,
                         4688, 6900, 8221, 9400)
        self.assertEqual(sha256(deadlines).hexdigest(),
                         "01c28ddc6ba4def7d01e5b79fbd5e1c09f5f6a8f712eb2427895918b77cbfeb2")
        module_data_ranges(self.span("title_skull_deadlines", 40), deadlines)

    def test_exact_delimiters_and_terminated_signature_defaults(self):
        for kind, value in (("command_line_prefixes", b"\\-/"),
                            ("dll_lx_signature_defaults", b"  \0\0" * 2)):
            span = self.span(kind, len(value))
            module_data_ranges(span, value)
            with self.assertRaisesRegex(ValueError, "named fields"):
                module_data_ranges(span, value[:-1] + b"x")
            span["data_ranges"][0]["size"] -= 1
            with self.assertRaisesRegex(ValueError, "named fields"):
                module_data_ranges(span)

    def test_relocation_cannot_intersect_static_fields(self):
        span = self.span("title_skull_deadlines", 40)
        span["relocations"] = [[25, 2, 0, 3, 0, 0]]
        with self.assertRaisesRegex(ValueError, "intersects named static fields"):
            module_data_ranges(span)

    def test_static_fields_add_no_instruction_credit(self):
        spans = [self.span("command_line_prefixes", 3, 40),
                 self.span("dll_lx_signature_defaults", 8, 44),
                 self.span("title_skull_deadlines", 40, 60)]
        registration = {
            "random.asm": [0, 10, "hash"], "angle.asm": [10, 10, "hash"],
            "engine_math.asm": [20, 10, "hash"], "angle_table.asm": [200, 4, "hash"],
            "code_object_size": 100, "extra_sources": spans,
        }
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "source-spans.json").write_text(json.dumps({"fixture": registration}))
            with patch.object(restoration_coverage, "INPUTS", path), patch.object(
                    restoration_coverage, "TARGETS", [("fixture",)]):
                result = restoration_coverage.coverage()["fixture"]
        self.assertEqual(result["instruction_source_bytes"], 30)
        self.assertEqual(result["named_static_field_bytes"], 51)
