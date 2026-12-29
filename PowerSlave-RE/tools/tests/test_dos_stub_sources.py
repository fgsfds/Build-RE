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
        expected = {"dos_begtext.s": (8, "1e8c03b3a7ba44220ba920d2bf347d76f3c4f45c2844e474f20072bfc6e6f966", 7),
                    "dos_launcher.s": (774, "423026cb9a9c5c64c1842555663ea249f80fba1fb65be088f0b238065d59dea6", 774),
                    "dos_startup.s": (1709, "4caecc8a824eb07474963040adc31614f89947cc12ef59bc17e3d365e7f1c9bb", 1506),
                    "dos_dosseg.s": (2, "96b193fd411f87dce674b30927ff71d65c01d74a6ae8f6bc38d1a4717e8587f8", 1),
                    "dos_runtime.s": (7267, "1d8b5c335672a22134b76c3ff6083a7f6483cefdac2b4870f18c4de99db7ca03", 7088),
                    "dos_dgroup_strings.s": (450, "f4bb48df9061bcca60ad13ead1934c682ce2a90da5aff855f05aa69957b037b5", 0),
                    "dos_dgroup_pointers.s": (44, "6a0e7337a9a28ea3734953996d7ba40c133734f4aac652bb88c045f08663d51f", 0),
                    "dos_dgroup_state.s": (326, "4fe203b53fca0d9524f33c1eb7c6c6dcd1de35288d561c73d231000cb299dd4b", 0),
                    "dos_dgroup_file_mode.s": (2, "b413f47d13ee2fe6c845b2ee141af81de858df4ec549a58b7970bb96645bc8d2", 0),
                    "dos_dgroup_heap.s": (50, "2413eb788e05a14e89381ae987f914b1f994d4b31328db7925ae3bf3ef235d09", 0),
                    "dos_dgroup_exec.s": (96, "bc172b0cfe6d35e129540e815c5d78a170bd0cf04c7bff17dabbe4d92acb847f", 0),
                    "dos_dgroup_errno_bound.s": (2, "46e04d129d7b45d054469ce34e24069a1426b3e34f1b68a3d1bff1e070aee192", 0),
                    "dos_dgroup_tmpfile.s": (1, "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb", 0),
                    "dos_dgroup_stream_head.s": (3, "fe45c30e7c57d882e7ae12ae74eb6a77cc835dd709cae7c18b062f96f407723e", 0)}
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
        changed = bytearray(original)
        changed[sources.LOAD_BASE + span["load_offset"]] ^= 1
        by_source = {row["source"]: original[sources.LOAD_BASE + row["load_offset"]:sources.LOAD_BASE + row["load_offset"] + row["size"]]
                     for row in sources.stub_source_spans()}
        with TemporaryDirectory() as directory, patch.object(builder, "assemble", side_effect=lambda nasm, scratch, filename, **bindings: by_source[filename]):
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
            shutil.copyfile(builder.TOOLS / "dos_dgroup_data.py", root / "dos_dgroup_data.py")
            shutil.copyfile(builder.INPUTS / "dos-dgroup.json", root / "inputs" / "dos-dgroup.json")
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

    def test_dgroup_cannot_claim_instructions_unknown_bytes_or_unbound_pointers(self):
        spans = [span for span in sources.stub_source_spans() if span["source"].startswith("dos_dgroup_")]
        self.assertEqual(sum(span["size"] for span in spans), 974)
        self.assertEqual(sum(span["instruction_bytes"] for span in spans), 0)
        for baseline in spans:
            for change in ("instruction", "relocation", "offset", "field", "opaque", "bindings"):
                candidate = deepcopy(baseline)
                if change == "instruction":
                    candidate["instruction_bytes"] = 1
                elif change == "relocation":
                    candidate["mz_relocations"] = [[0, 0, 0]]
                elif change == "offset":
                    candidate["load_offset"] += 1
                elif change == "field":
                    candidate["data_ranges"][0]["offset"] += 1
                elif change == "opaque":
                    candidate["data_ranges"][0]["kind"] = "raw_words"
                else:
                    candidate["bindings"]["cs_offset_fictional_entry"] = 0
                with self.subTest(source=baseline["source"], change=change), self.assertRaisesRegex(ValueError, "named data layout"):
                    sources.verify_stub_data(candidate)

    def test_dgroup_typed_model_rejects_changed_fields_pointers_and_record_shapes(self):
        import dos_dgroup_data as model
        baseline = json.loads(model.CATALOG.read_text(encoding="ascii"))
        span = next(span for span in sources.stub_source_spans() if span["source"] == "dos_dgroup_exec.s")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "dos-dgroup.json"
            for change in ("field", "pointer", "far", "file", "priority", "unknown", "alignment"):
                catalog = deepcopy(baseline)
                fields = catalog["fields"]
                if change == "field":
                    fields[0]["value"]["count"] += 1
                elif change == "pointer":
                    catalog["code_symbols"]["empty_exit_hook"] += 1
                elif change == "far":
                    next(row for row in fields if row["kind"] == "far_pointer")["value"]["segment"] = 1
                elif change == "file":
                    next(row for row in fields if row["kind"] == "watcom_FILE")["value"]["_handle"] += 1
                elif change == "priority":
                    next(row for row in fields if row["kind"] == "watcom_priority_record")["value"]["kind"] = "far"
                elif change == "unknown":
                    fields[0]["kind"] = "raw_bytes"
                else:
                    next(row for row in fields if row["kind"] == "alignment")["size"] = 2
                path.write_text(json.dumps(catalog), encoding="ascii")
                with self.subTest(change=change), patch.object(model, "CATALOG", path), self.assertRaises(ValueError):
                    sources.verify_stub_data(span)

    def test_dos_to_le_padding_is_derived_and_bad_reference_fill_is_rejected(self):
        self.assertEqual(sources.restored_le_padding(), b"\0\0")
        self.assertEqual(sources.stub_source_bytes(sources.stub_source_spans()), 10832)
        with patch.object(sources, "STUB_SIZE", 10833), self.assertRaisesRegex(ValueError, "LE header position"):
            sources.restored_le_padding()
        changed = bytearray((builder.INPUTS / "dos-stub.bin").read_bytes())
        changed[-1] = 1
        with TemporaryDirectory() as directory, patch.object(builder, "assemble") as assembler:
            with self.assertRaisesRegex(ValueError, "DOS-to-LE alignment: first mismatch"):
                builder.restore_dos_stub(changed, "assembler", Path(directory))
            assembler.assert_not_called()

    def test_dgroup_coverage_is_complete_and_nonoverlapping(self):
        spans = [row for row in sources.stub_source_spans() if row["source"].startswith("dos_dgroup_")]
        covered = [offset - 0x2620 for row in spans for offset in range(row["load_offset"], row["load_offset"] + row["size"])]
        self.assertEqual(len(covered), len(set(covered)))
        self.assertEqual(set(range(974)), set(covered))

    def test_complete_stub_constructs_from_sources_without_reading_raw_stub(self):
        spans = sources.stub_source_spans()
        image = bytearray(sources.restored_mz_header(spans))
        with TemporaryDirectory() as directory:
            for span in spans:
                self.assertEqual(len(image), sources.LOAD_BASE + span["load_offset"])
                code = builder.assemble(builder.select_nasm(), Path(directory), span["source"], **span["bindings"])
                sources.verify_stub_code(code, span)
                image.extend(code)
        self.assertEqual(len(image), sources.LOAD_BASE + sources.LOAD_SIZE)
        image.extend(sources.restored_le_padding())
        self.assertEqual((len(image), sha256(image).hexdigest()), (sources.STUB_SIZE, builder.STUB_SHA256))


if __name__ == "__main__":
    unittest.main()
