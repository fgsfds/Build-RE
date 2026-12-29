"""Original pins, field boundaries and isolated Miles text generation."""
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
from miles_debug_data import fields,RELEASES
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class MilesDebugData(unittest.TestCase):
    def spans(self):
        manifest=json.loads((INPUTS/'source-spans.json').read_text())
        for release,registration in manifest.items():
            spans=[s for s in object_source_spans(registration) if s['source']=='miles_debug_text.s']
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(3,11))
            for span in spans:
                yield release,span,fields(release)[span['data_ranges'][0]['field']]

    def test_all_nine_original_fields_assemble_with_exact_hashes(self):
        with TemporaryDirectory() as directory:
            for release,span,model in self.spans():
                body=assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                self.assertEqual(body,model.body)
                self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                self.assertEqual(body.index(0),len(body)-1)
                verify_module_relocations(body,span)
                self.assertEqual(module_data_ranges(span,body),span['data_ranges'])

    def test_invalid_fields_byte_changes_tails_and_fixups_are_rejected(self):
        for release,original,model in self.spans():
            for change in ('body','origin','selector','boolean','binding_boolean','tail','kind','missing','fixup','release'):
                span=deepcopy(original);body=model.body;row=span['data_ranges'][0]
                if change=='body':body=bytes([body[0]^1])+body[1:]
                elif change=='origin':span['offset']+=1
                elif change=='selector':row['field']=3
                elif change=='boolean':row['field']=True
                elif change=='binding_boolean':span['bindings']['MILES_DEBUG_TEXT_FIELD']=bool(row['field'])
                elif change=='tail':span['size']+=1;row['size']+=1
                elif change=='kind':row['kind']='zero_alignment'
                elif change=='missing':span['data_ranges']=[]
                elif change=='fixup':span['relocations']=[[0,7,0,3,1]]
                else:row['release']=RELEASES[(RELEASES.index(release)+1)%len(RELEASES)]
                with self.subTest(release=release,origin=model.origin,change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)
            mapped=deepcopy(original);mapped['object_relative_offset']=mapped['offset'];mapped['offset']+=4096
            self.assertEqual(module_data_ranges(mapped,model.body),original['data_ranges'])
            mapped['offset']+=1
            with self.assertRaises(ValueError):module_data_ranges(mapped,model.body)

    def test_models_generate_without_originals_catalogs_or_assembly(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('miles_debug_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script="import sys;sys.path.insert(0,'.');from miles_debug_data import *;assert [sum(len(f.body) for f in fields(r).values()) for r in RELEASES]==[11]*3;print('independent Miles text')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent Miles text',result.stdout)


if __name__=='__main__':unittest.main()
