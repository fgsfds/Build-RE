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
        # The guarded instruction operands use a different external
        # numbering from NASM. Model the untouched fields separately.
        self.sites = ((0x3702, 3), (0x3717, 1),
                      (0x46bf, 3), (0x46ce, 2), (0x46dd, 1), (0x46e3, 1),
                      (0x46ed, 1), (0x46f3, 1), (0x4708, 3), (0x4720, 1), (0x4728, 1))
        self.fields = [Fixup(1, i * 4, 4, 9, 185 <= i < 424, (1, 2),
                             (0, 1) if i < 185 else (2, 1), 0) for i in range(1819)]
        # Opcode 2 now emits both address loads after MOVSX. Neither
        # operand belongs to its three-byte register guard.
        self.fields += [Fixup(1, p, 4, 9, False, (1, 2), (2, sym), 0)
                        for p, sym in ((0x222b, 3), (0x2239, 1))]
        self.fields += [Fixup(1, p, 4, 9, False, (1, 2), (2, sym), 0) for p, sym in self.sites]

    def place(self):
        return layout.place(self.name, self.code, self.fields, self.names, self.blob)

    def test_preserves_all_fields_across_sector_and_facing_guards(self):
        code, fields = self.place()
        self.assertEqual(len(code), len(self.code) - 1)
        self.assertEqual(fields[:-11], self.fields[:-11])
        sites = (0x3707, 0x3716, 0x46be, 0x46cd, 0x46dc, 0x46e2,
                 0x46ec, 0x46f2, 0x4707, 0x4721, 0x4727)
        self.assertEqual(fields[-11:], [replace(f, offset=p)
                                       for f, p in zip(self.fields[-11:], sites)])
        self.assertEqual([int.from_bytes(code[f.offset:f.offset + 4], "little", signed=True)
                          for f in fields[-11:]],
                         [-2, 0x218, -2, -2, 0x218, 0x218, 0x214, 0x214, -2, 0x218, 0x214])
        self.assertEqual(sum(len(after) for _, _, after, _, _ in self.parts), 134)
        delta = 0
        for at, before, after, _, _ in self.parts:
            self.assertEqual(code[at + delta:at + delta + len(after)], after)
            delta += len(after) - len(before)

    def test_sector_guard_moves_only_later_dispatch_targets(self):
        table = layout.SCRIPT_DISPATCH
        targets = (0x36ff, 0x371b, 0x46bc, len(self.code) - 1)
        original = list(targets) + [0x2226] * (table.size // 4 - len(targets))
        table.pack_into(self.code, 0, *original)
        code, _ = self.place()
        expected = (0x36ff, 0x371a, 0x46bb, len(code) - 1)
        self.assertEqual(table.unpack_from(code), expected + tuple(original[4:]))
        for target in (0x3700, 0x371a):
            original[-1] = target
            table.pack_into(self.code, 0, *original)
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "dispatch"):
                self.place()

    def test_weapon_load_cannot_own_a_player_operand(self):
        at, before, after, left, right = self.parts[0]
        self.assertEqual((at, len(before), len(after)), (0x2227, 3, 3))
        self.assertFalse(left or right)
        self.fields[-13] = replace(self.fields[-13], offset=at + 2)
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
        for idx in range(-11, 0):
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


