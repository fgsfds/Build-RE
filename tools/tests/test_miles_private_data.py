"""Complete Miles fields, fixed-width tags, duplicate copies and retail statics."""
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
import miles_protocol_data as miles
import object_private_state as private
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class MilesPrivateData(unittest.TestCase):
    def spans(self):
        for release,registration in json.loads((INPUTS/'source-spans.json').read_text()).items():
            spans=[s for s in object_source_spans(registration) if s['source'] in
                   ('miles_protocol_text.s','object_private_state.s')]
            early=release=='powerslave-1996-09-24-modified'
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(25,619) if early else (26,625))
            yield release,spans

    def body(self,release,span):
        if span['source']=='object_private_state.s': return private.initial_state()
        return miles.protocol_fields(release)[span['data_ranges'][0]['field']].body

    def test_all_77_original_spans_assemble_with_complete_data_classification(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.spans():
                for span in spans:
                    body=assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                    self.assertEqual(body,self.body(release,span))
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_field_roles_widths_terminators_and_separate_format_copies(self):
        for release in miles.RELEASES:
            fields=miles.protocol_fields(release)
            self.assertEqual(len({f.origin for f in fields}),25)
            sizes={role:sum(len(f.body) for f in fields if f.role==role) for role in ('tag','ini','copy','format')}
            self.assertEqual(sizes,dict(tag=16,ini=16,copy=485,format=102))
            for f in fields:
                if f.role=='tag':
                    self.assertEqual(len(f.body),4)
                    self.assertNotIn(b'\0',f.body)
                else:
                    self.assertEqual(f.body[-1:],b'\0')
                    self.assertNotIn(b'\0',f.body[:-1])
            self.assertEqual(fields[9].body,b'CAT ')
            self.assertEqual(fields[23].body,fields[24].body)
            self.assertNotEqual(fields[23].origin,fields[24].origin)
            self.assertEqual(fields[23].body.count(b'%u'),2)
        self.assertEqual(unpack('<hi',private.initial_state()),(0,0))

    def test_unproved_tails_changed_fields_bindings_and_fixups_are_rejected(self):
        for release,spans in self.spans():
            for original in spans:
                for change in ('body','tail','origin','binding','missing','fixup'):
                    span,body=deepcopy(original),self.body(release,original)
                    if change=='body': body=bytes([body[0]^1])+body[1:]
                    elif change=='tail':
                        span['size']+=1
                        span['data_ranges'][0]['size']+=1
                    elif change=='origin': span['offset']+=1
                    elif change=='binding': span['bindings']['CODE_ORG']+=1
                    elif change=='missing': span['data_ranges']=[]
                    else: span['relocations']=[[0,7,0,3,1]]
                    with self.subTest(release=release,source=span['source'],change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_selector_variants_and_physical_mapping(self):
        for release,spans in self.spans():
            for original in spans:
                body=self.body(release,original)
                mapped=deepcopy(original)
                mapped['object_relative_offset']=mapped['offset']
                mapped['offset']+=2*4096
                self.assertEqual(module_data_ranges(mapped,body),original['data_ranges'])
                if original['source']=='miles_protocol_text.s':
                    for bad in (True,25,-1):
                        span=deepcopy(original)
                        span['data_ranges'][0]['field']=bad
                        with self.assertRaises(ValueError): module_data_ranges(span,body)
                else:
                    span=deepcopy(original)
                    span['data_ranges'][0]['release']='powerslave-1996-09-24-modified'
                    with self.assertRaises(ValueError): module_data_ranges(span,body)

    def test_models_need_no_originals_catalogs_or_source_files(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('miles_protocol_data.py','object_private_state.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script="import sys;sys.path.insert(0,'.');from miles_protocol_data import *;from object_private_state import initial_state;assert all(sum(len(f.body) for f in protocol_fields(r))==619 for r in RELEASES);assert len(initial_state())==6;print('independent protocol and private fields')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent protocol and private fields',result.stdout)


if __name__=='__main__': unittest.main()
