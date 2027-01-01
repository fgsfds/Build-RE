"""Check original enemy pool extents and reject a shifted DOS test layout."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c_restoration import RELEASE_DEFINES, restored_debug
from check_actors_link import check_pools

# Offsets from the first array in the acttest WLINK map. The final
# 25,600 eight-byte run records must fit entirely inside the driver.
POOLS = {
    "_nFreeChunk": 0, "_sintable": 512, "_FishChunk": 4608, "_FishList": 5632,
    "_MummyList": 7680, "_SeqSize": 10080, "_sprite": 10208, "_SeqOffsets": 10552,
    "_RunData": 10592,
}
END = 215392


def linked(base):
    return {name: (2, base + offset) for name, offset in POOLS.items()}


class ActorLayoutTests(unittest.TestCase):
    def test_native_pool_offsets_are_relative(self):
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            for base in (0x100, 0x2000):
                with self.subTest(release=release, base=base):
                    check_pools(linked(base), debug, (2, base - 16, END + 16))

    def test_native_pool_boundaries_include_the_last_entry(self):
        debug = restored_debug(next(iter(RELEASE_DEFINES)))
        normal = linked(0x100)
        for symbol, (_, pos) in normal.items():
            for location in ((1, pos), (2, pos - 1), (2, pos + 1)):
                with self.subTest(symbol=symbol, location=location), self.assertRaises(ValueError):
                    check_pools({**normal, symbol: location}, debug, (2, 0x100, END))

    def test_driver_must_own_every_byte(self):
        debug = restored_debug(next(iter(RELEASE_DEFINES)))
        for bss in ((1, 0, END), (2, 1, END), (2, 0, END - 1)):
            with self.subTest(bss=bss), self.assertRaises(ValueError):
                check_pools(linked(0), debug, bss)

    def test_reject_overlapping_publics(self):
        debug = restored_debug(next(iter(RELEASE_DEFINES)))
        for offset in (0, 512, 4607, 4608, END - 1):
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                check_pools({**linked(0), "_alias": (2, offset)}, debug, (2, 0, END))


if __name__ == "__main__":
    unittest.main()
