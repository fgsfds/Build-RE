"""Check both original actors and all storage in the isolated flight driver."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c_restoration import RELEASE_DEFINES, restored_debug
from check_flying_link import check_layout, check_queen_storage


class FlightLayoutTests(unittest.TestCase):
    def test_original_queen_blocks_and_coordinate_order(self):
        for release, (variant, _) in RELEASE_DEFINES.items():
            debug = restored_debug(release)
            check_queen_storage(debug, variant)
            for other in {"us", "eu", "sept"} - {variant}:
                with self.subTest(release=release, other=other), self.assertRaises(ValueError):
                    check_queen_storage(debug, other)
            for name in (b"_QueenHead", b"_nQHead", b"_MoveQY", b"_QueenChan", b"_tailspr"):
                changed = tuple((a + 1, s, m, k, n) if n == name else (a, s, m, k, n)
                                for a, s, m, k, n in debug.globals)
                with self.subTest(release=release, name=name), self.assertRaises(ValueError):
                    check_queen_storage(replace(debug, globals=changed), variant)

    def test_each_release_has_distinct_flight_controls(self):
        offsets = {
            "_QueenList": 0, "_QueenEgg": 32, "_sintable": 192, "_QueenHead": 4288,
            "_WaspList": 4304, "_nEggFree": 7520, "_MoveQY": 7540, "_MoveQX": 7640,
            "_MoveQZ": 7740, "_nQHead": 7840, "_MoveQS": 7844, "_tailspr": 7894,
            "_sprite": 7908, "_QueenChan": 8512, "_nEggsFree": 8514, "_waspVelShift": 8516,
            "_nHeadVel": 8518, "_headVelShift": 8520, "_QueenCount": 8522, "_nWaspCount": 8524,
            "_nCreaturesLeft": 8526, "_sector": 8528,
        }
        base = 0x5710
        symbols = {name: (2, base + addr) for name, addr in offsets.items()}
        bss = (2, base, 8639)
        for release, (variant, _) in RELEASE_DEFINES.items():
            debug = restored_debug(release)
            check_layout(symbols, debug, bss, variant)
            with self.assertRaises(ValueError):
                check_layout(symbols, debug, (2, base, 8638), variant)
            changed = tuple((a + 1, s, m, k, n) if n == b"_WaspList" else (a, s, m, k, n)
                            for a, s, m, k, n in debug.globals)
            with self.assertRaises(ValueError):
                check_layout(symbols, replace(debug, globals=changed), bss, variant)
            for symbol, (seg, addr) in symbols.items():
                for location in ((1, addr), (seg, addr - 1)):
                    with self.subTest(symbol=symbol, location=location), self.assertRaises(ValueError):
                        check_layout({**symbols, symbol: location}, debug, bss, variant)
            for symbol, location in (
                ("_alias", (2, base + 7503)), ("_counter", (2, base + 7504)),
                ("_index", (2, base + 8510)), ("_MoveQX", symbols["_MoveQY"]),
                ("_waspVelShift", symbols["_headVelShift"]),
                ("_headVelShift", symbols["_waspVelShift"]),
            ):
                with self.subTest(release=release, symbol=symbol, location=location), self.assertRaises(ValueError):
                    check_layout({**symbols, symbol: location}, debug, bss, variant)


if __name__ == "__main__":
    unittest.main()
