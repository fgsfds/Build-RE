"""Whole slot/literal bounds and relocation exclusions for restored data."""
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
from build_powerslave import INPUTS, assemble_spans, select_nasm
from object_sources import object_source_spans
from slot_control_data import fields, SOURCE_KINDS, RELEASES
from source_modules import module_data_ranges, verify_module_relocations


class SlotControlData(unittest.TestCase):
    def spans(self):
        for release, registration in json.loads((INPUTS/'source-spans.json').read_text()).items():
            spans = [s for s in object_source_spans(registration) if s['source'] in SOURCE_KINDS]
            self.assertEqual((len(spans), sum(s['size'] for s in spans)), (30, 631))
            for span in spans:
                row = span['data_ranges'][0]
                selector = (row['class'], row['row']) if 'class' in row else row['field']
                yield release, span, fields(release, row['kind'])[selector]

    def test_90_original_spans_assemble_with_exact_bounds_and_no_fixups(self):
        with TemporaryDirectory() as directory:
            cases = list(self.spans())
            results = assemble_spans(select_nasm(), Path(directory), (span for _, span, _ in cases))
            for (release, span, model), (_, body) in zip(cases, results, strict=True):
                self.assertEqual(body, model.body)
                self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                verify_module_relocations(body, span)
                self.assertEqual(module_data_ranges(span, body), span['data_ranges'])

    def test_prefix_tail_neighbors_and_invalid_classifications_are_rejected(self):
        for release, original, model in self.spans():
            for change in ('size', 'body', 'origin', 'binding', 'kind', 'selector',
                           'boolean', 'missing', 'fixup', 'release', 'extra'):
                span, body = deepcopy(original), model.body
                row = span['data_ranges'][0]
                key = 'row' if 'class' in row else 'field'
                if change == 'size': span['size'] += 1; row['size'] += 1
                elif change == 'body': body = bytes([body[0] ^ 1]) + body[1:]
                elif change == 'origin': span['offset'] -= 1
                elif change == 'binding': span['bindings']['CODE_ORG'] += 1
                elif change == 'kind': row['kind'] = 'zero_alignment'
                elif change == 'selector': row[key] = 100
                elif change == 'boolean': row[key] = True
                elif change == 'missing': span['data_ranges'] = []
                elif change == 'fixup': span['relocations'] = [[0, 7, 0, 3, 1]]
                elif change == 'release': row['release'] = 'unknown'
                else: row['unused'] = 0
                with self.subTest(release=release, origin=model.origin, change=change), self.assertRaises(ValueError):
                    module_data_ranges(span, body)
            if 'class' in original['data_ranges'][0]:
                span = deepcopy(original); span['data_ranges'][0]['class'] = True
                with self.assertRaises(ValueError): module_data_ranges(span, model.body)
            mapped = deepcopy(original)
            mapped['object_relative_offset'] = mapped['offset']
            mapped['offset'] += 4096
            self.assertEqual(module_data_ranges(mapped, model.body), original['data_ranges'])
            mapped['offset'] += 1
            with self.assertRaises(ValueError): module_data_ranges(mapped, model.body)

    def test_slot_counts_final_boundaries_and_literal_terminators(self):
        for release in RELEASES:
            storage = fields(release, 'gun_record_storage_fields')
            self.assertEqual(len([key for key in storage if key[0] == 0]), 17)
            self.assertEqual(len([key for key in storage if key[0] == 1]), 11)
            self.assertEqual(storage[0, 16].origin + 12, storage[1, 0].origin - 34)
            self.assertEqual(storage[1, 10].origin + 30 - (storage[0, 0].origin - 20), 1248)
            text = fields(release, 'control_diagnostic_fields')
            self.assertEqual([len(f.body) for f in text.values()], [65, 32])
            self.assertEqual([f.body.count(b'%d') for f in text.values()], [2, 0])
            for field in text.values():
                self.assertEqual(field.body[-1:], b'\0')
                self.assertNotIn(b'\0', field.body[:-1])

    def test_generation_needs_no_originals_catalogs_or_source(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('slot_control_data.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name, root/name)
            script = "import sys;sys.path.insert(0,'.');from slot_control_data import *;assert [sum(len(f.body) for k in SOURCE_KINDS.values() for f in fields(r,k).values()) for r in RELEASES]==[631]*3;print('independent slot/control generation')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent slot/control generation', result.stdout)


if __name__ == '__main__': unittest.main()
