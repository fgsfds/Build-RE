"""Check original enemy pool extents and reject a shifted DOS test layout."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c_restoration import RELEASE_DEFINES, restored_debug
from check_actors_link import check_pools


class ActorLayoutTests(unittest.TestCase):
    def test_native_pool_offsets_are_relative(self):
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            for base in (0x100, 0x2000):
                with self.subTest(release=release, base=base):
                    check_pools({"_FishList": (2, base), "_MummyList": (2, base + 2048),
                                 "_sprite": (2, base + 4448)}, debug)

    def test_native_pool_boundaries_include_the_last_entry(self):
        debug = restored_debug(next(iter(RELEASE_DEFINES)))
        normal = {"_FishList": (2, 0), "_MummyList": (2, 2048), "_sprite": (2, 4448)}
        for symbol, location in (
            ("_FishList", (1, 0)),
            ("_MummyList", (2, 2032)),
            ("_MummyList", (2, 2064)),
            ("_sprite", (2, 4432)),
            ("_sprite", (2, 4464)),
        ):
            with self.subTest(symbol=symbol, location=location), self.assertRaises(ValueError):
                check_pools({**normal, symbol: location}, debug)


if __name__ == "__main__":
    unittest.main()
