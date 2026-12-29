"""Trailing zero-initialized MACT random.c DATA contribution padding."""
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
import mact_random_tail_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class MactRandomTail(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] == 'mact_random_tail.s']
            model = data.random_tail_field(release)
            if model is None:
                self.assertEqual(spans, [])
            else:
                self.assertEqual(len(spans), 1)
                self.assertEqual(spans[0]['size'], model.size)
            yield release, spans, model

    def test_retail_tails_assemble_with_zero_fixups(self):
        with TemporaryDirectory() as directory:
            for release, spans, model in self.registrations():
                for span in spans:
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(body, model.body)
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertEqual(module_data_ranges(span, body), span['data_ranges'])

    def test_september_and_bad_contexts_are_rejected(self):
        us_span = next(spans[0] for rel, spans, _ in self.registrations() if rel == data.RELEASES[0])
        for change in ('body', 'size', 'origin', 'binding', 'classification', 'fixup', 'september'):
            span = deepcopy(us_span)
            body = bytes(span['size'])
            if change == 'body':
                body = b'\1' + body[1:]
            elif change == 'size':
                span['size'] += 4
                span['data_ranges'][0]['size'] += 4
            elif change == 'origin':
                span['offset'] += 1
            elif change == 'binding':
                span['bindings']['CODE_ORG'] += 1
            elif change == 'classification':
                span['data_ranges'] = []
            elif change == 'fixup':
                span['relocations'] = [[0, 7, 0, 3, 1]]
            else:
                span['data_ranges'][0]['release'] = data.RELEASES[2]
            with self.subTest(change=change), self.assertRaises(ValueError):
                module_data_ranges(span, body)

    def test_pure_model_needs_no_originals_or_sources(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('mact_random_tail_data.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            script = "import sys; sys.path.insert(0,'.'); from mact_random_tail_data import *; assert [random_tail_field(r).size if random_tail_field(r) else 0 for r in RELEASES]==[12,4,0]; print('independent random tail')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent random tail', result.stdout)


if __name__ == '__main__':
    unittest.main()
