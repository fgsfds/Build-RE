"""Original assembly pins, relocation descriptors, variants and exclusion guards."""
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
import timezone_scene_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class TimezoneSceneData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] in
                     ('timezone_runtime_data.s', 'cinema_scene_data.s', 'status_item_offsets.s')]
            self.assertEqual((len(spans), sum(s['size'] for s in spans)),
                             (4, 252 if release == 'exhumed-eu-retail' else 248))
            yield release, spans

    def test_all_twelve_spans_assemble_to_original_pins_and_descriptors(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                for span in spans:
                    row = span['data_ranges'][0]
                    model = data.fields(row['kind'], release, row.get('group'))
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(body, model.body)
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span, body)), len(body))

    def test_release_variants_and_unproved_tails_stay_distinct(self):
        for release, spans in self.registrations():
            timezone, before, after, status = spans
            eu = release == 'exhumed-eu-retail'
            self.assertEqual(timezone['bindings']['TZ_END_HOUR'], 1 if eu else 2)
            self.assertEqual(timezone['bindings']['TZ_HAS_FLAG'], int(eu))
            self.assertEqual([r[:4] for r in timezone['relocations']], [[146, 7, 0, 3], [150, 7, 0, 3]])
            self.assertEqual([r[-1] for r in timezone['relocations']], [13, 13] if 'modified' in release else [12, 12])
            self.assertEqual(before['offset'] + before['size'] + 2, after['offset'])
            self.assertEqual((before['size'], after['size'], status['size']), (38, 42, 14))
            for original in (timezone, before, after):
                span = deepcopy(original)
                span['size'] += 2
                span['data_ranges'][0]['size'] += 2
                with self.assertRaises(ValueError):
                    module_data_ranges(span)

    def test_modified_values_layout_selectors_and_classification_rejected(self):
        for release, spans in self.registrations():
            for original in spans:
                row = original['data_ranges'][0]
                model = data.fields(row['kind'], release, row.get('group'))
                for change in ('body', 'origin', 'bindings', 'classification', 'fixup', 'extra_field'):
                    span, body = deepcopy(original), model.body
                    if change == 'body':
                        body = bytes([body[0] ^ 1]) + body[1:]
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'bindings':
                        span['bindings']['CODE_ORG'] += 1
                    elif change == 'classification':
                        span['data_ranges'] = []
                    elif change == 'fixup':
                        span['relocations'] = span['relocations'][:-1] if span['relocations'] else [[0, 7, 0, 3, 1]]
                    else:
                        span['data_ranges'][0]['raw_bytes'] = []
                    with self.subTest(source=span['source'], release=release, change=change), self.assertRaises(ValueError):
                        module_data_ranges(span, body)

    def test_models_need_no_reference_or_ignored_work(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('timezone_scene_data.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            script = "import sys; sys.path.insert(0,'.'); from timezone_scene_data import *; assert all(len(fields('timezone_runtime_fields',r).body)==(158 if r=='exhumed-eu-retail' else 154) for r in RELEASES); print('independent calendar fields')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent calendar fields', result.stdout)


if __name__ == '__main__':
    unittest.main()
