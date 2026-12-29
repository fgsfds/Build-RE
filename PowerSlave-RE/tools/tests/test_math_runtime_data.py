"""Math field semantics, mixed alignment classification and original LE pages."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
from struct import unpack
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import math_runtime_data as data
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class MathRuntimeData(unittest.TestCase):
    def spans(self):
        manifest = json.loads((INPUTS/'source-spans.json').read_text())
        for release,registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] == 'watcom_math_runtime_data.s']
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),
                             (10,399) if release == 'exhumed-eu-retail' else (2,16))
            yield release,spans

    def test_all_14_original_spans_assemble_with_exact_classification_and_fixups(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.spans():
                for span,model in zip(spans,data.math_groups(release)):
                    body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                    self.assertEqual(body,model.body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(row['size'] for row in module_data_ranges(span,body)),len(body))

    def test_tokens_ieee_limits_named_pointer_tables_and_separate_alignment(self):
        for release in data.RELEASES:
            groups = data.math_groups(release)
            self.assertEqual(groups[0].body,b'inf\0nan\0')
            self.assertEqual(unpack('<d',groups[1].body),(-1.0,))
        groups = data.math_groups('exhumed-eu-retail')
        self.assertEqual(unpack('<d',groups[2].body),(1.0e-8,))
        self.assertEqual(unpack('<d',groups[3].body),(-1.0,))
        self.assertEqual(len(groups[4].body.split(b'\0'))-1,23)
        self.assertEqual(len(groups[5].relocations),23)
        self.assertEqual(len(groups[6].body),133)
        self.assertEqual(len(groups[6].body.split(b'\0'))-1,6)
        self.assertNotIn(data.MATH_ERROR_SEPARATOR.encode()+b'\0',groups[6].body)
        self.assertEqual(unpack('<I',groups[7].body[:4]),(0,))
        self.assertEqual([r[0] for r in groups[7].relocations],[4,8,12,16,20,24])
        self.assertEqual(groups[9].body,bytes((-groups[9].origin)%4))

    def test_no_source_group_can_escape_full_span_classification(self):
        for release,spans in self.spans():
            for original in spans:
                model = data.math_groups(release)[original['data_ranges'][0]['group']]
                for change in ('body','tail','origin','binding','missing','kind','group'):
                    span,body = deepcopy(original),model.body
                    if change == 'body': body = bytes([body[0]^1])+body[1:]
                    elif change == 'tail': span['size'] += 4
                    elif change == 'origin': span['offset'] += 4
                    elif change == 'binding': span['bindings']['CODE_ORG'] += 4
                    elif change == 'missing': span['data_ranges'] = []
                    elif change == 'kind': span['data_ranges'][0]['kind'] = 'zero_alignment'
                    else: span['data_ranges'][0]['group'] = 10
                    if change == 'kind' and model.selector == 9:
                        span['data_ranges'][0]['boundary'] = 16
                    with self.subTest(release=release,group=model.selector,change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_all_30_pointer_descriptors_and_physical_pages_are_exact(self):
        for release,spans in self.spans():
            for original in spans:
                model = data.math_groups(release)[original['data_ranges'][0]['group']]
                for index in range(len(original['relocations'])):
                    for field in range(6):
                        span = deepcopy(original)
                        span['relocations'][index][field] += 1
                        with self.subTest(group=model.selector,index=index,field=field),self.assertRaises(ValueError):
                            module_data_ranges(span,model.body)
                mapped = deepcopy(original)
                mapped['object_relative_offset'] = mapped['offset']
                mapped['offset'] += 2*4096
                for record in mapped['relocations']: record[5] += 2
                self.assertEqual(module_data_ranges(mapped,model.body),original['data_ranges'])
                if mapped['relocations']:
                    mapped['relocations'][0][5] -= 1
                    with self.assertRaises(ValueError): module_data_ranges(mapped,model.body)
                    short = deepcopy(original)
                    short['relocations'][0].pop()
                    with self.assertRaises(ValueError): module_data_ranges(short,model.body)

    def test_models_need_no_originals_library_catalog_or_source_file(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('math_runtime_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script = "import sys; sys.path.insert(0,'.'); from math_runtime_data import *; assert [sum(len(g.body) for g in math_groups(r)) for r in RELEASES]==[16,399,16]; print('independent math fields')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent math fields',result.stdout)


if __name__ == '__main__':
    unittest.main()
