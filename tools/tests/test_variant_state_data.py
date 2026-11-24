"""Original variant pins, typed state boundaries and release availability."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import variant_state_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class VariantStateData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] in ('subsystem_state.s','variant_literals.s')]
            count, size, _, _ = data.VARIANT_PINS[release]
            self.assertEqual((len(spans), sum(s['size'] for s in spans)), (5 + count, 41 + size))
            yield release, spans

    def model(self, release, span):
        row = span['data_ranges'][0]
        return data.subsystem_fields(release, row['group']) if 'group' in row else data.variant_fields(release)[row['field']]

    def test_all_54_spans_assemble_to_original_hashes_without_fixups(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                for span in spans:
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(body, self.model(release, span).body)
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'],span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span, body)), len(body))
                    self.assertEqual(span['relocations'], [])

    def test_controller_byte_prefix_and_miles_groups_cannot_expand(self):
        for release, spans in self.registrations():
            groups = [s for s in spans if s['source'] == 'subsystem_state.s']
            self.assertEqual([s['size'] for s in groups], [8,13,4,8,8])
            self.assertEqual(data.STATE_FIELDS[1][-1], ('_CONTROL_JoystickPort','observed_selector_byte'))
            for original in groups:
                span = deepcopy(original)
                span['size'] += 3
                span['data_ranges'][0]['size'] += 3
                with self.assertRaises(ValueError):
                    module_data_ranges(span)

    def test_variant_availability_and_retail_ret_stubs_cannot_gain_text_credit(self):
        catalog = json.loads(data.CATALOG.read_text())
        for release in data.RELEASES:
            self.assertEqual(tuple(data.variant_fields(release)), data.MEMBERS[release])
        changed = deepcopy(catalog)
        changed['fields'][3]['releases'][data.RELEASES[0]] = deepcopy(changed['fields'][3]['releases'][data.RELEASES[2]])
        with self.assertRaises(ValueError):
            data.variant_fields(data.RELEASES[0], changed)
        for change in ('body','owner','consumer','origin','raw'):
            changed = deepcopy(catalog)
            field = changed['fields'][0]
            if change == 'body':
                field['text'] = '\r'
                for placement in field['releases'].values():
                    placement['sha256'] = sha256(b'\r\0').hexdigest()
            elif change == 'owner':
                field['owner'] = 'wrong.c'
            elif change == 'consumer':
                field['releases'][data.RELEASES[0]]['consumers'] = ['DebugOut_']
            elif change == 'origin':
                field['releases'][data.RELEASES[0]]['offset'] += 1
            else:
                field['raw_bytes'] = []
            with self.subTest(change=change), self.assertRaises(ValueError):
                data.variant_fields(data.RELEASES[0], changed)

    def test_placement_bindings_values_fixups_and_data_classification_required(self):
        for release, spans in self.registrations():
            for original in (spans[0],spans[-1]):
                for change in ('body','origin','binding','classification','fixup'):
                    span, body = deepcopy(original), self.model(release, original).body
                    if change == 'body':
                        body = bytes([body[0] ^ 1]) + body[1:]
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 4
                    elif change == 'classification':
                        span['data_ranges'] = []
                    else:
                        span['relocations'] = [[0,7,0,3,1]]
                    with self.subTest(source=span['source'],change=change), self.assertRaises(ValueError):
                        module_data_ranges(span,body)

    def test_models_work_without_sources_originals_or_ignored_work(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('variant_state_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            shutil.copyfile(data.CATALOG, root / 'inputs' / data.CATALOG.name)
            script = "import sys; sys.path.insert(0,'.'); from variant_state_data import *; assert [sum(len(f.body) for f in variant_fields(r).values())+sum(len(subsystem_fields(r,g).body) for g in range(5)) for r in RELEASES]==[49,54,935]; print('independent variants and state')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent variants and state',result.stdout)


if __name__ == '__main__':
    unittest.main()
