"""Original pins, invalid contexts and generation without SDK research inputs."""
from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import json,shutil,subprocess,sys,tempfile,unittest
root=Path(__file__).resolve().parents[2];folder=root/'tools'
sys.path[:0]=[str(folder),str(root/'tools')]
import xmidi_tag_retention as m

class Candidate(unittest.TestCase):
    def test_original_groups_and_invalid_contexts(self):
        rows={r:[s for s in v['extra_object_sources'] if s['source']==m.SOURCE] for r,v in json.loads((root/'tools/inputs/source-spans.json').read_text()).items()}
        for v,release in enumerate(m.RELEASES):
            self.assertEqual((len(rows[release]),sum(s['size']for s in rows[release])),(8,14))
            for part,span in enumerate(rows[release]):
                body=m.selected(v,part).body;self.assertEqual(sha256(body).hexdigest(),span['sha256'])
                self.assertEqual(m.verify_span(span,body),span['data_ranges'])
                moved=deepcopy(span);moved['object_relative_offset']=span['offset'];moved['offset']+=4096
                self.assertEqual(m.verify_span(moved,body),span['data_ranges'])
                for change in ('body','source','object','offset','size','kind','reloc','binding','variant','part','physical'):
                    bad=deepcopy(span);altered=body
                    if change=='body':altered=bytes([body[0]^1])+body[1:]
                    elif change=='source':bad['source']='opaque.asm'
                    elif change=='object':bad['object']=1
                    elif change=='offset':bad['offset']+=1
                    elif change=='size':bad['size']+=1
                    elif change=='kind':bad['data_ranges'][0]['kind']='opaque'
                    elif change=='reloc':bad['relocations']=[[0,7,0,3,0]]
                    elif change=='binding':bad['bindings']['EXTRA']=1
                    elif change=='variant':bad['bindings']['TEXT_VARIANT']=-1
                    elif change=='part':bad['bindings']['TAG_RETENTION_PART']=-1
                    else:bad['object_relative_offset']=span['offset'];bad['offset']+=1
                    with self.subTest(v=v,part=part,change=change),self.assertRaises(ValueError):m.verify_span(bad,altered)

    def test_isolated_generation_without_sdk_or_research(self):
        with tempfile.TemporaryDirectory() as directory:
            dest=Path(directory);(dest/'inputs').mkdir()
            shutil.copyfile(folder/'xmidi_tag_retention.py',dest/'xmidi_tag_retention.py')
            for name in ('xmidi_record_retention.py','plain_text_data.py','miles_protocol_data.py','remaining_literal_data.py','pointer_bank_data.py'):shutil.copyfile(root/'tools'/name,dest/name)
            for name in ('plain-text.json','remaining-literals.json'):shutil.copyfile(root/'tools/inputs'/name,dest/'inputs'/name)
            code="import sys;sys.path.insert(0,'.');import xmidi_tag_retention as m;assert [sum(len(g.body)for g in m.groups(r))for r in m.RELEASES]==[14]*3;print('isolated14')"
            result=subprocess.run([sys.executable,'-B','-I','-c',code],cwd=dest,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr);self.assertIn('isolated14',result.stdout)

if __name__=='__main__':unittest.main(verbosity=2)
