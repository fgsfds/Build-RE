"""An empty uncovered assembler result must never inherit reference bytes."""
import json
from dataclasses import dataclass
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_powerslave as builder


@dataclass
class FixtureDebug:
    symbol: object
    demand_data: bytes
    modules: list
    globals: list


class BuildSources(unittest.TestCase):
    def run_rebuild(self, empty_source=None, generated_demand=b""):
        sizes = {"random.asm": 370, "angle.asm": 383, "engine_math.asm": 270, "angle_table.asm": 4096}
        registration = {source: [offset, sizes[source], "hash"] for source, offset in
                        (("random.asm", 0), ("angle.asm", 400), ("engine_math.asm", 800), ("angle_table.asm", 1500))}
        registration["code_object_size"] = 5000
        image = SimpleNamespace(debug=b"", payload=bytes(7000), objects=[(5000, 0, 0, 1)],
                                fixup_pages=[], object_offset=lambda selector: 0)
        symbols = {"InitRandom_": 0, "GetMyAngle_": 400, "_AngTable": 1500,
                   "_sqrtable": 2000, "ksqrt_": 800, "_reciptable": 2500, "_fpuasm": 3000}
        debug = FixtureDebug(symbol=lambda module, name, selector: symbols[name],
                             demand_data=b"", modules=[], globals=[])
        def assemble(nasm, scratch, source, **bindings):
            return b"" if source == empty_source else bytes(sizes[source])
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "source-spans.json").write_text(json.dumps({"fixture": registration}))
            with patch.object(builder, "INPUTS", path), patch.object(builder, "read_image", return_value=image), \
                 patch.object(builder, "read_debug", return_value=debug), patch.object(builder, "assemble", side_effect=assemble), \
                 patch.object(builder, "restored_demand", return_value=generated_demand), \
                 patch.object(builder, "encode_loader", return_value=b""), patch.object(builder, "encode_debug", return_value=b""):
                return builder.rebuild(b"reference", b"", "assembler", path, 0, 0, "fixture", None)

    def test_valid_fixture_builds_all_spans(self):
        code, stats = self.run_rebuild()
        self.assertEqual(code, bytes(7000))
        self.assertEqual(stats["source"], 5119)

    def test_empty_uncovered_sources_fail_size_gate(self):
        for source in ("engine_math.asm", "random.asm", "angle.asm", "angle_table.asm"):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, "generated 0"):
                self.run_rebuild(empty_source=source)

    def test_generated_demand_mismatch_does_not_fall_back_to_reference(self):
        with self.assertRaisesRegex(ValueError, "demand records differ"):
            self.run_rebuild(generated_demand=b"different generated records")


if __name__ == "__main__":
    unittest.main()
