"""Source assembly must replace accepted DOS spans and never inherit empty output."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_powerslave as builder
import dos_stub_sources as sources


class DosStubSources(unittest.TestCase):
    def test_symbolic_stub_assembly_matches_independent_pins(self):
        expected = {"dos_launcher.s": (774, "423026cb9a9c5c64c1842555663ea249f80fba1fb65be088f0b238065d59dea6", 774),
                    "dos_startup.s": (1709, "4caecc8a824eb07474963040adc31614f89947cc12ef59bc17e3d365e7f1c9bb", 1506),
                    "dos_runtime.s": (7267, "1d8b5c335672a22134b76c3ff6083a7f6483cefdac2b4870f18c4de99db7ca03", 7088)}
        with TemporaryDirectory() as directory:
            for span in sources.stub_source_spans():
                code = builder.assemble(builder.select_nasm(), Path(directory), span["source"], **span["bindings"])
                sources.verify_stub_code(code, span)
                size, digest, instructions = expected[span["source"]]
                self.assertEqual((len(code), sha256(code).hexdigest()), (size, digest))
                self.assertEqual(span["instruction_bytes"], instructions)

    def test_full_stub_remains_exact_after_source_replacement(self):
        original = (builder.INPUTS / "dos-stub.bin").read_bytes()
        with TemporaryDirectory() as directory:
            restored = builder.restore_dos_stub(original, builder.select_nasm(), Path(directory))
        self.assertEqual(restored, original)
        self.assertEqual(sha256(restored).hexdigest(), builder.STUB_SHA256)

    def test_empty_assembly_and_changed_reference_bytes_cannot_fall_back(self):
        original = (builder.INPUTS / "dos-stub.bin").read_bytes()
        with TemporaryDirectory() as directory, patch.object(builder, "assemble", return_value=b""):
            with self.assertRaisesRegex(ValueError, "independent span pin"):
                builder.restore_dos_stub(original, "assembler", Path(directory))
        span = next(span for span in sources.stub_source_spans() if span["source"] == "dos_launcher.s")
        code = original[sources.LOAD_BASE + span["load_offset"]:sources.LOAD_BASE + span["load_offset"] + span["size"]]
        changed = bytearray(original)
        changed[sources.LOAD_BASE + span["load_offset"]] ^= 1
        with TemporaryDirectory() as directory, patch.object(builder, "assemble", return_value=code):
            with self.assertRaisesRegex(ValueError, "first mismatch"):
                builder.restore_dos_stub(changed, "assembler", Path(directory))

    def test_mz_relocation_overlap_and_boundary_are_checked(self):
        original = (builder.INPUTS / "dos-stub.bin").read_bytes()
        spans = sources.stub_source_spans()
        sources.verify_stub_relocations(original, spans)
        for site, error in ((8, "sites differ"), (7, "crosses"), (0xffff, "outside")):
            changed = bytearray(original)
            changed[0x40:0x42] = site.to_bytes(2, "little")
            with self.subTest(site=site), self.assertRaisesRegex(ValueError, error):
                sources.verify_stub_relocations(changed, spans)

    def test_registry_rejects_overlap_bounds_wrong_origin_and_unknown_fields(self):
        baseline = sources.stub_source_spans()
        with TemporaryDirectory() as directory:
            catalog = Path(directory) / "stub-spans.json"
            for change in ("overlap", "bounds", "origin", "extra", "empty", "not_list"):
                candidate = deepcopy(baseline)
                if change == "overlap":
                    candidate.append(deepcopy(candidate[0]))
                elif change == "bounds":
                    candidate[0]["size"] = sources.LOAD_SIZE
                elif change == "origin":
                    candidate[0]["bindings"]["CODE_ORG"] += 1
                elif change == "extra":
                    candidate[0]["raw_code"] = [0]
                else:
                    candidate = [] if change == "empty" else {}
                catalog.write_text(json.dumps(candidate))
                with self.subTest(change=change), patch.object(sources, "CATALOG", catalog), self.assertRaises(ValueError):
                    sources.stub_source_spans()

    def test_mz_header_is_source_generated_and_matches_original_metadata(self):
        spans = sources.stub_source_spans()
        header = sources.restored_mz_header(spans)
        self.assertEqual(header, (builder.INPUTS / "dos-stub.bin").read_bytes()[:sources.LOAD_BASE])
        self.assertEqual((len(header), sha256(header).hexdigest()), (96, sources.HEADER_SHA256))
        startup = next(span for span in spans if span["source"] == "dos_startup.s")
        self.assertEqual(len(startup["mz_relocations"]), 6)
        missing = deepcopy(spans)
        next(span for span in missing if span["source"] == "dos_startup.s")["mz_relocations"].pop()
        with self.assertRaisesRegex(ValueError, "all six"):
            sources.restored_mz_header(missing)
        changed = deepcopy(spans)
        next(span for span in changed if span["source"] == "dos_startup.s")["mz_relocations"][0][0] += 1
        with self.assertRaisesRegex(ValueError, "metadata pin"):
            sources.restored_mz_header(changed)

    def test_startup_data_and_mz_words_cannot_be_reclassified_or_changed(self):
        span = next(span for span in sources.stub_source_spans() if span["source"] == "dos_startup.s")
        original = (builder.INPUTS / "dos-stub.bin").read_bytes()
        start = sources.LOAD_BASE + span["load_offset"]
        code = original[start:start + span["size"]]
        sources.verify_stub_code(code, span)
        for change in ("word", "field", "accounting", "overlap"):
            candidate = deepcopy(span)
            if change == "word":
                candidate["mz_relocations"][0][2] ^= 1
            elif change == "field":
                candidate["data_ranges"][0]["offset"] += 1
            elif change == "accounting":
                candidate["instruction_bytes"] += 203
            else:
                candidate["mz_relocations"].insert(0, [3, 0, 0])
            with self.subTest(change=change), self.assertRaises(ValueError):
                sources.verify_stub_code(code, candidate)

    def test_header_generation_works_without_stub_or_assembly_in_isolation(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "inputs").mkdir()
            shutil.copyfile(builder.TOOLS / "dos_stub_sources.py", root / "dos_stub_sources.py")
            shutil.copyfile(sources.CATALOG, root / "inputs" / sources.CATALOG.name)
            script = "import sys; sys.path.insert(0,'.'); import dos_stub_sources as d; h=d.restored_mz_header(d.stub_source_spans()); assert len(h)==96; print(d.HEADER_SHA256)"
            result = subprocess.run([sys.executable, "-B", "-I", "-c", script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(sources.HEADER_SHA256, result.stdout)

    def test_runtime_data_fields_and_minimal_alignments_are_enforced(self):
        span = next(span for span in sources.stub_source_spans() if span["source"] == "dos_runtime.s")
        self.assertEqual(sum(row["size"] for row in span["data_ranges"]), 179)
        original = (builder.INPUTS / "dos-stub.bin").read_bytes()
        start = sources.LOAD_BASE + span["load_offset"]
        code = original[start:start + span["size"]]
        sources.verify_stub_code(code, span)
        for change in ("alignment", "transfer", "opaque"):
            candidate = deepcopy(span)
            if change == "alignment":
                candidate["data_ranges"][-1]["size"] += 1
            elif change == "transfer":
                transfer = next(row for row in candidate["data_ranges"] if row["kind"] == "exec_transfer_record")
                transfer["offset"] += 2
            else:
                candidate["data_ranges"][0]["kind"] = "raw_data"
            with self.subTest(change=change), self.assertRaises(ValueError):
                sources.verify_stub_code(code, candidate)


if __name__ == "__main__":
    unittest.main()
