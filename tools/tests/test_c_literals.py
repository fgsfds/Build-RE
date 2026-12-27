"""Check exact OMF literals independently of their historical target addresses."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_literals as literals
from c_restoration import RELEASE_DEFINES, load_manifest, restored_debug


class LiteralTests(unittest.TestCase):
    def setUp(self):
        self.debug = SimpleNamespace(segments=(
            (0, 1, 2, ((20, 1), (10, 2))),
            (0, 3, 3, ((8, 2), (8, 1), (8, 2))),
        ))

    def resolve(self, data, addend=0, site=1, section="CONST", offsets=(0, 8)):
        with patch.object(literals, "literal_index", return_value={b"YES\0": offsets}):
            segment = dict(name=section, data=bytearray(data))
            return literals.resolve_literal("sample", self.debug, site, segment, addend)

    def test_same_text_is_resolved_by_owning_module(self):
        self.assertEqual(self.resolve(b"YES\0"), 8)
        self.assertEqual(self.resolve(b"YES\0", site=26), 0)
        self.assertEqual(self.resolve(b"x\0ABYES\0", 4), 8)
        self.assertEqual(self.resolve(b"ok\0YES\0", 3), 8)

    def test_rejects_wrong_text_offset_and_ambiguous_storage(self):
        for data, pos in ((b"Yes\0", 0), (b"YES", 0), (b"YES\0", -1),
                          (b"YES\0", 4), (b"xYES\0", 1), (b"abcxYES\0", 4), (b"\0", 0)):
            with self.subTest(data=data, pos=pos), self.assertRaises(ValueError):
                self.resolve(data, pos)
        for settings in (dict(section="_DATA"), dict(offsets=(0,)), dict(offsets=(8, 12)),
                         dict(offsets=(7,)), dict(site=30)):
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                self.resolve(b"YES\0", **settings)

    def test_catalog_and_debug_agree_for_each_release(self):
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            origin = debug.symbol("runlist.c", "PopMoveRun_", 1)
            value = b"PopMoveRun() called inappropriately\n\0"
            segment = dict(name="CONST", data=value)
            site = literals.resolve_literal(release, debug, origin, segment, 0)
            self.assertIn(site, literals.literal_index(release)[value])
            with self.assertRaises(ValueError):
                literals.resolve_literal(release, debug, origin, dict(segment, data=value.upper()), 0)

    def test_manifest_has_no_manual_string_or_seed_placements(self):
        for unit in load_manifest()["units"]:
            self.assertFalse({"const_offsets", "bss_base", "bss_order"} & unit.keys())
