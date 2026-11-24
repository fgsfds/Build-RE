"""Bounded prefixes, fixed-copy label, original pins and isolated generation."""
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
from command_literal_data import fields, RELEASES, TERMINATED
from object_sources import object_source_spans
from source_modules import module_data_ranges, verify_module_relocations


class CommandLiteralData(unittest.TestCase):
    def spans(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            spans = [s for s in object_source_spans(registration) if s['source'] == 'command_literals.s']
            self.assertEqual((len(spans), sum(s['size'] for s in spans)),
                             (4, 17) if release == RELEASES[1] else (3, 10))
            for span in spans:
                yield release, span, fields(release)[span['data_ranges'][0]['field']]

    def test_all_ten_original_fields_assemble_with_exact_consumed_extents(self):
        with TemporaryDirectory() as directory:
            for release, span, model in self.spans():
                body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                self.assertEqual(body, model.body)
                self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                if model.selector in TERMINATED:
                    self.assertEqual(body, b'PAUSED\0')
                else:
                    self.assertNotIn(b'\0', body)
                    self.assertEqual(len(body), (4, 4, 2)[model.selector])
                verify_module_relocations(body, span)
                self.assertEqual(module_data_ranges(span, body), span['data_ranges'])

    def test_nuls_tails_bad_selectors_bindings_and_fixups_are_rejected(self):
        for release, original, model in self.spans():
            for change in ('body', 'nul', 'origin', 'selector', 'boolean', 'binding_boolean',
                           'tail', 'kind', 'missing', 'fixup', 'release'):
                span = deepcopy(original)
                body = model.body
                row = span['data_ranges'][0]
                if change == 'body': body = bytes([body[0] ^ 1]) + body[1:]
                elif change == 'nul': body += b'\0'
                elif change == 'origin': span['offset'] += 1
                elif change == 'selector': row['field'] = 99
                elif change == 'boolean': row['field'] = True
                elif change == 'binding_boolean': span['bindings']['COMMAND_LITERAL_FIELD'] = bool(row['field'])
                elif change == 'tail': span['size'] += 1; row['size'] += 1
                elif change == 'kind': row['kind'] = 'zero_alignment'
                elif change == 'missing': span['data_ranges'] = []
                elif change == 'fixup': span['relocations'] = [[0, 7, 0, 3, 1]]
                else: row['release'] = RELEASES[(RELEASES.index(release) + 1) % len(RELEASES)]
                with self.subTest(release=release, selector=model.selector, change=change), self.assertRaises(ValueError):
                    module_data_ranges(span, body)
            mapped = deepcopy(original)
            mapped['object_relative_offset'] = mapped['offset']
            mapped['offset'] += 4096
            self.assertEqual(module_data_ranges(mapped, model.body), original['data_ranges'])
            mapped['offset'] += 1
            with self.assertRaises(ValueError): module_data_ranges(mapped, model.body)

    def test_models_generate_without_originals_catalogs_or_assembly(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('command_literal_data.py', 'pointer_bank_data.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            script = "import sys;sys.path.insert(0,'.');from command_literal_data import *;assert [sum(len(f.body) for f in fields(r).values()) for r in RELEASES]==[10,17,10];assert 3 not in fields(RELEASES[0]);assert 3 not in fields(RELEASES[2]);print('independent command literals')"
            result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('independent command literals', result.stdout)


if __name__ == '__main__': unittest.main()
