"""Published item records, signed DOS widths and complete original span pins."""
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
import item_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class ItemData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            rows = [span for span in object_source_spans(registration) if span['source'] == 'item_data.s']
            self.assertEqual(len(rows), 1)
            yield release, rows[0]

    def test_original_item_contributions_assemble_for_all_releases(self):
        body = data.item_data()
        self.assertEqual((len(body), sha256(body).hexdigest()), (256, data.SHA256))
        self.assertEqual(unpack_from('<hh', body), (-1, 32))
        self.assertEqual(unpack_from('<8h', body, 240), (500, 1000, 100, 500, 400, 200, 700, 0))
        with TemporaryDirectory() as directory:
            for release, span in self.registrations():
                code = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                self.assertEqual(code, body)
                self.assertEqual(span['sha256'], data.SHA256)
                verify_module_relocations(code, span)
                self.assertEqual(sum(row['size'] for row in span['data_ranges']), 256)

    def test_published_initializer_schema_and_dos_field_layout_are_pinned(self):
        original = json.loads(data.CATALOG.read_text())
        for change in ('row_count', 'index', 'width', 'value', 'magic_count', 'magic_index', 'license', 'opaque'):
            catalog = deepcopy(original)
            if change == 'row_count':
                catalog['animation']['rows'].pop()
            elif change == 'index':
                catalog['animation']['rows'][0]['sprite_status'] += 1
            elif change == 'width':
                catalog['animation']['fields'][0]['type'] = 'int32'
            elif change == 'value':
                catalog['animation']['rows'][0]['repeat'] += 1
            elif change == 'magic_count':
                catalog['magic']['entries'].pop()
            elif change == 'magic_index':
                catalog['magic']['entries'][0]['index'] += 1
            elif change == 'license':
                catalog['upstream']['license'] = 'unknown'
            else:
                catalog['animation']['rows'][0]['raw_bytes'] = [0]
            with self.subTest(change=change), self.assertRaises(ValueError):
                data.item_data(catalog)

    def test_fields_cannot_gain_fixups_padding_or_instruction_credit(self):
        for release, original in self.registrations():
            for change in ('relocation', 'extent', 'origin', 'object', 'binding', 'classification', 'missing_cost', 'field'):
                span, code = deepcopy(original), data.item_data()
                if change == 'relocation':
                    span['relocations'] = [[0, 7, 0, 3, 0, span['offset'] // 4096]]
                elif change == 'extent':
                    span['size'] += 2
                elif change == 'origin':
                    span['offset'] += 1
                elif change == 'object':
                    span['object'] = 1
                elif change == 'binding':
                    span['bindings']['CODE_ORG'] += 1
                elif change == 'classification':
                    span['data_ranges'].clear()
                elif change == 'missing_cost':
                    span['data_ranges'].pop()
                else:
                    code = code[:-1] + b'\1'
                with self.subTest(change=change), self.assertRaises(ValueError):
                    module_data_ranges(span, code)

    def test_typed_initializers_need_no_original_or_upstream_checkout(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('item_data.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            shutil.copyfile(data.CATALOG, root / 'inputs' / data.CATALOG.name)
            script = "import sys; sys.path.insert(0,'.'); import item_data as d; assert len(d.item_data())==256; print('independent item fields')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent item fields', result.stdout)


if __name__ == '__main__':
    unittest.main()
