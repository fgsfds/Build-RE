"""Retained original declarations, complete table extents and independent models."""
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
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations
import retained_typed_data as data

class RetainedTypedData(unittest.TestCase):
    def spans(self):
        manifest=json.loads((INPUTS/'source-spans.json').read_text(encoding='utf-8'))
        for release in data.RELEASES:
            spans=[s for s in object_source_spans(manifest[release]) if s['source']==data.SOURCE]
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(38,174))
            models=data.fields(release)
            for span in spans:
                yield release,span,models[span['data_ranges'][0]['field']]

    def test_all_114_fields_assemble_to_original_hashes_without_fixups(self):
        with TemporaryDirectory() as directory:
            cases = list(self.spans())
            results = assemble_spans(select_nasm(), Path(directory), (span for _, span, _ in cases))
            for (release, span, model), (_, body) in zip(cases, results, strict=True):
                self.assertEqual(body,model.body)
                self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                self.assertEqual(module_data_ranges(span,body),span['data_ranges'])
                verify_module_relocations(body,span)

    def test_extra_neighbors_changed_values_and_invalid_placements_are_rejected(self):
        for release,original,model in self.spans():
            for change in ('tail','origin','binding','fixup','release','boolean','missing','body','object'):
                span=deepcopy(original);body=model.body
                if change=='tail':
                    span['size']+=2;span['data_ranges'][0]['size']+=2;body+=b'\0\0'
                elif change=='origin':span['offset']+=2
                elif change=='binding':span['bindings']['RETAINED_TYPED_FIELD']=38
                elif change=='fixup':span['relocations']=[[0,7,0,3,1,0]]
                elif change=='release':span['data_ranges'][0]['release']='unknown'
                elif change=='boolean':span['data_ranges'][0]['field']=True
                elif change=='missing':span['data_ranges']=[]
                elif change=='body':body=bytes([body[0]^1])+body[1:]
                else:span['object']=2
                with self.subTest(release=release,field=model.selector,change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)
            mapped=deepcopy(original);mapped['object_relative_offset']=mapped['offset'];mapped['offset']+=4096
            self.assertEqual(module_data_ranges(mapped,model.body),original['data_ranges'])
            mapped['offset']+=1
            with self.assertRaises(ValueError):module_data_ranges(mapped,model.body)

    def test_original_lookup_dimensions_and_scalar_widths(self):
        declaration={name:(fmt,values) for name,fmt,values in data.DECLARATIONS}
        self.assertEqual(declaration['_nModemPlayer'],('i',(-1,)))
        self.assertEqual(declaration['serial_com_port_1_io_base'],('h',(0x3f8,)))
        self.assertEqual(declaration['serial_com_port_3_io_base'],('h',(0x3e8,)))
        self.assertEqual(declaration['serial_com_port_2_io_base'],('h',(0x2f8,)))
        self.assertEqual(declaration['serial_com_port_4_io_base'],('h',(0x2e8,)))
        self.assertEqual(declaration['_lifepages'],('h',(4,)))
        self.assertEqual(declaration['_gundelay'],('h',(6,)))
        self.assertEqual(declaration['_guntimer'],('h',(90,)))
        lookup={name:declaration[name][1] for name in ('_ItemLookup','_ItemPopin','_ItemPopout','_DropLookup')}
        self.assertTrue(all(len(v)==8 for v in lookup.values()))
        selected=declaration['_Select'][1]
        self.assertEqual(len(selected),7*3)
        self.assertEqual(selected,tuple(v for i in range(7) for v in (lookup['_ItemPopin'][i],lookup['_ItemLookup'][i],lookup['_ItemPopout'][i])))

    def test_independent_models_need_no_originals_catalogs_or_source(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            for name in ('retained_typed_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script="import sys;sys.path.insert(0,'.');import retained_typed_data as d;assert [sum(len(f.body) for f in d.fields(r).values()) for r in d.RELEASES]==[174]*3;print('independent retained declarations')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent retained declarations',result.stdout)

if __name__=='__main__':unittest.main()
