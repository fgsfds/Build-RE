"""Regression checks for complete AudioLib assembler members."""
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
from restoration_coverage import audio_counts


class AudioAssemblyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
        cls.versions = json.loads((INPUTS / 'versions.json').read_bytes())
        nasm = build_epb.bundled_nasm() if sys.platform == 'win32' else 'nasm'
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.modules = audio.assemble(nasm, Path(tmp.name))

    def test_both_releases_use_all_complete_objects(self):
        # Instruction bytes, padding, LE records, public definitions.
        expected = {'mvreverb': (143, 8, 2, 4), 'mv_mix': (894, 7, 56, 4),
                    'mv_mix16': (968, 3, 57, 4), 'gf1sem': (104, 8, 8, 5),
                    'gf1init2': (79, 20, 3, 2), 'gf1ainit': (91, 16, 2, 3)}
        for target, version in self.versions.items():
            replacements = {}
            keys, data = audio.bind(self.modules, self.manifest, target, version['objects'], replacements)
            self.assertEqual(data.payload, bytes(28))
            self.assertEqual(data.offset, {'retail-1.0': 727960, 'update': 715832}[target])
            self.assertEqual(set(keys.values()), set(expected))
            for key, name in keys.items():
                payload, records = replacements[key]
                instructions, padding, sites, symbols = expected[name]
                self.assertEqual((len(payload), len(records)), (instructions + padding, sites))
                self.assertEqual(len({rec[0] for rec in records}), sites)
                self.assertTrue(all(rec[1] == 7 for rec in records))
                blob, listing = self.modules[name]
                self.assertEqual(len(audio.inspect_module(blob)[1]), symbols)
                self.assertEqual(audio_counts(name, listing.read_text(), len(payload)),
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

    def test_gravis_keeps_zero_length_segments_and_group_frames(self):
        inspected = audio.inspect_module(self.modules['gf1ainit'][0])
        (sections, labels, externals, fixups), publics, layout = inspected
        identity = audio.gravis_identity(inspected)
        self.assertEqual([s['name'] for s in sections[3:]], ['_GF1INITS', '_GF1INIT', '_GF1INITE'])
        self.assertEqual([fix.frame for fix in fixups], [(1, 2), (1, 2)])
        self.assertNotEqual(identity, audio.gravis_identity((inspected[0], publics, layout[:-1])))
        changed = [replace(fixups[0], frame=(1, 1)), fixups[1]]
        self.assertNotEqual(identity, audio.gravis_identity(
            ((sections, labels, externals, changed), publics, layout)))

    def test_gravis_data_uses_both_sources_and_checks_alignment(self):
        sections = {name: audio.inspect_module(self.modules[name][0])[0][0]
                    for name in ('gf1sem', 'gf1init2')}
        sections['gf1sem'][2]['data'][-1] = 91
        sections['gf1init2'][2]['data'][0] = 73
        objects = self.versions['update']['objects']
        span = audio.gravis_data(sections, [3, 0], objects)
        self.assertEqual(span.payload[21:25], bytes([91, 0, 0, 73]))
        for binding in ([2, 0], [3, 2], [3, -4], [3, objects[2][4] * audio.PAGE - 24]):
            with self.subTest(binding=binding), self.assertRaisesRegex(ValueError, 'Gravis DATA'):
                audio.gravis_data(sections, binding, objects)

    def test_module_substitution_fails_before_link(self):
        modules = dict(self.modules, mvreverb=self.modules['mv_mix'])
        with self.assertRaisesRegex(ValueError, 'Audio OMF mismatch'):
            audio.bind(modules, self.manifest, 'update', self.versions['update']['objects'], {})
