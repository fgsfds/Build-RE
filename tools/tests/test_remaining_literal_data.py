"""Original literal pins, comparison widths, variant symbols and independence."""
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
import remaining_literal_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class RemainingLiteralData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] in
                     ('remaining_literals.s', 'fixed_text_signatures.s')]
            self.assertEqual((len(spans), sum(s['size'] for s in spans)), (72, 700))
            yield release, spans

    def model(self, release, span):
        bank = 'fixed' if span['source'] == 'fixed_text_signatures.s' else 'asciiz'
        return data.literals(release, bank)[span['data_ranges'][0]['field']]

    def test_all_216_spans_assemble_to_original_hashes_without_fixups(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                for span in spans:
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(body, self.model(release, span).body)
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertEqual(sum(r['size'] for r in module_data_ranges(span, body)), len(body))
                    self.assertEqual(span['relocations'], [])
                    if span['source'] == 'fixed_text_signatures.s' and span['bindings']['SIGNATURE_FIELD'] not in (1, 2, 3):
                        self.assertEqual(len(body), 4)
                        self.assertNotIn(b'\0', body)
                    elif span['source'] == 'fixed_text_signatures.s':
                        self.assertEqual(len(body), 5)
                        self.assertEqual(body[-1:], b'\0')
                        self.assertNotIn(b'\0', body[:-1])
                    else:
                        self.assertEqual(body[-1:], b'\0')
                        self.assertNotIn(b'\0', body[:-1])

    def test_catalog_rejects_changed_text_owners_consumers_and_terminators(self):
        original = json.loads(data.CATALOG.read_text())
        for bank in ('asciiz', 'fixed'):
            for change in ('text', 'nul', 'control', 'owner', 'consumer', 'origin', 'order', 'opaque'):
                catalog = deepcopy(original)
                field = catalog[bank][0]
                if change == 'text':
                    field['text'] = 'X' + field['text'][1:]
                    body = field['text'].encode('ascii') + (b'\0' if bank == 'asciiz' else b'')
                    for placement in field['releases'].values():
                        placement['sha256'] = sha256(body).hexdigest()
                elif change == 'nul':
                    field['text'] += '\0'
                elif change == 'control':
                    field['text'] += '\x01'
                elif change == 'owner':
                    field['owner'] = 'wrong.c'
                elif change == 'consumer':
                    field['consumers'] = ['memcmp_']
                elif change == 'origin':
                    field['releases'][data.RELEASES[0]]['offset'] += 1
                elif change == 'order':
                    catalog[bank][0], catalog[bank][1] = catalog[bank][1], catalog[bank][0]
                else:
                    field['raw_bytes'] = []
                with self.subTest(bank=bank, change=change), self.assertRaises(ValueError):
                    data.literals(data.RELEASES[0], bank, catalog)

    def test_eu_case_insensitive_symbol_and_exact_four_byte_width(self):
        original = json.loads(data.CATALOG.read_text())
        release = 'exhumed-eu-retail'
        for field in (1, 2, 3):
            self.assertEqual(original['fixed'][field]['releases'][release]['consumers'], ['_strnicmp_'])
            catalog = deepcopy(original)
            catalog['fixed'][field]['releases'][release]['consumers'] = ['strnicmp_']
            with self.assertRaises(ValueError):
                data.literals(release, 'fixed', catalog)
        for variant, spans in self.registrations():
            fixed = [s for s in spans if s['source'] == 'fixed_text_signatures.s']
            self.assertEqual(len(fixed), 6)
            for original_span in fixed:
                span = deepcopy(original_span)
                span['size'] += 1
                span['data_ranges'][0]['size'] += 1
                with self.assertRaises(ValueError):
                    module_data_ranges(span)

    def test_placement_bindings_relocations_and_classification_are_required(self):
        for release, spans in self.registrations():
            for original in (next(s for s in spans if s['source'] == name) for name in
                             ('remaining_literals.s', 'fixed_text_signatures.s')):
                for change in ('body', 'origin', 'binding', 'classification', 'relocation'):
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
                        span['relocations'] = [[0, 7, 0, 3, 1]]
                    with self.subTest(source=span['source'], change=change), self.assertRaises(ValueError):
                        module_data_ranges(span, body)

    def test_models_need_no_sources_originals_or_ignored_work(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('remaining_literal_data.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            shutil.copyfile(data.CATALOG, root / 'inputs' / data.CATALOG.name)
            script = "import sys; sys.path.insert(0,'.'); from remaining_literal_data import *; assert all(sum(len(f.body) for b in INVENTORY for f in literals(r,b))==700 for r in RELEASES); print('independent literal declarations')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent literal declarations', result.stdout)


if __name__ == '__main__':
    unittest.main()
