"""Full engine objects, array relocations and independent code references."""

from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_c
import omf_leaf as omf
import qualify_c as qc
from test_c_note_field import module


class EngineModules(unittest.TestCase):

    def test_tekwar_and_witchaven_publics(self):
        """Check the three unbound ENGINE.OBJ bodies and our renamed operands."""
        from verify import TARGETS
        cases = {
            "insertsprite_": ("sprite_lists", "lot7p_link_sprite_", 21, "df7cbd15e13c0f1e6419ce1ae35705c341de787843bf8c77e544a5a7cf8c0fd3",
                              [(7, "rel32", "lot7p_insert_status_", 0), (15, "rel32", "lot7p_insert_sector_", 0)]),
            "deletesprite_": ("sprite_lists", "lot7p_unlink_sprite_", 20, "0b5baeaad49a5e8296c3940013a5f2898c2d20b6160c7eb9d37c408d3853e63e",
                              [(7, "rel32", "lot7p_remove_status_", 0), (14, "rel32", "lot7p_remove_sector_", 0)]),
            "krand_": ("screen_text_and_projection", "lot7p_next_random_", 32, "3c21758d2f2e85372c241ef59653a422a79e936e513432bcba6dbc1aee5541b8",
                       [(3, "abs32", "_lot7p_engine_seed", 0), (26, "abs32", "_lot7p_engine_seed", 0)]),
        }
        plan = json.loads((Path(omf.__file__).parent / "capstone_build.json").read_bytes())
        self.assertEqual(plan["publics"]["shared/ENGINE.OBJ"], list(cases))
        self.assertEqual({item["sha256"] for item in plan["images"].values()},
                         {digest for (_, name), digest in TARGETS.items() if name.endswith(".DAT")})
        for name, (stem, local, size, digest, expected) in cases.items():
            with self.subTest(public=name):
                first, = [public for public, source in omf.ENGINE_PUBLICS.items() if source == stem]
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                fragment = build_c.extract_compiled(module(omf.engine_record_shape(first)), entry)
                exports = omf.ENGINE_EXPORTS[stem]
                start = exports[local]
                end = min((n for n in exports.values() if n > start), default=len(fragment))
                self.assertEqual(end - start, size)
                self.assertEqual(sha256(fragment.data[start:end]).hexdigest(), digest)
                fields = [(f.offset-start, f.kind, f.symbol, f.symbol_addend)
                          for f in fragment.bindings if start-3 <= f.offset < end]
                self.assertEqual(fields, expected)

    def test_exact_omf_order_and_external_names(self):
        self.assertEqual(set(omf.ENGINE_MODULES) | set(omf.ENGINE_FLAT_UNITS), set(qc.ENGINE_SPANS))
        for public, stem in omf.ENGINE_PUBLICS.items():
            with self.subTest(stem=stem):
                entry = build_c.REPLACEMENTS[f"src/game/{stem}.asm"]
                flags = ("-4r", "-mf", "-s") + (("-oa",) if stem in ("clip_move", "clip_trace") else ())
                self.assertEqual(build_c.PROFILE_FLAGS[entry["profile"]], flags)
                shape = omf.engine_record_shape(public)
                raw = module(shape)
                fragment = build_c.extract_compiled(raw, entry)
                mixed = stem in qc.ENGINE_RETURNS or stem in qc.ENGINE_TRANSFERS
                self.assertIs(type(fragment), omf.EngineExitFragment if mixed else omf.EngineFragment)
                self.assertEqual(omf.template_bytes(fragment), omf.ENGINE_MODULES[stem][0])
                inline = {"sector_and_input": 43, "initialize_art": 4, "install_serial_vectors": 2,
                          "setup_effect_palette": 7, "angle_and_sqrt": 71, "engine_shutdown": 3,
                          "setup_copy_display": 27, "set_vesa_mode": 8,
                          "setup_display": 48, "copy_display_buffer": 59, "measure_retrace": 94,
                          "project_wall_span": 131, "clip_trace": 47, "clip_move": 56,
                          "draw_rooms": 35,
                          "load_map_file": 7, "save_map_file": 3,
                          "dos_memory_and_interrupt": 7, "serial_init_and_ipx_shutdown": 21,
                          "ipx_init": 8, "serial_shutdown": 7, "send_game_packet": 1,
                          "communications_interrupts": 6, "can_see": 3, "draw_number": 3,
                          "screen_capture": 18, "draw_atlas_text": 25,
                          "draw_planar_text": 71, "screen_text_and_projection": 24,
                          "draw_vga_line": 130, "draw_map_grid": 138, "vga_modes": 132, "view_window": 27,
                          "draw_translucent_pass": 4}.get(stem, 0)
                self.assertEqual(build_c.c_byte_kinds(entry).count(1), len(fragment) - inline)
                self.assertEqual(build_c.c_byte_kinds(entry).count(3), inline)
                for index, (tag, data) in enumerate(shape):
                    if tag not in (0x91, 0x99, 0x8c, 0xa1, 0x9d):
                        continue
                    changed = shape.copy()
                    changed[index] = (tag, data[:-1] + bytes([data[-1] ^ 1]))
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(module(changed), entry)
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(raw, dict(entry, symbol="unknown_"))
                if not fragment.bindings:
                    self.assertEqual(stem, "measure_retrace")
                    self.assertFalse({"abs32", "mixed32"}.intersection(entry))
                    self.assertEqual(fragment.bind(["-DCODE_BASE=1"]), fragment.data)
                    for args in ([], ["-DCODE_BASE=0"], ["-DCODE_BASE=1", "-DADDRESS=2"]):
                        with self.assertRaises(ValueError):
                            fragment.bind(args)
                    continue
                for field, value in (("target_source", "wrong.asm"), ("define", "OTHER"),
                                     ("symbol", "other"), ("offset", 0.25)):
                    wrong = deepcopy(entry)
                    wrong["mixed32" if mixed else "abs32"][0][field] = value
                    with self.assertRaises(ValueError):
                        build_c.extract_compiled(raw, wrong)

    def test_clip_move_geometry_and_return(self):
        stem = "clip_move"
        entry = build_c.engine_entry(stem)
        source = (build_c.ROOT / entry["source"]).read_bytes()
        build_c.validate_inline_assembly(entry, source)
        for instruction in (b"bsr ecx, eax", b"add esp,52", b"aborts parm [eax]"):
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(instruction, b"nop"))
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
        self.assertEqual(entry["inline_ranges"], [[278, 53], [833, 3]])
        root = omf.ENGINE_MODULES["angle_and_sqrt"][0][233:286]
        self.assertEqual(fragment.data[278:331], root)
        self.assertEqual(fragment.data[833:837], bytes.fromhex("83c434e9"))
        args = ["-DSECTOR_QUEUE=92036", "-DSECTOR_COUNT=968134"]
        code = fragment.bind(args)
        with self.assertRaises(ValueError):
            fragment.bind([args[0], "-DSECTOR_COUNT=968136"])
        for sites, value in (((297, 320), 92036 + 0x51bf0), ((449, 659), 92036 + 0xe68),
                             ((638,), 92036 - 0x2400), ((707, 736), 92036),
                             ((752,), 968134 - 44), ((807,), 968134)):
            for site in sites:
                self.assertEqual(int.from_bytes(code[site:site+4], "little"), value)
        for site, target in ((125, 841), (212, 841+2274+351), (592, 841+2274),
                             (724, -0x4cc3), (786, -0x4cc3), (837, -0x323)):
            self.assertEqual(site + 4 + int.from_bytes(code[site:site+4], "little", signed=True), target)

    def test_clip_move_callers_check_player_sprite_and_stack_ownership(self):
        key = ("retail-1.00", "LTART000.DAT")
        blob = bytearray(0x6000)
        pages = [[] for _ in range(6)]
        start = 0x5000
        owners = {("prologue_player", 5959): 0, ("sprite_movement", 372): 0x2000,
                  ("near_tag", 1535): start - 0x323 - 1529}

        def pointer(site, opcode, value, width):
            blob[site-len(opcode):site] = opcode
            blob[site:site+4] = value.to_bytes(4, "little")
            pages[site//4096].append((site % 4096, 2, value, width))

        sprite = 0x2000 + 242
        for call in (444, 861, sprite):
            blob[call:call+5] = b"\xe8" + (start-call-5).to_bytes(4, "little")
        for call in (444, 861):
            pointer(call - 4, b"\x05", 0x4f9c, 2)
            pointer(call - 11, b"\xba", 0x4fac, 2)
            pointer(call - 18, b"\xbb", 0x4fbc, 2)
        pointer(444 - 26, b"\x81\xc1", 0x8dc4, 2)
        pointer(861 - 25, b"\xb9", 0x8dc4, 2)
        pointer(sprite - 17, b"\xb8", 0x9b494, 4)
        blob[sprite-13:sprite] = bytes.fromhex("01f08d50048d5c241c8d4c2424")
        tail = start - 0x323
        blob[tail:tail+6] = bytes.fromhex("5d5f5ec21800")

        def check(data):
            qc.clip_move_callers(data, pages, 0, lambda name, size: owners[name, size], key, start)

        check(blob)
        for site in (418, 426, 433, 440, 445, 836, 862, sprite-17, sprite-5, sprite-1, sprite+1, tail+4):
            bad = blob.copy()
            bad[site] ^= 4
            with self.assertRaises(ValueError, msg=site):
                check(bad)
        pages[0].pop()
        with self.assertRaises(ValueError):
            check(blob)

    def test_clip_arrays_and_inline_operations(self):
        stem = "clip_trace"
        unit = build_c.engine_entry(stem)
        source = (build_c.ROOT / unit["source"]).read_bytes()
        build_c.validate_inline_assembly(unit, source)
        for op in (b"neg eax", b"idiv ecx", b"add esp,52", b"aborts parm []", b"aborts parm [eax]"):
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(unit, source.replace(op, b"nop"))
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
        self.assertEqual(omf.ENGINE_EXPORTS[stem], {"lot7p_nudge_from_clip_line_": 0,
                                                    "lot7p_trace_clip_lines_": 351})
        self.assertEqual([fragment.data[i:i+n].hex() for i, n in unit["inline_ranges"]],
                         ["09c07902f7d8"] * 2 + ["f7ebf7f9"] * 2 + ["09c07902f7d8"] * 4 + ["83c434"])
        self.assertEqual(fragment.data[354:357], bytes.fromhex("83ec34"))
        args = ["-DSECTOR_QUEUE=92036", "-DSECTOR_COUNT=968134"]
        code = fragment.bind(args)
        bases = {"clip_x1": 83844, "clip_x2": 85892, "clip_y1": 87940, "clip_y2": 89988,
                 "clip_count": 968100}
        self.assertEqual(len(qc.ENGINE_SPANS[stem][2]), 27)
        for site, name, addend in qc.ENGINE_SPANS[stem][2]:
            self.assertEqual(addend, 0)
            self.assertEqual(int.from_bytes(code[site:site+4], "little"), bases[name])
        for bad in (args[1:], args[:1], args * 2, [args[0], "-DSECTOR_COUNT=968136"]):
            with self.assertRaises(ValueError):
                fragment.bind(bad)

    def test_clip_entries_stack_arguments_and_shared_returns(self):
        stem = "clip_trace"
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
        start = 0xa000
        move = start - 841 - 2274
        planes, columns = start - 0x9556, start - 0x8a63
        owners = {("clip_move", 841): move, ("draw_flat_planes", 2148): planes - 2140,
                  ("draw_wall_columns", 2801): columns - 2795}
        code = bytearray(start) + fragment.bind(["-DSECTOR_QUEUE=92036", "-DSECTOR_COUNT=968134"])
        code[planes:planes+8] = bytes.fromhex("83c4105d5f5e59c3")
        code[columns:columns+6] = bytes.fromhex("5d5f5ec20800")
        code[move+581:move+591] = bytes.fromhex("8d44241c8d54241889cb")
        code[move+183:move+211] = bytes.fromhex("8d442410508d442418508b54240c8b128b4424108b008b5c244c89e9")
        for site, target in ((move + 591, start), (move + 211, start + 351)):
            code[site:site+5] = b"\xe8" + (target-site-5).to_bytes(4, "little")

        def check(blob):
            return qc.movement_edges(blob, [[] for _ in range(11)], 0,
                                     lambda name, size: owners[name, size], qc.DOS_ORDER[0],
                                     stem, start, fragment)

        self.assertEqual([edge["code_offset"] for edge in check(code)], [planes, columns])
        for pos in (move+191, move+212, move+584, move+592, start+261, start+262, start+934,
                    planes+2, planes+6, columns+4):
            bad = code.copy()
            bad[pos] ^= 4
            with self.assertRaises(ValueError, msg=pos):
                check(bad)

    def test_wall_projection_state_and_shared_return(self):
        stem = "project_wall_span"
        entry = build_c.engine_entry(stem)
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
        root = omf.ENGINE_MODULES["angle_and_sqrt"][0][233:286]
        self.assertEqual([fragment.data[i:i+n].hex() for i, n in entry["inline_ranges"]],
                         [root.hex(), "09c07902f7d8"] + ["f7eb9689d3f7ef01f011da0fadd0"] * 4 +
                         ["f7ebf7f9"] * 4)
        source = (build_c.ROOT / entry["source"]).read_bytes()
        headers = [(build_c.ROOT / h).read_bytes() for h in entry["headers"]]
        build_c.validate_inline_assembly(entry, source, headers)
        for op in (b"idiv ecx", b"adc edx,ebx", b"bsr ecx, eax", b"jns short nonneg"):
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(op, b"nop"), headers)
        fields = qc.ENGINE_SPANS[stem][2]
        self.assertEqual([a for _, name, a in fields if name == "walls"], [0, 4, 8, 0, 4, 20, 10])
        self.assertEqual([(e[0], e[-1]) for e in qc.ENGINE_TRANSFERS[stem]], [(468, 1128), (1024, 1128)])
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for unit in manifest["assemblies"]:
            if unit["source"] != "src/game/project_wall_span.asm":
                continue
            args = unit["defines"]
            for name in ("WALL_POINT2", "WALL_FLAGS", "WALL_NEXT_SECTOR", "VIEW_X", "SECTOR_STACK",
                         "SCAN_LEFT_DEPTH", "SCAN_RIGHT_VIEW_DEPTH", "SQRT_TABLE", "PROJECT_WALL_RETURN"):
                with self.assertRaises(ValueError, msg=name):
                    fragment.bind([f"-D{name}=0" if arg.startswith(f"-D{name}=") else arg for arg in args])

    def test_room_scratch_tables_and_draw_calls(self):
        stem = "draw_rooms"
        entry = build_c.engine_entry(stem)
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
        self.assertEqual([fragment.data[i:i+n].hex() for i, n in entry["inline_ranges"]],
                         ["f7eb0fadd0"] * 5 + ["f3ab", "f3a5", "f3a5", "f3ab", "f3ab"])
        source = (build_c.ROOT / entry["source"]).read_bytes()
        build_c.validate_inline_assembly(entry, source)
        for op in (b"rep stosd", b"rep movsd", b"imul ebx"):
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(op, b"nop"))
        fields = qc.ENGINE_SPANS[stem][2]
        self.assertEqual([a for _, name, a in fields if name == "input_state"], [42, 54, 26, 27, 26, 27])
        self.assertEqual([a for _, name, a in fields if name == "shade_tables"], [56, 60])
        self.assertEqual([i for i, name, _ in fields if name == "effect_remap"], [651, 661, 696, 706, 730, 754, 765])
        scratch = qc.ENGINE_STATE["effect_remap"]
        self.assertEqual(scratch[2], 4096)
        self.assertEqual(scratch[1] + scratch[2], qc.ENGINE_STATE["tile_archive"][1])
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for unit in manifest["assemblies"]:
            if unit["source"] != "src/game/draw_rooms.asm":
                continue
            args = unit["defines"]
            for name in ("FORWARD_DRAW_TABLE", "VIEW_ANGLE", "INITIAL_UPPER_Y", "SECTOR_COUNT", "SCAN_WALL",
                         "RIGHT_SHIFT_KEY", "GROUP_COMPARED", "COMPARE_WALL_GROUPS", "PATCH_DRAW_TABLE"):
                with self.assertRaises(ValueError, msg=name):
                    fragment.bind([f"-D{name}=0" if arg.startswith(f"-D{name}=") else arg for arg in args])

    def test_planar_vga_and_viewport_inline_ranges(self):
        scale = "f7eb0fadd0"
        color = "66bace0366c1e00866ef"
        span = ("8a0789c8c1e90288078847508887a00000008887f000000081c740010000e2e7"
                "89c183e1037407880783c750e2f9")
        clear = color + "66b808ff66efc1e90581c700000a00f3ab"
        pixel = "6689f980e10780f107b401d2e466bace03b00866efc1ef038a8700000a00888700000a00"
        line = ([color, "ee", "ee", "89fea483c74f83c64fe2f7", "ee"] + ["ee", "31c08a07", "8807"] * 2
                + ["ee", "89c8c1e902f3ab89c183e103f3aa89f8", pixel, pixel, "83c424"])
        grid = [scale, scale, color, "ee", scale, scale, "ee", span, "ee", span, scale, scale, "83c420"]
        crtc = ["ee"] * 3 + ["ec", "ee", "ee", "ec", "ee"]
        modes = ["cd10"] + ["ee"] * 6 + [clear, "cd10"] + crtc + ["ee"] * 6 + [clear] * 3
        view = ["83c408"] + ["89c2c1fa1f0fa5c2d3e0f7fb"] * 2
        for stem, exports, instructions, change in (
                ("draw_vga_line", [0], line, b"loop column"),
                ("draw_map_grid", [0], grid, b"loop group4"),
                ("vga_modes", [0, 181, 490], modes, b"rep stosd"),
                ("view_window", [0, 191, 434], view, b"idiv ebx")):
            entry = build_c.engine_entry(stem)
            code, _ = omf.ENGINE_MODULES[stem]
            self.assertEqual(list(omf.ENGINE_EXPORTS[stem].values()), exports)
            self.assertEqual([code[o:o+n].hex() for o, n in entry["inline_ranges"]], instructions)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, source)
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(change, b"nop"))

    def test_line_register_hints_and_distinct_video_arguments(self):
        stem = "draw_vga_line"
        jump, = qc.ENGINE_TRANSFERS[stem]
        self.assertEqual(jump, (1456, b"\xe9", "return_grid", "RETURN_SAVED", "timing_and_box_test", 365, 359))
        args = ["-DSCREEN_HEIGHT=12340", "-DVIDEO_OFFSET=12344"]
        self.assertEqual(omf.engine_anchors(stem, args), {"MAP_VERSION": 12340 + 0x5a4})
        for wrong in (args[:-1], args + args, [args[0], "-DVIDEO_OFFSET=12348"]):
            with self.assertRaises(ValueError):
                omf.engine_anchors(stem, wrong)
        entry = build_c.engine_entry(stem)
        source = (build_c.ROOT / entry["source"]).read_bytes()
        for extra in (b'"nop" parm nomemory', b'parm nomemory "mov edi,esi"', b"parm nomemory_extra"):
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(b"parm nomemory", extra))

    def test_keyboard_consumers_timer_calls_and_shared_return(self):
        for key in qc.DOS_ORDER:
            start, timer, five = 626, 0, 0x8200
            six = start + 0x7176
            consumer = 0x9100
            base = qc.MAP_LOAD_LAYOUT[key][6]
            code, pages = bytearray(0x15000), [[] for _ in range(21)]
            where = {"timer": timer, "initialize_art": six - 737, "install_serial_vectors": five - 249,
                     "campaign_game_logic": consumer, "prologue_input": consumer}
            code[five:five+6] = bytes.fromhex("5f5e5a595bc3")
            code[six] = 0x5d
            for site, opcode, dest in ((261, 0xe8, start), (524, 0xe8, start), (six+1, 0xe9, five)):
                code[site] = opcode
                code[site+1:site+5] = (dest - site - 5).to_bytes(4, "little", signed=True)
            if key[1] == "LTART000.DAT":
                first = consumer + 15
            else:
                first = consumer + (41191 if key[0] == "retail-1.00" else 40937)
            for i in range(3):
                site, target = first + 11*i, base + 60 - i*4
                code[site-1] = 0xa0
                code[site:site+4] = target.to_bytes(4, "little")
                pages[site//4096].append((site % 4096, 2, target, 4))
            args = (pages, 0, lambda name, size: where[name], key, start)
            qc.keyboard_edges(code, *args)
            for offset in (262, 525, five, six+2, first, first+11, first+22):
                bad = code.copy()
                bad[offset] ^= 1
                with self.assertRaises(ValueError):
                    qc.keyboard_edges(bad, *args)

    def test_view_tile_indices_and_callers(self):
        self.assertEqual([(site, name, field) for site, name, field in qc.ENGINE_SPANS["view_window"][2] if field],
                         [(447, "sectors", 12), (475, "sectors", 24), (519, "walls", 16),
                          (566, "sprites", 30), (577, "sprites", 16)])
        key = qc.DOS_ORDER[0]
        positions = {"initialize_engine_tables": 0, "campaign_game_logic": 8000,
                     "early_interface_controls": 1200, "initialize_art": 62000, "install_serial_vectors": 63000}
        data = bytearray(65536)
        data[62737] = 0x5d
        data[63249:63255] = bytes.fromhex("5f5e5a595bc3")
        for site, dest in ((238, 500), (2269, 691), (8353, 934), (62738, 63249)):
            data[site] = 0xe9 if site == 62738 else 0xe8
            data[site+1:site+5] = (dest - site - 5).to_bytes(4, "little", signed=True)
        args = ([[] for _ in range(16)], 0, lambda name, size: positions[name], key, 500)
        qc.view_edges(data, *args)
        for pos in (239, 2270, 8354, 62737, 62739, 63254):
            wrong = data.copy()
            wrong[pos] ^= 1
            with self.assertRaises(ValueError):
                qc.view_edges(wrong, *args)

    def test_planar_map_callers_heights_and_return(self):
        key = qc.DOS_ORDER[0]
        data = bytearray(65536)
        positions = {"draw_vga_line": 0, "vga_modes": 1460, "draw_map_grid": 2031, "draw_automap": 2749,
                     "timing_and_box_test": 6200, "campaign_game_logic": 7000}
        pages = [[] for _ in range(16)]
        height = qc.MAP_LOAD_LAYOUT[key][6] - 0x5a4
        for site, rows in ((1516, 350), (1927, 336)):
            data[site-2:site+8] = b"\xc7\x05" + height.to_bytes(4, "little") + rows.to_bytes(4, "little")
            pages[0].append((site, 2, height, 4))
        data[6559:6565] = bytes.fromhex("5d5f5ec20400")
        targets = {1455: 6559, 2744: 6559, 2710: 0, 2785: 1950, 2807: 2031, 42169: 1641}
        for site in (614, 649, 683, 717, 741, 2859, 3039, 3069, 3099):
            targets[2749 + site] = 0
        for site, target in targets.items():
            data[site] = 0xe9 if target == 6559 else 0xe8
            data[site+1:site+5] = (target - site - 5).to_bytes(4, "little", signed=True)
        args = (pages, 0, lambda name, size: positions[name], key)
        qc.grid_edges(data, *args)
        for pos in (1516, 1520, 1927, 1931, 6563, *(site+1 for site in targets)):
            wrong = data.copy()
            wrong[pos] ^= 1
            with self.assertRaises(ValueError, msg=pos):
                qc.grid_edges(wrong, *args)
        pages[1].append((6559 - 4096, 2, height, 4))
        with self.assertRaises(ValueError):
            qc.grid_edges(data, *args)

    def test_font_inline_instructions_and_entries(self):
        latch = ["31c08a07", "8807"]
        expected = (["ee", "ec", "ee", "ee", "8d0480"] + (["ee", "ee"] + latch) * 2
                    + (["ee"] + latch) * 6 + ["ee", "ec", "ee", "83c430"])
        for stem, exports, instructions in (
                ("draw_planar_text", [0, 722], expected),
                ("screen_text_and_projection", [0, 169, 503],
                 ["89c2c1fa1f0fa5c2d3e0f7fb", "f7eb0fadd0", "ee", "ee", "8807", "83c424"])):
            entry = build_c.engine_entry(stem)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, source)
            self.assertEqual(list(omf.ENGINE_EXPORTS[stem].values()), exports)
            code, _ = omf.ENGINE_MODULES[stem]
            self.assertEqual([code[o:o+n].hex() for o, n in entry["inline_ranges"]], instructions)
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(b"mov [edi],al", b"mov [edi],ah"))

    def test_status_entry_font_return_and_random_seed(self):
        key = qc.DOS_ORDER[0]
        data = bytearray(8300)
        pos = {"draw_automap": 0, "draw_planar_text": 3112, "screen_text_and_projection": 3919,
               "ipx_init": 4454, "draw_wall_columns": 5400, "campaign_game_logic": 0}
        data[3907:3912] = b"\xe8" + (-800).to_bytes(4, "little", signed=True)
        data[8195:8201] = bytes.fromhex("5d5f5ec20800")
        seed = qc.MAP_LOAD_LAYOUT[key][6] + 0x30
        data[215:225] = b"\xc7\x05" + seed.to_bytes(4, "little") + (17).to_bytes(4, "little")
        args = ([[(217, 2, seed, 4)], [], []], 0, lambda name, size: pos[name], key)
        qc.font_edges(data, *args, "draw_planar_text", 3112)
        qc.font_edges(data, *args, "screen_text_and_projection", 3919)
        for byte in (217, 221, 3908, 8199):
            changed = data.copy()
            changed[byte] ^= 1
            with self.assertRaises(ValueError):
                qc.font_edges(changed, *args, "screen_text_and_projection", 3919)

    def test_atlas_and_capture_inline_ranges(self):
        for stem, expected in (
                ("can_see", ["83c428"]),
                ("draw_number", ["83c410"]),
                ("draw_atlas_text", ["8d0480"] * 2 + ["ee"] * 5 + ["66ef", "8807", "8807"]
                 + ["ee"] * 5 + ["83c428"]),
                ("screen_capture", ["ee"] * 5 + ["ec"] + ["ee"] * 5 + ["ec", "ee", "ee", "ec", "83c420"])):
            entry = build_c.engine_entry(stem)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, source)
            code, _ = omf.ENGINE_MODULES[stem]
            self.assertEqual([code[o:o+n].hex() for o, n in entry["inline_ranges"]], expected)
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(b"add esp", b"sub esp"))
        for variable, size in (("mode_height", 4), ("capture_name", 13), ("pcx_header", 128), ("planar_palette", 48)):
            body = qc.ENGINE_STATE[variable][-1]
            qc.check_engine_text(body, [[]], 0, 0, 0, 0, size, size, body)
            with self.assertRaises(ValueError):
                qc.check_engine_text(body[:-1] + bytes([body[-1] ^ 1]), [[]], 0, 0, 0, 0, size, size, body)

    def test_atlas_inputs_and_cleanup(self):
        for stem, args in (
                ("draw_number", dict(DRAW_ATLAS_TEXT=-0x262, RESTORE_REGISTERS=-0xad7)),
                ("draw_atlas_text", dict(LOAD_TILE=-0xfcf, RESTORE_REGISTERS=-0x875, TILE_CACHE_OFFSETS=517620,
                                         DRAW_MODE=968030, FRAMEBUFFER=962344, DISPLAY_BANK=962388))):
            for name in args:
                bad = [f"-D{k}={v + (k == name)}" for k, v in args.items()]
                with self.assertRaises(ValueError):
                    omf.engine_anchors(stem, bad)
        data = bytearray(4096)
        pos = {"tile_copy": 0, "draw_atlas_text": 318, "draw_number": 928,
               "draw_masked_pass": 1399, "timing_and_box_test": 2300}
        data[1386:1391] = b"\xe8" + (318-1391).to_bytes(4, "little", signed=True)
        data[2659:2665] = bytes.fromhex("5d5f5ec20400")
        args = ([[]], 0, lambda name, size: pos[name], qc.DOS_ORDER[0], "draw_number", 928)
        qc.atlas_edges(data, *args)
        for site in (1386, 1387, 2663):
            bad = data.copy()
            bad[site] ^= 1
            with self.assertRaises(ValueError):
                qc.atlas_edges(bad, *args)

    def test_capture_intro_and_planar_exit_chain(self):
        key = ("retail-1.00", "LTART000.DAT")
        pos = {"prologue_input": 0, "timer": 2939, "timing_and_box_test": 3600, "point_in_sector": 5230,
               "install_serial_vectors": 6000, "initialize_art": 6350, "present_frame": 7100}
        start = 3965
        data = bytearray(8192)
        height = qc.ENGINE_DATA_LAYOUT[key][0] + 219
        data[7125:7130] = b"\xa1" + height.to_bytes(4, "little")
        data[6249:6255] = bytes.fromhex("5f5e5a595bc3")
        data[7087:7093] = b"\x5d\xe9" + (6249 - 7093).to_bytes(4, "little", signed=True)
        for site in (1273, 2450):
            data[site:site+5] = b"\xe8" + (start + 224 - site - 5).to_bytes(4, "little")
        pages = [[], [(7126 - 4096, 2, height, 2)]]
        args = (0, lambda name, size: pos[name], key, start)
        qc.capture_edges(data, pages, *args)
        for site in (1274, 2451, 6254, 7087, 7089, 7126):
            bad = data.copy()
            bad[site] ^= 1
            with self.assertRaises(ValueError):
                qc.capture_edges(bad, pages, *args)
        with self.assertRaises(ValueError):
            qc.capture_edges(data, [[], [(7126 - 4096, 2, height, 4)]], *args)

    def test_visibility_requires_each_campaign_call_and_ret_16(self):
        key = qc.DOS_ORDER[0]
        start = 53600
        pos = {"campaign_game_logic": 0, "divide_error": start - 69, "hit_scan": start + 380, "tile_copy": 56000}
        data = bytearray(57000)
        data[56312:56318] = bytes.fromhex("5d5f5ec21000")
        sites = (12397, 20146, 20645, 26820)
        for site in sites:
            data[site:site+5] = b"\xe8" + (start-site-5).to_bytes(4, "little")
        args = ([[] for _ in range(14)], 0, lambda name, size: pos[name], key, start)
        qc.visibility_edges(data, *args)
        for offset in (*sites, 56316):
            bad = data.copy()
            bad[offset] ^= 1
            with self.assertRaises(ValueError):
                qc.visibility_edges(bad, *args)

    def test_sector_rotation_and_hardware_instruction_boundaries(self):
        entry = build_c.engine_entry("sector_and_input")
        code, _ = omf.ENGINE_MODULES["sector_and_input"]
        self.assertEqual([code[o:o+n].hex() for o, n in entry["inline_ranges"]],
                         ["f7eb0fadd0"] * 4 + ["66b80b00cd3366890e668917", "66b80500cd33668906", "cd05"])
        source = (build_c.ROOT / entry["source"]).read_bytes()
        build_c.validate_inline_assembly(entry, source)
        for op in (b"imul ebx", b"int 33h", b"mov ax,5", b"int 5"):
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(op, b"nop"))
        for i in range(len(entry["inline_ranges"])):
            wrong = deepcopy(entry)
            wrong["inline_ranges"][i][0] += 1
            with self.assertRaises(ValueError):
                build_c.c_byte_kinds(wrong)

    def test_tail_contract_does_not_allow_an_inline_jump(self):
        for stem, (offset, symbol, owner, _) in qc.ENGINE_RETURNS.items():
            entry = build_c.engine_entry(stem)
            raw = module(omf.engine_record_shape(entry["symbol"]))
            actual = build_c.extract_compiled(raw, entry)
            self.assertEqual(actual.data[offset-1:offset+4], b"\xe9" + bytes(4))
            index, = [i for i, item in enumerate(actual.bindings) if item.offset == offset]
            self.assertEqual(actual.bindings[index].symbol, symbol)
            self.assertEqual(actual.bindings[index].target_source, f"src/game/{owner}.asm")
            for field, value in (("symbol", "wrong_"), ("offset", offset-1), ("kind", "abs32")):
                wrong = deepcopy(entry)
                wrong["mixed32"][index][field] = value
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(raw, wrong)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, source)
            for extra in (b"other aborts", b'= "jmp return_five" aborts'):
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, source.replace(b"aborts", extra))

    def test_sprite_calls_and_two_public_records(self):
        entry = build_c.engine_entry("sprite_lists")
        shape = omf.engine_record_shape(entry["symbol"])
        pub = [d for t, d in shape if t == 0x91]
        self.assertEqual([d.count(b"lot7p_") for d in pub], [8, 1])
        self.assertTrue(pub[-1].endswith(b"lot7p_change_status_\x4f\x04\0\0\0"))
        raw = module(shape)
        fragment = build_c.extract_compiled(raw, entry)
        self.assertEqual(len(fragment.bindings), 81)
        self.assertEqual(len(qc.sprite_fields()), 72)
        code = fragment.bind({"MAP_VERSION": 0x90000, "SPRITES": 0x40000})
        for site, (name, offset) in qc.SPRITE_INTERNAL.items():
            pos, = [i for i, b in enumerate(fragment.bindings) if b.offset == site]
            self.assertEqual(fragment.bindings[pos].symbol, f"lot7p_{name}_")
            self.assertEqual(code[site-1], 0xe8)
            self.assertEqual(int.from_bytes(code[site:site+4], "little", signed=True)+site+4, offset)
            wrong = deepcopy(entry)
            wrong["mixed32"][pos]["symbol"] = "lot7p_unlink_sprite_"
            with self.assertRaises(ValueError):
                build_c.extract_compiled(raw, wrong)
        for drop in (0, 1):
            changed = [row for row in shape if row != (0x91, pub[drop])]
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(changed), entry)

    def test_registration_requires_both_publics(self):
        entry = build_c.engine_entry("animation_register")
        shape = omf.engine_record_shape(entry["symbol"])
        tag = next(i for i, (kind, _) in enumerate(shape) if kind == 0x91)
        publics = shape[tag][1]
        self.assertEqual(publics[-5:], b"\x2c\0\0\0\0")
        for changed in (publics[:-5] + bytes(5), publics[:publics.index(b"lot7p_set_animation_")-1]):
            shape[tag] = (0x91, changed)
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(shape), entry)

    def test_exact_call_and_jump_targets_cannot_have_loader_writes(self):
        for opcode in (b"\xe8", b"\xe9"):
            transfer = opcode + b"\xfb\xff\xff\xff"
            qc.direct_transfer(transfer, [[]], 0, 0, opcode, 0)
            for code, pages, target in ((b"\x90" + transfer[1:], [[]], 0),
                                        (transfer, [[]], 1), (transfer, [[(4, 1, 0, 2)]], 0)):
                with self.assertRaises(ValueError):
                    qc.direct_transfer(code, pages, 0, 0, opcode, target)

    def test_word_inputs_do_not_authorize_instructions(self):
        entry = build_c.engine_entry("neighbor_height")
        for word in ("di", "si"):
            prefix = f"#pragma aux first = parm [{word}] value [e{word}] modify exact []"
            build_c.validate_inline_assembly(entry, prefix.encode())
            for other in (prefix.replace("= parm", '= "cwde" parm'), prefix + " nop",
                          prefix.replace(f"[{word}]", "[idx]")):
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, other.encode())

    def test_all_editions_resolve_their_own_array_members(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for image in manifest["images"][:4]:
            key = image["version"], image["program"]
            layout = qc.MAP_LOAD_LAYOUT[key]
            for stem, (_, size, sites) in qc.ENGINE_SPANS.items():
                with self.subTest(image=key, stem=stem):
                    assembly = f"src/game/{stem}.asm"
                    position, = [p for p in image["pieces"]
                                 if manifest["assemblies"][p["assembly"]]["source"] == assembly]
                    self.assertEqual((position["start"], position["size"]), (0, size))
                    definitions = manifest["assemblies"][position["assembly"]]["defines"]
                    if stem in omf.ENGINE_FLAT_UNITS:
                        # Exercise binding on a synthetic LEDATA record. Only
                        # the integration gate has the real compiled object.
                        unit = omf.ENGINE_FLAT_UNITS[stem]
                        code = bytes(unit.size)
                        fixture = replace(unit, digest=sha256(code).hexdigest())
                        self.enterContext(patch.dict(omf.ENGINE_FLAT_UNITS, {stem: fixture}))
                        fragment = omf.EngineFragment(code, fixture.bindings)
                    else:
                        fragment = omf.engine_type(stem)(*omf.ENGINE_MODULES[stem])
                    bound = omf.bind_replacement(fragment, definitions)
                    anchors = qc.engine_layout(key, stem)
                    self.assertEqual(fragment.bind(anchors), bound)
                    for off, symbol, field in sites:
                        anchor, bias = qc.ENGINE_STATE[symbol][:2]
                        self.assertEqual(int.from_bytes(fragment.data[off:off+4], "little"), field)
                        self.assertEqual(int.from_bytes(bound[off:off+4], "little"), anchors[anchor] + bias + field)
                    with self.assertRaises(ValueError):
                        fragment.bind(definitions + definitions if definitions else ["-DUNEXPECTED=1"])
                    if stem in ("draw_number", "measure_retrace", "intersect_segments"):
                        # Fixed branches or no relocations. No DATA address is needed.
                        self.assertEqual(fragment.bind({}), bound)
                        self.assertEqual(sites, ())
                    else:
                        with self.assertRaises(ValueError):
                            fragment.bind({})
                        with self.assertRaises(ValueError):
                            fragment.bind(dict.fromkeys(anchors, -1))

    def test_palette_members_and_shared_exits(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for stem, bad_names in (
                ("load_palette", ("TRANSLUCENCY_TABLE", "READ_FILE", "FILE_LENGTH",
                                  "SET_TRANSLUCENCY_TABLE", "RESTORE_REGISTERS")),
                ("remap_palette", ("RETURN_FIVE_REGISTERS", "RESET_TILE_CACHE", "CACHE_AVAILABLE")),
                ("setup_effect_palette", ("BASE_PALETTE_BLUE", "BASE_PALETTE_GREEN",
                                          "RED_SHADE_TABLE", "BLUE_SHADE_TABLE", "REMAP_PALETTE"))):
            fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
            for assembly in manifest["assemblies"]:
                if assembly["source"] != f"src/game/{stem}.asm":
                    continue
                definitions = assembly["defines"]
                for name in bad_names:
                    with self.subTest(stem=stem, field=name), self.assertRaises(ValueError):
                        fragment.bind([f"-D{name}=0" if d.startswith(f"-D{name}=") else d for d in definitions])
            if stem != "setup_effect_palette":
                jumps = [(b.offset, omf.engine_opcode(b)) for b in fragment.bindings
                         if b.define.startswith("RETURN_")]
                self.assertEqual(jumps, [(14, b"\x0f\x85"), (463, b"\xe9")] if stem == "load_palette"
                                 else [(18, b"\x0f\x84"), (171, b"\xe9")])
        for name in ("translucency", "translucency_enabled", "palette_filename"):
            self.assertEqual(qc.ENGINE_STATE[name][3], 2)

    def test_angle_and_root_entries_have_distinct_callers(self):
        stem = "angle_and_sqrt"
        fragment = omf.EngineFragment(*omf.ENGINE_MODULES[stem])
        self.assertEqual(list(omf.ENGINE_EXPORTS[stem].values()), [0, 230, 290])
        for key, (caller, size, angle, table) in qc.ANGLE_CALLERS.items():
            origin, loader = size + 254, size
            blob = bytearray(origin + 352)

            manifest = {"assemblies": [dict(source=f"src/game/{caller}.asm", size=size),
                                        dict(source="src/game/initialize_engine_tables.asm", size=254),
                                        dict(source="src/game/wall_vertex_return.asm", size=7)]}
            image = {"pieces": [dict(assembly=0, offset=0, start=0, size=size),
                                dict(assembly=1, offset=loader, start=0, size=254),
                                dict(assembly=2, offset=origin+345, start=0, size=7)]}

            def call(site, entry):
                delta = origin + entry - site - 5
                blob[site:site+5] = b"\xe8" + delta.to_bytes(4, "little", signed=True)

            def check():
                return qc.engine_edges(blob, [], 0, manifest, image, key, stem, origin, fragment)

            callers = ((angle, 0), (table, 230), (loader + 23, 290))
            for site, entry in callers:
                call(site, entry)
            self.assertEqual(check(), [])
            for site, entry in callers:
                call(site, 230 if entry != 230 else 290)
                with self.assertRaises(ValueError):
                    check()
                call(site, entry)

    def test_table_loader_and_translucent_pass_reject_inconsistent_definitions(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for stem, names in (
                ("initialize_engine_tables", ("INTEGER_SQUARE_ROOT", "READ_HANDLE", "CLOSE_HANDLE",
                                              "TABLE_BLOCK_1", "TABLE_BLOCK_2", "SINE_TABLE", "SETUP_FILE",
                                              "SETUP_BYTES", "SETUP_EXTRA_BYTES", "SETUP_PARAMETER")),
                ("draw_translucent_pass", ("CLIP_LOWER_Y", "CLIP_UPPER_Y", "VIEW_LEFT", "DRAW_MODE",
                                           "TEXTURE_TILE", "TILE_HEIGHTS", "DRAW_TRANSLUCENT_COLUMN"))):
            fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
            for assembly in manifest["assemblies"]:
                if assembly["source"] != f"src/game/{stem}.asm":
                    continue
                args = assembly["defines"]
                fragment.bind(args)
                for name in names:
                    with self.assertRaises(ValueError):
                        fragment.bind([f"-D{name}=0" if arg.startswith(f"-D{name}=") else arg for arg in args])
                if stem == "draw_translucent_pass":
                    upper, = [a for a in args if a.startswith("-DCLIP_UPPER_Y=")]
                    lower, = [a for a in args if a.startswith("-DCLIP_LOWER_Y=")]
                    with self.assertRaises(ValueError):
                        fragment.bind([a.replace("UPPER", "LOWER") if a == upper else
                                       a.replace("LOWER", "UPPER") if a == lower else a for a in args])
        for name in ("tables_filename", "setup_filename", "tables_ready"):
            self.assertEqual(qc.ENGINE_STATE[name][3], 2)

    def test_root_lookup_and_vga_instructions_stay_assembly(self):
        for stem, ranges, instructions in (
                ("angle_and_sqrt", [[115, 6], [125, 6], [233, 53], [334, 6]], (b"bsr ecx, eax", b"neg eax")),
                ("draw_translucent_pass", [[125, 2], [145, 2]], (b"out dx, ax",))):
            entry = build_c.engine_entry(stem)
            self.assertEqual(entry["inline_ranges"], ranges)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            headers = [h for _, _, h in build_c.header_inputs(entry)]
            build_c.validate_inline_assembly(entry, source, headers)
            for op in instructions:
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, source.replace(op, b"nop"), headers)
            for pos, size in ranges:
                if size == 53:
                    # Both relocated table addresses remain part of the inline lookup.
                    kinds = build_c.c_byte_kinds(entry)
                    for site in (252, 275):
                        self.assertEqual(list(kinds[site:site+4]), [3] * 4)
                else:
                    expected = b"\x66\xef" if size == 2 else bytes.fromhex("09c07902f7d8")
                    self.assertEqual(omf.ENGINE_MODULES[stem][0][pos:pos+size], expected)

    def test_dos_register_order_and_serial_hardware_coverage(self):
        modules = omf.ENGINE_MODULES
        data, fields = modules["dos_memory_and_interrupt"]
        offsets = {field.offset: int.from_bytes(data[field.offset:field.offset+4], "little")
                   for field in fields if field.symbol == "_lot7p_network_regs"}
        # ECX at +24 is the last register argument. EDX at +20 comes first on the stack.
        self.assertEqual(offsets, {78: 0, 112: 28, 118: 16, 124: 24, 133: 20, 150: 4, 162: 0,
                                   174: 36, 180: 34, 214: 0, 227: 0, 255: 28})
        ports = ["ee"] * 5 + ["ec", "ee", "ec", "ec", "ee", "ee", "ec", "ee"] + ["ec"] * 4 + ["ee", "ee"]
        for stem, expected, edits in (
                ("dos_memory_and_interrupt", ["8cda", "fc8cd88ec0"], (b"0xda", b"cld", b"mov es,ax")),
                ("serial_init_and_ipx_shutdown", ports + ["cd7a"], (b"in al,dx", b"out dx,al", b"int 7ah"))):
            entry = build_c.engine_entry(stem)
            code = modules[stem][0]
            self.assertEqual([code[i:i+n].hex() for i, n in entry["inline_ranges"]], expected)
            src = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, src)
            for op in edits:
                with self.assertRaises(ValueError):
                    build_c.validate_inline_assembly(entry, src.replace(op, b"nop"))

    def test_network_callers_broadcasts_and_returns(self):
        positions = {"ipx_init": 0, "install_serial_vectors": 1000, "prepare_serial_buffers": 1300,
                     "animation_register": 1500, "ipx_and_serial_send": 1700, "ipx_nodes": 2500,
                     "dos_memory_and_interrupt": 3300, "receive_game_packet": 3600,
                     "control_packets": 4700, "vertical_bounds": 5073, "initialize_art": 6300}
        blob = bytearray(7200)

        def call(site, target, op=0xe8):
            blob[site:site+5] = bytes([op]) + (target - site - 5).to_bytes(4, "little", signed=True)

        def check(stem):
            qc.network_edges(blob, [[], []], 0, lambda s, n: positions[s], qc.DOS_ORDER[0], stem, positions[stem])

        blob[1538:1544] = bytes.fromhex("89c85a595bc3")
        blob[1249:1255] = bytes.fromhex("5f5e5a595bc3")
        blob[7034:7038] = bytes.fromhex("83c4045d")
        call(7038, 1249, 0xe9)
        for stem, sites in (
                ("dos_memory_and_interrupt", (3550, 3565)),
                ("prepare_serial_buffers", (1539,)),
                ("control_packets", (5038, 5070, 5072)),
                ("ipx_nodes", (7036, 7040, 1254))):
            base = positions[stem]
            if stem in ("dos_memory_and_interrupt", "control_packets"):
                code = omf.ENGINE_MODULES[stem][0]
                blob[base:base+len(code)] = code
            callers = qc.NETWORK_CALLERS[stem]
            for name, size, site, entry in callers:
                call(positions[name] + site, base + entry)
            check(stem)
            for pos in (*sites, *(positions[name] + site + 1 for name, _, site, _ in callers)):
                blob[pos] ^= 1
                with self.assertRaises(ValueError, msg=(stem, pos)):
                    check(stem)
                blob[pos] ^= 1

    def test_queue_and_slot_bindings_keep_their_direction(self):
        for stem, pairs in (
                ("ipx_init", (("receive_header", "send_header"), ("receive_payload", "send_payload"),
                              ("receive_descriptor", "send_descriptor"))),
                ("send_game_packet", (("send_head", "send_tail"), ("send_payload", "send_buffer"))),
                ("ipx_and_serial_send", (("node_addresses", "network_addresses"),)),
                ("prepare_serial_buffers", (("receive_head", "send_tail"), ("last_receive", "serial_tick"))),
                ("ipx_nodes", (("node_to_slot", "slot_to_node"), ("node_request", "node_reply")))):
            entry = build_c.engine_entry(stem)
            for a, b in pairs:
                bad = deepcopy(entry)
                operands = bad["mixed32"]
                left, right = [next(x for x in operands if x["symbol"] == "_lot7p_" + name) for name in (a, b)]
                left["symbol"], right["symbol"] = right["symbol"], left["symbol"]
                with self.assertRaises(ValueError):
                    build_c.extract_compiled(module(omf.engine_record_shape(entry["symbol"])), bad)

    def test_map_header_and_visibility_paths(self):
        archive, _ = omf.ENGINE_MODULES["load_map"]
        for site in (99, 116):
            self.assertEqual(archive[site-6:site], b"\xb9\x80\0\0\0\xe8")
        for stem, expected in (("load_map_file", ["f3ab", "f3ab", "83c410"]),
                               ("save_map_file", ["83c408"])):
            entry = build_c.engine_entry(stem)
            code, _ = omf.ENGINE_MODULES[stem]
            self.assertEqual([code[i:i+n].hex() for i, n in entry["inline_ranges"]], expected)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, source)
            for op in (b"rep stosd", b"add esp", b"aborts"):
                if op in source:
                    with self.assertRaises(ValueError):
                        build_c.validate_inline_assembly(entry, source.replace(op, b"nop"))
        for field in ("map_file", "map_offsets", "map_version", "sprite_visibility", "wall_visibility"):
            self.assertEqual(qc.ENGINE_STATE[field][3], 2 if field in ("map_file", "map_offsets") else 4)

    def test_map_arrays_and_runtime_definitions_are_cross_checked(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for stem, names in (
                ("load_map", ("READ_ITEMS", "LINK_SPRITE", "CLEAR_DWORDS", "SPRITE_LISTS")),
                ("load_map_file", ("READ_FILE", "INITIALIZE_SPRITE_LISTS", "INSERT_SPRITE", "WALL_COUNT",
                                   "SPRITE_STATUS", "SPRITE_SECTOR", "WALL_VISIBILITY", "RESTORE_MAP_REGISTERS")),
                ("save_map_file", ("WRITE_FILE", "STATUS_SPRITE_HEADS", "NEXT_STATUS_SPRITE", "CLOSE_HANDLE"))):
            fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
            for obj in manifest["assemblies"]:
                if obj["source"] != f"src/game/{stem}.asm":
                    continue
                for name in names:
                    bad = [f"-D{name}=0" if item.startswith(f"-D{name}=") else item for item in obj["defines"]]
                    with self.assertRaises(ValueError, msg=name):
                        fragment.bind(bad)

    def test_map_shared_return_and_uncalled_prologue_boundaries(self):
        offsets = {"load_map_file": 254, "save_map_file": 682, "draw_translucent_pass": 0,
                   "initialize_engine_tables": 1090, "draw_wall_columns": 1200, "campaign_game_logic": 5000}
        blob = bytearray(55000)
        blob[3995:4001] = bytes.fromhex("5d5f5ec20800")

        def check(stem, edition):
            qc.map_edges(blob, [[]], 0, lambda name, size: offsets[name], qc.DOS_ORDER[edition], stem, offsets[stem])

        for stem, call in (("load_map_file", 279), ("save_map_file", 40721)):
            site = 5000 + call
            blob[site:site+5] = b"\xe8" + (offsets[stem] - site - 5).to_bytes(4, "little", signed=True)
            check(stem, 0)
            blob[site+1] ^= 1
            with self.assertRaises(ValueError):
                check(stem, 0)
            check(stem, 1)
            blob[3999] ^= 1
            with self.assertRaises(ValueError):
                check(stem, 1)
            blob[3999] ^= 1
            offsets["initialize_engine_tables"] += 1
            with self.assertRaises(ValueError):
                check(stem, 1)
            offsets["initialize_engine_tables"] -= 1

    def test_display_interrupts_and_ports_stay_assembly(self):
        retrace = bytes.fromhex("66bada03eca80875fbeca80874fb")
        counter = bytes.fromhex("b0d2e643e44088c4e44086c4")
        planes = bytes.fromhex("8a46048a6606c1e0108a068a660283c608890783c7044975e7")
        out, clear = b"\xee", b"\xf3\xab"
        for stem, expected in (
                ("measure_retrace", [retrace, counter] + [retrace] * 4 + [counter]),
                ("copy_display_buffer", [bytes.fromhex("66b8054f6631dbcd10"), planes, planes]),
                ("setup_display", [b"\xcd\x10"] + [out] * 16 + [clear, out, clear] + [out] * 10
                 + [clear] + [out] * 5 + [b"\xec"] + [out] * 3 + [clear, out, out]),
                ("engine_shutdown", [b"\xee"] * 3),
                ("set_vesa_mode", [b"\x8c\xda", b"\x66\xb8\x02\x4f\xcd\x10"]),
                ("setup_copy_display", [b"\xcd\x10", b"\xee", b"\xec"] + [b"\xee"] * 23)):
            entry = build_c.engine_entry(stem)
            code, _ = omf.ENGINE_MODULES[stem]
            self.assertEqual([code[o:o+n] for o, n in entry["inline_ranges"]], expected)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, source)
            for op in (b"int 10h", b"out dx", b"in al", b"0x8c", b"aborts", b"rep stosd", b"jnz more",
                       b"xchg al,ah", b"jnz wait_out"):
                if op in source:
                    with self.assertRaises(ValueError):
                        build_c.validate_inline_assembly(entry, source.replace(op, b"nop"))

    def test_display_layout_rejects_wrong_dos_and_vector_members(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for stem, names in (
                ("set_vesa_mode", ("REAL_MODE_EAX", "REAL_MODE_ECX", "REAL_MODE_ES", "VESA_BANK_SHIFT",
                                   "RETURN_FIVE_REGISTERS_WITH_LOCALS")),
                ("setup_display", ("FUNCTION_21AAF", "FUNCTION_21C7C", "FUNCTION_21D00", "RESTORE_REGISTERS",
                                   "DISPLAY_COPY_MODE", "REQUESTED_DISPLAY_MODE", "COPY_FLAGS", "COPY_PAGE",
                                   "COPY_PHASE", "RGB_PALETTE", "DRAW_MODE")),
                ("copy_display_buffer", ("WRITE_PORT_WORD", "RETURN_FIVE_REGISTERS", "VESA_BANK_SHIFT")),
                ("setup_copy_display", ("SET_VESA_MODE", "REPORT_MODE_ERROR")),
                ("engine_shutdown", ("FUNCTION_1F095", "VIDEO_DRIVER", "INPUT_DEVICE_READY", "SAVED_TIMER_OFFSET",
                                     "SAVED_KEYBOARD_SELECTOR", "SAVED_DIVIDE_OFFSET", "SET_INTERRUPT_VECTOR",
                                     "ENABLE_INTERRUPTS", "CLOSE_HANDLE", "PALETTE_ALLOCATION"))):
            fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
            for a in manifest["assemblies"]:
                if a["source"] != f"src/game/{stem}.asm":
                    continue
                args = a["defines"]
                fragment.bind(args)
                for name in names:
                    changed = [f"-D{name}=0" if arg.startswith(f"-D{name}=") else arg for arg in args]
                    with self.assertRaises(ValueError, msg=name):
                        fragment.bind(changed)

    def test_vesa_shared_frame_and_error_stack(self):
        # Both VESA exits must unwind 40 bytes. The error message remains
        # on the stack until the display initializer's printf returns.
        data = bytearray(2600)
        owners = {"setup_copy_display": 0, "install_serial_vectors": 300, "setup_display": 600,
                  "engine_display_init": 1000, "print_formatted": 2400, "terminate_process_chain": 2500}

        def put(site, instruction, target):
            data[site:site+5] = instruction + (target-site-5).to_bytes(4, "little", signed=True)

        def check(stem):
            qc.display_edges(data, [[]], 0, lambda name, size: owners[name], qc.DOS_ORDER[0], stem, 0)

        put(13, b"\xe8", 0)
        data[546:555] = bytes.fromhex("83c4285f5e5a595bc3")
        put(648, b"\xe8", 0)
        put(2142, b"\xe8", 2400)
        data[2147:2152] = bytes.fromhex("83c40431c0")
        put(2152, b"\xe9", 2500)
        for stem, sites in (("set_vesa_mode", (14, 548, 550)), ("setup_copy_display", (649, 2143, 2149, 2153))):
            check(stem)
            for site in sites:
                data[site] ^= 1
                with self.assertRaises(ValueError):
                    check(stem)
                data[site] ^= 1

    def test_palette_port_instructions_stay_assembly(self):
        stem = "setup_effect_palette"
        entry = build_c.engine_entry(stem)
        code = omf.ENGINE_MODULES[stem][0]
        writes = [11, 21, 29, 37, 53, 61, 69]
        self.assertEqual(entry["inline_ranges"], [[site, 1] for site in writes])
        self.assertEqual([i for i, octet in enumerate(code) if octet == 0xee], writes)
        source = (build_c.ROOT / entry["source"]).read_bytes()
        build_c.validate_inline_assembly(entry, source)
        with self.assertRaises(ValueError):
            build_c.validate_inline_assembly(entry, source.replace(b"out dx, al", b"out dx, ax"))

    def test_palette_renderer_code_targets_and_record_widths(self):
        starts = {"renderer_patch_setup": 0, "renderer_span_3bbfa": 309,
                  "renderer_span_3bd6c": 679, "renderer_columns": 1507}

        def position(name, size):
            return starts[name]

        blob = bytearray(1800)
        records = []
        for start, targets in ((238, (409, 449, 482, 545, 576, 610, 638, 888, 928, 961, 1012, 1043, 1077, 1102)),
                               (1595, (1638,))):
            for target in targets:
                blob[start:start+5] = b"\xa3" + target.to_bytes(4, "little")
                records.append((start + 1, 1, target, 4))
                start += 5
            blob[start] = 0xc3
        qc.palette_patch_targets(blob, [records], 0, position)
        for bad in (records[1:], records + records[:1], [(239, 1, 409, 2)] + records[1:]):
            with self.assertRaises(ValueError):
                qc.palette_patch_targets(blob, [bad], 0, position)
        blob[1596] ^= 1
        with self.assertRaises(ValueError):
            qc.palette_patch_targets(blob, [records], 0, position)

    def test_art_and_vector_assembly_boundaries(self):
        for stem, site, expected, instruction in (
                ("initialize_art", 734, b"\x83\xc4\x04\x5d", b"add esp,4"),
                ("install_serial_vectors", 161, b"\x8c\xca", b"0x8c 0xca")):
            code = omf.ENGINE_MODULES[stem][0]
            entry = build_c.engine_entry(stem)
            self.assertEqual(entry["inline_ranges"], [[site, len(expected)]])
            self.assertEqual(code[site:site+len(expected)], expected)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, source)
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(instruction, b"nop"))

    def test_interrupt_vectors_and_timer_must_share_the_correct_frame(self):
        stem = "communications_interrupts"
        positions = {"ipx_init": 0, "install_serial_vectors": 1000, stem: 1400, "timer": 2100,
                     "acknowledge_audio_interrupt": 1988, "audio_interrupt": 2760}
        code = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
        origin = positions[stem]
        blob = bytearray(3000)
        blob[origin:origin+604] = code.bind(qc.engine_layout(qc.DOS_ORDER[0], stem))
        blob[431:436] = b"\xbb" + origin.to_bytes(4, "little")
        blob[1152:1157] = b"\xbf" + (origin + 225).to_bytes(4, "little")
        blob[2721:2726] = b"\xe9" + (origin + 596 - 2726).to_bytes(4, "little", signed=True)
        blob[2920:2925] = b"\xe9" + (origin + 588 - 2925).to_bytes(4, "little", signed=True)
        records = [(432, 1, origin, 4), (1153, 1, origin + 225, 4)]

        def check(fixups):
            qc.network_edges(blob, [fixups], 0, lambda s, n: positions[s], qc.DOS_ORDER[0], stem, origin)

        check(records)
        for site in (431, 432, 1152, 1153, origin + 595, origin + 596, origin + 603, 2722, 2921):
            blob[site] ^= 1
            with self.assertRaises(ValueError):
                check(records)
            blob[site] ^= 1
        with self.assertRaises(ValueError):
            check(records[1:])
        for site in (11, 236):
            self.assertEqual([b.symbol for b in code.bindings if b.offset == site], ["__GETDS"])

    def test_profile_formats_labels_and_shared_return(self):
        for variable, size, offsets in (("profile_labels", 200, (0, 19, 199)),
                                        ("profile_format", 74, (0, 23, 39, 41, 43, 45, 73))):
            expected = qc.ENGINE_STATE[variable][-1]
            self.assertEqual(len(expected), size)
            block = bytearray(8) + expected
            qc.check_engine_text(block, [[]], 0, 8, 0, 8, len(block), size, expected)
            for pos in offsets:
                block[8+pos] ^= 1
                with self.assertRaises(ValueError):
                    qc.check_engine_text(block, [[]], 0, 8, 0, 8, len(block), size, expected)
                block[8+pos] ^= 1
        stem = "report_profile"
        code = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem]).bind(qc.engine_layout(qc.DOS_ORDER[0], stem))
        for site, op in ((385, b"\x0f\x84"), (496, b"\xe9")):
            self.assertEqual(code[site-len(op):site], op)
            self.assertEqual(site + 4 + int.from_bytes(code[site:site+4], "little", signed=True), -6)

    def test_ipx_timer_entry_and_shared_interrupt_return(self):
        owner = 32
        start = owner + 604
        source = "src/game/communications_interrupts.asm"
        manifest = {"assemblies": [{"size": 604, "source": source}]}
        image = {"pieces": [{"assembly": 0, "start": 0, "size": 604, "offset": owner}]}
        handler = bytearray(604)
        handler[:10] = bytes.fromhex("601e060fa00fa889e5fc")
        handler[220:225] = bytes.fromhex("e973010000")
        handler[225:235] = handler[:10]
        handler[596:] = bytes.fromhex("0fa90fa1071f61cf")
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES["ipx_init"])
        anchors = qc.engine_layout(qc.DOS_ORDER[0], "ipx_init")
        code = fragment.bind(dict(anchors, TIMER_HANDLER=owner))
        blob = bytes(owner) + handler + code
        site = start + 432
        record = (site, 1, owner, 4)

        def check(records, raw=blob, field=omf.IPX_HANDLER, target=owner):
            return qc.network_handler_target(raw, [records], 0, manifest, image,
                                             "ipx_init", start, field, target)

        self.assertEqual(check([record])["target_offset"], owner)
        for bad in ([], [(site, 2, owner, 4)], [(site, 1, owner, 2)], [(site, 1, owner + 225, 4)]):
            with self.assertRaises(ValueError):
                check(bad)
        for offset in (owner, owner + 220, owner + 221, start - 1, site - 1, site):
            with self.assertRaises(ValueError, msg=offset):
                check([record], blob[:offset] + b"\x90" + blob[offset+1:])
        with self.assertRaises(ValueError):
            check([record], field=omf.SERIAL_HANDLER)
        alternate = bytes(owner) + handler + fragment.bind(dict(anchors, TIMER_HANDLER=owner + 225))
        with self.assertRaises(ValueError):
            check([(site, 1, owner + 225, 4)], alternate, target=owner + 225)
        for invalid in (None, True, 0, -1, 1 << 32):
            with self.assertRaises(ValueError):
                fragment.bind(dict(anchors, TIMER_HANDLER=invalid))

    def test_ipx_and_serial_hardware_ranges(self):
        for stem, expected in (
                ("communications_interrupts", ["ec", "ee", "ee", "ee", "ec", "ee"]),
                ("ipx_init", ["cd2f", "cd21", "cd7a", "cd7a"]),
                ("serial_shutdown", ["ee"] * 3 + ["ec"] + ["ee"] * 3),
                ("send_game_packet", ["ee"])):
            entry = build_c.engine_entry(stem)
            code = omf.ENGINE_MODULES[stem][0]
            self.assertEqual([code[o:o+n].hex() for o, n in entry["inline_ranges"]], expected)
            source = (build_c.ROOT / entry["source"]).read_bytes()
            build_c.validate_inline_assembly(entry, source)
            instruction = b"int 7ah" if stem == "ipx_init" else b"out dx,al"
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(instruction, b"nop"))

    def test_serial_handler_is_a_code_pointer_inside_the_vector_setup(self):
        start = 604
        source = "src/game/communications_interrupts.asm"
        manifest = {"assemblies": [{"size": start, "source": source}]}
        image = {"pieces": [{"assembly": 0, "start": 0, "size": start, "offset": 0}]}
        handler = bytes.fromhex("601e060fa00fa889e5fc") + bytes(361) + bytes.fromhex("0fa90fa1071f61cf")
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES["install_serial_vectors"])
        anchors = qc.engine_layout(qc.DOS_ORDER[0], "install_serial_vectors")
        code = fragment.bind(dict(anchors, SERIAL_HANDLER=225))
        blob = bytes(225) + handler + code
        site = start + 153
        record = (site, 1, 225, 4)

        def check(records, raw=blob, addr=225):
            return qc.network_handler_target(raw, [records], 0, manifest, image,
                                             "install_serial_vectors", start, omf.SERIAL_HANDLER, addr)

        self.assertEqual(check([record])["target_object"], 1)
        for bad in ([], [(site, 2, 225, 4)], [(site, 1, 225, 2)], [(site, 1, 226, 4)]):
            with self.assertRaises(ValueError):
                check(bad)
        for offset in (225, start - 1, site - 1, site):
            with self.assertRaises(ValueError):
                check([record], blob[:offset] + b"\x90" + blob[offset+1:])
        with self.assertRaises(ValueError):
            check([(site, 1, 226, 4)], blob[:site] + b"\xe2" + blob[site+1:], 226)

    def test_serial_and_art_bindings_are_not_interchangeable(self):
        for stem, left, right in (("install_serial_vectors", "dos_offset", "dpmi_offset"),
                                  ("restore_serial_vectors", "dos_segment", "dpmi_segment"),
                                  ("initialize_art", "first_tile", "last_tile")):
            entry = build_c.engine_entry(stem)
            shape = omf.engine_record_shape(entry["symbol"])
            a, b = [omf.named_record("_lot7p_" + x) + b"\0" for x in (left, right)]
            i, = (i for i, (tag, data) in enumerate(shape) if tag == 0x8c and a in data)
            tag, names = shape[i]
            self.assertIn(a, names)
            self.assertIn(b, names)
            shape[i] = tag, names.replace(a, b"@").replace(b, a).replace(b"@", b)
            with self.assertRaises(ValueError):
                build_c.extract_compiled(module(shape), entry)
            fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
            anchors = qc.engine_layout(qc.DOS_ORDER[0], stem)
            for name in ("DPMI_REGISTERS", "SERIAL_HANDLER", "ALLOCATE_BYTES", "NORMALIZE_PATH", "OPEN_FILE"):
                if name in anchors:
                    for bad in (None, True, 0, -1, 1 << 32):
                        with self.assertRaises(ValueError):
                            fragment.bind(dict(anchors, **{name: bad}))

    def test_fifo_stores_with_identical_instructions_must_keep_their_symbols(self):
        entry = build_c.engine_entry("tile_cache")
        shape = omf.engine_record_shape(entry["symbol"])
        external = next(i for i, (tag, _) in enumerate(shape) if tag == 0x8c)
        tag, names = shape[external]
        # A chained assignment to the three zeroed fields can leave the
        # exact same CODE bytes but reverse the first and last destinations.
        head = omf.named_record("_lot7p_fifo_head") + b"\0"
        cursor = omf.named_record("_lot7p_cache_cursor") + b"\0"
        self.assertLess(names.index(head), names.index(cursor))
        shape[external] = tag, names.replace(head, b"@").replace(cursor, head).replace(b"@", cursor)
        with self.assertRaises(ValueError):
            build_c.extract_compiled(module(shape), entry)

    def test_cache_targets_use_two_distinct_loader_record_widths(self):
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES["tile_cache"])
        for key, layout in qc.MAP_LOAD_LAYOUT.items():
            cache = qc.ENGINE_DATA_LAYOUT[key][0] + 0xc8
            code = fragment.bind({"MAP_VERSION": layout[6], "CACHE_BASE": cache})
            for off, target in ((14, cache + 4), (25, cache), (58, layout[6] + 12),
                                (64, layout[6] + 16), (70, layout[6] + 8)):
                self.assertEqual(code[off:off+4], target.to_bytes(4, "little"))
            for name in ("cache_base", "cache_size", "fifo_head", "fifo_tail", "cache_cursor"):
                self.assertEqual(qc.ENGINE_STATE[name][3], 2 if name in ("cache_base", "cache_size") else 4)
            with self.assertRaises(ValueError):
                fragment.bind({"MAP_VERSION": layout[6]})

    def test_tile_loader_runtime_and_conditional_exits(self):
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES["load_tile"])
        for key, distance in qc.TILE_OPEN_OFFSETS.items():
            anchors = {"MAP_VERSION": qc.MAP_LOAD_LAYOUT[key][6], "OPEN_FILE": distance}
            code = fragment.bind(anchors)
            for site, opcode, target in (
                    (24, b"\x0f\x8e", 0x9e35), (37, b"\x0f\x8d", 0x9e35),
                    (95, b"\xe8", distance + 0x339), (204, b"\xe8", distance),
                    (222, b"\xe8", -0x25d), (241, b"\xe8", distance + 0x5b3),
                    (265, b"\xe8", distance + 0x269), (276, b"\xe9", 0x9e35)):
                self.assertEqual(code[site-len(opcode):site], opcode)
                self.assertEqual(site + 4 + int.from_bytes(code[site:site+4], "little", signed=True), target)
            for bad in (None, True, 0, -1, 1 << 31, (1 << 31) - 1):
                with self.assertRaises(ValueError):
                    fragment.bind(dict(anchors, OPEN_FILE=bad))
        with self.assertRaises(ValueError):
            fragment.bind(["-DMAP_VERSION=963792"])

    def test_reject_inconsistent_geometry_labels_and_redirected_calls(self):
        manifest = json.loads((build_c.ROOT / "tools/game_build_manifest.json").read_bytes())
        for stem in ("sprite_movement", "tile_copy", "restore_serial_vectors"):
            fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES[stem])
            defines = next(e["defines"] for e in manifest["assemblies"] if e["source"] == f"src/game/{stem}.asm")
            for i, arg in enumerate(defines):
                with self.subTest(stem=stem, arg=arg):
                    name, value = arg.split("=")
                    changed = defines.copy()
                    changed[i] = f"{name}={int(value, 0) + 1}"
                    if stem != "restore_serial_vectors" or name != "-DMAP_VERSION":
                        with self.assertRaises(ValueError):
                            fragment.bind(changed)
                    with self.assertRaises(ValueError):
                        fragment.bind(defines[:i] + defines[i+1:])

    def test_wall_return_register_and_condition(self):
        entry = build_c.engine_entry("drag_point")
        source = (build_c.ROOT / entry["source"]).read_bytes()
        build_c.validate_inline_assembly(entry, source)
        for bad in (b"aborts parm [eax]", b'= "mov eax,ebx" aborts parm [ebx]'):
            with self.assertRaises(ValueError):
                build_c.validate_inline_assembly(entry, source.replace(b"aborts parm [ebx]", bad))
        jump = bytes.fromhex("0f8f12000000")
        qc.direct_transfer(jump, [[]], 0, 0, b"\x0f\x8f", 24)
        for opcode in (b"\x0f\x8d", b"\xe9"):
            with self.assertRaises(ValueError):
                qc.direct_transfer(jump, [[]], 0, 0, opcode, 24)

    def test_reject_other_valid_field_in_same_array(self):
        stem = "point_in_sector"
        entry = build_c.engine_entry(stem)
        shape = omf.engine_record_shape(entry["symbol"])
        i = next(i for i, (tag, _) in enumerate(shape) if tag == 0xa1)
        code = bytearray(shape[i][1])
        self.assertEqual(code[5+90], 8)
        code[5+90] = 4
        shape[i] = (0xa1, bytes(code))
        with self.assertRaises(ValueError):
            build_c.extract_compiled(module(shape), entry)

    def test_witness_requires_exact_le_record_and_instruction(self):
        blob = b"\x89\x14\xbd\x84\x91\0\0"
        site = 3
        record = (site, 2, 0x9184, 2)

        def check(records, code=blob):
            qc.data_reference(code, [records], 0, site, blob[:3], 0x9184, 2)

        check([record])
        for bad in ([], [record, record], [(site, 2, 0x9184, 4)], [(site, 1, 0x9184, 2)],
                    [(site, 2, 0x9188, 2)], [(site-1, 2, 0x9184, 2)]):
            with self.assertRaises(ValueError):
                check(bad)
        with self.assertRaises(ValueError):
            check([record], b"\x8b" + blob[1:])


if __name__ == "__main__":
    unittest.main()
