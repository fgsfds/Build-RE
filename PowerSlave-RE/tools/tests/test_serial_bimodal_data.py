"""Preserve named field types and generation without research inputs."""
from copy import deepcopy
from pathlib import Path
import json,shutil,subprocess,sys,tempfile,unittest
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tools'))
import serial_bimodal_data as m

class SerialDefaults(unittest.TestCase):
    def test_original_registration_and_invalid_fields(self):
        manifest=json.loads((root/'tools/inputs/source-spans.json').read_text())
        for release in m.RELEASES:
            span,=[s for s in manifest[release]['extra_object_sources'] if s['source']==m.SOURCE]
            body=m.groups(release)[0].body
            self.assertEqual(m.verify_span(span,body),span['data_ranges'])
            self.assertEqual([(r['field'],r['size'])for r in span['data_ranges']],[('_com_id',1),('_com_int',1),('_com_port',2)])
            for change in ('field','type','kind','offset','size','object','body','binding','variant','relocation'):
                bad=deepcopy(span);candidate=body
                if change=='field':bad['data_ranges'][2]['field']='_com_port_low'
                elif change=='type':bad['data_ranges'][2]['size']=4
                elif change=='kind':bad['data_ranges'][0]['kind']='opaque'
                elif change=='offset':bad['offset']+=1
                elif change=='size':bad['size']=8
                elif change=='object':bad['object']=2
                elif change=='body':candidate=body[:-1]+b'\0'
                elif change=='binding':bad['bindings']['EXTRA']=1
                elif change=='variant':bad['bindings']['TEXT_VARIANT']=-1
                else:bad['relocations']=[[0,7,0,3,0]]
                with self.subTest(release=release,change=change),self.assertRaises(ValueError):m.verify_span(bad,candidate)

    def test_source_only_isolation(self):
        with tempfile.TemporaryDirectory() as directory:
            dest=Path(directory)
            for name in ('serial_bimodal_data.py','pointer_bank_data.py'):shutil.copyfile(root/'tools'/name,dest/name)
            code="import sys;sys.path.insert(0,'.');import serial_bimodal_data as m;assert [len(m.groups(r)[0].body)for r in m.RELEASES]==[4]*3;assert [x['size']for x in m.ranges()]==[1,1,2]"
            result=subprocess.run([sys.executable,'-B','-I','-c',code],cwd=dest,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)

if __name__=='__main__':unittest.main()