@unittest.skipUnless(os.name == "nt", "requires the pinned Windows NASM")
class RasterLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from link_enginera import qualify_raster

        original = (control.INPUTS / "rides-again/enginera/A.OBJ").read_bytes()
        cls.text, cls.refs, labels, _ = qualify_raster(original, original)
        cls.offsets = {key: pos for pos, key in labels}

    def check_loop(self, name, size, guards, patches, digest, operands=()):
        from hashlib import sha256

        start = self.offsets[name + "_"]
        end = start + size
        self.assertNotIn(name, control.C_CODE_PATCHES)
        observed = [(pos - start, relative, key, addend)
                    for pos, relative, key, addend in self.refs if pos < end and pos + 4 > start]
        self.assertEqual(observed, [(after, False, symbol, addend)
                                   for _, after, _, symbol, addend in operands])
        self.assertEqual([t - start for _, _, key, t in self.refs
                          if key == "@segment:CODE" and start <= t < end], patches)
        target = bytearray(self.text[start:end])
        # A.OBJ identifies code operands by segment and addend. The
        # Watcom external symbol already includes the displacement.
        for _, after, key, symbol, addend in operands:
            if symbol == "@segment:CODE":
                self.assertEqual(control.C_SYMBOL_BINDINGS[name][key], [4, addend])
                self.assertEqual(int.from_bytes(target[after:after + 4], "little"), addend)
                target[after:after + 4] = bytes(4)
        if name == "tvlineasm1":
            self.assertEqual(target[14:16], bytes(2))
            self.assertEqual(control.C_SYMBOL_BINDINGS[name]["_tv_palette_patch"], [4, start + 31])
        elif name == "rhlineasm4":
            self.assertEqual(target[42:48], bytes(6))
        elif name == "rmhlineasm4":
            self.assertEqual(target[21:32], bytes(11))
            self.assertEqual(control.C_SYMBOL_BINDINGS[name]["_rm_dest_patch"], [4, start + 73])

        blob = layout.assemble(name, control.INPUTS / "nasm/nasm.exe")
        parts = layout.pairs(name, blob)
        # Reverse only the measured changes, preserving every compiler
        # instruction between them from A.OBJ. Hash the raw Watcom payload.
        code = bytearray()
        cursor = 0
        written = []
        for at, before, after, left, right in parts:
            self.assertTrue(before)
            self.assertGreaterEqual(at, len(code))
            pos = cursor + at - len(code)
            for origin, raw, part, column in ((at, before, left, 0), (pos, after, right, 1)):
                want = [(op[column] - origin, (2, op[2])) for op in operands
                        if origin <= op[column] < origin + len(raw)]
                self.assertEqual([(f.offset, f.target) for f in part], want)
            code.extend(target[cursor:pos])
            code.extend(before)
            cursor = pos + len(after)
            self.assertEqual(after, target[pos:cursor])
            if after:
                written.append((pos, cursor))
        code.extend(target[cursor:])
        self.assertEqual(written, guards)
        self.assertEqual(sha256(code).hexdigest(), digest)

        # External numbering is local to each object.
        names = [None] + [op[2] for op in reversed(operands)]
        fields = [Fixup(1, at, 4, 9, False, (1, 2), (2, names.index(key)), 0)
                  for at, _, key, _, _ in operands]
        expected = [replace(f, offset=op[1]) for f, op in zip(fields, operands)]
        self.assertEqual(layout.place(name, code, fields, names, blob), (target, expected))
        with self.assertRaises(ValueError):
            layout.place(name, code, fields, names + ["_unexpected"], blob)
        with self.assertRaisesRegex(ValueError, "fields"):
            extra = Fixup(1, 1, 4, 9, False, (1, 2), (0, 1), 0)
            layout.place(name, code, [extra] + fields, names, blob)
        for field in fields:
            changed = code.copy()
            changed[field.offset] ^= 1
            with self.assertRaisesRegex(ValueError, "operands"):
                layout.place(name, changed, fields, names, blob)
            wrong = names.copy()
            wrong[field.target[1]] = "_unexpected"
            with self.assertRaisesRegex(ValueError, "operands"):
                layout.place(name, code, fields, wrong, blob)
        for at, before, *_ in parts:
            for i in range(at, at + len(before)):
                changed = code.copy()
                changed[i] ^= 1
                is_field = any(f.offset <= i < f.offset + f.width for f in fields)
                message = "operands" if is_field else "encoding"
                with self.subTest(pos=i), self.assertRaisesRegex(ValueError, message):
                    layout.place(name, changed, fields, names, blob)

    def test_whole_columns_keep_writable_operands_and_reject_new_fields(self):
        self.check_loop(
            "vlineasm1", 39, [(12, 15), (24, 26), (27, 31), (33, 36)], [6, 17, 14, 14],
            "da4d085e1942c300ff35e7728ef2d4741023ea22171e531dcea06dba99e23225")
        self.check_loop(
            "mvlineasm1", 39, [(5, 8), (14, 20), (22, 24), (30, 36)], [26, 7],
            "9bfa75da13308ce84bc1976fb59e964a2d12a8c1449ebfe5f28fb1cb9714f398")

    def test_horizontal_steps_keep_order_and_zero_addends(self):
        self.check_loop(
            "prohlineasm4", 60, [(1, 7), (29, 37), (56, 58)], [33, 18, 25, 23, 3],
            "beedcee88ca0bafb5d880d63f53e2dadfba72ec3f19535d98b06a64dafe7d33c",
            ((46, 42, "_renderer_hline_xinc", "_asm1", 0),
             (52, 48, "_renderer_hline_yinc", "_asm2", 0)))

    def test_translucent_column_preserves_alignment_and_palette_patch(self):
        self.check_loop(
            "tvlineasm1", 60, [(1, 5), (12, 21), (27, 35), (37, 43), (43, 47), (54, 57)],
            [49, 20, 39, 30, 36, 30, 36, 31],
            "5bd85dd85afe15a6b5777e585152296968fd7c0e049e1f9d0eb7e093aa98f782",
            ((8, 8, "_tv_palette_patch", "@segment:CODE", 0x6af),))

    def test_masked_line_keeps_setup_order_and_destination_store(self):
        self.check_loop(
            "rmhlineasm4", 84, [(1, 6), (19, 32), (34, 54), (63, 77), (79, 82)],
            [36, 44, 50, 67, 56, 73],
            "40ffac423050d04312205e4bf534465db4ff1b8c870ba4c92edfc2616feaf6e0",
            ((23, 13, "_rm_dest_patch", "@segment:CODE", 0x16e9),))

    def test_slope_columns_keep_both_carry_operands_and_setup_order(self):
        self.check_loop(
            "slopevlin2", 90, [(1, 3), (3, 14), (20, 34), (40, 49), (55, 67), (75, 87)],
            [28, 57, 36, 69, 13, 48, 80, 7, 42],
            "a28e74c43b59044d2485a071465f64650930286d1326030832c7b1d6d4e3c3d2",
            ((31, 16, "_renderer_slope_x1", "_asm1", 0),
             (45, 22, "_renderer_slope_y1", "_asm2", 0),
             (97, 51, "_renderer_slope_x2", "_asm3", 0),
             (120, 63, "_renderer_slope_y2", "_asm4", 0)))

    def test_slab_groups_keep_all_eight_stride_and_palette_pairs(self):
        strides = [31, 65, 114, 163, 217, 277, 336, 376]
        palettes = [23, 54, 94, 155, 206, 257, 325, 368]
        self.check_loop(
            "drawslab", 385,
            [(0, 1), (4, 10), (10, 39), (39, 46), (48, 58), (60, 71),
             (76, 80), (80, 87), (89, 98), (110, 121), (123, 141),
             (141, 150), (153, 175), (175, 184), (185, 192), (192, 201),
             (204, 210), (212, 230), (230, 240), (240, 243), (243, 252),
             (255, 261), (273, 300), (304, 311), (311, 320), (323, 329),
             (331, 349), (349, 354), (354, 361), (363, 383), (383, 385)],
            strides + palettes,
            "17ceec8e3b5fd99ee1d7df28cea6911fff03ea526f3cce9b2e5b421f28c31077")

    def test_stretch_groups_keep_all_four_fractional_steps_in_order(self):
        self.check_loop(
            "stretchhline", 121,
            [(1, 6), (15, 17), (31, 35), (37, 39), (61, 63), (65, 73),
             (75, 83), (89, 95), (97, 99), (101, 109), (113, 115), (117, 119)],
            [67, 77, 91, 103],
            "121ba1348db0130cab664c29519d1160186a33dcd52b33eac114d64af9159f20",
            ((77, 40, "_stretch_low_1", "@segment:CODE", 0x1a24),
             (82, 45, "_stretch_low_2", "@segment:CODE", 0x1a2e),
             (87, 50, "_stretch_low_3", "@segment:CODE", 0x1a3c),
             (92, 55, "_stretch_low_4", "@segment:CODE", 0x1a48)))

    def test_rotating_line_keeps_five_stages_and_both_store_offsets(self):
        x_steps = [111, 139, 186, 214, 52]
        y_steps = [119, 155, 194, 230, 60]
        integer_steps = [125, 161, 200, 236, 66]
        palettes = [147, 173, 222, 248, 72]
        heights = [131, 167, 206, 242, 78]
        self.check_loop(
            "rhlineasm4", 271,
            [(1, 10), (32, 48), (48, 76), (82, 90), (91, 99), (101, 107),
             (107, 129), (137, 165), (171, 177), (182, 204), (212, 240),
             (246, 252), (254, 260), (263, 269)],
            x_steps + y_steps + integer_steps + palettes + heights + [256, 84],
            "a786403cb62db6e597d94747ab2395bafe863d721741c1b700f1ad8e0ef06fbb",
            ((27, 17, "_rotate_quad_patch", "@segment:CODE", 0x1670),
             (36, 26, "_rotate_tail_patch", "@segment:CODE", 0x15c4)))
