"""Check original game storage and the isolated DOS test arrays."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c_restoration import RELEASE_DEFINES, restored_debug
from check_creature_link import check_driver_storage, check_original_storage


class CreatureStorageTests(unittest.TestCase):
    def test_game_arrays_and_action_tables(self):
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            check_original_storage(debug)
            for module, symbol in (("move.c", "_nBodySprite"), ("move.c", "_nChunkSprite"),
                                   ("lavadude.c", "_ActionSeq"), ("rat.c", "_nPlayerPic")):
                address = debug.symbol(module, symbol, 3)
                changed = tuple((a + 2, s, m, k, n) if a == address and s == 3 and n == symbol.encode()
                                else (a, s, m, k, n) for a, s, m, k, n in debug.globals)
                with self.subTest(release=release, symbol=symbol), self.assertRaises(ValueError):
                    check_original_storage(replace(debug, globals=changed))

    def test_driver_arrays_are_complete_and_disjoint(self):
        sizes = {"_SpiderList": 1600, "_RatList": 800, "_LavaList": 320, "_ActionSeq": 36,
                 "_nBodySprite": 100,
                 "_nChunkSprite": 150, "_sintable": 4096, "_RunData": 204800, "_SeqOffsets": 128,
                 "_sprite": 516, "_sector": 148}
        base = 0x1234
        symbols = {}
        offset = base
        for name, size in sizes.items():
            symbols[name] = (2, offset)
            offset += size
        bss = (2, base, offset - base)
        check_driver_storage(symbols, bss)
        for name, size in sizes.items():
            end = symbols[name][1] + size
            for bad in ({name: (1, end - size)}, {"_alias": (2, end - 1)}, {"_alias": symbols[name]}):
                with self.subTest(name=name, bad=bad), self.assertRaises(ValueError):
                    check_driver_storage({**symbols, **bad}, bss)
        with self.assertRaises(ValueError):
            check_driver_storage(symbols, (2, base, offset - base - 1))


if __name__ == "__main__":
    unittest.main()
