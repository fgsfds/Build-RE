"""Regression checks for the three complete AudioLib assembler members."""
from dataclasses import replace
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_audio as audio
import build_epb
from link_omf import INPUTS
from restoration_coverage import listing_counts


class MixerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
        cls.versions = json.loads((INPUTS / 'versions.json').read_bytes())
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.modules = audio.assemble(nasm, Path(tmp.name))

    def test_both_releases_use_all_three_complete_objects(self):
        expected = {'mvreverb': (143, 8, 2), 'mv_mix': (894, 7, 56), 'mv_mix16': (968, 3, 57)}
        for target, version in self.versions.items():
            replacements = {}
            keys = audio.bind(self.modules, self.manifest, target, version['objects'], replacements)
            self.assertEqual(set(keys.values()), set(expected))
            for key, name in keys.items():
                payload, records = replacements[key]
                instructions, padding, sites = expected[name]
                self.assertEqual((len(payload), len(records)), (instructions + padding, sites))
                self.assertEqual(len({rec[0] for rec in records}), sites)
                self.assertTrue(all(rec[1] == 7 for rec in records))
                blob, listing = self.modules[name]
                self.assertEqual(len(audio.inspect_module(blob)[1]), 4)
                self.assertEqual(listing_counts(listing.read_text(), len(payload), tasm=True),
                                 {'assembly': instructions, 'data_or_padding': padding})
            with self.assertRaisesRegex(ValueError, 'Duplicate audio'):
                audio.bind(self.modules, self.manifest, target, version['objects'], replacements)

    def test_labels_imports_groups_and_operand_fields_are_authoritative(self):
        inspected = audio.inspect_module(self.modules['mv_mix'][0])
        original = audio.identity(inspected)
        (sections, labels, externals, fixups), publics, layout = inspected
        first = fixups[0]

        def changed(*, fields=fixups, exports=publics, groups=layout, imports=externals):
            return audio.identity(((sections, labels, imports, fields), exports, groups))

        self.assertEqual(changed(fields=list(reversed(fixups))), original)
        self.assertNotEqual(changed(exports=publics[1:]), original)
        self.assertNotEqual(changed(groups=layout[:-1]), original)
        self.assertNotEqual(changed(imports=externals[:-1]), original)
        for field in [replace(first, displacement=1), replace(first, target=(0, 1))]:
            self.assertNotEqual(changed(fields=[field, *fixups[1:]]), original)
        for altered in [replace(first, frame=(5, None)), replace(first, relative=True),
                        replace(first, offset=fixups[1].offset), replace(first, segment=2)]:
            with self.subTest(altered=altered), self.assertRaisesRegex(ValueError, 'operand'):
                changed(fields=[altered, *fixups[1:]])

    def test_module_substitution_fails_before_link(self):
        modules = dict(self.modules, mvreverb=self.modules['mv_mix'])
        with self.assertRaisesRegex(ValueError, 'Audio OMF mismatch'):
            audio.bind(modules, self.manifest, 'update', self.versions['update']['objects'], {})
