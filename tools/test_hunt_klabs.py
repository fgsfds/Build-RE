"""Check inline attribution independently of the full executable."""
import unittest

import code_attribution as coverage
import verify_control as control


class HuntKlabsTests(unittest.TestCase):
    def test_callers(self):
        layouts = {
            "leave_hunt_tracks": (208, 129),
            "leave_hunt_droppings": (208, 129),
            "is_upwind_of_player": (166, 140),
            "is_upwind_of_sprite": (154, 127),
            "render_hunt_status": (620, 118),
        }
        self.assertEqual(set(control.HUNT_ABS_UNITS), set(layouts))
        self.assertEqual(coverage.HUNT_KLABS, layouts)
        helper = bytes.fromhex("85c07902f7d8")
        for name, (size, offset) in layouts.items():
            text = coverage.attribution_source(name)
            code = bytes(offset) + helper + bytes(size - offset - len(helper))
            with self.subTest(name=name):
                self.assertEqual(coverage.hunt_klabs_bytes(name, text, code), 6)
                for body, blob in ((text.replace("jns abs_done", "js abs_done"), code),
                                   (text.replace("value [eax]", "value [edx]"), code),
                                   (text + "\nklabs(a);", code),
                                   (text, code[1:] + b"\0"),
                                   (text, bytes(size)),
                                   (text, helper + code[6:]),
                                   (text, code + b"\0")):
                    with self.assertRaises(ValueError):
                        coverage.hunt_klabs_bytes(name, body, blob)
