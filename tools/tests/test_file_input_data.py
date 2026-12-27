"""Original field pins, excluded neighbors and independent file/input models."""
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
from build_powerslave import INPUTS, assemble_spans, select_nasm
from file_input_data import fields,GROUPS,RELEASES
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class FileInputData(unittest.TestCase):
    def spans(self):
        for release,registration in json.loads((INPUTS/'source-spans.json').read_text()).items():
            spans=[s for s in object_source_spans(registration) if s['source'] in
                   ('file_util_fields.s','input_state_fields.s')]
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(15,292))
            for span in spans:
                row=span['data_ranges'][0]
                yield release,span,fields(release,row['kind'])[row['field']]

    def test_all_45_original_spans_assemble_and_are_data_only(self):
        with TemporaryDirectory() as directory:
            cases = list(self.spans())
            results = assemble_spans(select_nasm(), Path(directory), (span for _, span, _ in cases))
            for (release, span, model), (_, body) in zip(cases, results, strict=True):
                with self.subTest(release=release,field=model.label):
                    self.assertEqual(body,model.body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_unproved_neighbors_wrong_selectors_and_fixups_are_rejected(self):
        for release,original,model in self.spans():
            for change in ('tail','body','origin','binding','kind','selector','boolean','missing','fixup'):
                span,body=deepcopy(original),model.body
                if change=='tail':
                    span['size']+=1
                    span['data_ranges'][0]['size']+=1
                elif change=='body': body=bytes([body[0]^1])+body[1:]
                elif change=='origin': span['offset']+=1
                elif change=='binding': span['bindings']['CODE_ORG']+=1
                elif change=='kind': span['data_ranges'][0]['kind']='zero_alignment'
                elif change=='selector': span['data_ranges'][0]['field']=99
                elif change=='boolean': span['data_ranges'][0]['field']=True
                elif change=='missing': span['data_ranges']=[]
                else: span['relocations']=[[0,7,0,3,1]]
                with self.subTest(release=release,field=model.label,change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)
            mapped=deepcopy(original)
            mapped['object_relative_offset']=mapped['offset']
            mapped['offset']+=2*4096
            self.assertEqual(module_data_ranges(mapped,model.body),original['data_ranges'])
            mapped['offset']+=1
            with self.assertRaises(ValueError): module_data_ranges(mapped,model.body)

    def test_semantic_widths_terminators_and_excluded_named_neighbors(self):
        for release in RELEASES:
            file=fields(release,'file_util_fields')
            self.assertEqual(file[3].body,b'\\\0')
            self.assertEqual(file[7].body,b'\0'*4)
            for f in file[:7]:
                self.assertEqual(f.body[-1:],b'\0')
                self.assertNotIn(b'\0',f.body[:-1])
            state=fields(release,'input_state_fields')
            self.assertEqual([len(f.body) for f in state],[4,4,4,4,4,2,4])
            self.assertEqual(state[2].origin-state[1].origin,8)
            self.assertEqual(state[6].origin-state[5].origin,4)
            self.assertNotIn('_nModemPlayer',[f.label for f in state])
            self.assertNotIn('_bSyncNet',[f.label for f in state])

    def test_models_need_no_originals_catalogs_or_assembly(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('file_input_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script="import sys;sys.path.insert(0,'.');from file_input_data import *;assert all(sum(len(f.body) for k in GROUPS for f in fields(r,k))==292 for r in RELEASES);print('independent file/input fields')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent file/input fields',result.stdout)


if __name__=='__main__': unittest.main()
