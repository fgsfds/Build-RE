"""Proved AILA fields and bounded original OMF linker allocations."""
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
import aila_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class AilaData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [span for span in object_source_spans(registration) if span['source'] == 'aila_runtime_data.s']
            self.assertEqual((len(spans), sum(span['size'] for span in spans)), (10, 2992))
            yield release, spans

    def test_all_thirty_groups_assemble_to_original_pins(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                models = data.aila_groups(release)
                for span in spans:
                    model = models[span['bindings']['AILA_DATA_GROUP']]
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(body, model.body)
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertEqual(sum(row['size'] for row in span['data_ranges']), len(body))
                selected = {offset for group in models for offset in range(group.offset - data.ANCHORS[release], group.offset - data.ANCHORS[release] + len(group.body))}
                excluded = {offset for left, right in data.EXCLUDED for offset in range(left, right)}
                self.assertEqual(set(range(36, 3028)) - selected, excluded)
                self.assertEqual(len(excluded), 0)
                stack_base = data.ANCHORS[release] + 460
                rounded = stack_base & ~15
                self.assertEqual(rounded + (stack_base - rounded + 0x200), stack_base + len(models[3].body))

    def test_layout_and_linker_allocation_bounds_are_enforced(self):
        original = json.loads(data.CATALOG.read_text())
        for change in ('bios_callback', 'bios_user', 'irq_stack', 'saved_ss_width', 'type', 'value', 'anchor', 'reserve_extent', 'reserve_type', 'alignment_extent', 'opaque'):
            catalog = deepcopy(original)
            if change == 'bios_callback':
                catalog['groups'][0]['fields'][0]['count'] = 16
            elif change == 'bios_user':
                catalog['groups'][1]['fields'][-1]['count'] = 16
            elif change == 'irq_stack':
                catalog['groups'][3]['size'] += 2048
            elif change == 'saved_ss_width':
                catalog['groups'][4]['fields'][0]['width'] = 4
            elif change == 'type':
                catalog['groups'][2]['fields'][1]['type'] = 'uint32'
            elif change == 'value':
                catalog['groups'][2]['fields'][0]['initializer'] = -1
            elif change == 'anchor':
                catalog['releases'][next(iter(data.ANCHORS))]['locked_anchor'] += 16
            elif change == 'reserve_extent':
                catalog['groups'][8]['fields'][0]['count'] -= 1
            elif change == 'reserve_type':
                catalog['groups'][8]['fields'][0]['type'] = 'stack_byte'
            elif change == 'alignment_extent':
                catalog['groups'][9]['size'] += 2
            else:
                catalog['groups'][0]['fields'][0]['raw_bytes'] = [0]
            with self.subTest(change=change), self.assertRaises(ValueError):
                data.aila_groups(next(iter(data.ANCHORS)), catalog)

    def test_modified_fields_placement_fixups_and_classification_are_rejected(self):
        for release, spans in self.registrations():
            models = data.aila_groups(release)
            for original in spans:
                for change in ('field', 'origin', 'size', 'selector', 'classification', 'relocation'):
                    span = deepcopy(original)
                    body = models[span['bindings']['AILA_DATA_GROUP']].body
                    if change == 'field':
                        body = b'\1' + body[1:]
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'size':
                        span['size'] += 4
                    elif change == 'selector':
                        span['bindings']['AILA_DATA_GROUP'] += 1
                    elif change == 'classification':
                        span['data_ranges'].clear()
                    else:
                        span['relocations'] = [[0, 7, 0, 1, 0, span['offset'] // 4096]]
                    with self.subTest(group=original['bindings']['AILA_DATA_GROUP'], change=change), self.assertRaises(ValueError):
                        module_data_ranges(span, body)

    def test_models_are_independent_of_originals_and_ignored_work(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('aila_data.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            shutil.copyfile(data.CATALOG, root / 'inputs' / data.CATALOG.name)
            script = "import sys; sys.path.insert(0,'.'); from aila_data import ANCHORS,aila_groups; assert all(sum(len(g.body) for g in aila_groups(r))==2992 for r in ANCHORS); print('independent typed AILA fields')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent typed AILA fields', result.stdout)


if __name__ == '__main__':
    unittest.main()
