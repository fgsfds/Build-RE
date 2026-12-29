"""Contracts for the source-built Watcom runtime members."""
from collections import Counter
import json
import struct
from types import SimpleNamespace
import unittest

import emu387
import link_libraries
import omf_contributions
import runtime_layout as runtime
from rdh import ROOT
from verify_ci_build import INPUTS


def change_record(blob, record, edit, *, segment=None, occurrence=1):
    """Create a valid OMF record with an intentionally different payload."""
    pos = 0
    while pos < len(blob):
        kind, size = struct.unpack_from("<BH", blob, pos)
        end = pos + 3 + size
        if kind == record and (segment is None or blob[pos + 3] == segment):
            occurrence -= 1
            if occurrence:
                pos = end
                continue
            data = edit(blob[pos + 3:end - 1])
            new = struct.pack("<BH", kind, len(data) + 1) + data
            assert new != blob[pos:end - 1]
            return blob[:pos] + new + bytes([-sum(new) & 255]) + blob[end:]
        pos = end
    raise AssertionError(f"Missing OMF record {record:#x}")


class RuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        archive = INPUTS / "watcom/LIB386/DOS/CLIB3R.LIB"
        cls.objects = dict(link_libraries.members(archive.read_bytes()))
        cls.emulator = dict(link_libraries.members(archive.with_name("EMU387.LIB").read_bytes()))
        layout = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())
        cls.rows = runtime.placements(layout["watcom"]["sections"])
        math = archive.parents[1] / "MATH387R.LIB"
        cls.math = dict(link_libraries.members(math.read_bytes()))
        cls.math_rows = runtime.math_placements(layout["math"]["sections"])

    def test_port_intrinsics_match_clib_interfaces(self):
        for name, opcode in (("inp", "ec"), ("inpw", "66ed"),
                             ("outp", "ee"), ("outpw", "66ef")):
            with self.subTest(name=name):
                source = runtime.source_path(name).read_text(encoding="ascii")
                self.assertIn(f"#pragma intrinsic({name})", source)
                code, refs, exports, _ = link_libraries.read_section(self.objects[name], 1)
                self.assertEqual((exports, refs), ([(0, name + "_")], []))
                prefix, suffix = ("5289c229c0", "5ac3") if name.startswith("in") else (
                    "5389c388d089da" if name == "outp" else "5389c389d089da", "5bc3")
                self.assertEqual(code, bytes.fromhex(prefix + opcode + suffix))
                self.assertEqual(runtime.inline_bytes(name, source, code), 0)

    def test_interrupt_control_from_clib(self):
        entries = {"disable": (0x61e37, b"\xfa\xc3"), "enable": (0x61e39, b"\xfb\xc3")}
        engine = json.loads((ROOT / "tools/data/enginera-bindings.json").read_bytes())["ENGINE"]
        for name, (address, body) in entries.items():
            self.assertIn(name, runtime.CLIB_C)
            source = runtime.source_path(name).read_text(encoding="ascii")
            self.assertEqual(runtime.inline_bytes(name, source, body), int(name == "enable"))
            row, = (r for r in self.rows if r["member"] == name)
            self.assertEqual((row["address"], row["size"], row["bindings"]), (hex(address), 2, {}))
            symbol = "_" + name + "_"
            self.assertEqual(engine[symbol], [1, address - 0x10000])
            self.assertEqual(link_libraries.read_section(self.objects[name], row["section"])[:3],
                             (body, [], [(0, symbol)]))

    def test_startup_owns_entry_and_null_area(self):
        blob = self.objects["cstrt386"]
        self.assertIs(runtime.qualify("cstrt386", blob, blob), blob)
        sections, groups, entries, names, fields = runtime.startup_contribution(blob)
        self.assertEqual([(sections[i]["name"], len(sections[i]["data"])) for i in (1, 2, 3, 4, 18)],
                         [("_TEXT", 727), ("_DATA", 8), ("BEGTEXT", 16),
                          ("_NULL", 4), ("STACK", 4096)])
        self.assertEqual(groups, [("DGROUP", (18, 17, 15, 14, 13, 12, 11, 10, 9, 8, 7, 16, 6, 5, 4, 2))])
        self.assertEqual([e for e in entries if e[0] == 1],
                         [(1, 0, "_cstart_"), (1, 655, "__exit_"),
                          (1, 657, "__do_exit_with_msg__"), (1, 716, "__GETDS")])
        self.assertEqual(sections[4]["data"], b"\x01\x01\x01\0")
        self.assertEqual((len(names) - 1, len(fields), sum(f.relative for f in fields)), (23, 34, 3))
        self.assertFalse(any(sections[18]["initialized"]))
        rows = [r for r in self.rows if r["member"] == "cstrt386"]
        self.assertEqual([r["address"] for r in rows], ["0x10000", "0x5fe60"])
        for row in rows:
            with self.assertRaisesRegex(ValueError, "placements"):
                runtime.placements([r for r in self.rows if r != row])

        for kind, segment in ((0x8a, None), (0x9a, None), (0x9d, None), (0xa0, 3), (0xa0, 4)):
            changed = change_record(blob, kind, lambda d: d[:-1] + bytes((d[-1] ^ 1,)), segment=segment)
            with self.assertRaises(ValueError):
                runtime.qualify("cstrt386", blob, changed)

    def test_checked_division_dispatch_and_private_call_targets(self):
        blob = self.objects["chipd32"]
        self.assertIs(runtime.qualify("chipd32", blob, blob), blob)
        sections, publics, private, fields = runtime.division_contribution(blob, archive=True)
        self.assertEqual([(s["name"], len(s["data"])) for s in sections[1:]],
                         [("_TEXT", 1820), ("_DATA", 0), ("DATA32", 284),
                          ("CONST32", 0), ("BSS32", 0)])
        self.assertEqual([o for _, o, _ in publics], [279, 1497, 1516, 1592, 1668, 1744])
        self.assertEqual([o for _, o, _ in private], [0, 1459, 1478])
        self.assertEqual([f.offset for f in fields if f.segment == 1],
                         [40, 110, 118, 133, 141, 248, 285])
        self.assertEqual([(f.offset, f.target) for f in fields if f.segment == 3],
                         [(i, (0, 1)) for i in range(28, 284, 4)])

        def flip(data):
            data = bytearray(data)
            data[index] ^= 1
            return bytes(data)

        for record, segment, occurrence, index in (
                (0x9a, None, 1, 2),                 # DGROUP order
                (0xb6, None, 1, 3),                 # private name
                (0xa0, 3, 1, 3 + 28),              # first dispatch entry
                (0xa0, 1, 2, 3 + 0x60b - 0x3f4),  # CALL displacement
                (0x9d, None, 1, 1)):                # first dispatch fixup
            with self.subTest(record=record, index=index):
                changed = change_record(blob, record, flip, segment=segment, occurrence=occurrence)
                with self.assertRaises(ValueError):
                    runtime.qualify("chipd32", blob, changed)

    def test_complete_inventory_and_repeated_placement(self):
        sources = {p.stem for p in runtime.SOURCE.glob("*.c")}
        self.assertEqual(sources, set(runtime.C_SOURCES))
        assembly = {p.stem for p in runtime.SOURCE.glob("*.asm")}
        self.assertEqual(assembly, set(runtime.ASSEMBLY_SOURCES))
        self.assertFalse(sources & assembly)
        self.assertEqual(sources | assembly, set(runtime.SOURCES))
        for name, addresses in (("fmemcpy", ["0x61987", "0x62a66"]),
                                ("strcpy", ["0x61e18", "0x62682"])):
            repeated = [r for r in self.rows if r["member"] == name]
            self.assertEqual([r["address"] for r in repeated], addresses)
            first, second = repeated
            for invalid in (self.rows + [first], [r for r in self.rows if r != first],
                            [first if r == second else r for r in self.rows],
                            [dict(r, sha256="0" * 64) if r == second else r for r in self.rows]):
                with self.subTest(member=name), self.assertRaisesRegex(ValueError, "placements"):
                    runtime.placements(invalid)
        with self.assertRaisesRegex(ValueError, "complete"):
            link_libraries.verify(None, {}, {}, None, runtime_objects={})

    def test_emulator_preserves_groups_labels_sections_and_symbolic_fixups(self):
        blob = self.emulator["emu387"]
        self.assertIs(runtime.qualify("emu387", blob, blob), blob)
        sections, labels, names, fields = emu387.contribution("emu387", blob)
        self.assertEqual([len(s["data"]) for s in sections[1:]], [122, 12838])
        self.assertEqual([offset for _, offset, _ in labels], [888, 924, 1000])
        self.assertEqual(names[1:], ["__GETDS", "___FPE_handler"])
        self.assertEqual((len(fields), sum(f.relative for f in fields)), (692, 292))

        def flip(data):
            changed = bytearray(data)
            changed[pos] ^= 1
            return bytes(changed)

        for record, pos, error in (
                (0x9a, 0, "segments"),  # DGROUP
                (0xa3, -1, "sections"),  # initialized state
                (0xa1, -1, "sections"),  # positive zero
                (0x90, 15, "publics"),
                (0x8c, 1, "externals"),
                (0x9d, 3, "fixups"),  # frame
                (0x9d, 4, "fixups"),  # target segment
                (0x9d, 5, "fixups")):  # explicit displacement
            with self.subTest(record=record, byte=pos):
                bad = change_record(blob, record, flip)
                with self.assertRaisesRegex(ValueError, error):
                    runtime.qualify("emu387", blob, bad)

    def test_emulator_callbacks_and_in_place_addends(self):
        blob = self.emulator["386inite"]
        _, _, _, fields = emu387.contribution("386inite", blob)
        self.assertEqual([(x.segment, x.offset, x.displacement, x.relative) for x in fields],
                         [(2, 2, 0, False), (5, 2, 5, False),
                          (7, 1, 0, True), (7, 6, 0, True)])
        self.assertEqual([f.frame for f in fields if f.relative], [(5, None), (5, None)])
        # Move the YI offset from FIXUPP into the last four bytes of LEDATA.
        data = change_record(blob, 0xa0, lambda d: d[:-4] + struct.pack("<I", 5), segment=5)
        with self.assertRaisesRegex(ValueError, "fixups"):
            runtime.qualify("386inite", blob, data)
        candidate = change_record(data, 0x9c, lambda d: d[:-4] + bytes(4), occurrence=2)
        self.assertIs(runtime.qualify("386inite", blob, candidate), candidate)

    def test_emulator_assembly_excludes_all_tables_and_state(self):
        layout = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())["emu"]
        with self.assertRaisesRegex(ValueError, "both"):
            emu387.placements({"sections": layout["sections"][:1]})
        for row in emu387.placements(layout):
            key = row["member"]
            data, fields, labels, _ = link_libraries.read_section(self.emulator[key], row["section"])
            targets = {s: [n, int(at, 16)] for s, (n, at) in row["bindings"].items()}
            sites = link_libraries.apply_fixups(data, fields, labels, 1, int(row["address"], 16), targets)
            image = SimpleNamespace(blob=data, file_offset=lambda _: 0)
            counts = emu387.measure(image, row)
            self.assertEqual(counts["compiler"] + counts["inline"], 0)
            if key == "386inite":
                self.assertEqual((counts["assembly"], len(sites)), (10, 0))
                continue
            self.assertEqual((counts["assembly"], counts["data_bytes"], len(sites)), (11138, 1700, 400))
            data[0x239f] ^= 1
            with self.assertRaisesRegex(ValueError, "tables"):
                emu387.measure(image, row)

    def test_member_contributions_and_state(self):
        data = {}
        for row in self.rows:
            n = row["member"]
            if n not in runtime.ALIASES:
                blob = self.objects[n]
                self.assertIs(runtime.qualify(n, blob, blob), blob)
            for entry in row.get("data", []):
                data[n] = (entry["offset"], entry["size"])
        self.assertEqual(data["rand"], ("0xb22c", 4))
        self.assertEqual(data["strtok"], ("0xb230", 4))
        self.assertEqual(data["bits"], ("0x9254", 8))
        self.assertEqual(data["nmalloc"], ("0xd298", 12))

    def test_memset_calls_the_same_code_frame_and_byte_fill_entry(self):
        original = self.objects["set386"]
        _, calls, entries, _ = link_libraries.read_section(original, 1)
        self.assertEqual(entries, [(0, "memset_")])
        self.assertEqual(calls, [(17, True, "__STOSB", 0)])
        _, _, fills, _ = link_libraries.read_section(self.objects["__stos"], 1)
        self.assertEqual(fills, [(0, "__STOSB"), (55, "__STOSD")])
        rows = {row["member"]: row for row in self.rows}
        self.assertEqual(rows["set386"]["bindings"]["__STOSB"],
                         [1, hex(int(rows["__stos"]["address"], 16) - 0x10000)])

        # Even a same-segment call must retain the original target frame.
        candidate = change_record(original, 0x9d, lambda d: d[:2] + b"\x06\x01\x01")
        with self.assertRaisesRegex(ValueError, "fixups"):
            runtime.qualify("set386", original, candidate)
        for index, value in ((1, 16), (2, 0x16), (3, 2)):
            changed = change_record(candidate, 0x9d,
                                    lambda d: d[:index] + bytes([value]) + d[index + 1:])
            with self.subTest(index=index), self.assertRaisesRegex(ValueError, "fixups"):
                runtime.qualify("set386", original, changed)

    def test_calendar_entries_and_storage(self):
        for name, size, entries in (
                ("gtctm", 195, [(0, "__getctime_")]),
                ("gmtime", 320, [(0, "__brktime_"), (277, "_gmtime_"), (307, "gmtime_")]),
                ("mktime", 340, [(0, "mktime_")]),
                ("tzset", 976, [(0, "__CacheOSTZ_"), (108, "tzset_"), (122, "__parse_tz_")]),
                ("asctime", 331, [(51, "_asctime_"), (288, "_ctime_"),
                                  (313, "ctime_"), (318, "asctime_")])):
            with self.subTest(name=name):
                code, _, labels, _ = link_libraries.read_section(self.objects[name], 1)
                self.assertEqual((len(code), labels), (size, entries))
                self.assertIn(name, runtime.C_MEMBERS)
        tables = link_libraries.read_section(self.objects["asctime"], 3)[0]
        months = zip(tables[:12], tables[12:24], tables[24:36])
        days = zip(tables[36:43], tables[43:50], tables[50:])
        self.assertEqual(b"".join(map(bytes, months)), b"JanFebMarAprMayJunJulAugSepOctNovDec")
        self.assertEqual(b"".join(map(bytes, days)), b"SunMonTueWedThuFriSat")
        self.assertEqual([(offset, len(code)) for offset, code in runtime.inline_sites("gtctm")],
                         [(9, 17), (109, 17), (58, 10)])

    def test_timezone_defaults_and_name_pointers(self):
        obj = self.objects["tzset"]
        self.assertEqual(link_libraries.read_section(obj, 2)[0], b"TZ\0")
        data, fields, labels, _ = link_libraries.read_section(obj, 4)
        self.assertEqual(len(data), 158)
        self.assertEqual(labels, [(0, "___start_dst"), (36, "___end_dst"), (72, "_timezone"),
                                  (76, "___dst_adjust"), (80, "_daylight"), (146, "_tzname")])
        self.assertEqual(struct.unpack_from("<9i", data), (0, 0, 2, 1, 3, 0, 0, 0, 0))
        self.assertEqual(struct.unpack_from("<9i", data, 36), (0, 0, 1, 5, 9, 0, 0, 0, 0))
        self.assertEqual(struct.unpack_from("<3i", data, 72), (18000, 3600, 1))
        self.assertEqual(data[84:146], struct.pack("<31s31s", b"EST", b"EDT"))
        self.assertEqual(fields, [(146, False, "_stzone", 0), (150, False, "_dtzone", 0)])
        self.assertEqual(struct.unpack_from("<I", data, 154), (1,))

    def test_runtime_exit_callbacks_and_capacity(self):
        state, fields, names, _ = link_libraries.read_section(self.objects["exit"], 4)
        self.assertEqual(state, bytes(12))
        self.assertEqual(names, [(0, "___atexit"), (4, "___int23_exit"), (8, "___FPE_handler_exit")])
        self.assertEqual(fields, [(0, False, "_null_exit_rtn_", 0), (4, False, "__null_int23_exit_", 0),
                                  (8, False, "_null_exit_rtn_", 0)])
        rows = {row["member"]: row for row in self.rows}
        self.assertEqual(rows["exit"]["data"][0]["offset"], rows["atexit"]["bindings"]["___atexit"][1])
        space, fields, names, _ = link_libraries.read_section(self.objects["atexit"], 5)
        self.assertEqual((len(space), fields, names), (132, [], [(0, "__ExitList"), (128, "__ExitCount")]))

    def test_radix_limits_and_error_table(self):
        code, fields, labels, _ = link_libraries.read_section(self.objects["strtol"], 1)
        self.assertEqual((len(code), labels), (467, [(355, "strtoul_"), (365, "strtol_")]))
        self.assertIn((213, False, "_nearly_overflowing", -8), fields)
        data = link_libraries.read_section(self.objects["strtol"], 4)[0]
        self.assertEqual(struct.unpack("<35I", data), tuple(0xffffffff // n for n in range(2, 37)))

        data, fields, _, _ = link_libraries.read_section(self.objects["strerror"], 4)
        strings = link_libraries.read_section(self.objects["strerror"], 2)[0]
        self.assertEqual(struct.unpack_from("<I", data)[0], 15)
        self.assertEqual(len(fields), 16)
        self.assertEqual(strings[303:], b"unknown error\0")
        self.assertTrue(all(not rel and target == "@segment:CONST" and 0 <= addend < 303
                            for _, rel, target, addend in fields))

    def test_interrupt_frames_share_the_vector_table(self):
        blob = self.objects["intxa386"]
        code, fields, publics, _ = link_libraries.read_section(blob, 1)
        self.assertEqual(publics, [(0, "__int386x_"), (93, "_DoINTR_")])
        self.assertEqual(fields, [(62, False, "@segment:_TEXT", 222), (181, False, "@segment:_TEXT", 222)])
        self.assertEqual(len(code), 222 + 256 * 3)
        for vector in range(256):
            offset = 222 + 3 * vector
            slot = (0xcc, 0x90) if vector == 3 else (0xcd, vector)
            self.assertEqual(code[offset:offset + 3], bytes((*slot, 0xc3)))
        shifted = change_record(blob, 0x9d, lambda b: b[:5] + bytes([b[5] - 1]) + b[6:])
        with self.assertRaisesRegex(ValueError, "fixups"):
            runtime.qualify("intxa386", blob, shifted)

    def test_dos_error_entries_keep_the_translation_table_local(self):
        original = self.objects["dosret"]
        _, fields, publics, _ = link_libraries.read_section(original, 1)
        self.assertEqual(publics, [(0, "_dosret0_"), (7, "_dosretax_"), (11, "__set_errno_dos_")])
        self.assertIn((92, False, "_xlat", -3), fields)
        changed = change_record(original, 0xa1, lambda b: b[:-1] + bytes([b[-1] ^ 1]), segment=4)
        with self.assertRaisesRegex(ValueError, "sections"):
            runtime.qualify("dosret", original, changed)

    def test_public_alias_is_checked_at_the_canonical_entry(self):
        original = self.objects["toupper"]
        alias = b"\x09_toupper_" + bytes(5)
        candidate = change_record(original, 0x91, lambda b: b.removesuffix(alias))
        self.assertIs(runtime.qualify("toupper", original, candidate), candidate)
        moved = change_record(original, 0x91, lambda b: b[:-5] + b"\x01" + bytes(4))
        with self.assertRaisesRegex(ValueError, "labels"):
            runtime.qualify("toupper", moved, candidate)
        with self.assertRaisesRegex(ValueError, "alias"):
            runtime.qualify("toupper", original, original)

    def test_case_comparison_aliases_share_the_checked_entry(self):
        for name, alternatives in (("stricmp", ("_stricmp_", "strcmpi_")),
                                   ("strnicmp", ("_strnicmp_",))):
            aliases = b"".join(bytes([len(s)]) + s.encode("ascii") + bytes(5) for s in alternatives)
            original = self.objects[name]
            candidate = change_record(original, 0x91, lambda data: data.removesuffix(aliases))
            with self.subTest(name=name):
                self.assertIs(runtime.qualify(name, original, candidate), candidate)
                moved = change_record(original, 0x91, lambda data: data[:-5] + bytes([1]) + bytes(4))
                with self.assertRaisesRegex(ValueError, "labels"):
                    runtime.qualify(name, moved, candidate)

    def test_heap_aliases_precede_data_and_bss_labels(self):
        for name, alias in (("nmalloc", "malloc_"), ("nfree", "free_")):
            original = self.objects[name]
            entry = bytes([len(alias)]) + alias.encode("ascii") + bytes(5)
            candidate = change_record(original, 0x91, lambda data: data.removesuffix(entry))
            with self.subTest(name=name):
                self.assertIs(runtime.qualify(name, original, candidate), candidate)
                # The second PUBDEF belongs to DGROUP, after both CODE names.
                moved = change_record(candidate, 0x91, lambda d: d[:-5] + b"\x01" + bytes(4),
                                      segment=1)
                with self.assertRaisesRegex(ValueError, "labels"):
                    runtime.qualify(name, original, moved)
        original = self.objects["nmalloc"]
        candidate = change_record(original, 0x91, lambda d: d.removesuffix(b"\x07malloc_" + bytes(5)))
        changed = change_record(candidate, 0xa1, lambda d: d[:-1] + b"\x01", segment=4)
        with self.assertRaisesRegex(ValueError, "sections"):
            runtime.qualify("nmalloc", original, changed)

    def test_walk_alias_precedes_second_entry_and_resize_preserves_calls(self):
        original = self.objects["nheapwal"]
        alias = b"\x0a_heapwalk_" + bytes(5)
        candidate = change_record(original, 0x91, lambda d: d.replace(alias, b""))
        self.assertIs(runtime.qualify("nheapwal", original, candidate), candidate)
        _, fields, publics, _ = link_libraries.read_section(candidate, 1)
        self.assertEqual(publics, [(0, "_nheapwalk_"), (14, "__NHeapWalk_")])
        self.assertIn((8, True, "__NHeapWalk_", 0), fields)
        moved = change_record(candidate, 0x91, lambda d: d[:-5] + b"\x0f" + bytes(4))
        with self.assertRaisesRegex(ValueError, "labels"):
            runtime.qualify("nheapwal", original, moved)

        original = self.objects["nrealloc"]
        alias = b"\x08realloc_" + bytes(5)
        candidate = change_record(original, 0x91, lambda d: d.removesuffix(alias))
        self.assertIs(runtime.qualify("nrealloc", original, candidate), candidate)
        _, fields, _, _ = link_libraries.read_section(candidate, 1)
        self.assertEqual([(at, name) for at, relative, name, _ in fields if relative],
                         [(16, "_nmalloc_"), (30, "_nfree_"), (42, "_nmsize_"),
                          (51, "_nexpand_"), (78, "__ReAllocDPMIBlock_"), (94, "_nmalloc_"),
                          (135, "_nfree_"), (146, "_nexpand_")])

    def test_in_place_expansion_shares_entry_and_straddles_helper(self):
        code, fields, entries, _ = link_libraries.read_section(self.objects["nexpand"], 1)
        self.assertEqual((len(code), len(fields)), (560, 13))
        self.assertEqual(entries, [(0, "_nexpand_"), (0, "_expand_"), (56, "__HeapManager_expand_")])
        self.assertEqual([(at, name) for at, relative, name, _ in fields if relative],
                         [(35, "__HeapManager_expand_"), (440, "_nfree_"), (528, "__ExpandDGROUP_")])
        # Only the near wrapper calls this DS-specific helper.
        self.assertEqual([r["member"] for r in self.rows if "__HeapManager_expand_" in r["bindings"]],
                         ["nexpand"])
        self.assertEqual(code[21:23], bytes.fromhex("8cda"))  # mov dx,ds
        self.assertEqual(code[29:32], bytes.fromhex("6689d0"))  # mov ax,dx
        for branch, target in ((45, 455), (52, 552), (546, 16)):
            self.assertEqual(branch + 4 + struct.unpack_from("<i", code, branch)[0], target)

    def test_heap_growth_and_program_break(self):
        code, fields, entries, _ = link_libraries.read_section(self.objects["grownear"], 1)
        self.assertEqual((len(code), len(fields)), (1448, 49))
        self.assertEqual(entries, [(63, "__FreeDPMIBlocks_"), (155, "__ReAllocDPMIBlock_"),
                                   (526, "__LastFree_"), (991, "__ExpandDGROUP_")])
        calls = Counter(target for _, relative, target, _ in fields if relative)
        self.assertEqual(calls, {"__unlink_": 2, "__FreeDPMIBlocks_": 2, "__LinkUpNewMHeap_": 3,
                                 "_nfree_": 3, "__AdjustAmount_": 2, "RationalAlloc_": 1,
                                 "__CreateNewNHeap_": 1, "__brk_": 1, "__LastFree_": 1})
        code, fields, entries, _ = link_libraries.read_section(self.objects["sbrk386"], 1)
        self.assertEqual((len(code), len(fields)), (403, 16))
        self.assertEqual(entries, [(0, "sbrk_"), (200, "__brk_")])
        self.assertIn((191, True, "__brk_", 0), fields)

        # Each user expands the shared services at its own offsets.
        for name in ("grownear", "sbrk386"):
            source = runtime.source_path(name).read_text(encoding="ascii")
            source = source.replace('#include "rtbreak.h"', '')
            with self.subTest(member=name), self.assertRaisesRegex(ValueError, "Unreviewed"):
                runtime.inline_bytes(name, source, b"")
        header = runtime.HEADERS["rtbreak.h"].read_text(encoding="ascii")
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            runtime.inline_bytes("rtbreak.h", header.replace("int 31h", "int 21h"), b"")

    def test_strcpy_preserves_ecx_around_the_inline_pair_loop(self):
        code, fields, entries, _ = link_libraries.read_section(self.objects["strcpy"], 1)
        self.assertEqual((len(code), fields, entries), (31, [], [(0, "strcpy_")]))
        self.assertEqual(code[:1] + code[-2:], bytes.fromhex("5159c3"))
        source = runtime.source_path("strcpy").read_text(encoding="ascii")
        self.assertEqual(runtime.inline_bytes("strcpy", source, code), 28)
        for offset in (10, 27):  # Short exit and repeat displacements
            changed = bytearray(code)
            changed[offset] ^= 1
            with self.assertRaisesRegex(ValueError, "inline instructions differ"):
                runtime.inline_bytes("strcpy", source, changed)

    def test_runtime_code_excludes_embedded_data(self):
        image = SimpleNamespace(blob=bytearray(), file_offset=int)
        members = self.objects | self.math
        for row in self.rows + self.math_rows:
            start = int(row["address"], 16)
            code = link_libraries.read_section(members[row["member"]], row["section"])[0]
            image.blob.extend(bytes(max(0, start + len(code) - len(image.blob))))
            image.blob[start:start + len(code)] = code
        report = runtime.measure(image, self.rows, self.math_rows)
        self.assertEqual(sum(r["data_bytes"] for r in report.values()), 74 + 176 + 6 + 123 + 13)
        self.assertEqual(report["0x10000"]["assembly"], 3)
        self.assertEqual(report["0x5fe60"]["assembly"], 604)
        for address in ("0x61e18", "0x62682"):
            row = report[address]
            self.assertEqual((row["member"], row["compiler"], row["inline"]), ("strcpy", 3, 28))
        for address, row in report.items():
            self.assertEqual(row["compiler"] + row["assembly"] + row["inline"] + row["data_bytes"],
                             row["bytes"])
            if row["member"] in ("itoa", "ltoa"):
                self.assertEqual((row["compiler"], row["inline"], row["data_bytes"]), (101, 0, 37))
                image.blob[int(address, 16)] ^= 1
                with self.assertRaisesRegex(ValueError, "radix alphabet"):
                    runtime.measure(image, self.rows, self.math_rows)
                image.blob[int(address, 16)] ^= 1

        trap = report["0x88d5d"]
        self.assertEqual((trap["compiler"], trap["inline"], trap["data_bytes"]), (24, 8, 6))
        marker = 0x88d5d + 0x14
        self.assertEqual(image.blob[marker - 3:marker + 6], b"\xcc\xeb\x06WVIDEO")
        image.blob[marker] ^= 1
        with self.assertRaisesRegex(ValueError, "embedded data in enterdb"):
            runtime.measure(image, self.rows, self.math_rows)
        image.blob[marker] ^= 1

        power = report["0x890f0"]
        self.assertEqual((power["assembly"], power["data_bytes"]), (278, 176))
        image.blob[0x890f0 + 0x114 + 8] ^= 1
        with self.assertRaisesRegex(ValueError, "embedded data in i64ts386"):
            runtime.measure(image, self.rows, self.math_rows)

    def test_math_members_and_packed_scale_factors(self):
        layout = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())["math"]
        self.assertEqual({r["member"] for r in self.math_rows}, set(runtime.MATH_MEMBERS))
        for rows in (self.math_rows[1:], self.math_rows + self.math_rows[:1]):
            with self.assertRaisesRegex(ValueError, "math placements"):
                runtime.math_placements(rows)
        rows = runtime.data_placements(layout["data"], runtime.MATH_DATA)
        self.assertEqual([(r["member"], r["section"], r["size"]) for r in rows], [("fpow10", 3, 80)])
        data, fields, labels, _ = link_libraries.read_section(self.math["fpow10"], 3)
        self.assertEqual((fields, labels), ([], [(0, "__BigPow10Table")]))
        self.assertEqual(list(struct.iter_unpack("<Hd", data)),
                         [(n, float(10**n)) for n in (216, 108, 54, 27, 14, 8, 4, 1)])

    def test_complete_math_provider_and_10_0b_boundary(self):
        self.assertEqual(set(runtime.SOURCES) - set(runtime.BUNDLED_SOURCES), {"scale"})
        self.assertEqual(len(self.math_rows), 19)
        self.assertEqual(sum(row["size"] for row in self.math_rows), 4326)
        scale = next(r for r in self.math_rows if r["member"] == "scale")
        self.assertEqual(scale["data"], [{"section": 3, "offset": "0x926c", "size": 32}])
        code, fields, labels, _ = link_libraries.read_section(self.math["scale"], 1)
        self.assertEqual((len(code), labels), (350, [(0, "_Scale_"), (65, "_Scale10V_")]))
        self.assertEqual([(pos, symbol) for pos, _, symbol, _ in fields
                          if symbol in ("__chipbug", "__fdiv_m64")],
                         [(168, "__chipbug"), (188, "__fdiv_m64"),
                          (297, "__chipbug"), (313, "__fdiv_m64")])
        data, _, _, _ = link_libraries.read_section(self.math["scale"], 3)
        self.assertEqual(struct.unpack("<4Q", data),
                         (0x7ff0000000000000, 0xfff0000000000000,
                          0x7fefffffffffffff, 0xffefffffffffffff))
        entry = next(r for r in self.math_rows if r["member"] == "ftos")
        self.assertEqual(entry["data"], [{"section": 4, "offset": "0x14d40", "size": 4}])
        self.assertEqual(link_libraries.read_section(self.math["ftos"], 4)[0], struct.pack("<I", 17))
        code, fields, labels, _ = link_libraries.read_section(self.math["ftos"], 1)
        self.assertEqual((len(code), labels), (968, [(0, "_SetMaxPrec_"), (381, "_FtoS_")]))
        self.assertEqual([pos for pos, _, name, _ in fields if name == "__cvt_"], [747])
        code, fields, labels, _ = link_libraries.read_section(self.math["cvt"], 1)
        self.assertEqual((len(code), labels), (477, [(0, "__cvt_")]))
        self.assertEqual([(pos, name) for pos, _, name, _ in fields if name in ("_Scale_", "__Bin2String")],
                         [(270, "_Scale_"), (334, "_Scale_"), (433, "__Bin2String")])

    def test_default_math_handler_and_tail_jump(self):
        rows = {row["member"]: row for row in self.math_rows}
        self.assertEqual(rows["_matherr"]["data"][-1]["bindings"]["__matherr"], [1, "0x7c18a"])
        self.assertEqual(rows["__mtherr"]["bindings"]["matherr_"], [1, "0x7c1ae"])
        code, fields, labels, _ = link_libraries.read_section(self.math["__mtherr"], 1)
        self.assertEqual((len(code), fields, labels), (5, [(1, True, "matherr_", 0)], [(0, "__matherr")]))
        code, fields, labels, _ = link_libraries.read_section(self.math["matherr"], 1)
        self.assertEqual((len(code), fields, labels), (3, [], [(0, "matherr_")]))

    def test_math_name_and_error_pointer_tables(self):
        for key, section, first, count in (("math2err", 4, 0, 23), ("_matherr", 3, 4, 6)):
            obj = self.math[key]
            strings = link_libraries.read_section(obj, 2)[0]
            table, fields, _, _ = link_libraries.read_section(obj, section)
            self.assertEqual((len(table), table[:first]), (count * 4 + first, bytes(first)))
            expected = []
            pos = 0
            for i in range(count):
                expected.append((first + i * 4, False, "@segment:CONST", pos))
                pos = strings.index(0, pos) + 1
            self.assertEqual(fields, expected)
            self.assertEqual(strings[pos:], b" in \0" if key == "_matherr" else b"")
            row = next(row for row in self.math_rows if row["member"] == key)
            data = {r["section"]: r for r in row["data"]}
            self.assertEqual(data[section]["bindings"], {"@segment:CONST": [3, data[2]["offset"]]})

    def test_decimal_and_radix_conversion_members(self):
        for name in ("atoi", "atol"):
            code, fields, labels, _ = link_libraries.read_section(self.objects[name], 1)
            self.assertEqual((len(code), labels), (109, [(0, name + "_")]))
            self.assertEqual(fields, [(15, False, "__IsTable", 0), (62, False, "__IsTable", 0)])
        for name, entry, table in (("itoa", "utoa_", 76), ("ltoa", "ultoa_", 80)):
            original = self.objects[name]
            code, fields, labels, _ = link_libraries.read_section(original, 1)
            self.assertEqual(code[:37], runtime.RADIX_DIGITS)
            self.assertEqual(labels, [(37, entry), (111, name + "_"), (111, "_" + name + "_")])
            self.assertEqual(fields, [(table, False, "_Alphabet", 0), (130, True, entry, 0)])
            alias = b"\x06_" + name.encode() + b"_\x6f" + bytes(4)
            candidate = change_record(original, 0x91, lambda d: d.removesuffix(alias))
            self.assertIs(runtime.qualify(name, original, candidate), candidate)
            changed = change_record(candidate, 0xa1, lambda d: d.replace(b"0123", b"0124"), segment=1)
            with self.assertRaisesRegex(ValueError, "sections"):
                runtime.qualify(name, original, changed)

    def test_printf_engine_and_callbacks(self):
        obj = self.objects["prtf"]
        code, fields, labels, _ = link_libraries.read_section(obj, 1)
        self.assertEqual(labels, [(0, "__prtf_")])
        self.assertEqual((len(code), len(fields)), (2841, 20))
        self.assertEqual([row for row in fields if not row[1]],
                         [(1555, False, "___EFG_printf", 0)])
        private = omf_contributions.read_object(obj, include_static=True)[1][1:]
        self.assertEqual(private, [
            (1, 730, "getprintspecs_"), (1, 1048, "evalflags_"),
            (1, 1143, "far_strlen_"), (1, 1179, "far_other_strlen_"),
            (1, 1214, "fmt4hex_"), (1, 1308, "FixedPoint_Format_"),
            (1, 1553, "float_format_"), (1, 1560, "formstring_"), (1, 2817, "zupstr_"),
        ])
        self.assertTrue({name for _, _, name in private} <= {row[2] for row in fields})
        # A signed short branches back to the long conversion. The following
        # plain int calls itoa, even though both paths return the same text.
        self.assertEqual(code[0x83f], 0xeb)
        short_call = 0x841 + struct.unpack_from("<b", code, 0x840)[0]
        self.assertIn((short_call + 1, True, "ltoa_", 0), fields)
        self.assertIn((2126, True, "itoa_", 0), fields)
        for name, offset in (("fprtf", 87), ("sprintf", 48), ("vsprintf", 29)):
            calls = link_libraries.read_section(self.objects[name], 1)[1]
            self.assertIn((offset, True, "__prtf_", 0), calls)

    def test_scanf_dispatch_and_scanset(self):
        obj = self.objects["scnf"]
        code, fields, labels, sections = link_libraries.read_section(obj, 1)
        self.assertIn("scnf", runtime.CLIB_C)
        self.assertEqual(labels, [(15, "__scnf_")])
        self.assertEqual((len(code), len(fields)), (3121, 62))
        # The two reader shims precede the public dispatcher. All calls to
        # the private conversion routines resolve in this same member.
        _, symbols = omf_contributions.read_object(obj, include_static=True)
        private = [(off, name) for seg, off, name in symbols if seg == 1 and off != 15]
        self.assertEqual(private, [
            (0, "cget_"), (7, "uncget_"), (598, "get_opt_"), (843, "scan_white_"),
            (906, "scan_char_"), (1055, "scan_string_"), (1346, "report_scan_"),
            (1440, "makelist_"), (1507, "scan_arb_"), (1757, "scan_float_"),
            (2548, "scan_int_"), (3044, "radix_value_"), (3083, "cgetw_"),
        ])
        unresolved = {name for _, name in private} - {f[2] for f in fields if f[1]}
        self.assertEqual(unresolved, {"radix_value_"})
        # Watcom resolved these two calls directly in the code section.
        for offset in (0xb21, 0xb53):
            self.assertEqual(code[offset], 0xe8)
            displacement, = struct.unpack_from("<i", code, offset + 1)
            self.assertEqual(offset + 5 + displacement, 3044)
        self.assertEqual(Counter(f[2] for f in fields if not f[1]),
                         {"__IsTable": 15, "_lst_mask": 2, "___EFG_scanf": 1})
        self.assertIn((3, 0, "_lst_mask"), symbols)
        self.assertEqual(sections[3]["data"], bytes(1 << bit for bit in range(8)))
        self.assertIn((2409, False, "___EFG_scanf", 0), fields)
        self.assertIn((2530, True, "__FDFS", 0), fields)
        self.assertIn((1457, True, "memset_", 0), fields)
        row, = (r for r in self.rows if r["member"] == "scnf")
        self.assertEqual(row["bindings"]["memset_"], [1, "0x51915"])
        self.assertEqual(row["data"], [{"section": 3, "offset": "0x925c", "size": 8}])
        calls = link_libraries.read_section(self.objects["sscanf"], 1)[1]
        self.assertIn((74, True, "__scnf_", 0), calls)

    def test_fputc_capacity_path_uses_compiler_generated_instructions(self):
        row, = (r for r in self.rows if r["member"] == "fputc")
        code, fields, entries, _ = link_libraries.read_section(self.objects["fputc"], row["section"])
        self.assertEqual((row["address"], len(code), entries), ("0x64339", 164, [(0, "fputc_")]))
        self.assertEqual(fields, [(19, True, "__set_errno_", 0), (46, True, "__ioalloc_", 0),
                                  (103, True, "__flush_", 0), (146, True, "__flush_", 0)])
        self.assertEqual((code[4:7], code[90:93], code[158:159]),
                         (b"\x55\x89\xc3", b"\x8b\x6a\x14", b"\x5d"))
        source = (runtime.SOURCE / "fputc.c").read_text(encoding="ascii")
        self.assertEqual(runtime.inline_bytes("fputc", source, code), 0)
        changed = source.replace("cr_count = parm", 'cr_count = "nop" parm')
        with self.assertRaisesRegex(ValueError, "Unreviewed runtime inline"):
            runtime.inline_bytes("fputc", changed, code)

    def test_stream_entries_and_private_buffer_adjustment(self):
        _, _, publics, _ = link_libraries.read_section(self.objects["fgetc"], 1)
        self.assertEqual(publics, [(0, "fgetc_"), (137, "__filbuf_"), (184, "__fill_buffer_")])
        _, fields, publics, _ = link_libraries.read_section(self.objects["fread"], 1)
        self.assertEqual(publics, [(0, "fread_")])
        self.assertEqual([(at, name) for at, relative, name, _ in fields if relative],
                         [(22, "__set_errno_"), (65, "__ioalloc_"), (255, "__qread_"),
                          (324, "__fill_buffer_"), (356, "__fill_buffer_"),
                          (401, "__fill_buffer_")])
        _, fields, publics, _ = link_libraries.read_section(self.objects["fseek"], 1)
        self.assertEqual(publics, [(66, "fseek_")])
        self.assertEqual([at for at, relative, target, extra in fields
                          if relative and target == "__update_buffer_" and not extra], [198, 249])
        _, fields, publics, _ = link_libraries.read_section(self.objects["fwrite"], 1)
        self.assertEqual(publics, [(0, "fwrite_")])
        self.assertEqual([(at, name) for at, relative, name, _ in fields if relative],
                         [(22, "__set_errno_"), (60, "__ioalloc_"), (138, "__qwrite_"),
                          (158, "__get_errno_ptr_"), (267, "__flush_"), (358, "fputc_"),
                          (402, "__flush_")])
        _, fields, publics, _ = link_libraries.read_section(self.objects["flush"], 1)
        self.assertEqual(publics, [(0, "__flush_")])
        self.assertEqual([(at, name) for at, relative, name, _ in fields if relative],
                         [(82, "__qwrite_"), (116, "__set_errno_"), (176, "lseek_")])
        _, _, publics, _ = link_libraries.read_section(self.objects["lseek"], 1)
        self.assertEqual(publics, [(0, "lseek_"), (0, "_lseek_")])

    def test_stream_lifecycle_preserves_internal_calls(self):
        for name, helper, offsets in (("fopen", "__doopen_", [450, 630]),
                                      ("fopen", "close_file_", [597]),
                                      ("fclose", "__hex_", [107, 134, 147]),
                                      ("ioexit", "docloseall_", [3])):
            with self.subTest(name=name, helper=helper):
                _, fields, publics, _ = link_libraries.read_section(self.objects[name], 1)
                self.assertNotIn(helper, dict(publics).values())
                self.assertEqual([at for at, rel, target, addend in fields
                                  if rel and target == helper and not addend], offsets)
        _, _, publics, _ = link_libraries.read_section(self.objects["allocfp"], 1)
        self.assertEqual(publics, [(0, "__allocfp_"), (166, "__freefp_"), (223, "__purgefp_")])

    def test_stack_limit_and_floating_point_dispatch(self):
        rows = {r["member"]: r for r in self.rows}
        for name in ("cmain386", "write"):
            self.assertEqual(rows[name]["bindings"]["stackavail_"], [1, "0x635e0"])
        _, fields, labels, _ = link_libraries.read_section(self.objects["stack386"], 1)
        self.assertEqual(labels, [(0, "stackavail_")])
        self.assertEqual(fields, [(4, False, "__STACKLOW", 0)])
        self.assertEqual(rows["stack386"]["address"], "0x735e0")
        self.assertEqual(rows["stack386"]["size"], 9)
        _, fields, labels, _ = link_libraries.read_section(self.objects["setefg"], 1)
        self.assertEqual(labels, [(0, "__setEFGfmt_")])
        self.assertEqual(fields, [(3, False, "_EFG_Format_", 0), (8, False, "__cnvs2d_", 0),
                                  (14, False, "___EFG_printf", 0), (20, False, "___EFG_scanf", 0)])

    def test_descriptor_creation_and_device_mode(self):
        rows = {r["member"]: r for r in self.rows}
        code, fields, labels, _ = link_libraries.read_section(self.objects["open"], 1)
        self.assertEqual(labels, [(0, "open_"), (36, "sopen_"), (525, "__set_binary_")])
        self.assertEqual(rows["open"]["bindings"]["sopen_"], rows["fopen"]["bindings"]["sopen_"])
        self.assertEqual([(i, symbol) for i, rel, symbol, _ in fields if not rel],
                         [(289, "___umaskval"), (495, "__fmode")])
        self.assertEqual([i for i, rel, symbol, _ in fields if rel and symbol == "__SetIOMode_"],
                         [510, 548])
        interrupts = {i for i, b in runtime.inline_sites("open") if b.startswith(b"\xcd\x21")}
        self.assertEqual(len(interrupts), 9)
        self.assertEqual(interrupts, {i for i in range(len(code)) if code.startswith(b"\xcd\x21", i)})

    def test_standard_handle_setup_and_mode_table(self):
        _, fields, labels, _ = link_libraries.read_section(self.objects["initfile"], 1)
        self.assertEqual(labels, [(0, "__InitFiles_")])
        self.assertEqual([addend for _, _, symbol, addend in fields if symbol == "___iob"],
                         [65, 65, 0, 65])
        data, fields, labels, _ = link_libraries.read_section(self.objects["iomode"], 4)
        self.assertEqual(labels, [(0, "___NFiles"), (4, "___init_mode"), (84, "__iomode")])
        self.assertEqual(fields, [(84, False, "___init_mode", 0)])
        self.assertEqual(data[:24], struct.pack("<6I", 20, 1, 2, 2, 3, 2))
        self.assertEqual(data[24:], bytes(64))

    def test_startup_command_line_environment_and_x87(self):
        for name, expected in {
                "initargv": (436, [(0, "__Init_Argv_")], [19, 53, 125]),
                "setenvp": (212, [(0, "__setenvp_")], [77, 104, 190, 199]),
                "chk8087": (138, [(9, "__init_8087_"), (58, "_fpreset_"), (68, "__chk8087_")], [51, 109]),
        }.items():
            code, fields, labels, _ = link_libraries.read_section(self.objects[name], 1)
            self.assertEqual((len(code), labels, [at for at, rel, _, _ in fields if rel]), expected)
        _, fields, _, _ = link_libraries.read_section(self.objects["initargv"], 1)
        self.assertEqual([at for at, _, target, _ in fields if target == "_SplitParms_"], [19, 125])

    def test_fdiv_test_owns_its_startup_record_and_tolerance(self):
        blob = self.objects["chipbug"]
        row = next(r for r in self.rows if r["member"] == "chipbug")
        entry = "verify_pentium_fdiv_bug_"
        self.assertEqual(row["data"][1], {"section": 7, "offset": "0x14e92", "size": 6,
                                          "bindings": {entry: [1, "0x7af5f"]}})
        data, fields, _, sections = link_libraries.read_section(blob, 7)
        self.assertEqual((sections[7]["name"], data), ("XI", bytes((0, 3, 0, 0, 0, 0))))
        self.assertEqual(fields, [(2, False, entry, 0)])
        self.assertEqual(sections[2]["data"], struct.pack("<d", 1e-8))
        self.assertEqual(row["bindings"]["___chipbug"], [3, "0x14d3c"])

    def test_decimal_conversion_paths_and_nonlocal_jumps(self):
        code, fields, labels, _ = link_libraries.read_section(self.math["strtod"], 1)
        self.assertEqual((len(code), labels), (499, [(0, "strtod_")]))
        self.assertEqual([(at, name) for at, rel, name, _ in fields if rel],
                         [(356, "__ZBuf2F"), (372, "__set_ERANGE_"),
                          (423, "__set_ERANGE_"), (449, "_Scale10V_")])
        self.assertEqual([(at, add) for at, _, name, add in fields if name == "__HugeValue"],
                         [(389, 0), (396, 0), (404, 4)])
        code, fields, labels, _ = link_libraries.read_section(self.objects["efgfmt"], 1)
        self.assertEqual((len(code), labels), (360, [(0, "_EFG_Format_")]))
        self.assertEqual([name for _, rel, name, _ in fields if rel],
                         ["__HasLeadingZero_", "_FtoS_", "forcedecpt_"])
        for name, size, entries in (
                ("amodf386", 300, [(0, "__ModF"), (144, "__ZBuf2F")]),
                ("fdfs386", 76, [(0, "__FDFS")]),
                ("stjmp386", 146, [(0, "_setjmp_"), (53, "longjmp_")])):
            code, fields, labels, _ = link_libraries.read_section(self.objects[name], 1)
            self.assertEqual((len(code), labels), (size, entries))
            self.assertEqual(fields, [(64, False, "___longjmp_handler", 0)] if name == "stjmp386" else [])

    def test_runtime_callback_groups_preserve_segment_order(self):
        for name in ("inirt386", "stk386"):
            blob = self.objects[name]
            # Swap the first two DGROUP components. All code and fixups stay intact.
            swapped = change_record(blob, 0x9a, lambda d: d[:1] + d[3:5] + d[1:3] + d[5:])
            with self.assertRaisesRegex(ValueError, "Runtime groups"):
                runtime.qualify(name, blob, swapped)

    def test_stack_selector_priority_and_segment_relocations(self):
        blob = self.objects["stk386"]
        row = next(r for r in self.rows if r["member"] == "stk386")
        self.assertEqual(row["data"][1], {"section": 4, "offset": "0x14e80", "size": 6,
                                          "bindings": {"@segment:_TEXT": [1, "0x635ea"]}})
        data, fields, _, _ = link_libraries.read_section(blob, 4)
        self.assertEqual((data, fields), (bytes((0, 32, 0, 0, 0, 0)), [(2, False, "@segment:_TEXT", 0)]))
        # XI binds the selector saver, not the diagnostic string in _DATA.
        wrong = change_record(blob, 0x9d, lambda d: d[:-1] + bytes([2]))
        with self.assertRaisesRegex(ValueError, "fixups"):
            runtime.qualify("stk386", blob, wrong)
        # Keep the order of fields within _TEXT even when XI moves as a whole.
        swapped = change_record(blob, 0x9d, lambda d: d[5:10] + d[:5] + d[10:], occurrence=2)
        with self.assertRaisesRegex(ValueError, "fixups"):
            runtime.qualify("stk386", blob, swapped)
        _, fields, labels, _ = link_libraries.read_section(self.objects["inirt386"], 1)
        self.assertEqual(labels, [(0, "__InitRtns"), (75, "__FiniRtns")])
        self.assertEqual([(at, name) for at, _, name, _ in fields],
                         [(9, "@segment:XIB"), (15, "@segment:XIE"),
                          (85, "@segment:YIB"), (91, "@segment:YIE")])
        code, fields, labels, _ = link_libraries.read_section(self.objects["memalloc"], 1)
        self.assertEqual((len(code), fields, labels), (435, [], [(0, "__MemAllocator"), (168, "__MemFree")]))

    def test_complete_clib_inventory_rejects_archive_fallback(self):
        layout = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())["watcom"]
        self.assertEqual(set(runtime.CLIB_MEMBERS), {r["member"] for r in layout["sections"]})
        self.assertEqual(set(runtime.CLIB_DATA), {r["member"] for r in layout["data"]})
        for section, check in (("sections", runtime.placements), ("data", runtime.data_placements)):
            rows = layout[section]
            with self.subTest(section=section), self.assertRaisesRegex(ValueError, "placements"):
                check(rows + [dict(rows[0], member="unknown")])

    def test_clib_data_and_initializers(self):
        owners = {
            "argcv386": (32, "__Init_Argv_", [(0, "__argc"), (4, "__argv")]),
            "environ": (32, "__setenvp_", [(0, "_environ"), (4, "___env_mask")]),
            "_8087386": (2, "__chk8087_", [(0, "__8087"), (1, "__real87")]),
        }
        for name, (priority, target, labels) in owners.items():
            obj = self.objects[name]
            with self.subTest(member=name):
                data, fields, publics, sections = link_libraries.read_section(obj, 2)
                self.assertEqual((data, fields, publics), (bytes(2 * labels[1][0]), [], labels))
                self.assertEqual(sections[4]["name"], "XI")
                init, calls, _, _ = link_libraries.read_section(obj, 4)
                self.assertEqual(init, struct.pack("<BBI", 0, priority, 0))
                self.assertEqual(calls, [(2, False, target, 0)])
                changed = change_record(obj, 0xa0, lambda d: d[:4] + bytes([priority + 1]) + d[5:],
                                        segment=4)
                with self.assertRaisesRegex(ValueError, "sections"):
                    runtime.qualify(name, obj, changed)
        chip = self.objects["chipvar"]
        self.assertEqual(link_libraries.read_section(chip, 2)[:3],
                         (bytes(4), [], [(0, "___chipbug"), (0, "__chipbug")]))
        self.assertIn("verify_pentium_fdiv_bug_", omf_contributions.read_externals(chip))
        self.assertIn("__no87", omf_contributions.read_externals(self.objects["_8087386"]))

    def test_startup_state_and_default_hooks(self):
        state = self.objects["crwd386"]
        sections, symbols, _, fields = runtime.startup_state(state, archive=True)
        self.assertEqual([len(s["data"]) for s in sections], [1, 65])
        self.assertEqual([s for i, off, s in symbols if i == 2 and off == 61],
                         ["__FPE_handler", "___FPE_handler"])
        self.assertEqual((fields[0].offset, fields[0].target), (61, (0, 1)))
        changed = change_record(state, 0xa0, lambda d: d[:-1] + b"\x90", segment=1)
        with self.assertRaisesRegex(ValueError, "FPE handler"):
            runtime.startup_state(changed, archive=True)
        for name, target, slots in (("save8087", "_do_nothing_", 2),
                                    ("ljmphdl", "default_handler_", 1)):
            data, fields, _, _ = link_libraries.read_section(self.objects[name], 4)
            self.assertEqual(data, bytes(4 * slots))
            self.assertEqual(fields, [(4 * i, False, target, 0) for i in range(slots)])

    def test_runtime_support_reserves_storage_without_code(self):
        for member, size in (("___argc", 8), ("heapmod", 2), ("minreal", 4)):
            sections, names = omf_contributions.read_object(self.objects[member], track_data=True)
            self.assertEqual([(s["name"], len(s["data"])) for s in sections[1:] if s["data"]],
                             [("_BSS", size)])
            self.assertFalse(any(sections[5]["initialized"]))
            self.assertTrue(names and all(i == 5 for i, _, _ in names))
        for member, symbol, value in (("seg386", "__DOSseg__", 0x1234), ("fltused", "_fltused_", 0)):
            self.assertEqual(omf_contributions.read_object(self.objects[member])[1],
                             [(0, value, symbol)])

    def test_stream_clock_and_format_registration(self):
        expected = (("clockxib", 4, "XI", "__clock_init_", 1),
                    ("stinit", 5, "XI", "__InitFiles_", 2),
                    ("fltused", 4, "XI", "__setEFGfmt_", 3),
                    ("stinit", 8, "YI", "__full_io_exit_", 10))
        layout = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())["watcom"]
        rows = {row["member"]: row for row in self.rows + layout["data"]}
        for member, index, segment, target, ordinal in expected:
            row = rows[member]
            entry, = (s for s in [row] + row.get("data", []) if s["section"] == index)
            self.assertEqual(int(entry["offset"], 16), 0x14e5c + 6 * ordinal)
            data, fields, _, sections = link_libraries.read_section(self.objects[member], index)
            self.assertEqual(sections[index]["name"], segment)
            self.assertEqual(data, struct.pack("<BBI", 0, 32, 0))
            self.assertEqual(fields, [(2, False, target, 0)])
        code, fields, names, _ = link_libraries.read_section(self.objects["clockxib"], 1)
        self.assertEqual((len(code), names, fields), (5, [(0, "clock_")], [(1, True, "__clock_", 0)]))

    def test_heap_switch_and_flag_share_one_member(self):
        row, = (r for r in self.rows if r["member"] == "heapen")
        self.assertEqual((row["address"], row["size"]), ("0x88860", 16))
        self.assertEqual(row["bindings"], {"___heap_enabled": [3, "0x14cdc"]})
        self.assertEqual(row["data"], [{"section": 4, "offset": "0x14cdc", "size": 4}])
        obj = self.objects["heapen"]
        code, refs, labels, _ = link_libraries.read_section(obj, 1)
        self.assertEqual((len(code), labels), (16, [(0, "_heapenable_")]))
        self.assertEqual(refs, [(off, False, "___heap_enabled", 0) for off in (4, 10)])
        self.assertEqual(link_libraries.read_section(obj, 4)[:3],
                         (struct.pack("<I", 1), [], [(0, "___heap_enabled")]))

    def test_time_rules_and_month_boundaries(self):
        obj = self.objects["timeutil"]
        code, refs, labels, _ = link_libraries.read_section(obj, 1)
        self.assertEqual((len(code), len(refs)), (1095, 27))
        self.assertEqual(labels, [(0, "__leapyear_"), (340, "__isindst_")])
        self.assertEqual([s for s in omf_contributions.read_object(obj, include_static=True)[1]
                          if s[0] == 1 and s[1:] not in labels],
                         [(1, 59, "calc_yday_"), (1, 288, "check_order_"), (1, 1047, "time_less_")])
        table, fields, names, _ = link_libraries.read_section(obj, 3)
        self.assertEqual(names, [(0, "___diyr"), (26, "___dilyr")])
        self.assertEqual(fields, [])
        regular = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365)
        leap = tuple(day + (day >= 59) for day in regular)
        self.assertEqual(struct.unpack("<26h", table), regular + leap)
        for member, at in (("localtim", 38), ("mktime", 230)):
            self.assertIn((at, True, "__isindst_", 0),
                          link_libraries.read_section(self.objects[member], 1)[1])

    def test_runtime_character_table_and_data_sections(self):
        layout = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())
        rows = runtime.data_placements(layout["watcom"]["data"])
        for row in rows:
            name = row["member"]
            section = row["section"]
            with self.subTest(name=name):
                data, _, _, _ = link_libraries.read_section(self.objects[name], section)
                self.assertEqual(len(data), row["size"])
                changed = [dict(r, section=7 - section) if r == row else r for r in rows]
                with self.assertRaisesRegex(ValueError, "placements"):
                    runtime.data_placements(changed)
        table, fields, labels, _ = link_libraries.read_section(self.objects["istable"], 3)
        self.assertEqual((len(table), fields, labels), (257, [], [(0, "__IsTable")]))
        self.assertEqual(table[0], 0)
        for value, flags in enumerate(table[1:]):
            char = bytes([value])
            self.assertEqual(bool(flags & 0xe0), char.isalnum())
            self.assertEqual(bool(flags & 0x20), char.isdigit())
            self.assertEqual(bool(flags & 0x02), char.isspace())

    def test_emulator_hooks_keep_far_handler_and_bss(self):
        code, fields, labels, sections = link_libraries.read_section(self.objects["hook387"], 1)
        self.assertEqual((len(code), labels), (301, [(0, "__hook387"), (212, "__unhook387")]))
        self.assertEqual([(site, name) for site, _, name, _ in fields if name in ("__int7", "_dos_setvect_")],
                         [(145, "__int7"), (157, "_dos_setvect_")])
        self.assertEqual(sections[2]["data"], b"RATIONAL DOS/4G\0")
        self.assertEqual((len(sections[4]["data"]), len(sections[5]["data"])), (2, 128))

    def test_stream_table_keeps_data_pointer_and_bss(self):
        layout = json.loads((ROOT / "tools/data/library-layout.json").read_bytes())
        rows = runtime.data_placements(layout["watcom"]["data"])
        row = next(r for r in rows if r["member"] == "iob")
        self.assertEqual((row["offset"], row["size"]), ("0xae84", 529))
        for invalid in ([], rows + [row], [dict(row, section=1)]):
            with self.assertRaisesRegex(ValueError, "placements"):
                runtime.data_placements(invalid)
        original = self.objects["iob"]
        self.assertIs(runtime.qualify("iob", original, original), original)
        data, fields, publics, sections = link_libraries.read_section(original, 4)
        self.assertEqual(publics, [(0, "___iob"), (520, "___tmpfnext"), (521, "__fmode")])
        self.assertEqual(fields, [(525, False, "___OpenStreams", 0)])
        self.assertEqual(data[520:525], b"a\0\1\0\0")
        self.assertEqual((sections[5]["cls"], len(sections[5]["data"])), ("BSS", 4))
        for kind, mutate, error in (
            (0xa1, lambda d: d[:17] + b"\2" + d[18:], "sections"),
            (0x9d, lambda d: bytes([d[0] ^ 0x40]) + d[1:], "fixups"),
        ):
            with self.subTest(record=kind), self.assertRaisesRegex(ValueError, error):
                runtime.qualify("iob", original, change_record(original, kind, mutate))

    def test_local_helpers_remain_private_and_at_their_original_offsets(self):
        for name in ("prtf", "fprtf", "sprintf", "vsprintf", "scnf", "sscanf", "timeutil",
                     "fseek", "fopen", "fclose", "ioexit", "iob"):
            original = self.objects[name]
            moved = change_record(original, 0xb7, lambda data: data[:-5] + bytes([1]) + bytes(4))
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "local labels"):
                runtime.qualify(name, original, moved)

    def test_reject_altered_code_data_symbols_and_fixup_class(self):
        cases = (
            ("getch", 0xa1, lambda d: d[:-1] + b"\x90", "sections"),
            ("bits", 0xa1, lambda d: d[:-1] + bytes([d[-1] ^ 1]), "sections"),
            ("getch", 0x8c, lambda d: d.replace(b"__cbyte", b"__dummy"), "externals"),
            ("getch", 0x9d, lambda d: bytes([d[0] ^ 0x40]) + d[1:], "fixups"),
        )
        for n, kind, edit, error in cases:
            original = self.objects[n]
            changed = change_record(original, kind, edit, segment=3 if n == "bits" else None)
            with self.subTest(n=n, kind=kind), self.assertRaisesRegex(ValueError, error):
                runtime.qualify(n, original, changed)

    def test_descriptor_interrupts_and_calls(self):
        for name, symbol, size, interrupts in (("qwrit", "__qwrite_", 116, 2),
                                               ("read", "read_", 251, 2),
                                               ("write", "write_", 469, 5)):
            with self.subTest(member=name):
                code, fields, entries, _ = link_libraries.read_section(self.objects[name], 1)
                self.assertEqual((len(code), entries), (size, [(0, symbol)]))
                calls = Counter(target for _, relative, target, _ in fields if relative)
                self.assertEqual((calls["__IOMode_"], calls["__set_errno_dos_"]), (1, 1))
                self.assertEqual(calls["lseek_"], int(name == "read"))
                self.assertEqual(calls["stackavail_"], int(name == "write"))
                # Each INT must be counted even when one pragma serves several calls.
                sites = {i for i, b in runtime.inline_sites(name) if b.startswith(b"\xcd\x21")}
                self.assertEqual(len(sites), interrupts)
                self.assertEqual(sites, {i for i in range(size) if code.startswith(b"\xcd\x21", i)})

    def test_source_and_code_inline_agreement(self):
        counts = Counter()
        for n in runtime.C_MEMBERS:
            source = (runtime.SOURCE / f"{n}.c").read_text(encoding="ascii")
            archive = self.math if n in runtime.MATH_C else self.objects
            code, *_ = link_libraries.read_section(archive[n], 1)
            counts[n] = runtime.inline_bytes(n, source, code)
            for offset, _ in runtime.inline_sites(n):
                changed = bytearray(code)
                changed[offset] ^= 1
                with self.subTest(member=n, offset=offset), self.assertRaisesRegex(ValueError, "differ"):
                    runtime.inline_bytes(n, source, changed)
        self.assertEqual(sum(counts.values()), 677)
        self.assertEqual(counts["strcpy"], 28)  # Per member, repeated in the linked image.
        self.assertEqual((counts["grownear"], counts["sbrk386"], counts["enterdb"]), (145, 83, 8))
        self.assertEqual(counts["chk8087"], 18)
        self.assertEqual(counts["hook387"], 60)
        self.assertEqual(counts["gtctm"], 44)
        self.assertEqual((counts["itoa"], counts["ltoa"]), (0, 0))
        self.assertEqual((counts["accss"], counts["intd386"], counts["segread"]), (28, 45, 12))
        self.assertEqual((counts["d_getvec"], counts["d_setvec"]), (8, 20))
        self.assertEqual(counts["open"], 58)
        self.assertEqual((counts["qwrit"], counts["read"], counts["write"]), (14, 12, 34))
        self.assertEqual((counts["isatt"], counts["lseek"]), (10, 17))
        self.assertEqual({n: counts[n] for n in ("kbhit", "_clse", "chdir", "qread", "unlnk")},
                         {"kbhit": 2, "_clse": 6, "chdir": 6, "qread": 6, "unlnk": 6})
        for name, path in runtime.HEADERS.items():
            self.assertEqual(runtime.inline_bytes(name, path.read_text(encoding="ascii"), b""), 0)
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            runtime.inline_bytes("min", '#pragma aux foo = "nop" modify exact [];', b"\x90")


if __name__ == "__main__":
    unittest.main()
