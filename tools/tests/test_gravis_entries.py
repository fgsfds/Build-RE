"""Gravis startup DATA must remain eight genuine relocatable contributions."""
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
from struct import unpack_from
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_epb
import gravis_entries as entries
from link_omf import INPUTS, omf_key


class GravisEntriesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
        cls.versions = json.loads((INPUTS / 'versions.json').read_bytes())
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        cls.modules = entries.assemble(nasm, Path(tmp.name))

    def link(self, target, modules=None, manifest=None):
        return entries.bind(modules or self.modules, manifest or self.manifest,
                            target, self.versions[target]['objects'], {})

    def test_priority_order_and_loader_records(self):
        for target in self.versions:
            flags, table = self.link(target)
            self.assertEqual(flags.payload, bytes(16))
            self.assertEqual(flags.fixups, ())
            self.assertEqual(table.payload[::6], bytes(8))
            self.assertEqual(table.payload[1::6], bytes([1, 0, 3, 0, 2, 0, 0, 0]))
            self.assertEqual(len(table.fixups), 8)
            for i, (site, kind, width, owner, offset) in enumerate(table.fixups):
                self.assertEqual((site, kind, width, owner), (6 * i + 2, 7, 16, 1))
                self.assertEqual(unpack_from('<I', table.payload, site)[0], offset)

    def test_reordered_members_and_duplicate_writers_fail(self):
        modules = dict(self.modules, wtimer=self.modules['wdigital'])
        with self.assertRaisesRegex(ValueError, 'state order'):
            self.link('update', modules)
        m = deepcopy(self.manifest)
        rows = m['targets']['update']
        rows.append(next(r for r in rows if '_dig_init_data' in r['bindings']))
        with self.assertRaisesRegex(ValueError, 'one importer'):
            self.link('update', manifest=m)

    def test_callback_must_use_target_frame_with_no_addend(self):
        blob = self.modules['wdigital'][0]
        (sections, labels, imports, fixups), public, layout = entries.inspect_module(blob)
        for change in (dict(displacement=1), dict(frame=(1, 1)), dict(relative=True),
                       dict(segment=1), dict(offset=1), dict(target=(0, 1))):
            module = (sections, labels, imports, [replace(fixups[0], **change)])
            with patch.object(entries, 'inspect_module', return_value=(module, public, layout)):
                with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'operand'):
                    entries.entry(blob)

    def test_selected_source_cannot_fall_back_to_reference_publics(self):
        rows = self.manifest['targets']['update']
        writer = next(r for r in rows if '_gf1_mem_init_data' in r['bindings'])
        path = INPUTS / 'omf' / self.manifest['inputs'][writer['sha256']]['file']
        sources = {omf_key(writer): (writer['section'], path.read_bytes())}
        objects = self.versions['update']['objects']
        expected = entries.resolve(writer, 'gf1_mem_init_', self.manifest, objects, {})
        with patch.object(entries, 'load_module', side_effect=AssertionError('fallback')):
            self.assertEqual(entries.resolve(writer, 'gf1_mem_init_', self.manifest, objects, sources),
                             expected)
            with self.assertRaisesRegex(ValueError, 'callback definition'):
                entries.resolve(writer, 'gf1_dma_init_', self.manifest, objects, sources)
