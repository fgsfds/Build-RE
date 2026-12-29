"""Original initializer pins, DOS record widths and exclusion of unknown tails."""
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
import player_gun_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class PlayerGunData(unittest.TestCase):
    def test_pinned_fields_and_record_tail_exclusions(self):
        for unit, pin in enumerate(data.PINS):
            groups = data.groups(unit)
            payload = b"".join(field.body for group in groups for field in group)
            self.assertEqual((len(groups), len(payload), sha256(payload).hexdigest()), pin)
        fields = [field for group in data.groups(1) for field in group]
        bullet = [field for field in fields if field.name.startswith("BulletInfo[")]
        weapon = [field for field in fields if field.name.startswith("WeaponInfo[")]
        self.assertEqual((len(bullet), len(weapon)), (17, 11))
        self.assertTrue(all(len(field.body) == 20 for field in bullet))
        self.assertTrue(all(len(field.body) == 34 for field in weapon))
        self.assertTrue(all(b.offset - a.offset == 32 for a, b in zip(bullet, bullet[1:])))
        self.assertTrue(all(b.offset - a.offset == 64 for a, b in zip(weapon, weapon[1:])))
        self.assertEqual(1284 - sum(len(field.body) for field in fields), 534)

    def test_original_spans_assemble_and_validate_for_all_releases(self):
        manifest = json.loads((INPUTS / "source-spans.json").read_text())
        nasm = select_nasm()
        with TemporaryDirectory() as directory:
            for release, registration in manifest.items():
                rows = [span for span in object_source_spans(registration) if span["source"] == "player_gun_data.asm"]
                self.assertEqual((len(rows), sum(row["size"] for row in rows)), (30, 1086))
                for span in rows:
                    body = assemble(nasm, Path(directory), span["source"], **span["bindings"])
                    self.assertEqual(sha256(body).hexdigest(), span["sha256"])
                    verify_module_relocations(body, span)
                bad = deepcopy(rows[0])
                bad["relocations"] = [[0, 7, 0, 3, 0, 0]]
                with self.assertRaisesRegex(ValueError, "intersects player/gun"):
                    module_data_ranges(bad)
                bad = dict(rows[0], offset=rows[0]["offset"] + 1)
                with self.assertRaisesRegex(ValueError, "typed initializer layout"):
                    module_data_ranges(bad)

    def test_schema_rejects_fake_tails_widths_and_modified_values(self):
        catalog = json.loads(data.CATALOG.read_text())
        for change in ("tail", "width", "value", "range", "opaque", "count"):
            candidate = deepcopy(catalog)
            field = candidate["fields"]["gun"][1]
            if change == "tail":
                field["format"] = "<32B"
            elif change == "width":
                field["offset"] += 1
            elif change == "value":
                field["values"][0] += 1
            elif change == "range":
                field["values"][0] = 0x10000
            elif change == "opaque":
                field["raw"] = [0] * 12
            else:
                field["values"].pop()
            with self.subTest(change=change), self.assertRaises(ValueError):
                data.groups(1, candidate)

    def test_data_model_is_independent_of_references_and_upstream_functions(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "inputs").mkdir()
            shutil.copyfile(INPUTS.parent / "player_gun_data.py", root / "player_gun_data.py")
            shutil.copyfile(data.CATALOG, root / "inputs" / data.CATALOG.name)
            script = "import sys; sys.path.insert(0,'.'); import player_gun_data as d; assert [sum(len(f.body) for g in d.groups(u) for f in g) for u in (0,1)]==[336,750]; print('typed models passed')"
            result = subprocess.run([sys.executable, "-B", "-I", "-c", script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("typed models passed", result.stdout)


if __name__ == "__main__":
    unittest.main()
