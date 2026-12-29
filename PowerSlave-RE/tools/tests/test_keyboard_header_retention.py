"""Original pins, independent source-format fingerprint, guards and isolated generation."""
from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import json,shutil,subprocess,sys,tempfile,unittest
root=Path(__file__).resolve().parents[2];folder=root/'tools'
sys.path[:0]=[str(folder),str(root/'tools')]
import keyboard_header_retention as m

class Candidate(unittest.TestCase):
    def test_complete_independent_alphabetic_records(self):
        block=m.alphabetic_definitions()
        self.assertEqual((len(block),sha256(block).hexdigest()),(806,'55c9765e1f6806d2189bc559cad36867e76d6eebee554cc6ac04eb2b8b3fe170'))
        self.assertEqual(len(block.splitlines()),26)

    def test_original_groups_and_invalid_contexts(self):
        rows={r:[s for s in v['extra_object_sources'] if s['source']==m.SOURCE] for r,v in json.loads((root/'tools/inputs/source-spans.json').read_text()).items()}
        for v,release in enumerate(m.VARIANTS):
            self.assertEqual((len(rows[release]),sum(s['size']for s in rows[release])),(77,134))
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
                    elif change=='part':bad['bindings']['HEADER_RETENTION_PART']=-1
                    else:bad['object_relative_offset']=span['offset'];bad['offset']+=1
                    with self.subTest(v=v,part=part,change=change),self.assertRaises(ValueError):m.verify_span(bad,altered)

    def test_isolated_public_source_generation(self):
        with tempfile.TemporaryDirectory() as directory:
            dest=Path(directory);(dest/'inputs/apogee-keyboard').mkdir(parents=True)
            shutil.copyfile(folder/'keyboard_header_retention.py',dest/'keyboard_header_retention.py')
            for name in ('keyboard_data.py','keyboard_names.py','keyboard_record_retention.py','plain_text_data.py','watcom_data_alignment.py','float_runtime_data.py','pointer_bank_data.py'):shutil.copyfile(root/'tools'/name,dest/name)
            for name in ('keyboard-names.json','plain-text.json'):shutil.copyfile(root/'tools/inputs'/name,dest/'inputs'/name)
            shutil.copyfile(root/'tools/inputs/apogee-keyboard/duke_keyboard.h',dest/'inputs/apogee-keyboard/duke_keyboard.h')
            code="import sys;sys.path.insert(0,'.');import keyboard_header_retention as m;assert [sum(len(g.body)for g in m.groups(r))for r in m.VARIANTS]==[134]*3;print('isolated134')"
            result=subprocess.run([sys.executable,'-B','-I','-c',code],cwd=dest,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr);self.assertIn('isolated134',result.stdout)

if __name__=='__main__':unittest.main(verbosity=2)
