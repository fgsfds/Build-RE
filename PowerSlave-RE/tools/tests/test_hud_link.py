"""Check the original status storage, all nine strings and the isolated HUD driver."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from c_literals import literal_index, ordered_literals
from c_restoration import RELEASE_DEFINES, restored_debug
from check_hud_link import check_driver, check_storage
from timezone_scene_data import fields


class HudLayoutTests(unittest.TestCase):
    def test_original_hud_layout(self):
        for release, (variant, _) in RELEASE_DEFINES.items():
            debug = restored_debug(release)
            check_storage(debug, variant)
            items = fields("status_item_sequence_offsets", release)
            self.assertEqual((items.origin, len(items.body)), (debug.symbol("status.c", "_nItemSeqOffset", 3), 14))
            for other in {"us", "eu", "sept"} - {variant}:
                with self.subTest(release=release, other=other), self.assertRaises(ValueError):
                    check_storage(debug, other)
            for name in (b"_StatusAnim", b"_message_text", b"_nCounterDest", b"_nFirstAnim",
                         b"_StatusAnimFlags", b"_nDigit", b"_nMaskY", b"_textpages", b"_nItemSeqOffset"):
                changed = tuple((a + 1, s, m, k, n) if n == name else (a, s, m, k, n)
                                for a, s, m, k, n in debug.globals)
                with self.subTest(release=release, name=name), self.assertRaises(ValueError):
                    check_storage(replace(debug, globals=changed), variant)

    def test_complete_hud_literals(self):
        data = (b"illegal value for nPlayerLives #%d\n\0status.msk\0%d\0%d.%02d\0GAME OVER\0"
                b"X %d\0Y %d\0HOLLY: %s\0S E R P E N T   C A M\0")
        uses = [0, 36, 47, 50, 58, 68, 73, 78, 88]
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            base, = literal_index(release)[data[:36]]
            start = debug.symbol("status.c", "DrawStatus_", 1)
            targets = [base + pos for pos in uses]
            args = release, debug, start, 1
            self.assertEqual(ordered_literals(*args, data, targets, uses), dict(zip(uses, targets)))
            for other, sites in ((data[:-1], uses), (data + b"\0", uses), (data, uses[:-1]),
                                 (data.replace(b"C A M", b"C A N"), uses), (data, [*uses[:-1], 89])):
                with self.subTest(release=release, sites=sites), self.assertRaises(ValueError):
                    ordered_literals(*args, other, targets, sites)

    def test_hud_driver_storage(self):
        # Relative addresses from the isolated driver map are the same
        # for all three variants. Private counters occupy the two gaps.
        positions = {
            "nPlayerScore": 0, "nPlayerLives": 16, "nPlayerItem": 32, "nItemMagic": 48,
            "message_text": 64, "tilesizy": 144, "startdmost": 176, "statusmask": 200,
            "StatusAnim": 224, "PlayerList": 624, "SeqSize": 1136, "nNetPlayerCount": 1676,
            "nNetTime": 1680, "totalclock": 1684, "totalmoves": 1688, "nLocalPlayer": 1696,
            "nCounter": 1700, "magicperline": 1704, "airperline": 1708, "nCounterDest": 1712,
            "healthperline": 1716, "nAirFrames": 1720, "nDigit": 1724, "StatusAnimsFree": 1730,
            "StatusAnimFlags": 1780, "nItemSeqOffset": 1830, "SeqOffsets": 1892, "nViewTop": 1946,
            "nSnakeCam": 1948, "nTotalPlayers": 1950, "bFullScreen": 1952, "lastfps": 1954,
            "nViewBottom": 1956, "nViewRight": 1958, "bCoordinates": 1960, "bHolly": 1962,
            "nViewLeft": 1964, "inita": 1966, "nHealthFrame": 1968, "nMaskY": 1970,
            "nScreenHeight": 1972, "nMagicFrames": 1974, "barpages": 1976, "textpages": 1978,
            "message_timer": 1980, "nItemFrames": 1982, "nItemAltSeq": 1984, "nItemFrame": 1986,
            "nMagicFrame": 1988, "statusx": 1990, "statusy": 1992, "bHiRes": 1994, "screensize": 1996,
            "nScreenWidth": 1998, "nHealthFrames": 2000, "nItemSeq": 2002, "nStatusSeqOffset": 2004,
            "airpages": 2006, "ammodelay": 2008, "ammopages": 2010, "nFirstAnim": 2012,
            "nLastAnim": 2014, "nHealthLevel": 2016, "nMagicLevel": 2018, "nMeterRange": 2020,
            "numpages": 2022, "nAnimsFree": 2024, "airframe": 2026, "sprite": 2028,
        }
        base = 0x2500
        parts = {"_BSS": (2, base, 2157), "_DATA": (2, 50, 3)}
        symbols = {"_" + name: (2, base + at) for name, at in positions.items()}
        symbols["_sHollyStr"] = (2, 50)
        check_driver(symbols, parts)
        for name, (_, at) in symbols.items():
            for changed in ((1, at), (2, at + 1)):
                with self.subTest(name=name, changed=changed), self.assertRaises(ValueError):
                    check_driver({**symbols, name: changed}, parts)
        for gap in (1648, 1692):
            with self.assertRaises(ValueError):
                check_driver({**symbols, "_alias": (2, base + gap)}, parts)
        for name, (obj, at, size) in parts.items():
            with self.assertRaises(ValueError):
                check_driver(symbols, {**parts, name: (obj, at, size - 1)})


if __name__ == "__main__":
    unittest.main()
