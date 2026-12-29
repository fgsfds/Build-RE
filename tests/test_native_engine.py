"""Native WLINK evidence must independently justify every engine relocation."""

from dataclasses import replace
from pathlib import Path
from struct import pack, pack_into
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import omf_leaf as omf
import verify_native as native
from test_c_note_field import module


class NativeEngine(unittest.TestCase):
    def test_bss_has_no_code_and_exact_variable_offsets(self):
        records = native.state_records()
        expected = native.state_symbols()
        required = {b.symbol for _, units in native.UNITS.values() for stem in units.values()
                    if stem in omf.ENGINE_MODULES for b in omf.ENGINE_MODULES[stem][1]
                    if getattr(b, "kind", "abs32") == "abs32"}
        audio = [omf.GAME_AUDIO[name] for name in (*omf.DMA_PAIR, "mix_audio_samples", "start_sample_channel")]
        audio.extend(omf.AUDIO_SERVICES[name] for name in ("load_sample_file", "audio_library_2b550"))
        required.update(b.symbol for _, bindings, _, _ in audio for b in bindings if b.kind == "abs32")
        self.assertEqual(set(expected), required)
        self.assertEqual(expected["_lot7p_channel_steps"], 0)
        self.assertEqual(expected["_lot7p_channel_lengths"], 16)
        self.assertEqual(expected["_lot7p_channel_volume_tables"], 32)
        self.assertEqual(expected["_lot7p_channel_positions"], 4128)
        self.assertEqual(expected["_lot7p_channel_ends"], 4144)
        self.assertEqual(expected["_lot7p_effect_remap"], 0x40a0)
        self.assertEqual(native.STATE["_lot7p_effect_remap"], 4096)
        self.assertEqual(expected["_lot7p_sine"], 0x90a0)
        self.assertEqual(expected["_lot7p_walls"], 0x62c48)
        self.assertEqual(expected["_lot7p_sectors"], 0x82c48)
        self.assertEqual(expected["_lot7p_sector_count"], 0x8bdd4)
        self.assertEqual(expected["_lot7p_audio_dma_cursor"], 0x8ac88)
        self.assertEqual(expected["_lot7p_audio_dma_end"], 0x8ac8c)
        self.assertEqual(expected["_lot7p_sample_cache"], 0x8ac48)
        self.assertEqual(expected["_lot7p_midi_active_tracks"], 0x8ac4c)
        self.assertEqual(expected["_lot7p_midi_tracks"], 0x8ac50)
        self.assertEqual(expected["_lot7p_channel_names"], 0x8ac54)
        self.assertEqual(expected["_lot7p_audio_device"], 0x8bde9)
        self.assertEqual(expected["_lot7p_dsp_base_port"], 0x8bdc8)
        self.assertEqual(expected["_lot7p_tile_file_offset"], 0x5d448)
        self.assertEqual(expected["_lot7p_real_mode_registers"], 0x8ad38)
        self.assertEqual(expected["_lot7p_network_regs"], 0x8ad6a)
        self.assertEqual(native.STATE["_lot7p_slot_to_node"], 17 * 2)
        self.assertFalse(any(tag in (0xa1, 0x9d) for tag, _ in records))
        omf.check_legacy_flat_records(module(records), records, native.STATE_HEADERS)
        for i, (tag, data) in enumerate(records):
            if tag in (0x91, 0x99):
                changed = records.copy()
                changed[i] = tag, data[:-2] + bytes([data[-2] ^ 1, data[-1]])
                with self.assertRaises(ValueError):
                    omf.check_legacy_flat_records(module(changed), records, native.STATE_HEADERS)

    def test_display_exits_and_palette_calls_keep_their_owners(self):
        returns = native.ASSEMBLY_SPANS["restregs"]
        self.assertEqual(returns, (None, 35, {
            "lot7p_return_six_": 0, "lot7p_return_five_": 1,
            "lot7p_return_screen_text_": 7, "lot7p_return_palette_": 13, "lot7p_return_grid_": 19,
            "lot7p_return_map_": 7, "lot7p_return_text_": 19,
            "lot7p_return_node_": 25, "lot7p_return_vesa_": 30,
        }))
        symbols = {"restregs": {k: 0x200 + v for k, v in returns[2].items()},
                   "sampret": {"lot7p_channel_return_": 0x280}, "sndload": {"lot7p_load_sample_file_": 0x2b0},
                   "wallret": {}, "inside": {}, "strtail": {"lot7p_strlen_": 0x310},
                   "malloc": {"lot7p_allocate_memory_": 0x500},
                   "artcache": {"lot7p_reset_tile_cache_": 0x600, "lot7p_allocate_tile_": 0x650},
                   "remap": {"lot7p_remap_palette_": 0x800},
                   "fillbyte": {"lot7p_fill_bytes_": 0xa00}, "outword": {"lot7p_write_port_word_": 0xa20},
                   "int386": {"lot7p_dos_interrupt_": 0xb00}, "int386x": {"lot7p_dos_interrupt_segments_": 0xb40},
                   "dosmem": {"lot7p_call_real_mode_interrupt_": 0xc00}, "copybyte": {"lot7p_copy_bytes_": 0xc80},
                   "openfd": {"lot7p_open_handle_": 0xd00}, "closefd": {"lot7p_close_handle_": 0xd20},
                   "readfd": {"lot7p_read_handle_": 0xd40}, "seekfd": {"lot7p_seek_handle_": 0xd60},
                   "strcpy": {"lot7p_string_copy_": 0xd80}, "loadtile": {"lot7p_load_tile_": 0xe00},
                   "atlas": {"lot7p_draw_atlas_text_": 0xe40},
                   "sprites": {"lot7p_reset_sprites_": 0xf00, "lot7p_link_sprite_": 0xf80},
                   "vgaline": {"lot7p_draw_vga_line_": 0x900}}
        targets = native.engine_callees(symbols)
        state = native.state_symbols()
        for stem, calls in (
                ("draw_planar_text", {718: 0x207, 796: 0x1000}),
                ("screen_text_and_projection", {479: 0x310, 499: 0x207}),
                ("remap_palette", {18: 0x20d, 47: 0x500, 62: 0x600, 171: 0x20d}),
                ("setup_effect_palette", {87: 0x800, 102: 0x800}),
                ("keyboard_axes", dict.fromkeys((459, 473, 490, 503), 0x200)),
                ("draw_map_grid", {680: 0x900, 714: 0x213}), ("draw_vga_line", {1456: 0x213}),
                ("copy_display_buffer", {62: 0xa20, 114: 0xa20, 157: 0x20d}),
                ("set_vesa_mode", {22: 0xa00, 53: 0xb40, 73: 0xa00, 168: 0xb40, 193: 0x21e, 268: 0x21e}),
                ("dos_memory_and_interrupt", {32: 0xb00, 90: 0xa00, 106: 0xa00, 245: 0xb40}),
                ("restore_serial_vectors", {63: 0xb40, 111: 0xb00}),
                ("ipx_nodes", {39: 0x219, 314: 0xc00, 341: 0xc80, 430: 0xc00, 468: 0xc80, 499: 0xc80,
                               533: 0xc00, 563: 0xc80, 573: 0x219}),
                ("load_tile", {24: 0x201, 37: 0x201, 95: 0xd20, 204: 0xd00, 222: 0x650, 241: 0xd60,
                               265: 0xd40, 276: 0x201}),
                ("initialize_art", {34: 0x600, 44: 0xd80, 212: 0xd00, 539: 0xd20, 581: 0x500, 739: 0x201,
                                    **dict.fromkeys((246, 282, 304, 323, 357, 395, 433), 0xd40)}),
                ("draw_atlas_text", {23: 0xe00, 606: 0x213}), ("draw_number", {459: 0xe40, 467: 0x213}),
                ("tile_copy", {122: 0xe00, 146: 0xe00}),
                ("load_map_file", {27: 0xd00, 100: 0xf00, 396: 0xf80, 414: 0xd20, 424: 0x207,
                                   **dict.fromkeys((76, 142, 157, 173, 189, 205, 222, 239, 255, 287, 328, 377), 0xd40)}),
                ("angle_and_sqrt", {}), ("vga_modes", {})):
            with self.subTest(stem=stem):
                fragment = omf.engine_type(stem)(*omf.ENGINE_MODULES[stem])
                local = {name: 0x1000 + offset for name, offset in omf.ENGINE_EXPORTS[stem].items()}
                refs, writes = native.engine_targets(fragment, 0x1000, state, targets, local)
                self.assertEqual({p: 0x1004 + p + delta for p, name, delta in refs if name not in state}, calls)
                self.assertEqual(len(writes) + len(calls), len(refs))
                if stem == "angle_and_sqrt":
                    self.assertIn((0x1000 + 156, state["_lot7p_radar_angle"] + 320), writes)
                if stem == "screen_text_and_projection":
                    self.assertIn((0x1000 + 529, state["_lot7p_engine_seed"]), writes)
        for owner in native.ENGINE_CALLEES:
            with self.assertRaises(ValueError):
                native.engine_callees(symbols | {owner: {}})

    def test_channel_branches_resolve_to_the_shared_frame_cleanup(self):
        from test_c_game_audio import CHANNEL, extract
        f = extract(CHANNEL)
        calls = {"lot7p_channel_return_": 0x520, "lot7p_load_sample_file_": 0x1100, "lot7p_strlen_": 0x1300}
        start = 0x800
        refs, writes = native.engine_targets(f, start, native.state_symbols(), calls)
        self.assertEqual(len(writes), 18)
        self.assertEqual(len(refs), 23)
        for site in (25, 33, 475):
            self.assertIn((site, "lot7p_channel_return_", 0x520 - (start + site + 4)), refs)
            damaged = bytearray(f.data)
            damaged[site-1] ^= 1
            with self.assertRaises(ValueError):
                native.engine_targets(replace(f, data=bytes(damaged)), start, native.state_symbols(), calls)

    def test_midi_reset_calls_the_delta_public(self):
        from test_c_audio_services import MIDI, extract
        f = extract(MIDI)
        start = 0x410
        pubs = {"lot7p_midi_read_number_": start, "lot7p_midi_read_delta_": start + 40,
                "lot7p_midi_reset_tracks_": start + 112}
        native.check_audio_publics("midi_tracks", pubs)
        with self.assertRaises(ValueError):
            native.check_audio_publics("midi_tracks", pubs | {"lot7p_midi_read_delta_": start + 41})
        refs, writes = native.engine_targets(f, start, native.state_symbols(), {})
        self.assertEqual(len(writes), 4)
        code = bytearray(f.data)
        for site, value in writes:
            pack_into("<I", code, site-start, value)
        pack_into("<i", code, 154, 40 - 158)
        self.assertTrue(native.LinkedSpan(start, bytes(code), refs).agrees(f))
        for site in (118, 124, 134, 149, 153, 154, 158):
            code[site] ^= 1
            self.assertFalse(native.LinkedSpan(start, bytes(code), refs).agrees(f))
            code[site] ^= 1

    def test_dma_pair_must_remain_adjacent(self):
        first, second = "lot7p_begin_audio_dma_", "lot7p_program_audio_dma_"
        native.check_audio_publics("audio_dma", {first: 2000, second: 2078})
        for wrong in ({second: 2078}, {first: 2000}, {first: 2000, second: 2080},
                      {first: 2000, second: 2078, "extra_": 2281}):
            with self.assertRaises(ValueError):
                native.check_audio_publics("audio_dma", wrong)

    def test_sector_search_calls_the_linked_point_query(self):
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES["sector_and_input"])
        state = native.state_symbols()
        entry = {"lot7p_point_in_sector_": 0x481}
        refs, writes = native.engine_targets(fragment, 0x900, state, entry)
        self.assertEqual(len(writes), 9)
        for site in (37, 108, 149):
            self.assertIn((site, "lot7p_point_in_sector_", 0x481 - (0x904 + site)), refs)
        for site in (223, 271, 316, 346):
            self.assertIn((0x900 + site, state["_lot7p_sine"]), writes)
        with self.assertRaises(ValueError):
            native.engine_targets(fragment, 0x900, state, {}, entry)

    def test_cache_reset_and_conditional_return_have_separate_owners(self):
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES["tile_cache"])
        start = 0x2100
        state = native.state_symbols()
        public = {"lot7p_reset_tile_cache_": start}
        exits = {"lot7p_return_six_": 0x480}
        refs, writes = native.engine_targets(fragment, start, state, exits, public)
        self.assertEqual(len(writes), 61)
        for site in (464, 483):
            self.assertIn((site, "lot7p_return_six_", 0x480 - (start + site + 4)), refs)
        self.assertIn((669, "lot7p_reset_tile_cache_", -673), refs)
        self.assertIn((start + 426, state["_lot7p_fifo_tile"]), writes)
        self.assertIn((start + 442, state["_lot7p_fifo_offset"]), writes)
        with self.assertRaises(ValueError):
            native.engine_targets(fragment, start, state, exits | public, {})

    def test_bss_public_cannot_be_moved_to_code(self):
        heading = "Module: engstate.obj(C:\\LEAF.C)\n"
        bss = "0002:00000400  _lot7p_animation_speeds\n"
        actual = native.linked_symbols(heading + bss)
        self.assertEqual(actual["engstate"]["_lot7p_animation_speeds"], 1024)
        for wrong in (heading + bss * 2, heading + bss.replace("0002:", "0001:"),
                      heading.replace("engstate", "animreg") + bss):
            with self.assertRaises(ValueError):
                native.linked_symbols(wrong)

    def test_retrace_without_operands_still_requires_the_complete_engine_object(self):
        fragment = omf.EngineFragment(*omf.ENGINE_MODULES["measure_retrace"])
        self.assertFalse(fragment.bindings)
        args = ["-DCODE_BASE=138364"]
        span = native.LinkedSpan(0x1000, fragment.data)
        self.assertTrue(span.covers(fragment, args, fragment.data))
        corrupt = fragment.data[:-1] + bytes([fragment.data[-1] ^ 1])
        self.assertFalse(span.covers(fragment, args, corrupt))
        self.assertFalse(replace(span, code=corrupt).covers(fragment, args, corrupt))
        with self.assertRaises(ValueError):
            span.covers(replace(fragment, data=corrupt), args, fragment.data)
        other = omf.EngineFragment(*omf.ENGINE_MODULES["point_in_sector"])
        self.assertFalse(native.LinkedSpan(0x1000, other.data).covers(other, args, other.data))

    def test_link_references_both_field_addends_and_relative_exits(self):
        state = native.state_symbols()
        exits = {"lot7p_return_six_": 0x450, "lot7p_return_five_": 0x451}
        for name in ("point_in_sector", "animation_advance", "init_packet_checksum"):
            fragment = omf.engine_type(name)(*omf.ENGINE_MODULES[name])
            refs, writes = native.engine_targets(fragment, 0x900, state, exits)
            self.assertEqual(len(writes), len(refs) - (name in omf.ENGINE_EXITS))
            if name == "point_in_sector":
                self.assertIn((0x900 + 90, state["_lot7p_walls"] + 8), writes)
            if name == "animation_advance":
                self.assertEqual(refs[-1], (178, "lot7p_return_six_", 0x450 - (0x900 + 182)))
            linked = bytearray(fragment.data)
            for pos, _, value in refs:
                linked[pos:pos+4] = pack("<I", value & 0xffffffff)
            span = native.LinkedSpan(0x900, bytes(linked), refs)
            anchors = {"MAP_VERSION": 0xf0000, "SECTORS": 0x30000, "SECTOR_COUNT": 0x10, "SPRITES": 0x60000}
            original = fragment.bind(anchors)
            self.assertNotEqual(original, span.code)
            self.assertTrue(span.covers(fragment, anchors, original))
            self.assertFalse(span.covers(fragment, anchors, span.code))
            self.assertFalse(replace(span, operands=refs[:-1]).covers(fragment, anchors, original))
            for off in (0, refs[0][0], refs[-1][0], len(linked)-1):
                bad = bytearray(linked)
                bad[off] ^= 1
                self.assertFalse(replace(span, code=bad).covers(fragment, anchors, original))

    def test_loader_records_match_both_widths_and_signed_page_offsets(self):
        writes = [(2, 3), (4094, 0x10001)]
        actual = native.loader_records(writes, 4100, 0x20000)
        self.assertEqual(actual, pack("<III", 0, 16, 25) +
                         bytes.fromhex("07000200020300 0710fe0f0201000100 0710feff0201000100"))
        for bad in ([(2, 3), (2, 3)], [(0, 1), (3, 4)], [(-1, 0)], [(4097, 20)], [(0, 0x20000)]):
            with self.assertRaises(ValueError):
                native.loader_records(bad, 4100, 0x20000)

    def test_reordered_records_are_rejected_even_within_a_page(self):
        one = bytes.fromhex("07000200020300")
        two = bytes.fromhex("07001000020300")
        three = bytes.fromhex("07002000020500")
        header = pack("<III", 0, 14, 21)
        expected = native.loader_records([(2, 3), (16, 3), (4128, 5)], 4200, 6)
        native.check_loader_records(header + one + two + three, expected, 2)
        for bad in (two + one + three, two + two + three, one + three + two, one + two, two + three + one):
            with self.assertRaises(ValueError):
                native.check_loader_records(header + bad, expected, 2)

    def test_wlink_prepends_whole_blocks_and_restarts_on_the_next_page(self):
        # 68 narrow and four wide writes exactly fill the first block.
        fields = [(4*i, i if i < 68 or i >= 72 else 65536+i) for i in range(148)]
        fields.append((4094, 19))
        records = [pack("<BBhB", 7, 16 if t > 65535 else 0, s, 2) +
                   t.to_bytes(4 if t > 65535 else 2, "little") for s, t in fields]
        expected = (pack("<III", 0, 1051, 1058) +
                    b"".join(records[145:] + records[72:145] + records[:72]) +
                    pack("<BBhBH", 7, 0, -2, 2, 19))
        self.assertEqual(native.loader_records(fields, 4100, 70000), expected)

    def test_wall_conditional_and_fallback_returns_share_one_native_target(self):
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES["drag_point"])
        local = {"lot7p_drag_point_": 0xc00, "lot7p_previous_wall_": 0xcb1}
        exits = {"lot7p_return_wall_": 0x457}
        operands, writes = native.engine_targets(fragment, 0xc00, native.state_symbols(), exits, local)
        self.assertEqual(len(writes), 11)
        for site, opcode, dest in ((58, b"\xe8", 0xcb1), (78, b"\xe8", 0xcb1),
                                   (222, b"\x0f\x8f", 0x457), (230, b"\xe9", 0x457)):
            self.assertEqual(fragment.data[site-len(opcode):site], opcode)
            value, = [v for off, _, v in operands if off == site]
            self.assertEqual(0xc00 + site + 4 + value, dest)
        with self.assertRaises(ValueError):
            native.engine_targets(fragment, 0xc00, native.state_symbols(), local, exits)

    def test_native_sprite_calls_use_local_public_addresses(self):
        fragment = omf.EngineExitFragment(*omf.ENGINE_MODULES["sprite_lists"])
        local = {name: 0xc00 + off for name, off in omf.ENGINE_EXPORTS["sprite_lists"].items()}
        exits = {"lot7p_return_five_": 0x451}
        operands, writes = native.engine_targets(fragment, 0xc00, native.state_symbols(), exits, local)
        self.assertEqual(len(writes), 72)
        self.assertEqual(len(operands), 81)
        self.assertIn((0xd4, "lot7p_return_five_", 0x451 - 0xcd8), operands)
        self.assertIn((0xe7, "lot7p_insert_sector_", 2), operands)
        self.assertIn((0xc00 + 0x68, native.state_symbols()["_lot7p_next_sector"] + 8190), writes)
        del local["lot7p_remove_sector_"]
        with self.assertRaises(ValueError):
            native.engine_targets(fragment, 0xc00, native.state_symbols(), exits, local)

    def test_wlink_record_content_and_object_boundaries(self):
        image = bytearray(0x220)
        image[:2] = b"MZ"
        pack_into("<I", image, 60, 0x40)
        image[0x40:0x42] = b"LE"
        fields = {0x14: 1, 0x18: 1, 0x20: 3, 0x24: 4096, 0x28: 4096, 0x2c: 32,
                  0x40: 0xc4, 0x44: 3, 0x48: 0x10c, 0x68: 0x11a, 0x6c: 0x122,
                  0x70: 0x132, 0x78: 0x132, 0x80: 0x200}
        for offset, value in fields.items():
            pack_into("<I", image, 0x40+offset, value)
        pack_into("<18I", image, 0x104, 32, 0x10000, 0x2045, 1, 1, 0,
                  0x10004, 0x20000, 0x2043, 2, 0, 0, 4096, 0x40000, 0x2043, 2, 0, 0)
        image[0x14e] = 1
        image[0x15e:0x172] = bytes.fromhex("10000000 07000200020300 07100a000200000100")
        writes = [(2, 3), (10, 65536)]
        self.assertEqual(native.trial_code(image, writes, 0x10004), bytes(32))
        for offset in (0x104, 0x11c, 0x124, 0x138, 0x14e, *range(0x15a, 0x173)):
            changed = bytearray(image)
            changed[offset] ^= 1
            with self.assertRaises(ValueError):
                native.trial_code(changed, writes, 0x10004)
        for wrong in (writes[1:], [(2, 3), (10, 65535)], writes + [(15, 4)]):
            with self.assertRaises(ValueError):
                native.trial_code(image, wrong, 0x10004)


if __name__ == "__main__":
    unittest.main()
