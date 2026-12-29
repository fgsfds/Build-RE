"""Original scalar pins, sparse release availability and exact field extents."""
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
from engine_network_data import fields,SOURCES,RELEASES
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class EngineNetworkData(unittest.TestCase):
    def spans(self):
        for release,registration in json.loads((INPUTS/'source-spans.json').read_text()).items():
            sources={source for source,_ in SOURCES.values()}
            spans=[s for s in object_source_spans(registration) if s['source'] in sources]
            early=release==RELEASES[2]
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(30,81) if early else (35,91))
            for span in spans:
                row=span['data_ranges'][0]
                yield release,span,fields(release,row['kind'])[row['field']]

    def test_all_100_original_spans_assemble_and_are_data_only(self):
        with TemporaryDirectory() as directory:
            cases = list(self.spans())
            results = assemble_spans(select_nasm(), Path(directory), (span for _, span, _ in cases))
            for (release, span, model), (_, body) in zip(cases, results, strict=True):
                with self.subTest(release=release,field=model.label):
                    self.assertEqual(body,model.body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_changed_fields_neighbor_extents_and_invalid_mapping_are_rejected(self):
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

    def test_retail_only_fields_and_typed_sentinels(self):
        for release in RELEASES:
            network=fields(release,'network_scalar_fields')
            early=release==RELEASES[2]
            expected={0,1,2,6,8,9,11,12,14} if early else set(range(15))
            self.assertEqual(set(network),expected)
            self.assertEqual(network[1].body,b'\2\0')
            self.assertEqual(network[14].body,b'\xff'*4)
            self.assertEqual(network[8].body,b'\xff'*2)
            self.assertEqual(set(fields(release,'serial_net_counter_fields')),{0,1} if early else {0})
            locks=fields(release,'engine_cache_lock_fields')
            self.assertEqual((locks[0].body,locks[1].body),(b'\0',b'\1'))
            engine=fields(release,'engine_scalar_fields')
            self.assertEqual((engine[7].body,engine[15].body),(b'\xff'*4,)*2)
        for release,original,model in self.spans():
            row=original['data_ranges'][0]
            if release==RELEASES[2] and row['kind']=='network_scalar_fields':
                for unavailable in (3,4,5,7,10,13):
                    span=deepcopy(original)
                    span['data_ranges'][0]['field']=unavailable
                    with self.assertRaises(ValueError): module_data_ranges(span,model.body)
            if release!=RELEASES[2] and row['kind']=='serial_net_counter_fields':
                span=deepcopy(original)
                span['data_ranges'][0]['field']=1
                with self.assertRaises(ValueError): module_data_ranges(span,model.body)

    def test_models_need_no_originals_catalogs_or_assembly(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('engine_network_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script="import sys;sys.path.insert(0,'.');from engine_network_data import *;assert [sum(len(f.body) for k in SOURCES for f in fields(r,k).values()) for r in RELEASES]==[91,91,81];print('independent engine/network fields')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent engine/network fields',result.stdout)


if __name__=='__main__': unittest.main()
