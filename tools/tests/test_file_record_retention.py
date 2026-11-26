"""Original assembly pins, strict model validation and isolated generation."""
from pathlib import Path
from copy import deepcopy
import json,shutil,subprocess,sys,tempfile,unittest
from hashlib import sha256
root=Path(__file__).resolve().parents[2];folder=root/'src'
sys.path[:0]=[str(folder),str(root/'tools')]
import file_record_retention as m
from build_powerslave import assemble,select_nasm
from source_modules import module_data_ranges,verify_module_relocations
from object_sources import object_source_spans

class GroupedRetention(unittest.TestCase):
    def span(self,v,p):
        row=m.selected(v,p)
        return dict(source=m.SOURCE,object=3,offset=row.offset,size=len(row.body),relocations=[],
            bindings=dict(CODE_ORG=row.offset,TEXT_VARIANT=v,FILE_RETENTION_PART=p),
            data_ranges=[dict(offset=0,size=len(row.body),kind=m.KIND)])

    def test_all_original_groups_through_registered_build_hooks(self):
        manifest=json.loads((root/'tools/inputs/source-spans.json').read_text())
        with tempfile.TemporaryDirectory() as directory:
            scratch=Path(directory);nasm=select_nasm()
            for v,release in enumerate(m.RELEASES):
                spans=[s for s in object_source_spans(manifest[release]) if s['source']==m.SOURCE]
                self.assertEqual((len(spans),sum(s['size'] for s in spans)),(4,9))
                for part,span in enumerate(spans):
                    expected=m.selected(v,part)
                    body=assemble(nasm,scratch,m.SOURCE,**span['bindings'])
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    self.assertEqual((span['offset'],body),(expected.offset,expected.body))
                    self.assertEqual(module_data_ranges(span,body),span['data_ranges'])
                    verify_module_relocations(body,span)
                _,derived,unknown,_=m.derived_bytes(release)
                self.assertTrue(set(derived).isdisjoint(unknown))

    def test_rejects_invalid_layout_contexts(self):
        for v,r in enumerate(m.RELEASES):
            for p,g in enumerate(m.groups(r)):
                for change in ('body','offset','size','kind','fixup','extra','part','physical'):
                    span=self.span(v,p);body=g.body
                    if change=='body':body=bytes([body[0]^1])+body[1:]
                    elif change=='offset':span['offset']+=1
                    elif change=='size':span['size']+=1
                    elif change=='kind':span['data_ranges'][0]['kind']='opaque'
                    elif change=='fixup':span['relocations']=[[0,7,0,3,0]]
                    elif change=='extra':span['bindings']['EXTRA']=1
                    elif change=='part':span['bindings']['FILE_RETENTION_PART']=-1
                    else:span['object_relative_offset']=g.offset;span['offset']+=1
                    with self.subTest(v=v,p=p,change=change),self.assertRaises(ValueError):m.verify_span(span,body)

    def test_delimiter_contents_are_not_inputs_and_capacity_is_strict(self):
        from dataclasses import replace
        for release in m.RELEASES:
            _,fields=m.semantic_fields(release);expected=m.simulate(fields)
            self.assertEqual(expected[0][0],(0,187))  # Independently modeled byte-capacity boundary.
            for value in (b'\0'*2,b'\xff'*2,b'ZZ',b'12'):
                changed=tuple(replace(f,body=value) if f.kind=='separator' else f for f in fields)
                self.assertEqual(m.simulate(changed),expected)
        unsafe=(m.Field(0,b'A'*172+b'\0','asciiz'),m.Field(176,b'\\\0','separator'),m.Field(180,b'B\0','asciiz'))
        with self.assertRaises(ValueError):m.simulate(unsafe)
        for fields in ((m.Field(0,b'ABC','separator'),m.Field(4,b'B\0','asciiz')),
                       (m.Field(0,b'\\\0','separator'),m.Field(5,b'B\0','asciiz')),
                       (m.Field(0,b'abc','asciiz'),)):
            with self.assertRaises(ValueError):m.simulate(fields)

    def test_isolated_generation_no_sdk_or_work_reports(self):
        with tempfile.TemporaryDirectory() as directory:
            dest=Path(directory);(dest/'inputs').mkdir()
            shutil.copyfile(root/'tools/file_record_retention.py',dest/'file_record_retention.py')
            for name in ('plain_text_data.py','miles_protocol_data.py','remaining_literal_data.py','pointer_bank_data.py','file_input_data.py','xmidi_record_retention.py'):
                shutil.copyfile(root/'tools'/name,dest/name)
            for name in ('plain-text.json','remaining-literals.json'):
                shutil.copyfile(root/'tools/inputs'/name,dest/'inputs'/name)
            script="import sys;sys.path.insert(0,'.');import file_record_retention as m;assert all(sum(len(g.body)for g in m.groups(r))==9 for r in m.RELEASES);print('isolated9')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=dest,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr);self.assertIn('isolated9',result.stdout)

if __name__=='__main__':unittest.main(verbosity=2)
