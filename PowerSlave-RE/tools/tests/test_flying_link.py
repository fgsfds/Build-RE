"""Check flight controls, original wasp storage and the isolated driver layout."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c_restoration import RELEASE_DEFINES, restored_debug
from check_flying_link import check_layout


class FlightLayoutTests(unittest.TestCase):
    def test_each_release_has_distinct_flight_controls(self):
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            symbols = {"_QueenEgg": (2, 0), "_sintable": (2, 160), "_WaspList": (2, 4256),
                       "_nEggFree": (2, 7468), "_sprite": (2, 7492), "_nEggsFree": (2, 7666),
                       "_waspVelShift": (2, 7668), "_headVelShift": (2, 7670),
                       "_QueenCount": (2, 7672), "_nWaspCount": (2, 7674),
                       "_nCreaturesLeft": (2, 7676), "_sector": (2, 7678)}
            bss = (2, 0, 7789)
            check_layout(symbols, debug, bss)
            with self.assertRaises(ValueError):
                check_layout(symbols, debug, (2, 0, 7788))
            changed = tuple((a + 1, s, m, k, n) if n == b"_WaspList" else (a, s, m, k, n)
                            for a, s, m, k, n in debug.globals)
            with self.assertRaises(ValueError):
                check_layout(symbols, replace(debug, globals=changed), bss)
            for symbol, location in (
                ("_WaspList", (1, 4256)),
                ("_alias", (2, 7455)),
                ("_counter", (2, 7456)),
                ("_sprite", (2, 7491)),
                ("_sector", (2, 7677)),
                ("_QueenEgg", (1, 0)),
                ("_sintable", (2, 144)),
                ("_nEggFree", (2, 7466)),
                ("_waspVelShift", symbols["_headVelShift"]),
                ("_headVelShift", symbols["_waspVelShift"]),
                ("_headVelShift", (1, 7670)),
            ):
                with self.subTest(release=release, symbol=symbol, location=location), self.assertRaises(ValueError):
                    check_layout({**symbols, symbol: location}, debug, bss)


if __name__ == "__main__":
    unittest.main()
