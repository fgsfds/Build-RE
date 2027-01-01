"""Full segment-intersection member, three callers and adjacent code."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
import verify_native as native
from test_c_note_field import module


STEM = "intersect_segments"
UNIT = omf.ENGINE_FLAT_UNITS[STEM]


class SegmentIntersection(unittest.TestCase):
    def test_code_ownership_and_inline_operations(self):
        entry = build_c.REPLACEMENTS["src/game/intersect_segments.asm"]
        self.assertEqual(entry, build_c.engine_entry(STEM))
        self.assertEqual(UNIT.publics, (("lot7p_intersect_segments_", 0),))
        self.assertEqual((UNIT.size, UNIT.cuts, UNIT.bindings), (563, (174, 346, 520), ()))
        self.assertNotIn("abs32", entry)
        self.assertEqual(entry["inline_ranges"], [[354, 6], [364, 6], [482, 4], [504, 4], [532, 4]])
        with self.assertRaises(ValueError):
            build_c.extract_compiled(module(omf.flat_unit_records(UNIT, bytes(563))), entry)

    def test_isolated_flat_member_requires_all_four_records_and_the_public(self):
        code = bytes(563)
        fixture = replace(UNIT, digest=sha256(code).hexdigest())
        with patch.dict(omf.ENGINE_FLAT_UNITS, {STEM: fixture}):
            entry = build_c.engine_entry(STEM)
            obj = module(omf.flat_unit_records(fixture, code))
            result = build_c.extract_compiled(obj, entry)
            self.assertEqual(result, omf.EngineFragment(code, ()))
            self.assertEqual(result.bind([]), code)
            self.assertEqual(native.engine_targets(result, 0x1000, {}, {}), ((), []))
            moved = [(kind, payload[:-5] + b"\1\0\0\0\0" if kind == 0x91 else payload)
                     for kind, payload in omf.flat_unit_records(fixture, code)]
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(moved), entry)
            for bad in (replace(fixture, cuts=(174, 346, 521)), replace(fixture, headers=("maptypes.h",))):
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(module(omf.flat_unit_records(bad, code)), entry)
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(omf.flat_unit_records(fixture, code[:-1] + b"\x01")), entry)

    def test_missing_or_relocated_call_and_moved_neighbors(self):
        start = 4096
        blob = bytearray(8192)
        pages = [[], []]
        pos = {"can_see": (549, 380), "hit_scan": (929, 1632), "near_tag": (2561, 1535),
               "drag_point": (4659, 234)}
        calls = (761, 1275, 3093)
        for site in calls:
            blob[site:site+5] = b"\xe8" + (start - site - 5).to_bytes(4, "little")

        def place(image, manifest, source, size):
            offset, length = pos[Path(source).stem]
            self.assertEqual(length, size)
            return offset

        def check():
            with patch.object(qc, "complete_placement", side_effect=place):
                qc.engine_edges(blob, pages, 0, {}, {}, qc.DOS_ORDER[0], STEM, start, None)

        check()
        for site in calls:
            blob[site+1] ^= 1
            with self.assertRaisesRegex(ValueError, "direct control"):
                check()
            blob[site+1] ^= 1
            pages[0].append((site+1, 1, start, 4))
            with self.assertRaises(ValueError):
                check()
            pages[0].clear()
        for name, (offset, size) in pos.items():
            with patch.dict(pos, {name: (offset+1, size)}), self.assertRaisesRegex(ValueError, "intersection"):
                check()


if __name__ == "__main__":
    unittest.main()
