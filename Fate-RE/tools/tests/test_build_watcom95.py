"""Independent 9.5b ownership and failure cases. No historical compiler required."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build_watcom95 as runtime
from component_inventory import inventory, replace_owners
from restore import ContextIndex, routine_context
from test_match_objects import record


def example(name=b'strcat_', length=55):
    blob = record(0x96, b'\x05_TEXT\x04CODE')
    blob += record(0x99, b'\x29' + length.to_bytes(4, 'little') + b'\x01\x02\x00')
    blob += record(0xa1, b'\x01' + bytes(4 + length))
    return blob + record(0x91, b'\0\1' + bytes([len(name)]) + name + bytes(5))


class RuntimeObjects(unittest.TestCase):
    def test_closed_ranges_and_replacement_owners(self):
        cat, find = runtime.MODULES[:2]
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
        result = replace_owners(rows, (cat, find), 'Watcom 9.5b')
        self.assertEqual([(r['object'], r['bytes']) for r in result], [('cat95.obj', 55), ('strs95.obj', 194)])
        self.assertTrue(all(r['compiler'] == 'Watcom 9.5b' and r['implementation'] == 'compiler instructions'
                            for r in result))
        for bad in (rows[1:], rows[:-1], [*rows, rows[-1]],
                    [dict(r, binary='wrong.bin') if 'binary' in r else r for r in rows]):
            with self.assertRaises(ValueError):
                replace_owners(bad, (cat, find), 'Watcom 9.5b')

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
        cat = runtime.MODULES[0]
        body = example()
        with self.assertRaisesRegex(ValueError, 'inline instructions'):
            runtime.bind_pair(cat, body, body + b'\0')
        with self.assertRaisesRegex(ValueError, 'library member'):
            runtime.bind_pair(cat, body, body)
        for invalid in (example(b'other_'), example(length=51), body + record(0x8c, b'\x03ext\x00')):
            with self.assertRaises(ValueError):
                runtime.bind_pair(cat, invalid, invalid)
        with patch.dict(runtime.OBJECTS, {cat.name: sha256(body).hexdigest()}):
            self.assertEqual(runtime.bind_pair(cat, body, body), (bytes(55), {}, {}, {}))

    def test_writer_preserves_helpers_and_compiles_the_buffer_store(self):
        from check_dos_write import WRITE, WRITE95
        from verify_c_leaf import FUNCTION_ADDRESSES
        writer = runtime.MODULES[2]
        self.assertEqual((writer.raw, writer.instructions, writer.replaces), (WRITE.raw, 465, ('rtwrite.obj',)))
        self.assertEqual([(site, FUNCTION_ADDRESSES[name]) for site, name in WRITE.calls],
                         [(site, FUNCTION_ADDRESSES[name]) for site, name in WRITE95.calls])
        self.assertEqual(tuple(dict.fromkeys(name for _, name in WRITE95.calls)), writer.calls)
        self.assertTrue(writer.target_frame)
        spans = [dict(region='CODE', raw_offset=writer.raw, bytes=writer.instructions, object=writer.name)]
        rows = replace_owners(spans, [writer], 'Watcom 9.5b')
        inline = [(r['raw_offset'] - writer.raw, r['bytes']) for r in rows
                  if r['implementation'] == 'inline assembly']
        self.assertEqual(inline, [(75, 8), (129, 6), (217, 2), (275, 6), (365, 6), (415, 6)])
        self.assertEqual(sum(r['bytes'] for r in rows if r['implementation'] == 'compiler instructions'), 431)
        for selector in ('rtwrite', 'write_', 'src/runtime/write_descriptor.c'):
            row = routine_context(selector)
            self.assertEqual([m['object'] for m in row['optional_watcom95']], ['rtwrite.obj'])

    def test_scroll_replaces_all_three_regions_and_compiles_the_esp_store(self):
        scroll = runtime.MODULES[3]
        self.assertEqual((scroll.raw, scroll.end, scroll.replaces), (0x94bcf, 0x94fa9, ('txtscrl.obj',)))
        self.assertTrue(scroll.target_frame and scroll.private_entries)
        self.assertEqual(scroll.regions, ((0, 455, '_ScrollWindow_'), (455, 760, 'GrShift_'),
                                         (760, 986, 'TxtShift_')))
        spans = [dict(region='CODE', object=scroll.name, raw_offset=scroll.raw + lo, bytes=hi-lo)
                 for lo, hi, _ in scroll.regions]
        self.assertEqual(scroll.prior, {r['raw_offset']: scroll.name for r in spans})
        owners = replace_owners(spans, (scroll,), 'Watcom 9.5b')
        self.assertEqual([(r['raw_offset'] - scroll.raw, r['bytes'], r['implementation']) for r in owners],
                         [(0, 534, 'compiler instructions'), (534, 2, 'inline assembly'),
                          (536, 450, 'compiler instructions')])
        with self.assertRaises(ValueError):
            replace_owners(spans[1:], (scroll,), 'Watcom 9.5b')
        index = ContextIndex()
        for selector in ('txtscrl', 'src/runtime/txtscrl.c', '_ScrollWindow_', 'GrShift_', 'TxtShift_'):
            context = routine_context(selector, index)
            selected, = context['optional_watcom95']
            self.assertEqual({r['symbol'] for r in context['routines']}, set(selected['functions']))
            self.assertEqual(selected['object'], scroll.name)
            self.assertEqual(selected['functions'], [s for _, _, s in scroll.regions])

    def test_scroll_rejects_marker_drift_across_private_boundaries(self):
        scroll = runtime.MODULES[3]
        first = (455, 0, [], [], 0)
        graphics = (305, 2, [(79, 81)], [], 1)
        text = (226, 0, [], [], 0)
        for results in ((first, (305, 2, [(80, 82)], [], 1), text),
                        (first, (305, 5, [(79, 84)], [], 1), text),
                        ((454, 0, [], [], 0), graphics, text),
                        (first, graphics, (226, 0, [], [], 1)),
                        (first, (305, 0, [], [], 0), (226, 2, [(79, 81)], [], 1))):
            with patch('compare_watcom_markers.compare', side_effect=results):
                with self.assertRaisesRegex(ValueError, 'inline instructions'):
                    runtime.bind_pair(scroll, b'ordinary', b'marker')

    def test_wrong_marker_site_fails_even_with_unchanged_total(self):
        writer = runtime.MODULES[2]
        moved = [(76, 84), *writer.inline_ranges[1:]]
        for result in ((465, 34, moved, [], 6), (465, 34, writer.inline_ranges, [], 7)):
            with patch('compare_watcom_markers.compare', return_value=result):
                with self.assertRaisesRegex(ValueError, 'inline instructions'):
                    runtime.bind_pair(writer, b'ordinary', b'marker')

    def test_kit_verified_before_dosbox_launch(self):
        with TemporaryDirectory() as tmp, patch.object(runtime, 'run_compiler_batch') as run:
            root = Path(tmp)
            (root / 'binw').mkdir()
            for name in runtime.PINS:
                (root / name).write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError, '9.5b dependency'):
                runtime.compile_pair(root, root, False)
            run.assert_not_called()

    def test_no_credit_for_unverified_or_modified_output(self):
        with TemporaryDirectory() as tmp, patch.object(runtime, 'inspect_objects') as inspect:
            root = Path(tmp)
            files = runtime.artifacts()
            self.assertEqual(len(set(files)), 10)
            for path in files:
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_bytes(b'placeholder')
            hashes = {path: runtime.digest(root / path) for path in files}
            receipt = dict(status='passed', mode='full', whole_image_verified=True,
                           executable_sha256=runtime.TARGET_SHA256, artifact_hashes=hashes)
            for bad in (dict(mode='exact'), dict(status='pending'), dict(whole_image_verified=False),
                        dict(artifact_hashes={k: v for k, v in hashes.items() if '/mark/' not in k}),
                        dict(validation_inputs={'old': 'source'})):
                (root / 'validation.json').write_text(json.dumps(dict(receipt, **bad)))
                with self.assertRaisesRegex(ValueError, 'full --watcom95'):
                    runtime.inventory_modules(root)
            (root / 'validation.json').write_text(json.dumps(receipt))
            (root / 'wat95/mark/cat95.obj').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'full --watcom95'):
                runtime.inventory_modules(root)
            inspect.assert_not_called()

    def test_separate_inventories_require_their_marker_evidence(self):
        with self.assertRaisesRegex(ValueError, 'one validated image'):
            inventory(Path('.'), watcom95=True, watcom100a=True)
        with self.assertRaisesRegex(ValueError, 'marker measurements'):
            inventory(Path('.'), watcom95=True)
