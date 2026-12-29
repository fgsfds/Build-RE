"""Check the published progress without launching a compiler or the game."""
from pathlib import Path
import sys
import unittest

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import restoration_progress as progress


class RestorationProgressTests(unittest.TestCase):
    def test_published_table(self):
        readme = progress.README.read_text(encoding="utf-8")
        notes = progress.COUNTS.read_text(encoding="utf-8")
        self.assertEqual(progress.refresh(readme, notes), readme)

    def test_independent_columns_and_overlapping_linker_coverage(self):
        notes = f"""{progress.HEADER}
| --- | ---: | ---: | ---: |
| Instruction bytes | 100 | 200 | 400 |
| Restored C | 50 | 50 | 50 |
| ASM to reconstruct | 40 | 130 | 320 |
| ASM to keep | 10 | 10 | 10 |
| WMAKE / WLINK | 25 | 25 | 25 |
| Precompiled code | 0 | 10 | 20 |
"""
        cells = progress.table(notes).splitlines()[2].split("|")[2:5]
        self.assertEqual([c.split()[0] for c in cells], ["**50.000%**", "**25.000%**", "**12.500%**"])
        self.assertEqual([c.count("█") for c in cells], [12, 6, 3])
        with self.assertRaisesRegex(ValueError, "column 2"):
            progress.table(notes.replace("130", "129"))

    def test_bar_extremes_and_rounding(self):
        self.assertIn("░" * 24, progress.cell(0, 1000))
        self.assertIn("▏" + "░" * 23, progress.cell(1, 1000))
        self.assertIn("█" * 23 + "▉", progress.cell(999, 1000))
        self.assertIn("█" * 24, progress.cell(1000, 1000))
        self.assertIn("**18.750%** `████▌", progress.cell(3, 16))
