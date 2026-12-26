"""The input timer branches to the quit loop in the same Watcom object."""
from dataclasses import replace
import struct
import unittest

from omf_fixups import Fixup
import verify_control as control

BRANCHES = ((25, 0x8f), (38, 0x84), (62, 0x8d), (115, 0x8f),
            (657, 0x8e), (674, 0x8c), (1856, 0x8c), (2724, 0x8c), (2823, 0x8d))


class InputTimerContextTests(unittest.TestCase):
    def timer(self):
        code = bytearray(3875)
        for offset, opcode in BRANCHES:
            struct.pack_into("<BBi", code, offset, 0x0f, opcode, 129 - (4056 + offset + 6))
        return code

    def test_all_nine_original_returns_pass_unchanged(self):
        code = self.timer()
        original = bytes(code)
        fields = []
        control.check_timer_returns(code, fields)
        self.assertEqual(code, original)
        self.assertEqual(fields, [])
        self.assertNotIn("timer_restore_", control.C_SYMBOL_BINDINGS["game_input_timer"])

    def test_rejects_opcode_destination_or_overlapping_relocation(self):
        for offset, _ in BRANCHES:
            for kind in ("opcode", "destination", "relocation"):
                with self.subTest(offset=offset, kind=kind):
                    code = self.timer()
                    fields = []
                    if kind == "relocation":
                        fields.append(Fixup(1, offset + 2, 4, 9, True, (1, 2), (2, 1), 0))
                    else:
                        code[offset + (1 if kind == "opcode" else 2)] ^= 1
                    with self.assertRaisesRegex(ValueError, "shared epilogue"):
                        control.check_timer_returns(code, fields)

    def test_all_three_entries_share_only_the_real_include_chain(self):
        names = control.NETWORK_UNITS
        paths = [control.ROOT / "src" / (name + ".c") for name in names]
        options = {name: control.compiler_flags(name) for name in names}
        files = {name: control.C_COMPILE_INCLUDE_FILES.get(name, ()) for name in names}
        shared = control.shared_c_objects
        self.assertEqual(shared(paths, options, files),
                         {"quit_wait": "game_input_timer", "get_packets": "game_input_timer"})
        self.assertEqual(shared(paths[:2], options, files), {})
        options["get_packets"].append("/os")
        self.assertEqual(shared(paths, options, files), {"quit_wait": "game_input_timer"})
        options["get_packets"].pop()
        files["game_input_timer"] = files["game_input_timer"][:-1]
        self.assertEqual(shared(paths, options, files), {})

    def test_rejects_shifted_entries_alignment_and_malformed_fields(self):
        prefix = bytearray(4056)
        prefix[-1] = 0x90
        code = prefix + self.timer()
        labels = [(1, 0, "quit_wait_"), (1, 140, "get_packets_"), (1, 4056, "game_input_timer_")]

        def check(data=code, entries=labels, fields=()):
            control.split_network_context("game_input_timer", data, fields, [None, "get_packets_"],
                                          [None, {"cls": "CODE"}], entries)

        for i, (seg, offset, name) in enumerate(labels):
            moved = labels.copy()
            moved[i] = seg, offset + 1, name
            with self.assertRaisesRegex(ValueError, "unit layout"):
                check(entries=moved)
        with self.assertRaisesRegex(ValueError, "unit layout"):
            check(code[:-1])
        shifted = code.copy()
        shifted[4055] = 0
        with self.assertRaisesRegex(ValueError, "unit layout"):
            check(shifted)

        fix = Fixup(1, 4106, 4, 9, True, (1, 2), (2, 1), 0)
        for bad in (replace(fix, segment=2), replace(fix, target=(0, 1)),
                    replace(fix, target=(2, 2)), replace(fix, width=2),
                    replace(fix, frame=(5, None)), replace(fix, displacement=1),
                    *(replace(fix, offset=i) for i in (-1, 136, 138, 4052, 4055, len(code) - 3))):
            with self.subTest(field=bad), self.assertRaisesRegex(ValueError, "unit relocation"):
                check(fields=[bad])
        # Valid timer metadata alone must not allow a missing receiver or quit loop.
        with self.assertRaisesRegex(ValueError, "Packet receiver optimizer context"):
            check(fields=[fix])


if __name__ == "__main__":
    unittest.main()
