"""Published EGA triples, historical levels, stored state and whole-span guards."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import ega_palette_data as data
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class EgaPaletteData(unittest.TestCase):
    def spans(self):
        manifest = json.loads((INPUTS/'source-spans.json').read_text())
        for release,registration in manifest.items():
            span, = (s for s in object_source_spans(registration) if s['source'] == 'ega_palette_data.s')
            yield release,span

    def test_all_three_spans_assemble_without_fixups(self):
        with TemporaryDirectory() as directory:
            for release,span in self.spans():
                body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                self.assertEqual(body,data.initial_rgb_data())
                self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                verify_module_relocations(body,span)
                self.assertEqual(sum(row['size'] for row in module_data_ranges(span,body)),52)

    def test_dac_quantization_brown_and_bright_components(self):
        palette = data.ega_palette()
        colors = [tuple(palette[i:i+3]) for i in range(0,48,3)]
        self.assertEqual(data.initial_rgb_data()[:4],bytes(4))
        self.assertEqual(colors[0],(0,0,0))
        self.assertEqual(colors[6],(171,87,0))
        self.assertEqual(colors[8],(87,87,87))
        self.assertEqual(colors[15],(255,255,255))
        self.assertEqual({component>>2 for component in palette},{0,21,42,63})
        self.assertEqual(set(palette),{0,87,171,255})

    def test_unknown_tails_changed_fields_and_missing_classification_are_rejected(self):
        for release,original in self.spans():
            for change in ('body','tail','origin','binding','missing','fixup'):
                span,body = deepcopy(original),data.initial_rgb_data()
                if change == 'body': body = bytes([body[0]^1])+body[1:]
                elif change == 'tail':
                    span['size'] += 1
                    span['data_ranges'][0]['size'] += 1
                elif change == 'origin': span['offset'] += 4
                elif change == 'binding': span['bindings']['CODE_ORG'] += 4
                elif change == 'missing': span['data_ranges'] = []
                else: span['relocations'] = [[0,7,0,3,1]]
                with self.subTest(release=release,change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)

    def test_generator_needs_no_original_or_published_source_file(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('ega_palette_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script = "import sys; sys.path.insert(0,'.'); from ega_palette_data import *; assert len(initial_rgb_data())==52; print('independent EGA palette')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent EGA palette',result.stdout)


if __name__ == '__main__':
    unittest.main()
