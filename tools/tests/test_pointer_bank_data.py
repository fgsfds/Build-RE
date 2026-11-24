"""Typed pointer tables, their exact fixups and the wholly uncovered text."""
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
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from pointer_bank_data import RELEASES, pointer_bank
from pointer_bank_text import text_groups
from source_modules import module_data_ranges, verify_module_relocations

SOURCES = ('config_defaults.s', 'sequence_names.s', 'pointer_bank_text.s')


class PointerBanks(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            rows = [row for row in object_source_spans(registration) if row['source'] in SOURCES]
            self.assertEqual(len(rows), 22)
            self.assertEqual(sum(row['size'] for row in rows), 1358 if release == RELEASES[2] else 1332)
            yield release, rows

    def test_all_sources_assemble_to_original_span_pins_with_all_fixups(self):
        with TemporaryDirectory() as directory:
            for release, rows in self.registrations():
                self.assertEqual(sum(len(row['relocations']) for row in rows), 248)
                for span in rows:
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertEqual(sum(row['size'] for row in span['data_ranges']), len(body))
                self.assertEqual(len(pointer_bank('config', release).targets), 84)
                self.assertEqual(len(pointer_bank('sequence', release).targets), 78)
                groups = text_groups(release)
                self.assertEqual((len(groups), sum(len(group.body) for group in groups)), (20, 366 if release == RELEASES[2] else 340))

    def test_bank_relocations_and_placement_are_mandatory(self):
        for release, rows in self.registrations():
            for baseline in rows[:2]:
                model = pointer_bank('config' if baseline['source'] == SOURCES[0] else 'sequence', release)
                for change in ('missing', 'duplicate', 'site', 'flags', 'target_object', 'target', 'page', 'binding', 'ranges', 'origin'):
                    span = deepcopy(baseline)
                    if change == 'missing':
                        span['relocations'].pop()
                    elif change == 'duplicate':
                        span['relocations'].append(deepcopy(span['relocations'][-1]))
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 1
                    elif change == 'ranges':
                        span['data_ranges'].pop()
                    elif change == 'origin':
                        span['offset'] += 1
                    else:
                        span['relocations'][0][{'site': 0, 'flags': 2, 'target_object': 3, 'target': 4, 'page': 5}[change]] += 1
                    with self.subTest(source=span['source'], change=change), self.assertRaises(ValueError):
                        verify_module_relocations(model.body, span)

    def test_models_reject_fabricated_rows_types_aliases_and_text_provenance(self):
        for kind, name in (('config', 'config-defaults.json'), ('sequence', 'sequence-names.json')):
            original = json.loads((INPUTS / name).read_text())
            for change in ('schema', 'target', 'count'):
                catalog = deepcopy(original)
                if change == 'schema':
                    catalog['raw_bytes'] = [0]
                elif kind == 'config':
                    if change == 'target':
                        catalog['targets'][0]['offsets'][RELEASES[0]] += 1
                    else:
                        catalog['banks'][0]['common_rows'].pop()
                else:
                    if change == 'target':
                        catalog['slots'][0]['offsets'][RELEASES[0]] += 1
                    else:
                        catalog['slots'].pop()
                with self.subTest(kind=kind, change=change), self.assertRaises(ValueError):
                    pointer_bank(kind, RELEASES[0], catalog)
        original = json.loads((INPUTS / 'pointer-bank-text.json').read_text())
        for change in ('text', 'offset', 'padding', 'incoming', 'alias', 'opaque'):
            catalog = deepcopy(original)
            group = catalog['releases'][RELEASES[0]]['groups'][0]
            field = group['fields'][0]
            if change == 'text':
                field['text'] += 'x'
            elif change == 'offset':
                field['offset'] += 1
            elif change == 'padding':
                group['size'] += 1
            elif change == 'incoming':
                field['incoming'][0]['offset'] += 4
            elif change == 'alias':
                field['symbols'] = ['config_fictional']
            else:
                field['raw_bytes'] = [0]
            with self.subTest(change=change), self.assertRaises(ValueError):
                text_groups(RELEASES[0], catalog)

    def test_text_rejects_new_relocations_and_missing_or_changed_fields(self):
        for release, rows in self.registrations():
            baseline = rows[2]
            group = next(group for group in text_groups(release) if group.selector == baseline['bindings']['POINTER_TEXT_GROUP'])
            for change in ('relocation', 'extent', 'origin', 'field'):
                span, body = deepcopy(baseline), group.body
                if change == 'relocation':
                    span['relocations'] = [[0, 7, 0, 3, 0, 0]]
                elif change == 'extent':
                    span['size'] += 1
                elif change == 'origin':
                    span['offset'] += 1
                else:
                    body = b'X' + body[1:]
                with self.subTest(change=change), self.assertRaises(ValueError):
                    module_data_ranges(span, body)

    def test_models_are_independent_of_originals_and_work_directory(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('pointer_bank_data.py', 'pointer_bank_text.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            for name in ('config-defaults.json', 'sequence-names.json', 'pointer-bank-text.json'):
                shutil.copyfile(INPUTS / name, root / 'inputs' / name)
            script = "import sys; sys.path.insert(0,'.'); from pointer_bank_data import RELEASES,pointer_bank; from pointer_bank_text import text_groups; assert all(len(pointer_bank('config',r).body)==680 and len(pointer_bank('sequence',r).body)==312 and len(text_groups(r))==20 for r in RELEASES); print('independent banks and text')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent banks and text', result.stdout)


if __name__ == '__main__':
    unittest.main()
