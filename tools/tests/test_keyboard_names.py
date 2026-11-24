"""Key-name alias order, reused text and exclusion of all string-gap bytes."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import keyboard_names as names
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class KeyboardNames(unittest.TestCase):
    def test_all_names_aliases_and_unemitted_gaps(self):
        for release in names.VARIANTS:
            model = names.restored_names(release)
            self.assertEqual((len(model.fields), len(model.slots), len(model.groups)), (103, 106, 97))
            self.assertEqual([i for i, label in enumerate(model.slots) if label == model.slots[0]], [0, 0x54, 0x55, 0x56, 0x60])
            self.assertEqual(len(set(model.slots)), 102)
            self.assertEqual(sha256(model.bank).hexdigest(), names.BANK_PINS[release])
            self.assertEqual(sum(len(field.body) for group in model.groups for field in group), 402)
            self.assertEqual(sum(len(field.body) for field in model.fields), 416)
            for group in model.groups:
                self.assertTrue(all(a.offset + len(a.body) == b.offset for a, b in zip(group, group[1:])))

    def test_source_assembly_and_exact_pointer_slot_descriptors(self):
        manifest = json.loads((INPUTS / "source-spans.json").read_text())
        nasm = select_nasm()
        with TemporaryDirectory() as directory:
            for release in names.VARIANTS:
                candidates = [span for span in object_source_spans(manifest[release]) if span["source"] == "keyboard_names.asm"]
                table = next(span for span in candidates if span["bindings"]["KEY_NAME_PART"] == 0)
                for span in (candidates[0], candidates[-2], table):
                    body = assemble(nasm, Path(directory), span["source"], **span["bindings"])
                    self.assertEqual(sha256(body).hexdigest(), span["sha256"])
                    verify_module_relocations(body, span)
                body = names.restored_names(release).bank
                missing = deepcopy(table)
                missing["relocations"].pop()
                with self.assertRaisesRegex(ValueError, "missing"):
                    module_data_ranges(missing, body)
                bad = deepcopy(table)
                bad["relocations"][0][3] = 1
                with self.assertRaisesRegex(ValueError, "exact object-3"):
                    module_data_ranges(bad, body)

    def test_catalog_rejects_alias_loss_text_change_and_false_reuse(self):
        catalog = json.loads(names.CATALOG.read_text())
        for mutation in ("alias", "text", "reuse", "opaque", "origin"):
            candidate = deepcopy(catalog)
            if mutation == "alias":
                candidate["slots"][0x54] = candidate["slots"][1]
            elif mutation == "text":
                candidate["names"][0]["text"] += "!"
            elif mutation == "reuse":
                candidate["names"][0]["plain_text"] = True
            elif mutation == "opaque":
                candidate["names"][0]["raw"] = [1, 2, 3]
            else:
                candidate["releases"][names.VARIANTS[0]]["text_base"] += 4
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                names.restored_names(names.VARIANTS[0], candidate)

    def test_catalog_generation_works_without_references_in_isolation(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "inputs").mkdir()
            for name in ("keyboard_names.py", "plain_text_data.py"):
                shutil.copyfile(INPUTS.parent / name, root / name)
            for name in ("keyboard-names.json", "plain-text.json"):
                shutil.copyfile(INPUTS / name, root / "inputs" / name)
            script = "import sys; sys.path.insert(0,'.'); import keyboard_names as k; assert [len(k.restored_names(r).bank) for r in k.VARIANTS]==[424]*3; print('three source-only banks passed')"
            result = subprocess.run([sys.executable, "-B", "-I", "-c", script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("three source-only banks passed", result.stdout)


if __name__ == "__main__":
    unittest.main()
