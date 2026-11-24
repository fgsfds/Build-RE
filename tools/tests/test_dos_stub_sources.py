"""Source assembly must replace accepted DOS spans and never inherit empty output."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_powerslave as builder
import dos_stub_sources as sources


class DosStubSources(unittest.TestCase):
    def test_symbolic_launcher_assembly_matches_independent_pin(self):
        span, = sources.stub_source_spans()
        with TemporaryDirectory() as directory:
            code = builder.assemble(builder.select_nasm(), Path(directory), span["source"], **span["bindings"])
        sources.verify_stub_code(code, span)
        self.assertEqual((len(code), sha256(code).hexdigest()),
                         (774, "423026cb9a9c5c64c1842555663ea249f80fba1fb65be088f0b238065d59dea6"))
        self.assertEqual(span["instruction_bytes"], 774)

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
        span, = sources.stub_source_spans()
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


if __name__ == "__main__":
    unittest.main()
