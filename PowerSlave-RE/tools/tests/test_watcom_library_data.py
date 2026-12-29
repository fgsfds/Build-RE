"""Historical errno/default semantics and exact runtime pointer descriptors."""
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
import watcom_library_data as data
from build_powerslave import INPUTS, assemble_spans, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class WatcomLibraryData(unittest.TestCase):
    def spans(self):
        manifest = json.loads((INPUTS/'source-spans.json').read_text())
        for release,registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] == 'watcom_library_fields.s']
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(9,80))
            yield release,spans

    def test_all_27_original_spans_assemble_with_exact_fixups(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.spans():
                results = assemble_spans(select_nasm(), Path(directory), spans)
                for (span, body), model in zip(results, data.library_groups(release), strict=True):
                    self.assertEqual(body,model.body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(row['size'] for row in module_data_ranges(span,body)),len(body))

    def test_historical_errno_sentinel_selectors_and_heap_defaults(self):
        for release in data.RELEASES:
            groups = data.library_groups(release)
            self.assertEqual(groups[2].body,b'\x01\x01\x01\x00')
            self.assertEqual(unpack('<IHH',groups[3].body),(0,0x20,0))
            self.assertEqual(unpack('<i',groups[5].body),(1,))
            self.assertEqual(unpack('<I',groups[6].body),(16,))
            errors = unpack('<20b',groups[8].body)
            self.assertEqual((errors[13],errors[15],errors[-1]),(-1,data.ERRNO['EXDEV'],-1))
            self.assertEqual(data.ERRNO['EXDEV'],8)

    def test_unproved_tails_changed_values_and_missing_classification_are_rejected(self):
        for release,spans in self.spans():
            for original in spans:
                model = data.library_groups(release)[original['data_ranges'][0]['group']]
                for change in ('body','tail','origin','binding','missing','group'):
                    span,body = deepcopy(original),model.body
                    if change == 'body': body = bytes([body[0]^1])+body[1:]
                    elif change == 'tail': span['size'] += 1
                    elif change == 'origin': span['offset'] += 4
                    elif change == 'binding': span['bindings']['CODE_ORG'] += 4
                    elif change == 'missing': span['data_ranges'] = []
                    else: span['data_ranges'][0]['group'] = 9
                    with self.subTest(release=release,change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_exit_aliases_and_all_six_descriptor_fields_survive_mapping(self):
        for release,spans in self.spans():
            span = spans[7]
            model = data.library_groups(release)[7]
            self.assertEqual(model.bindings['_null_exit_rtn_'],model.bindings['__null_int23_exit_'])
            self.assertEqual([r[0] for r in model.relocations],[0,4,8])
            for record in range(3):
                for field in range(6):
                    changed = deepcopy(span)
                    changed['relocations'][record][field] += 1
                    with self.subTest(release=release,record=record,field=field),self.assertRaises(ValueError):
                        module_data_ranges(changed,model.body)
            changed = deepcopy(span)
            changed['relocations'][0].pop()
            with self.assertRaises(ValueError): module_data_ranges(changed,model.body)
            mapped = deepcopy(span)
            mapped['object_relative_offset'] = mapped['offset']
            mapped['offset'] += 2*4096
            for r in mapped['relocations']: r[5] += 2
            self.assertEqual(module_data_ranges(mapped,model.body),span['data_ranges'])

    def test_models_need_no_original_library_catalog_or_source_file(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('watcom_library_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script = "import sys; sys.path.insert(0,'.'); from watcom_library_data import *; assert all(sum(len(g.body) for g in library_groups(r))==80 for r in RELEASES); print('independent library fields')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent library fields',result.stdout)


if __name__ == '__main__':
    unittest.main()
