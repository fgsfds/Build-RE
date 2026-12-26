"""Independent checks for the six inline bytes in both hunting slope tests."""
import unittest

import code_attribution as coverage


class HuntSlopeTests(unittest.TestCase):
    def test_callers(self):
        code = bytes(129) + bytes.fromhex("85c07902f7d8") + bytes(73)
        for name in ("leave_hunt_tracks", "leave_hunt_droppings"):
            text = coverage.attribution_source(name)
            with self.subTest(name=name):
                self.assertEqual(coverage.hunt_slope_inline_bytes(text, code), 6)
                for body, blob in ((text.replace("jns abs_done", "js abs_done"), code),
                                   (text + "\nklabs(a);", code),
                                   (text, code[1:] + b"\0"),
                                   (text, code[:129] + bytes(79)),
                                   (text, code[129:135] + code[6:])):
                    with self.assertRaises(ValueError):
                        coverage.hunt_slope_inline_bytes(body, blob)
