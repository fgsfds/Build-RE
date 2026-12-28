"""Check Build donors against source-only Watcom names and split LE records."""
import json
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_capstone_build as check


class CapstoneBuildTests(unittest.TestCase):
    def test_all_original_debug_placements(self):
        plan = json.loads(check.PLAN.read_bytes())
        images = {entry["sha256"]: entry for entry in plan["images"].values()}
        self.assertEqual(set(images), {row[4] for row in check.TARGETS})
        for release, _, _, _, digest, *_ in check.TARGETS:
            with self.subTest(release=release):
                table = check.symbols(check.restored_debug(release))
                base = check.restored_layout(release).image.objects[0][1]
                entries = list(check.locations(plan, table, base))
                self.assertEqual(len(entries), 73)
                self.assertEqual(check.signature(entries), images[digest]["symbols_sha256"])
                sector, status = [check.symbol(table, "engine.c", name)[1]
                                  for name in ("changespritesect_", "changespritestat_")]
                self.assertEqual(status-sector, 80)
                cache = check.symbol(table, "cache1d.c", "_cachesize")
                self.assertNotEqual(cache, check.symbol(table, "engine.c", "_cachesize"))
                with self.assertRaisesRegex(ValueError, "ambiguous"):
                    check.symbol(table, None, "_cachesize")

    def test_crossing_record_checks_both_pages_and_symbol_scope(self):
        field = dict(site=1, object=3, inferred_base=0x10004, addend=-4, offset=0x10000,
                     relative=False, target=dict(external="_cachesize", local=True))
        site = check.PAGE-1
        table = {("cache1d.c", "_cachesize"): {(3, 0x10004)}, ("engine.c", "_cachesize"): {(3, 3)}}
        pair = [(7, 16, 3, 0x10000, n) for n in (0, 1)]

        def verify(records, value=0x10000, owner="cache1d.c"):
            code = bytearray(struct.pack("<BI", 0, value))
            writes = {site: records}
            check.check_field(code, site-1, field, owner, table, writes)
            self.assertEqual(writes, {})
            self.assertEqual(struct.unpack_from("<i", code, 1)[0], -4)

        verify(pair)
        for records in (pair[:1], pair[1:], pair[::-1], pair*2, [(7, 0, 3, 0x10000, 0), pair[1]]):
            with self.subTest(writes=records), self.assertRaises(ValueError):
                verify(records)
        with self.assertRaisesRegex(ValueError, "source operand"):
            verify(pair, 0x10001)
        with self.assertRaisesRegex(ValueError, "debug binding"):
            verify(pair, owner="engine.c")

    def test_relative_raster_branch_uses_fixupp_displacement(self):
        table = {("a.asm", "sethlinesizes_"): {(1, 100)}}
        field = dict(site=0, relative=True, object=1, offset=108, addend=8,
                     inferred_base=100, target=dict(segment=1))
        body = bytearray(struct.pack("<i", -16))
        check.check_field(body, 120, field, "a.asm", table, {})
        self.assertEqual(body, bytes(4))
        with self.assertRaisesRegex(ValueError, "relative operand"):
            check.check_field(body, 120, field, "a.asm", table, {120: []})
