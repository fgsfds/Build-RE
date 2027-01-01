"""Check exact OMF literals independently of their historical target addresses."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c_literals as literals
import c_restoration as restoration
from c_restoration import RELEASE_DEFINES, load_manifest, restored_debug


class LiteralTests(unittest.TestCase):
    def test_binary64_requires_verified_complete_storage_and_owner(self):
        for release in RELEASE_DEFINES:
            for group in literals.math_runtime_data.math_groups(release):
                if group.selector not in (1, 2, 3):
                    continue
                debug = SimpleNamespace(segments=(
                    (0, 1, 2, ((8, 1), (8, 2))),
                    (group.origin, 3, 3, ((8, 1),)),
                ))

                def resolve(data=group.body, site=1, offset=0, base=group.origin):
                    segment = dict(name="CONST", data=data)
                    return literals.resolve_literal(release, debug, site, segment, offset, verified_base=base)

                self.assertEqual(resolve(), group.origin)
                for bad in (dict(site=8), dict(offset=1), dict(offset=-1), dict(data=group.body[:-1]),
                            dict(data=group.body + b"1"), dict(data=bytes(8)), dict(base=group.origin + 1)):
                    with self.subTest(group=group.selector, bad=bad), self.assertRaises(ValueError):
                        resolve(**bad)
                if group.selector == 1:
                    with self.assertRaises(ValueError):
                        resolve(base=None)

    def test_shared_keyboard_strings_have_one_site_per_address(self):
        for release in RELEASE_DEFINES:
            names = literals.keyboard_names.restored_names(release)
            index = literals.literal_index(release)
            for field in names.fields:
                self.assertEqual(index[field.body].count(field.offset), 1)

    def setUp(self):
        self.debug = SimpleNamespace(segments=(
            (0, 1, 2, ((20, 1), (10, 2))),
            (0, 3, 3, ((8, 2), (8, 1), (8, 2))),
        ))

    def resolve(self, data, addend=0, site=1, section="CONST", offsets=(0, 8)):
        with patch.object(literals, "literal_index", return_value={b"YES\0": offsets}):
            segment = dict(name=section, data=bytearray(data))
            return literals.resolve_literal("sample", self.debug, site, segment, addend)

    def test_same_text_is_resolved_by_owning_module(self):
        self.assertEqual(self.resolve(b"YES\0"), 8)
        self.assertEqual(self.resolve(b"YES\0", site=26), 0)
        self.assertEqual(self.resolve(b"x\0ABYES\0", 4), 8)
        self.assertEqual(self.resolve(b"ok\0YES\0", 3), 8)

    def test_verified_fixed_table_needs_owner_and_in_range_offset(self):
        segment = dict(name="CONST2", data=b"JANFEB")
        self.assertEqual(literals.resolve_literal("sample", self.debug, 1, segment, 3, verified_base=8), 11)
        for site, base, offset in ((1, None, 0), (21, 8, 0), (1, 8, -1), (1, 8, 6)):
            with self.subTest(site=site, base=base, offset=offset), self.assertRaises(ValueError):
                literals.resolve_literal("sample", self.debug, site, segment, offset, verified_base=base)

    def test_verified_block_preserves_duplicate_positions_and_owner(self):
        segment = dict(name="CONST", data=b"YES\0YES\0")

        def resolve(site, offset):
            return literals.resolve_literal("sample", self.debug, site, segment, offset, verified_base=8)

        self.assertEqual(resolve(1, 0), 8)
        self.assertEqual(resolve(1, 4), 12)
        for site, offset in ((21, 4), (1, 1), (1, 8)):
            with self.subTest(site=site, offset=offset), self.assertRaises(ValueError):
                resolve(site, offset)

    def test_rejects_wrong_text_offset_and_ambiguous_storage(self):
        for data, pos in ((b"Yes\0", 0), (b"YES", 0), (b"YES\0", -1),
                          (b"YES\0", 4), (b"xYES\0", 1), (b"abcxYES\0", 4), (b"\0", 0)):
            with self.subTest(data=data, pos=pos), self.assertRaises(ValueError):
                self.resolve(data, pos)
        for settings in (dict(section="_DATA"), dict(offsets=(0,)), dict(offsets=(8, 12)),
                         dict(offsets=(7,)), dict(site=30)):
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                self.resolve(b"YES\0", **settings)

    def test_repeated_string_requires_the_complete_ordered_block(self):
        data = b"YES\0YES\0"
        block = SimpleNamespace(offset=8, body=data)
        with patch.object(literals.plain_text_data, "restored_blocks", return_value=(block,)):
            for pos in (0, 4):
                self.assertEqual(self.resolve(data, pos, offsets=(8, 12)), 8 + pos)
            for incomplete in (b"YES\0", b"YES\0NO!\0", data + b"\0"):
                with self.assertRaises(ValueError):
                    self.resolve(incomplete, offsets=(8, 12))

    def test_selected_strings_keep_all_owned_duplicates_and_reference_counts(self):
        # Two selected strings surround a field used by unselected code.
        # The same text in another module cannot change the selection.
        catalog = {b"A\0": (0, 8, 12), b"B\0": (10,), b"C\0": (14,)}

        def verify(data=b"A\0A\0C\0", targets=(12, 8, 14, 8), uses=(2, 0, 4, 0), site=1):
            return literals.ordered_literals("sample", self.debug, site, 1, data, targets, uses)

        with patch.object(literals, "literal_index", return_value=catalog):
            self.assertEqual(verify(), {0: 8, 2: 12, 4: 14})
            for changes in (dict(data=b"A\0C\0A\0"), dict(data=b"A\0A\0C\0\0"),
                            dict(data=b"A\0"), dict(data=b"A\0", targets=(8,), uses=(0,)),
                            dict(uses=(0, 0, 4, 0)), dict(uses=(0, 2, 4, 1)),
                            dict(uses=(0, 2, 4)), dict(targets=(8, 10, 12, 14)),
                            dict(site=21)):
                with self.subTest(**changes), self.assertRaises(ValueError):
                    verify(**changes)

    def test_swapped_identical_references_fail_even_with_the_same_use_counts(self):
        self.debug.globals = [(0, 1, 1, 0, b"one_"), (8, 1, 1, 0, b"two_")]
        tables = dict(debug=self.debug, offset=0, expected_size=20,
                      descriptors={0: (7, 0, 3, 8), 4: (7, 0, 3, 12), 8: (7, 0, 3, 10)})
        unit = dict(functions=["one_"])
        fixes = [SimpleNamespace(segment=1, offset=i, target=(0, 2), frame=(1, 1),
                                 relative=False, location=9, width=4, displacement=0) for i in (0, 4)]
        catalog = {b"A\0": (0, 8, 12), b"B\0": (10,)}
        for first, second in ((0, 2), (2, 0)):
            code = bytearray(first.to_bytes(4, "little") + second.to_bytes(4, "little"))
            secs = [None, dict(cls="CODE", name="_TEXT", data=code),
                    dict(cls="DATA", name="CONST", data=b"A\0A\0")]
            with patch.object(literals, "literal_index", return_value=catalog):
                tables["ordered_literals"] = restoration._verify_literal_order(
                    unit, "sample", tables, secs, 1, fixes,
                )
            sites = set()

            def apply():
                for f in fixes:
                    restoration._apply_code_fixup(
                        code, f, 1, secs, 0, tables, (), "test", "sample", sites,
                    )

            if first:
                with self.assertRaisesRegex(ValueError, "LE target mismatch"):
                    apply()
            else:
                apply()
                self.assertEqual(sites, {0, 4})
                self.assertEqual(code, b"\x08\0\0\0\x0c\0\0\0")

    def test_cache_diagnostics_keep_distinct_targets(self):
        message = b"Not enough memory for file grouping system\n\0"
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            origin = debug.symbol("cache1d.c", "initgroupfile_", 1)
            block, = [b for b in literals.plain_text_data.restored_blocks(release)
                      if b.body.count(message) == 2]
            segment = dict(name="CONST", data=block.body)
            for pos in (block.body.index(message), block.body.rindex(message)):
                target = literals.resolve_literal(release, debug, origin, segment, pos)
                self.assertEqual(target, block.offset + pos)

    def test_keyboard_banner_resolves_within_its_own_contribution(self):
        value = b"KB_Startup: Keyboard Started\n\0"
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            site = debug.symbol("keyboard.c", "KB_Startup_", 1)
            actual = literals.resolve_literal(release, debug, site, dict(name="CONST", data=value), 0)
            self.assertIn(actual, literals.literal_index(release)[value])
            with self.assertRaises(ValueError):
                literals.resolve_literal(release, debug, site, dict(name="CONST", data=value[:-2] + b"\0"), 0)

    def test_catalog_and_debug_agree_for_each_release(self):
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            origin = debug.symbol("runlist.c", "PopMoveRun_", 1)
            value = b"PopMoveRun() called inappropriately\n\0"
            segment = dict(name="CONST", data=value)
            site = literals.resolve_literal(release, debug, origin, segment, 0)
            self.assertIn(site, literals.literal_index(release)[value])
            with self.assertRaises(ValueError):
                literals.resolve_literal(release, debug, origin, dict(segment, data=value.upper()), 0)

    def test_dispatch_assertions_follow_the_release_and_module(self):
        retail = b"func>=0 && func<=FUNC_MAX\0"
        early = b"func>=0 && func<FUNC_MAX\0"
        for release in RELEASE_DEFINES:
            with self.subTest(release=release):
                debug = restored_debug(release)
                origin = debug.symbol("runlist.c", "SendMessageToRunRec_", 1)
                expected, wrong = (early, retail) if "1996-09-24" in release else (retail, early)
                site = literals.resolve_literal(release, debug, origin, dict(name="CONST", data=expected), 0)
                self.assertEqual(literals.literal_index(release)[expected], (site,))
                with self.assertRaises(ValueError):
                    literals.resolve_literal(release, debug, origin, dict(name="CONST", data=wrong), 0)

    def test_door_key_message_belongs_to_the_right_switch_module(self):
        retail = b"YOU NEED THE KEY FOR THIS DOOR\0"
        early = b"You do not have the key for this door\0"
        for release in RELEASE_DEFINES:
            with self.subTest(release=release):
                debug = restored_debug(release)
                origin = debug.symbol("switch.c", "FuncSwPressSector_", 1)
                expected, wrong = (early, retail) if "1996-09-24" in release else (retail, early)
                site = literals.resolve_literal(release, debug, origin, dict(name="CONST", data=expected), 0)
                self.assertIn(site, literals.literal_index(release)[expected])
                with self.assertRaises(ValueError):
                    literals.resolve_literal(release, debug, origin, dict(name="CONST", data=wrong), 0)

    def test_modem_commands_need_complete_owned_fields(self):
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            site = debug.symbol("serial.c", "SendModemString_", 1)
            other = debug.symbol("wad.c", "WAD_AddFile_", 1)
            commands = literals.command_literal_data.fields(release)
            for index, value in ((1, b"ATDT\0"), (2, b"AT\0")):
                with self.subTest(release=release, value=value):
                    segment = dict(name="CONST", data=value)
                    self.assertEqual(literals.resolve_literal(release, debug, site, segment, 0),
                                     commands[index].origin)
                    with self.assertRaises(ValueError):
                        literals.resolve_literal(release, debug, other, segment, 0)
                    with self.assertRaises(ValueError):
                        literals.resolve_literal(release, debug, site, dict(segment, data=value[:-1]), 0)
                    with self.assertRaises(ValueError):
                        literals.resolve_literal(release, debug, site, segment, 1)

    def test_serial_contact_calls_require_both_september_copies_in_order(self):
        release, = [r for r in RELEASE_DEFINES if "1996-09-24" in r]
        debug = restored_debug(release)
        site = debug.symbol("serial.c", "InitSerial_", 1)
        field = literals.session_text_data.fields(release, "september_serial_contact_copy_fields")[0]
        first, second = sorted(literals.literal_index(release)[field.body])
        length = len(field.body)
        self.assertEqual((first + length, second), (field.origin, field.origin))

        def verify(data=field.body * 2, targets=(first, second), uses=(0, length)):
            return literals.ordered_literals(release, debug, site, 1, data, targets, uses)

        self.assertEqual(verify(), {0: first, length: second})
        for change in (dict(data=field.body), dict(data=field.body + bytes(length)),
                       dict(targets=(first, first)), dict(uses=(0, 0))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify(**change)

    def test_iwad_prefix_and_terminator_form_one_owned_literal(self):
        for release in RELEASE_DEFINES:
            debug = restored_debug(release)
            origin = debug.symbol("wad.c", "WAD_AddFile_", 1)
            prefix = b"IWAD\0"
            base, fields, terminator = literals.wad_fields(release)
            self.assertIn((terminator - 4 - base, prefix), fields)
            address = literals.resolve_literal(release, debug, origin, dict(name="CONST", data=prefix), 0)
            self.assertEqual(address, terminator - 4)
            with self.assertRaises(ValueError):
                literals.resolve_literal(release, debug, origin, dict(name="CONST", data=b"IWAD"), 0)

    def test_manifest_has_no_manual_string_or_seed_placements(self):
        for unit in load_manifest()["units"]:
            self.assertFalse({"const_offsets", "bss_base", "bss_order"} & unit.keys())
