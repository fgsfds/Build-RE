"""Assembled storage, exact pointer descriptors, and source-only isolation."""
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
import file_cinema_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class FileCinemaData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] in data.SOURCES.values()]
            self.assertEqual((len(spans), sum(s['size'] for s in spans)), (3, 272))
            yield release, spans

    def test_all_nine_spans_assemble_and_preserve_original_fixups(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                for span in spans:
                    model = data.storage(span['data_ranges'][0]['kind'], release)
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(body, model.body)
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span, body)), len(body))
                    if span['source'] == 'cinema_palette_pointers.s':
                        self.assertEqual(len(span['relocations']), 16)
                        self.assertEqual({tuple(r[1:4]) for r in span['relocations']}, {(7, 0, 3)})

    def test_modified_storage_bindings_classification_and_fixups_rejected(self):
        for release, spans in self.registrations():
            for original in spans:
                for change in ('body', 'origin', 'size', 'bindings', 'classification', 'relocation'):
                    span = deepcopy(original)
                    body = data.storage(span['data_ranges'][0]['kind'], release).body
                    if change == 'body':
                        body = bytes([body[0] ^ 1]) + body[1:]
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'size':
                        span['size'] += 4
                    elif change == 'bindings':
                        span['bindings']['CODE_ORG'] += 1
                    elif change == 'classification':
                        span['data_ranges'] = []
                    elif span['relocations']:
                        span['relocations'].pop()
                    else:
                        span['relocations'] = [[0, 7, 0, 3, 1]]
                    with self.subTest(release=release, source=span['source'], change=change), self.assertRaises(ValueError):
                        module_data_ranges(span, body)

    def test_models_work_without_originals_or_ignored_work(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('file_cinema_data.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            for name in ('gtl-prefix.json', 'file-cinema.json'):
                shutil.copyfile(INPUTS / name, root / 'inputs' / name)
            script = "import sys; sys.path.insert(0,'.'); from file_cinema_data import *; assert all(sum(len(storage(k,r).body) for k in SOURCES)==272 for r in RELEASES); print('independent storage')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent storage', result.stdout)


if __name__ == '__main__':
    unittest.main()
