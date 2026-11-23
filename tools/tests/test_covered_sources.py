"""Whole-module replacements must preserve pinned subspans without double credit."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from source_modules import covered_source_spans, verify_covered_subspans
import restoration_coverage


class CoveredSources(unittest.TestCase):
    def setUp(self):
        self.code = b"headMATHtail"
        self.span = dict(source="full.s", offset=20, size=12, relocations=[])
        self.registration = {
            "random.asm": [0, 4, "hash"], "angle.asm": [8, 4, "hash"],
            "engine_math.asm": [24, 4, sha256(b"MATH").hexdigest()],
            "angle_table.asm": [1000, 4, "hash"], "code_object_size": 100,
            "extra_sources": [self.span], "covered_sources": {"engine_math.asm": "full.s"},
        }

    def test_preserved_subspan_and_unique_coverage(self):
        self.assertEqual(covered_source_spans(self.registration), {"engine_math.asm": self.span})
        verify_covered_subspans(self.registration, self.span, self.code)
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "source-spans.json").write_text(json.dumps({"fixture": self.registration}))
            with patch.object(restoration_coverage, "INPUTS", path), patch.object(restoration_coverage, "TARGETS", [("fixture",)]):
                result = restoration_coverage.coverage()["fixture"]
        self.assertEqual(result["instruction_source_bytes"], 20)
        self.assertEqual(result["instruction_percent"], 20)

    def test_changed_or_truncated_subspan_fails(self):
        for code in (b"headMATXtail", b"headMA"):
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, "pinned subspan"):
                verify_covered_subspans(self.registration, self.span, code)

    def test_invalid_override_and_unregistered_overlap(self):
        for change in ("missing_target", "duplicate_target", "outside", "noninstruction", "missing_override", "data_overlap"):
            registration = deepcopy(self.registration)
            if change == "missing_target":
                registration["covered_sources"]["engine_math.asm"] = "absent.s"
            elif change == "duplicate_target":
                registration["extra_sources"].append(deepcopy(self.span))
            elif change == "outside":
                registration["engine_math.asm"][0] = 19
            elif change == "noninstruction":
                registration["covered_sources"] = {"angle_table.asm": "full.s"}
            elif change == "missing_override":
                registration["covered_sources"] = {}
            else:
                registration["extra_sources"][0]["data_ranges"] = [dict(offset=4, size=4, kind="alignment")]
            with self.subTest(change=change), self.assertRaises(ValueError):
                covered_source_spans(registration)


if __name__ == "__main__":
    unittest.main()
