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
            keys = crt.bind(self.modules, self.manifest, target, objects, replacements)
            self.assertEqual(len(keys), len(crt.SOURCES))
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

    def test_exclude_decimal_powers_and_skipped_fill_gap(self):
        with patch.object(crt, 'assemble', return_value=self.modules):
            _, counts = coverage.runtime_audit(None, None, self.manifest, self.versions)
        self.assertEqual(counts['__stos'], {'assembly': 157, 'data_or_padding': 6})
        self.assertEqual(counts['i64ts386'], {'assembly': 278, 'data_or_padding': 176})
        self.assertEqual(counts['intxa386'], {'assembly': 990})
        self.assertEqual(sum(c['assembly'] for c in counts.values()), 2437)
