"""Original object-array extents, dword slide count and release-specific fields."""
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
import object_initial_data as data
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class ObjectInitialData(unittest.TestCase):
    def spans(self):
        manifest = json.loads((INPUTS/'source-spans.json').read_text())
        for release,registration in manifest.items():
            span, = (s for s in object_source_spans(registration) if s['source'] == 'object_initial_data.s')
            yield release,span

    def test_all_three_original_spans_assemble_without_fixups(self):
        with TemporaryDirectory() as directory:
            for release,span in self.spans():
                body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                self.assertEqual(body,data.initial_fields(release))
                self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                verify_module_relocations(body,span)
                self.assertEqual(sum(row['size'] for row in module_data_ranges(span,body)),len(body))

    def test_three_versus_four_object_types_and_dos_count_width(self):
        for release in data.RELEASES:
            body = data.initial_fields(release)
            early = release == 'powerslave-1996-09-24-modified'
            count = 3 if early else 4
            self.assertEqual(len(body),22 if early else 30)
            self.assertEqual(unpack('<h',body[:2]),(-1,))
            self.assertEqual(unpack('<'+str(count)+'h',body[2:2+2*count]),(46,-1,72,-1)[:count])
            self.assertEqual(unpack('<'+str(count)+'h',body[2+2*count:2+4*count]),(141,152,98,97)[:count])
            self.assertEqual(unpack('<hi',body[-6:]),(-1,0))

    def test_unknown_tails_wrong_variants_and_missing_classification_are_rejected(self):
        for release,original in self.spans():
            for change in ('body','tail','origin','binding','variant','missing','fixup'):
                span,body = deepcopy(original),data.initial_fields(release)
                if change == 'body': body = bytes([body[0]^1])+body[1:]
                elif change == 'tail': span['size'] += 2
                elif change == 'origin': span['offset'] += 2
                elif change == 'binding': span['bindings']['CODE_ORG'] += 2
                elif change == 'variant': span['bindings']['OBJECT_EARLY'] ^= 1
                elif change == 'missing': span['data_ranges'] = []
                else: span['relocations'] = [[0,7,0,3,1]]
                with self.subTest(release=release,change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)

    def test_model_needs_no_original_source_or_catalog(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('object_initial_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script = "import sys; sys.path.insert(0,'.'); from object_initial_data import *; assert [len(initial_fields(r)) for r in RELEASES]==[30,30,22]; print('independent object fields')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent object fields',result.stdout)


if __name__ == '__main__':
    unittest.main()
