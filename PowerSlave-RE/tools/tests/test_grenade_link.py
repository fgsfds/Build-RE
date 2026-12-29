"""Guard grenade array lengths and the September player limit."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c_restoration import RELEASE_DEFINES, restored_debug
from check_grenade_link import check_driver_storage, check_original_storage


class GrenadeStorageTests(unittest.TestCase):
    def test_game_storage_and_player_limit(self):
        for release, (variant, _) in RELEASE_DEFINES.items():
            debug = restored_debug(release)
            players = 16 if variant == "sept" else 8
            check_original_storage(debug, players)
            with self.subTest(release=release), self.assertRaises(ValueError):
                check_original_storage(debug, 24 - players)
            for name in ("_GrenadeList", "_nPlayerGrenade", "_GrenadeFree", "_nGrenadesFree",
                         "_nGrenadePlayer", "_nPlayerViewSect", "_nPlayerDouble", "_totalvel"):
                changed = tuple((a + 2, s, m, k, n) if s == 3 and n == name.encode()
                                else (a, s, m, k, n) for a, s, m, k, n in debug.globals)
                with self.subTest(release=release, name=name), self.assertRaises(ValueError):
                    check_original_storage(replace(debug, globals=changed), players)

    def test_driver_array_boundaries(self):
        for players in (8, 16):
            fields = {"_GrenadeList": 1600, "_GrenadeFree": 100, "_nGrenadePlayer": 100,
                      "_nPlayerGrenade": 2 * players, "_nPlayerDouble": 2 * players,
                      "_nPlayerViewSect": 2 * players, "_totalvel": 4 * players,
                      "_PlayerList": 64 * players, "_BulletInfo": 192, "_sprite": 2236,
                      "_RunData": 204800, "_sintable": 4096}
            base = 0x400
            offset = base
            symbols = {}
            for name, size in fields.items():
                symbols[name] = (2, offset)
                offset += size
            bss = (2, base, offset - base)
            check_driver_storage(symbols, bss, players)
            for name, size in fields.items():
                start = symbols[name][1]
                for bad in ({name: (1, start)}, {"_alias": (2, start + size - 1)}, {"_alias": symbols[name]}):
                    with self.subTest(name=name, bad=bad), self.assertRaises(ValueError):
                        check_driver_storage({**symbols, **bad}, bss, players)
            with self.assertRaises(ValueError):
                check_driver_storage(symbols, (2, base, offset - base - 1), players)


if __name__ == "__main__":
    unittest.main()
