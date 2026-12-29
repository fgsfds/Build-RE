"""Literal semantics, source-only generation, and placement/fixup checks."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plain_text_data as text
from build_powerslave import assemble, select_nasm
from object_sources import physical_object_span
from source_modules import module_data_ranges, verify_module_relocations


class PlainTextData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads(text.CATALOG.read_text(encoding="ascii"))

    def test_all_release_literals_match_independent_reference_pins(self):
        for release, expected in text.EXPECTED.items():
            blocks = text.restored_blocks(release, self.catalog)
            self.assertEqual((len(blocks), sum(len(b.strings) for b in blocks), sum(len(b.body) for b in blocks),
                              sha256(b"".join(b.body for b in blocks)).hexdigest()), expected)
            self.assertTrue(all(b.body.endswith(b"\0") for b in blocks))

    def test_generator_works_with_only_catalog_and_module(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "inputs").mkdir()
            shutil.copyfile(text.CATALOG.parent.parent / "plain_text_data.py", root / "plain_text_data.py")
            shutil.copyfile(text.CATALOG, root / "inputs" / text.CATALOG.name)
            script = """import sys; sys.path.insert(0, '.')
import plain_text_data as t
for variant,release in enumerate(t.VARIANTS):
    blocks=t.restored_blocks(release)
    assert sum(len(b.body) for b in blocks)==t.EXPECTED[release][2]
    assert 'db ' in t.nasm_source(variant,0)
print('three independent text catalogs passed')
"""
            result = subprocess.run([sys.executable, "-B", "-I", "-c", script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("three independent text catalogs passed", result.stdout)

    def test_schema_rejects_raw_fields_nul_nontext_and_lost_terminators(self):
        release = text.VARIANTS[0]
        for mutation in ("raw", "nul", "nontext", "empty", "origin", "duplicate", "changed"):
            candidate = deepcopy(self.catalog)
            block = candidate["releases"][release][0]
            if mutation == "raw":
                block["raw_bytes"] = [1, 2, 3]
            elif mutation == "origin":
                block["offset"] += 1
            elif mutation == "duplicate":
                block["strings"][1]["id"] = block["strings"][0]["id"]
            else:
                block["strings"][0]["text"] += {"nul": "\0", "nontext": "\x01", "changed": "!", "empty": ""}[mutation]
                if mutation == "empty":
                    block["strings"][0]["text"] = ""
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                text.restored_blocks(release, candidate)

    def test_nasm_quoting_retains_quotes_backslashes_and_text_controls(self):
        value = 'quoted "path\\"; it\'s\tready\r\n'
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "sample.asm").write_text("db " + text.text_operands(value) + "\n", encoding="ascii")
            subprocess.run([select_nasm(), "-f", "bin", str(root / "sample.asm"), "-o", str(root / "sample.bin")], check=True)
            self.assertEqual((root / "sample.bin").read_bytes(), value.encode("ascii") + b"\0")

    def test_real_blocks_assemble_and_catalog_origin_is_enforced(self):
        nasm = select_nasm()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for variant, release in enumerate(text.VARIANTS):
                block = text.restored_blocks(release)[0]
                generated = assemble(nasm, root, "plain_text.asm", CODE_ORG=block.offset, TEXT_VARIANT=variant, TEXT_BLOCK=0)
                self.assertEqual(generated, block.body)

    def test_data_extent_and_relocation_overlap_rejected_before_and_after_mapping(self):
        release = text.VARIANTS[0]
        block = text.restored_blocks(release)[0]
        span = dict(object=3, source="plain_text.asm", offset=block.offset, size=len(block.body), relocations=[],
                    data_ranges=[dict(offset=0, size=len(block.body), kind="plain_text_literals", release=release, block=0)])
        module_data_ranges(span, block.body)
        image = SimpleNamespace(objects=[(100,), (2240,), (100000,)], object_offset=lambda obj: 8192,
                                payload=bytes(8192 + block.offset) + block.body, fixup_pages=())
        physical = physical_object_span(span, dict(other_object_sizes={"3": 100000}), image)
        self.assertEqual(physical["object_relative_offset"], block.offset)
        verify_module_relocations(block.body, physical, image)
        for changes in (dict(offset=block.offset + 1), dict(object=1), dict(size=len(block.body) - 1),
                        dict(relocations=[[0, 7, 0, 3, 0, 0]])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                module_data_ranges(dict(span, **changes), block.body)
        bad = bytes([block.body[0] ^ 1]) + block.body[1:]
        with self.assertRaisesRegex(ValueError, "decoded catalog"):
            module_data_ranges(span, bad)

    def test_invalid_source_selection_does_not_fall_back(self):
        for variant, index in ((True, 0), (0, -1), (0, True), (0, 10000), (4, 0)):
            with self.subTest(variant=variant, index=index), self.assertRaises(ValueError):
                text.nasm_source(variant, index)


if __name__ == "__main__":
    unittest.main()
