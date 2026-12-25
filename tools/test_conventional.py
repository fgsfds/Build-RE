"""Regression checks for the 1.1 audio objects and isolated DOS/4G link."""
from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import audio_layout
import conventional
import link_libraries
from rdh import Image, LinkedImage
import restoration_coverage
import restore
import staging


class AudioTrialTests(TestCase):
    def test_incomplete_profile_fails_before_build(self):
        for args in (["batch", "--finish", "--apogee", "audio"],
                     ["batch", "kread", "--watcom110", "kit", "--apogee", "audio"]):
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                restore.parse_args(args)
        full = restore.parse_args(["batch", "--finish", "--watcom110", "kit", "--apogee", "audio"])
        self.assertEqual(full.apogee, Path("audio"))

    def test_source_qualification_and_omf_changes(self):
        archive = conventional.INPUTS / "rides-again/AUDIO_WF.LIB"
        objects = dict(link_libraries.members(archive.read_bytes()))
        rows = conventional.audio_layout_rows()
        for name, row in rows.items():
            blob = objects[row["member"]]
            self.assertIs(audio_layout.qualify(name, blob, blob), blob)
        original = objects[rows["USER"]["member"]]
        for selector in ("instructions", "external", "fixup"):
            changed = bytearray(original)
            offset = 0
            while offset < len(original):
                kind, size = struct.unpack_from("<BH", original, offset)
                end = offset + 3 + size
                if ((selector == "instructions" and kind == 0xa1 and original[offset + 3] == 1)
                        or (selector == "external" and kind == 0x8c)
                        or (selector == "fixup" and kind == 0x9d)):
                    pos = offset + {"instructions": 8, "external": 4, "fixup": 3}[selector]
                    changed[pos] ^= 0x40 if selector == "fixup" else 1
                    changed[end - 1] = -sum(changed[offset:end - 1]) & 255
                    break
                offset = end
            self.assertNotEqual(changed, original)
            with self.subTest(selector=selector), self.assertRaises(ValueError):
                audio_layout.qualify("USER", original, bytes(changed))

    def test_alignment_has_no_authority_over_instructions_or_fields(self):
        self.assertEqual(list(audio_layout.alignment("FX_MAN", "_TEXT", b"", {})), [])
        with self.assertRaisesRegex(ValueError, "string alignment"):
            list(audio_layout.alignment("FX_MAN", "CONST", b"x" * 187, {}))
        with self.assertRaisesRegex(ValueError, "field alignment"):
            list(audio_layout.alignment("IRQ", "_DATA", bytes(64),
                                        {"_rmregs": 0, "_IRQ_Callback": 53}))
        with self.assertRaisesRegex(ValueError, "complete Apogee"):
            link_libraries.verify(None, {}, {}, None, audio_objects={"IRQ": b""})

    def test_marker_ledger_and_disjoint_coverage(self):
        ledger = json.loads(conventional.LEDGER.read_bytes())
        result = conventional.read_measurements(ledger)
        self.assertEqual(sum(r["expansions"] for r in result.values()), 121)
        old = {key: 0 for _, key, _ in restoration_coverage.LABELS}
        old.update(whole_code_bearing_bytes=68010, standalone_code_bearing_bytes=0,
                   pinned_object_code_bytes_unattributed=68010)
        new = conventional.coverage(old, result)
        self.assertEqual(restoration_coverage.counts(new), (65412, 0, 572, 2023, 0, 3))
        self.assertEqual(old["pinned_object_code_bytes_unattributed"], 68010)
        with self.assertRaises(ValueError):
            conventional.coverage(new, result)
        ledger["modules"]["IRQ"][0][0] += 1
        with self.assertRaisesRegex(ValueError, "bytes differ"):
            conventional.read_measurements(ledger)

    def test_deny_overlapping_or_relocated_helpers(self):
        insn = b"\x9c\x58\xfa"
        for sites, refs in (([(0, "d"), (1, "d")], []), ([(0, "d")], [(1,)])):
            with self.assertRaises(ValueError):
                conventional.inline_total(insn * 2, refs, sites, {"d": insn})

    def test_map_symbols_are_scoped_to_provider(self):
        text = """|   Memory Map   |
Module: x.obj(X.C)
0001:00000010s _state
0001:00000011  load_
Module: y.obj(Y.C)
0001:00000012s _state
|   Module Segments   |
X.C         _TEXT CODE 0001:00000010  ! 00000002
Y.C         _TEXT CODE 0001:00000012  ! 00000001
"""
        spans, names, exported = conventional.parse_map(text)
        self.assertEqual(names["x.obj"]["_state"], [1, 16])
        self.assertEqual(names["y.obj"]["_state"], [1, 18])
        self.assertEqual(spans["y.obj"]["_TEXT"], ("CODE", 1, 18, 1))
        self.assertEqual(exported, {"load_": [1, 17]})
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            conventional.parse_map(text.replace("12s _state", "12  load_"))

    def test_original_sites_must_be_unambiguous(self):
        count, rows = conventional.site_counts({"a": (0x10000, 9)}, [0x10004, 0x10004])
        self.assertEqual((count, rows), (1, {"a": 1}))
        with self.assertRaisesRegex(ValueError, "splits"):
            conventional.site_counts({"a": (0x10000, 6)}, [0x10004])
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            conventional.check_disjoint([(0, 7), (6, 20)])
        with self.assertRaisesRegex(ValueError, "pinned"):
            Image(bytes(128))
        with self.assertRaisesRegex(ValueError, "LE image"):
            LinkedImage(bytes(128))

    def test_no_pass_marker_or_process_failure_rejects_build(self):
        with TemporaryDirectory() as temp:
            path = Path(temp).resolve()
            runner = path / "test.exe"
            runner.touch()
            for status in (0, 1):
                (path / "RESULT.TXT").write_text("PASS")
                def invoke(command, **kwargs):
                    self.assertIn("-noconsole", command)
                    self.assertTrue(Path(command[2]).is_absolute())
                    self.assertEqual(kwargs["env"]["SDL_VIDEODRIVER"], "dummy")
                    self.assertFalse((path / "RESULT.TXT").exists())
                    if status:
                        (path / "RESULT.TXT").write_text("PASS")
                    return staging.subprocess.CompletedProcess(command, status)
                with patch.object(staging, "compiler_slot", TemporaryDirectory), \
                        patch.object(staging.subprocess, "run", invoke), \
                        self.assertRaisesRegex(ValueError, "Compiler job failed"):
                    staging.run(path, runner, [("TEST", "wmake -h")])
