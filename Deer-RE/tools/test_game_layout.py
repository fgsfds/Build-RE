"""Check the boundary between the WMAKE game units and the exact linker."""
import json
import struct
from dataclasses import replace
from pathlib import PureWindowsPath
from unittest import TestCase
from unittest.mock import patch

import conventional
from omf_fixups import Fixup
import game_layout as game
import verify_control as control
import verify_relocations


class GameLinkTests(TestCase):
    def test_recipe_covers_exactly_the_translation_units(self):
        src = conventional.sources()
        base = conventional.sources(mact=False)
        self.assertFalse(any(p.startswith(("GAME/", "GAME.")) for p in base))
        self.assertNotIn("file game\\", base["TRIAL.RSP"])
        self.assertNotIn("#define TOOLKIT_ONLY", src["HOST.C"])
        self.assertTrue(base["HOST.C"].startswith("#define TOOLKIT_ONLY\n"))
        recipe = src["GAME/MAKEFILE"].replace("&\n", " ")
        flags = recipe.split("CFLAGS = ", 1)[1].splitlines()[0].split()
        interpolation_flags = recipe.split("INTERFLAGS = ", 1)[1].splitlines()[0].split()
        self.assertIn("dointer.obj : dointer.c\n    wcc386 dointer.c $(INTERFLAGS) /fo=$@", recipe)
        interrupt_flags = recipe.split("CDINTFLAGS = ", 1)[1].splitlines()[0].split()
        self.assertIn("cdint.obj : cdint.c cdrom.h dpmireg.h\n    wcc386 cdint.c $(CDINTFLAGS) /fo=$@", recipe)
        policies = {"$(" + key + ")": values.split() for key, values in
                    (line.split(" = ", 1) for line in recipe.splitlines()
                     if line.startswith(("MC", "CFLAGS")) and " = " in line)}
        targets = recipe.split("all : ", 1)[1].split(".SYMBOLIC")[0].split()
        lines = src["TRIAL.RSP"].splitlines()
        self.assertIn("option caseexact", lines)
        self.assertCountEqual(targets, [n.lower() + ".obj" for n in game.SOURCES])
        self.assertEqual(len(set(game.SOURCES.values())), len(game.SOURCES))
        for tag, stem in game.SOURCES.items():
            path = "GAME/" + tag + ".C"
            self.assertEqual(src[path], (control.ROOT / "src" / (stem + ".c")).read_text())
            expected = {"DOINTER": interpolation_flags, "CDINT": interrupt_flags}.get(tag, flags)
            if tag in ("SNDSTART", "SNDSTOP", "MUSSTART", "MUSSTOP", "SNDALLOC", "SNDFREE", "CFGDEFS"):
                # WMAKE expands $< to all prerequisites, including the headers.
                self.assertIn(f"    wcc386 {tag.lower()}.c $(CFLAGS) /fo=$@", recipe.splitlines())
            if tag.startswith("MC"):
                command = "    wcc386 " + tag.lower() + ".c "
                rule = next(line for line in recipe.splitlines() if line.startswith(command))
                policy = rule.removeprefix(command).removesuffix(" /fo=$@")
                expected = policies[policy]
            self.assertEqual(expected, control.compiler_flags(stem))
            for name, alias in control.C_COMPILE_INCLUDE_FILES.get(stem, ()):
                self.assertEqual(src["GAME/" + alias.upper()], (control.ROOT / "src" / name).read_text())
            obj = str(PureWindowsPath(conventional.object_path(tag))).lower()
            self.assertEqual(lines.count("file " + obj), 1)
            self.assertLess(lines.index("file " + obj), lines.index("file mact\\control.obj"))
        with patch.dict(control.C_CODE_PATCHES, {"inventory": ()}):
            with self.assertRaisesRegex(ValueError, "unpatched"):
                game.placements()
        with self.assertRaisesRegex(ValueError, "complete set"):
            verify_relocations.generate_sections(None, None, None, None, None, game_objects={})

    def test_shared_groups_keep_all_entries_and_use_one_object(self):
        locations = game.placements()
        objects = {stem: object() for stem in game.SOURCES.values()}
        expanded = game.expand_game_objects(objects)
        self.assertEqual(set(expanded), set(game.CODE_STEMS) | set(game.STATE_UNITS.values()))
        for tag, start, size, entries in (
                ("MCADJUST", 0x63A52, 263, [
                    (0, "MC_ADJUST_ALLOCATION"), (39, "MC_UNADJUST_ALLOCATION"), (74, "MC_RAISE"),
                    (110, "MC_WRITE_GUARD"), (137, "MC_WRITE_END_GUARD"),
                    (167, "MC_TEST_GUARD"), (233, "MC_TEST_END_GUARD")]),
                ("MCLGIND", 0x81738, 47, [(0, "MC_LOG_INDENT"), (32, "MC_LOG_DETAIL")]),
                ("MCCHECK", 0x620E8, 92, [(0, "mc_is_checking_"), (55, "mc_slow_active_")]),
                ("MCLOGEN", 0x88D12, 31, [(0, "mc_logging_enabled_"), (14, "mc_is_suppressed_"),
                                         (22, "mc_has_severity_")]),
                ("MCSMALL", 0x73D7F, 32, [(0, "MC_NEAR_POINTER_SMALL"), (20, "MC_FAR_POINTER_SMALL")]),
                ("MCWORDS", 0x8A876, 194, [(0, "insert_handle_words_"), (123, "remove_handle_words_")])):
            self.assertEqual(locations[tag], (start, size))
            game.check_entry(tag, entries, [])
            with self.assertRaisesRegex(ValueError, "entries"):
                game.check_entry(tag, entries[:-1], [])
            owner = game.UNITS[tag]
            for member in game.MEMBERS[owner]:
                self.assertIs(expanded[member], objects[owner])
        with patch.dict(control.C_COMPILE_OPTIONS, {"mc_slow_active": ("/os",)}):
            with self.assertRaisesRegex(ValueError, "compiler flags"):
                game.expand_game_objects(objects)
        with patch.dict(control.C_FRAME_SLOT_PATCHES, {"remove_handle_words": ()}):
            with self.assertRaisesRegex(ValueError, "unpatched"):
                game.placements()

    def test_active_handle_and_null_words_have_distinct_storage(self):
        self.assertEqual(control.GAME_STATE_LAYOUTS["mc_handle_state"], (0xB4D44, 4, 1))
        handle = dict(name="_DATA", cls="DATA", data=bytes(4), initialized=bytes([1]) * 4)
        obj = (b"", [], [], [None] * 4 + [handle], [(4, 0, "_active_handle")])
        self.assertEqual(control.game_state_span("mc_handle_state", obj)[1:3], (0xB4D44, bytes(4)))
        with patch.dict(control.C_SYMBOL_BINDINGS["insert_handle_words"], {"_active_handle": (3, 0x14D45)}):
            with self.assertRaisesRegex(ValueError, "symbols"):
                control.game_state_span("mc_handle_state", obj)
        words = dict(name="_BSS", cls="BSS", data=bytes(4), initialized=bytes(4))
        labels = [(5, 0, "_mc_far_null_word"), (5, 2, "_mc_near_null_word")]
        compiled = (b"", [], [], [None] * 5 + [words], labels)
        self.assertEqual(control.game_bss_size(compiled, "mc_null_bss"), 4)
        for stem, symbol, address in (("mc_reset_near_null", "_mc_near_null_word", 0x23CABE),
                                      ("mc_reset_far_null", "_mc_far_null_word", 0x23CABC)):
            self.assertEqual(control.C_SYMBOL_BINDINGS[stem][symbol], (3, address))
            with self.assertRaisesRegex(ValueError, "BSS target"):
                game.check_bss_imports(stem, {symbol: (3, address ^ 2)})
        words["initialized"] = bytes([1, 0, 0, 0])
        with self.assertRaisesRegex(ValueError, "storage"):
            control.game_bss_size(compiled, "mc_null_bss")

    def test_game_state_is_required_but_receives_no_code_credit(self):
        self.assertCountEqual(game.STATE_UNITS.values(), control.C_DATA_UNITS)
        counted = conventional.expected_scope()["modules"]
        for tag in game.STATE_UNITS:
            self.assertIn(tag, conventional.TRIAL_INPUTS)
            self.assertNotIn(tag, conventional.TRIAL_MODULES)
            self.assertNotIn(tag, counted)
        code_only = {name: b"" for name in game.UNITS.values()}
        with self.assertRaisesRegex(ValueError, "complete set"):
            verify_relocations.generate_sections(None, None, None, None, None, game_objects=code_only)

    def test_multiplayer_delimiters_are_local_data(self):
        labels = [(1, 4, "init_multiplayers_")]
        code = bytearray(324)
        code[:4] = b"\\-/\0"
        code[20] = 0xA1
        fix = Fixup(1, 21, 4, 9, False, (1, 2), (0, 1), 0)
        control.verify_network_delimiters(code, [fix], labels)
        for change in (dict(target=(2, 1)), dict(target=(0, 2)), dict(relative=True),
                       dict(displacement=1), dict(frame=(1, 1)), dict(offset=22)):
            with self.assertRaisesRegex(ValueError, "delimiter"):
                control.verify_network_delimiters(code, [replace(fix, **change)], labels)
        for i in (0, 3, 20, 21):
            bad = code.copy()
            bad[i] ^= 1
            with self.assertRaisesRegex(ValueError, "delimiter"):
                control.verify_network_delimiters(bad, [fix], labels)
        fields = [(21, False, "@segment:_TEXT", 0)]
        game.check_entry("NETINIT", [(4, "init_multiplayers_")], fields)
        for bad in ([], fields * 2, [(21, False, "@segment:_TEXT", 4)], [(0, False, "_bogus", 0), *fields]):
            with self.assertRaisesRegex(ValueError, "delimiter"):
                game.check_entry("NETINIT", [(4, "init_multiplayers_")], bad)
        with self.assertRaisesRegex(ValueError, "entries"):
            game.check_entry("NETINIT", [(0, "init_multiplayers_")], fields)
        row = conventional.expected_scope()["modules"]["NETINIT"]
        self.assertEqual((row["bytes"], row["data_bytes"], row["sites"]), (320, 4, 22))

    def test_packet_reservations_share_object_three_with_game_state(self):
        labels = [
            (5, 0, "_incnt"), (5, 64, "_bakpacketlen"), (5, 8256, "_bakpacketptr"),
            (5, 16448, "_bakpacketbuf"), (5, 32832, "_errorresendnum"), (5, 32848, "_lastpacket"),
            (5, 33424, "_errorgotnum"), (5, 33440, "_errorfixnum"), (5, 33456, "_outcntplc"),
            (5, 33520, "_outcntend"), (5, 33584, "_regs"), (5, 33612, "_gcom"),
            (5, 33616, "_lastpacketleng"), (5, 33618, "_lastpacketfrom"),
        ]
        part = dict(name="_BSS", cls="BSS", data=bytes(33620), initialized=bytes(33620))

        def extent(publics=labels):
            return control.game_bss_size((b"", [], [], [None] * 5 + [part], publics), "packet_bss")

        self.assertEqual(extent(), 33620)
        with self.assertRaisesRegex(ValueError, "symbols"):
            extent(labels[:-1])
        with self.assertRaisesRegex(ValueError, "offset"):
            extent(labels[:-1] + [(5, 33617, "_lastpacketfrom")])
        # The CRC table is next to the resend flags in Deer and belongs to GAMEVARS.
        with patch.dict(control.PACKET_BSS, {"_errorresendnum": (0xCEEA1, 16)}):
            with self.assertRaisesRegex(ValueError, "reservation"):
                extent()
        with patch.dict(control.PACKET_BSS, {"_crctable": (0xCEEB0, 1024)}):
            with self.assertRaisesRegex(ValueError, "names"):
                extent()

    def test_packet_calls_and_original_targets(self):
        game.check_packet_imports()
        modules = conventional.expected_scope()["modules"]
        self.assertEqual(sum(modules[tag]["bytes"] for tag in
                             ("NETINIT", "LOGOFF", "SENDPKT", "DOPKTS", "MULTIFN")), 1394)
        for name in (*control.MMULTI_UNITS, *control.MMULTI_STATE):
            self.assertEqual(control.C_COMPILE_INCLUDE_FILES[name], control.MMULTI_HEADERS)
        for stem, name, wrong in (
                ("init_multiplayers", "__argv", (3, 0xABC4)),
                ("init_multiplayers", "atol_", (1, 0x501E2)),
                ("do_send_packets", "int386_", (1, 0x512AB)),
                ("send_packet", "_bakpacketlen", (3, 0xC8EA0)),
                ("get_packet", "_lastpacketfrom", (3, 0xCF65A))):
            with patch.dict(control.C_SYMBOL_BINDINGS[stem], {name: wrong}):
                with self.assertRaisesRegex(ValueError, "target"):
                    game.check_packet_imports()
        with patch.dict(control.C_SYMBOL_BINDINGS["send_packet"], {"do_send_packets_": (1, 0x201DD)}):
            with self.assertRaisesRegex(ValueError, "CODE target"):
                game.check_code_imports(game.placements())

    def test_cd_calls_and_real_mode_storage(self):
        positions = game.placements()
        tags = ("CDINT", "CDALLOC", "CDFREE", "CDDETECT", "CDDRIVE", "CDENUM", "CDFIND", "CDCHECK")
        self.assertEqual(tuple(game.UNITS[tag] for tag in tags), control.CD_UNITS[1:])
        self.assertEqual(sum(positions[tag][1] for tag in tags), 972)
        for stem in (*control.CD_UNITS[1:], "cd_text", "cd_defaults", "game_bss"):
            self.assertIn(("cdrom.h", "CDROM.H"), control.C_COMPILE_INCLUDE_FILES[stem])
            self.assertIn(("dpmireg.h", "DPMIREG.H"), control.C_COMPILE_INCLUDE_FILES[stem])
        self.assertEqual(control.GAME_BSS["_cd_drives"], (0x21EA48, 26))
        self.assertEqual(control.GAME_BSS["_cd_request"], (0x21EA64, 50))
        for i, suffix in enumerate(("offset", "selector", "segment")):
            self.assertEqual(control.GAME_BSS["_cd_dos_" + suffix], (0x21EA96 + 2 * i, 2))
        with self.assertRaisesRegex(ValueError, "BSS target"):
            game.check_bss_imports("is_cd_drive", {"_cd_dos_segment": (3, 0x21EA98)})
        base = control.OBJECTS[0].base
        # At the original addresses every fill goes through MemCheck.
        fill = next(start for name, start, _, _ in control.CODE if name == "mc_fill")
        for stem in ("cd_real_interrupt", "cd_free_dos", "detect_cdrom", "is_cd_drive",
                     "enumerate_cd_drives"):
            self.assertEqual(control.C_SYMBOL_BINDINGS[stem]["memset_"], (1, fill - base))
        self.assertEqual(game.PROVIDERS[r"crt\set386.obj"], ("memset_",))
        caller = control.C_SYMBOL_BINDINGS["check_game_cd"]
        self.assertEqual(caller["flushall_"], (1, 0x61EAD - base))
        self.assertEqual(caller["printf_"], (1, 0x5AC04 - base))
        self.assertEqual(caller["find_cd_file_"], (1, positions["CDFIND"][0] - base))
        with patch.dict(caller, {"find_cd_file_": caller["detect_cdrom_"]}), self.assertRaisesRegex(
                ValueError, "Wrong CODE target"):
            game.check_code_imports(positions)

    def test_cd_messages_and_availability_have_separate_owners(self):
        labels = [(4, pos, symbol) for pos, symbol in zip(
            (0, 16, 32, 88, 124, 148), game.PROVIDERS[r"game\cdtext.obj"])]
        part = dict(name="_DATA", cls="DATA", data=bytes(152), initialized=b"\1" * 152)
        compiled = b"", (), (), [None] * 4 + [part], labels
        self.assertEqual(control.game_state_span("cd_text", compiled)[:2], ("cd_text", 0xA52A0))
        self.assertEqual(control.GAME_STATE_LAYOUTS["cd_defaults"], (0xAABB8, 4, 1))
        for stem in ("detect_cdrom", "enumerate_cd_drives"):
            self.assertEqual(control.C_SYMBOL_BINDINGS[stem]["_cd_available"], (3, 0xABB8))
        labels[1] = (4, 12, "_cd_prompt1")
        with self.assertRaisesRegex(ValueError, "symbols or references"):
            control.game_state_span("cd_text", compiled)

    def test_scanner_uses_shared_types_and_real_providers(self):
        for unit in ("is_alt_token", "is_special", "get_label", "keyword",
                     "translate_word", "translate_number", "script_parser", "script_keywords", "game_bss"):
            self.assertIn(("lexer.h", "LEXER.H"), control.C_COMPILE_INCLUDE_FILES[unit])
        self.assertNotIn("script_parser", control.C_CODE_PATCHES)
        parser = control.C_SYMBOL_BINDINGS["script_parser"]
        for unit in ("translate_word", "translate_number"):
            for key, target in control.C_SYMBOL_BINDINGS[unit].items():
                if key in parser:
                    self.assertEqual(parser[key], target, (unit, key))
        self.assertEqual(game.ALIASES["_character_class"], "__IsTable")
        self.assertEqual(game.ALIASES["compare_text_"], "strcmp_")
        game.check_scanner_imports()
        for stem, label in (("action_name", "_action_names"), ("action_lookup", "_action_names"),
                            ("action_lookup", "stricmp_"), ("analog_lookup", "stricmp_"),
                            ("setup_mouse", "analog_lookup_"), ("read_keys", "action_lookup_"),
                            ("keyword", "_con_keywords"), ("keyword", "compare_text_"),
                            ("is_alt_token", "_character_class"), ("script_parser", "translate_word_"),
                            ("script_parser", "translate_number_"), ("script_parser", "get_label_")):
            bindings = control.C_SYMBOL_BINDINGS[stem]
            obj, offset = bindings[label]
            with patch.dict(bindings, {label: (obj, offset + 1)}):
                with self.assertRaisesRegex(ValueError, "scanner target"):
                    game.check_scanner_imports()

    def test_action_bindings_and_exact_code_boundaries(self):
        for tag, address, size in (("ACTLOOK", 0x10328, 60), ("ACTNAME", 0x10364, 25),
                                   ("ANALOG", 0x10380, 102)):
            self.assertEqual(game.placements()[tag], (address, size))
            self.assertNotIn(game.UNITS[tag], control.C_PADDING_SYMBOLS)
        for unit, address, filler in (("action_name", 0x1037D, b"\x8d\x40\x00"),
                                      ("analog_lookup", 0x103E6, b"\x8b\xc0")):
            row = control.ALIGNMENTS[unit + "_padding"]
            self.assertEqual((row.address, row.payload), (address, filler))
        for unit in ("action_names", "action_lookup", "action_name", "analog_lookup", "setup_game_buttons",
                     "read_keys", "setup_mouse", "setup_gamepad", "setup_joystick"):
            self.assertIn(("actions.h", "ACTIONS.H"), control.C_COMPILE_INCLUDE_FILES[unit])
        self.assertEqual(game.STATE_UNITS["ACTNAMES"], "action_names")
        self.assertEqual(game.STATE_UNITS["CFGTEXT"], "config_text")
        self.assertEqual(game.PROVIDERS[r"crt\stricmp.obj"], ("stricmp_",))
        self.assertEqual(game.PROVIDERS[r"game\actnames.obj"], ("_action_names",))

    def test_config_globals_use_the_same_setup_and_player_records(self):
        self.assertEqual(game.placements()["CFGDEFS"], (0x103E8, 145))
        self.assertEqual(control.GAME_BSS["_setup"], (0xC0050, 27 * 4))
        setup_fields = set()
        sites = {name: refs for name, _, _, refs in control.CODE}
        for unit in ("config_defaults", "read_setup", "write_setup", "read_keys",
                     "startup", "game_exit", "load_sound", *control.AUDIO_CONTROL):
            bindings = control.C_SYMBOL_BINDINGS[unit]
            self.assertEqual(bindings["_setup"], (3, 0xC0050))
            self.assertIn(("cfgvars.h", "CFGVARS.H"), control.C_COMPILE_INCLUDE_FILES[unit])
            setup_fields.update(off for _, _, obj, off in sites[unit].values()
                                if obj == 3 and 0xC0050 <= off < 0xC00BC)
            if unit in ("config_defaults", "read_setup", "write_setup"):
                self.assertEqual(bindings["_players"], (3, 0x8BE10))
                self.assertIn((7, 16, 3, 0x8BE10 + 0x55A), sites[unit].values())
        self.assertEqual(setup_fields, set(range(0xC0050, 0xC00BC, 4)))

    def test_audio_driver_entries_and_memory_hooks(self):
        placements = game.placements()
        for tag, start, size, label in (
                ("SNDSTART", 0x2B450, 285, "sound_startup_"),
                ("SNDSTOP", 0x2B570, 44, "sound_shutdown_"),
                ("MUSSTART", 0x2B59C, 163, "music_startup_"),
                ("MUSSTOP", 0x2B640, 63, "music_shutdown_"),
                ("SNDALLOC", 0x2B680, 32, "USRHOOKS_GetMem_"),
                ("SNDFREE", 0x2B6A0, 14, "USRHOOKS_FreeMem_")):
            self.assertEqual(placements[tag], (start, size))
            game.check_entry(tag, [(0, label)], [])
            with self.assertRaisesRegex(ValueError, "entries"):
                game.check_entry(tag, [(0, label.upper())], [])

    def test_timer_callback_and_task_handles(self):
        from link_libraries import members
        import mact_layout

        for tag, address, length, sites in (
                ("COUNTER", 0x11880, 18, 2), ("TMSTART", 0x11894, 46, 2),
                ("TMSTOP", 0x118C4, 42, 2)):
            self.assertEqual(game.placements()[tag], (address, length))
            self.assertEqual(control.C_COMPILE_INCLUDE_FILES[game.UNITS[tag]], control.TIMER_HEADERS)
            self.assertEqual(len(next(refs for name, _, _, refs in control.CODE
                                      if name == game.UNITS[tag])), sites)
        self.assertEqual(control.C_SYMBOL_BINDINGS["next_counter"]["_totalclock"], (3, 0x216F7C))
        self.assertEqual(control.C_SYMBOL_BINDINGS["start_game_timer"]["next_counter_"], (1, 0x1880))

        row = mact_layout.layout_rows()["TASK_MAN"]
        task = dict(members(mact_layout.ARCHIVE.read_bytes()))[row["member"]]
        objects = {"TASK_MAN": task, "CFGSTATE": object()}
        read_section = game.link.read_section

        def section(blob, index):
            if blob is objects["CFGSTATE"]:
                self.assertEqual(index, 4)
                return b"", [], [(0x1F4, "_timer_handle")], []
            return read_section(blob, index)

        with patch.object(game.link, "read_section", section):
            game.check_timer_imports(objects)
            for stem, key, bad in (("start_game_timer", "TS_ScheduleTask_", (1, 0x4E850)),
                                   ("stop_game_timer", "_timer_handle", (3, 0x9698))):
                with patch.dict(control.C_SYMBOL_BINDINGS[stem], {key: bad}):
                    with self.assertRaisesRegex(ValueError, "Wrong timer target"):
                        game.check_timer_imports(objects)

    def test_audio_imports_resolve_in_both_directions(self):
        from link_libraries import members
        import mact_layout

        audio = conventional.audio_layout_rows(partial=True)
        drivers = dict(members((conventional.INPUTS / "rides-again/AUDIO_WF.LIB").read_bytes()))
        objects = {tag: drivers[audio[tag]["member"]] for tag in ("MUSIC", "FX_MAN")}
        row = mact_layout.layout_rows()["UTIL_LIB"]
        objects["UTIL_LIB"] = dict(members(mact_layout.ARCHIVE.read_bytes()))[row["member"]]
        objects["CFGSTATE"] = object()
        read_section = game.link.read_section

        def section(blob, index):
            if blob is objects["CFGSTATE"]:
                self.assertEqual(index, 4)
                return b"", [], [(0x8C, "_serial_game")], []
            return read_section(blob, index)

        with patch.object(game.link, "read_section", section):
            game.check_audio_imports(objects, audio)
            for unit, symbol in (("sound_startup", "FX_SetupSoundBlaster_"),
                                 ("music_startup", "_serial_game"),
                                 ("music_shutdown", "_MUSIC_ErrorCode"),
                                 ("sound_shutdown", "Error_"),
                                 ("audio_get_memory", "SafeMalloc_"),
                                 ("audio_free_memory", "SafeFree_")):
                imports = control.C_SYMBOL_BINDINGS[unit]
                obj, off = imports[symbol]
                with patch.dict(imports, {symbol: (obj, off + 1)}), self.assertRaisesRegex(
                        ValueError, "Wrong audio target"):
                    game.check_audio_imports(objects, audio)
            for tag in ("MULTIVOC", "MIDI", "GUSMIDI"):
                bindings = audio[tag]["bindings"]
                with patch.dict(bindings, {"USRHOOKS_FreeMem_": bindings["USRHOOKS_GetMem_"]}):
                    with self.assertRaisesRegex(ValueError, "Wrong audio hook"):
                        game.check_audio_imports(objects, audio)

    def test_memcheck_runtime_targets_resolve_to_the_right_clib_public(self):
        from link_libraries import members

        library = conventional.INPUTS / "watcom/LIB386/DOS/CLIB3R.LIB"
        archive = dict(members(library.read_bytes()))
        objects = {member.upper(): archive[member] for member, _ in game.MC_RUNTIME.values()}
        game.check_memcheck_imports(objects)
        for unit, label in (("mc_log_open", "mc_open_stream_"),
                            ("mc_make_tree_filename", "_mc_format_text"),
                            ("mc_write_guard", "mc_write_bytes_"),
                            ("mc_test_guard", "mc_compare_far_"),
                            ("mc_test_guard", "_mc_guard_pattern"),
                            ("mc_read_options_block", "mc_io_read_")):
            bindings = control.C_SYMBOL_BINDINGS[unit]
            obj, off = bindings[label]
            with self.subTest(unit=unit, label=label), patch.dict(bindings, {label: (obj, off + 1)}):
                with self.assertRaisesRegex(ValueError, "Wrong MemCheck target"):
                    game.check_memcheck_imports(objects)
        with patch.dict(game.ALIASES, {"mc_open_stream_": "open_"}):
            with self.assertRaisesRegex(ValueError, "MemCheck provider"):
                game.check_memcheck_imports(objects)

    def test_guard_constants_are_data_even_in_a_code_segment(self):
        payload = struct.pack("<4I", *([0xAEAFDFEA] * 4))
        part = dict(name="MCPAT", cls="CODE", data=payload, initialized=b"\1" * 16)
        parts = [None, *[dict(data=b"") for _ in range(4)], part]
        compiled = payload, [], [None], parts, [(5, 0, "_mc_guard_pattern")]
        self.assertEqual(control.guard_pattern_span(compiled),
                         ("mc_guard_pattern", 0x629B5, payload, {}))
        self.assertNotIn("mc_guard_pattern", {row[0] for row in control.CODE})
        for change in (dict(initialized=b"\1" * 15 + b"\0"), dict(name="_TEXT"),
                       dict(cls="DATA"), dict(data=bytes(16))):
            with patch.dict(part, change), self.assertRaisesRegex(ValueError, "guard pattern"):
                control.guard_pattern_span(compiled)

    def test_memcheck_logging_and_context_storage(self):
        for unit, size, labels in (
                ("mc_context_bss", 80, [(5, 0, "_mc_context_buffer")]),
                ("mc_log_bss", 5, [(5, 0, "_mc_log_stream"), (5, 4, "_mc_log_initialized")])):
            data = dict(name="_BSS", cls="BSS", data=bytes(size), initialized=bytes(size))
            obj = b"", [], [], [None] * 5 + [data], labels
            self.assertEqual(control.game_bss_size(obj, unit), size)
            labels[-1] = (5, labels[-1][1] + 1, labels[-1][2])
            with self.assertRaisesRegex(ValueError, "offset"):
                control.game_bss_size(obj, unit)
        for stem, symbol in (("mc_context", "_mc_context_buffer"),
                             ("mc_record_text", "_mc_context_buffer"),
                             ("mc_log_open", "_mc_log_stream"), ("mc_log_close", "_mc_log_stream")):
            bindings = control.C_SYMBOL_BINDINGS[stem]
            game.check_bss_imports(stem, bindings)
            with self.assertRaisesRegex(ValueError, "BSS target"):
                game.check_bss_imports(stem, {symbol: (3, bindings[symbol][1] + 1)})

    def test_memcheck_configuration_names_and_log_defaults(self):
        for unit, key, address, literal, target in (
                ("mc_environment", "_mc_environment", 0xB4850, b"MEMCHECK\0", 0x8C94),
                ("mc_log_default", "_mc_log_filename", 0xB4CE0, b"MEMCHECK.LOG\0", 0x8D04)):
            fields = [Fixup(4, 0, 4, 9, False, (1, 2), (0, 2), 0)]
            parts = [None, dict(name="_TEXT")]
            for name, text in (("CONST", literal), ("CONST2", b""), ("_DATA", bytes(4))):
                parts.append(dict(name=name, cls="DATA", data=text, initialized=b"\1" * len(text)))
            compiled = b"", fields, [None], parts, [(4, 0, key)]
            strings, slot = control.string_table_spans(unit, compiled)
            self.assertEqual(strings[1:3], (0xA0000 + target, literal))
            self.assertEqual(slot[1:], (address, struct.pack("<I", target), {address: (7, 0, 3, target)}))
            fields[0] = replace(fields[0], target=(0, 3))
            with self.assertRaisesRegex(ValueError, "relocation"):
                control.string_table_spans(unit, compiled)

    def test_memcheck_tree_entries_and_providers(self):
        for tag, symbol in (("MCCALL", "_handle_noop"), ("MCGUARD", "MC_USES_GUARDS"),
                            ("MCFREEOP", "MC_IS_FREE_OPERATION"), ("MCTERR", "MC_TREE_ERROR_TEXT")):
            game.check_entry(tag, [(0, symbol)], [])
            with self.assertRaisesRegex(ValueError, "entries"):
                game.check_entry(tag, [(0, game.UNITS[tag] + "_")], [])
        self.assertEqual(game.PROVIDERS[r"game\mctmsg.obj"], ("_mc_tree_error_strings",))
        self.assertEqual(game.PROVIDERS[r"game\mccall.obj"], ("_handle_noop",))
        self.assertEqual(game.placements()["MCCALL"], (0x86B09, 1))
        self.assertEqual(game.placements()["MCDISK"], (0x75EF4, 26))
        self.assertEqual(control.C_SYMBOL_BINDINGS["mc_tree_disk_rocket"]["mark_handle_store_"],
                         (1, game.placements()["MCMARK"][0] - 0x10000))

    def test_report_record_precedes_phase_and_unaligned_counter(self):
        labels = [(5, 0, "_mc_report_record"), (5, 22, "_mc_report_phase"), (5, 23, "_mc_leak_count")]
        data = dict(name="_BSS", cls="BSS", data=bytes(27), initialized=bytes(27))
        obj = (b"", [], [], [None] * 5 + [data], labels)
        self.assertEqual(control.game_bss_size(obj, "mc_report_bss"), 27)
        for stem in ("mc_report_allocations", "mc_report_one_allocation", "mc_operation_name"):
            game.check_bss_imports(stem, control.C_SYMBOL_BINDINGS[stem])
        for _, offset, name in labels:
            with self.assertRaisesRegex(ValueError, "BSS target"):
                game.check_bss_imports("mc_report_one_allocation", {name: (3, 0x23EF19 + offset)})
        labels[-1] = (5, 24, "_mc_leak_count")
        with self.assertRaises(ValueError):
            control.game_bss_size(obj, "mc_report_bss")

    def test_packed_memcheck_tables_keep_every_ordered_pointer(self):
        for unit, symbol, array, end, offsets in (
            ("mc_tree_messages", "_mc_tree_error_strings", 0xAD400, 0x82AA, (
                0x8178, 0x8181, 0x819C, 0x81BF, 0x81D9, 0x81FF,
                0x822A, 0x8255, 0x826E, 0x8281, 0x829A)),
            ("mc_error_names", "_mc_error_names", 0xB4CE4, 0x8ED2, (
                0x8D44, 0x8D4D, 0x8D61, 0x8D73, 0x8D87, 0x8D9A, 0x8DA9, 0x8DBD, 0x8DD4, 0x8DEC,
                0x8E00, 0x8E16, 0x8E27, 0x8E3E, 0x8E4D, 0x8E60, 0x8E6F, 0x8E88, 0x8EA5, 0x8EB7)),
        ):
            with self.subTest(unit=unit):
                self.check_packed_table(unit, symbol, array, end, offsets)

    def check_packed_table(self, unit, symbol, array, end, offsets):
        strings = b"".join(b"x" * (b - a - 1) + b"\0"
                           for a, b in zip(offsets, (*offsets[1:], end)))
        fmt = f"<{len(offsets)}I"
        raw = bytearray(struct.pack(fmt, *(x - offsets[0] for x in offsets)))
        fields = [Fixup(4, i * 4, 4, 9, False, (1, 2), (0, 2), 0) for i in range(len(offsets))]

        def section(name, data):
            return dict(name=name, cls="DATA", data=data, initialized=b"\1" * len(data))

        parts = [None, dict(name="_TEXT"), section("CONST", strings), section("CONST2", b""),
                 section("_DATA", raw)]

        def spans(fixes):
            obj = b"", fixes, [None], parts, [(4, 0, symbol)]
            return control.string_table_spans(unit, obj)

        literals, pointers = spans(fields)
        self.assertEqual(literals[1:3], (control.OBJECTS[2].base + offsets[0], strings))
        self.assertEqual(pointers[1:3], (array, struct.pack(fmt, *offsets)))
        self.assertEqual(pointers[3], {array + i * 4: (7, 0, 3, x) for i, x in enumerate(offsets)})
        with self.assertRaisesRegex(ValueError, "relocation"):
            spans(fields[::-1])
        raw[4] = 12  # Both first literals take nine bytes under /os.
        with self.assertRaisesRegex(ValueError, "pointer"):
            spans(fields)

    def test_stack_snapshot_precedes_the_flags_and_uses_runtime_bounds(self):
        self.assertEqual(control.MC_STACK_BSS, {"_mc_saved_stack": (0x22EE6C, 20),
                                                "_mc_stack_flags": (0x22EE80, 4)})
        labels = [(5, 0, "_mc_saved_stack"), (5, 20, "_mc_stack_flags")]
        section = dict(name="_BSS", cls="BSS", data=bytes(24), initialized=bytes(24))
        obj = b"", [], [], [None] * 5 + [section], labels
        self.assertEqual(control.game_bss_size(obj, "mc_stack_bss"), 24)
        labels[1] = (5, 16, "_mc_stack_flags")
        with self.assertRaisesRegex(ValueError, "offset"):
            control.game_bss_size(obj, "mc_stack_bss")
        self.assertEqual(game.ALIASES["_mc_stack_state"], "_mc_stack_flags")
        with self.assertRaisesRegex(ValueError, "BSS target"):
            game.check_bss_imports("mc_clear_stack_failure", {"_mc_stack_state": (3, 0x22EE81)})
        for name, target in (("__STACKLOW", 0xC8D0), ("__STACKTOP", 0xC8D4)):
            self.assertIn(name, game.PROVIDERS[r"crt\crwd386.obj"])
            for stem in ("mc_in_stack", "mc_bootstrap_reset"):
                self.assertEqual(control.C_SYMBOL_BINDINGS[stem][name], (3, target))

    def test_default_operation_and_final_hooks_require_their_own_code_targets(self):
        fix = Fixup(4, 0, 4, 9, False, (1, 2), (2, 1), 0)
        for unit, names, start, symbol, target in (
            ("mc_operation_hooks", ("_mc_begin_callback", "_mc_end_callback"),
             0xAD34C, "mc_exception_noop_", 0x72347),
            ("mc_final_hook", ("_mc_final_callback",),
             0xABE48, "mc_default_final_callback_", 0x52A8E),
        ):
            raw = bytearray(4 * len(names))
            labels = [(4, i * 4, n) for i, n in enumerate(names)]
            parts = [None] * 4 + [dict(name="_DATA", cls="DATA", data=raw,
                                       initialized=b"\1" * len(raw))]
            def read(field=fix, provider=symbol):
                return control.game_state_span(unit, (b"", [field], [None, provider], parts, labels))
            self.assertEqual(read(), (unit, start, struct.pack("<I", target) + raw[4:],
                                      {start: (7, 16, 1, target)}))
            for bad in (replace(fix, width=2), replace(fix, location=1),
                        replace(fix, relative=True), replace(fix, offset=4)):
                with self.assertRaisesRegex(ValueError, "callback relocation"):
                    read(bad)
            with self.assertRaisesRegex(ValueError, "initializers"):
                read(provider="_handle_noop")
            raw[-1] = 1
            with self.assertRaisesRegex(ValueError, "initializers"):
                read()

    def test_allocation_callback_has_one_absolute_code_reference(self):
        fix = Fixup(4, 0, 4, 9, False, (1, 2), (2, 1), 0)
        labels = [(4, 0, "_mc_allocation_callback"), (4, 4, "_mc_search_heap"),
                  (4, 8, "_mc_bad_free_handler")]
        raw = bytearray(struct.pack("<III", 0, 1, 0))
        parts = [None, None, None, None,
                 dict(name="_DATA", cls="DATA", data=raw, initialized=b"\1" * 12)]

        def callback(fixes, symbol="_handle_noop"):
            return control.game_state_span("mc_callbacks", (b"", fixes, [None, symbol], parts, labels))

        self.assertEqual(callback([fix]), ("mc_callbacks", 0xAD42C, struct.pack("<III", 0x76B09, 1, 0),
                                           {0xAD42C: (7, 16, 1, 0x76B09)}))
        for bad in ([], [fix, fix], [replace(fix, target=(0, 1))], [replace(fix, relative=True)],
                    [replace(fix, frame=(1, 1))], [replace(fix, offset=4)], [replace(fix, width=2)]):
            with self.assertRaises(ValueError):
                callback(bad)
        with self.assertRaisesRegex(ValueError, "initializers"):
            callback([fix], "handle_noop_")
        raw[4] = 0
        with self.assertRaisesRegex(ValueError, "initializers"):
            callback([fix])

    def test_action_table_checks_52_distinct_relocated_pointers(self):
        strings, pointers, fields = bytearray(), bytearray(), []
        for i in range(52):
            fields.append(Fixup(4, i * 4, 4, 9, False, (1, 2), (0, 2), 0))
            pointers.extend(struct.pack("<I", len(strings)))
            name = ("First_Action" if not i else f"Action_{i:02d}").encode("ascii")
            strings.extend(name + bytes(4 - len(name) % 4))

        def section(name, data):
            return dict(name=name, cls="DATA", data=data, initialized=b"\1" * len(data))

        parts = [None, dict(name="_TEXT"), section("CONST", strings), section("CONST2", b""),
                 section("_DATA", pointers)]

        def spans(public="_action_names", fixes=fields):
            return control.string_table_spans("action_names", (b"", fixes, [None], parts, [(4, 0, public)]))

        pool, table = spans()
        self.assertEqual(pool, ("action_strings", 0xA0004, bytes(strings), {}))
        self.assertEqual(table[:2], ("action_pointers", 0xA93D0))
        expected = [4] + list(range(20, 632, 12))
        self.assertEqual(table[2], struct.pack("<52I", *expected))
        self.assertEqual(table[3], {0xA93D0 + i * 4: (7, 0, 3, off) for i, off in enumerate(expected)})
        with self.assertRaisesRegex(ValueError, "symbols"):
            spans("_con_keywords")
        with self.assertRaisesRegex(ValueError, "relocation"):
            spans(fixes=fields[:-1] + fields[:1])
        with self.assertRaisesRegex(ValueError, "relocation"):
            spans(fixes=fields[::-1])
        with self.assertRaisesRegex(ValueError, "relocation"):
            spans(fixes=fields[:-1] + [replace(fields[-1], target=(0, 3))])
        pointers[-4:] = pointers[-8:-4]
        with self.assertRaisesRegex(ValueError, "pointer"):
            spans()

    def test_default_bindings_share_aligned_keys_across_three_arrays(self):
        names = ([f"Action_{i:02}" for i in range(59)] + [""] +
                 [f"Key_{i:02}" for i in range(45)] + [str(i) for i in range(18)] + ["C"])
        strings = bytearray()
        starts = []
        for name in names:
            strings.extend(bytes(-len(strings) % 4))
            starts.append(len(strings))
            strings.extend(name.encode("ascii") + b"\0")
        self.assertEqual(len(strings), 1146)
        actions = starts[:59]
        keys = actions.copy()
        keys[44], keys[45] = keys[45], keys[44]
        controls = starts[59:] + [starts[59]] * 53
        entries = actions.copy()
        for i, action in enumerate(keys):
            entries.extend((action, controls[2 * i], controls[2 * i + 1]))
        entries.extend([actions[10], actions[4], actions[0], starts[59], actions[11]] + [starts[59]] * 9)
        pointers = bytearray(struct.pack("<250I", *entries))
        labels = [(4, 0, "_default_actions"), (4, 236, "_default_keys"), (4, 944, "_default_buttons")]
        fixes = [Fixup(4, i, 4, 9, False, (1, 2), (0, 2), 0) for i in range(0, 1000, 4)]

        def section(name, data):
            return dict(name=name, cls="DATA", data=data, initialized=b"\1" * len(data))

        parts = [None, dict(name="_TEXT"), section("CONST", strings), section("CONST2", b""),
                 section("_DATA", pointers)]

        def spans(publics=labels):
            return control.string_table_spans("default_bindings", (b"", fixes, [None], parts, publics))

        text, table = spans()
        self.assertEqual(text[1:3], (0xA3584, strings))
        self.assertEqual(table[1:3], (0xA99F0, struct.pack("<250I", *(0x3584 + x for x in entries))))
        self.assertEqual(table[3], {0xA99F0 + i * 4: (7, 0, 3, 0x3584 + x)
                                    for i, x in enumerate(entries)})
        with self.assertRaisesRegex(ValueError, "symbols"):
            spans(labels[:2])
        struct.pack_into("<I", pointers, 236 + 44 * 12, actions[44])
        with self.assertRaisesRegex(ValueError, "key order"):
            spans()
        struct.pack_into("<I", pointers, 236 + 44 * 12, actions[45])
        struct.pack_into("<I", pointers, 944, entries[236] + 1)
        with self.assertRaisesRegex(ValueError, "pointer"):
            spans()

    def test_keyword_relocations_cover_each_aligned_literal_once(self):
        # Use synthetic literals of two widths to exercise both section boundaries.
        strings = bytearray()
        pointers = bytearray()
        fields = []
        for index in range(150):
            fields.append(Fixup(4, len(pointers), 4, 9, False, (1, 2), (0, 2), 0))
            pointers.extend(struct.pack("<I", len(strings)))
            word = ("keyword" if index < 114 else "w") + f"{index:03d}"
            strings.extend(word.encode("ascii") + bytes(4 - len(word) % 4))

        def section(name, data):
            return dict(name=name, cls="DATA", data=data, initialized=b"\1" * len(data))

        parts = [None, dict(name="_TEXT"), section("CONST", strings), section("CONST2", b""),
                 section("_DATA", pointers)]

        def spans(fixes=fields):
            return control.string_table_spans(
                "script_keywords", (b"", fixes, [None], parts, [(4, 0, "_con_keywords")]))

        literals, table = spans()
        self.assertEqual((literals[1], len(literals[2]), table[1], len(table[2])),
                         (0xa1788, 1656, 0xa9730, 600))
        self.assertEqual(len(table[3]), 150)
        self.assertEqual(table[3][0xa9730], (7, 0, 3, 0x1788))
        self.assertEqual(table[3][0xa9734], (7, 0, 3, 0x1794))
        for changes in (dict(segment=2), dict(offset=4), dict(width=2), dict(location=1),
                        dict(relative=True), dict(frame=(5, None)), dict(target=(0, 4)),
                        dict(displacement=4)):
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "relocation"):
                spans([replace(fields[0], **changes)] + fields[1:])
        with self.assertRaisesRegex(ValueError, "relocation"):
            spans(fields[:-1])
        with patch.dict(parts[2], {"initialized": bytes(len(strings))}):
            with self.assertRaisesRegex(ValueError, "storage"):
                spans()
        strings[11] = 1
        with self.assertRaisesRegex(ValueError, "literal"):
            spans()
        strings[11] = 0
        pointers[4] = 0
        with self.assertRaisesRegex(ValueError, "pointer"):
            spans()

    def test_game_bss_has_the_exact_uninitialized_extent(self):
        size = 465845
        part = dict(name="_BSS", cls="BSS", data=bytes(size), initialized=bytes(size))
        # Watcom collects the reservations in a different order from Deer.
        labels = [
            (5, 0, "_mirror_sectors"), (5, 136, "_mirror_palette"), (5, 392, "_lastsendtime"),
            (5, 456, "_myminlag"), (5, 520, "_syncvalhead"), (5, 584, "_spriteq"), (5, 2632, "_crctable"),
            (5, 3656, "_msy"), (5, 11848, "_msx"), (5, 20040, "_frags"), (5, 20552, "_actor_type"),
            (5, 29768, "_quote_text"), (5, 42056, "_myzbak"), (5, 43080, "_myangbak"),
            (5, 43592, "_myhorizbak"), (5, 44616, "_myxbak"), (5, 45640, "_myybak"),
            (5, 46664, "_move_fifo_end"), (5, 46728, "_token_buffer"), (5, 48776, "_animatesect"),
            (5, 48904, "_owners"), (5, 60904, "_interpolation_saved"), (5, 69096, "_animateptr"),
            (5, 69352, "_animatevel"), (5, 69608, "_animategoal"), (5, 69864, "_interpolation_previous"),
            (5, 78056, "_input_fifo"), (5, 119016, "_interpolation_targets"), (5, 127208, "_sync"),
            (5, 127368, "_hittype"), (5, 418184, "_connectpoint2"), (5, 418216, "_players"),
            (5, 443352, "_water_sprites"), (5, 455640, "_avgbits"), (5, 455644, "_other_min_lag"),
            (5, 455648, "_current_menu"), (5, 455652, "_feedback_flags"), (5, 455656, "_syncvaltail"),
            (5, 455660, "_mymaxlag"), (5, 455664, "_ototalclock"), (5, 455668, "_avgsvel"),
            (5, 455672, "_avgavel"), (5, 455676, "_feedback_mode"), (5, 455680, "_avghorz"),
            (5, 455684, "_syncvaltottail"), (5, 455688, "_lockclock"), (5, 455692, "_g_t"),
            (5, 455696, "_g_sp"), (5, 455700, "_max_armour_amount"), (5, 455704, "_avgfvel"),
            (5, 455708, "_tempwallptr"), (5, 455712, "_gravity"), (5, 455716, "_mouse_yaw"),
            (5, 455720, "_user_quote"), (5, 455724, "_saved_0"), (5, 455728, "_saved_8"),
            (5, 455732, "_saved_30"), (5, 455736, "_saved_33"), (5, 455740, "_saved_23"),
            (5, 455744, "_setup"), (5, 455852, "_debug"), (5, 455904, "_myzvel"),
            (5, 455908, "_myyvel"), (5, 455912, "_myxvel"), (5, 455916, "_myz"),
            (5, 455920, "_myy"), (5, 455924, "_myx"), (5, 455928, "_move_fifo_send_plc"),
            (5, 455932, "_fake_move_fifo_plc"), (5, 455936, "_omyz"), (5, 455940, "_omyx"),
            (5, 455944, "_omyy"), (5, 455948, "_move_fifo_plc"), (5, 455952, "_labels"),
            (5, 455956, "_sound_flags"), (5, 456456, "_sounds"), (5, 462956, "_label_count"),
            (5, 462960, "_text_cursor"), (5, 462964, "_svel"), (5, 462968, "_vel"),
            (5, 462972, "_horiz"), (5, 462976, "_animatecnt"), (5, 462980, "_angvel"),
            (5, 462984, "_cd_request"), (5, 463034, "_cd_drives"), (5, 463060, "_loc"),
            (5, 463070, "_last_zero"), (5, 463072, "_last_fifty"), (5, 463074, "_mirror_count"),
            (5, 463076, "_camsprite"), (5, 463078, "_g_i"), (5, 463080, "_g_p"),
            (5, 463082, "_buttonstat"), (5, 463084, "_ufospawn"), (5, 463086, "_ufocnt"),
            (5, 463088, "_numcyclers"), (5, 463090, "_numanimwalls"), (5, 463092, "_view_player"),
            (5, 463094, "_hulkspawn"), (5, 463096, "_spriteqloc"), (5, 463098, "_user_quote_time"),
            (5, 463100, "_cd_dos_offset"), (5, 463102, "_cd_dos_segment"), (5, 463104, "_cd_dos_selector"),
            (5, 463106, "_myhoriz"), (5, 463108, "_omyhoriz"), (5, 463110, "_myhorizoff"),
            (5, 463112, "_mycursectnum"), (5, 463114, "_myjumpingcounter"), (5, 463116, "_myang"),
            (5, 463118, "_omyang"), (5, 463120, "_omyhorizoff"), (5, 463122, "_line_number"),
            (5, 463124, "_connecthead"), (5, 463126, "_numplayers"), (5, 463128, "_myconnectindex"),
            (5, 463132, "_ud"), (5, 465835, "_syncstat"), (5, 465836, "_ready2send"),
            (5, 465837, "_load_from_group_only"), (5, 465838, "_redraw_page"),
            (5, 465839, "_redraw_status"), (5, 465840, "_earthquaketime"), (5, 465841, "_myreturntocenter"),
            (5, 465842, "_myhardlanding"), (5, 465843, "_myjumpingtoggle"), (5, 465844, "_myonground"),
        ]

        def extent(publics=labels, storage=part, code=b"", fixes=()):
            compiled = code, fixes, (), [None] * 5 + [storage], publics
            return control.game_bss_size(compiled)

        self.assertEqual(extent(), size)
        self.assertEqual(extent(list(reversed(labels))), size)
        # Two bytes of padding align the settings after the final short.
        for wrong in (463130, 463134):
            with self.assertRaisesRegex(ValueError, "game_bss offset for _ud"):
                extent([(s, wrong if name == "_ud" else pos, name) for s, pos, name in labels])
        for change in (dict(cls="DATA"), dict(name="_DATA"), dict(data=bytes(size - 1)),
                       dict(initialized=bytes(size - 1)), dict(initialized=bytes(size - 1) + b"\1")):
            with self.subTest(change=list(change)), self.assertRaisesRegex(ValueError, "storage"):
                extent(storage={**part, **change})
        for bad in (labels[:-1], labels + labels[:1], [(5, 0, "_unknown")] + labels[1:],
                    [(4, *labels[0][1:])] + labels[1:], labels[:-1] + [(5, size - 2, "_myonground")]):
            with self.assertRaisesRegex(ValueError, "game_bss"):
                extent(bad)
        for args in (dict(code=b"X"), dict(fixes=[0])):
            with self.assertRaisesRegex(ValueError, "extent"):
                extent(**args)

        for offset in (0, 0x68FD0, control.OBJECTS[2].size - 4):
            with patch.dict(control.GAME_BSS, {"_players": (offset, 16 * 1571)}):
                with self.assertRaisesRegex(ValueError, "reservation"):
                    extent()

    def test_actor_view_and_debug_storage(self):
        for tag, address, size, sites in (
                ("DRAWBACK", 0x15774, 133, 9), ("INCANG", 0x19FF0, 83, 0),
                ("ALTERANG", 0x1D1E4, 600, 25), ("STORSLOT", 0x51028, 19, 1)):
            unit = game.UNITS[tag]
            self.assertEqual(game.placements()[tag], (address, size))
            fields, = (f for n, _, _, f in control.CODE if n == unit)
            self.assertEqual(len(fields), sites)
            self.assertNotIn(unit, control.C_PADDING_SYMBOLS)
            if size in (19, 83):
                gap = control.ALIGNMENTS[unit + "_padding"]
                self.assertEqual((gap.address, gap.payload), (address + size, b"\x90"))

        for unit, key, offset, size in (
                ("alter_angle", "_g_t", 0xC3360, 4), ("alter_angle", "_g_sp", 0xC3364, 4),
                ("alter_angle", "_g_i", 0xC3374, 2), ("alter_angle", "_g_p", 0xC3376, 2),
                ("draw_background", "_ud", 0xBF570, 0xA8F),
                ("draw_background", "_ready2send", 0xC0049, 1),
                ("store_slot", "_debug", 0x218060, 52),
                ("draw_player_debug", "_debug", 0x218060, 52)):
            self.assertEqual(control.GAME_BSS[key], (offset, size))
            self.assertEqual(control.C_SYMBOL_BINDINGS[unit][key], (3, offset))
        for unit in ("game_bss", "store_slot", "draw_player_debug"):
            self.assertIn(("dbgvar.h", "DBGVAR.H"), control.C_COMPILE_INCLUDE_FILES[unit])
        self.assertIn(("userdefs.h", "USERDEFS.H"), control.C_COMPILE_INCLUDE_FILES["draw_background"])
        self.assertEqual(control.C_SYMBOL_BINDINGS["alter_angle"]["_WindDir"], (3, 0x93BC))

    def test_hunt_initializers_use_mirror_storage_and_speech_clocks(self):
        self.assertEqual(game.placements()["MIRRINIT"], (0x59C20, 159))
        self.assertEqual(game.placements()["FEEDINIT"], (0x59F80, 57))
        self.assertEqual(game.ALIASES["make_palette_lookup_"], "makepalookup_")
        self.assertIn("makepalookup_", game.PROVIDERS["engine.obj"])
        for unit, symbol, offset, size in (
                ("initialize_hunt_mirrors", "_mirror_palette", 0x21E350, 256),
                ("initialize_hunt_mirrors", "_mirror_sectors", 0x21E990, 68 * 2),
                ("initialize_hunt_mirrors", "_mirror_count", 0x21EA18, 2),
                ("initialize_hunt_feedback", "_feedback_flags", 0x21EA20, 4),
                ("initialize_hunt_feedback", "_feedback_mode", 0x21EA24, 4)):
            self.assertEqual(control.GAME_BSS[symbol], (offset, size))
            self.assertEqual(control.C_SYMBOL_BINDINGS[unit][symbol], (3, offset))
        clocks = ("_idle_speech_clock", "_event_speech_clock", "_last_speech_clock")
        for i, symbol in enumerate(clocks):
            self.assertIn(symbol, game.PROVIDERS[r"game\huntdata.obj"])
            self.assertEqual(control.C_SYMBOL_BINDINGS["initialize_hunt_feedback"][symbol],
                             (3, 0xABA8 + 4 * i))
        with self.assertRaisesRegex(ValueError, "BSS target"):
            game.check_bss_imports("initialize_hunt_mirrors", {"_mirror_sectors": (3, 0x21EA18)})

    def test_player_quotes_use_shared_records_and_distinct_storage(self):
        self.assertEqual(game.placements()["QUOTES"], (0x14D48, 287))
        self.assertEqual(game.placements()["SETQUOTE"], (0x14E68, 106))
        table, size = control.GAME_BSS["_quote_text"]
        self.assertEqual((table, size), (0x92040, 192 * 64))
        self.assertEqual(sum(control.GAME_BSS["_players"]), table)
        bindings = control.C_SYMBOL_BINDINGS
        self.assertEqual(bindings["script_parser"]["_fta_quotes"], (3, table))
        self.assertEqual(bindings["playback"]["_rec_sync"], (3, table + size))
        self.assertEqual(control.GAME_BSS["_user_quote"], (0xBD9B0, 4))
        self.assertEqual(control.GAME_BSS["_user_quote_time"], (0xBF564, 2))
        for name in ("draw_quotes", "set_player_quote"):
            for key in ("_ud", "_redraw_page", "_redraw_status"):
                self.assertEqual(bindings[name][key], (3, control.GAME_BSS[key][0]))
            self.assertEqual(control.C_COMPILE_INCLUDE_FILES[name],
                             control.USER_HEADER + control.PLAYER_HEADERS)
        self.assertEqual(bindings["draw_quotes"]["draw_text_"], (1, 0x18F0))

    def test_game_bss_names_are_consistent_outside_the_native_link(self):
        for stem, symbols in control.C_SYMBOL_BINDINGS.items():
            if stem not in game.CODE_STEMS:
                game.check_bss_imports(stem, symbols)
        with self.assertRaisesRegex(ValueError, "BSS target"):
            game.check_bss_imports("render_hunt_mirrors", {"_lockclock": (3, 0x216F64)})

    def test_game_bss_references_target_the_original_reservations(self):
        used = set()
        for stem in game.CODE_STEMS:
            symbols = control.C_SYMBOL_BINDINGS[stem]
            game.check_bss_imports(stem, symbols)
            used.update(control.GAME_BSS.keys() & symbols.keys())
        self.assertEqual(used, control.GAME_BSS.keys())
        for bad in ((1, 0x8BE10), (3, 0x8BE11), (3, 0x8C0F4)):
            with self.assertRaisesRegex(ValueError, "BSS target"):
                game.check_bss_imports("clear_frags", {"_players": bad})

    def test_linked_providers_match_only_consumed_symbols(self):
        used = {game.ALIASES.get(key, key) for name in game.CODE_STEMS
                for key in control.C_SYMBOL_BINDINGS[name]}
        # Three default callbacks are initialized from code addresses.
        used.update(("_handle_noop", "mc_default_final_callback_", "mc_exception_noop_"))
        # The Apogee drivers import the two game memory hooks.
        used.update(("USRHOOKS_GetMem_", "USRHOOKS_FreeMem_"))
        self.assertEqual({key for group in game.PROVIDERS.values() for key in group}, used)

    def test_packet_storage_is_shared_between_polling_and_playback(self):
        for name in ("get_player_input", "process_player_input", "clear_fifo", "do_move_things",
                     "predict_movement", "get_packets", "game_input_timer", "script_execute",
                     "playback"):
            with self.subTest(name=name):
                self.assertIn(("packet.h", "PACKET.H"), control.C_COMPILE_INCLUDE_FILES[name])
        for key, offset, size in (("_loc", 0xBF530, 10), ("_sync", 0xB8BF0, 16 * 10),
                                  ("_input_fifo", 0x9BEB0, 256 * 16 * 10)):
            self.assertEqual(control.GAME_BSS[key], (offset, size))
            self.assertEqual(control.C_SYMBOL_BINDINGS["clear_fifo"][key], (3, offset))
        self.assertEqual(control.GAME_BSS["_lastsendtime"], (0xCF500, 16 * 4))
        self.assertEqual(control.C_SYMBOL_BINDINGS["set_packet_timeout"]["_lastsendtime"],
                         (3, 0xCF500))
        self.assertEqual(control.C_SYMBOL_BINDINGS["reset_time_vars"]["_totalclock"],
                         control.C_SYMBOL_BINDINGS["get_player_input"]["_totalclock"])

    def test_prediction_replays_the_same_positions_as_simulation(self):
        self.assertEqual(game.PROVIDERS[r"game\predict.obj"], ("predict_movement_",))
        for unit in ("game_bss", "predict_movement", "correct_predicted_movement",
                     "clear_fifo", "do_animations"):
            self.assertIn(("predict.h", "PREDICT.H"), control.C_COMPILE_INCLUDE_FILES[unit])
        layout = game.placements()
        self.assertEqual(layout["PREDICT"], (0x184a0, 4528))
        self.assertEqual(layout["CORRECT"], (0x182d8, 453))
        correction = control.C_SYMBOL_BINDINGS["correct_predicted_movement"]
        prediction = control.C_SYMBOL_BINDINGS["predict_movement"]
        self.assertEqual(correction["predict_movement_"], (1, 0x84a0))
        for key, offset, width in (("_myzbak", 0x1C280, 4), ("_myxbak", 0x1C680, 4),
                                   ("_myybak", 0x1CA80, 4), ("_myangbak", 0x1CE80, 2),
                                   ("_myhorizbak", 0x1D080, 4)):
            self.assertEqual(control.GAME_BSS[key], (offset, 256 * width))
            self.assertEqual(prediction[key], (3, offset))
            self.assertEqual(correction[key], prediction[key])
        for key in ("_myz", "_myzvel", "_myzbak"):
            self.assertEqual(control.C_SYMBOL_BINDINGS["do_animations"][key], prediction[key])

    def test_input_cursors_and_averages_agree_across_callers(self):
        reset = control.C_SYMBOL_BINDINGS["clear_fifo"]
        timer = control.C_SYMBOL_BINDINGS["game_input_timer"]
        for key in ("_avgfvel", "_avgsvel", "_avgavel", "_avghorz", "_avgbits",
                    "_myminlag", "_mymaxlag", "_other_min_lag", "_move_fifo_send_plc"):
            self.assertEqual(reset[key], timer[key])
        for key, offset, readers in (
            ("_move_fifo_plc", 0xBD70C, ("do_move_things", "do_animations", "move_loop",
                                         "correct_predicted_movement")),
            ("_fake_move_fifo_plc", 0xBCD40, ("predict_movement", "move_loop",
                                              "correct_predicted_movement")),
            ("_move_fifo_send_plc", 0xBF390, ("game_input_timer",)),
        ):
            self.assertEqual(control.GAME_BSS[key], (offset, 4))
            for unit in ("get_packets", "clear_fifo", *readers):
                self.assertEqual(control.C_SYMBOL_BINDINGS[unit][key], (3, offset))
            with self.assertRaisesRegex(ValueError, "BSS target"):
                game.check_bss_imports("clear_fifo", {key: (3, offset + 4)})

    def test_actor_updates_share_script_and_weapon_records(self):
        script = control.C_SYMBOL_BINDINGS["script_execute"]
        for name in ("script_execute", "move_actors", "move_players", "player_level_setup",
                     "do_animations", "shoot_hunt_weapon", "display_hunt_weapon"):
            with self.subTest(name=name):
                self.assertIn(("player.h", "PLAYER.H"), control.C_COMPILE_INCLUDE_FILES[name])
                self.assertEqual(control.C_SYMBOL_BINDINGS[name]["_players"], (3, 0x8BE10))
        actors = control.C_SYMBOL_BINDINGS["move_actors"]
        motion = control.C_SYMBOL_BINDINGS["do_animations"]
        self.assertEqual(actors["_view_player"], script["_screenpeek"])
        self.assertNotEqual(actors["_view_player"], script["_myconnectindex"])
        self.assertEqual(motion["_move_fifo_plc"],
                         control.C_SYMBOL_BINDINGS["clear_fifo"]["_move_fifo_plc"])
        for name in ("move_actors", "move_players", "move_fallers", "script_execute",
                     "do_animations", "player_level_setup", "egs"):
            game.check_bss_imports(name, control.C_SYMBOL_BINDINGS[name])
        for symbol in ("_hittype", "_players", "_owners", "_sounds", "_sync"):
            self.assertEqual(script[symbol], (3, control.GAME_BSS[symbol][0]))
        locations = {name: addr - 0x10000 for name, addr, _, _ in control.CODE}
        for name in ("spawn_mail", "spawn_money", "spawn_paper"):
            self.assertEqual(script[name + "_"], (1, locations[name]))
        for name in ("spawn_mail", "spawn_money", "spawn_paper", "move_fallers", "script_execute"):
            with self.subTest(name=name):
                self.assertIn(("spawn.h", "SPAWN.H"), control.C_COMPILE_INCLUDE_FILES[name])
                self.assertEqual(control.C_SYMBOL_BINDINGS[name]["egs_"], (1, locations["egs"]))

    def test_level_entry_uses_game_flags_and_shared_queue(self):
        reset = control.C_SYMBOL_BINDINGS["reset_pre_stats"]
        insert = control.C_SYMBOL_BINDINGS["insert_sprite_queue"]
        for symbol, location in (("_spriteq", 0x8B280), ("_spriteqamount", 0x9370), ("_spriteqloc", 0xBF56A)):
            self.assertEqual(reset[symbol], (3, location))
            self.assertEqual(insert[symbol], reset[symbol])
        self.assertEqual(control.GAME_BSS["_spriteq"], (0x8B280, 1024 * 2))
        self.assertEqual(reset["_ud"][1] + 3, control.C_SYMBOL_BINDINGS["main"]["_end_of_game"][1])
        self.assertEqual(reset["_earthquaketime"], control.C_SYMBOL_BINDINGS["script_execute"]["_earthquaketime"])
        self.assertNotIn("_parallaxtype", reset)
        with self.assertRaisesRegex(ValueError, "BSS target"):
            game.check_bss_imports("reset_pre_stats", {"_earthquaketime": reset["_ud"]})

    def test_player_resets_share_the_original_stride_and_settings(self):
        self.assertEqual(control.GAME_BSS["_players"], (0x8BE10, 16 * 1571))
        for unit in ("reset_player_stats", "reset_inventory", "reset_pre_stats"):
            symbols = control.C_SYMBOL_BINDINGS[unit]
            self.assertNotIn(unit, control.C_CODE_PATCHES)
            self.assertIn(("player.h", "PLAYER.H"), control.C_COMPILE_INCLUDE_FILES[unit])
            for name in ("_players", "_ud", "_ufospawn", "_ufocnt", "_hulkspawn"):
                self.assertEqual(symbols[name], (3, control.GAME_BSS[name][0]))
        for name in ("_vidoption", "_vgacompatible", "setbrightness_"):
            self.assertIn(name, game.PROVIDERS["engine.obj"])
        self.assertEqual(control.C_SYMBOL_BINDINGS["palette_fade"]["_ud"], (3, 0xBF570))

    def test_shared_settings_end_at_the_player_name(self):
        base, size = control.GAME_BSS["_ud"]
        self.assertEqual((base, size), (0xBF570, 2703))
        self.assertEqual(control.C_SYMBOL_BINDINGS["read_setup"]["_player_name"], (3, base + size))
        for unit, symbols in control.C_SYMBOL_BINDINGS.items():
            self.assertNotIn("_settings", symbols)
            if "_ud" in symbols:
                with self.subTest(unit=unit):
                    self.assertEqual(symbols["_ud"], (3, base))
                    self.assertIn(("userdefs.h", "USERDEFS.H"), control.C_COMPILE_INCLUDE_FILES[unit])
        for unit in ("read_setup", "write_setup", "config_defaults", "enter_level",
                     "new_game", "get_packets", "script_parser", "script_execute", "resize_view"):
            self.assertIn("_ud", control.C_SYMBOL_BINDINGS[unit])

    def test_chase_camera_calls_the_game_and_build_providers(self):
        locations = game.placements()
        self.assertEqual(locations["CAMERA"], (0x15470, 771))
        self.assertEqual(game.ALIASES["get_angle_"], "getangle_")
        self.assertIn("getangle_", game.PROVIDERS["engine.obj"])
        self.assertIn("update_sector_z_", game.PROVIDERS[r"game\sectorz.obj"])
        symbols = control.C_SYMBOL_BINDINGS[game.UNITS["CAMERA"]]
        for label, offset in (("_camera_distance", 0x9524), ("_camera_clock", 0x9528)):
            self.assertIn(label, game.PROVIDERS[r"game\cfgstate.obj"])
            self.assertEqual(symbols[label], (3, offset))
        with patch.dict(symbols, {"get_angle_": (1, 0x2B4FD)}):
            with self.assertRaisesRegex(ValueError, "Wrong CODE target for view get_angle_"):
                game.check_code_imports(locations)

    def test_viewport_links_to_build_and_shared_screen_flags(self):
        self.assertEqual(game.placements()["RESIZE"], (0x2C814, 363))
        symbols = control.C_SYMBOL_BINDINGS["resize_view"]
        for call in ("setview_", "flushperms_"):
            self.assertIn(call, game.PROVIDERS["engine.obj"])
            self.assertIn(call, symbols)
        self.assertEqual(symbols["_redraw_page"], (3, 0xC003A))
        self.assertEqual(symbols["_redraw_status"], (3, 0xC003B))

    def test_moving_wall_offsets_follow_the_build_rotation_arguments(self):
        unit = "move_sector_walls"
        self.assertNotIn(unit, control.C_CODE_PATCHES)
        bindings = control.C_SYMBOL_BINDINGS[unit]
        self.assertEqual(bindings["_msx"], (3, 0xBAC90))
        self.assertEqual(bindings["_msy"], (3, 0xB8C90))
        self.assertEqual(control.GAME_BSS["_msy"], (0xB8C90, 2048 * 4))
        self.assertEqual(control.GAME_BSS["_msx"], (0xBAC90, 2048 * 4))
        for symbol in ("dragpoint_", "rotatepoint_"):
            self.assertIn(symbol, game.PROVIDERS["engine.obj"])
        with self.assertRaisesRegex(ValueError, "BSS target"):
            game.check_bss_imports(unit, {"_msx": bindings["_msy"]})

    def test_map_uses_the_viewed_player_and_engine_line_drawer(self):
        self.assertEqual(game.ALIASES["_screenpeek"], "_view_player")
        self.assertEqual(game.ALIASES["draw_line_"], "drawline256_")
        self.assertIn("drawline256_", game.PROVIDERS["engine.obj"])
        with self.assertRaisesRegex(ValueError, "BSS target"):
            game.check_bss_imports("draw_hunt_map", {"_screenpeek": (3, 0xBF560)})

    def test_hunting_state_layout_and_initialization(self):
        names = ("deer_track_count deer_drop_count deer_track_limit boar_track_count "
                 "boar_drop_count boar_track_limit wind_angle hunt_ticks hunt_subsecond "
                 "hunt_seconds hunt_minutes timer0 timer1 timer2 timer3 map_enabled "
                 "range_minutes range_seconds range_tick_clock range_state range_hits "
                 "range_end_clock status_flags range_score kill_icon kill_weight kill_distance "
                 "status_frames decoy_clock bait_bob").split()
        labels = [(4, 4 * i, "_" + name) for i, name in enumerate(names)]
        labels += [(4, 244, "_decoy_count"), (4, 248, "_idle_speech_clock"),
                   (4, 252, "_event_speech_clock"), (4, 256, "_last_speech_clock")]
        part = dict(name="_DATA", cls="DATA", data=bytes(260), initialized=b"\1" * 260)

        def read(table, storage=part, code=b"", fixups=()):
            sections = [None] * 4 + [storage]
            return control.game_state_span("hunt_state", (code, fixups, (), sections, table))

        self.assertEqual(read(labels), ("hunt_state", 0xAAAB0, bytes(260), {}))
        for bad in (labels[:-1], labels + labels[:1], [(4, 2, "_deer_track_count")] + labels[1:],
                    [(3, 0, "_deer_track_count")] + labels[1:]):
            with self.assertRaisesRegex(ValueError, "symbols"):
                read(bad)
        for change in (dict(cls="BSS"), dict(data=bytes(259)),
                       dict(initialized=b"\1" * 259 + b"\0")):
            with self.assertRaisesRegex(ValueError, "storage"):
                read(labels, {**part, **change})
        for change in (dict(code=b"X"), dict(fixups=[0])):
            with self.assertRaisesRegex(ValueError, "extent"):
                read(labels, **change)

    def test_hunt_sector_diagnostics_and_collision_checks_use_separate_entries(self):
        addresses = {name: (1, start - control.OBJECTS[0].base)
                     for name, start, _, _ in control.CODE}
        actor = control.C_SYMBOL_BINDINGS["move_actor"]
        self.assertEqual(actor["check_sector_"], addresses["check_sector"])
        self.assertEqual(actor["move_sprite_engine_"], addresses["move_sprite_engine"])
        for name in ("move_actor", "hit_range_target", "leave_hunt_tracks",
                     "leave_hunt_droppings", "fire_hunt_shotgun", "fire_hunt_pistol",
                     "fire_hunt_rifle"):
            with self.subTest(name=name):
                imports = control.C_SYMBOL_BINDINGS[name]
                self.assertEqual(imports["trace_sector_index_"], addresses["trace_sector_index"])
                if name != "move_actor":
                    self.assertNotIn("check_sector_", imports)

    def test_random_selector_uses_the_clock_and_both_generators(self):
        for name in ("game_random_", "hunt_random_"):
            self.assertEqual(game.ALIASES[name], "select_random_")
        self.assertEqual(game.PROVIDERS[r"crt\rand.obj"], ("rand_", "srand_"))
        self.assertEqual(game.PROVIDERS[r"crt\clockxib.obj"], ("clock_",))
        self.assertEqual(game.ALIASES["config_clock_"], "clock_")
        for name, offset in (("config_clock_", 0x4AED8), ("srand_", 0x51213),
                             ("krand_", 0x36FA0), ("rand_", 0x511EF)):
            self.assertEqual(control.C_SYMBOL_BINDINGS["select_random"][name], (1, offset))
        state = control.C_SYMBOL_BINDINGS["set_hunt_request"]["_hunt_request_value"]
        self.assertEqual(control.C_SYMBOL_BINDINGS["hunt_key_input"]["_hunt_request_value"], state)

    def test_range_setup_uses_build_status_and_short_speed(self):
        self.assertEqual(game.UNITS["TARGINIT"], "initialize_range_targets")
        self.assertEqual(game.UNITS["TGTSPEED"], "random_target_speed")
        self.assertEqual(game.ALIASES["change_sprite_status_"], "changespritestat_")
        self.assertIn("changespritestat_", game.PROVIDERS["engine.obj"])
        self.assertIn("_range_hits", game.PROVIDERS[r"game\huntdata.obj"])
        self.assertEqual(game.PROVIDERS[r"game\tgtspeed.obj"], ("random_target_speed_",))
        self.assertEqual(game.placements()["TGTSPEED"], (0x57FB0, 36))

    def test_calls_agree_with_named_game_and_engine_entries(self):
        placements = game.placements()
        game.check_code_imports(placements)
        for consumer, symbol, wrong in (
                ("alter_angle", "get_inc_angle_", "furthest_angle_"),
                ("alter_angle", "scan_player_view_", "get_angle_"),
                ("draw_background", "draw_menu_background_", "flushperms_"),
                ("make_it_fall", "floor_space_", "ceiling_space_"),
                ("make_it_fall", "ceiling_space_", "floor_space_"),
                ("move_dummy_players", "deletesprite_", "setsprite_")):
            imports = control.C_SYMBOL_BINDINGS[consumer]
            with patch.dict(imports, {symbol: imports[wrong]}), self.assertRaisesRegex(
                    ValueError, "Wrong CODE target"):
                game.check_code_imports(placements)

    def test_movement_and_interpolation_imports(self):
        for name in ("clipmove_", "changespritesect_", "setsprite_", "deletesprite_", "getzrange_"):
            self.assertIn(name, game.PROVIDERS["engine.obj"])
        self.assertEqual(control.GAME_BSS["_gravity"], (0xBF330, 4))
        self.assertEqual(control.C_SYMBOL_BINDINGS["get_global_z"]["getzrange_"],
                         control.C_SYMBOL_BINDINGS["make_it_fall"]["getzrange_"])
        for tag, consumer in (("MOVESPR", "move_sprite_velocity"),
                              ("MOVEVEL", "get_global_z"),
                              ("CEILSPAC", "make_it_fall"),
                              ("FLORSPAC", "make_it_fall"),
                              ("DELINTER", "clear_sector_interpolation"),
                              ("SETINTER", "set_sector_interpolation")):
            provider = game.UNITS[tag]
            symbol = provider + "_"
            self.assertEqual(game.PROVIDERS["game\\" + tag.lower() + ".obj"], (symbol,))
            base, _ = game.placements()[tag]
            self.assertEqual(control.C_SYMBOL_BINDINGS[consumer][symbol],
                             (1, base - control.OBJECTS[0].base))

    def test_game_defaults_keep_their_original_layout(self):
        world = ("spriteqamount respawnactortime respawnitemtime weaponsandammosprites "
                 "rdnkfriction freezerhurtowner networkmode movesperpacket gamequit play_on_ten "
                 "numfreezebounces bufferjitter interpolation_count interpolation_fixed_count "
                 "WindTime WindDir word_119BD8 word_119BDA word_119BDC BellTime word_119BE0 "
                 "word_119BE2").split()
        config = ("setup_path setup_read camera_distance camera_clock serial_game command_sound_off "
                  "command_music_off con_filename board_filename debug_on actor_tog demo_file "
                  "timer_handle frame_count input_length show_tics todd trees sixteen playback_status "
                  "which_demo in_menu every_other_time").split()
        hunt = ("random_initialized ambient_sound last_ambient_clock last_step_sprite "
                "sound_list0 sound_list1 sound_list2 sound_list3 hunt_key_step "
                "hunt_pause hunt_request hunt_request_value").split()
        scope = ("water_wave water_phase water_count scope_prepared scope_width scope_height "
                 "scope_offset view_width view_height").split()
        for unit, address, size, names, offsets in (
                ("game_defaults", 0xA9370, 92, world,
                 [0, 4, 8, 12, 44, 48, 49, 50, 51, *range(52, 80, 4), *range(80, 92, 2)]),
                ("game_configuration_defaults", 0xA94A0, 656, config,
                 [0, *range(0x80, 0x9C, 4), 0x118, 0x1E8, 0x1E9, 0x1EC, 0x1F4, 0x1F8, 0x1FC,
                  0x200, 0x208, 0x24B, 0x26C, 0x284, 0x288, 0x289, 0x28E]),
                ("text_screen", 0xA0D64, 12, ["text_screen_file"], [0]),
                ("level_entry_text", 0xA3518, 108,
                 ["user_map_text", "last_level_text", "last_level_name", "entering_text",
                  "loading_text", "endgame_map", "map_error", "abort_text"],
                 [0, 20, 32, 52, 64, 72, 84, 104]),
                ("level_state", 0xA99E8, 4, ["which_palookup", "lastlevel"], [0, 2]),
                ("dpmi_state", 0xA9DFC, 44,
                 ["dos_stack", "dos_stack_top", "stack_selector", "total_bytes", "dpmi_buffer",
                  "dpmi_selector", "virtual_memory", "available_memory", "physical_memory",
                  "dos_memory", "cdromtime"], list(range(0, 44, 4))),
                ("mc_unknown_error", 0xA8ED2, 23, ["mc_unknown_error"], [0]),
                ("mc_line_text", 0xA900C, 4, ["mc_line_format"], [0]),
                ("menu_defaults", 0xA9988, 8,
                 ["probey", "lastprobey", "globalskillsound", "last_threehundred"], [0, 2, 4, 6]),
                ("menu_state", 0xA9994, 62,
                 ["escape_latch", "lastsavedpos", "quittimer", "menu_actor", "previous_menu",
                  "wupass", "bike_turn"], [0, 4, 8, 12, 52, 56, 60]),
                ("fog_defaults", 0xA9DD8, 27, ["fog_colors", "fog_initialized"], [0, 26]),
                ("input_defaults", 0xA99D4, 16,
                 ["input_poll_count", "sneak_time", "sneak_on", "last_input_z"], [0, 4, 8, 12]),
                ("packet_text", 0xA3A94, 16, ["network_option", "multi_source_name"], [0, 4]),
                ("packet_defaults", 0xA9E30, 16,
                 ["inlastpacket", "timeoutcount", "resendagaincount", "bakpacketplc"], [0, 4, 8, 12]),
                ("hunt_defaults", 0xAA258, 168, hunt, [0, 4, 8, 12, 16, 50, 86, 122, 152, 156, 160, 164]),
                ("scope_state", 0xAA394, 40, scope, [0, *range(8, 40, 4)])):
            with self.subTest(unit=unit):
                symbols = [(1, offset, "_" + name) for name, offset in zip(names, offsets)]
                part = dict(name="_DATA", cls="DATA", data=bytes(size), initialized=b"\1" * size)
                compiled = (b"", (), (), [None, part], symbols)
                self.assertEqual(control.game_state_span(unit, compiled),
                                 (unit, address, bytes(size), {}))
                if unit == "game_configuration_defaults":
                    imports = control.C_SYMBOL_BINDINGS["playback"]
                    with patch.dict(imports, {"_input_loc": (3, 0x969D)}):
                        with self.assertRaisesRegex(ValueError, "symbols"):
                            control.game_state_span(unit, compiled)
                if unit == "game_defaults":
                    imports = control.C_SYMBOL_BINDINGS["enter_level"]
                    for target in ((3, 0x93B4), (3, 0x93D0), (1, 0x93B0)):
                        with patch.dict(imports, {"_numinterpolations": target}):
                            with self.assertRaisesRegex(ValueError, "symbols|alias"):
                                control.game_state_span(unit, compiled)
                symbols[0] = (1, 1, "_" + names[0])
                with self.assertRaisesRegex(ValueError, "symbols"):
                    control.game_state_span(unit, compiled)
                symbols[0] = (1, 0, "_" + names[0])
                for change in (dict(data=bytes(size - 1)), dict(initialized=b"\1" * (size - 1) + b"\0")):
                    with patch.dict(part, change), self.assertRaisesRegex(ValueError, "storage"):
                        control.game_state_span(unit, compiled)

    def test_trophy_buffer_pointer_follows_the_packed_score_table(self):
        names = ("hit_count summary_tile count_5635 count_4945 high_scores current_5635 "
                 "current_4945 current_6658 current_4260 current_score new_rank rank_cursor "
                 "initials rank_clock score_text_buffer").split()
        offsets = [0, 4, 8, 12, 16, *range(108, 148, 4)]
        labels = [(4, offset, "_" + name) for name, offset in zip(names, offsets)]
        part = dict(name="_DATA", cls="DATA", data=bytes(148), initialized=b"\1" * 148)
        fix = Fixup(4, 144, 4, 9, False, (1, 2), (2, 1), 0)

        def resolve(fields=(fix,), target="_score_scratch"):
            compiled = (b"", fields, [None, target], [None] * 4 + [part], labels)
            return control.game_state_span("score_state", compiled)

        self.assertEqual(resolve(), ("score_state", 0xAA300, bytes(144) + struct.pack("<I", 0x435C),
                                     {0xAA390: (7, 0, 3, 0x435C)}))
        for stem in ("edit_score_initials", "show_hunt_summary"):
            self.assertEqual(control.C_SYMBOL_BINDINGS[stem]["_score_text_buffer"], (3, 0xA390))
        self.assertEqual(control.C_SYMBOL_BINDINGS["read_setup"]["_text_buffer"], (3, 0x8BCC0))
        for fields in ((), (fix, fix)):
            with self.assertRaisesRegex(ValueError, "score pointer"):
                resolve(fields)
        with self.assertRaisesRegex(ValueError, "score pointer"):
            resolve(target="_text_buffer")
        for change in (dict(offset=140), dict(displacement=1), dict(target=(0, 4)), dict(relative=True),
                       dict(frame=(1, 1)), dict(segment=1), dict(width=2), dict(location=1)):
            with self.assertRaisesRegex(ValueError, "score relocation"):
                resolve([replace(fix, **change)])
        with patch.dict(part, {"data": bytes(147) + b"\1"}), self.assertRaisesRegex(ValueError, "score pointer"):
            resolve()
        with patch.dict(part, {"initialized": b"\1" * 147 + b"\0"}), self.assertRaisesRegex(ValueError, "storage"):
            resolve()
        labels[-1] = (4, 140, "_score_text_buffer")
        with self.assertRaisesRegex(ValueError, "symbols"):
            resolve()

    def test_hunt_text_labels_keep_separate_addresses(self):
        # Equal strings for the three weapons are separate globals. Log and
        # trophy callers also used to give different source files one name.
        for stem, symbol, offset in (
                ("print_notice", "_hunt_log_source", 0x3DB4),
                ("trace_sector", "_sector_pointer_error", 0x3F34),
                ("ambient_loop", "_ambient_index_error", 0x4070),
                ("show_hunt_summary", "_trophy_source", 0x44B8),
                ("fire_hunt_shotgun", "_shotgun_cstat_error", 0x46CC),
                ("fire_hunt_rifle", "_rifle_cstat_error", 0x47F4),
                ("fire_hunt_pistol", "_pistol_cstat_error", 0x494C),
                ("hit_range_target", "_target_hit_sector_error", 0x4ECC),
                ("cd_error_handler", "_cd_failure_exit", 0x5260)):
            self.assertEqual(control.C_SYMBOL_BINDINGS[stem][symbol], (3, offset))
        cursor = 0xA3DB4
        for tag, size, count in (("HLOGTXT", 672, 29), ("HSNDTXT", 776, 32), ("TROPTXT", 672, 28),
                                 ("HACTTXT", 1664, 56), ("HWLDTXT", 768, 29), ("HSTSTXT", 804, 29)):
            unit = game.STATE_UNITS[tag]
            self.assertEqual(control.GAME_STATE_LAYOUTS[unit], (cursor, size, count))
            start = cursor - 0xA0000
            labels = {(4, pos - start, name) for imports in control.C_SYMBOL_BINDINGS.values()
                      for name, (obj, pos) in imports.items() if obj == 3 and start <= pos < start + size}
            if tag == "TROPTXT":
                labels.add((4, 0, "_score_scratch"))
            self.assertEqual(len(labels), count)
            self.assertTrue(all(offset % 4 == 0 for _, offset, _ in labels))
            part = dict(name="_DATA", cls="DATA", data=bytes(size), initialized=b"\1" * size)
            publics = sorted(labels)
            compiled = (b"", [], [None], [None] * 4 + [part], publics)
            self.assertEqual(control.game_state_span(unit, compiled), (unit, cursor, bytes(size), {}))
            publics[0], publics[1] = (4, publics[0][1], publics[1][2]), (4, publics[1][1], publics[0][2])
            with self.assertRaisesRegex(ValueError, "symbols"):
                control.game_state_span(unit, compiled)
            cursor += size
        self.assertEqual(cursor, 0xA52A0)

    def test_hunt_bss_reserves_twenty_hits_and_three_ceiling_arrays(self):
        layout = control.BSS_UNITS["hunt_bss"]
        self.assertEqual(layout["_log_file"], (0x218094, 4))
        self.assertEqual(layout["_hits"], (0x2180E0, 400))
        for stem in ("has_trophy_hit", "record_trophy_hit", "reset_trophy_scores"):
            self.assertEqual(control.C_SYMBOL_BINDINGS[stem]["_hits"], (3, 0x2180E0))
        for weapon, pos in (("shotgun", 0x21B290), ("rifle", 0x21C2A0), ("pistol", 0x21D2B0)):
            symbol = "_" + weapon + "_saved_ceiling"
            self.assertEqual(layout[symbol], (pos, 4096))
            self.assertEqual(control.C_SYMBOL_BINDINGS["fire_hunt_" + weapon][symbol], (3, pos))
        part = dict(name="_BSS", cls="BSS", data=bytes(12692), initialized=bytes(12692))
        labels = [(5, 0, "_log_file"), (5, 4, "_hits"), (5, 404, "_shotgun_saved_ceiling"),
                  (5, 4500, "_rifle_saved_ceiling"), (5, 8596, "_pistol_saved_ceiling")]
        compiled = (b"", [], [None], [None] * 5 + [part], labels)
        self.assertEqual(control.game_bss_size(compiled, "hunt_bss"), 12692)
        with patch.dict(layout, {"_hits": (0x218094, 400)}), self.assertRaisesRegex(ValueError, "reservation"):
            control.game_bss_size(compiled, "hunt_bss")
        labels[-1] = (5, 8592, "_pistol_saved_ceiling")
        with self.assertRaisesRegex(ValueError, "offset"):
            control.game_bss_size(compiled, "hunt_bss")

    def test_weapon_frames_and_ammo_share_the_packed_state(self):
        # Four dwords precede each weapon's optional first-use flag and frames.
        # The rifle has two frame sequences. Two eight-element bob tables follow.
        base = 0xAA3BC
        labels = []
        offset = 0
        for weapon, frames in (("shotgun", 15), ("rifle", 17), ("pistol", 15), ("bow", 7)):
            prefix = "_" + weapon + "_"
            getter = "get" + prefix + "ammo"
            self.assertIn(getter, game.CODE_STEMS)
            self.assertEqual(control.C_SYMBOL_BINDINGS[getter],
                             {prefix + "ammo": (3, base - control.OBJECTS[2].base + offset + 12)})
            fields = [(field, 4) for field in ("state", "loaded", "clock", "ammo")]
            if weapon in ("shotgun", "rifle"):
                fields.append(("first", 4))
            fields.append(("frames", 20 * frames))
            if weapon == "rifle":
                fields.append(("view_frames", 20 * frames))
            fields.extend((("bob_x", 32), ("bob_y", 32), ("bob_clock", 4), ("bob", 4)))
            for field, size in fields:
                labels.append((4, offset, prefix + field))
                offset += size
        self.assertEqual(base + offset, control.GAME_STATE_LAYOUTS["hunt_state"][0])
        part = dict(name="_DATA", cls="DATA", data=bytes(offset), initialized=b"\1" * offset)
        compiled = (b"", (), (), [None] * 4 + [part], labels)
        self.assertEqual(control.game_state_span("weapon_defaults", compiled)[1:3], (base, bytes(offset)))
        # A valid in-range address for the wrong rifle animation is still wrong.
        position = labels.index((4, 0xA6AC - 0xA3BC, "_rifle_view_frames"))
        labels[position] = (4, 0xA558 - 0xA3BC, "_rifle_view_frames")
        with self.assertRaisesRegex(ValueError, "symbols"):
            control.game_state_span("weapon_defaults", compiled)

    def test_menu_fog_and_screen_providers(self):
        bindings = control.C_SYMBOL_BINDINGS
        self.assertEqual(bindings["reset_menu_state"], {"_menu_actor": (3, 0x99A0)})
        self.assertEqual(bindings["set_game_defaults"], {"_ud": (3, 0xBF570)})
        self.assertEqual(bindings["escape_key_released"]["_KB_KeyDown"], (3, 0x21EBD0))
        self.assertEqual(bindings["escape_key_released"]["_escape_latch"],
                         bindings["probe"]["_escape_held"])
        for name, address in (("current_menu", 0xBD714), ("last_zero", 0xC45B8),
                              ("last_fifty", 0xC45BC), ("load_from_group_only", 0xC0043)):
            self.assertEqual(control.GAME_BSS["_" + name][0], address)
        for i, palette in enumerate((8, 23, 33, 30, 0)):
            key = f"_saved_{palette}"
            self.assertEqual(control.GAME_BSS[key], (0xC6E78 + i * 4, 4))
            self.assertEqual(bindings["set_fog"][key], (3, 0xC6E78 + i * 4))
        with patch.dict(bindings["set_fog"], {"_palookup": (3, 0x190F6C)}):
            with self.assertRaisesRegex(ValueError, "Wrong Build data target"):
                game.check_engine_data_imports()
        locations = game.placements()
        for symbol in ("kopen4load_", "kread_", "kclose_"):
            self.assertIn(symbol, game.PROVIDERS["cache1d.obj"])
            with patch.dict(bindings["binscreen"], {symbol: (1, 0)}):
                with self.assertRaisesRegex(ValueError, "Wrong CODE target for binscreen"):
                    game.check_code_imports(locations)

    def test_front_screen_uses_packed_player_and_separate_map_titles(self):
        symbols = control.C_SYMBOL_BINDINGS["show_front_screens"]
        self.assertEqual(game.placements()["FRONT"], (0x2E958, 447))
        self.assertIn(("player.h", "PLAYER.H"), control.C_COMPILE_INCLUDE_FILES["show_front_screens"])
        self.assertEqual(symbols["_packed_player"], (3, 0xCF65C))
        self.assertEqual(symbols["_last_level_text"], (3, 0x352C))
        self.assertEqual(symbols["_entering_text"], (3, 0x354C))
        self.assertEqual(symbols["_board_filename"], control.C_SYMBOL_BINDINGS["main"]["_board_filename"])
        self.assertEqual(control.BSS_UNITS["level_bss"], {"_level_names": (0xBD144, 44 * 33)})
        with self.assertRaisesRegex(ValueError, "BSS target"):
            game.check_bss_imports("show_front_screens", {"_level_names": (3, 0xBD144 + 33)})
        with patch.dict(symbols, {"palette_fade_": (1, 0x17981)}):
            with self.assertRaisesRegex(ValueError, "Wrong CODE target"):
                game.check_code_imports(game.placements())

    def test_dos_transfer_and_diagnostic_providers(self):
        bindings = control.C_SYMBOL_BINDINGS
        for name in ("dpmi_init", "dpmi_uninit", "dpmi_temp_buffer"):
            self.assertEqual(bindings[name]["_dpmi_buffer"], (3, 0x9E0C))
        self.assertEqual(bindings["mc_print_line"]["printf_"], bindings["check_game_cd"]["printf_"])
        self.assertEqual(bindings["mc_error_name"], {"_mc_error_names": (3, 0x14CE4),
                                                     "_mc_unknown_error": (3, 0x8ED2)})
        self.assertEqual(game.entry_labels("MCERRNAM"), [(0, "MC_ERROR_NAME")])
        self.assertEqual(game.entry_labels("MCPRTLN"), [(0, "_mc_print_line")])

    def test_keyboard_and_animation_references(self):
        from link_libraries import members
        import mact_layout

        row = mact_layout.layout_rows()["KEYBOARD"]
        keyboard = dict(members(mact_layout.ARCHIVE.read_bytes()))[row["member"]]
        game.check_keyboard_imports(keyboard)
        for unit, symbol, wrong in (("bar", "_key_status", (3, 0x21EBD1)),
                                    ("show_front_screens", "KB_FlushKeyboardQueue_", (1, 0x4ADCD)),
                                    ("read_text_entry", "get_key_", (1, 306476))):
            with patch.dict(control.C_SYMBOL_BINDINGS[unit], {symbol: wrong}):
                with self.assertRaisesRegex(ValueError, "keyboard"):
                    game.check_keyboard_imports(keyboard)

        self.assertEqual(control.GAME_BSS["_animatesect"], (0x1FFB8, 64 * 2))
        self.assertEqual(control.GAME_BSS["_animateptr"], (0x200B8, 64 * 4))
        self.assertEqual(control.C_SYMBOL_BINDINGS["set_animation"]["set_interpolation_"],
                         (1, game.placements()["SETINTER"][0] - control.OBJECTS[0].base))

    def test_game_imports_require_the_expected_provider_and_address(self):
        symbols, exported = {}, {}
        for provider, names in game.PROVIDERS.items():
            symbols[provider] = {}
            for name in names:
                symbols[provider][name] = exported[name] = [1, len(exported) * 4]
        # WLINK may reorder BSS, but a full dword is read at _numplayers.
        players = symbols[r"game\gamevars.obj"]
        players["_numplayers"] = exported["_numplayers"] = [3, 0x120]
        players["_myconnectindex"] = exported["_myconnectindex"] = [3, 0x122]
        game.bind_imports(({}, symbols, exported))
        for wrong in ([3, 0x124], [2, 0x122]):
            with patch.dict(players, _myconnectindex=wrong), patch.dict(exported, _myconnectindex=wrong):
                with self.assertRaisesRegex(ValueError, "Nonadjacent"):
                    game.bind_imports(({}, symbols, exported))
        with patch.dict(control.GAME_BSS, {"_myconnectindex": (0xCF660, 2)}):
            with self.assertRaisesRegex(ValueError, "Nonadjacent"):
                game.bind_imports(({}, symbols, exported))
        for alias, actual in game.ALIASES.items():
            self.assertEqual(exported[alias], exported[actual])
        with patch.dict(exported, {"_sprites": exported["_sector"]}):
            with self.assertRaisesRegex(ValueError, "game alias"):
                game.bind_imports(({}, symbols, exported))
        for provider in game.PROVIDERS:
            with self.subTest(provider=provider), patch.dict(symbols, {provider: {}}):
                with self.assertRaisesRegex(ValueError, "game provider"):
                    game.bind_imports(({}, symbols, exported))

    def test_map_failure_identifies_the_first_linker_diagnostic(self):
        for prefix in ("Warning!", "Error!"):
            with self.assertRaisesRegex(ValueError, "duplicate provider MUSIC_Shutdown_"):
                conventional.parse_map(f"header\n{prefix} duplicate provider MUSIC_Shutdown_\nError! other")

    def test_archive_members_do_not_become_native_contributions(self):
        text = r"""|   Memory Map   |
Module: mact386.lib(P:\LIBMACT\control.c)
0001:00000010  CONTROL_DefineFlag_
Module: C:\\lib386\dos\clib3r.lib(ltoa)
0001:00000020  ltoa_
|   Module Segments   |
"""
        spans, providers, exports = conventional.parse_map(text)
        self.assertEqual(spans, {})
        self.assertEqual(providers, {})
        self.assertEqual(game.PROVIDERS[r"mact\control.obj"], ("CONTROL_DefineFlag_",))
        self.assertEqual(game.PROVIDERS[r"crt\ltoa.obj"], ("ltoa_",))
        self.assertEqual(exports["ltoa_"], [1, 32])

    def test_interpreter_preserves_compiler_dispatch_entries(self):
        # A case at either end of a resized instruction sequence must still
        # reach the same boundary. Separate cases may share a destination.
        start = control.SCRIPT_DISPATCH.size
        targets = [start, start + 2, start + 2, start + 4, start + 6] + [start + 8] * 174
        code = control.SCRIPT_DISPATCH.pack(*targets) + b"abcdefghij"
        changes = ((b"ab", b"x"), (b"ef", b"xyz"))
        with patch.dict(control.C_CODE_PATCHES, script_execute=changes):
            adjusted, _ = control.apply_c_code_patches("script_execute", code, [])
        self.assertEqual(adjusted[start:], b"xcdxyzghij")
        placed = control.SCRIPT_DISPATCH.unpack_from(adjusted)
        self.assertEqual([t - start for t in placed], [0, 1, 1, 3, 6] + [8] * 174)

        for old in (code[:start], b"bcd"):
            with patch.dict(control.C_CODE_PATCHES, script_execute=((old, b"x"),)):
                with self.assertRaisesRegex(ValueError, "dispatch data or a case entry"):
                    control.apply_c_code_patches("script_execute", code, [])

    def test_game_public_offsets_and_dispatch_data(self):
        game.check_entry("TEXTPAIR", [(0, "draw_text_"), (312, "draw_text_with_apostrophe_")], [])
        with self.assertRaisesRegex(ValueError, "entries"):
            game.check_entry("TEXTPAIR", [(0, "draw_text_")], [])
        labels = [(24, "handle_hunt_keys_")]
        fields = [(i, False, "@segment:_TEXT", 24) for i in range(0, 24, 4)]
        game.check_entry("HUNTKEYS", labels, fields)
        with self.assertRaisesRegex(ValueError, "dispatch"):
            game.check_entry("HUNTKEYS", labels, fields[:-1])
        labels = [(140, "read_initial_key_")]
        fields = [(i, False, "@segment:_TEXT", 140) for i in range(0, 140, 4)]
        game.check_entry("INITIAL", labels, fields)
        with self.assertRaisesRegex(ValueError, "dispatch"):
            game.check_entry("INITIAL", labels, fields[1:])
        trial = json.loads(conventional.TRIAL.read_bytes())
        hunt = conventional.read_trial(trial)["modules"]["HUNTKEYS"]
        self.assertEqual((hunt["bytes"], hunt["data_bytes"]), (307, 24))
        row = conventional.read_trial(trial)["modules"]["INITIAL"]
        self.assertEqual((row["bytes"], row["data_bytes"], row["sites"]), (517, 140, 64))
        trial["modules"]["INITIAL"]["bytes"] += 140
        with self.assertRaisesRegex(ValueError, "extent"):
            conventional.read_trial(trial)

    def test_changed_game_source_invalidates_the_trial(self):
        src = conventional.sources()
        for path in ("GAME/MENUTEXT.C", "GAME/HUNTDATA.C", "GAME/SCORDATA.C", "GAME/SCOPDATA.C",
                     "GAME/GAMEVARS.C", "GAME/PLAYER.H", "GAME/BUFCLEAR.H",
                     "GAME/MMULTI.H", "GAME/PKTVARS.C", "GAME/PKTTEXT.C",
                     "GAME/SOUNDTBL.H", "GAME/SOUNDCB.C", "GAME/SNDLOCK.C",
                     "GAME/HUNT.H", "GAME/WEAPONS.H", "GAME/TROPHY.H", "GAME/SCOPE.H",
                     "GAME/FEEDBACK.H", "GAME/MIRRINIT.C", "GAME/FEEDINIT.C"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "Stale WLINK"):
                conventional.read_trial(src={**src, path: src[path] + "\n"})
