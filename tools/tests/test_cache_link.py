"""Exercise native Watcom placements without the compiler or runtime library."""
from pathlib import Path
from struct import pack
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wlink_verification import compare_operands, contributions, verify_object
from omf_fixups import Fixup


class CacheLinkTests(unittest.TestCase):
    def test_map_distinguishes_contributions_and_rejects_ambiguity(self):
        cache = (
            "C:\\cache1d.c  _TEXT CODE 0001:00000010 ! 0000079f\n"
            "              CONST DATA 0002:00000004 ! 00000106\n"
            "              CONST2 DATA 0002:0000017c ! 00000000\n"
            "              _DATA DATA 0002:0000017c ! 00000018\n"
            "              _BSS BSS 0002:0000069c ! 0000c010\n"
        )
        text = cache.replace("cache1d", "grpslot") + cache + cache.replace("cache1d", "ctest")
        self.assertEqual(contributions(text, "cache1d.c")["_BSS"], (2, 0x69c, 0xc010))
        for bad in (cache + cache, cache.replace("CONST2", "EXTRA"), cache.replace("C:", "D:")):
            with self.assertRaises(ValueError):
                contributions(bad, "cache1d.c")

    def test_public_data_and_bss_placement(self):
        parts = {"_DATA": (2, 0, 4), "_BSS": (2, 4, 4)}
        sections = [None, dict(name="_DATA", data=b"test"), dict(name="_BSS", data=bytes(4))]
        pubs = [(1, 0, "_init"), (2, 0, "_ptr")]
        image = SimpleNamespace(payload=b"codetest", object_offset=lambda n: 4, fixup_pages=[[]],
                                objects=((4,), (8,)))
        symbols = {"_init": (2, 0), "_ptr": (2, 4)}
        with patch("wlink_verification.read_object", return_value=(sections, pubs)):
            verify_object(image, symbols, parts, b"")
            with self.assertRaisesRegex(ValueError, "placement"):
                verify_object(image, dict(symbols, _ptr=(2, 5)), parts, b"")
            for data in (b"codeTest", b"codetest\0"):
                image.payload = data
                with self.assertRaises(ValueError):
                    verify_object(image, symbols, parts, b"")

    def test_native_relative_call_and_split_data_operand(self):
        placed = 4088
        raw = b"\xe8" + bytes(4) + b"\xa1" + pack("<i", -2) + b"\xc3"
        linked = b"\xe8" + pack("<i", 30 - placed - 5) + b"\xa1" + pack("<I", 98) + b"\xc3"
        fixups = [Fixup(1, off, 4, 9, idx == 1, (5, 0), (2, idx), 0)
                  for off, idx in ((1, 1), (6, 2))]
        pages = [[(7, 0, 4094, 2)], [(7, 0, -2, 2)]]

        def compare(code=linked, records=pages, fixes=fixups):
            image = SimpleNamespace(payload=bytes(placed) + code, fixup_pages=records)
            return compare_operands(image, {"read_": (1, 30), "_slot": (2, 100)},
                                    {"_TEXT": (1, placed, len(raw))}, raw, raw, fixes,
                                    [None, "read_", "_slot"], {1: "_TEXT"})

        self.assertEqual(compare(), (1, 2))
        for pos in range(len(linked)):
            bad = bytearray(linked)
            bad[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                compare(code=bad)
        for records in (pages[:1], [pages[0] * 2, pages[1]], [pages[0], [(7, 16, -2, 2)]],
                        [[(7, 0, 4094, 1)], pages[1]]):
            with self.assertRaisesRegex(ValueError, "relocation"):
                compare(records=records)
        with self.assertRaisesRegex(ValueError, "overlapping"):
            compare(fixes=fixups + fixups)
