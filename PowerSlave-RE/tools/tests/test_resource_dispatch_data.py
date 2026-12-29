"""Versioned sound pointers, split LE records, and runlist counter boundaries."""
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
from pointer_bank_data import RELEASES
from runlist_data import runlist_data
from sound_file_data import sound_files
from source_modules import module_data_ranges, verify_module_relocations

SOURCES = ('sound_file_pointers.s', 'runlist_function_pointers.s', 'runlist_radial_counter.s')


class ResourceDispatch(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [span for span in object_source_spans(registration) if span['source'] in SOURCES]
            self.assertEqual((len(spans), sum(span['size'] for span in spans)), (3, 458 if release == RELEASES[2] else 478))
            yield release, spans

    def body(self, release, span):
        return (sound_files(release) if span['source'] == SOURCES[0] else
                runlist_data(release, span['source'] == SOURCES[2])).body

    def test_all_nine_spans_assemble_to_original_pins(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                for span in spans:
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(body, self.body(release, span))
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertEqual(sum(row['size'] for row in span['data_ranges']), len(body))
                sound, callbacks, counter = spans
                self.assertEqual(len(sound['relocations']), (81, 80, 76)[RELEASES.index(release)])
                self.assertEqual(len(callbacks['relocations']), 38 if release == RELEASES[2] else 39)
                self.assertEqual((counter['offset'], counter['size']), (callbacks['offset'] + callbacks['size'], 2))
                self.assertEqual(self.body(release, counter), b'\0\0')
        crossing = [row for row in sound_files(RELEASES[0]).relocations if row[0] == 244]
        self.assertEqual(crossing, [[244, 7, 0, 3, 0xf60, 6], [244, 7, 0, 3, 0xf60, 7]])

    def test_pointer_layouts_and_each_crossing_record_are_mandatory(self):
        for release, spans in self.registrations():
            for baseline in spans[:2]:
                for change in ('missing', 'duplicate', 'site', 'flags', 'object', 'target', 'page'):
                    span = deepcopy(baseline)
                    if change == 'missing':
                        span['relocations'].pop()
                    elif change == 'duplicate':
                        span['relocations'].append(deepcopy(span['relocations'][-1]))
                    else:
                        span['relocations'][0][{'site': 0, 'flags': 2, 'object': 3, 'target': 4, 'page': 5}[change]] += 1
                    with self.subTest(source=span['source'], change=change), self.assertRaises(ValueError):
                        verify_module_relocations(self.body(release, span), span)
                if release == RELEASES[0] and baseline['source'] == SOURCES[0]:
                    for page in (6, 7):
                        span = deepcopy(baseline)
                        span['relocations'] = [row for row in span['relocations'] if not (row[0] == 244 and row[5] == page)]
                        with self.subTest(missing_page=page), self.assertRaises(ValueError):
                            verify_module_relocations(self.body(release, span), span)

    def test_no_counter_tail_instruction_credit_or_changed_fields(self):
        for release, spans in self.registrations():
            for baseline in spans:
                for change in ('field', 'extent', 'origin', 'binding', 'data_classification', 'opaque'):
                    span, body = deepcopy(baseline), self.body(release, baseline)
                    if change == 'field':
                        body = bytes((body[0] ^ 1,)) + body[1:]
                    elif change == 'extent':
                        span['size'] += 2
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 1
                    elif change == 'data_classification':
                        span['data_ranges'].clear()
                    else:
                        span['data_ranges'][0]['kind'] = 'raw_data'
                    with self.subTest(source=span['source'], change=change), self.assertRaises(ValueError):
                        module_data_ranges(span, body)

    def test_catalog_changes_and_independent_models(self):
        sound = json.loads((INPUTS / 'sound-files.json').read_text())
        runlist = json.loads((INPUTS / 'runlist-data.json').read_text())
        for change in ('count', 'target', 'variant', 'opaque'):
            catalog = deepcopy(sound)
            if change == 'count':
                catalog['segments'][0]['slots'].pop()
            elif change == 'target':
                catalog['targets'][0]['offsets'][RELEASES[0]] += 1
            elif change == 'variant':
                catalog['segments'][1]['september'] = catalog['segments'][1]['retail']
            else:
                catalog['raw_bytes'] = [0]
            with self.subTest(sound_change=change), self.assertRaises(ValueError):
                sound_files(RELEASES[2] if change == 'variant' else RELEASES[0], catalog)
        for change in ('null_slot', 'target', 'counter_width', 'counter_value', 'padding'):
            catalog = deepcopy(runlist)
            if change == 'null_slot':
                catalog['slots'].append('FuncNull_')
            elif change == 'target':
                catalog['targets'][0]['releases'][RELEASES[0]]['code_offset'] += 1
            elif change == 'counter_width':
                catalog['counter']['type'] = 'int32'
            elif change == 'counter_value':
                catalog['counter']['initializer'] = 1
            else:
                catalog['releases'][RELEASES[0]]['counter']['size'] += 2
            with self.subTest(runlist_change=change), self.assertRaises(ValueError):
                runlist_data(RELEASES[0], False, catalog)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('pointer_bank_data.py', 'sound_file_data.py', 'runlist_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            for name in ('sound-files.json', 'runlist-data.json'):
                shutil.copyfile(INPUTS / name, root / 'inputs' / name)
            script = "import sys; sys.path.insert(0,'.'); from pointer_bank_data import RELEASES; from sound_file_data import sound_files; from runlist_data import runlist_data; assert [len(sound_files(r).body)+len(runlist_data(r).body)+len(runlist_data(r,True).body) for r in RELEASES]==[478,478,458]; print('independent resource models')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent resource models', result.stdout)


if __name__ == '__main__':
    unittest.main()
