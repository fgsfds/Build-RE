"""Small typed tables, exact binary64 rounding and mandatory data accounting."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
from struct import pack, unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from small_table_data import EXPONENTS, TABLES, integer_binary64, table_bytes
from source_modules import module_data_ranges, verify_module_relocations


class SmallTables(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        names = {row[0] for row in TABLES.values()}
        for release, registration in manifest.items():
            spans = [span for span in object_source_spans(registration) if span['source'] in names]
            self.assertEqual((len(spans), sum(span['size'] for span in spans)), (3, 296))
            yield release, spans

    def test_original_spans_assemble_with_exact_data_and_mode_relocation(self):
        with TemporaryDirectory() as directory:
            for release, spans in self.registrations():
                for span in spans:
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    kind = span['data_ranges'][0]['kind']
                    self.assertEqual(body, table_bytes(kind, span['offset']))
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    if kind == 'ail_pan_graph':
                        self.assertEqual((body[0], body[62], body[63], body[64], body[127]), (0, 124, 128, 128, 128))
                    elif kind == 'watcom_iomode_fields':
                        self.assertEqual(unpack_from('<I', body)[0], 20)
                        self.assertEqual(unpack_from('<5I', body, 4), (1, 2, 2, 3, 2))
                        self.assertEqual(body[24:84], bytes(60))
                        self.assertEqual(unpack_from('<I', body, 84)[0], span['offset'] + 4)
                    else:
                        self.assertEqual(tuple(unpack_from('<h', body, index * 10)[0] for index in range(8)), EXPONENTS)

    def test_fields_origins_and_data_classification_cannot_be_changed(self):
        for release, spans in self.registrations():
            for baseline in spans:
                original = table_bytes(baseline['data_ranges'][0]['kind'], baseline['offset'])
                for change in ('field', 'size', 'origin', 'binding', 'kind', 'classification', 'object'):
                    span, body = deepcopy(baseline), original
                    if change == 'field':
                        body = bytes((body[0] ^ 1,)) + body[1:]
                    elif change == 'size':
                        span['size'] += 1
                    elif change == 'origin':
                        span['offset'] += 1
                    elif change == 'binding':
                        span['bindings']['CODE_ORG'] += 1
                    elif change == 'kind':
                        span['data_ranges'][0]['kind'] = 'raw_bytes'
                    elif change == 'classification':
                        span['data_ranges'].clear()
                    else:
                        span['object'] = 1
                    with self.subTest(source=span['source'], change=change), self.assertRaises(ValueError):
                        module_data_ranges(span, body)

    def test_only_the_one_internal_mode_fixup_is_permitted(self):
        for release, spans in self.registrations():
            for baseline in spans:
                kind = baseline['data_ranges'][0]['kind']
                body = table_bytes(kind, baseline['offset'])
                changes = ('missing', 'duplicate', 'site', 'flags', 'target_object', 'target', 'page') if baseline['relocations'] else ('extra',)
                for change in changes:
                    span = deepcopy(baseline)
                    if change == 'extra':
                        span['relocations'] = [[0, 7, 0, 3, 0, span['offset'] // 4096]]
                    elif change == 'missing':
                        span['relocations'].clear()
                    elif change == 'duplicate':
                        span['relocations'] *= 2
                    else:
                        span['relocations'][0][{'site': 0, 'flags': 2, 'target_object': 3, 'target': 4, 'page': 5}[change]] += 1
                    with self.subTest(source=span['source'], change=change), self.assertRaises(ValueError):
                        verify_module_relocations(body, span)

    def test_integer_rounding_handles_ties_carry_and_independent_model(self):
        for value in (1, 10, 2 ** 53 + 1, 2 ** 53 + 3, 2 ** 54 - 1, *(10 ** exponent for exponent in EXPONENTS)):
            self.assertEqual(integer_binary64(value), pack('<d', float(value)))
        for value in (0, -1, True, 1.0, 2 ** 1024):
            with self.subTest(value_type=type(value)), self.assertRaises(ValueError):
                integer_binary64(value)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(INPUTS.parent / 'small_table_data.py', root / 'small_table_data.py')
            script = "import sys; sys.path.insert(0,'.'); from small_table_data import TABLES,table_bytes; assert sum(len(table_bytes(k,o)) for k,(_,_,p) in TABLES.items() for o in p)==888; print('independent typed tables')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent typed tables', result.stdout)


if __name__ == '__main__':
    unittest.main()
