"""Documented Watcom compiler LEDATA/DATA buffer residue in MACT and Miles objects."""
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
import compiler_buffer_residue as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class CompilerBufferResidue(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] == 'compiler_buffer_residue.s']
            self.assertEqual((len(spans), sum(s['size'] for s in spans)), (29, 60))
            yield release, spans

    def test_all_eighty_seven_spans_assemble_with_zero_fixups(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                models = {m.selector: m for m in data.residue_fields(release)}
                for span in spans:
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(body, models[span['bindings']['COMPILER_RESIDUE_FIELD']].body)
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertEqual(module_data_ranges(span, body), span['data_ranges'])

    def test_values_extent_classification_bindings_and_fixups_are_required(self):
        for release, spans in self.registrations():
            models = {m.selector: m for m in data.residue_fields(release)}
            for original in spans[:4]:
                for change in ('body', 'size', 'origin', 'binding', 'classification', 'fixup'):
                    span = deepcopy(original)
                    body = models[span['bindings']['COMPILER_RESIDUE_FIELD']].body
                    if change == 'body':
                        body = bytes([body[0] ^ 1]) + body[1:]
                    elif change == 'size':
                        span['size'] += 1
                        span['data_ranges'][0]['size'] += 1
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 1
                    elif change == 'classification':
                        span['data_ranges'] = []
                    else:
                        span['relocations'] = [[0, 7, 0, 3, 1]]
                    with self.subTest(change=change), self.assertRaises(ValueError):
                        module_data_ranges(span, body)

    def test_pure_model_needs_no_originals_or_sources(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('compiler_buffer_residue.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            script = "import sys; sys.path.insert(0,'.'); from compiler_buffer_residue import *; assert [sum(len(f.body) for f in residue_fields(r)) for r in RELEASES]==[60,60,60]; print('independent residue')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent residue', result.stdout)


if __name__ == '__main__':
    unittest.main()
