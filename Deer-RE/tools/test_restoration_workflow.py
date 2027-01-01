"""Exercise focused acceptance, metadata freshness and coverage accounting."""
import contextlib
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from omf_fixups import Fixup
import restore
import restoration_coverage as coverage
import verify_control as control


class RestorationTests(unittest.TestCase):
    def test_context_reuses_public_index_and_preserves_search_extent(self):
        from unittest.mock import Mock

        modules = {}
        image = Mock(file_offset=lambda address: address)
        entries = [restore.Public("UNIT", name, offset, 12) for name, offset in (("a_", 16), ("b_", 32))]
        with patch.object(restore, "publics", return_value=iter(entries)) as read, \
                patch.object(restore, "ref_fields", return_value={16: (7, 0, 2, 16)}):
            rows = [restore.context(key, image, modules=modules, notes=["b"])
                    for key in ("unit:a_", "UNIT:b_")]
            read.assert_called_once_with("UNIT")
            with self.assertRaises(ValueError):
                restore.context("UNIT:c_", image, modules=modules)
        self.assertEqual(rows[0]["le_fields"], {"0x10": (7, 0, 2, 16)})
        self.assertEqual(rows[1]["attempt_lines"], [1])
        self.assertIn("search extent only", restore.brief_context(rows[0]))
        self.assertIn("LE=1", restore.brief_context(rows[0]))

    def test_hitscans_need_no_instruction_or_frame_corrections(self):
        from unittest.mock import Mock

        for name in ("fire_hunt_rifle", "fire_hunt_pistol", "fire_hunt_shotgun"):
            with self.subTest(name=name):
                fields = restore.REGISTERED[name][2]
                with patch.object(restore, "ref_fields", return_value=fields):
                    context = restore.context(name, Mock(file_offset=lambda address: address))
                self.assertEqual(context["guards"], 0)
                self.assertEqual(context["frame_slot_instructions"], 0)
                self.assertNotIn(name, control.C_CODE_PATCHES)
                self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)

    def test_chase_camera_uses_shared_layouts_without_stack_corrections(self):
        name = "view"
        self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertEqual(control.C_COMPILE_INCLUDE_FILES[name],
                         control.WEAPON_HEADERS + control.WALL_HEADERS)
        self.assertEqual(control.C_SYMBOL_BINDINGS[name]["get_angle_"],
                         control.C_SYMBOL_BINDINGS["animate_sprites"]["get_angle_"])

    def test_mirror_uses_native_page_and_frame_counter_reads(self):
        name = "render_hunt_mirrors"
        self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertNotIn(name, control.GAME_GUARD_OVERLAPS)
        address, size, fields = restore.REGISTERED[name]
        self.assertEqual((address, size, len(fields)), (0x59CC0, 700, 30))
        bindings = control.C_SYMBOL_BINDINGS[name]
        self.assertNotIn("_lockclock", bindings)
        self.assertEqual(bindings["_palookup"], control.C_SYMBOL_BINDINGS["set_fog"]["_palookup"])
        for symbol, target, sites in (("_frameplace", 0x215C4C, [376, 407]),
                                      ("_ylookup", 0x215CA0, [387, 396]),
                                      ("_numframes", 0x216F64, [509, 523])):
            self.assertEqual(bindings[symbol], (3, target))
            self.assertEqual([at - address for at, ref in fields.items()
                              if ref == (7, 16, 3, target)], sites)

    def test_frame_slot_swaps_are_simultaneous_and_counted(self):
        name = "sample"
        x, y = bytes.fromhex("8b7dd4"), bytes.fromhex("8b7dd8")
        with patch.dict(control.C_FRAME_SLOT_PATCHES, {name: ((x, y, 1), (y, x, 2))}):
            self.assertEqual(control.apply_c_frame_slots(name, x + y + y, ()), y + x + x)
            with self.assertRaisesRegex(ValueError, "count"):
                control.apply_c_frame_slots(name, x + y + y + x, ())

    def test_guard_coverage_tracks_frame_reuse_and_partial_inline_math(self):
        name = "sample"
        old = bytes.fromhex("8b45d0")
        shifted = bytes.fromhex("8b45d4")
        kernel = bytes.fromhex("f7ea0fadd0")
        # The second guard spans two bytes of the first one. The third
        # replaces only the IMUL in a five-byte fixed-point operation.
        guards = ((shifted, b"abcd"), (b"cd!", b"xy"), (b"??", kernel[:2]))
        with (patch.dict(control.C_FRAME_SLOT_PATCHES, {name: ((old, shifted, 1),)}),
              patch.dict(control.C_CODE_PATCHES, {name: guards}),
              patch.dict(control.GAME_INLINE_KERNELS, {name: (("mulscale", kernel.hex(), 1),)}),
              patch.dict(control.GAME_GUARD_OVERLAPS, {name: (5, 2)})):
            code = old + b"!??" + kernel[2:]
            covered = bytearray(len(code))
            code = control.apply_c_frame_slots(name, code, [], covered=covered)
            code, _ = control.apply_c_code_patches(name, code, [], covered=covered)
            self.assertEqual(code, b"abxy" + kernel)
            self.assertEqual(covered, bytes([1] * 6 + [0] * 3))
            control.verify_guard_coverage(name, code, covered)
            with self.assertRaisesRegex(ValueError, "math instructions"):
                control.verify_guard_coverage(name, code[:-1] + b"!", covered)
            covered[0], covered[6] = 0, 1
            with self.assertRaisesRegex(ValueError, "Guard coverage"):
                control.verify_guard_coverage(name, code, covered)

    def test_level_cache_key_covers_peers_and_the_wait_loop(self):
        def key(changed):
            with patch.object(restore, "digest", side_effect=lambda p: int(p.name == changed)):
                return restore.fingerprint("clear_frags", "runner")
        original = key("")
        for dependency in ("wait_for_everybody.c", "new_game.c", "player.h", "wall.h"):
            with self.subTest(dependency=dependency):
                self.assertNotEqual(original, key(dependency))

    def test_spot_search_uses_the_weapon_sprite_record(self):
        name = "find_new_spot"
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertEqual(control.C_COMPILE_INCLUDE_FILES[name], control.WEAPON_HEADERS)
        for symbol in ("check_sprite_", "trace_sector_index_", "_sprites", "_sectors"):
            self.assertEqual(control.C_SYMBOL_BINDINGS[name][symbol],
                             control.C_SYMBOL_BINDINGS["fire_hunt_rifle"][symbol])

    def test_diagnostics_share_the_same_three_call_targets(self):
        for name in ("cache_display", "tics", "draw_player_debug"):
            with self.subTest(name=name):
                self.assertNotIn(name, control.C_CODE_PATCHES)
                self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)
                self.assertIn(("dbgtext.h", "DBGTEXT.H"), control.C_COMPILE_INCLUDE_FILES[name])
                bindings = control.C_SYMBOL_BINDINGS[name]
                self.assertEqual(bindings["DEBUG_LOCATION"], (1, 0x4d849))
                self.assertEqual(bindings["_sprintf"], (1, 0x4d8cc))
                self.assertEqual(bindings["printext256_"], (1, 0x36e99))

    def test_cache_display_uses_the_build_descriptor_base(self):
        name = "cache_display"
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)
        bindings = control.C_SYMBOL_BINDINGS[name]
        for unit in ("agecache", "allocache", "initcache", "reportandexit", "suckcache"):
            self.assertEqual(control.C_COMPILE_INCLUDE_FILES[unit], (("cache.h", "CACHE.H"),))
            for symbol in ("_cac", "_cacnum"):
                self.assertEqual(bindings[symbol], tuple(control.C_SYMBOL_BINDINGS[unit][symbol]))

    def test_label_reader_uses_compiler_addressing(self):
        name = "get_label"
        address, size, fields = restore.REGISTERED[name]
        self.assertEqual((address, size, len(fields)), (0x1a554, 160, 8))
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)

    def test_player_input_uses_compiler_layout(self):
        name = "get_player_input"
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)
        self.assertNotIn(name, control.GAME_GUARD_OVERLAPS)
        self.assertEqual(control.C_COMPILE_INCLUDE_FILES[name], control.INPUT_HEADERS)
        for key in ("_players", "_sectors"):
            self.assertEqual(control.C_SYMBOL_BINDINGS[name][key],
                             control.C_SYMBOL_BINDINGS["move_actor"][key])

    def test_player_movement_uses_compiler_layout(self):
        name = "process_player_input"
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)
        self.assertNotIn(name, control.GAME_GUARD_OVERLAPS)
        self.assertEqual(control.C_COMPILE_INCLUDE_FILES[name], control.INPUT_HEADERS)
        for key in ("_players", "_sectors", "_ud"):
            self.assertEqual(control.C_SYMBOL_BINDINGS[name][key],
                             control.C_SYMBOL_BINDINGS["get_player_input"][key])
        # Preserve the signed halfword load and the landing/clipmove slots.
        raw = bytes.fromhex("8b45da 66837de801 8945ac 8b55ac 8945c0 8b5dc0 8945c4 8b45c4")
        covered = bytearray(len(raw))
        self.assertEqual(control.apply_c_frame_slots(name, raw, (), covered=covered), raw)
        self.assertEqual(covered, bytes(len(raw)))

    def test_frame_slot_changes_reject_overlapping_fixups_and_modified_compares(self):
        name = "test"
        before = bytes.fromhex("66837de401")
        after = bytes.fromhex("66837de801")
        for result in (after, after[:-1] + b"\x02", b"\x66\x83\x75" + after[3:]):
            with self.subTest(result=result), patch.dict(
                    control.C_FRAME_SLOT_PATCHES, {name: ((before, result, 1),)}):
                if result == after:
                    self.assertEqual(control.apply_c_frame_slots(name, before, ()), after)
                    with self.assertRaisesRegex(ValueError, "Overlapping"):
                        control.apply_c_frame_slots(name, before, (Fixup(
                            segment=1, offset=2, width=4, location=9, relative=False,
                            frame=(1, 2), target=(2, 1), displacement=0),))
                else:
                    with self.assertRaises(ValueError):
                        control.apply_c_frame_slots(name, before, ())

    def test_steering_shares_the_actor_records_without_corrections(self):
        name = "alter_angle"
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)
        self.assertEqual(control.C_COMPILE_INCLUDE_FILES[name], control.MOTION_HEADERS)
        for symbol in ("_g_sp", "_g_i", "_hittype", "_players"):
            self.assertEqual(control.C_SYMBOL_BINDINGS[name][symbol],
                             control.C_SYMBOL_BINDINGS["move_actor"][symbol])

    def test_spawn_and_movement_share_the_game_records(self):
        self.assertNotIn("spawn", control.C_CODE_PATCHES)
        self.assertNotIn("spawn", control.C_FRAME_SLOT_PATCHES)
        self.assertIn(("spawn.h", "SPAWN.H"), control.C_COMPILE_INCLUDE_FILES["spawn"])
        self.assertEqual(control.C_SYMBOL_BINDINGS["spawn"]["_hittype"],
                         control.C_SYMBOL_BINDINGS["move_actor"]["_hittype"])
        for unit in ("spawn", "predict_movement"):
            headers = control.C_COMPILE_INCLUDE_FILES[unit]
            for header in control.WEAPON_HEADERS + control.USER_HEADER:
                self.assertIn(header, headers)
            symbols = control.C_SYMBOL_BINDINGS[unit]
            self.assertEqual(symbols["_ud"], (3, control.GAME_BSS["_ud"][0]))
        for symbol in ("_players", "_sprites", "_sectors", "_myconnectindex"):
            self.assertEqual(control.C_SYMBOL_BINDINGS["predict_movement"][symbol],
                             control.C_SYMBOL_BINDINGS["spawn"][symbol])
        for unit in ("predict_movement", "correct_predicted_movement"):
            self.assertNotIn(unit, control.C_CODE_PATCHES)
            self.assertNotIn(unit, control.C_FRAME_SLOT_PATCHES)
            self.assertNotIn(unit, control.GAME_GUARD_OVERLAPS)
            self.assertIn(("player.h", "PLAYER.H"), control.C_COMPILE_INCLUDE_FILES[unit])

    def test_actor_charges_whole_assembly_alternatives_and_branches(self):
        name = "move_actor"
        self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)
        self.assertNotIn(name, control.C_CODE_PATCHES)
        guards = control.C_ASM_GUARDS[name]
        self.assertEqual(len(guards), 14)
        self.assertEqual([(at, left, right) for at, left, right in guards if left != right],
                         [(0x321, 24, 22), (0x8a4, 40, 45)])
        self.assertEqual(sum(right for _, left, right in guards if left == right), 61)
        self.assertEqual(sum(right for _, _, right in guards), 128)

    def test_animation_guard_only_rebinds_stack_operands(self):
        name = "animate_sprites"
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertNotIn(name, control.GAME_GUARD_OVERLAPS)
        self.assertEqual(control.C_COMPILE_INCLUDE_FILES[name], control.MOTION_HEADERS + control.USER_HEADER)
        for symbol in ("_ud", "_players", "_hittype"):
            self.assertEqual(control.C_SYMBOL_BINDINGS[name][symbol], (3, control.GAME_BSS[symbol][0]))
        rows = control.C_FRAME_SLOT_PATCHES[name]
        self.assertEqual(sum(count for _, _, count in rows), 22)
        before = b"".join(old * count for old, _, count in rows)
        self.assertEqual(len(before), 69)
        after = b"".join(new * count for _, new, count in rows)
        self.assertEqual(control.apply_c_frame_slots(name, before, ()), after)
        with self.assertRaises(ValueError):
            control.apply_c_frame_slots(name, before, (Fixup(
                segment=1, offset=2, width=4, location=9, relative=False,
                frame=(1, 2), target=(2, 1), displacement=0),))
        with self.assertRaises(ValueError):
            control.apply_c_frame_slots(name, before.replace(b"\x89\x55", b"\x8b\x55", 1), ())

    def test_overhead_map_uses_compiler_layout_and_shared_records(self):
        name = "draw_overhead_map"
        address, size, fields = restore.REGISTERED[name]
        self.assertEqual((address, size, len(fields)), (0x27a60, 4191, 121))
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertNotIn(name, control.C_FRAME_SLOT_PATCHES)
        self.assertNotIn(name, control.GAME_GUARD_OVERLAPS)
        self.assertEqual(control.C_COMPILE_INCLUDE_FILES[name],
                         control.WEAPON_HEADERS + control.WALL_HEADERS + control.USER_HEADER)
        bindings = control.C_SYMBOL_BINDINGS[name]
        for key in ("_players", "_walls", "draw_line_"):
            self.assertEqual(bindings[key], control.C_SYMBOL_BINDINGS["draw_hunt_map"][key])
        self.assertEqual(bindings["_ud"], control.C_SYMBOL_BINDINGS["menus"]["_ud"])
        for site, delta in ((0x2877b, 6), (0x2884a, 0x5db)):
            self.assertEqual(fields[site], (7, 16, 3, bindings["_ud"][1] + delta))
        self.assertEqual(sum(len(bytes.fromhex(code)) * count
                             for _, code, count in control.GAME_INLINE_KERNELS[name]), 416)

    def test_menu_units_use_the_same_state(self):
        bindings = control.C_SYMBOL_BINDINGS
        menu = bindings["menus"]
        self.assertNotIn("probe", control.C_CODE_PATCHES)
        self.assertNotIn("menus", control.C_CODE_PATCHES)
        self.assertNotIn("draw_menu_options", control.C_CODE_PATCHES)
        address, size, fields = restore.REGISTERED["menus"]
        self.assertEqual((address, size, len(fields)), (0x267bc, 4541, 259))
        self.assertEqual(fields[address + 1506], (7, 16, 3, menu["_ud"][1] + 0xa73))
        address, size, fields = restore.REGISTERED["draw_menu_options"]
        self.assertEqual((address, size, len(fields)), (0x263cc, 928, 79))
        for site, offset in ((405, 14), (413, 8), (418, 16), (434, 12), (443, 4)):
            self.assertEqual(fields[address + site], (7, 0, 3, menu["_menu_actor"][1] + offset))
        for alias in ("_level", "_brightness_level", "_selection", "_actor", "_controller"):
            self.assertNotIn(alias, menu)
        self.assertFalse(any(name.startswith("_setting_") for name in menu))
        for unit in ("menus", "draw_menu_options", "probe"):
            self.assertIn(("menu.h", "MENU.H"), control.C_COMPILE_INCLUDE_FILES[unit])
            for name in ("_totalclock", "_screen_width", "_screen_height", "rotate_sprite_"):
                self.assertEqual(menu[name], bindings[unit][name])
        for name in ("_controller_type", "_mouse_present", "_buttonstat", "_probey", "_onbar", "_sh"):
            self.assertEqual(menu[name], bindings["probe"][name])
        self.assertEqual(menu["_menu_actor"], bindings["draw_menu_options"]["_menu_actor"])
        for name in ("_players", "_ud"):
            self.assertEqual(menu[name], bindings["script_execute"][name])

    def test_menu_tables_and_switch_operands(self):
        from dataclasses import replace
        import struct

        check = control.verify_game_switches
        for unit, prefix, bases in (("menus", 84, (0, 24, 48, 64)),
                                    ("draw_menu_options", 16, (0,))):
            with self.subTest(unit=unit):
                size, cases, dispatches = control.GAME_SWITCHES[unit]
                self.assertEqual(len(cases) * 4, prefix)
                self.assertEqual(tuple(base for _, base, _ in dispatches), bases)
                code = bytearray(size)
                struct.pack_into(f"<{len(cases)}I", code, 0, *cases)
                sites = list(range(0, prefix, 4))
                for site, base, _ in dispatches:
                    code[site - 4:site] = bytes.fromhex("2eff2485")
                    struct.pack_into("<I", code, site, base)
                    sites.append(site)
                fields = [Fixup(1, at, 4, 9, False, (1, 2), (0, 1), 0) for at in sites]
                entry = [(1, prefix, unit + "_")]
                check(unit, code, fields, entry)
                with self.assertRaisesRegex(ValueError, "entry"):
                    check(unit, code, fields, [(1, 0, unit + "_")])
                with self.assertRaisesRegex(ValueError, "relocations"):
                    check(unit, code, fields[:-1], entry)
                with self.assertRaisesRegex(ValueError, "relocations"):
                    check(unit, code, [replace(fields[0], frame=(1, 1)), *fields[1:]], entry)
                for start in [*sites, *(site - 4 for site, _, _ in dispatches)]:
                    damaged = code.copy()
                    damaged[start] ^= 1
                    with self.assertRaisesRegex(ValueError, "case|dispatch"):
                        check(unit, damaged, fields, entry)

    def test_hunt_initializer_reads_the_original_tile_arrays_without_corrections(self):
        name = "initialize_hunt_sprites"
        self.assertNotIn(name, control.C_CODE_PATCHES)
        start, size, fields = restore.REGISTERED[name]
        self.assertEqual((start, size, len(fields)), (0x52BA8, 1450, 87))
        bindings = control.C_SYMBOL_BINDINGS[name]
        # Each signed dimension is the high word of a dword load.
        for symbol, offset, address, addend in (
                ("_tile_memory", 0x50C, 0x169E68, 0),
                ("_tile_width", 0x515, 0x17CEE8, -2),
                ("_tile_height", 0x521, 0x1816E8, -2)):
            self.assertEqual(bindings[symbol], (3, address))
            self.assertEqual(fields[start + offset], (7, 16, 3, address + addend))

    def test_range_target_tables_share_one_entry(self):
        from dataclasses import replace
        import struct
        from omf_fixups import Fixup

        def check(code, fixups, publics):
            control.verify_game_switches("hit_range_target", code, fixups, publics)

        self.assertNotIn("hit_range_target", control.C_CODE_PATCHES)
        code = bytearray(587)
        struct.pack_into("<10I", code, 0, 348, 351, 356, 361, 366, 414, 417, 432, 422, 429)
        sites = [*range(0, 40, 4), 344, 410]
        for site, base in ((344, 0), (410, 20)):
            code[site - 4:site] = bytes.fromhex("2eff2485")
            struct.pack_into("<I", code, site, base)
        fixups = [Fixup(1, at, 4, 9, False, (1, 2), (0, 1), 0) for at in sites]
        entry = [(1, 40, "hit_range_target_")]
        check(code, fixups, entry)
        with self.assertRaisesRegex(ValueError, "entry"):
            check(code, fixups, [(1, 20, "hit_range_target_")])
        for bad in (fixups[:-1], fixups[1:], fixups + fixups[:1],
                    [replace(fixups[0], frame=(1, 1)), *fixups[1:]],
                    [*fixups[:-1], replace(fixups[-1], relative=True)]):
            with self.assertRaisesRegex(ValueError, "relocations"):
                check(code, bad, entry)
        for offset, value in ((0, 39), (20, 348), (36, 587), (344, 20), (410, 0), (406, 0)):
            changed = code.copy()
            struct.pack_into("<I", changed, offset, value)
            with self.assertRaisesRegex(ValueError, "case|dispatch"):
                check(changed, fixups, entry)

    def test_shotgun_uses_nine_local_pellet_destinations(self):
        from dataclasses import replace
        import struct
        from omf_fixups import Fixup

        name = "fire_hunt_shotgun"
        code = bytearray(1412)
        struct.pack_into("<9I", code, 0, 925, 855, 782, 711, 640, 570, 500, 430, 360)
        code[353:356] = bytes.fromhex("2effa1")
        fields = [Fixup(1, at, 4, 9, False, (1, 2), (0, 1), 0)
                  for at in (*range(0, 36, 4), 356)]
        entry = [(1, 36, name + "_")]
        check = control.verify_game_switches
        check(name, code, fields, entry)
        with self.assertRaisesRegex(ValueError, "entry"):
            check(name, code, fields, [(1, 0, name + "_")])
        for i in range(len(fields)):
            shifted = fields.copy()
            shifted[i] = replace(fields[i], displacement=1)
            with self.assertRaisesRegex(ValueError, "relocations"):
                check(name, code, shifted, entry)
        for site in (*range(0, 36, 4), 353, 356):
            changed = code.copy()
            changed[site] ^= 1
            with self.assertRaisesRegex(ValueError, "case|dispatch"):
                check(name, changed, fields, entry)

    def test_config_data_checks_each_public_and_terminator(self):
        first = control.CONFIG_TEXT_ADDRESS - control.OBJECTS[2].base
        labels = sorted({(4, off - first, symbol)
                         for name in control.CONFIG_TEXT_UNITS
                         for symbol, (obj, off) in control.C_SYMBOL_BINDINGS[name].items()
                         if obj == 3 and first <= off < first + control.CONFIG_TEXT_SIZE})
        self.assertEqual(len(labels), 89)
        payload = bytearray(b"x" * control.CONFIG_TEXT_SIZE)
        for end in [off for _, off, _ in labels[1:]] + [len(payload)]:
            payload[end - 1] = 0
        section = {"name": "_DATA", "cls": "DATA", "data": payload, "initialized": b"\1" * len(payload)}
        parts = [None, dict(name="_TEXT"), dict(name="CONST", data=b""),
                 dict(name="CONST2", data=b""), section]

        def span(code=b"", fields=(), symbols=labels):
            return control.config_text_span((code, fields, [None], parts, symbols))

        self.assertEqual(span(), ("config_text", 0xa0278, bytes(payload), {}))
        for change in (dict(code=b"X"), dict(fields=(1,)), dict(symbols=labels + [(1, 0, "extra")])):
            with self.assertRaisesRegex(ValueError, "CONFIG"):
                span(**change)
        with patch.dict(section, {"initialized": bytes(len(payload))}):
            with self.assertRaisesRegex(ValueError, "storage"):
                span()
        original = labels[1]
        labels[1] = (4, original[1] + 4, original[2])
        with self.assertRaisesRegex(ValueError, "CONFIG symbols"):
            span()
        labels[1] = original
        payload[original[1] - 1] = ord("x")
        with self.assertRaisesRegex(ValueError, "terminator"):
            span()
        payload.pop()
        with self.assertRaisesRegex(ValueError, "storage"):
            span()

    def test_allocation_lookup_calls_guard_checker_and_shares_its_return(self):
        from omf_fixups import Fixup
        group, = [g for g in control.SHARED_C_GROUPS if g[0][0] == "mc_check_guards"]
        names, fixes = [None], []
        for member, _, _ in group:
            for site, symbol, relative in control.SHARED_C_REFS[member]:
                names.append(symbol)
                fixes.append(Fixup(1, site, 4, 9, relative, (5, None), (2, len(names) - 1), 0))
        labels = [(1, offset, label) for _, label, offset in group]
        raw = bytearray(518)
        raw[501] = 0xe8
        raw[513:] = b"\xe9" + (190 - len(raw)).to_bytes(4, "little", signed=True)

        def split():
            return control.split_shared_c_context(
                "mc_lookup_allocation", raw, fixes, names, [None, {"cls": "CODE"}], labels)

        body, fields = split()
        self.assertEqual(body, raw[199:])
        self.assertEqual(fields[-1].offset, 502 - 199)
        self.assertTrue(fields[-1].relative)
        self.assertEqual(names[fields[-1].target[1]], "MC_CHECK_GUARDS")
        raw[514] ^= 1
        with self.assertRaisesRegex(ValueError, "internal C transfer"):
            split()
        raw[514] ^= 1
        names[-1] = "MC_CHECK_ACCESS"
        with self.assertRaisesRegex(ValueError, "relocation layout"):
            split()

    def test_shared_logging_transfers_and_rebased_operands(self):
        from omf_fixups import Fixup
        group, = [g for g in control.SHARED_C_GROUPS if g[0][0] == "mc_log_printf"]
        names = [None]
        fixes = []
        for member, _, _ in group:
            for site, symbol, relative in control.SHARED_C_REFS[member]:
                names.append(symbol)
                fixes.append(Fixup(1, site, 4, 9, relative, (5, None), (2, len(names) - 1), 0))
        labels = [(1, offset, label) for _, label, offset in group]
        sections = [None, {"cls": "CODE"}]
        raw = bytearray(265)
        for site in (122, 220):
            raw[site] = 0xe8
            raw[site + 1:site + 5] = (229 - (site + 5)).to_bytes(4, "little")
        raw[145] = 0xc3
        for site in (244, 253):
            raw[site:site + 2] = bytes([0x74, (145 - site - 2) & 255])

        def split():
            return control.split_shared_c_context(
                "mc_log_flush", raw, fixes, names, sections, labels)

        code, relative = split()
        self.assertEqual(code, raw[229:])
        self.assertEqual([f.offset for f in relative], [2, 19, 27, 32])
        for index in (123, 145, 221, 245, 254):
            raw[index] ^= 1
            with self.subTest(index=index), self.assertRaises(ValueError):
                split()
            raw[index] ^= 1
        names[1] = "_unrelated"
        with self.assertRaisesRegex(ValueError, "relocation layout"):
            split()

    def test_preserved_operation_wrappers_share_the_initializer_return(self):
        from omf_fixups import Fixup
        group, = [g for g in control.SHARED_C_GROUPS if g[0][0] == "mc_ensure_initialized"]
        labels = [(1, offset, label) for _, label, offset in group]
        sections = [None, {"cls": "CODE"}]
        names, fixes = [None], []
        for member, _, _ in group:
            for site, symbol, relative in control.SHARED_C_REFS[member]:
                names.append(symbol)
                fixes.append(Fixup(1, site, 4, 9, relative, (5, None), (2, len(names) - 1), 0))
        raw = bytearray(264)
        for site in (243, 259):
            raw[site] = 0xe9
            raw[site + 1:site + 5] = (20 - site - 5).to_bytes(4, "little", signed=True)

        def split():
            return control.split_shared_c_context(
                "mc_leave_preserved", raw, fixes, names, sections, labels)

        code, relative = split()
        self.assertEqual(len(code), 16)
        self.assertEqual([f.offset for f in relative], [7])
        for site in (244, 260):
            raw[site] ^= 1
            with self.assertRaisesRegex(ValueError, "transfer"):
                split()
            raw[site] ^= 1
        labels[1] = (1, 29, "MC_ENTER")
        with self.assertRaisesRegex(ValueError, "entries"):
            split()

    def test_handle_deletion_keeps_the_shared_return_and_symbolic_calls(self):
        from omf_fixups import Fixup
        group, = [g for g in control.SHARED_C_GROUPS if g[0][0] == "erase_handle_entry"]
        labels = [(1, offset, label) for _, label, offset in group]
        self.assertEqual([offset for _, offset, _ in labels], [0, 96, 1058, 1122])
        names, fixes = [None], []
        for member, _, _ in group:
            self.assertNotIn(member, control.C_CODE_PATCHES)
            self.assertNotIn(member, control.C_FRAME_SLOT_PATCHES)
            for site, symbol, relative in control.SHARED_C_REFS[member]:
                names.append(symbol)
                fixes.append(Fixup(1, site, 4, 9, relative, (5, None), (2, len(names) - 1), 0))
        raw = bytearray(1213)
        raw[1208] = 0xe9
        raw[1209:] = (1052 - len(raw)).to_bytes(4, "little", signed=True)

        def split(member):
            return control.split_shared_c_context(
                member, raw, fixes, names, [None, {"cls": "CODE"}], labels)

        code, rebased = split("shrink_handle_root")
        self.assertEqual(code, raw[1122:])
        self.assertEqual([f.offset for f in rebased], [9, 25, 57, 62, 79])
        _, rebased = split("erase_handle_node")
        self.assertEqual([f.offset for f in rebased if names[f.target[1]] == "merge_handle_nodes_"],
                         [506, 786])
        for site in (1208, 1209, 1212):
            raw[site] ^= 1
            with self.subTest(site=site), self.assertRaisesRegex(ValueError, "transfer"):
                split("erase_handle_entry")
            raw[site] ^= 1
        names[names.index("erase_handle_node_")] = "merge_handle_nodes_"
        with self.assertRaisesRegex(ValueError, "relocation"):
            split("merge_handle_nodes")

    def test_handle_nodes_check_both_near_conditions_and_rebase_calls(self):
        from omf_fixups import Fixup
        group, = [g for g in control.SHARED_C_GROUPS if g[0][0] == "configure_handle_nodes"]
        labels = [(1, offset, label) for _, label, offset in group]
        names, fixes = [None], []
        for member, _, _ in group:
            for site, symbol, relative in control.SHARED_C_REFS[member]:
                names.append(symbol)
                fixes.append(Fixup(1, site, 4, 9, relative, (5, None), (2, len(names) - 1), 0))
        raw = bytearray(739)
        for site, op, dest in ((177, b"\x74", 123), (187, b"\xeb", 123),
                               (269, b"\xe9", 123), (336, b"\x0f\x85", 123),
                               (356, b"\xe9", 123), (604, b"\x0f\x84", 86),
                               (734, b"\xe9", 512)):
            width = 1 if site < 200 else 4
            end = site + len(op) + width
            raw[site:end] = op + (dest - end).to_bytes(width, "little", signed=True)

        def split():
            return control.split_shared_c_context(
                "allocate_handle_node_block", raw, fixes, names, [None, {"cls": "CODE"}], labels)

        code, relative = split()
        self.assertEqual(code, raw[570:])
        self.assertEqual([f.offset for f in relative if f.relative], [14])
        for site in (178, 188, 270, 336, 337, 338, 357, 604, 605, 609, 735):
            raw[site] ^= 1
            with self.subTest(site=site), self.assertRaisesRegex(ValueError, "transfer"):
                split()
            raw[site] ^= 1

    def test_aux_ends_before_the_next_header_and_keeps_continued_instructions(self):
        from code_attribution import attribution_source, aux_pragmas

        declaration = "#pragma aux analog_lookup parm [eax] value [eax] modify exact [eax]"
        config = '#pragma data_seg("_DATA", "DATA")\n#define TEXT(s) char name[] = s;\n'
        self.assertEqual(aux_pragmas(declaration + "\n" + config), [declaration])
        body = '#pragma aux tick = \\\n    "inc eax" \\\n    modify exact [eax]'
        self.assertEqual(aux_pragmas(body + "\n" + config), [body.replace("\\\n", " ")])
        for unit in ("analog_lookup", "read_keys", "setup_mouse", "setup_gamepad", "setup_joystick"):
            self.assertFalse(any("=" in p and '"' in p for p in aux_pragmas(attribution_source(unit))))

    def test_attribution_follows_nested_dos_includes_once(self):
        from code_attribution import attribution_source
        # A literal n in a filename must not be interpreted as a newline.
        for name in ("mc_heap_trace", "mc_trace_event"):
            expanded = attribution_source(name)
            self.assertIn("#define MC_RUN_H", expanded)
            self.assertNotIn("#include", expanded)
        text = attribution_source("mc_free")
        self.assertEqual(text.count("struct mc_allocation {"), 1)
        self.assertIn("void mc_free(uint32 pointer)", text)
        self.assertNotIn("#include", text)
        with patch.dict(control.C_COMPILE_INCLUDE_FILES,
                        {"mc_free": (("mc_free.c", "MCHEAP.C"),)}):
            with self.assertRaisesRegex(ValueError, "repeated include"):
                attribution_source("mc_free")
        with patch.dict(control.C_COMPILE_INCLUDE_FILES,
                        {"mc_free": control.C_COMPILE_INCLUDE_FILES["mc_free"][:-1]}):
            with self.assertRaisesRegex(ValueError, "Unexpected"):
                attribution_source("mc_free")

    def test_joint_compilation_requires_identical_context(self):
        names = ["mc_allocate", "mc_free"]
        paths = [restore.ROOT / "src" / (name + ".c") for name in names]
        flags = {name: control.compiler_flags(name) for name in names}
        files = {name: control.C_COMPILE_INCLUDE_FILES[name] for name in names}
        self.assertEqual(control.shared_c_objects(paths, flags, files), {"mc_free": "mc_allocate"})
        self.assertEqual(control.shared_c_objects(paths[1:], flags, files), {})
        with patch.object(Path, "read_text", return_value='#include "MCHEAP.C"\nint extra;'):
            self.assertEqual(control.shared_c_objects(paths, flags, files), {})
        flags["mc_free"].append("/or")
        self.assertEqual(control.shared_c_objects(paths, flags, files), {})
        flags["mc_free"].pop()
        files["mc_free"] = files["mc_free"][:-1]
        self.assertEqual(control.shared_c_objects(paths, flags, files), {})

    def test_full_and_focused_are_disjoint(self):
        for argv in (["batch"], ["batch", "loadvoxel", "--finish"],
                     ["batch", "--finish", "--reuse-checks"]):
            with self.subTest(argv=argv), contextlib.redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                restore.parse_args(argv)
        self.assertTrue(restore.parse_args(["batch", "--finish"]).finish)

    def test_build_directory_cannot_replace_sources_or_reference(self):
        for path in ("src", "work", "work/../tools"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                restore.scratch(restore.ROOT / path)
        with contextlib.redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            restore.parse_args(["validate", "--reference", str(restore.WORK / "batch/RDH.EXE")])

    def test_select_registered_and_original(self):
        self.assertEqual(restore.registered("src/getmousevalues.c"), "getmousevalues")
        self.assertEqual(restore.registered("GETMOUSEVALUES_"), "getmousevalues")
        original = restore.find_public("ENGINE:getmousevalues_")
        self.assertEqual((original.address, original.size), (0x45190, 68))
        self.assertEqual(restore.overlap(original), ["getmousevalues"])

    def test_cache_requires_matching_object_and_transitive_includes(self):
        with TemporaryDirectory() as directory, patch.object(control, "compile_c_objects") as compiler:
            args = restore.parse_args(["batch", "mc_tree_first", "--reuse-checks"])
            args.build = Path(directory)
            unit = args.units[0]
            compiler.side_effect = lambda pending, *rest: {p.stem: b"object" for p in pending}
            with contextlib.redirect_stdout(StringIO()):
                for runner, expected in (("one", 1), ("one", 0), ("two", 1)):
                    restore.compile_units(args.units, args, runner)
                    self.assertEqual(len(compiler.call_args.args[0]), expected)
                (args.build / "objects/mc_tree_first.obj").write_bytes(b"stale")
                restore.compile_units(args.units, args, "two")
                self.assertEqual(len(compiler.call_args.args[0]), 1)
                with patch.dict(control.C_COMPILE_INCLUDE_FILES,
                                {unit: (("mc_tree_read_current.c", "ALIAS.C"),)}):
                    restore.compile_units(args.units, args, "two")
                    self.assertEqual(len(compiler.call_args.args[0]), 1)

    def test_probe_uses_unit_scheduling_and_includes(self):
        with patch.object(control, "_compile_batch", return_value={}) as batch, \
                patch.object(control, "compiler_slot", contextlib.nullcontext):
            control.compile_c_objects([Path("a.c"), Path("b.c")], None, None, None,
                                      aliases={"a": "mc_enter", "b": "read_setup"})
            flags, includes = batch.call_args.args[-2:]
        self.assertEqual(flags["a"], restore.flags("mc_enter"))
        self.assertEqual(flags["b"], restore.flags("read_setup"))
        self.assertNotIn("/or", flags["a"])
        self.assertIn("/or", flags["b"])
        self.assertIn(("cfgtext.h", "cfgtext.h"), includes["b"])

    def test_compiler_serializes_bounded_groups(self):
        sources = [Path(f"source{i}.c") for i in range(401)]
        with patch.object(control, "_compile_batch", return_value={}) as batch, \
                patch.object(control, "compiler_slot", contextlib.nullcontext):
            control.compile_c_objects(sources, None, None, None)
            self.assertEqual([len(call.args[0]) for call in batch.call_args_list], [192, 192, 17])
            self.assertEqual([p for call in batch.call_args_list for p in call.args[0]], sources)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            control.compile_c_objects([Path("x.c"), Path("X.c")], None, None, None)

    @staticmethod
    def example_profile():
        data = {key: n for (_, key), n in zip(coverage.LABELS, (300, 61, 31, 5, 3, 600))}
        data.update(
            whole_code_bearing_bytes=1000, standalone_code_bearing_bytes=400,
            module_assembly_bytes_upper_bound=1,
            compiled_modules={"ENGINE": {"inline": 6}},
            audio_modules={"MVREVERB": {"inline": 0, "assembly": 1},
                           "MV_MIX": {"inline": 0, "assembly": 1},
                           "MV_MIX16": {"inline": 0, "assembly": 0},
                           "C": {"inline": 3, "assembly": 0}},
            mact_modules={"JOYSTICK": {"inline": 0, "assembly": 1},
                          "C": {"inline": 2, "assembly": 0}},
            runtime_sections={"a": {"member": "open", "inline": 3},
                              "b": {"member": "unclassified_runtime", "inline": 7}},
            c_spans=[{"span": "pan_3d_sound", "verified_inline_bytes": 5},
                     {"span": "unclassified", "verified_inline_bytes": 5}])
        return data

    def test_markdown_progress_table(self):
        data = self.example_profile()
        # Four native assembly bytes and 19 of the 31 inline bytes have evidence.
        self.assertEqual(coverage.assembly_plan(data), (77, 23))
        self.assertEqual(coverage.assembly_plan(data | {"memcheck_assembly_bytes": 1}), (76, 24))
        with self.assertRaisesRegex(ValueError, "measured providers"):
            coverage.assembly_plan(data | {"memcheck_assembly_bytes": 2})
        trial = (200, 2, 250, 3, 10, 40)
        lines = coverage.progress_table(data, trial).splitlines()
        self.assertEqual(len(lines), 7)
        rows = [[part.strip() for part in line.split("|")[1:-1]] for line in lines[2:]]
        self.assertEqual([(label, percent) for label, percent, bar in rows],
                         [("C", "**30.000%**"), ("ASM to reconstruct", "**7.700%**"),
                          ("ASM to keep", "**2.300%**"), ("WMAKE / WLINK", "**25.000%**"),
                          ("Precompiled code", "**60.000%**")])
        for _, _, bar in rows:
            self.assertEqual(len(bar.strip("`")), 24)
        self.assertEqual(rows[3][2].strip("`"), "█" * 6 + "░" * 18)
        self.assertTrue(rows[2][2].strip("`").startswith("▌"))
        self.assertEqual(coverage.assembly_plan(data | {"pinned_object_code_bytes_unattributed": 0,
                                                       "whole_code_bearing_bytes": 400}), (77, 23))

    def test_inconsistent_progress_rejected(self):
        data = self.example_profile()
        for bad in (dict(whole_code_bearing_bytes=1001), dict(standalone_code_bearing_bytes=600),
                    dict(compiler_bytes_lower_bound=301, verified_inline_bytes=30,
                         patch_bytes_upper_bound=-1, assembly_source_bytes_upper_bound=67),
                    dict(module_assembly_bytes_upper_bound=4), dict(c_spans=[])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                coverage.assembly_plan(data | bad)
        for made, linked in ((0, 100), (250, 200), (250, 1001)):
            with self.assertRaisesRegex(ValueError, "native build"):
                coverage.progress_table(data, (made, 2, linked, 3, 10, 40))

    def test_runtime_assembly_displaces_only_precompiled_code(self):
        data = self.example_profile()
        data["runtime_sections"]["dos"] = {"member": "intxa386", "assembly": 10, "inline": 0}
        data["assembly_source_bytes_upper_bound"] += 10
        data["standalone_code_bearing_bytes"] += 10
        data["pinned_object_code_bytes_unattributed"] -= 10
        self.assertEqual(coverage.assembly_plan(data), (77, 33))
        self.assertEqual(coverage.counts(data)[0], 300)

    def test_conventional_coverage_recounts_unique_sites_and_host_assembly(self):
        self.assertEqual(coverage.conventional_counts(), (330889, 499, 342037, 501, 14851, 24141))
        trial = coverage.json.loads((coverage.ROOT / "tools/data/wlink-trial.json").read_bytes())
        trial["modules"]["RASTER"]["sites"] += 1
        with self.assertRaisesRegex(ValueError, "site mismatch"):
            coverage.conventional_counts(trial)
        trial["modules"]["RASTER"]["sites"] -= 1
        trial["modules"]["RASTER"]["wmake"] = False
        with self.assertRaisesRegex(ValueError, "Incorrect WMAKE"):
            coverage.conventional_counts(trial)

    def test_attribution_updates_only_one_block(self):
        before = "kept\n" + coverage.START + "\nold\n" + coverage.END + "\nlicense"
        self.assertEqual(coverage.block(before, "new"), before.replace("old", "new"))
        for bad in (before * 2, "none", coverage.END + coverage.START):
            with self.assertRaises(ValueError):
                coverage.block(bad, "new")


if __name__ == "__main__":
    unittest.main()
