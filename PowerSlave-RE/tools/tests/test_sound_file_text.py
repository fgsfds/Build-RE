"""Wholly uncovered sound names, exact pointer provenance and portable catalogs."""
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
import sound_file_text as data
from build_powerslave import INPUTS, assemble, select_nasm
from object_sources import object_source_spans
from pointer_bank_data import RELEASES
from source_modules import module_data_ranges, verify_module_relocations


class SoundText(unittest.TestCase):
    def registrations(self):
        manifest = json.loads((INPUTS / 'source-spans.json').read_text())
        for release, registration in manifest.items():
            rows = [span for span in object_source_spans(registration) if span['source'] == 'sound_file_text.s']
            self.assertEqual((len(rows), sum(row['size'] for row in rows)), (5, 54) if release == RELEASES[2] else (4, 45))
            yield release, rows

    def test_original_text_groups_assemble_and_have_no_fixups(self):
        with TemporaryDirectory() as directory:
            for release, rows in self.registrations():
                groups = {group.selector: group for group in data.sound_text(release)}
                for span in rows:
                    body = assemble(select_nasm(), Path(directory), span['source'], **span['bindings'])
                    self.assertEqual(body, groups[span['bindings']['SOUND_TEXT_GROUP']].body)
                    self.assertEqual((len(body), sha256(body).hexdigest()), (span['size'], span['sha256']))
                    verify_module_relocations(body, span)
                    self.assertFalse(span['relocations'])

    def test_text_and_incoming_slots_cannot_be_fabricated(self):
        original = json.loads(data.CATALOG.read_text())
        for change in ('text', 'alias', 'site', 'page', 'owner', 'padding', 'opaque'):
            catalog = deepcopy(original)
            group = catalog['releases'][RELEASES[0]]['groups'][0]
            field = group['fields'][0]
            if change == 'text':
                field['text'] += 'x'
            elif change == 'alias':
                field['symbol'] = 'sound_file_unknown'
            elif change == 'site':
                field['incoming'][0]['site'] += 4
            elif change == 'page':
                field['incoming'][0]['page'] += 1
            elif change == 'owner':
                field['owner'] = 'other.c'
            elif change == 'padding':
                group['size'] += 1
            else:
                field['raw_bytes'] = [0]
            with self.subTest(change=change), self.assertRaises(ValueError):
                data.sound_text(RELEASES[0], catalog)
        for release, rows in self.registrations():
            baseline = rows[0]
            group = next(group for group in data.sound_text(release) if group.selector == baseline['bindings']['SOUND_TEXT_GROUP'])
            for change in ('relocation', 'extent', 'origin', 'classification', 'field'):
                span, body = deepcopy(baseline), group.body
                if change == 'relocation':
                    span['relocations'] = [[0, 7, 0, 3, 0, span['offset'] // 4096]]
                elif change == 'extent':
                    span['size'] += 1
                elif change == 'origin':
                    span['offset'] += 1
                elif change == 'classification':
                    span['data_ranges'].clear()
                else:
                    body = b'X' + body[1:]
                with self.subTest(change=change), self.assertRaises(ValueError):
                    module_data_ranges(span, body)

    def test_isolated_models_accept_repository_and_windows_line_endings(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'inputs').mkdir()
            for name in ('pointer_bank_data.py', 'sound_file_data.py', 'sound_file_text.py'):
                shutil.copyfile(INPUTS.parent / name, root / name)
            for name in ('sound-files.json', 'sound-file-text.json'):
                shutil.copyfile(INPUTS / name, root / 'inputs' / name)
            script = "import sys; sys.path.insert(0,'.'); from pointer_bank_data import RELEASES; from sound_file_text import sound_text; assert [sum(len(g.body) for g in sound_text(r)) for r in RELEASES]==[45,45,54]; print('independent sound text')"
            for ending in ('\n', '\r\n'):
                text = (INPUTS / 'sound-files.json').read_text(encoding='ascii')
                (root / 'inputs/sound-files.json').write_bytes(text.replace('\n', ending).encode('ascii'))
                result = subprocess.run([sys.executable, '-B', '-I', '-c', script], cwd=root, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('independent sound text', result.stdout)


if __name__ == '__main__':
    unittest.main()
