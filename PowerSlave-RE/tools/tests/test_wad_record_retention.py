"""Original assembly pins, strict model validation and isolated generation."""
from pathlib import Path
from copy import deepcopy
import json,shutil,subprocess,sys,tempfile,unittest
from hashlib import sha256
root=Path(__file__).resolve().parents[2];folder=root/'src'
sys.path[:0]=[str(folder),str(root/'tools')]
import wad_record_retention as m
from build_powerslave import assemble,select_nasm
from source_modules import module_data_ranges,verify_module_relocations
from object_sources import object_source_spans

class GroupedRetention(unittest.TestCase):
    def span(self,v,p):
        row=m.selected(v,p)
        return dict(source=m.SOURCE,object=3,offset=row.offset,size=len(row.body),relocations=[],
            bindings=dict(CODE_ORG=row.offset,TEXT_VARIANT=v,WAD_RETENTION_PART=p),
            data_ranges=[dict(offset=0,size=len(row.body),kind=row.kind,**({'boundary':4} if row.kind==m.ALIGNMENT_KIND else {}))])

    def test_all_original_groups_through_registered_build_hooks(self):
        manifest=json.loads((root/'tools/inputs/source-spans.json').read_text())
        with tempfile.TemporaryDirectory() as directory:
            scratch=Path(directory);nasm=select_nasm()
            for v,release in enumerate(m.RELEASES):
                spans=[s for s in object_source_spans(manifest[release]) if s['source']==m.SOURCE]
                self.assertEqual((len(spans),sum(s['size'] for s in spans)),(13,23))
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
                    elif change=='part':span['bindings']['WAD_RETENTION_PART']=-1
                    else:span['object_relative_offset']=g.offset;span['offset']+=1
                    with self.subTest(v=v,p=p,change=change),self.assertRaises(ValueError):m.verify_span(span,body)

    def test_archived_schedules_and_incomplete_streams(self):
        # Metadata from pinned keyboard/zone archives; values are not output tails.
        from keyboard_names import restored_names
        from sdk_record_retention import derived_bytes,RECORDS
        release=m.RELEASES[0];names=restored_names(release);base=min(f.offset for f in names.fields)
        self.assertEqual(m.record_schedule([(f.offset-base,f.body) for f in names.fields]),((0,170),(172,346),(348,521),(524,594)))
        base,_,_=derived_bytes(release,'zone.c');fields=[]
        from plain_text_data import restored_blocks
        from diagnostics_state_data import diagnostics
        for block in restored_blocks(release):
            at=block.offset
            for _,text in block.strings:
                body=text.encode('ascii')+b'\0'
                if base<=at<at+len(body)<=base+1207:fields.append((at-base,body))
                at+=len(body)
        fields += [(f.origin-base,f.body) for f in diagnostics(release) if base<=f.origin<f.origin+len(f.body)<=base+1207]
        self.assertEqual(m.record_schedule(sorted(fields)),RECORDS['zone.c'])
        for fields in (((0,b'a\0'),(8,b'b\0')),((0,b'a\0'),(3,b'b\0')),((0,b'abc'),),((0,b'a\0b\0'),)):
            with self.assertRaises(ValueError):m.record_schedule(fields)

    def test_isolated_generation_no_sdk_or_work_reports(self):
        with tempfile.TemporaryDirectory() as directory:
            dest=Path(directory);(dest/'inputs').mkdir()
            shutil.copyfile(root/'tools/wad_record_retention.py',dest/'wad_record_retention.py')
            for name in ('plain_text_data.py','diagnostics_state_data.py','pointer_bank_data.py','remaining_literal_data.py','script_record_retention.py'):
                shutil.copyfile(root/'tools'/name,dest/name)
            for name in ('plain-text.json','diagnostics.json','remaining-literals.json'):
                shutil.copyfile(root/'tools/inputs'/name,dest/'inputs'/name)
            script="import sys;sys.path.insert(0,'.');import wad_record_retention as m;assert all(sum(len(g.body)for g in m.groups(r))==23 for r in m.RELEASES);print('isolated23')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=dest,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr);self.assertIn('isolated23',result.stdout)

if __name__=='__main__':unittest.main(verbosity=2)
