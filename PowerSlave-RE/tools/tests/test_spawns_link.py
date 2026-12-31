"""Check pool extents, handle arrays and DOS test layout failures."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c_restoration import RELEASE_DEFINES, restored_debug
from check_spawns_link import check_native_pools, check_original_pools


class SpawnLayoutTests(unittest.TestCase):
    def test_original_pools(self):
        for release in RELEASE_DEFINES:
            with self.subTest(release=release):
                check_original_pools(restored_debug(release))

    def test_driver_pools_are_complete_and_disjoint(self):
        sizes = {"_AnubisList": 1280, "_LionList": 640, "_RexList": 800, "_SetList": 160,
                 "_ScorpList": 80, "_RoachList": 1600, "_MoveHook": 80, "_RexChan": 100,
                 "_SetChan": 20, "_ScorpChan": 10, "_RunData": 204800, "_SeqOffsets": 128,
                 "_sintable": 4096, "_sprite": 172, "_sector": 111}
        for base in (0, 0x1234):
            symbols = {}
            offset = base
            for name, size in sizes.items():
                symbols[name] = (2, offset)
                offset += size
            bss = (2, base, offset - base)
            check_native_pools(symbols, bss)
            for name, size in sizes.items():
                end = symbols[name][1] + size
                for bad in ({name: (1, end - size)}, {"_alias": (2, end - 1)}, {"_alias": symbols[name]}):
                    with self.subTest(name=name, bad=bad), self.assertRaises(ValueError):
                        check_native_pools({**symbols, **bad}, bss)
            with self.assertRaises(ValueError):
                check_native_pools(symbols, (2, base, offset - base - 1))


if __name__ == "__main__":
    unittest.main()
