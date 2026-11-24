"""Further published signed action records and the shared decoder's isolation."""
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
import actor_action_next_data as data
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class ActorActionNextData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release,registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] == 'actor_action_tables_next.s']
            self.assertEqual((len(spans),sum(s['size'] for s in spans)),(9,296))
            yield release,spans

    def test_all_27_original_groups_assemble_with_no_stored_fixups(self):
        with TemporaryDirectory() as directory:
            for release,spans in self.registrations():
                for span in spans:
                    body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                    model = data.action_groups(release)[span['bindings']['ACTOR_ACTION_NEXT_GROUP']]
                    self.assertEqual(body,model.body)
                    self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                    verify_module_relocations(body,span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span,body)),len(body))

    def test_published_counts_word_types_values_and_provenance_are_pinned(self):
        original = json.loads(data.CATALOG.read_text())
        for change in ('width','count','row','value','origin','blob','raw'):
            catalog = deepcopy(original)
            table = catalog['groups']['rex']['tables'][0]
            if change == 'width':
                table['types']['plot_flags'] = 'i32'
            elif change == 'count':
                table['count'] += 1
            elif change == 'row':
                table['rows'][0]['action'] = 1
            elif change == 'value':
                table['rows'][0]['sequence_offset'] += 1
            elif change == 'origin':
                catalog['releases'][data.RELEASES[0]]['rex']['offset'] += 2
            elif change == 'blob':
                catalog['type_header_blob'] = '0'*40
            else:
                table['raw_bytes'] = []
            with self.subTest(change=change),self.assertRaises(ValueError):
                data.action_groups(data.RELEASES[0],catalog)

    def test_exact_extents_bindings_values_fixups_and_data_classification(self):
        for release,spans in self.registrations():
            self.assertEqual([len(g.body) for g in data.action_groups(release)],[count*4 for count in data.COUNTS])
            for original in spans:
                for change in ('body','tail','origin','binding','classification','fixup'):
                    span = deepcopy(original)
                    body = data.action_groups(release)[span['bindings']['ACTOR_ACTION_NEXT_GROUP']].body
                    if change == 'body':
                        body = b'X'+body[1:]
                    elif change == 'tail':
                        span['size'] += 2
                        span['data_ranges'][0]['size'] += 2
                    elif change == 'origin':
                        span['offset'] += 2
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 2
                    elif change == 'classification':
                        span['data_ranges'] = []
                    else:
                        span['relocations'] = [[0,7,0,3,1]]
                    with self.subTest(change=change),self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_shared_decoder_needs_no_first_catalog_originals_or_sources(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('actor_action_data.py','actor_action_next_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name,root / name)
            shutil.copyfile(data.CATALOG,root / 'inputs' / data.CATALOG.name)
            script = "import sys; sys.path.insert(0,'.'); from actor_action_next_data import *; assert all(sum(len(g.body) for g in action_groups(r))==296 for r in RELEASES); print('independent further actor records')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent further actor records',result.stdout)


if __name__ == '__main__':
    unittest.main()
