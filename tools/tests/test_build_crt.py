"""Check the runtime assembly against both independent EPB placements."""
from dataclasses import replace
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_crt as crt
import build_epb
from link_omf import INPUTS, link_section, load_module, omf_key
import restoration_coverage as coverage
from restore import context_lookup


class RuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
        cls.versions = json.loads((INPUTS / 'versions.json').read_bytes())
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        cls.modules = crt.assemble(nasm, Path(tmp.name))

    def test_every_placement_and_record_in_original_order(self):
        lookup = context_lookup(True)
        for target, version in self.versions.items():
            objects = version['objects']
            replacements = {}
            keys, storage = crt.bind(self.modules, self.manifest, target, objects, replacements)
            self.assertEqual(len(keys), len(crt.SOURCES))
            self.assertEqual([s.name for s in storage], ['chipd32 DATA32'])
            for name, source in crt.SOURCES.items():
                with self.subTest(target=target, member=name):
                    row, = lookup(name)['omf_targets'][target]
                    self.assertEqual(row['source_path'], source)
                    self.assertEqual(keys[omf_key(row)], name)
                    native = load_module(INPUTS / 'omf' / row['input']['file'], row['sha256'])
                    code, sites = link_section(row, native, objects)
                    records = tuple((p - row['address'], *args) for p, args in sites.items())
                    self.assertEqual(replacements[omf_key(row)], (code, records))
            with self.assertRaisesRegex(ValueError, 'Duplicate runtime'):
                crt.bind(self.modules, self.manifest, target, objects, replacements)

    def test_symbol_frame_and_group_drift_are_fatal(self):
        blob, _ = self.modules['set386']
        (sections, entries, externals, fixups), publics, layout = crt.inspect_module(blob)
        self.assertIn(('group', 'DGROUP', (2,)), layout)
        first, = fixups
        forged = [replace(first, relative=not first.relative)]
        original = crt.inspect_module
        for damaged in [
            ((sections, entries, externals, forged), publics, layout),
            ((sections, entries, externals, fixups), [], layout),
            ((sections, entries, externals, fixups), publics, layout[:-1]),
        ]:
            with patch.object(crt, 'inspect_module', side_effect=lambda data:
                              damaged if data is blob else original(data)):
                with self.assertRaisesRegex(ValueError, 'set386 OMF'):
                    crt.bind(self.modules, self.manifest, 'update', self.versions['update']['objects'], {})

    def test_division_table_is_linked_from_the_assembled_member(self):
        for target, version in self.versions.items():
            objects = version['objects']
            row = crt.placement(self.manifest, target, 'chipd32')
            code_start = row['address'] - objects[row['object'] - 1][1]
            _, (span,) = crt.bind(self.modules, self.manifest, target, objects, {})
            self.assertEqual(len(span.payload), 284)
            self.assertEqual([r[0] for r in span.fixups], list(range(28, 284, 4)))
            for site, kind, flags, obj, address in span.fixups:
                self.assertEqual((kind, flags, obj), (7, 16, row['object']))
                self.assertTrue(code_start <= address < code_start + row['size'])
                self.assertEqual(span.payload[site:site + 4], address.to_bytes(4, 'little'))
            end = (sum(o[4] for o in objects) - 1) * build_epb.PAGE + version['lastPage']
            stored = build_epb.initialized_tail(span, end)
            self.assertEqual(stored.payload + b'\0', span.payload)
            self.assertEqual(stored.fixups, span.fixups)
            with self.assertRaisesRegex(ValueError, 'final LE page'):
                build_epb.initialized_tail(replace(span, payload=stored.payload + b'\1'), end)
            with self.assertRaisesRegex(ValueError, 'final LE page'):
                build_epb.initialized_tail(span, end - 1)

    def test_division_private_names_visibility_and_operand_order_are_checked(self):
        blob, listing = self.modules['chipd32']
        original = crt.inspect_module(blob)
        (sections, labels, externals, fixups), publics, layout = original
        identity = crt.division_identity(original, listing)
        self.assertEqual(len(identity[1]) - len(publics), 3)
        self.assertEqual(len(fixups), 71)
        # NASM emits the 64 DATA32 fields after all seven CODE fields.
        changed = [*fixups[:-2], fixups[-1], fixups[-2]]
        altered = (sections, labels, externals, changed), publics, layout
        self.assertNotEqual(crt.division_identity(altered, listing), identity)
        self.assertNotEqual(crt.division_identity((original[0], publics[1:], layout), listing), identity)
        with TemporaryDirectory() as tmp:
            bad = Path(tmp) / 'wrong.lst'
            bad.write_text(listing.read_text().replace('__fdivp_sti_st:', 'unrelated:'))
            with self.assertRaisesRegex(ValueError, 'private procedure'):
                crt.division_identity(original, bad)

    def test_exclude_decimal_powers_and_skipped_fill_gap(self):
        with patch.object(crt, 'assemble', return_value=self.modules):
            _, counts = coverage.runtime_audit(None, None, self.manifest, self.versions)
        self.assertEqual(counts['__stos'], {'assembly': 157, 'data_or_padding': 6})
        self.assertEqual(counts['i64ts386'], {'assembly': 278, 'data_or_padding': 176})
        self.assertEqual(counts['intxa386'], {'assembly': 990})
        self.assertEqual(counts['emu387'], {'assembly': 11136, 'data_or_padding': 1702})
        self.assertEqual(counts['dosinite'], {'assembly': 603})
        self.assertEqual(counts['chipd32'], {'assembly': 1820})
        self.assertEqual(sum(c['assembly'] for c in counts.values()), 16179)

    def test_emulator_operand_identity_keeps_frames_targets_and_order(self):
        blob, _ = self.modules['emu387']
        candidate = crt.inspect_module(blob)
        (sections, labels, externals, fixups), publics, layout = candidate
        identity = crt.emulator_identity(candidate)
        self.assertEqual(len(fixups), 692)
        self.assertEqual(sum(f.relative for f in fixups), 292)
        first = fixups[0]
        for changed in (replace(first, displacement=first.displacement + 1),
                        replace(first, relative=True), replace(first, frame=(1, 1)),
                        replace(first, target=(0, 1))):
            altered = (sections, labels, externals, [changed, *fixups[1:]])
            self.assertNotEqual(identity, crt.emulator_identity((altered, publics, layout)))
        for invalid in ([first, first], [fixups[1], first], [replace(first, segment=1)],
                        [replace(first, width=2)], [replace(first, offset=12836)]):
            with self.assertRaisesRegex(ValueError, 'fixup range'):
                crt.emulator_identity(((sections, labels, externals, invalid), publics, layout))
        # Neither the comparison view nor the linker may edit source operands.
        self.assertEqual(candidate, crt.inspect_module(blob))
