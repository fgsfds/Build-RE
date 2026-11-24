"""Pinned data identity and non-code attribution for the generated pitch table."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gnu_assembly import assemble_gnu
from midi_pitch import frequency_table, packed_table
from source_modules import module_data_ranges
import restoration_coverage


class MidiPitch(unittest.TestCase):
    def test_pinned_table_and_observed_values(self):
        values = frequency_table()
        self.assertEqual(len(values), 128)
        self.assertEqual((values[0], values[8], values[47], values[69], values[127]), (8, 26, 247, 880, 25088))
        self.assertEqual(sha256(packed_table()).hexdigest(), "4e9713d1bdbd1e94bc05c66ac646b2bb1e37260714ab24f951ce868f0dd25bda")

    def test_generated_include_is_assembled_without_a_reference(self):
        source = """.intel_syntax noprefix
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    .include "midi_pitch.generated.inc"
    ret
ps_module_end:
"""
        with TemporaryDirectory(prefix="ps-midi-test-", dir=Path.cwd()) as directory:
            scratch = Path(directory)
            path = scratch / "pitch.s"
            path.write_text(source)
            code = assemble_gnu(path, scratch, dict(CODE_ORG=0x12345))
        self.assertEqual(code, packed_table() + b"\xc3")

    def test_data_is_immutable_and_exactly_sized(self):
        span = dict(offset=0, size=512, relocations=[], data_ranges=[dict(offset=0, size=512, kind="midi_pitch_table")])
        module_data_ranges(span, packed_table())
        with self.assertRaisesRegex(ValueError, "MIDI pitch data"):
            module_data_ranges(span, bytes(512))
        span["relocations"] = [[4, 7, 16, 3, 0, 0]]
        with self.assertRaisesRegex(ValueError, "immutable MIDI"):
            module_data_ranges(span)
        span["relocations"] = []
        span["data_ranges"][0]["size"] = 511
        with self.assertRaisesRegex(ValueError, "MIDI pitch data"):
            module_data_ranges(span)

    def test_pitch_data_adds_no_instruction_credit(self):
        registration = {
            "random.asm": [0, 10, "hash"], "angle.asm": [10, 10, "hash"],
            "engine_math.asm": [20, 10, "hash"], "angle_table.asm": [2000, 4, "hash"],
            "code_object_size": 1000,
            "extra_sources": [dict(offset=40, size=512, relocations=[], data_ranges=[dict(offset=0, size=512, kind="midi_pitch_table")])],
        }
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "source-spans.json").write_text(json.dumps({"fixture": registration}))
            with patch.object(restoration_coverage, "INPUTS", path), patch.object(restoration_coverage, "TARGETS", [("fixture",)]):
                result = restoration_coverage.coverage()["fixture"]
        self.assertEqual(result["instruction_source_bytes"], 30)
        self.assertEqual(result["instruction_percent"], 3)
        self.assertEqual(result["generated_pitch_table_bytes"], 512)


if __name__ == "__main__":
    unittest.main()
