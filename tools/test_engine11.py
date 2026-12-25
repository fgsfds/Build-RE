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
        self.assertEqual(set(engine.UNITS), {p.stem for p in engine.SOURCES.glob("*.c")})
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
                    engine.compile_units(folder.parent, b"")
                command.assert_not_called()

    def test_profile_requires_full_gate(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(StringIO()):
            restore.parse_args(["batch", "initmouse", "--watcom11", "D:/C11"])
        args = restore.parse_args(["batch", "--finish", "--watcom11", "D:/C11"])
        self.assertEqual(args.watcom11, Path("D:/C11"))
