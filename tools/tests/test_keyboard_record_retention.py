from pathlib import Path
from copy import deepcopy
import json,shutil,subprocess,sys,tempfile,unittest
from hashlib import sha256
root=Path(__file__).resolve().parents[2];folder=root/'src'
sys.path[:0]=[str(folder),str(root/'tools')]
import keyboard_record_retention as m
from build_powerslave import select_nasm

class RetentionCandidate(unittest.TestCase):
    def span(self,variant,part):
        row=m.selected(variant,part)
        return dict(source=m.SOURCE,object=3,offset=row.offset,size=len(row.body),
            bindings=dict(CODE_ORG=row.offset,TEXT_VARIANT=variant,RETENTION_PART=part),
            relocations=[],data_ranges=[dict(offset=0,size=len(row.body),kind=m.KIND)])

    def test_all_groups_assemble_and_match_original_manifest_pins(self):
        manifest=json.loads((root/'tools/inputs/source-spans.json').read_text())
        with tempfile.TemporaryDirectory() as directory:
            scratch=Path(directory);nasm=select_nasm()
            for variant,release in enumerate(m.VARIANTS):
                base,derived,unknown=m.derived_bytes(release)
                rows=[r for r in manifest[release]['extra_object_sources'] if r['source']==m.SOURCE]
                self.assertEqual(len(rows),21)
                self.assertEqual((len(derived),len(unknown)),(37,134))
                self.assertTrue(set(derived).isdisjoint(unknown))
                for part,row in enumerate(m.groups(release)):
                    (scratch/'keyboard_record_retention.generated.inc').write_text(m.nasm_source(variant,part))
                    dest=scratch/'span.bin'
                    subprocess.run([nasm,'-f','bin','-I',str(scratch)+'/',f'-DCODE_ORG={row.offset}','-o',str(dest),str(folder/m.SOURCE)],check=True,capture_output=True)
                    self.assertEqual(dest.read_bytes(),row.body)
                    self.assertEqual(sha256(dest.read_bytes()).hexdigest(),rows[part]["sha256"])
                    self.assertEqual(row.offset,rows[part]["offset"])
                    m.verify_span(self.span(variant,part),dest.read_bytes())

    def test_rejects_moved_extended_mutated_and_relocated_data(self):
        for variant,release in enumerate(m.VARIANTS):
            for part,row in enumerate(m.groups(release)):
                for change in ('body','origin','size','class','reloc','binding','part','physical'):
                    span=self.span(variant,part);body=row.body
                    if change=='body':body=bytes([body[0]^1])+body[1:]
                    elif change=='origin':span['offset']+=1
                    elif change=='size':span['size']+=1
                    elif change=='class':span['data_ranges'][0]['kind']='opaque'
                    elif change=='reloc':span['relocations']=[[0,7,0,3,0]]
                    elif change=='binding':span['bindings']['EXTRA']=1
                    elif change=='part':span['bindings']['RETENTION_PART']=-1
                    else:span['object_relative_offset']=span['offset'];span['offset']+=1
                    with self.subTest(variant=variant,part=part,change=change),self.assertRaises(ValueError):m.verify_span(span,body)

    def test_isolated_model_has_no_archive_or_research_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            isolated=Path(directory);(isolated/'inputs').mkdir()
            shutil.copyfile(root/'tools/keyboard_record_retention.py',isolated/'keyboard_record_retention.py')
            for name in ('keyboard_names.py','plain_text_data.py','watcom_data_alignment.py','float_runtime_data.py','pointer_bank_data.py'):
                shutil.copyfile(root/'tools'/name,isolated/name)
            for name in ('keyboard-names.json','plain-text.json'):shutil.copyfile(root/'tools/inputs'/name,isolated/'inputs'/name)
            script="import sys;sys.path.insert(0,'.');import keyboard_record_retention as m;assert all(sum(len(x.body) for x in m.groups(r))==37 for r in m.VARIANTS);print('isolated37')"
            result=subprocess.run([sys.executable,'-B','-I','-c',script],cwd=isolated,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr);self.assertIn('isolated37',result.stdout)

if __name__=='__main__':unittest.main(verbosity=2)
