"""Structured TIMB fields, scalar widths, original defaults and independent pins."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import xmidi_actor_data as data
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class XmidiActorData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release,registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] in
                     ('xmidi_timbre_template.s','actor_scalar_defaults.s','actor_scalar_dos_defaults.s')]
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(13,38))
            yield release,spans

    def body(self,release,span):
        row = span['data_ranges'][0]
        if row['kind'] == 'xmidi_timbre_template_fields':
            return data.timbre_template()
        return data.actor_fields(release,row['kind'] == 'actor_scalar_dos_fields')[row['group']].body

    def test_all_39_original_spans_assemble_without_stored_fixups(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.registrations():
                for span in spans:
                    body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                    self.assertEqual(body,self.body(release,span))
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_chunk_endianness_record_count_and_dos_scalar_defaults(self):
        body = data.timbre_template()
        self.assertEqual(body[:4],b'TIMB')
        self.assertEqual(int.from_bytes(body[4:8],'big'),len(body)-8)
        self.assertEqual(int.from_bytes(body[8:10],'little')*2,len(body)-10)
        self.assertEqual(body[10:],b'\xff\xff')
        for release in data.RELEASES:
            regular,dos = data.actor_fields(release),data.actor_fields(release,True)
            self.assertEqual([len(f.body) for f in regular],[2,2,4,2,2,2,2,2,2,2])
            self.assertTrue(all(int.from_bytes(f.body,'little',signed=True) == -1 for f in dos))
            self.assertEqual(sum(len(f.body) for f in regular+dos),26)

    def test_values_tails_origins_bindings_classification_and_fixups_are_pinned(self):
        for release,spans in self.registrations():
            for original in spans:
                for change in ('body','tail','origin','binding','classification','fixup'):
                    span,body = deepcopy(original),self.body(release,original)
                    if change == 'body':
                        body = bytes([body[0]^1])+body[1:]
                    elif change == 'tail':
                        span['size'] += 2
                        span['data_ranges'][0]['size'] += 2
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 1
                    elif change == 'classification':
                        span['data_ranges'] = []
                    else:
                        span['relocations'] = [[0,7,0,3,1]]
                    with self.subTest(source=span['source'],change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_pure_models_need_no_originals_sources_or_catalogs(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('xmidi_actor_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name,root / name)
            script = "import sys; sys.path.insert(0,'.'); from xmidi_actor_data import *; assert all(len(timbre_template())+sum(len(f.body) for b in (False,True) for f in actor_fields(r,b))==38 for r in RELEASES); print('independent timbre and actor fields')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent timbre and actor fields',result.stdout)


if __name__ == '__main__':
    unittest.main()
