"""Source ownership, marker controls and raw OMF checks without an extra compiler."""
import contextlib
from dataclasses import replace
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import engine11 as engine
import link_enginera as link
from rdh import ROOT
import restore


class Engine11Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = link.read_module(ROOT / "tools/inputs/rides-again/enginera", engine.ENGINE)

    def test_source_list_and_original_ownership(self):
        self.assertEqual(set(engine.UNITS) | set(engine.ALTERNATES),
                         {p.stem for p in engine.SOURCES.glob("*.c")})
        self.assertTrue(set(engine.ALTERNATES) <= engine.REGISTERED_NAMES)
        code, refs, entries, _ = self.baseline
        spans = set()
        overlaps = []
        for stem in engine.UNITS:
            source = engine.source_text(stem)
            self.assertIn("BUILDLIC.TXT", source)
            for base in (64, 192):
                self.assertNotIn('#include "', engine.mark(source, base))
            start, stop, labels = engine.bounds(stem, entries, len(code))
            self.assertTrue(spans.isdisjoint(range(start, stop)))
            spans.update(range(start, stop))
            for name, address, size, _ in engine.CODE:
                pos = address - engine.ENGINE.base
                if pos < stop and pos + size > start:
                    overlaps.append((name, pos, size))
            self.assertFalse(any(o < start < o + 4 or o < stop < o + 4 for o, *_ in refs))
            if stem == "vbe_palette":
                self.assertEqual(labels, [(0, "VBE_setPalette_"), (595, "VBE_getPalette_"),
                                          (724, "loadvoxel_")])
        self.assertEqual(len(spans), 8221)
        self.assertEqual(overlaps, [("loadvoxel", 6183, 1)])
        self.assertEqual(code[6183], 0xc3)

    def test_message_alias_must_be_unique_and_absolute(self):
        text = engine.MESSAGES["_low_memory_error"]
        ref = (4, False, "_low_memory_error", 0)
        self.assertEqual(engine.normalized_fixups([ref], b"abc" + text),
                         [(4, False, "@segment:CONST", 3)])
        for constants in (text + text, b"abc"):
            with self.assertRaises(ValueError):
                engine.normalized_fixups([ref], constants)
        with self.assertRaises(ValueError):
            engine.normalized_fixups([(4, True, ref[2], 0)], text)

    def test_compose_uses_compiled_bytes_and_relocations(self):
        unit = engine.Unit("example", 2, b"source", ((1, False, "_new", 3),), 0, 0, {})
        outside = (8, True, "fn_", 1)
        data, refs = link.compose_sources(b"ab------tail", [(3, False, "_old", 2), outside], [unit])
        self.assertEqual(data, b"absourcetail")
        self.assertEqual(refs, [(3, False, "_new", 3), outside])
        for bad in ([unit, unit], [replace(unit, start=7)],
                    [replace(unit, fixups=((3, False, "x", 0),))]):
            with self.assertRaises(ValueError):
                link.compose_sources(b"ab------tail", [], bad)
        with self.assertRaisesRegex(ValueError, "Split"):
            link.compose_sources(b"ab------tail", [(1, False, "_old", 2)], [unit])

    def test_markers_preserve_every_other_instruction_and_reference(self):
        def check(a, b, changed=False):
            refs = [(3, True, "call_", 0)]
            samples = [(b"pABxxxx", refs, [], []), (a, [] if changed else refs, [], []),
                       (b, refs, [], [])]
            with patch.object(engine, "read_section", side_effect=samples):
                return engine.align_markers(b"original", b"one", b"two")
        self.assertEqual(check(b"p@@xxxx", b"p\xc0\xc0xxxx"), ({1, 2}, {"clearbuf": 1}))
        for first, second, altered in [
            (b"q@@xxxx", b"q\xc0\xc0xxxx", False),
            (b"p@@xxxx", b"p\xc0\xc1xxxx", False),
            (b"p@@xxxx", b"p\xc0\xc0xxxx", True),
            (b"p@@xxxx", b"p\xc0\xc0xxx", False),
        ]:
            with self.assertRaises(ValueError):
                check(first, second, altered)

    def test_unknown_body_and_mismatched_tool_reject(self):
        with self.assertRaisesRegex(ValueError, "Unmeasured"):
            engine.mark('#pragma aux unknown =\\\n    "nop",\\\n', 64)
        with TemporaryDirectory() as directory:
            folder = Path(directory) / "binnt"
            folder.mkdir()
            (folder / "wcc386.exe").write_bytes(b"wrong compiler")
            with patch.object(engine.subprocess, "run") as command:
                with self.assertRaisesRegex(ValueError, "Unexpected Watcom"):
                    engine.compile_units(folder.parent, folder)
                command.assert_not_called()

    def test_initcache_uses_the_bundled_descriptor(self):
        source = engine.source_text("initcache")
        self.assertIn((ROOT / "src/cache.h").read_text(encoding="ascii"), source)
        self.assertNotIn("#include", source)

    def test_registered_public_bounds_and_markers(self):
        selected = set()
        for module, names in engine.REGISTERED.items():
            code, refs, publics, _ = link.read_module(ROOT / "tools/inputs/rides-again/enginera",
                                                     module)
            for stem in names:
                self.assertNotIn(stem, selected)
                selected.add(stem)
                start, stop, labels = engine.bounds(stem, publics, len(code))
                self.assertEqual(labels, [(0, engine.PUBLICS.get(stem, stem + "_"))])
                self.assertIn((stem, module.base + start, stop - start),
                              [row[:3] for row in engine.CODE])
                self.assertFalse(any(o < start < o + 4 or o < stop < o + 4 for o, *_ in refs))
                source = engine.source_text(stem)
                self.assertIn("BUILDLIC.TXT", source)
                self.assertEqual(engine.mark(source, 64) == engine.mark(source, 192),
                                 not any(p.search(source) for p in (engine.SINGLE_LINE,
                                                                   engine.PRAGMA)))
        self.assertTrue(selected.isdisjoint(engine.UNITS))

    def test_single_line_body_and_aliases(self):
        text = '#pragma aux scale = "imul edx" "idiv ecx" parm [eax][edx][ecx]'
        marked = engine.mark(text, 64)
        self.assertEqual(marked.count("0x"), 4)
        self.assertTrue(marked.endswith("parm [eax][edx][ecx]"))
        with self.assertRaisesRegex(ValueError, "Unmarked"):
            engine.mark('#pragma aux extra = 0x90 parm [eax]', 64)
        self.assertEqual(engine.normalized_fixups([(3, False, "_previous_point2", 0)], b""),
                         [(3, False, "_wall", -26)])
        with self.assertRaisesRegex(ValueError, "alias addend"):
            engine.normalized_fixups([(3, False, "_previous_point2", 1)], b"")

    def test_registered_coverage_credits_only_removed_guards(self):
        before = {"c_spans": [{"span": "registered", "compiler_bytes_lower_bound": 1,
                               "verified_inline_bytes": 2, "patch_bytes_upper_bound": 3,
                               "inline_containing_bytes_unattributed": 0}],
                  "compiler_bytes_lower_bound": 1, "verified_inline_bytes": 2,
                  "whole_code_bearing_bytes": 10, "patch_bytes_upper_bound": 3,
                  "pinned_object_code_bytes_unattributed": 4}
        old = engine.Unit("registered", 0, b"abcdef", (), 0, 2, {}, linked=b"abcdef")
        new = engine.Unit("new", 6, b"ghij", (), 0, 1, {})
        with patch.object(engine, "UNITS", {"new": ()}), \
                patch.object(engine, "REGISTERED_NAMES", {"registered"}):
            result = engine.coverage([old, new], before)
            self.assertEqual(result["compiler_bytes_lower_bound"], 7)
            self.assertEqual(result["verified_inline_bytes"], 3)
            self.assertEqual(result["extra_source_bytes"], 4)
            self.assertEqual(result["patch_bytes_upper_bound"], 0)
            self.assertEqual(result["whole_assembly_percent_upper_bound"], 30)
            with patch.object(engine, "ALTERNATES", {"registered": 3}):
                result = engine.coverage([replace(old, inline=3), new], before)
                self.assertEqual(result["compiler_bytes_lower_bound"], 6)
                self.assertEqual(result["verified_inline_bytes"], 4)
                self.assertEqual(result["extra_source_bytes"], 4)
                self.assertEqual(result["registered"][0]["compiler_gain"], 2)
            for units in ([old], [new, old, old], [new, replace(old, inline=3)],
                          [new, replace(old, linked=None)]):
                with self.assertRaises(ValueError):
                    engine.coverage(units, before)

    def test_registered_replacements_must_agree_and_be_used(self):
        import verify_control as control
        payload = bytes(bytearray(b"abc"))
        with TemporaryDirectory() as tmp, \
                patch.object(control, "CODE", [("initcache", 16, 3, {})]), \
                patch.object(control, "compile_c_spans", return_value={"initcache": None}), \
                patch.object(control, "linked_c_payload", return_value=b"abc"), \
                patch.object(control, "data_spans", return_value=[]):
            seen = []
            control.verify(None, None, Path(tmp), registered_units={"initcache": payload},
                           collect=lambda _, data: seen.append(data))
            self.assertIs(seen[0], payload)
            for units in ({"initcache": b"bad"}, {"unknown": b"abc"}):
                with self.assertRaises(ValueError):
                    control.verify(None, None, Path(tmp), registered_units=units)

    def test_profile_requires_full_gate(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(StringIO()):
            restore.parse_args(["batch", "initmouse", "--watcom11", "D:/C11"])
        args = restore.parse_args(["batch", "--finish", "--watcom11", "D:/C11"])
        self.assertEqual(args.watcom11, Path("D:/C11"))
