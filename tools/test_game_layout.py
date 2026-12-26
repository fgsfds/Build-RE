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
        self.assertCountEqual(targets, [n.lower() + ".obj" for n in game.UNITS])
        self.assertEqual(len(set(game.UNITS.values())), len(game.UNITS))
        for tag, stem in game.UNITS.items():
            path = "GAME/" + tag + ".C"
            self.assertEqual(src[path], (control.ROOT / "src" / (stem + ".c")).read_text())
            self.assertEqual(flags, control.compiler_flags(stem))
            self.assertNotIn(stem, control.C_COMPILE_INCLUDE_FILES)
            obj = str(PureWindowsPath(conventional.object_path(tag))).lower()
            self.assertEqual(lines.count("file " + obj), 1)
            self.assertLess(lines.index("file " + obj), lines.index("library mact386.lib"))
        with patch.dict(control.C_CODE_PATCHES, {"inventory": ()}):
            with self.assertRaisesRegex(ValueError, "unpatched"):
                game.placements()
        with self.assertRaisesRegex(ValueError, "complete set"):
            verify_relocations.generate_sections(None, None, None, None, None, game_objects={})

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
        with self.assertRaisesRegex(ValueError, "Stale WLINK"):
            conventional.read_trial(src={**src, "GAME/MENUTEXT.C": src["GAME/MENUTEXT.C"] + "\n"})
