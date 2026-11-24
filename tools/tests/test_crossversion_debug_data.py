"""Corroborated format roles, original pins and no duplicate September credit."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import crossversion_debug_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class CrossversionDebugData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] == 'crossversion_debug_text.s']
            self.assertEqual((len(spans),sum(s['size'] for s in spans)), (2,4) if 'modified' in release else (5,13))
            yield release,spans

    def test_all_twelve_original_spans_assemble_with_zero_fixups(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.registrations():
                models = {m.selector:m for m in data.debug_fields(release)}
                for span in spans:
                    body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                    self.assertEqual(body,models[span['bindings']['CROSSVERSION_DEBUG_FIELD']].body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_covered_september_counterparts_cannot_be_registered_again(self):
        release = data.RELEASES[2]
        self.assertEqual([f.selector for f in data.debug_fields(release)],[2,3])
        original = next(s for r,ss in self.registrations() if r == release for s in ss)
        for selector in (0,1,4):
            span = deepcopy(original)
            span['data_ranges'][0]['field'] = selector
            span['bindings']['CROSSVERSION_DEBUG_FIELD'] = selector
            with self.assertRaises(ValueError):
                module_data_ranges(span)

    def test_values_extent_classification_bindings_and_fixups_are_required(self):
        for release,spans in self.registrations():
            models = {m.selector:m for m in data.debug_fields(release)}
            for original in spans:
                for change in ('body','size','origin','binding','classification','fixup'):
                    span = deepcopy(original)
                    body = models[span['bindings']['CROSSVERSION_DEBUG_FIELD']].body
                    if change == 'body':
                        body = b'X'+body[1:]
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
                        span['relocations'] = [[0,7,0,3,1]]
                    with self.subTest(change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_pure_model_does_not_need_originals_catalogs_or_sources(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('crossversion_debug_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name,root / name)
            script = "import sys; sys.path.insert(0,'.'); from crossversion_debug_data import *; assert [sum(len(f.body) for f in debug_fields(r)) for r in RELEASES]==[13,13,4]; print('independent debug declarations')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent debug declarations',result.stdout)


if __name__ == '__main__':
    unittest.main()
