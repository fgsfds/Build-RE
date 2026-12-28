"""Independent 9.5b ownership and failure cases. No historical compiler required."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build_watcom95 as strings
from component_inventory import inventory, replace_owners
from restore import ContextIndex, routine_context
from test_match_objects import record


def example(name=b'strcat_', length=55):
    blob = record(0x96, b'\x05_TEXT\x04CODE')
    blob += record(0x99, b'\x29' + length.to_bytes(4, 'little') + b'\x01\x02\x00')
    blob += record(0xa1, b'\x01' + bytes(4 + length))
    return blob + record(0x91, b'\0\1' + bytes([len(name)]) + name + bytes(5))


class RuntimeStrings(unittest.TestCase):
    def test_closed_ranges_and_replacement_owners(self):
        cat, find = strings.MODULES
        self.assertEqual((cat.raw, cat.end, cat.replaces), (0x85823, 0x8585a, ('catseg.obj', 'strcat.bin')))
        self.assertEqual((find.raw, find.end, find.replaces), (0x8851b, 0x885dd, ('strfind.obj',)))
        rows = []
        for module in (cat, find):
            offsets = [*module.prior, module.end]
            for start, end in zip(offsets, offsets[1:]):
                owner = module.prior[start]
                key = 'object' if owner.endswith('.obj') else 'binary'
                rows.append(dict(raw_offset=start, bytes=end-start, region='CODE', **{key: owner}))
        self.assertEqual(sum(r['bytes'] for r in rows if 'binary' in r), 8)
        result = replace_owners(rows, strings.MODULES, 'Watcom 9.5b')
        self.assertEqual([(r['object'], r['bytes']) for r in result], [('cat95.obj', 55), ('strs95.obj', 194)])
        self.assertTrue(all(r['compiler'] == 'Watcom 9.5b' and r['implementation'] == 'compiler instructions'
                            for r in result))
        for bad in (rows[1:], rows[:-1], [*rows, rows[-1]],
                    [dict(r, binary='wrong.bin') if 'binary' in r else r for r in rows]):
            with self.assertRaises(ValueError):
                replace_owners(bad, strings.MODULES, 'Watcom 9.5b')

    def test_context_excludes_superseded_assembly_slices(self):
        index = ContextIndex()
        for selector in ('strcat_', 'cat95', 'src/runtime/strcat.asm', 'src/runtime/strcat95.c'):
            row = routine_context(selector, index)
            routine = row['enclosing_routine']
            self.assertEqual((routine['compiler_bytes'], routine['assembly_bytes']), (47, 8))
            self.assertEqual([m['object'] for m in row['optional_watcom95']], ['cat95.obj'])
        for selector in ('strfind', 'strstr_', 'strs95.obj'):
            row = routine_context(selector, index)
            self.assertEqual([m['object'] for m in row['optional_watcom95']], ['strs95.obj'])

    def test_require_complete_code_one_public_no_externals_and_identical_markers(self):
        cat = strings.MODULES[0]
        body = example()
        with self.assertRaisesRegex(ValueError, 'inline instructions'):
            strings.bind_pair(cat, body, body + b'\0')
        with self.assertRaisesRegex(ValueError, 'library member'):
            strings.bind_pair(cat, body, body)
        for invalid in (example(b'other_'), example(length=51), body + record(0x8c, b'\x03ext\x00')):
            with self.assertRaises(ValueError):
                strings.bind_pair(cat, invalid, invalid)
        with patch.dict(strings.OBJECTS, {cat.name: sha256(body).hexdigest()}):
            self.assertEqual(strings.bind_pair(cat, body, body), (bytes(55), {}, {}, {}))

    def test_kit_verified_before_dosbox_launch(self):
        with TemporaryDirectory() as tmp, patch.object(strings, 'run_compiler_batch') as run:
            root = Path(tmp)
            (root / 'binw').mkdir()
            for name in strings.PINS:
                (root / name).write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError, '9.5b dependency'):
                strings.compile_pair(root, root, False)
            run.assert_not_called()

    def test_no_credit_for_unverified_or_modified_output(self):
        with TemporaryDirectory() as tmp, patch.object(strings, 'inspect_objects') as inspect:
            root = Path(tmp)
            files = strings.artifacts()
            self.assertEqual(len(set(files)), 6)
            for path in files:
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_bytes(b'placeholder')
            hashes = {path: strings.digest(root / path) for path in files}
            receipt = dict(status='passed', mode='full', whole_image_verified=True,
                           executable_sha256=strings.TARGET_SHA256, artifact_hashes=hashes)
            for bad in (dict(mode='exact'), dict(status='pending'), dict(whole_image_verified=False),
                        dict(artifact_hashes={k: v for k, v in hashes.items() if '/mark/' not in k}),
                        dict(validation_inputs={'old': 'source'})):
                (root / 'validation.json').write_text(json.dumps(dict(receipt, **bad)))
                with self.assertRaisesRegex(ValueError, 'full --watcom95'):
                    strings.inventory_modules(root)
            (root / 'validation.json').write_text(json.dumps(receipt))
            (root / 'wat95/mark/cat95.obj').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'full --watcom95'):
                strings.inventory_modules(root)
            inspect.assert_not_called()

    def test_separate_inventories_require_their_marker_evidence(self):
        with self.assertRaisesRegex(ValueError, 'one validated image'):
            inventory(Path('.'), watcom95=True, watcom100a=True)
        with self.assertRaisesRegex(ValueError, 'marker measurements'):
            inventory(Path('.'), watcom95=True)
