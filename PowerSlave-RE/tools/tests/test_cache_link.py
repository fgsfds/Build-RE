"""Exercise native Watcom placements without the compiler or runtime library."""
from pathlib import Path
from struct import pack
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_engine_link import in_object_order
from wlink_verification import compare_object, compare_operands, contributions, verify_object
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

    def test_native_same_module_data_pointer_must_name_the_placed_object(self):
        sections = [None, dict(name="_DATA", cls="DATA", data=b"ABC" + bytes(5))]
        parts = {"_DATA": (2, 4, 8)}
        pointer = Fixup(1, 4, 4, 9, False, (5, None), (2, 1), 0)
        symbols = {"_buffer": (2, 4), "_pointer": (2, 8)}
        publics = [(1, 0, "_buffer"), (1, 4, "_pointer")]
        image = SimpleNamespace(payload=bytes(4) + b"ABC" + bytes(1) + pack("<I", 4),
                                fixup_pages=[[(7, 0, 8, 2)]], object_offset=lambda n: 0,
                                objects=((0,), (12,)))
        with patch("wlink_verification.read_object", return_value=(sections, publics)), \
                patch("wlink_verification.read_fixups", return_value=[pointer]), \
                patch("wlink_verification.read_externals", return_value=[None, "_buffer"]):
            verify_object(image, symbols, parts, b"")
            image.fixup_pages = [[]]
            with self.assertRaisesRegex(ValueError, "relocations"):
                verify_object(image, symbols, parts, b"")
            image.fixup_pages = [[(7, 0, 8, 2)]]
            image.payload = image.payload[:-4] + pack("<I", 5)
            with self.assertRaisesRegex(ValueError, "pointer"):
                verify_object(image, symbols, parts, b"")

    def test_empty_default_bss_and_explicit_storage_are_both_checked(self):
        header = "C:\\vdata.c _BSS BSS 0002:00000010 ! 00000000\n"
        body = "           _BSS BSS 0002:00000010 ! 00000004\n"
        parts = contributions(header + body, "vdata.c", required={"_BSS"})
        self.assertEqual(parts, {("_BSS", 0): (2, 16, 0), "_BSS": (2, 16, 4)})
        for bad in (header + header + body, header + body + body,
                    header + body.replace("00000010", "00000014")):
            with self.assertRaises(ValueError):
                contributions(bad, "vdata.c", required={"_BSS"})
        sections = [None, dict(name="_BSS", cls="BSS", data=b""),
                    dict(name="_BSS", cls="BSS", data=bytes(4))]
        image = SimpleNamespace(payload=bytes(16), object_offset=lambda n: 0, objects=((0,), (20,)))
        publics = [(2, 0, "_state")]
        with patch("wlink_verification.read_object", return_value=(sections, publics)), \
                patch("wlink_verification.read_fixups", return_value=[]):
            verify_object(image, {"_state": (2, 16)}, parts, b"")
            publics[0] = (1, 0, "_state")
            with self.assertRaisesRegex(ValueError, "placement"):
                verify_object(image, {"_state": (2, 16)}, parts, b"")
            publics[0] = (2, 0, "_state")
            sections[2]["data"] = b"\0\0\0\1"
            with self.assertRaisesRegex(ValueError, "Nonzero BSS"):
                verify_object(image, {"_state": (2, 16)}, parts, b"")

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

    def test_engine_entries_are_complete_and_follow_object_order(self):
        unit = {"functions": ["second_", "first_"]}
        entries = [(1, 0, "first_"), (1, 10, "second_")]

        def ordered(rows):
            with patch("check_engine_link.read_object", return_value=([None, {"cls": "CODE"}], rows)):
                return in_object_order(unit, b"")["functions"]

        self.assertEqual(ordered(entries[::-1]), ["first_", "second_"])
        self.assertEqual(unit["functions"], ["second_", "first_"])
        for invalid in (entries[1:], entries + [(1, 20, "extra_")],
                        [(1, 1, "first_"), entries[1]], [entries[0], (1, 0, "second_")]):
            with self.assertRaisesRegex(ValueError, "entries"):
                ordered(invalid)

    def test_local_cache_limit_can_share_a_name_with_an_engine_public(self):
        # Both index spaces use the same name, but only LEXTDEF binds LPUBDEF.
        name = b"\x06_limit\x00"
        external = b"\x8c\x09\x00" + name + b"\x00"
        local = b"\xb4\x09\x00" + name + b"\x00"
        raw = (b"\xa1" + bytes(4)) * 2
        symbols = {"_limit": (2, 128)}
        parts = {"_TEXT": (1, 0, 10), "_DATA": (2, 24, 8)}
        code = b"\xa1" + pack("<I", 128) + b"\xa1" + pack("<I", 28)
        image = SimpleNamespace(payload=code, fixup_pages=[[(7, 0, 1, 2), (7, 0, 6, 2)]])
        fixups = [Fixup(1, off, 4, 9, False, (5, 0), (2, idx), 0) for off, idx in ((1, 1), (6, 2))]

        def sections(blob, local_publics):
            local_publics.append((2, 4, "_limit"))
            return [None, dict(name="_TEXT", data=raw), dict(name="_DATA", data=bytes(8))], []

        with patch("wlink_verification.read_object", side_effect=sections), \
                patch("wlink_verification.read_fixups", return_value=fixups):
            self.assertEqual(compare_object(image, symbols, parts, raw, external + local), (0, 2))
            self.assertEqual(symbols["_limit"], (2, 128))
            for blob in (external + external, local + external, local + local):
                with self.assertRaisesRegex(ValueError, "absolute target"):
                    compare_object(image, symbols, parts, raw, blob)
            with self.assertRaisesRegex(ValueError, "scope"):
                compare_object(image, symbols, parts, raw, external + local.replace(b"_limit", b"_other"))

    def test_conditional_tail_requires_named_condition_ret_and_exact_public(self):
        parts = {"_TEXT": (1, 0, 7)}
        fixup = Fixup(1, 2, 4, 9, True, (5, None), (2, 1), 0)

        def check(op=b"\x0f\x85", end=b"\xc3", name="jne parse_", dest=80, addend=0):
            raw = op + pack("<i", addend) + end
            native = op + pack("<i", dest - 6) + end
            image = SimpleNamespace(payload=native, fixup_pages=[[]])
            return compare_operands(image, {"parse_": (1, 80)}, parts, raw, raw, [fixup],
                                    [None, "parse_"], {1: "_TEXT"}, tail_targets=(name,))

        self.assertEqual(check(), (0, 0))
        for changes in (dict(op=b"\x0f\x84"), dict(op=b"\x90\xe9"), dict(end=b"\x90"),
                        dict(name="parse_"), dict(name="jne other_"), dict(dest=81),
                        dict(dest=81, addend=1)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check(**changes)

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
