"""Named PCX fields, palette semantics and the independent original pin."""
from copy import deepcopy
from hashlib import sha1, sha256
import json
from pathlib import Path
import shutil
from struct import unpack_from
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pcx_capture_data as data
from build_powerslave import INPUTS, ROOT, assemble, select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class PcxCapture(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [span for span in object_source_spans(registration) if span['source'] == 'pcx_capture_data.s']
            self.assertEqual(len(spans), 1)
            yield release, spans[0]

    def test_all_three_sources_match_the_original_typed_span(self):
        body = data.capture_bytes()
        self.assertEqual((len(body), sha256(body).hexdigest()), (176, data.SHA256))
        with TemporaryDirectory() as directory:
            for release, span in self.registrations():
                code = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                self.assertEqual(code, body)
                self.assertEqual(span['sha256'], data.SHA256)
                verify_module_relocations(code, span)
                self.assertEqual(sum(row['size'] for row in span['data_ranges']), 176)

    def test_file_format_and_rgb_semantics(self):
        header = data.header_bytes()
        self.assertEqual(header[:4], bytes((10, 5, 1, 8)))
        self.assertEqual(unpack_from('<6H', header, 4), (0, 0, 319, 199, 320, 200))
        self.assertEqual(header[16:64], bytes(value * 8 for value in range(16) for _ in range(3)))
        self.assertEqual(unpack_from('<2B4H', header, 64), (0, 1, 320, 0, 0, 0))
        self.assertEqual(header[74:], bytes(54))
        palette = data.palette_bytes()
        self.assertEqual(palette[6 * 3:7 * 3], bytes((42, 21, 0)))
        self.assertEqual(palette[8 * 3:9 * 3], bytes((21, 21, 21)))
        self.assertEqual(palette[-3:], bytes((63, 63, 63)))
        self.assertLessEqual(max(palette), 63)

    def test_no_relocations_fabricated_padding_or_instruction_credit(self):
        for release, original in self.registrations():
            for change in ('field', 'reserved', 'palette', 'relocation', 'extent', 'origin', 'binding', 'classification', 'missing_palette'):
                span, body = deepcopy(original), data.capture_bytes()
                if change in ('field', 'reserved', 'palette'):
                    site = {'field': 4, 'reserved': 74, 'palette': 128 + 19}[change]
                    body = body[:site] + bytes((body[site] ^ 1,)) + body[site + 1:]
                elif change == 'relocation':
                    span['relocations'] = [[0, 7, 0, 3, 0, span['offset'] // 4096]]
                elif change == 'extent':
                    span['size'] += 1
                elif change == 'origin':
                    span['offset'] += 1
                elif change == 'binding':
                    span['bindings']['CODE_ORG'] += 1
                elif change == 'classification':
                    span['data_ranges'].clear()
                else:
                    span['data_ranges'].pop()
                with self.subTest(change=change), self.assertRaises(ValueError):
                    module_data_ranges(span, body)

    def test_standalone_model_and_preserved_build_license(self):
        license_bytes = (ROOT / 'licenses/BUILDLIC.TXT').read_bytes()
        self.assertEqual(sha1(b'blob ' + str(len(license_bytes)).encode() + b'\0' + license_bytes).hexdigest(),
                         '939a6f443528a0997a363cef99016533f8fe23c8')
        with TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(INPUTS.parent / 'pcx_capture_data.py', root / 'pcx_capture_data.py')
            script = "import sys; sys.path.insert(0,'.'); import pcx_capture_data as d; assert len(d.capture_bytes())==176; print('independent screenshot fields')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent screenshot fields', result.stdout)


if __name__ == '__main__':
    unittest.main()
