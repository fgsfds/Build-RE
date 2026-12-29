"""Keep both flight controls distinct and check the full egg and sine arrays."""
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
            symbols = {"_QueenEgg": (2, 0), "_sintable": (2, 160), "_nEggFree": (2, 4256),
                       "_nEggsFree": (2, 4452), "_waspVelShift": (2, 4454), "_headVelShift": (2, 4456)}
            check_layout(symbols, debug)
            for symbol, location in (
                ("_QueenEgg", (1, 0)),
                ("_sintable", (2, 144)),
                ("_nEggFree", (2, 4254)),
                ("_waspVelShift", symbols["_headVelShift"]),
                ("_headVelShift", symbols["_waspVelShift"]),
                ("_headVelShift", (1, 4456)),
            ):
                with self.subTest(release=release, symbol=symbol, location=location), self.assertRaises(ValueError):
                    check_layout({**symbols, symbol: location}, debug)


if __name__ == "__main__":
    unittest.main()
