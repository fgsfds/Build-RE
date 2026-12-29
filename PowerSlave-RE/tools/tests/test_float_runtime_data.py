"""Original state/layout, IEEE fields, exact callback fixups and physical mapping."""
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import shutil
from struct import unpack
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import float_runtime_data as data
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class FloatRuntimeData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release,registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] == 'watcom_float_runtime_data.s']
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(9,190) if release == 'exhumed-eu-retail' else (8,186))
            yield release,spans

    def model(self,release,span):
        return data.float_groups(release)[span['bindings']['WATCOM_FLOAT_GROUP']]

    def test_all_25_original_spans_assemble_with_exact_four_outgoing_records(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.registrations():
                self.assertEqual(sum(len(s['relocations']) for s in spans),4)
                for span in spans:
                    body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                    self.assertEqual(body,self.model(release,span).body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_save_area_control_and_binary64_values_have_declared_representations(self):
        self.assertEqual([name for name,_,_ in data.MY87_FIELDS][-3:],['fpstack','fptemp','precrtn'])
        self.assertEqual(len(data.saved_x87_area()),28+8*10+10+4)
        models = data.float_groups(data.RELEASES[0])
        self.assertEqual(unpack('<H',models[2].body),(0x127f,))
        positive_inf,negative_inf,positive_max,negative_max = unpack('<4d',models[4].body)
        self.assertTrue(math.isinf(positive_inf) and positive_inf > 0)
        self.assertTrue(math.isinf(negative_inf) and negative_inf < 0)
        self.assertTrue(math.isfinite(positive_max) and positive_max > 0)
        self.assertEqual(negative_max,-positive_max)
        self.assertEqual(unpack('<i',models[7].body),(17,))
        self.assertEqual(len(data.float_groups('exhumed-eu-retail')),9)

    def test_pointer_descriptor_pages_translate_with_physical_object_context(self):
        for release,spans in self.registrations():
            for original in (s for s in spans if s['relocations']):
                body = self.model(release,original).body
                span = deepcopy(original)
                span['object_relative_offset'] = span['offset']
                span['offset'] += 3*4096
                for record in span['relocations']:
                    record[5] += 3
                verify_module_relocations(body,span)
                for change in ('page','missing','flags','target'):
                    damaged = deepcopy(span)
                    if change == 'page':
                        damaged['relocations'][0][5] += 1
                    elif change == 'missing':
                        damaged['relocations'][0].pop()
                    elif change == 'flags':
                        damaged['relocations'][0][2] = 0
                    else:
                        damaged['relocations'][0][4] += 1
                    with self.subTest(change=change),self.assertRaises(ValueError):
                        module_data_ranges(damaged,body)

    def test_legacy_tail_values_bindings_and_data_classification_cannot_change(self):
        for release,spans in self.registrations():
            for original in spans:
                for change in ('body','tail','origin','binding','classification'):
                    span,body = deepcopy(original),self.model(release,original).body
                    if change == 'body':
                        body = bytes([body[0]^1])+body[1:]
                    elif change == 'tail':
                        span['size'] += 2
                        span['data_ranges'][0]['size'] += 2
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 1
                    else:
                        span['data_ranges'] = []
                    with self.subTest(change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_models_need_no_originals_sources_or_catalogs(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('float_runtime_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name,root / name)
            script = "import sys; sys.path.insert(0,'.'); from float_runtime_data import *; assert [sum(len(f.body) for f in float_groups(r)) for r in RELEASES]==[186,190,186]; print('independent typed floating runtime')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent typed floating runtime',result.stdout)


if __name__ == '__main__':
    unittest.main()
