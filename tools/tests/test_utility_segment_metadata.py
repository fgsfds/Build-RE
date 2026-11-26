"""Reject misclassified metadata and verify generation with source inputs only."""
from copy import deepcopy
from pathlib import Path
import json,shutil,subprocess,sys,tempfile,unittest
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tools'))
import utility_segment_metadata as m

class UtilityMetadata(unittest.TestCase):
    def test_registered_extent_and_invalid_contexts(self):
        manifest=json.loads((root/'tools/inputs/source-spans.json').read_text())
        for release in m.RELEASES:
            span,=[s for s in manifest[release]['extra_object_sources'] if s['source']==m.SOURCE]
            body=m.groups(release)[0].body
            self.assertEqual(m.verify_span(span,body),span['data_ranges'])
            for change in ('offset','size','object','body','kind','binding','variant','relocation'):
                bad=deepcopy(span);candidate=body
                if change=='offset':bad['offset']+=1
                elif change=='size':bad['size']=2
                elif change=='object':bad['object']=1
                elif change=='body':candidate=b'\0'
                elif change=='kind':bad['data_ranges'][0]['kind']='opaque'
                elif change=='binding':bad['bindings']['EXTRA']=1
                elif change=='variant':bad['bindings']['TEXT_VARIANT']=-1
                else:bad['relocations']=[[0,7,0,3,0]]
                with self.subTest(release=release,change=change),self.assertRaises(ValueError):m.verify_span(bad,candidate)

    def test_isolated_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            dest=Path(directory);(dest/'inputs').mkdir()
            for name in ('utility_segment_metadata.py','remaining_literal_data.py','pointer_bank_data.py'):
                shutil.copyfile(root/'tools'/name,dest/name)
            shutil.copyfile(root/'tools/inputs/remaining-literals.json',dest/'inputs/remaining-literals.json')
            code="import sys;sys.path.insert(0,'.');import utility_segment_metadata as m;assert [m.groups(r)[0].body for r in m.RELEASES]==[bytes([m.NULL_OVERLAY_LNAME_INDEX])]*3"
            result=subprocess.run([sys.executable,'-B','-I','-c',code],cwd=dest,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)

if __name__=='__main__':unittest.main()
