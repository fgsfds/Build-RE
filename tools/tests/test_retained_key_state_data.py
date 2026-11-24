"""Retained word declarations, original span pins and strict extent guards."""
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
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations
import retained_key_state_data as data

class RetainedKeyState(unittest.TestCase):
    def spans(self):
        manifest=json.loads((INPUTS/'source-spans.json').read_text(encoding='utf-8'))
        for release in data.RELEASES:
            spans=[s for s in object_source_spans(manifest[release]) if s['source']==data.SOURCE]
            self.assertEqual(len(spans),1)
            yield release,spans[0]

    def test_all_three_retained_blocks_match_original_assembly_pins(self):
        with TemporaryDirectory() as directory:
            for release,span in self.spans():
                body=assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                self.assertEqual(body,data.body())
                self.assertEqual((len(body),sha256(body).hexdigest()),(24,span['sha256']))
                self.assertEqual(module_data_ranges(span,body),span['data_ranges'])
                verify_module_relocations(body,span)

    def test_unproved_neighbors_and_invalid_bindings_are_rejected(self):
        for release,original in self.spans():
            for change in ('tail','origin','binding','fixup','release','selector','missing','body','object'):
                span=deepcopy(original);body=data.body()
                if change=='tail':
                    span['size']+=2;span['data_ranges'][0]['size']+=2;body+=b'\0\0'
                elif change=='origin':span['offset']+=2
                elif change=='binding':span['bindings']['CODE_ORG']+=2
                elif change=='fixup':span['relocations']=[[0,7,0,3,1,0]]
                elif change=='release':span['data_ranges'][0]['release']='unknown'
                elif change=='selector':span['data_ranges'][0]['field']=0
                elif change=='missing':span['data_ranges']=[]
                elif change=='body':body=b'\1'+body[1:]
                else:span['object']=2
                with self.subTest(release=release,change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)
            mapped=deepcopy(original)
            mapped['object_relative_offset']=mapped['offset'];mapped['offset']+=4096
            self.assertEqual(module_data_ranges(mapped,data.body()),original['data_ranges'])
            mapped['offset']+=1
            with self.assertRaises(ValueError):module_data_ranges(mapped,data.body())

    def test_word_model_runs_without_originals_catalogs_or_assembly(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('retained_key_state_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script="import sys;sys.path.insert(0,'.');import retained_key_state_data as d;assert len(d.FIELDS)==12;assert len(d.body())==24;assert all(v==0 for n,v in d.FIELDS);print('independent key words')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent key words',result.stdout)

if __name__=='__main__':unittest.main()
