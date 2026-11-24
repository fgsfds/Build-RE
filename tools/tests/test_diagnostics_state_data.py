"""Complete diagnostic operands, original pins, exclusion guards and isolation."""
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
import diagnostics_state_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class DiagnosticsStateData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] in
                     ('formatted_diagnostics.s', 'zone_script_state.s')]
            self.assertEqual((len(spans), sum(s['size'] for s in spans)), (46, 1697))
            yield release, spans

    def model(self, release, span):
        row = span['data_ranges'][0]
        return data.diagnostics(release)[row['field']] if 'field' in row else data.state_fields(release, row['group'])

    def test_all_138_spans_assemble_to_original_pins_with_no_fixups(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                for span in spans:
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(body, self.model(release, span).body)
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span, body)), len(body))
                    self.assertEqual(span['relocations'], [])

    def test_complete_fields_and_zone_script_extents(self):
        for release, spans in self.registrations():
            fields = data.diagnostics(release)
            self.assertEqual((len(fields), sum(len(f.body) for f in fields), sum(f.body.count(b'\n') for f in fields)), (44, 1653, 29))
            self.assertTrue(all(f.body[-1:] == b'\0' and b'\0' not in f.body[:-1] for f in fields))
            sorted_fields = sorted(fields, key=lambda f: f.origin)
            self.assertTrue(all(a.origin + len(a.body) < b.origin for a, b in zip(sorted_fields, sorted_fields[1:])))
            zone, script = (data.state_fields(release, group) for group in (0, 1))
            self.assertEqual((len(zone.body), len(script.body), script.origin - zone.origin), (32, 12, 36))
            self.assertEqual(sum(len(s['data_ranges']) for s in spans), 46)

    def test_catalog_cannot_change_text_order_ownership_or_consumer(self):
        original = json.loads(data.CATALOG.read_text())
        for change in ('control', 'nul', 'text', 'order', 'origin', 'owner', 'consumer', 'opaque'):
            catalog = deepcopy(original)
            field = catalog['fields'][0]
            if change == 'control':
                field['text'] += '\x01'
            elif change == 'nul':
                field['text'] += '\0'
            elif change == 'text':
                field['text'] = field['text'].replace('free', 'FREE')
                body = field['text'].encode('ascii') + b'\0'
                for placement in field['releases'].values():
                    placement['sha256'] = sha256(body).hexdigest()
            elif change == 'order':
                catalog['fields'][0], catalog['fields'][1] = catalog['fields'][1], catalog['fields'][0]
            elif change == 'origin':
                field['releases'][data.RELEASES[0]]['offset'] += 4
            elif change == 'owner':
                field['owner'] = 'wad.c'
            elif change == 'consumer':
                field['consumer'] = 'printf_'
            else:
                field['raw_bytes'] = []
            with self.subTest(change=change), self.assertRaises(ValueError):
                data.diagnostics(data.RELEASES[0], catalog)

    def test_modified_spans_cannot_absorb_gaps_or_gain_instruction_credit(self):
        for release, spans in self.registrations():
            for original in (spans[0], spans[43], spans[44], spans[45]):
                for change in ('body', 'origin', 'size', 'binding', 'classification', 'fixup'):
                    span, body = deepcopy(original), self.model(release, original).body
                    if change == 'body':
                        body = bytes([body[0] ^ 1]) + body[1:]
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'size':
                        span['size'] += 1
                        span['data_ranges'][0]['size'] += 1
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 4
                    elif change == 'classification':
                        span['data_ranges'] = []
                    else:
                        span['relocations'] = [[0, 7, 0, 3, 1]]
                    with self.subTest(source=span['source'], change=change), self.assertRaises(ValueError):
                        module_data_ranges(span, body)

    def test_models_need_no_originals_sources_or_ignored_work(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('diagnostics_state_data.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            shutil.copyfile(data.CATALOG, root / 'inputs' / data.CATALOG.name)
            script = "import sys; sys.path.insert(0,'.'); from diagnostics_state_data import *; assert all(sum(len(f.body) for f in diagnostics(r))+sum(len(state_fields(r,g).body) for g in (0,1))==1697 for r in RELEASES); print('independent named text and state')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent named text and state', result.stdout)


if __name__ == '__main__':
    unittest.main()
