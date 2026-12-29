"""Regression checks for EPB's measured README and attribution snapshots."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import restoration_coverage as coverage
import restoration_progress as progress


def report():
    targets, breakdown = {}, {}
    for target, c in zip(progress.TARGETS, (20, 45)):
        targets[target] = dict(c=c, c_from_omf=12, assembly=20, authored_inline_assembly=3,
                               inline_or_mixed_upper_bound=2, opaque_code=55, data_or_padding=8,
                               source_owned_instruction_bytes=c+25, code_and_opaque_bytes=c+80)
        breakdown[target] = {'hardware': {'assembly': 5, 'data_or_padding': 2},
                             'precompiled': {'test.lib': 50, 'watcom-startup.obj': 5}}
    return {'targets': targets, 'breakdown': breakdown}


class ProgressTests(unittest.TestCase):
    def test_times_preserves_instructions_and_excludes_expression_padding(self):
        listing = '\n'.join([
            '     1 00000000 90<rep 2h>                  times 2 nop',
            '     2 00000002 00<rep 6h>                  times 8 - ($ - $$) db 0',
            '     3 00000008 0000<rep 2h>                times 2 dw 0',
            '     4 0000000C C3                          ret',
        ])
        self.assertEqual(coverage.listing_counts(listing, 13), {'assembly': 3, 'data_or_padding': 10})

    def test_assembly_split_never_credits_inline_or_precompiled_as_c(self):
        data = report()
        row = progress.measures(data['targets']['retail-1.0'], data['breakdown']['retail-1.0'])
        self.assertEqual(list(row.values()), [20, 20, 5, 0, 55])
        table = progress.readme_table(data)
        self.assertEqual(len(table.splitlines()), 7)
        self.assertIn('**20.000%**', table.splitlines()[2])
        self.assertIn('**36.000%**', table.splitlines()[2])
        self.assertIn('**44.000%**', table.splitlines()[-1])

    def test_native_coverage_overlaps_source_only(self):
        data = report()
        counts = data['targets']['retail-1.0']
        detail = data['breakdown']['retail-1.0']
        detail.update(native_link=45, runtime_assembly={'fills': 4})
        self.assertEqual(list(progress.measures(counts, detail).values()), [20, 16, 9, 45, 55])
        detail.update(audio_assembly={'mix': 3})
        self.assertEqual(list(progress.measures(counts, detail).values()), [20, 13, 12, 45, 55])
        for bad in (-1, 46):
            detail['native_link'] = bad
            with self.assertRaises(ValueError):
                progress.measures(counts, detail)

    def test_keep_requires_separate_standalone_and_inline_budgets(self):
        data = report()
        counts = data['targets']['update']
        detail = data['breakdown']['update']
        detail.update(raster={'assembly': 10, 'data_or_padding': 2}, retained_inline={'test': 2})
        self.assertEqual(list(progress.measures(counts, detail).values()), [45, 8, 17, 0, 55])
        for standalone, inline in [(16, 0), (0, 4), (-1, 1), (1, -1)]:
            detail.update(raster={'assembly': standalone}, retained_inline={'test': inline})
            with self.assertRaisesRegex(ValueError, 'Inconsistent'):
                progress.measures(counts, detail)

    def test_invalid_partitions_and_missing_release_fail(self):
        for key, value in [('assembly', 4), ('c', -1), ('opaque_code', 54), ('code_and_opaque_bytes', 0)]:
            data = report()
            data['targets']['update'][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                progress.readme_table(data)
        data = report()
        data['breakdown']['update']['hardware']['assembly'] = 21
        with self.assertRaises(ValueError):
            progress.readme_table(data)
        del data['targets']['update']
        with self.assertRaises(ValueError):
            progress.readme_table(data)

    def test_small_positive_and_near_full_bars_remain_distinct(self):
        for count, fill in [(0, '░'*24), (1, '▏'+'░'*23), (9999, '█'*23+'▉'), (10000, '█'*24)]:
            self.assertIn(fill, progress.bar(count, 10000))
        for n, d in [(-1, 100), (1, 0), (101, 100)]:
            with self.assertRaises(ValueError):
                progress.bar(n, d)

    def test_ambiguous_or_missing_markers_are_rejected(self):
        start, end = progress.START, progress.END
        for text in ['', start, end+start, start+start+end, start+end+end]:
            with self.assertRaises(ValueError):
                progress.replace_table(text, 'new')

    @patch('builtins.print')
    def test_sync_is_bounded_idempotent_and_check_does_not_write(self, _print):
        with TemporaryDirectory() as tmp, patch.object(progress, 'registrations', return_value=[]):
            root = Path(tmp)
            docs = root / 'docs'
            docs.mkdir()
            readme = root / 'README.md'
            detail = docs / 'C-RESTORATION-PROGRESS.md'
            history = docs / 'C-RESTORATION-HISTORY.json'
            seed = f'prefix\n{progress.START}\nold\n{progress.END}\nsuffix\n'
            for path in (readme, detail):
                path.write_text(seed, encoding='utf-8')
            samples = '"samples": [{"t": 17,"n": 0}]'
            history.write_text('{"current_targets": {},' + samples + '}\n', encoding='utf-8')
            data = report()
            with self.assertRaisesRegex(ValueError, 'Stale coverage'):
                progress.sync_progress(root, tmp, data, write=False)
            self.assertEqual(readme.read_text(encoding='utf-8'), seed)
            progress.sync_progress(root, tmp, data, write=True)
            actual = readme.read_text(encoding='utf-8')
            self.assertTrue(actual.startswith('prefix\n') and actual.endswith('\nsuffix\n'))
            self.assertIn('test.lib', detail.read_text(encoding='utf-8'))
            saved = history.read_text(encoding='utf-8')
            self.assertIn(samples, saved)
            self.assertEqual(json.loads(saved)['current_targets'], data['targets'])
            progress.sync_progress(root, tmp, data, write=False)
            detail.write_text(seed, encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'C-RESTORATION-PROGRESS.md'):
                progress.sync_progress(root, tmp, data, write=False)


if __name__ == '__main__':
    unittest.main()
