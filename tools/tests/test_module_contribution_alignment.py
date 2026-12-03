"""Minimal WLINK DWORD zero-fill at Watcom debug module contribution boundaries."""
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
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations
from watcom_data_alignment import module_contribution_alignment_spans


class ModuleContributionAlignment(unittest.TestCase):
    EXPECTED_TOTALS = {
        'powerslave-us-retail': (74, 147),
        'exhumed-eu-retail': (76, 151),
        'powerslave-1996-09-24-modified': (77, 156),
    }

    def registrations(self):
        for release, registration in json.loads((INPUTS / 'source-spans.json').read_text()).items():
            spans = sorted(
                (s for s in object_source_spans(registration) if s['source'] == 'module_contribution_alignment.s'),
                key=lambda s: s['offset'],
            )
            self.assertEqual((len(spans), sum(s['size'] for s in spans)), self.EXPECTED_TOTALS[release])
            self.assertEqual([(s['offset'], s['size']) for s in spans],
                             [(at, n) for _, at, n in module_contribution_alignment_spans(release)])
            yield release, spans

    def test_all_module_contribution_gaps_assemble_and_classify(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                for span in spans:
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    self.assertEqual(body, bytes((-span['offset']) % 4))
                    self.assertEqual(module_data_ranges(span, body), span['data_ranges'])
                    verify_module_relocations(body, span)

    def test_interior_extents_values_fixups_and_wrong_context_are_rejected(self):
        for release, spans in self.registrations():
            for original in spans[:5]:
                for change in ('body', 'extent', 'origin', 'source', 'binding',
                               'boundary', 'release', 'missing', 'extra', 'fixup', 'physical'):
                    span = deepcopy(original)
                    body = bytes(span['size'])
                    if change == 'body':
                        body = b'\1' + body[1:]
                    elif change == 'extent':
                        span['size'] += 4
                        span['data_ranges'][0]['size'] += 4
                        body += bytes(4)
                    elif change == 'origin':
                        allowed = {(at, n) for _, at, n in module_contribution_alignment_spans(release)}
                        shifted = span['offset'] + 4
                        while (shifted, span['size']) in allowed:
                            shifted += 4
                        span['offset'] = shifted
                        span['bindings']['CODE_ORG'] = shifted
                    elif change == 'source':
                        span['source'] = 'archived_const_alignment.s'
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 4
                    elif change == 'boundary':
                        span['data_ranges'][0]['boundary'] = 16
                    elif change == 'release':
                        span['data_ranges'][0]['release'] = 'unknown'
                    elif change == 'missing':
                        span['data_ranges'] = []
                    elif change == 'extra':
                        span['data_ranges'].append(dict(span['data_ranges'][0]))
                    elif change == 'fixup':
                        span['relocations'] = [[0, 2, 0, 3, 1]]
                    else:
                        span['object_relative_offset'] = span['offset']
                        span['offset'] += 4
                    with self.subTest(release=release, offset=original['offset'], change=change), self.assertRaises(ValueError):
                        module_data_ranges(span, body)

    def test_physical_page_rebasing_preserves_declared_origin(self):
        for release, spans in self.registrations():
            for original in spans[:5]:
                span = deepcopy(original)
                span['object_relative_offset'] = span['offset']
                span['offset'] += 3 * 4096
                self.assertEqual(module_data_ranges(span, bytes(span['size'])), original['data_ranges'])

    def test_model_needs_no_original_binary_or_ignored_work(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('watcom_data_alignment.py', 'float_runtime_data.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            script = (
                "import sys; sys.path.insert(0, '.'); "
                "from watcom_data_alignment import RELEASES, module_contribution_alignment_spans; "
                "assert [sum(n for _, _, n in module_contribution_alignment_spans(r)) for r in RELEASES] == [147, 151, 156]; "
                "print('isolated module contribution alignment')"
            )
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('isolated module contribution alignment', result.stdout)


if __name__ == '__main__':
    unittest.main()
