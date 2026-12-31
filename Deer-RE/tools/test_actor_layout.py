"""Keep both NASM alternatives tied to the original Watcom operands."""
from dataclasses import replace
import os
import unittest
from unittest.mock import patch

import actor_layout as layout
from omf_fixups import Fixup, read_fixups
import verify_control as control


class LayoutSourceTests(unittest.TestCase):
    def test_alternatives_do_not_own_a_standalone_code_span(self):
        providers = {name for name, *_ in control.CODE}
        for declaration in layout.LAYOUTS.values():
            self.assertNotIn(declaration.source.removesuffix(".asm"), providers)


@unittest.skipUnless(os.name == "nt", "requires the pinned Windows NASM")
class ActorLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blob = layout.assemble("move_actor", control.INPUTS / "nasm/nasm.exe")
        cls.parts = layout.pairs("move_actor", cls.blob)

    def setUp(self):
        self.code = bytearray(3237)
        self.names = [None, "_players", "_sintable", "_g_p", "_rdnk_friction"]
        for at, before, _, _, _ in self.parts:
            self.code[at:at + len(before)] = before
        # Deliberately number the externals differently from the NASM object.
        self.fields = [Fixup(1, at, 4, 9, False, (1, 2), (2, name), 0)
                       for at, name in ((0x335, 2), (0x8a7, 3), (0x8b6, 1),
                                        (0x8bc, 4), (0x8c2, 1))]
        # Exercise both kinds of unaffected references beyond the resized spans.
        self.fields.extend(Fixup(1, 0x900 + 4 * i, 4, 9, i < 27, (1, 2), (2, 1), 0)
                           for i in range(192))

    def place(self):
        return layout.place("move_actor", self.code, self.fields, self.names, self.blob)

    def test_all_operands_and_addends_survive_in_order(self):
        code, fields = self.place()
        self.assertEqual(len(code), 3240)
        self.assertEqual([f.offset for f in fields[:5]], [0x333, 0x8a4, 0x8b3, 0x8b8, 0x8be])
        self.assertEqual(fields[5:], [replace(f, offset=f.offset + 3) for f in self.fields[5:]])
        self.assertEqual([replace(f, offset=g.offset) for f, g in zip(fields, self.fields)],
                         self.fields)
        self.assertEqual([int.from_bytes(code[f.offset:f.offset + 4], "little", signed=True)
                          for f in fields[:5]], [-2, -2, 0x24c, 0, 0x250])

    def test_rejects_unexpected_compiler_encodings(self):
        for at, before, _, _, _ in self.parts:
            for i in range(at, at + len(before)):
                with self.subTest(at=i), self.assertRaisesRegex(ValueError, "encoding"):
                    self.code[i] ^= 1
                    try:
                        self.place()
                    finally:
                        self.code[i] ^= 1

    def test_rejects_changed_frame_target_order_or_location(self):
        saved = self.fields[0]
        for edit in (dict(frame=(1, 1)), dict(displacement=1), dict(target=(2, 1)),
                     dict(offset=0x334), dict(offset=0x320), dict(relative=True)):
            self.fields[0] = replace(saved, **edit)
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                self.place()
        self.fields[0] = saved
        self.fields.reverse()
        with self.assertRaisesRegex(ValueError, "fields"):
            self.place()

    def test_rejects_changed_assembly_operand(self):
        fields = read_fixups(self.blob)
        fields[1] = replace(fields[1], target=fields[2].target)
        with patch.object(layout, "read_fixups", return_value=fields):
            with self.assertRaisesRegex(ValueError, "layout operand"):
                self.place()


@unittest.skipUnless(os.name == "nt", "requires the pinned Windows NASM")
class ScriptActorLayoutTests(unittest.TestCase):
    name = "script_execute"

    @classmethod
    def setUpClass(cls):
        cls.blob = layout.assemble(cls.name, control.INPUTS / "nasm/nasm.exe")
        cls.parts = layout.pairs(cls.name, cls.blob)

    def setUp(self):
        self.code = bytearray(23054)
        for at, before, _, _, _ in self.parts:
            self.code[at:at + len(before)] = before
        self.names = [None, "_players", "_otherp", "_g_p"]
        # The nine changing instruction operands use a different external
        # numbering from NASM. Model the untouched fields separately.
        self.sites = ((0x46bf, 3), (0x46ce, 2), (0x46dd, 1), (0x46e3, 1),
                      (0x46ed, 1), (0x46f3, 1), (0x4708, 3), (0x4720, 1), (0x4728, 1))
        self.fields = [Fixup(1, i * 4, 4, 9, 185 <= i < 424, (1, 2),
                             (0, 1) if i < 185 else (2, 1), 0) for i in range(1821)]
        # Opcode 2 now emits both address loads after MOVSX. Neither
        # operand belongs to its three-byte register guard.
        self.fields += [Fixup(1, p, 4, 9, False, (1, 2), (2, sym), 0)
                        for p, sym in ((0x222b, 3), (0x2239, 1))]
        self.fields += [Fixup(1, p, 4, 9, False, (1, 2), (2, sym), 0) for p, sym in self.sites]

    def place(self):
        return layout.place(self.name, self.code, self.fields, self.names, self.blob)

    def test_preserves_all_fields_and_only_moves_the_player_y_site(self):
        code, fields = self.place()
        self.assertEqual(len(code), len(self.code))
        self.assertEqual(fields, [replace(f, offset=0x4722) if f.offset == 0x4720 else f
                                  for f in self.fields])
        self.assertEqual([int.from_bytes(code[f.offset:f.offset + 4], "little", signed=True)
                          for f in fields[-9:]],
                         [-2, -2, 0x218, 0x218, 0x214, 0x214, -2, 0x218, 0x214])
        self.assertEqual(sum(len(after) for _, _, after, _, _ in self.parts), 108)
        for at, before, after, _, _ in self.parts:
            self.assertEqual(len(before), len(after))
            self.assertEqual(code[at:at + len(before)], after)

    def test_weapon_load_cannot_own_a_player_operand(self):
        at, before, after, left, right = self.parts[0]
        self.assertEqual((at, len(before), len(after)), (0x2227, 3, 3))
        self.assertFalse(left or right)
        self.fields[-11] = replace(self.fields[-11], offset=at + 2)
        with self.assertRaisesRegex(ValueError, "operands"):
            self.place()

    def test_rejects_each_wrong_register_or_addend(self):
        for at, before, _, _, _ in self.parts:
            for pos in range(at, at + len(before)):
                self.code[pos] ^= 1
                with self.subTest(pos=pos), self.assertRaisesRegex(ValueError, "encoding"):
                    self.place()
                self.code[pos] ^= 1

    def test_rejects_rebound_or_moved_operand(self):
        for idx in range(-9, 0):
            saved = self.fields[idx]
            for edit in (dict(target=(2, 1 + saved.target[1] % 3)), dict(offset=saved.offset - 1),
                         dict(relative=True), dict(displacement=-1), dict(frame=(1, 1))):
                self.fields[idx] = replace(saved, **edit)
                with self.subTest(idx=idx, edit=edit), self.assertRaises(ValueError):
                    self.place()
            self.fields[idx] = saved
        self.fields[0] = replace(self.fields[0], target=(2, 1))
        with self.assertRaisesRegex(ValueError, "fields"):
            self.place()
