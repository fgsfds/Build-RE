"""DOS buffer capacity, inclusive errno bound and exact message fixups."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
from struct import unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import setup_errno_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from pointer_bank_data import RELEASES
from source_modules import module_data_ranges, verify_module_relocations


class SetupErrno(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [span for span in object_source_spans(registration) if span['source'] in ('setup_filename_data.s', 'watcom_errno_data.s')]
            self.assertEqual((len(spans), sum(span['size'] for span in spans)), (2, 196))
            yield release, spans

    def test_all_six_spans_assemble_to_original_pins(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                for span in spans:
                    kind = span['data_ranges'][0]['kind']
                    model = data.runtime_data(kind, release)
                    code = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(code, model.body)
                    self.assertEqual((len(code), sha256(code).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(code, span)
                    if kind == 'setup_filename_buffer':
                        self.assertEqual(code, b'SETUP.CFG\0' + bytes(118))
                        self.assertFalse(span['relocations'])
                    else:
                        self.assertEqual(unpack_from('<i', code)[0], 15)
                        self.assertEqual(len(set(unpack_from('<16I', code, 4))), 16)
                        self.assertEqual(len(span['relocations']), 16)

    def test_fields_classification_and_pointer_descriptors_are_mandatory(self):
        for release, spans in self.registrations():
            for original in spans:
                kind = original['data_ranges'][0]['kind']
                for change in ('field', 'origin', 'size', 'binding', 'classification', 'relocation'):
                    span, body = deepcopy(original), data.runtime_data(kind, release).body
                    if change == 'field':
                        body = bytes((body[0] ^ 1,)) + body[1:]
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'size':
                        span['size'] += 1
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 1
                    elif change == 'classification':
                        span['data_ranges'].clear()
                    elif span['relocations']:
                        span['relocations'].pop()
                    else:
                        span['relocations'] = [[0, 7, 0, 3, 0, span['offset'] // 4096]]
                    with self.subTest(source=span['source'], change=change), self.assertRaises(ValueError):
                        module_data_ranges(span, body)
                if original['relocations']:
                    for index in (0, 1, 2, 3, 4, 5):
                        span = deepcopy(original)
                        span['relocations'][0][index] += 1
                        with self.subTest(relocation_field=index), self.assertRaises(ValueError):
                            verify_module_relocations(data.runtime_data(kind, release).body, span)

    def test_schema_and_independent_models(self):
        original = json.loads(data.CATALOG.read_text())
        for change in ('capacity', 'default', 'bound', 'count', 'pointer', 'width', 'opaque'):
            catalog = deepcopy(original)
            kind = 'watcom_errno_data'
            if change == 'capacity':
                kind = 'setup_filename_buffer'
                catalog['setup_buffer']['capacity'] += 1
            elif change == 'default':
                kind = 'setup_filename_buffer'
                catalog['setup_buffer']['initial_text'] = 'DUKE3D.CFG'
            elif change == 'bound':
                catalog['errno_table']['inclusive_maximum'] = 16
            elif change == 'count':
                catalog['errno_table']['messages'].pop()
            elif change == 'pointer':
                catalog['releases'][RELEASES[0]]['errno']['targets'][data.ERROR_NAMES[0]] += 1
            elif change == 'width':
                catalog['errno_table']['bound_type'] = 'int16'
            else:
                catalog['raw_bytes'] = [0]
            with self.subTest(change=change), self.assertRaises(ValueError):
                data.runtime_data(kind, RELEASES[0], catalog)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('pointer_bank_data.py', 'setup_errno_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            shutil.copyfile(data.CATALOG, root / 'inputs' / data.CATALOG.name)
            script = "import sys; sys.path.insert(0,'.'); from setup_errno_data import RELEASES,runtime_data; assert all(len(runtime_data('setup_filename_buffer',r).body)==128 and len(runtime_data('watcom_errno_data',r).body)==68 for r in RELEASES); print('independent setup and errno')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent setup and errno', result.stdout)


if __name__ == '__main__':
    unittest.main()
