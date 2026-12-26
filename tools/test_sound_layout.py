"""Check the packed sound tables and address identities used by gameplay."""
from unittest import TestCase
from unittest.mock import patch

import code_attribution
import game_layout
import verify_control as control


class SoundLayoutTests(TestCase):
    def test_playback_pitch(self):
        name = "play_sound"
        self.assertNotIn(name, control.C_CODE_PATCHES)
        self.assertEqual(code_attribution.HUNT_KLABS[name], (600, (167,)))
        for unit in ("ambient_loop_poll", "player_step_sound"):
            self.assertNotIn(unit, control.C_CODE_PATCHES)

    def test_movement_calls_skip_tables_and_reload_the_player(self):
        addresses = {n: start for n, start, _, _ in control.CODE}
        unit = "process_player_input"
        calls = control.C_SYMBOL_BINDINGS[unit]
        text = code_attribution.attribution_source(unit)
        # One four-way switch precedes the animal call, three precede the footstep.
        for name, prefix in (("animal_call_sound", 16), ("pickup_hunt_bait", 0),
                             ("player_step_sound", 48)):
            with self.subTest(name=name):
                self.assertEqual(calls[name + "_"], (1, addresses[name] + prefix - 0x10000))
                self.assertIn("#pragma aux " + name + " modify exact [eax edx]", text)
        self.assertRegex(text, r"animal_call_sound\(x,\s*snum\);\s*pickup_hunt_bait\(x,\s*snum\);")

    def test_parser_and_playback_share_tables(self):
        parser = control.C_SYMBOL_BINDINGS["script_parser"]
        playback = control.C_SYMBOL_BINDINGS["play_sound"]
        positional = control.C_SYMBOL_BINDINGS["xyz_sound"]
        pan = control.C_SYMBOL_BINDINGS["pan_3d_sound"]
        for symbol, offset in (("_pitch_start", 0x1ef68), ("_pitch_end", 0x1eb80),
                               ("_sound_priority", 0xbcf50), ("_sound_flags", 0xbcd5c),
                               ("_sound_distance", 0x1fb20)):
            with self.subTest(symbol=symbol):
                self.assertEqual(parser[symbol], (3, offset))
                self.assertEqual(parser[symbol], positional[symbol])
                consumer = pan if symbol == "_sound_distance" else playback
                self.assertEqual(consumer[symbol], parser[symbol])
        for unit in ("load_sound", "configure_hunt_level", "play_sound", "xyz_sound"):
            self.assertEqual(control.C_SYMBOL_BINDINGS[unit]["_sound_sizes"], (3, 0x1f350))
        self.assertEqual(positional["_myconnectindex"], (3, 0xcf65e))

    def test_names_are_distinct_from_sample_state(self):
        parser = control.C_SYMBOL_BINDINGS["script_parser"]
        loader = control.C_SYMBOL_BINDINGS["load_sound"]
        self.assertEqual(parser["_sound_names"], (3, 0x67478))
        self.assertEqual(parser["_sound_names"], loader["_sound_names"])
        self.assertNotIn("_sounds", parser)
        self.assertEqual(loader["_sounds"], (3, 0xbd9c8))
        self.assertEqual(control.GAME_BSS["_sounds"], (0xbd9c8, 500 * 13))
        self.assertEqual(control.GAME_BSS["_sound_flags"], (0xbcd5c, 500))
        self.assertEqual(control.GAME_BSS["_owners"], (0x7f3a0, 500 * 4 * 6))
        for name, bindings in control.C_SYMBOL_BINDINGS.items():
            for symbol in ("_sounds", "_owners", "_sound_flags"):
                if symbol in bindings:
                    with self.subTest(name=name, symbol=symbol):
                        self.assertEqual(bindings[symbol], (3, control.GAME_BSS[symbol][0]))

    def test_callback_uses_build_and_game_bases(self):
        callback = control.C_SYMBOL_BINDINGS["sound_callback"]
        self.assertEqual(callback["_hittype"], (3, control.GAME_BSS["_hittype"][0]))
        for name in ("sound_callback", "player_step_sound", "xyz_sound", "pan_3d_sound"):
            with self.subTest(unit=name):
                self.assertEqual(control.C_SYMBOL_BINDINGS[name]["_sectors"], (3, 0x20a068))
        self.assertEqual(game_layout.placements()["SOUNDCB"], (0x2c4ec, 355))
        self.assertEqual(game_layout.placements()["SNDLOCK"], (0x2c650, 39))
        game_layout.check_engine_data_imports()
        for symbol, wrong in (("_sectors", (3, 0x20a06c)), ("_sprites", (1, 0x191368))):
            with patch.dict(callback, {symbol: wrong}), self.assertRaisesRegex(
                    ValueError, "Wrong Build data target"):
                game_layout.check_engine_data_imports()
