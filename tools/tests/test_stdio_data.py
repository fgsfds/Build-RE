"""Historical FILE widths, full contribution pins and the single BSS fixup."""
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
import stdio_data as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class StdioData(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            rows = [row for row in object_source_spans(registration) if row['source'] == 'watcom_stdio.s']
            self.assertEqual(len(rows), 1)
            yield release, rows[0]

    def test_historical_fields_assemble_to_all_three_original_pins(self):
        with TemporaryDirectory() as directory:
            for release, span in self.registrations():
                model = data.stdio_data(release)
                body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                self.assertEqual(body, model.body)
                self.assertEqual((len(body), sha256(body).hexdigest()), (532, data.PINS[release][2]))
                verify_module_relocations(body, span)
                for handle, flags in enumerate((1, 2, 2, 3, 2)):
                    self.assertEqual(unpack_from(data.FILE_FORMAT, body, handle * 26), (0, 0, 0, flags, handle, 0, 0))
                self.assertEqual(body[5 * 26:20 * 26], bytes(15 * 26))
                self.assertEqual(body[520], ord('a'))
                self.assertEqual(unpack_from('<I', body, 521)[0], 0x100)
                self.assertEqual(unpack_from('<I', body, 525)[0], model.open_streams)
                self.assertEqual(body[529:], bytes(3))

    def test_extent_fields_and_alignment_cannot_be_changed_or_reclassified(self):
        for release, baseline in self.registrations():
            body = data.stdio_data(release).body
            for change in ('extent', 'origin', 'object', 'binding', 'field', 'alignment', 'missing_alignment', 'kind'):
                span, candidate = deepcopy(baseline), body
                if change == 'extent':
                    span['size'] -= 1
                elif change == 'origin':
                    span['offset'] += 1
                elif change == 'object':
                    span['object'] = 1
                elif change == 'binding':
                    span['bindings']['OPEN_STREAMS'] += 4
                elif change == 'field':
                    candidate = body[:12] + bytes((body[12] ^ 1,)) + body[13:]
                elif change == 'alignment':
                    candidate = body[:-1] + b'\1'
                elif change == 'missing_alignment':
                    span['data_ranges'].pop()
                else:
                    span['data_ranges'][0]['kind'] = 'opaque_data'
                with self.subTest(release=release, change=change), self.assertRaises(ValueError):
                    module_data_ranges(span, candidate)

    def test_force_relocation_is_exact_and_mandatory(self):
        for release, baseline in self.registrations():
            for change in ('missing', 'duplicate', 'site', 'kind', 'flags', 'target_object', 'target', 'page'):
                span = deepcopy(baseline)
                if change == 'missing':
                    span['relocations'].clear()
                elif change == 'duplicate':
                    span['relocations'] *= 2
                else:
                    index = {'site': 0, 'kind': 1, 'flags': 2, 'target_object': 3, 'target': 4, 'page': 5}[change]
                    span['relocations'][0][index] += 1
                with self.subTest(release=release, change=change), self.assertRaises(ValueError):
                    verify_module_relocations(data.stdio_data(release).body, span)

    def test_typed_model_needs_no_original_or_upstream_tree(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(INPUTS.parent / 'stdio_data.py', root / 'stdio_data.py')
            script = "import sys; sys.path.insert(0,'.'); import stdio_data as d; assert all(len(d.stdio_data(r).body)==532 for r in d.PINS); print('independent stdio model')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent stdio model', result.stdout)
        with self.assertRaises(ValueError):
            data.stdio_data('unknown')


if __name__ == '__main__':
    unittest.main()
