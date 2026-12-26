"""Check the boundary between the WMAKE game units and the exact linker."""
import json
from pathlib import PureWindowsPath
from unittest import TestCase
from unittest.mock import patch

import conventional
import game_layout as game
import verify_control as control
import verify_relocations


class GameLinkTests(TestCase):
    def test_recipe_covers_exactly_the_standalone_units(self):
        src = conventional.sources()
        base = conventional.sources(mact=False)
        self.assertFalse(any(p.startswith(("GAME/", "GAME.")) for p in base))
        self.assertNotIn("file game\\", base["TRIAL.RSP"])
        recipe = src["GAME/MAKEFILE"].replace("&\n", " ")
        flags = recipe.split("CFLAGS = ", 1)[1].splitlines()[0].split()
        targets = recipe.split("all : ", 1)[1].split(".SYMBOLIC")[0].split()
        lines = src["TRIAL.RSP"].splitlines()
        self.assertCountEqual(targets, [n.lower() + ".obj" for n in game.SOURCES])
        self.assertEqual(len(set(game.SOURCES.values())), len(game.SOURCES))
        for tag, stem in game.SOURCES.items():
            path = "GAME/" + tag + ".C"
            self.assertEqual(src[path], (control.ROOT / "src" / (stem + ".c")).read_text())
            self.assertEqual(flags, control.compiler_flags(stem))
            for name, alias in control.C_COMPILE_INCLUDE_FILES.get(stem, ()):
                self.assertEqual(src["GAME/" + alias], (control.ROOT / "src" / name).read_text())
            obj = str(PureWindowsPath(conventional.object_path(tag))).lower()
            self.assertEqual(lines.count("file " + obj), 1)
            self.assertLess(lines.index("file " + obj), lines.index("library mact386.lib"))
        with patch.dict(control.C_CODE_PATCHES, {"inventory": ()}):
            with self.assertRaisesRegex(ValueError, "unpatched"):
                game.placements()
        with self.assertRaisesRegex(ValueError, "complete set"):
            verify_relocations.generate_sections(None, None, None, None, None, game_objects={})

    def test_hunting_state_is_required_but_receives_no_code_credit(self):
        self.assertIn(game.STATE, conventional.TRIAL_INPUTS)
        self.assertNotIn(game.STATE, conventional.TRIAL_MODULES)
        self.assertNotIn(game.STATE, conventional.expected_scope()["modules"])
        self.assertEqual(game.SOURCES[game.STATE], "hunt_state")
        code_only = {name: b"" for name in game.UNITS.values()}
        with self.assertRaisesRegex(ValueError, "complete set"):
            verify_relocations.generate_sections(None, None, None, None, None, game_objects=code_only)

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
            return control.hunt_state_span((code, fixups, (), sections, table))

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

    def test_game_imports_require_the_expected_provider_and_address(self):
        symbols, exported = {}, {}
        for provider, names in game.PROVIDERS.items():
            symbols[provider] = {}
            for name in names:
                symbols[provider][name] = exported[name] = [1, len(exported) * 4]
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

    def test_archive_members_do_not_become_native_contributions(self):
        text = r"""|   Memory Map   |
Module: mact386.lib(P:\LIBMACT\control.c)
0001:00000010  CONTROL_DefineFlag_
Module: C:\\lib386\dos\clib3r.lib(ltoa)
0001:00000020  ltoa_
|   Module Segments   |
"""
        spans, providers, _ = conventional.parse_map(text)
        self.assertEqual(spans, {})
        self.assertEqual(providers[game.CONTROL]["CONTROL_DefineFlag_"], [1, 16])
        self.assertEqual(providers[game.LTOA]["ltoa_"], [1, 32])

    def test_game_public_offsets_and_dispatch_data(self):
        game.check_entry("TEXTPAIR", [(0, "draw_text_"), (312, "draw_text_with_apostrophe_")], [])
        with self.assertRaisesRegex(ValueError, "entries"):
            game.check_entry("TEXTPAIR", [(0, "draw_text_")], [])
        labels = [(140, "read_initial_key_")]
        fields = [(i, False, "@segment:_TEXT", 140) for i in range(0, 140, 4)]
        game.check_entry("INITIAL", labels, fields)
        with self.assertRaisesRegex(ValueError, "dispatch"):
            game.check_entry("INITIAL", labels, fields[1:])
        trial = json.loads(conventional.TRIAL.read_bytes())
        row = conventional.read_trial(trial)["modules"]["INITIAL"]
        self.assertEqual((row["bytes"], row["data_bytes"], row["sites"]), (517, 140, 64))
        trial["modules"]["INITIAL"]["bytes"] += 140
        with self.assertRaisesRegex(ValueError, "extent"):
            conventional.read_trial(trial)

    def test_changed_game_source_invalidates_the_trial(self):
        src = conventional.sources()
        for path in ("GAME/MENUTEXT.C", "GAME/HUNTDATA.C", "GAME/HUNT.H", "GAME/WEAPONS.H"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "Stale WLINK"):
                conventional.read_trial(src={**src, path: src[path] + "\n"})
