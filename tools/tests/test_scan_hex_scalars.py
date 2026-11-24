"""Exact runtime fields, biased-base coefficients, alignment and LE guards."""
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
import scan_stack_data as scan
import final_scalar_data as scalars
import hmi_hex_data as hexdata
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations

SOURCES=('watcom_scan_stack_data.s','watcom_final_scalars.s','hmi_hex_data.s')


class RuntimeFields(unittest.TestCase):
    def spans(self):
        for release,registration in json.loads((INPUTS/'source-spans.json').read_text()).items():
            rows=[s for s in object_source_spans(registration) if s['source'] in SOURCES]
            self.assertEqual((len(rows),sum(s['size'] for s in rows)),(10,78))
            yield release,rows

    def model(self,release,span):
        selector=span['data_ranges'][0].get('group')
        if span['source']==SOURCES[0]: return scan.scan_groups(release)[selector]
        if span['source']==SOURCES[1]: return scalars.scalar_groups(release)[selector]
        return hexdata.hex_fields(release)

    def test_all_30_original_spans_assemble_and_classify_completely(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.spans():
                for span in spans:
                    body=assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                    self.assertEqual(body,self.model(release,span).body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_masks_defaults_and_biased_coefficient_layout(self):
        for release in scan.RELEASES:
            masks=scan.scan_groups(release)
            self.assertEqual(masks[0].body,bytes(1<<bit for bit in range(8)))
            self.assertEqual(masks[1].body,masks[0].body)
            self.assertNotEqual(masks[0].origin,masks[1].origin)
            self.assertEqual(masks[2].body,bytes(2))
            fields=scalars.scalar_groups(release)
            self.assertEqual([len(g.stored) for g in fields],[2,4,4,4,1,4])
            self.assertEqual([len(g.alignment) for g in fields],[2,0,0,0,3,0])
            self.assertEqual(unpack('<I',fields[2].stored),(1,))
            self.assertEqual(unpack('<I',fields[5].stored),(scalars.TERMINATE[release],))
            for g in (fields[0],fields[4]):
                self.assertEqual(len(g.alignment),(-(g.origin+len(g.stored)))%4)
            hexfields=hexdata.hex_fields(release)
            self.assertEqual(unpack('<I',hexfields.body[:4]),(hexfields.digit_target,))
            for remaining in range(1,9):
                self.assertEqual(unpack('<I',hexfields.body[4*remaining:4*remaining+4]),(16**(remaining-1),))

    def test_values_tails_bindings_and_classification_are_pinned(self):
        for release,spans in self.spans():
            for original in spans:
                for change in ('body','extent','origin','binding','missing','alignment'):
                    span,body=deepcopy(original),self.model(release,original).body
                    if change=='body': body=bytes([body[0]^1])+body[1:]
                    elif change=='extent': span['size']+=1
                    elif change=='origin': span['offset']+=4
                    elif change=='binding': span['bindings']['CODE_ORG']+=4
                    elif change=='missing': span['data_ranges']=[]
                    elif len(span['data_ranges'])>1: span['data_ranges'].pop()
                    else: span['data_ranges'][0]['size']-=1
                    with self.subTest(source=span['source'],change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_all_six_descriptor_fields_and_physical_pages_are_exact(self):
        for release,spans in self.spans():
            for original in spans:
                body=self.model(release,original).body
                for index in range(len(original['relocations'])):
                    for field in range(6):
                        changed=deepcopy(original)
                        changed['relocations'][index][field]+=1
                        with self.subTest(source=original['source'],field=field),self.assertRaises(ValueError):
                            module_data_ranges(changed,body)
                    changed=deepcopy(original)
                    changed['relocations'][index].pop()
                    with self.assertRaises(ValueError): module_data_ranges(changed,body)
                mapped=deepcopy(original)
                mapped['object_relative_offset']=mapped['offset']
                mapped['offset']+=2*4096
                for record in mapped['relocations']: record[5]+=2
                self.assertEqual(module_data_ranges(mapped,body),original['data_ranges'])
                if mapped['relocations']:
                    mapped['relocations'][0][5]-=1
                    with self.assertRaises(ValueError): module_data_ranges(mapped,body)

    def test_models_need_no_original_library_catalog_or_source(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('scan_stack_data.py','final_scalar_data.py','hmi_hex_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script="import sys;sys.path.insert(0,'.');from scan_stack_data import *;from final_scalar_data import scalar_groups;from hmi_hex_data import hex_fields;assert all(sum(len(g.body) for g in scan_groups(r))+sum(len(g.body) for g in scalar_groups(r))+len(hex_fields(r).body)==78 for r in RELEASES);print('independent runtime fields')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent runtime fields',result.stdout)


if __name__=='__main__': unittest.main()
