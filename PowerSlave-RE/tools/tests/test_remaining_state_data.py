"""Original data pins, symbolic pointers, sparse releases and independent models."""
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
from build_powerslave import INPUTS, assemble_spans, select_nasm
from remaining_state_data import fields,SOURCE_KINDS,RELEASES,DECLARATIONS
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class RemainingStateData(unittest.TestCase):
    def spans(self):
        for release,registration in json.loads((INPUTS/'source-spans.json').read_text()).items():
            spans=[s for s in object_source_spans(registration) if s['source'] in SOURCE_KINDS]
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),
                             (137,424) if release==RELEASES[2] else (141,434))
            for span in spans:
                row=span['data_ranges'][0]
                yield release,span,fields(release,row['kind'])[row.get('field',0)]

    def test_all_419_original_spans_assemble_with_exact_data_fixups(self):
        with TemporaryDirectory() as directory:
            cases = list(self.spans())
            results = assemble_spans(select_nasm(), Path(directory), (span for _, span, _ in cases))
            for (release, span, model), (_, body) in zip(cases, results, strict=True):
                with self.subTest(release=release,source=span['source'],origin=model.origin):
                    self.assertEqual(body,model.body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_extent_bindings_membership_and_relocations_cannot_be_changed(self):
        for release,original,model in self.spans():
            for change in ('tail','body','origin','binding','kind','selector','boolean','missing','fixup','release'):
                span,body=deepcopy(original),model.body
                if change=='tail':
                    span['size']+=1
                    span['data_ranges'][0]['size']+=1
                elif change=='body': body=bytes([body[0]^1])+body[1:]
                elif change=='origin': span['offset']+=1
                elif change=='binding': span['bindings']['CODE_ORG']+=1
                elif change=='kind': span['data_ranges'][0]['kind']='zero_alignment'
                elif change=='selector': span['data_ranges'][0]['field']=999
                elif change=='boolean': span['data_ranges'][0]['field']=True
                elif change=='missing': span['data_ranges']=[]
                elif change=='fixup': span['relocations']=[[0,7,0,3,1]]
                else: span['data_ranges'][0]['release']='unknown'
                with self.subTest(release=release,source=span['source'],change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)
            mapped=deepcopy(original)
            mapped['object_relative_offset']=mapped['offset']
            mapped['offset']+=2*4096
            mapped['relocations']=[r[:5]+[r[5]+2] for r in mapped['relocations']]
            self.assertEqual(module_data_ranges(mapped,model.body),original['data_ranges'])
            mapped['offset']+=4
            with self.assertRaises(ValueError): module_data_ranges(mapped,model.body)

    def test_sparse_release_fields_structured_blocks_and_pointer_targets(self):
        absent={'config.c::_lMouseSens','map.c::_bShowTowers','ruins.c::_nEnergyTowers','ruins.c::_nGamma'}
        declarations=DECLARATIONS['named_scalar_default_fields']
        missing={i for i,(name,fmt,value) in enumerate(declarations) if name in absent}
        self.assertEqual(len(missing),4)
        early=fields(RELEASES[2],'named_scalar_default_fields')
        self.assertEqual(set(early),set(range(119))-missing)
        for release in RELEASES:
            paul=fields(release,'paul_private_fields')[0]
            self.assertEqual(unpack('<hBIIhhI6h',paul.body),
                             (-1,0,0x41c6167e,31,0,4092,0,0x31,0x26,0x32,0x2f,0x10,0))
            self.assertEqual(fields(release,'paul_save_name_cursor')[0].body,b'.\0')
            self.assertEqual(unpack('<8I',fields(release,'ailssa_mixer_state_fields')[0].body),(0,)*8)
            pointers=fields(release,'dll_version_pointer_fields')
            self.assertEqual([f.relocations[0][3] for f in pointers.values()],[1,1,3])
            self.assertEqual([f.relocations[0][2] for f in pointers.values()],[16,16,0])
            for f in pointers.values():
                self.assertEqual(unpack('<I',f.body)[0],f.relocations[0][4])
            stamp=fields(release,'version_build_stamp_text')[0].body
            self.assertEqual(len(stamp),21)
            self.assertEqual(stamp[-1:],b'\0')
            self.assertNotIn(b'\0',stamp[:-1])

    def test_models_need_no_originals_catalogs_or_assembly_files(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('remaining_state_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script="import sys;sys.path.insert(0,'.');from remaining_state_data import *;assert [sum(len(f.body) for k in SOURCES for f in fields(r,k).values()) for r in RELEASES]==[434,434,424];print('independent remaining state')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent remaining state',result.stdout)


if __name__=='__main__': unittest.main()
