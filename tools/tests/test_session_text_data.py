"""Private scalar boundaries, release-only formats and isolated generation."""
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
from session_text_data import fields,SOURCE_KINDS,RELEASES
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class SessionTextData(unittest.TestCase):
    def spans(self):
        totals=dict(zip(RELEASES,((15,97),(16,126),(28,545))))
        for release,registration in json.loads((INPUTS/'source-spans.json').read_text()).items():
            spans=[s for s in object_source_spans(registration) if s['source'] in SOURCE_KINDS]
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),totals[release])
            for span in spans:
                row=span['data_ranges'][0]
                yield release,span,fields(release,row['kind'])[row.get('field',row.get('group',0))]

    def test_all_59_original_spans_assemble_as_data_without_fixups(self):
        with TemporaryDirectory() as directory:
            cases = list(self.spans())
            results = assemble_spans(select_nasm(), Path(directory), (span for _, span, _ in cases))
            for (release, span, model), (_, body) in zip(cases, results, strict=True):
                self.assertEqual(body,model.body)
                self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                verify_module_relocations(body,span)
                self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_neighbor_bytes_wrong_fields_and_wrong_releases_are_rejected(self):
        for release,original,model in self.spans():
            for change in ('tail','body','origin','binding','kind','selector','boolean','missing','fixup','release'):
                span,body=deepcopy(original),model.body
                row=span['data_ranges'][0]
                key='group' if row['kind']=='anonymous_session_fields' else 'field'
                if change=='tail':
                    span['size']+=1
                    row['size']+=1
                elif change=='body': body=bytes([body[0]^1])+body[1:]
                elif change=='origin': span['offset']+=1
                elif change=='binding': span['bindings']['CODE_ORG']+=1
                elif change=='kind': row['kind']='zero_alignment'
                elif change=='selector': row[key]=99
                elif change=='boolean': row[key]=True
                elif change=='missing': span['data_ranges']=[]
                elif change=='fixup': span['relocations']=[[0,7,0,3,1]]
                else: row['release']='unknown'
                with self.subTest(release=release,source=span['source'],change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)
            mapped=deepcopy(original)
            mapped['object_relative_offset']=mapped['offset']
            mapped['offset']+=3*4096
            self.assertEqual(module_data_ranges(mapped,model.body),original['data_ranges'])
            mapped['offset']+=4
            with self.assertRaises(ValueError): module_data_ranges(mapped,model.body)
            if original['source']!='anonymous_session_fields.s':
                span=deepcopy(original)
                span['data_ranges'][0]['release']=RELEASES[0] if release==RELEASES[2] else RELEASES[2]
                with self.assertRaises(ValueError): module_data_ranges(span,model.body)

    def test_typed_scalar_roles_sparse_formats_and_exact_terminators(self):
        for release in RELEASES:
            state=fields(release,'anonymous_session_fields')
            self.assertEqual([len(f.body) for f in state.values()],[2,8,2,1])
            self.assertEqual(unpack('<4h',state[1].body),(0,0,0,10))
            eu=fields(release,'eu_cd_driver_text_fields')
            september=fields(release,'september_input_constant_fields')
            self.assertEqual(set(eu),{0} if release==RELEASES[1] else set())
            self.assertEqual(set(september),{0,1,2} if release==RELEASES[2] else set())
            if september:
                self.assertEqual([f.body.count(b'%d') for f in september.values()],[1,3,2])
            for f in [*eu.values(),*september.values()]:
                self.assertEqual(f.body[-1:],b'\0')
                self.assertNotIn(b'\0',f.body[:-1])

    def test_models_need_no_originals_catalogs_or_assembly(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('session_text_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script="import sys;sys.path.insert(0,'.');from session_text_data import *;assert [sum(len(f.body) for k in SOURCES for f in fields(r,k).values()) for r in RELEASES]==[97,126,545];print('independent session and text')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent session and text',result.stdout)


if __name__=='__main__': unittest.main()
