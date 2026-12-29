"""Gradient pointer aliases, tint state, precise LE pages and independence."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
from struct import unpack
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import light_palette_data as data
from build_powerslave import INPUTS,assemble,select_nasm
from object_sources import object_source_spans
from source_modules import module_data_ranges,verify_module_relocations


class LightPaletteData(unittest.TestCase):
    def spans(self):
        manifest = json.loads((INPUTS/'source-spans.json').read_text())
        for release,registration in manifest.items():
            span, = (s for s in object_source_spans(registration) if s['source'] == 'light_palette_data.s')
            yield release,span

    def test_all_three_spans_assemble_with_original_fixups(self):
        with TemporaryDirectory() as directory:
            for release,span in self.spans():
                body = assemble(select_nasm(),Path(directory),span['source'],**span['bindings'])
                self.assertEqual(body,data.palette_fields(release).body)
                self.assertEqual((len(body),sha256(body).hexdigest()),(span['size'],span['sha256']))
                verify_module_relocations(body,span)
                self.assertEqual(sum(row['size'] for row in module_data_ranges(span,body)),60)

    def test_repeated_filename_aliases_and_three_signed_tints(self):
        for release in data.RELEASES:
            model = data.palette_fields(release)
            pointers = unpack('<12I',model.body[:48])
            self.assertEqual(pointers[:5],pointers[7:])
            self.assertEqual(len(set(pointers)),7)
            self.assertEqual(unpack('<3i',model.body[48:]),(0,0,0))
            self.assertEqual(len(model.bindings),8)

    def test_fields_tails_bindings_and_classification_are_pinned(self):
        for release,original in self.spans():
            for change in ('body','tail','origin','binding','missing'):
                span,body = deepcopy(original),data.palette_fields(release).body
                if change == 'body': body = bytes([body[0]^1])+body[1:]
                elif change == 'tail': span['size'] += 4
                elif change == 'origin': span['offset'] += 4
                elif change == 'binding': span['bindings']['GRAD_normal_rmp'] += 1
                else: span['data_ranges'] = []
                with self.subTest(release=release,change=change),self.assertRaises(ValueError):
                    module_data_ranges(span,body)

    def test_every_descriptor_field_and_page_mapping_is_exact(self):
        for release,original in self.spans():
            body = data.palette_fields(release).body
            for record in range(12):
                for field in range(6):
                    span = deepcopy(original)
                    span['relocations'][record][field] += 1
                    with self.subTest(release=release,record=record,field=field),self.assertRaises(ValueError):
                        module_data_ranges(span,body)
            short = deepcopy(original)
            short['relocations'][0].pop()
            with self.assertRaises(ValueError): module_data_ranges(short,body)
            mapped = deepcopy(original)
            mapped['object_relative_offset'] = mapped['offset']
            mapped['offset'] += 2*4096
            for record in mapped['relocations']: record[5] += 2
            self.assertEqual(module_data_ranges(mapped,body),original['data_ranges'])
            mapped['relocations'][0][5] -= 1
            with self.assertRaises(ValueError): module_data_ranges(mapped,body)

    def test_model_needs_no_catalog_assembly_or_original(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('light_palette_data.py','pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent/name,root/name)
            script = "import sys; sys.path.insert(0,'.'); from light_palette_data import *; assert all(len(palette_fields(r).body)==60 for r in RELEASES); print('independent gradient pointers')"
            result = subprocess.run([sys.executable,'-B','-I','-c',script],cwd=root,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn('independent gradient pointers',result.stdout)


if __name__ == '__main__':
    unittest.main()
