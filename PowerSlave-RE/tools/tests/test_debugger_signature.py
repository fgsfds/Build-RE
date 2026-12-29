import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from source_modules import module_data_ranges
import restoration_coverage


class DebuggerSignature(unittest.TestCase):
    def setUp(self):
        self.span = dict(offset=40, size=38, relocations=[], data_ranges=[
            dict(offset=20, size=6, kind="debugger_signature")])

    def test_protocol_identifier_and_complete_width(self):
        code = bytes(20) + b"WVIDEO" + bytes(12)
        module_data_ranges(self.span, code)
        with self.assertRaisesRegex(ValueError, "WVIDEO identifier"):
            module_data_ranges(self.span, bytes(38))
        self.span["data_ranges"][0]["size"] = 5
        with self.assertRaisesRegex(ValueError, "WVIDEO identifier"):
            module_data_ranges(self.span)

    def test_straddling_selector_operand_rejected(self):
        self.span["relocations"] = [[19, 2, 0, 3, 0, 0]]
        with self.assertRaisesRegex(ValueError, "intersects debugger signature"):
            module_data_ranges(self.span)

    def test_identifier_is_excluded_from_instruction_credit(self):
        registration = {
            "random.asm": [0, 10, "hash"], "angle.asm": [10, 10, "hash"],
            "engine_math.asm": [20, 10, "hash"], "angle_table.asm": [200, 4, "hash"],
            "code_object_size": 100, "extra_sources": [self.span],
        }
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "source-spans.json").write_text(json.dumps({"fixture": registration}))
            with patch.object(restoration_coverage, "INPUTS", path), patch.object(
                    restoration_coverage, "TARGETS", [("fixture",)]):
                result = restoration_coverage.coverage()["fixture"]
        self.assertEqual(result["instruction_source_bytes"], 62)
        self.assertEqual(result["debugger_signature_bytes"], 6)
