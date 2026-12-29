"""Check inline attribution independently of the full executable."""
import unittest

import code_attribution as coverage
import verify_control as control


class HuntKlabsTests(unittest.TestCase):
    def test_callers(self):
        layouts = {
            "get_inc_angle": (83, (21,)),
            "play_sound": (600, (167,)),
            "player_step_sound": (953, (768, 787, 891, 910)),
            "footstep_sound": (1324, (50, 69)),
            "player_touched_sprite": (178, (121, 140)),
            "aim_at_nearest_bait": (585, (192, 216, 299, 323, 368, 392)),
            "leave_hunt_tracks": (208, (129,)),
            "leave_hunt_droppings": (208, (129,)),
            "is_upwind_of_player": (166, (140,)),
            "is_upwind_of_sprite": (154, (127,)),
            "render_hunt_status": (620, (118,)),
        }
        extra = {"get_inc_angle", "play_sound", "player_step_sound",
                 "footstep_sound", "player_touched_sprite"}
        self.assertEqual(set(control.HUNT_ABS_UNITS) | extra, set(layouts))
        self.assertEqual(coverage.HUNT_KLABS, layouts)
        helper = bytes.fromhex("85c07902f7d8")
        for name, (size, offsets) in layouts.items():
            text = coverage.attribution_source(name)
            code = bytearray(size)
            for offset in offsets:
                code[offset:offset + len(helper)] = helper
            code = bytes(code)
            with self.subTest(name=name):
                self.assertEqual(coverage.hunt_klabs_bytes(name, text, code), 6 * len(offsets))
                for offset in offsets:
                    moved = code[:offset] + b"\0" + helper + code[offset + len(helper) + 1:]
                    with self.assertRaises(ValueError):
                        coverage.hunt_klabs_bytes(name, text, moved)
                for body, blob in ((text.replace("jns abs_done", "js abs_done"), code),
                                   (text.replace("value [eax]", "value [edx]"), code),
                                   (text + "\nklabs(a);", code),
                                   (text, code[1:] + b"\0"),
                                   (text, bytes(size)),
                                   (text, helper + code[6:]),
                                   (text, code + b"\0")):
                    with self.assertRaises(ValueError):
                        coverage.hunt_klabs_bytes(name, body, blob)
