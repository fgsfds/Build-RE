"""Exact lava records, signed fields and protection against unproved extensions."""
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
import lava_action_data as data
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class LavaActions(unittest.TestCase):
    def spans(self):
        manifest = json.loads((INPUTS/'source-spans.json').read_text())
        for release,registration in manifest.items():
            span, = (s for s in object_source_spans(registration) if s['source'] == 'lava_action_data.s')
            yield release,span

    def test_all_three_original_spans_assemble_with_complete_data_classification(self):
        with TemporaryDirectory() as directory:
            for release,span in self.spans():
                body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                self.assertEqual(body,data.action_table())
                self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                verify_module_relocations(body,span)
                self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),36)

    def test_sequence_and_plot_fields_match_all_nine_actions(self):
        body = data.action_table()
        records = [unpack('<hh',body[i:i+4]) for i in range(0,len(body),4)]
        self.assertEqual([a for a,b in records],[0,0,1,10,19,28,29,33,42])
        self.assertEqual([b for a,b in records],[1,1,0,0,0,1,1,0,1])

    def test_tails_bindings_classification_and_relocations_are_rejected(self):
        for release,original in self.spans():
            for change in ('body','tail','origin','binding','classification','fixup'):
                span,body = deepcopy(original),data.action_table()
                if change == 'body': body = bytes([body[0]^1])+body[1:]
                elif change == 'tail':
                    span['size'] += 2
                    span['data_ranges'][0]['size'] += 2
                elif change == 'origin': span['offset'] += 1
                elif change == 'binding': span['bindings']['CODE_ORG'] += 1
                elif change == 'classification': span['data_ranges'] = []
                else: span['relocations'] = [[0,7,0,3,1]]
                with self.subTest(release=release,change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)

    def test_model_needs_no_catalog_source_or_original(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('lava_action_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script = "import sys; sys.path.insert(0,'.'); from lava_action_data import *; assert len(action_table())==36; print('independent lava actions')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent lava actions',result.stdout)


if __name__ == '__main__':
    unittest.main()
