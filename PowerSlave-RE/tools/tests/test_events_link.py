"""Verify the release run-list pools and the isolated event test layout."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c_restoration import RELEASE_DEFINES, restored_debug
from check_events_link import check_driver_layout, check_runlist_storage


class EventLayoutTests(unittest.TestCase):
    def test_dispatch_owner_and_complete_pools(self):
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            check_runlist_storage(debug, release)
            for other in set(RELEASE_DEFINES) - {release}:
                with self.subTest(release=release, other=other), self.assertRaises(ValueError):
                    check_runlist_storage(debug, other)
            for name in (b"_funclist", b"FuncElev_", b"FuncQueen_", b"_RunCount", b"_nStackCount",
                         b"_sRunStack", b"_RunFree", b"_channel", b"_RunData", b"_nRadialOwner",
                         b"_nRadialDamage", b"_nDamageRadius", b"_RunChain", b"_NewRun"):
                changed = tuple((a + 1, s, m, k, n) if n == name else (a, s, m, k, n)
                                for a, s, m, k, n in debug.globals)
                with self.subTest(release=release, name=name), self.assertRaises(ValueError):
                    check_runlist_storage(replace(debug, globals=changed), release)

    def test_event_bss_accounts_for_the_extra_retail_callback(self):
        base = 0x2100
        for september in (False, True):
            shrink = 4 if september else 0
            positions = {
                "_PlayerList": 0, "_sintable": 512, "_channel": 4608, "_sRunStack": 37376,
                "_RunFree": 38176, "_wall": 89376, "_RunData": 89472, "_StaticSound": 294304,
                "_nRadialOwner": 294324, "_nDamageRadius": 294328, "_nRadialDamage": 294332,
                "_totalmoves": 294336, "_nStackCount": 294340, "_funclist": 294344,
                "_sector": 294502, "_nSwitchSound": 294576, "_ChannelList": 294578,
                "_RunCount": 294580, "_RunChain": 294582, "_ChannelLast": 294584,
                "_nRadialSpr": 294586, "_NewRun": 294588, "_sprite": 294590,
            }
            symbols = {n: (2, base + at - (shrink if at >= 294502 else 0)) for n, at in positions.items()}
            size = 294719 - shrink
            bss = (2, base, size)
            check_driver_layout(symbols, bss, september)
            with self.assertRaises(ValueError):
                check_driver_layout(symbols, bss, not september)
            with self.assertRaises(ValueError):
                check_driver_layout(symbols, (2, base, size - 1), september)
            for name, (_, at) in symbols.items():
                for changed in ((1, at), (2, at + 1)):
                    with self.subTest(name=name, changed=changed), self.assertRaises(ValueError):
                        check_driver_layout({**symbols, name: changed}, bss, september)
            for private in (294272, 294308):
                with self.assertRaises(ValueError):
                    check_driver_layout({**symbols, "_alias": (2, base + private)}, bss, september)


if __name__ == "__main__":
    unittest.main()
