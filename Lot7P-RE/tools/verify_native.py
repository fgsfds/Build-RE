"""Check the independent WLINK trial against qualified source and original placements."""

from dataclasses import dataclass
from pathlib import Path
import re
from struct import pack, unpack_from

import native_gf1 as gf1

from build_c import REPLACEMENTS, extract_compiled, template_bytes
from build_native import UNITS
from omf_leaf import (DmaErrorFragment, MidiTracksFragment, MpuFragment, VibratoFragment, VoiceResetFragment, VoiceIncrementFragment, VoiceFlagFragment,
                      VoiceConfigFirstFragment, VoiceConfigSecondFragment,
                      GF1_DETECT, GF1_MODULES, SUPPORT_EXPORTS, MATH_EXPORTS, MathFragment,
                      INTEGER_WRAPPER_PUBLIC, INTEGER_WRAPPER_SIGNED_PUBLIC, INTEGER_WRAPPER_SIGNED_OFFSET,
                      check_decimal_returns, check_heap_module, check_x87_member,
                      check_interrupt_module, INTERRUPT_PARTS, INTERRUPT_LEAS, Abs32Binding,
                      FIELD_PUBLICS, LENGTH_PUBLICS, Rel32Fragment, Abs32Fragment, Mixed32Fragment, ENGINE_EXPORTS, engine_opcode, EngineFragment, EngineExitFragment,
                      check_legacy_flat_records, flat_records, named_record)

# One linked function cannot stand in for several distinct originals.
ALIASES = {"absolute": "absolute_integer", "empty_callback": "runtime_noop",
           "runtime_zero_result": "runtime_zero_result", "buffer_emit_byte": "buffer_emit_byte"}


# Watcom emits the engine globals in this BSS order. Sizes follow the C
# declarations. WLINK aligns subsequent empty segments to four bytes.
STATE = {
    "_lot7p_channel_steps": 4 * 4,
    "_lot7p_channel_volume_tables": 4 * 256 * 4,
    "_lot7p_channel_positions": 4 * 4,
    "_lot7p_channel_ends": 4 * 4,
    "_lot7p_profile_counts": 10 * 4,
    "_lot7p_clip_x1": 512 * 4,
    "_lot7p_clip_x2": 512 * 4,
    "_lot7p_clip_y1": 512 * 4,
    "_lot7p_clip_y2": 512 * 4,
    "_lot7p_channel_lengths": 4 * 4,
    "_lot7p_scan_right_depth": 4096 * 4,
    "_lot7p_scan_left_depth": 4096 * 4,
    "_lot7p_scan_left": 4096 * 4,
    "_lot7p_scan_right_x": 4096 * 4,
    "_lot7p_scan_left_x": 4096 * 4,
    "_lot7p_scan_right_z": 4096 * 4,
    "_lot7p_scan_left_z": 4096 * 4,
    "_lot7p_scan_sector": 4096 * 2,
    "_lot7p_scan_wall": 4096 * 2,
    "_lot7p_scan_right": 4096 * 4,
    "_lot7p_visited_sectors": 1024,
    "_lot7p_initial_upper": 320 * 4,
    "_lot7p_sector_stack": 256 * 2,
    "_lot7p_view_angles": 320 * 2,
    "_lot7p_initial_lower": 320 * 4,
    "_lot7p_last_tile": 260 * 4,
    "_lot7p_first_tile": 260 * 4,
    "_lot7p_packet_offsets": 64 * 4,
    "_lot7p_map_offsets": 34 * 4,
    "_lot7p_sector_queue": 512 * 2,
    "_lot7p_node_names": 16 * 50,
    "_lot7p_node_addresses": 16 * 6,
    "_lot7p_network_addresses": 16 * 12,
    "_lot7p_packet_checksum_table": 256 * 4,
    "_lot7p_projected_tile": 4096 * 2,
    "_lot7p_effect_remap": 4096,
    "_lot7p_projected_depth": 4096 * 4,
    "_lot7p_sine": 2048 * 2,
    "_lot7p_input_state": 256,
    "_lot7p_projected_x": 4096 * 4,
    "_lot7p_small_font": 1024,
    "_lot7p_font": 1024,
    "_lot7p_projected_sprite": 4096 * 2,
    "_lot7p_node_to_slot": 100 * 2,
    "_lot7p_next_slot": 16 * 2,
    "_lot7p_wall_visibility": 512,
    "_lot7p_sprite_visibility": 512,
    "_lot7p_sqrt_table": 2048 * 4,
    "_lot7p_rgb_palette": 768,
    "_lot7p_radar_angle": 320 * 2,
    "_lot7p_fifo_tile": 4096 * 4,
    "_lot7p_tile_log_size": 4096,
    "_lot7p_shade_tables": 16 * 4,
    "_lot7p_tile_flags": 4096 * 4,
    "_lot7p_fifo_offset": 4096 * 4,
    "_lot7p_tile_cache": 4096 * 4,
    "_lot7p_tile_heights": 4096 * 2,
    "_lot7p_sprites": 4096 * 40,
    "_lot7p_animation_speeds": 512 * 4,
    "_lot7p_animation_pointers": 512 * 4,
    "_lot7p_prev_status": 4096 * 2,
    "_lot7p_next_status": 4096 * 2,
    "_lot7p_tile_widths": 4096 * 2,
    "_lot7p_tile_length": 4096 * 4,
    "_lot7p_prev_sector": 4096 * 2,
    "_lot7p_next_sector": 4096 * 2,
    "_lot7p_tile_file_offset": 4096 * 4,
    "_lot7p_tile_archive": 4096,
    "_lot7p_animation_goals": 512 * 4,
    "_lot7p_walls": 4096 * 32,
    "_lot7p_sectors": 1024 * 32,
    "_lot7p_midi_active_tracks": 4,
    "_lot7p_midi_tracks": 4,
    "_lot7p_audio_dma_cursor": 4,
    "_lot7p_audio_dma_end": 4,
    "_lot7p_tick": 4,
    "_lot7p_frame_count": 4,
    "_lot7p_sample_cache": 4,
    "_lot7p_channel_names": 4 * 13,
    "_lot7p_view_sin": 4,
    "_lot7p_view_width": 4,
    "_lot7p_view_x": 4,
    "_lot7p_view_y": 4,
    "_lot7p_inverse_width_ratio": 4,
    "_lot7p_width_ratio": 4,
    "_lot7p_view_left": 4,
    "_lot7p_packet_sequence": 4,
    "_lot7p_view_cos": 4,
    "_lot7p_view_bottom": 4,
    "_lot7p_view_top": 4,
    "_lot7p_view_frame_offset": 4,
    "_lot7p_view_left_copy": 4,
    "_lot7p_view_right": 4,
    "_lot7p_total_tile_bytes": 4,
    "_lot7p_map_file": 4,
    "_lot7p_forward_axis": 4,
    "_lot7p_strafe_axis": 4,
    "_lot7p_node_request": 4,
    "_lot7p_copy_phase": 4,
    "_lot7p_art_version": 4,
    "_lot7p_archive_number": 4,
    "_lot7p_node_reply": 4,
    "_lot7p_tile_count": 4,
    "_lot7p_engine_seed": 4,
    "_lot7p_view_center_y": 4,
    "_lot7p_turn_axis": 4,
    "_lot7p_view_z": 4,
    "_lot7p_linear_framebuffer": 4,
    "_lot7p_video_page": 4,
    "_lot7p_video_offset": 4,
    "_lot7p_mode_change": 4,
    "_lot7p_planar_height": 4,
    "_lot7p_mode_height": 4,
    "_lot7p_animation_tick": 4,
    "_lot7p_send_header": 4,
    "_lot7p_dos_buffer": 4,
    "_lot7p_send_payload": 4,
    "_lot7p_serial_irq": 4,
    "_lot7p_control_byte": 4,
    "_lot7p_send_descriptor": 4,
    "_lot7p_dpmi_offset": 4,
    "_lot7p_dos_offset": 4,
    "_lot7p_serial_tick": 4,
    "_lot7p_last_receive": 4,
    "_lot7p_dpmi_segment": 4,
    "_lot7p_dos_segment": 4,
    "_lot7p_buffer_segment": 4,
    "_lot7p_serial_status": 4,
    "_lot7p_uart": 4,
    "_lot7p_send_buffer": 4,
    "_lot7p_send_tail": 4,
    "_lot7p_send_head": 4,
    "_lot7p_cache_size": 4,
    "_lot7p_cache_base": 4,
    "_lot7p_map_version": 4,
    "_lot7p_cache_cursor": 4,
    "_lot7p_fifo_tail": 4,
    "_lot7p_fifo_head": 4,
    "_lot7p_diagnostic_stage": 4,
    "_lot7p_archive_handle": 4,
    "_lot7p_open_archive": 4,
    "_lot7p_archive_name": 20,
    "_lot7p_animation_count": 4,
    "_lot7p_real_mode_registers": 50,
    "_lot7p_network_regs": 50,
    "_lot7p_slot_to_node": 17 * 2,
    "_lot7p_setup": 6,
    "_lot7p_status_heads": 1025 * 2,
    "_lot7p_sector_heads": 1025 * 2,
    "_lot7p_dsp_base_port": 2,
    "_lot7p_clip_count": 2,
    "_lot7p_scan_count": 2,
    "_lot7p_sector_stack_count": 2,
    "_lot7p_local_slot": 2,
    "_lot7p_local_node": 2,
    "_lot7p_network_ready": 2,
    "_lot7p_first_node": 2,
    "_lot7p_node_head": 2,
    "_lot7p_wall_count": 2,
    "_lot7p_shade_count": 2,
    "_lot7p_sector_count": 2,
    "_lot7p_setup_extra": 17,
    "_lot7p_audio_device": 1,
    "_lot7p_serial_stop": 1,
    "_lot7p_network_mode": 1,
    "_lot7p_current_bank": 1,
    "_lot7p_vesa_bank_shift": 1,
    "_lot7p_palette_loaded": 1,
}
STATE_HEADERS = (b"C:\\dosregs.h", b"C:\\vectors.h", b"C:\\ipxbuf.h", b"C:\\serial.h",
                 b"C:\\netnodes.h", b"C:\\mapio.h",
                 b"C:\\palettes.h", b"C:\\engtabs.h", b"C:\\tileart.h", b"C:\\sprlist.h",
                 b"C:\\animlist.h", b"C:\\maptypes.h", b"C:\\LEAF.C")


def state_symbols(offset=0):
    symbols = {}
    for name, size in STATE.items():
        symbols[name] = offset
        offset += size
    return symbols


def state_records():
    definitions = [named_record(name) + pack("<IB", offset, 0) for name, offset in state_symbols().items()]
    # The compiler splits PUBDEFs by encoded name and record size.
    cuts = (0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 89, 97, 105, 113, 121, 129, 138, 145, 153, 162, len(definitions))
    publics = [(0x91, b"\1\5" + b"".join(definitions[i:j])) for i, j in zip(cuts, cuts[1:])]
    return flat_records(0, 0x29, STATE_HEADERS, publics, bss_size=sum(STATE.values()))


# The initialized heap has a self-referential free-list sentinel. WASM
# supplies two names for its block head and a label on the prev field.
HEAP_DATA = {
    "_lot7p_dos_limit": 0, "_lot7p_heap_block_head": 4, "_lot7p_heap_anchor": 4,
    "_lot7p_heap_tail": 8, "_lot7p_heap": 12, "_lot7p_heap_last_free_block": 44,
    "_lot7p_program_break": 52, "_lot7p_stack_top": 56, "_lot7p_dos_extender_kind": 60,
    "_lot7p_heap_grow_size": 64,
}
HEAP_BSS = {"_lot7p_heap_clean": 0, "_lot7p_errno_value": 4}
HEAP_INITIAL = pack("<17I", 256, 0, 0, 0, 0, 40, 0, 0xffffffff, 0, 0, 0, 40, 40, 0, 0, 0, 16)
HEAP_LINKS = ((20, 40), (44, 40), (48, 40))


def character_table():
    """Derive all Watcom class bits from ASCII, including the EOF slot."""
    result = bytearray(257)
    for ch in range(128):
        if ch < 32 or ch == 127:
            bits = 3 if 9 <= ch <= 13 else 1
        elif ch == 32:
            bits = 0x0a
        elif 48 <= ch <= 57:
            bits = 0x38
        elif 65 <= ch <= 90:
            bits = 0x58 if ch <= 70 else 0x48
        elif 97 <= ch <= 122:
            bits = 0x98 if ch <= 102 else 0x88
        else:
            bits = 0x0c
        result[ch+1] = bits
    return bytes(result)


RT_DATA = {
    "_lot7p_character_class": 0, "_lot7p_console_lookahead": 260, "_lot7p_default_stream_translation": 264,
    "_lot7p_raw_command_line": 268, "_lot7p_program_name": 272,
    "_lot7p_argument_count": 276, "_lot7p_argument_vector": 280,
    "_lot7p_environment_source": 284, "_lot7p_dos_major_version": 290,
    "_lot7p_environment_vector": 292, "_lot7p_environment_mask": 296, "_lot7p_temp_seed_value": 300,
    "_lot7p_mpu_port": 304, "_lot7p_mpu_delay": 308, "_lot7p_mpu_delay_option": 312,
    "_lot7p_random_state": 324,
    "_lot7p_dma_error": 328, "_lot7p_dma_ok_message": 332,
    "_lot7p_dma_invalid_channel_message": 348, "_lot7p_dma_reserved_channel_message": 380,
    "_lot7p_dma_unknown_error_message": 408,
}
RT_BSS = {"_lot7p_stream_list": 0, "_lot7p_game_argument_vector": 4,
          "_lot7p_game_argument_count": 8, "_lot7p_delay_iterations": 12}
RT_INITIAL = character_table() + bytes(3) + pack("<II", 0, 0x100) + bytes(36)
RT_INITIAL += pack("<II12sI", 0x330, 500, b"MPUDELAY", 1)
RT_INITIAL += pack("<I16s32s28s24s", 0, b"DMA channel ok.", b"DMA channel out of valid range.",
                   b"Unsupported DMA channel.", b"Unknown DMA error code.")
RT_BASE = len(HEAP_INITIAL) + gf1.GF_STORED

IO_DATA = {
    "_lot7p_dos_error_table": 0, "_lot7p_file_create_mask": 20, "_lot7p_handle_table_count": 24,
    "_lot7p_handle_flags": 108, "_lot7p_standard_streams": 112, "_lot7p_stderr_buffer_flags": 177,
    "_lot7p_standard_streams_end": 632,
}
IO_BSS = {"_lot7p_dos_error_value": 0}
IO_BASE = RT_BASE + len(RT_INITIAL)
IO_LINKS = ((108, 28),)


def io_initial(base):
    """WASM supplies a local offset. WLINK rebases the pointer into DATA."""
    modes = (1, 2, 2, 3, 2) + (0,) * 15
    records = b"".join(pack("<6IH", 0, 0, 0, flags, fd if flags else 0, 0, 0)
                       for fd, flags in enumerate(modes))
    errors = bytes((0, 9, 1, 1, 11, 6, 4, 5, 5, 5, 2, 3, 255, 255, 7, 8, 6, 8, 1, 255))
    return errors + pack("<23I", 0, 20, *modes, base + 28) + records + pack("<I", 0x61)


# The last, empty paragraph-aligned vector BSS fixes the class alignment.
GF_BOOT_BASE = IO_BASE + len(io_initial(0))
BSS_START = (GF_BOOT_BASE + gf1.INIT_SIZE + 15) & ~15
HEAP_STATE = {**HEAP_DATA, **{k: BSS_START + v for k, v in HEAP_BSS.items()}}
GF_STATE = gf1.state_symbols(len(HEAP_INITIAL), BSS_START + 8)
RT_ZERO = BSS_START + 8 + gf1.GF_ZERO
RT_STATE = {**{k: RT_BASE + v for k, v in RT_DATA.items()}, **{k: RT_ZERO + v for k, v in RT_BSS.items()}}
IO_ZERO = RT_ZERO + 16
IO_STATE = {**{k: IO_BASE + v for k, v in IO_DATA.items()}, "_lot7p_dos_error_value": IO_ZERO}
ENGINE_BASE = IO_ZERO + 4
HEAP_UNITS = {
    "erraddr": "errno_address", "heapinit": "initialize_heap_growth", "heaptail": "heap_tail_size",
    "dpmialoc": "allocate_dpmi_region", "rtbrk": "runtime_break", "growheap": "heap_retry_allocation",
    "malloc": "allocate_memory", "free": "release_memory",
}


def data_state_records(module, data, bss, initial, zero_size, links=()):
    def publics(symbols):
        return b"".join(named_record(k) + pack("<HB", v, 0) for k, v in symbols.items())

    # WASM uses segment 2 for initialized DATA and segment 3 for BSS.
    records = [
        (0x80, named_record(module + ".asm")),
        (0x96, b"\0\4FLAT\4CODE\5_TEXT\4DATA\5_DATA\3BSS\4_BSS"),
        (0x99, b"\xa9" + bytes(4) + b"\4\3\1"),
        (0x99, b"\xa9" + pack("<I", len(initial)) + b"\6\5\1"),
        (0x99, b"\xa9" + pack("<I", zero_size) + b"\x08\7\1"),
        (0x9a, b"\2"),
        (0x90, b"\0\2" + publics(data)),
        (0x90, b"\0\3" + publics(bss)),
        (0x88, b"\0\xa2\1"),
    ]
    cut = gf1.GF_DATA_CUT if module == "gfstate" else len(initial)
    records.append((0xa0, b"\2\0\0" + initial[:cut]))
    if module == "gfstate":
        records.append((0xa0, pack("<BH", 2, cut) + initial[cut:]))
    if links:
        records.append((0x9d, b"".join(bytes((0xe4, site, 0x54, 2)) for site, _ in links)))
    return records + [(0x8a, b"\0")]


def heap_state_records():
    return data_state_records("hpstate", HEAP_DATA, HEAP_BSS, HEAP_INITIAL, 8, HEAP_LINKS)


def heap_symbols(symbols):
    """Validate the module of each call target and the shared break restore."""
    if symbols.get("hpstate") != HEAP_STATE:
        raise ValueError("Incorrect WLINK heap state or aliases")
    targets = {}
    for module, stem in {**HEAP_UNITS, "nomem": "heap_expand", "memalloc": "heap_allocate"}.items():
        exports = SUPPORT_EXPORTS.get(stem)
        if module == "memalloc":
            exports = ASSEMBLY_SPANS[module][2]
        if exports is None:
            exports = {REPLACEMENTS[f"src/game/{stem}.asm"]["symbol"]: 0}
        owners = symbols.get(module, {})
        first = owners.get(next(iter(exports)))
        if type(first) is not int or first < 7 or owners != {k: first + off for k, off in exports.items()}:
            raise ValueError(f"Incorrect native heap entry in {module}")
        targets.update(owners)
    return targets


def heap_operands(fragment, start, targets):
    operands, writes = [], []
    for b in fragment.bindings:
        site, name = b.offset, b.symbol
        addend = int.from_bytes(fragment.data[site:site+4], "little")
        if getattr(b, "kind", "abs32") == "rel32":
            if addend or name not in targets or fragment.data[site-1:site] != b"\xe8":
                raise ValueError("Incorrect native heap call")
            value = targets[name] - (start + site + 4)
        else:
            fields = {"_lot7p_dos_limit": (0, 2), "_lot7p_heap": (0, 8, 12, 16, 20)}
            if (name not in HEAP_STATE or addend not in fields.get(name, (0,))
                    or addend != getattr(b, "symbol_addend", 0)):
                raise ValueError("Incorrect native heap field")
            value = HEAP_STATE[name] + addend
            writes.append((start + site, value))
        operands.append((site, name, value))
    return tuple(operands), writes


def loader_records(fixups, code_size, state_size, stored=0, data_fixups=(), code_fixups=(), data_code_fixups=()):
    """Validate the source and destination object independently for every LE write."""
    if not 0 <= stored <= state_size:
        raise ValueError("Native DATA exceeds its object")
    code_pages = (code_size + 4095) // 4096
    pages = [[] for _ in range(code_pages + (stored + 4095) // 4096)]
    # Most CODE fields address DATA. The two interrupt table addresses
    # and protected-mode callback addresses point back into CODE.
    text = [(s, 2, t) for s, t in fixups] + [(s, 1, t) for s, t in code_fixups]
    data = [(s, 2, t) for s, t in data_fixups] + [(s, 1, t) for s, t in data_code_fixups]
    for entries, limit, first in ((text, code_size, 0), (data, stored, code_pages)):
        last = -4
        for site, obj, target in sorted(entries):
            extent = code_size if obj == 1 else state_size
            if not last + 4 <= site <= limit - 4 or not 0 <= target < extent:
                raise ValueError("Invalid or overlapping native fixup")
            last = site
            wide = target >= 0x10000
            for page in range(site // 4096, (site + 3) // 4096 + 1):
                field = pack("<BBhB", 7, 16 if wide else 0, site - 4096 * page, obj)
                pages[first + page].append(field + target.to_bytes(4 if wide else 2, "little"))
    # In this response file the CODE and DATA contributions each arrive
    # in address order. WLINK prepends a new 512-byte block when the next
    # complete record would overflow. Within a block it preserves order.
    offsets, data = bytearray(4), bytearray()
    for records in pages:
        blocks = [bytearray()]
        for record in records:
            if len(blocks[-1]) + len(record) > 512:
                blocks.append(bytearray())
            blocks[-1].extend(record)
        for block in reversed(blocks):
            data.extend(block)
        offsets.extend(pack("<I", len(data)))
    return offsets + data


def check_loader_records(actual, expected, count):
    """Match the complete directory and the physical order of every page."""
    size = (count + 1) * 4
    if len(actual) != len(expected) or len(actual) < size or actual[:size] != expected[:size]:
        raise ValueError("Incorrect native fixup directory")
    for page in range(count):
        begin, end = unpack_from("<II", expected, 4 * page)
        if actual[size+begin:size+end] != expected[size+begin:size+end]:
            raise ValueError(f"Changed native loader write or order on page {page+1}")


def trial_code(blob, fixups=(), state_size=0, initial=b"", data_fixups=(), code_fixups=(), data_code_fixups=()):
    """Verify the WLINK code pages, zero-fill objects and every loader record."""
    if blob[:2] != b"MZ" or len(blob) < 64:
        raise ValueError("Missing native trial MZ header")
    base = unpack_from("<I", blob, 60)[0]
    if blob[base:base+4] != b"LE\0\0" or len(blob) < base + 0xc4:
        raise ValueError("Missing native trial LE header")

    def field(offset):
        return unpack_from("<I", blob, base + offset)[0]

    count, at, final = field(0x14), field(0x80), field(0x2c)
    if (not count or not 0 < final <= 4096 or at + (count - 1) * 4096 + final != len(blob)
            or (field(0x18), field(0x1c), field(0x20), field(0x24), field(0x28)) != (1, 0, 3, 4096, 4096)
            or (field(0x40), field(0x44), field(0x48)) != (0xc4, 3, 0x10c)
            or base + 0x10c > len(blob) or len(initial) > state_size):
        raise ValueError("Unexpected native trial pages or entry")
    size = field(0xc4)
    stored = initial.rstrip(b"\0")
    code_pages = (size + 4095) // 4096
    data_pages = (len(stored) + 4095) // 4096
    if not size or code_pages + data_pages != count:
        raise ValueError("Unexpected native CODE or DATA length")
    # WLINK zero-pads CODE to a page only if DATA has stored pages.
    padding = (code_pages * 4096 - size) if stored else 0
    if at + size + padding + len(stored) != len(blob) or blob[at+size:] != bytes(padding) + stored:
        raise ValueError("Wrong native page padding or initialized DATA")
    state_at = 0x10000 + ((size + 65535) & ~65535)
    stack_at = state_at + ((state_size + 65535) & ~65535)
    objects = pack("<18I", size, 0x10000, 0x2045, 1, code_pages, 0,
                   state_size, state_at, 0x2043, code_pages + 1, data_pages, 0,
                   4096, stack_at, 0x2043, count + 1, 0, 0)
    table, pages, records = [base + field(i) for i in (0x40, 0x48, 0x68)]
    # WLINK elides the high zero bytes of the last startup pointer. They
    # belong to the initialized image and are present after zero-fill.
    if (len(initial) + 4095) // 4096 != data_pages:
        raise ValueError("Missing initialized DATA page")
    expected = loader_records(fixups, size, state_size, len(initial), data_fixups, code_fixups, data_code_fixups)
    imports = records + len(expected)
    if (blob[table:pages] != objects or not pages + count * 4 <= records < imports < at
            or blob[pages:pages+4*count] != b"".join(pack(">I", i << 8) for i in range(1, count+1))
            or field(0x6c) != field(0x68) + 4 * (count + 1)
            or base + field(0x70) != imports or field(0x70) != field(0x78)
            or blob[imports] != 0):
        raise ValueError("Wrong native object, page or fixup layout")
    check_loader_records(blob[records:imports], expected, count)
    return blob[at:at+size]


def linked_symbols(text):
    result, names = {}, set()
    for line in text.splitlines():
        heading = re.fullmatch(r"Module: (\w+)\.obj\(.+\)", line)
        public = re.fullmatch(r"(\d{4}):([0-9a-fA-F]{8})[+*]?\s+(\w+)", line)
        if heading:
            name = heading[1]
            if name in result:
                raise ValueError("Duplicate WLINK module")
            result[name] = {}
        elif public:
            if not result or public[3] in names or public[1] != ("0002" if name in ("engstate", "gfboots", "hpstate", "gfstate", "rtstate", "iostate") else "0001"):
                raise ValueError("Unowned, misplaced or duplicate WLINK public")
            result[name][public[3]] = int(public[2], 16)
            names.add(public[3])
    return result


ASSEMBLY_SPANS = {
    "dosgtime": ("get_dos_date", 53, {"get_dos_date": 0, "get_dos_time": 27}),
    "idigits": ("integer_digits", 37, {"_lot7p_integer_digits": 0}),
    "ldigits": ("scan_integer_digits", 37, {"_lot7p_long_digits": 0}),
    "memalloc": ("heap_allocate", 443, {"__MemAllocator": 0, "__MemFree": 176}),
    "chp": ("truncate_floating_integer", 31, {"__CHP": 0}),
    "ini87386": ("probe_fpu_generation", 45, {"__init_80x87": 0}),
    "amodf": ("split_floating_fraction", 302,
              {"lot7p_split_fraction_": 0, "lot7p_digits_to_double_": 144, "lot7p_normalize_binary64_": 219}),
    "intdec": ("runtime_output_and_digits", 467,
               {"lot7p_digit_count_": 0, "lot7p_round_integer_": 58,
                "lot7p_digits_string_": 170, "lot7p_get_powers_": 284}),
    "rtfill": ("fill_pattern", 140, {"fill_pattern": 0, "fill_pattern_dwords": 49, "lot7p_fill_pattern_": 0}),
    "rtcmp": ("compare_strings_words", 161, {"compare_strings_words": 0}),
    "int386xa": ("execute_dos_interrupt", 984, {
        "lot7p_execute_interrupt_": 0, "lot7p_execute_extended_interrupt_": 91,
        "interrupt_stubs": 216, "interrupt_breakpoint": 225,
    }),
    # Shared returns belong to the original callers' neighboring units.
    "restregs": (None, 58, {"lot7p_return_six_": 0, "lot7p_return_five_": 1,
                            "lot7p_return_screen_text_": 7, "lot7p_return_palette_": 13,
                            "lot7p_return_grid_": 19, "lot7p_return_map_": 7, "lot7p_return_text_": 19,
                            "lot7p_return_node_": 25, "lot7p_return_vesa_": 30,
                            "lot7p_disable_interrupts_": 35, "lot7p_enable_interrupts_": 37,
                            "lot7p_return_trace_": 7, "lot7p_return_nudge_": 39, "lot7p_return_span_": 47,
                            "lot7p_return_visibility_": 52}),
    "wallret": ("wall_vertex_return", 7, {"lot7p_return_wall_": 0}),
    "sampret": ("sample_channel_return", 8, {"lot7p_channel_return_": 0}),
    "gfports": ("voice_support_35b89", 94, {"lot7p_voice_io_delay_": 0, "lot7p_rebase_voice_ports_": 20}),
    "gfenter": ("voice_support_35c03", 30, {"lot7p_try_enter_voice_": 0}),
    "gfleave": ("voice_support_35c22", 54, {"lot7p_leave_voice_critical_": 0}),
    "gfdram": ("voice_support_36544", 426, {"lot7p_test_voice_memory_": 0}),
}


# Original Watcom modules occupy adjacent spans that the NASM build also
# assembles independently. Keep both the complete public table and the seam.
DECIMAL_PAIRS = {
    "amodf": (144, "runtime_decimal_digits"),
    "intdec": (284, "get_decimal_power_table"),
}


def check_decimal_module(module, code):
    def call(site, target):
        operand = (target - site - 5).to_bytes(4, "little", signed=True)
        if code[site:site+5] != b"\xe8" + operand:
            raise ValueError("Incorrect Watcom decimal call")

    if len(code) != ASSEMBLY_SPANS[module][1]:
        raise ValueError("Incomplete decimal object")
    if module == "amodf":
        call(114, 219)  # ModF
        call(201, 219)  # ZBuf2F
    elif module == "intdec":
        call(2, 284)
        call(284, 465)
        powers = [0, *(10**i for i in range(20)), (1 << 64) - 1]
        high_first = b"".join(pack("<II", n >> 32, n & 0xffffffff) for n in powers)
        if code[289:] != high_first + b"\x5f\xc3":
            raise ValueError("Incorrect CS-relative powers or return path")
    else:
        raise ValueError("Unrecognized decimal object")


def wasm_code(blob, module):
    """Require contiguous CODE and the complete WASM public and fixup tables."""
    def name(text):
        return bytes([len(text)]) + text.encode("ascii")

    _, size, exports = ASSEMBLY_SPANS[module]
    header = [
        (0x80, name(module + ".asm")),
        (0x96, b"\0\4FLAT\4CODE\5_TEXT\4DATA\5_DATA"),
        (0x99, b"\x69" + size.to_bytes(4, "little") + b"\4\3\1"),
        (0x99, b"\xa9" + bytes(4) + b"\6\5\1"),
        (0x9a, b"\2"),
        (0x90, b"\0\1" + b"".join(name(k) + v.to_bytes(2, "little") + b"\0" for k, v in exports.items())),
    ]
    code = bytearray()
    data_start = None
    fields = []
    while len(blob) >= 4:
        n = int.from_bytes(blob[1:3], "little") + 3
        if n < 4 or n > len(blob) or sum(blob[:n]) & 255:
            raise ValueError("Bad WASM record length or checksum")
        tag, body, blob = blob[0], blob[3:n-1], blob[n:]
        if header:
            if (tag, body) != header.pop(0):
                raise ValueError("Unexpected WASM segment or public")
        elif tag == 0xa0 and body[:3] == b"\1" + len(code).to_bytes(2, "little") and len(body) > 3:
            data_start = len(code)
            code.extend(body[3:])
        elif tag == 0x9d and module == "int386xa":
            # One 32-bit segment-relative fixup attached to each loader's
            # LEDATA. The frame is FLAT and the target is _TEXT.
            if (data_start is None or len(body) != 5 or body[0] != 0xe4 or body[2:] != b"\x14\1\1"
                    or data_start + body[1] + 4 > len(code)):
                raise ValueError("Unexpected WASM interrupt relocation")
            fields.append(data_start + body[1])
            data_start = None
        elif tag == 0x8a and body == b"\0" and not blob and len(code) == size:
            if module == "int386xa":
                if tuple(fields) != INTERRUPT_LEAS:
                    raise ValueError("Missing or displaced WASM interrupt relocation")
                check_interrupt_module(code, exports["interrupt_stubs"])
            return bytes(code)
        elif tag != 0x88:
            raise ValueError("Noncontiguous or relocatable WASM object")
    raise ValueError("Incomplete WASM object")


def check_interrupt_slots(code):
    if len(code) != 768:
        raise ValueError("Unexpected interrupt slot table size")
    for vector in range(256):
        expected = b"\xcc\x90\xc3" if vector == 3 else bytes((0xcd, vector, 0xc3))
        if code[3*vector:3*vector+3] != expected:
            raise ValueError(f"Wrong interrupt slot {vector}")


# Complete direct calls or tail jumps to an already linked compiler module.
# Bind by public and owner. The map address is independent of the original.
RUNTIME_LINKS = {
    "delay_milliseconds_thunk": ("delay", "lot7p_delay_milliseconds_", 1, 0xe9),
    "open_handle": ("sopen", "lot7p_open_shared_handle_", 22, 0xe8),
    "signed_integer_to_string": ("utoa", "lot7p_unsigned_integer_to_string_", 19, 0xe8),
    "signed_long_to_string": ("ultoa", "lot7p_unsigned_long_to_string_", 19, 0xe8),
    "format_hex_field": ("itoa", "lot7p_signed_integer_to_string_", 17, 0xe8),
    "runtime_vector_get": ("getvect", "lot7p_get_interrupt_vector_", 4, 0xe8),
    "invalid_argument_error": ("erraddr", "lot7p_errno_address_", 1, 0xe8),
    "format_uppercase": ("upper", "lot7p_ascii_uppercase_", 13, 0xe8),
    "radix_value": ("lower", "lot7p_ascii_lowercase_", 25, 0xe8),
    "scan_decode_hex_digit": ("lower", "lot7p_ascii_lowercase_", 15, 0xe8),
    "runtime_zero_forward": ("zero", "lot7p_runtime_zero_result_", 1, 0xe9),
}


# The digit tables are in CODE. A DATA relocation to an equal string
# would not work with MOV DL,CS:[EDX+...].
DIGIT_TABLES = {
    "unsigned_integer_to_string": ("idigits", "integer_digits", "_lot7p_integer_digits"),
    "unsigned_long_to_string": ("ldigits", "scan_integer_digits", "_lot7p_long_digits"),
}


def digit_operand(stem, fragment, symbols):
    module, table, public = DIGIT_TABLES[stem]
    if type(fragment) is not Abs32Fragment or len(fragment.bindings) != 1:
        raise ValueError("Wrong integer digit operand count")
    field, = fragment.bindings
    define = "DIGITS_TABLE" if module == "idigits" else "INTEGER_DIGITS"
    target = symbols.get(module, {}).get(public)
    if (type(target) is not int or target < 7 or symbols[module] != {public: target}
            or field != Abs32Binding(36, public, define, f"src/game/{table}.asm")
            or fragment.data[33:40] != bytes.fromhex("2e8a9200000000")):
        raise ValueError("Incorrect CS-relative digit lookup")
    return (36, public, target)


def runtime_transfer(stem, fragment, start, symbols):
    module, public, offset, opcode = RUNTIME_LINKS[stem]
    if type(fragment) is not Rel32Fragment or len(fragment.bindings) != 1:
        raise ValueError("Unexpected runtime transfer count")
    b, = fragment.bindings
    target = symbols.get(module, {}).get(public)
    entry = REPLACEMENTS.get(b.target_source, {})
    if (entry.get("symbol") != public or b.offset != offset or b.symbol != public
            or fragment.data[offset-1:offset+4] != bytes([opcode]) + bytes(4)
            or type(target) is not int or target < 7 or symbols[module] != {public: target}):
        raise ValueError("Unqualified native runtime transfer")
    return ((offset, public, target - (start + offset + 4)),)


# Keep the compiler's public names, including the signed wrapper and
# three math entries that share a single external errno call.
INTEGER_WRAPPERS = {INTEGER_WRAPPER_PUBLIC: 0, INTEGER_WRAPPER_SIGNED_PUBLIC: INTEGER_WRAPPER_SIGNED_OFFSET}
MPU_PUBLICS = {MpuFragment.public: 0, **dict(MpuFragment.exports)}
RUNTIME_PUBLICS = {
    "integer_wrappers": INTEGER_WRAPPERS, "math_errno": MATH_EXPORTS["math_errno"],
    "mpu401": MPU_PUBLICS,
    "patch_file_seek": {"lot7p_patch_file_seek_": 0, "lot7p_patch_seek_end_": 28},
}
RUNTIME_OWNERS = {
    "lot7p_random_state_address_": "rngaddr", "lot7p_write_text_byte_": "fputc",
    "lot7p_command_line_option_value_": "getopt", "lot7p_ascii_to_integer_": "atoi",
    "lot7p_set_dos_error_": "doserr", "lot7p_get_handle_flags_": "getflags",
    "lot7p_set_handle_flags_": "setflags", "lot7p_read_stream_handle_": "rawread",
    "lot7p_raw_write_handle_": "rawwrite", "lot7p_open_shared_handle_": "sopen",
    "lot7p_close_handle_": "closefd", "lot7p_seek_handle_": "seekfd", "lot7p_tell_handle_": "tellfd",
    "lot7p_allocate_stream_slot_": "newslot", "lot7p_release_stream_slot_": "strslot",
    "lot7p_allocate_stream_buffer_": "strbuf", "lot7p_parse_stream_mode_": "mode",
    "lot7p_open_stream_handle_": "opnstrm", "lot7p_open_shared_stream_": "fsopen",
    "lot7p_flush_streams_with_flags_": "flushall", "lot7p_flush_stream_": "fflush",
    "lot7p_close_stream_internal_": "closestr", "lot7p_close_stream_": "fclose",
    "lot7p_seek_stream_": "fseek", "lot7p_tell_stream_": "ftell", "lot7p_refill_stream_": "refill",
    "lot7p_read_unbuffered_byte_": "getbyte", "lot7p_read_stream_byte_": "fgetc",
    "lot7p_read_text_byte_": "readtxt", "lot7p_read_console_input_": "readcon",
    "lot7p_make_temp_name_": "tempname", "lot7p_temp_name_seed_": "tempseed",
    "lot7p_remove_file_": "remove", "lot7p_delete_file_": "dropfile", "lot7p_hex_digit_": "hex",
    "lot7p_copy_bytes_": "copybyte", "lot7p_parse_command_arguments_": "splitarg",
    "lot7p_compare_strings_ignore_case_": "stricmp", "lot7p_compare_string_prefix_ignore_case_": "strnicmp",
    "lot7p_strlen_": "strtail",
    "lot7p_signed_integer_to_string_": "itoa",
    "lot7p_save_segment_registers_": "segread", "lot7p_dos_interrupt_segments_": "int386x",
    "lot7p_execute_interrupt_": "int386xa",
    "lot7p_runtime_platform_37530_": "radix", "lot7p_runtime_platform_373f0_": "strto",
    "lot7p_errno_address_": "erraddr", "lot7p_ascii_lowercase_": "lower",
    "lot7p_initialize_stream_mode_": "strmode", "lot7p_is_terminal_": "isatty",
    "lot7p_allocate_memory_": "malloc", "lot7p_release_memory_": "free",
}
RUNTIME_STATE = {
    "_lot7p_delay_iterations": ("calibrate_delay", RT_STATE["_lot7p_delay_iterations"]),
    "_lot7p_random_state": ("runtime_initialized_state", RT_STATE["_lot7p_random_state"]),
    "_lot7p_mpu_port": ("sound_driver_data", RT_STATE["_lot7p_mpu_port"]),
    "_lot7p_mpu_delay": ("sound_driver_data", RT_STATE["_lot7p_mpu_delay"]),
    "_lot7p_mpu_delay_option": ("shared_data", RT_STATE["_lot7p_mpu_delay_option"]),
    **{key: ("runtime_file_and_opl_data", IO_STATE[key]) for key in
       ("_lot7p_handle_flags", "_lot7p_handle_table_count", "_lot7p_file_create_mask", "_lot7p_dos_error_table")},
    **{key: ("runtime_initialized_state", IO_STATE[key]) for key in
       ("_lot7p_standard_streams", "_lot7p_standard_streams_end", "_lot7p_stderr_buffer_flags")},
    "_lot7p_dos_error_value": ("dos_error_address", IO_STATE["_lot7p_dos_error_value"]),
    **{key: ("sound_driver_data", RT_STATE[key]) for key in
       ("_lot7p_raw_command_line", "_lot7p_program_name", "_lot7p_environment_source",
        "_lot7p_temp_seed_value", "_lot7p_dos_major_version")},
    **{key: ("runtime_voice_music_fpu_data", RT_STATE[key]) for key in
       ("_lot7p_environment_vector", "_lot7p_environment_mask")},
    **{key: ("runtime_initialized_state", RT_STATE[key]) for key in ("_lot7p_argument_count", "_lot7p_argument_vector")},
    **{key: ("main_wrapper", RT_STATE[key]) for key in ("_lot7p_game_argument_count", "_lot7p_game_argument_vector")},
    "_lot7p_console_lookahead": ("sound_driver_data", RT_STATE["_lot7p_console_lookahead"]),
    "_lot7p_character_class": ("shared_data", RT_STATE["_lot7p_character_class"]),
    "_lot7p_default_stream_translation": ("runtime_initialized_state", RT_STATE["_lot7p_default_stream_translation"]),
    "_lot7p_stream_list": ("runtime_initialized_state", RT_STATE["_lot7p_stream_list"]),
    "_lot7p_dos_extender_kind": ("sound_driver_data", HEAP_STATE["_lot7p_dos_extender_kind"]),
}
RUNTIME_TYPES = {
    "calibrate_delay": Abs32Fragment, "delay_milliseconds": Abs32Fragment,
    "mpu401": MpuFragment, "patch_file_seek": Rel32Fragment,
    "write_stream_character": Mixed32Fragment, "put_string": MathFragment,
    "format_emit_byte": Rel32Fragment, "random_state_address": Abs32Fragment,
    "random_seed": Rel32Fragment, "random_next": Rel32Fragment,
    **dict.fromkeys(("dos_error_address", "temp_name_seed", "set_handle_flags"), Abs32Fragment),
    **dict.fromkeys(("close_handle", "delete_file", "raw_write_handle", "read_handle", "read_stream_handle",
                     "read_stream_line", "remove_file", "seek_handle", "set_handle_raw_mode", "tell_handle"),
                    Rel32Fragment),
    **dict.fromkeys(("allocate_stream_slot", "close_runtime_streams_from", "close_stream", "close_stream_internal",
                     "flush_stream", "flush_streams_with_flags", "get_handle_flags", "handle_length",
                     "initialize_standard_streams", "make_temp_name", "open_shared_handle", "open_shared_stream",
                     "open_stream", "open_stream_handle", "read_stream_byte", "read_stream_items", "read_text_byte",
                     "read_unbuffered_byte", "refill_stream", "reopen_stream", "seek_stream", "set_dos_error",
                     "tell_stream", "build_command_arguments", "has_command_line_option", "command_line_option_value",
                     "copy_environment", "find_environment_value"), Mixed32Fragment),
    "format_fixed_point": Mixed32Fragment,
    "dos_interrupt": Rel32Fragment, "dos_interrupt_segments": Rel32Fragment,
    "integer_wrappers": Rel32Fragment, "math_errno": MathFragment,
    **dict.fromkeys(("string_to_integer", "ascii_to_integer", "scan_parse_specifier", "scan_skip_whitespace",
                     "initialize_stream_mode", "parse_stream_mode", "allocate_stream_buffer",
                     "release_stream_slot"), Mixed32Fragment),
    **dict.fromkeys(("get_interrupt_vector", "read_console_input", "read_console_byte",
                     "console_input_available"), Abs32Fragment),
}


def runtime_operands(stem, fragment, start, symbols):
    """Resolve the already qualified OMF fields from this trial's public owners."""
    if type(fragment) is not RUNTIME_TYPES[stem] or not fragment.bindings:
        raise ValueError("Incorrect native runtime fragment")
    operands, writes = [], []
    for b in fragment.bindings:
        pos, public = b.offset, b.symbol
        kind = "rel32" if type(fragment) is Rel32Fragment else getattr(b, "kind", "abs32")
        # The DOS environment selector is the high word of a 16:32 pointer.
        addend = 4 if (stem, pos, public, kind) == ("copy_environment", 23, "_lot7p_environment_source", "abs32") else 0
        if (kind not in ("abs32", "rel32") or type(pos) is not int or pos < 1
                or fragment.data[pos:pos+4] != pack("<I", addend) or getattr(b, "symbol_addend", 0) != addend):
            raise ValueError("Unexpected runtime field or addend")
        if kind == "rel32":
            module = RUNTIME_OWNERS.get(public)
            owner = symbols.get(module, {})
            target = owner.get(public)
            opcode = 0xe9 if (stem, pos, public) == ("remove_file", 1, "lot7p_delete_file_") else 0xe8
            if module is None or type(target) is not int or target < 7 or fragment.data[pos-1] != opcode:
                raise ValueError("Incorrect native runtime call")
            if module == "int386xa":
                source, _, exports = ASSEMBLY_SPANS[module]
                if (b.target_source != f"src/game/{source}.asm"
                        or owner != {name: target + n for name, n in exports.items()}):
                    raise ValueError("Incorrect native interrupt dispatcher")
            elif module == "strtail":
                exports = SUPPORT_EXPORTS["string_tail"]
                base = target - exports[public]
                if (b.target_source != "src/game/string_tail.asm" or base < 7
                        or owner != {key: base + off for key, off in exports.items()}):
                    raise ValueError("Incorrect length entry in the string module")
            elif owner != {public: target} or REPLACEMENTS.get(b.target_source, {}).get("symbol") != public:
                raise ValueError("Incorrect native runtime owner")
            value = target - (start + pos + 4)
        else:
            source, value = RUNTIME_STATE.get(public, (None, None))
            # The error accessor anchors BSS in the startup module. Other users refer to the accessor.
            if stem == "dos_error_address" and public == "_lot7p_dos_error_value":
                source = "runtime_entry"
            module = "hpstate" if public in HEAP_STATE else "iostate" if public in IO_STATE else "rtstate"
            if (source is None or b.target_source != f"src/game/{source}.asm"
                    or symbols.get(module, {}).get(public) != value):
                raise ValueError("Incorrect native runtime data reference")
            value += addend
            writes.append((start + pos, value))
        operands.append((pos, public, value))
    return tuple(operands), writes


def gf1_port_transfers(fragment, start, symbols):
    """Both test bytes must use the linked OUT and IN entry points."""
    if type(fragment) is not Rel32Fragment or (fragment.data, fragment.bindings) != GF1_MODULES[GF1_DETECT][:2]:
        raise ValueError("Unexpected GF1 card detection object")
    result = []
    for b in fragment.bindings:
        module = "inbyte" if b.symbol == "lot7p_read_port_byte_" else "outbyte"
        table = symbols.get(module, {})
        target = table.get(b.symbol)
        if type(target) is not int or target < 7:
            raise ValueError("Missing GF1 byte port helper")
        expected = {b.symbol: target}
        if module == "inbyte":
            expected["lot7p_port_read_end_"] = target + 8
        if (table != expected or REPLACEMENTS[b.target_source]["symbol"] != b.symbol
                or fragment.data[b.offset-1:b.offset+4] != b"\xe8" + bytes(4)):
            raise ValueError("Invalid GF1 byte port call or helper")
        result.append((b.offset, b.symbol, target - (start + b.offset + 4)))
    return tuple(result)


DMA_UNITS = {
    "dmatab": ("dma_channel_descriptors", bytes, {"_lot7p_dma_channels": 0}),
    "dmaerr": ("dma_error_message", DmaErrorFragment,
               {"lot7p_dma_error_message_": 16, "lot7p_dma_error_end_": 76}),
    "dmacheck": ("dma_validate_channel", Mixed32Fragment,
                 {"lot7p_dma_validate_channel_": 0, "lot7p_dma_validate_end_": 56}),
    "dmaports": ("dma_ports", Mixed32Fragment,
                 {"lot7p_dma_program_transfer_": 0, "lot7p_dma_current_address_": 216,
                  "lot7p_dma_remaining_count_": 308}),
}


def dma_operands(module, stem, fragment, start, symbols, fixups, code_fixups):
    """Keep channel descriptors in CODE, the status and message strings in DATA."""
    owner, expected, exports = DMA_UNITS[module]
    public = next(iter(exports))
    base = symbols[module][public] - exports[public]
    if (stem != owner or type(fragment) is not expected or symbols[module] !=
            {name: base + offset for name, offset in exports.items()}):
        raise ValueError("Incorrect DMA module or displaced public")
    if module == "dmatab":
        return ()
    if module == "dmaerr":
        code_fixups.extend((start + site, start + delta) for site, delta in fragment.internal_targets)
    operands = []
    for binding in fragment.bindings:
        site, name = binding.offset, binding.symbol
        if binding.symbol_addend or fragment.data[site:site+4] != bytes(4):
            raise ValueError("Unexpected DMA operand addend")
        if name == "lot7p_dma_validate_channel_":
            source = "dma_validate_channel"
            if binding.kind != "rel32" or fragment.data[site-1] != 0xe8:
                raise ValueError("Incorrect DMA validation call")
            value = symbols["dmacheck"][name] - (start + site + 4)
        else:
            if binding.kind != "abs32":
                raise ValueError("Incorrect DMA reference")
            if name == "_lot7p_dma_channels":
                source = "dma_channel_descriptors"
                value = symbols["dmatab"][name]
                code_fixups.append((start + site, value))
            else:
                source = "runtime_file_and_opl_data" if name == "_lot7p_dma_error" else "shared_data"
                if name not in RT_DATA or not name.startswith("_lot7p_dma_") or symbols["rtstate"] != RT_STATE:
                    raise ValueError("Incorrect DMA state")
                value = RT_STATE[name]
                fixups.append((start + site, value))
        if binding.target_source != f"src/game/{source}.asm":
            raise ValueError("Incorrect DMA target owner")
        operands.append((site, name, value))
    return tuple(operands)


RELOCATABLE = (EngineFragment, EngineExitFragment, Rel32Fragment, Abs32Fragment, Mixed32Fragment, MathFragment,
               VoiceResetFragment, VoiceIncrementFragment, VoiceFlagFragment, VibratoFragment, DmaErrorFragment,
               MidiTracksFragment, MpuFragment, VoiceConfigFirstFragment, VoiceConfigSecondFragment)


@dataclass(frozen=True)
class LinkedSpan:
    offset: int
    code: bytes
    # Values are object-relative offsets or signed distances from the operand end.
    operands: tuple = ()

    def covers(self, fragment, defines, original):
        """Relocated spans must agree with the same qualified object in both layouts."""
        if not self.operands:
            # The retrace loop has an engine object contract but no fixups.
            # Require the registered template and both builds to agree.
            if type(fragment) is EngineFragment:
                return not fragment.bindings and self.code == fragment.bind(defines) == original
            return type(fragment) not in RELOCATABLE and self.code == original
        return self.agrees(fragment) and original == fragment.bind(defines)

    def agrees(self, fragment):
        if type(fragment) not in RELOCATABLE:
            return False
        if len(self.code) != len(fragment) or len(self.operands) != len(fragment.bindings):
            return False
        template = fragment.data
        if type(fragment) is MpuFragment:
            # These calls and the last note-off tail transfer stay in the
            # same contribution. Resolve them from the checked public offsets.
            template = bytearray(template)
            for transfer in fragment.transfers:
                site = transfer.offset
                opcode = 0xe9 if site == 265 else 0xe8
                if template[site-1:site+4] != bytes([opcode]) + bytes(4):
                    return False
                template[site:site+4] = pack("<i", MPU_PUBLICS[transfer.symbol] - (site + 4))
        if type(fragment) is MidiTracksFragment:
            # Verify the call to the other public in MIDITRK against the
            # map-checked entry at +40. It needs no LE relocation.
            if template[153:158] != b"\xe8" + bytes(4):
                return False
            template = template[:154] + pack("<i", 40 - 158) + template[158:]
        if type(fragment) in (VibratoFragment, DmaErrorFragment):
            # Both switches have four local destinations. The DMA extractor
            # normalizes the original offsets to zero, while GF1 retains them.
            template = bytearray(template)
            for site, delta in fragment.internal_targets:
                if template[site:site+4] != pack("<I", delta if type(fragment) is VibratoFragment else 0):
                    return False
                template[site:site+4] = pack("<I", self.offset + delta)
        previous = 0
        for (position, symbol, value), binding in zip(self.operands, fragment.bindings):
            relative = type(fragment) is Rel32Fragment or getattr(binding, "kind", "abs32") == "rel32"
            if ((position, symbol) != (binding.offset, binding.symbol)
                    or self.code[previous:position] != template[previous:position]
                    or self.code[position:position+4] != value.to_bytes(4, "little", signed=relative)):
                return False
            previous = position + 4
        return self.code[previous:] == template[previous:]


@dataclass(frozen=True)
class AssembledSpan(LinkedSpan):
    assembly: Abs32Fragment | Mixed32Fragment | None = None

    def covers(self, fragment, defines, original):
        return (fragment is None and self.agrees(self.assembly)
                and original == self.assembly.bind(defines))


GAME_AUDIO_EXPORTS = {
    "audio_dma": {"lot7p_begin_audio_dma_": 0, "lot7p_program_audio_dma_": 78},
    "load_sample_file": {"lot7p_load_sample_file_": 0},
    "mix_audio_samples": {"lot7p_mix_audio_samples_": 0},
    "start_sample_channel": {"lot7p_start_sample_channel_": 0},
    "midi_tracks": {"lot7p_midi_read_number_": 0, "lot7p_midi_read_delta_": 40, "lot7p_midi_reset_tracks_": 112},
}


def check_audio_publics(stem, symbols):
    offsets = GAME_AUDIO_EXPORTS[stem]
    first = symbols.get(next(iter(offsets)))
    if first is None or symbols != {public: first + offset for public, offset in offsets.items()}:
        raise ValueError("Wrong game audio publics or DMA fall-through")


ENGINE_CALLEES = {
    "intersct": ("lot7p_intersect_segments_",), "fseek": ("lot7p_seek_stream_",),
    "fread": ("lot7p_read_stream_items_",), "rtfill": ("lot7p_fill_pattern_",),
    "netqueue": ("lot7p_send_ipx_", "lot7p_queue_serial_byte_"),
    "sendpkt": ("lot7p_send_game_packet_",), "crc": ("lot7p_packet_checksum_",),
    "ipxnodes": ("lot7p_register_node_", "lot7p_unregister_node_"),
    "inbyte": ("lot7p_read_port_byte_",), "rstvec": ("lot7p_restore_serial_vectors_",),
    "sampret": ("lot7p_channel_return_",), "sndload": ("lot7p_load_sample_file_",),
    "strtail": ("lot7p_strlen_",), "malloc": ("lot7p_allocate_memory_",),
    "artcache": ("lot7p_reset_tile_cache_", "lot7p_allocate_tile_"),
    "remap": ("lot7p_remap_palette_",), "vgaline": ("lot7p_draw_vga_line_",),
    "outword": ("lot7p_write_port_word_",), "fillbyte": ("lot7p_fill_bytes_",),
    "int386x": ("lot7p_dos_interrupt_segments_",), "int386": ("lot7p_dos_interrupt_",),
    "dosmem": ("lot7p_call_real_mode_interrupt_",), "copybyte": ("lot7p_copy_bytes_",),
    "closefd": ("lot7p_close_handle_",), "openfd": ("lot7p_open_handle_",),
    "seekfd": ("lot7p_seek_handle_",), "readfd": ("lot7p_read_handle_",),
    "strcpy": ("lot7p_string_copy_",), "loadtile": ("lot7p_load_tile_",),
    "atlas": ("lot7p_draw_atlas_text_",), "sprites": ("lot7p_reset_sprites_", "lot7p_link_sprite_"),
}


def engine_callees(symbols):
    result = symbols["restregs"] | symbols["wallret"] | symbols["inside"]
    for owner, names in ENGINE_CALLEES.items():
        for name in names:
            if name not in symbols.get(owner, {}):
                raise ValueError(f"Missing WLINK public {name} in {owner}")
            result[name] = symbols[owner][name]
    return result


def engine_targets(fragment, start, state, exits, local=None):
    resolved, fixups = [], []
    for binding in fragment.bindings:
        site = binding.offset
        name = binding.symbol
        if getattr(binding, "kind", "abs32") == "rel32":
            internal = binding.define == "LOCAL_PUBLIC"
            targets = local if internal else exits
            opcode = engine_opcode(binding)
            if not targets or name not in targets or fragment.data[site-len(opcode):site+4] != opcode + bytes(4):
                raise ValueError("Invalid native engine call or exit")
            value = targets[name] - (start + site + 4)
        else:
            addend = int.from_bytes(fragment.data[site:site+4], "little")
            if name not in state or not 0 <= addend < STATE[name]:
                raise ValueError("Unresolved native engine array or field")
            value = state[name] + addend
            fixups.append((start + site, value))
        resolved.append((site, name, value))
    return tuple(resolved), fixups


def verify(directory, compiled):
    symbols = linked_symbols((directory / "TRIAL.MAP").read_text(encoding="ascii"))
    modules = {name: stem for _, sources in UNITS.values() for name, stem in sources.items()}
    if (list(symbols) != ["start", "hpstate", "gfstate", "rtstate", "iostate", *ASSEMBLY_SPANS, *modules]
            or symbols["start"] != {"trial_start": 0} or symbols["engstate"] != state_symbols(ENGINE_BASE)):
        raise ValueError("Unexpected WLINK module order, start or data ownership")
    check_legacy_flat_records((directory / "ENGSTATE.OBJ").read_bytes(), state_records(), STATE_HEADERS)
    check_legacy_flat_records((directory / "HPSTATE.OBJ").read_bytes(), heap_state_records(), ())
    gf_object = (directory / "GFSTATE.OBJ").read_bytes()
    gf_initial = gf1.initial_state(gf_object)
    gf_records = data_state_records("gfstate", gf1.GF_DATA, gf1.GF_BSS, gf_initial, gf1.GF_ZERO)
    check_legacy_flat_records(gf_object, gf_records, ())
    if symbols["gfstate"] != GF_STATE:
        raise ValueError("Incorrect GF1 data ownership or offset")
    rt_object = (directory / "RTSTATE.OBJ").read_bytes()
    check_legacy_flat_records(rt_object, data_state_records("rtstate", RT_DATA, RT_BSS, RT_INITIAL, 16), ())
    if symbols["rtstate"] != RT_STATE:
        raise ValueError("Incorrect runtime data ownership or offset")
    io_object = (directory / "IOSTATE.OBJ").read_bytes()
    io_records = data_state_records("iostate", IO_DATA, IO_BSS, io_initial(0), 4, IO_LINKS)
    check_legacy_flat_records(io_object, io_records, ())
    if symbols["iostate"] != IO_STATE:
        raise ValueError("Incorrect file table or stream ownership")
    check_legacy_flat_records((directory / "GFBOOTS.OBJ").read_bytes(), gf1.initializer_records())
    if symbols["gfboots"] != {gf1.INIT_TABLE: GF_BOOT_BASE}:
        raise ValueError("Incorrect GF1 startup table ownership or offset")
    gf_targets = gf1.code_symbols(symbols)
    startup, startup_links = gf1.startup_table(GF_BOOT_BASE, gf_targets)
    heap_targets = heap_symbols(symbols)
    state_size = (ENGINE_BASE + sum(STATE.values()) + 15) & ~15
    code = (directory / "TRIAL.EXE").read_bytes()
    # Only inspect instructions after the LE bounds, permissions and fixups pass.
    claims, fixups, occupied = {}, [], set()
    code_fixups = []
    assembled = dict(gf1.ASSEMBLED)

    def claim(source, start, expected, operands=()):
        addresses = range(start, start + len(expected))
        if source in claims or start < 7 or occupied.intersection(addresses):
            raise ValueError(f"Invalid or overlapping WLINK span for {source}")
        occupied.update(addresses)
        claims[source] = (start, expected, operands)

    for module, (stem, size, exports) in ASSEMBLY_SPANS.items():
        source = f"src/game/{stem}.asm" if stem else None
        begin = symbols[module].get(next(iter(exports)))
        if begin is None or symbols[module] != {k: begin+v for k, v in exports.items()}:
            raise ValueError("Displaced WASM public")
        obj = (directory / (module.upper() + ".OBJ")).read_bytes()
        if module in gf1.ASM_MODULES:
            if module == "gfdram":
                assembled[source] = gf1.dram_fragment(obj)
            check_legacy_flat_records(obj, gf1.assembly_records(module, assembled.get(source)), ())
            for public, (owner, _) in gf1.ASM_MODULES[module].items():
                path = f"src/game/{owner}.asm"
                piece = assembled[path]
                start = symbols[module][public]
                operands, writes = gf1.operands(piece, start, GF_STATE, gf_targets)
                claim(path, start, piece.data, operands)
                fixups.extend(writes)
            continue
        fresh = wasm_code(obj, module)
        if module == "dosgtime":
            if fresh != bytes.fromhex("5251538bd8b42acd2166894b0288730188138843042bc05b595ac3"
                                      "5251538bd8b42ccd21882b884b018873028853032bc05b595ac3"):
                raise ValueError("Changed Watcom DOS date or time routine")
            claim(source, begin, fresh[:27])
            claim("src/game/get_dos_time.asm", begin + 27, fresh[27:])
            continue
        if module in ("idigits", "ldigits"):
            if fresh != b"0123456789abcdefghijklmnopqrstuvwxyz\0":
                raise ValueError("Incorrect integer digit alphabet")
        if module in ("chp", "ini87386"):
            check_x87_member(module, fresh)
        if module == "int386xa":
            table = symbols[module]["interrupt_stubs"]
            check_interrupt_slots(fresh[216:])
            for name, offset, length in INTERRUPT_PARTS:
                path = f"src/game/{name}.asm"
                piece = fresh[offset:offset+length]
                fields = tuple((site-offset, "interrupt_stubs", table)
                               for site in INTERRUPT_LEAS if offset <= site < offset + length)
                if fields:
                    site, public, target = fields[0]
                    binding = Abs32Binding(site, public, "INTERRUPT_STUBS", "src/game/interrupt_stubs.asm")
                    assembled[path] = Abs32Fragment(piece, (binding,))
                    code_fixups.append((begin + offset + site, target))
                claim(path, begin+offset, piece, fields)
            continue
        if module == "restregs" and fresh != bytes.fromhex(
                "5d5f5e5a595bc3 5d5f5ec20800 5d5f5e595bc3 5d5f5ec20400 83c404ebe2 83c428ebde"
                "fac3 fbc3 83c4105d5f5e59c3 83c424ebd9 5d5f5ec21000"):
            raise ValueError("Unexpected native register restores")
        if module == "sampret" and fresh != bytes.fromhex("83c4145d5f5e59c3"):
            raise ValueError("Unexpected shared channel return")
        if module == "wallret" and fresh != bytes.fromhex("89d85e5a595bc3"):
            raise ValueError("Unexpected shared wall return")
        if module == "memalloc":
            check_heap_module(fresh)
            claim(source, begin, fresh[:171])
            claim("src/game/heap_release.asm", begin + 171, fresh[171:])
        elif module in DECIMAL_PAIRS:
            check_decimal_module(module, fresh)
            seam, second = DECIMAL_PAIRS[module]
            claim(source, begin, fresh[:seam])
            claim(f"src/game/{second}.asm", begin + seam, fresh[seam:])
        else:
            claim(source, begin, fresh)
    for name, stem in modules.items():
        if name in ("engstate", "gfboots"):
            continue
        entries = {s: e for s, e in REPLACEMENTS.items()
                   if e["source"] == f"src/c/{stem}.c" and Path(s).stem == ALIASES.get(stem, Path(s).stem)}
        if not entries:
            raise ValueError(f"Missing source registration {stem}")
        obj = (directory / (name.upper() + ".OBJ")).read_bytes()
        for source, entry in entries.items():
            fresh = extract_compiled(obj, entry)
            start = symbols[name].get(entry["symbol"])
            if fresh != compiled[source] or start is None:
                raise ValueError(f"Unverified native object for {source}")
            operands = ()
            if name in DMA_UNITS:
                start -= entry.get("entry_offset", 0)
                operands = dma_operands(name, stem, fresh, start, symbols, fixups, code_fixups)
            elif name in HEAP_UNITS:
                if stem != HEAP_UNITS[name] or type(fresh) not in (Abs32Fragment, Mixed32Fragment):
                    raise ValueError("Incorrect heap object owner or type")
                operands, writes = heap_operands(fresh, start, heap_targets)
                fixups.extend(writes)
            elif stem in ("runtime_strings", "string_copy", "string_tail", "copy_bytes", "heap_expand"):
                if symbols[name] != {k: start+v for k, v in SUPPORT_EXPORTS[stem].items()}:
                    raise ValueError("Displaced memory or string public")
            elif stem == "far_string_length":
                narrow = symbols[name].get("lot7p_far_string_length_")
                if narrow is None or symbols[name] != {k: narrow+v for k, v in LENGTH_PUBLICS.items()}:
                    raise ValueError("Displaced wide string loop or shared return")
            elif stem == "format_exponent":
                first = symbols[name].get("lot7p_format_exponent_")
                if first is None or symbols[name] != {k: first+v for k, v in FIELD_PUBLICS.items()}:
                    raise ValueError("Displaced exponent or mantissa entry")
            elif stem in GAME_AUDIO_EXPORTS or type(fresh) in (EngineFragment, EngineExitFragment):
                if stem in GAME_AUDIO_EXPORTS:
                    check_audio_publics(stem, symbols[name])
                elif symbols[name] != {k: start+v for k, v in ENGINE_EXPORTS[stem].items()}:
                    raise ValueError("Displaced engine public")
                callees = engine_callees(symbols)
                operands, writes = engine_targets(fresh, start, symbols["engstate"], callees, symbols[name])
                fixups.extend(writes)
            elif name in gf1.C_MODULES:
                if entry["symbol"] not in gf1.C_MODULES[name]:
                    raise ValueError("Unexpected GF1 compiler public")
                if type(fresh) is VibratoFragment:
                    if name != "gfvib" or entry.get("entry_offset") != 16:
                        raise ValueError("Displaced GF1 phase table or entry")
                    start -= 16
                    code_fixups.extend((start + site, start + delta) for site, delta in fresh.internal_targets)
                operands, writes = gf1.operands(fresh, start, GF_STATE, gf_targets, code_fixups)
                fixups.extend(writes)
            elif stem == "audio_list":
                first = symbols[name].get("lot7p_list_insert_")
                if first is None or symbols[name] != {"lot7p_list_insert_": first, "lot7p_list_remove_": first+40}:
                    raise ValueError("Displaced AudioLib list public")
            elif stem == "gf1_detect_card":
                if symbols[name] != {GF1_DETECT: start}:
                    raise ValueError("Unexpected GF1 detector public")
                operands = gf1_port_transfers(fresh, start, symbols)
            elif stem == "make_physical_address":
                if symbols[name] != {entry["symbol"]: start, "lot7p_end_pack_": start + len(fresh)}:
                    raise ValueError("Displaced GF1 address companion")
            elif stem in DIGIT_TABLES:
                if symbols[name] != {entry["symbol"]: start}:
                    raise ValueError("Additional unsigned conversion public")
                field = digit_operand(stem, fresh, symbols)
                operands = (field,)
                code_fixups.append((start + field[0], field[2]))
            elif stem in RUNTIME_TYPES:
                exports = RUNTIME_PUBLICS.get(stem, {entry["symbol"]: 0})
                if symbols[name] != {k: start+v for k, v in exports.items()}:
                    raise ValueError("Displaced native runtime public")
                operands, writes = runtime_operands(stem, fresh, start, symbols)
                fixups.extend(writes)
            elif stem in RUNTIME_LINKS:
                if symbols[name] != {entry["symbol"]: start}:
                    raise ValueError("Additional runtime public")
                operands = runtime_transfer(stem, fresh, start, symbols)
            elif any(k in entry for k in ("rel32", "abs32", "mixed32")):
                raise ValueError(f"Unverified WLINK operands in {source}")
            claim(source, start, template_bytes(fresh), operands)

    initial = HEAP_INITIAL + gf_initial + RT_INITIAL + io_initial(IO_BASE) + startup
    links = HEAP_LINKS + tuple((IO_BASE + site, IO_BASE + target) for site, target in IO_LINKS)
    text = trial_code(code, fixups, state_size, initial, links, code_fixups, startup_links)
    if len(text) != max(occupied) + 1:
        raise ValueError("Unexpected trailing native CODE outside the last heap entry")
    if text[:7] != bytes.fromhex("b8004c0000cd21"):
        raise ValueError("Changed native entry")
    # The game branches into the last six bytes of tile_copy. The
    # independent link uses a named exit with identical stack cleanup.
    tail = symbols["tilecopy"]["lot7p_tile_copy_"] + 312
    exit_at = symbols["restregs"]["lot7p_return_visibility_"]
    if text[tail:tail+6] != text[exit_at:exit_at+6]:
        raise ValueError("Visibility exit differs from the tile-copy return")
    fields = symbols["fmtexp"]["lot7p_format_exponent_"]
    check_decimal_returns(text[fields:fields+265])
    gf1.check_companions(text, gf_targets)
    for module, public in (("dmaerr", "lot7p_dma_error_end_"), ("dmacheck", "lot7p_dma_validate_end_")):
        end = symbols[module][public]
        if text[end:end+3] != bytes.fromhex("31c0c3"):
            raise ValueError("Incorrect excluded DMA companion")
    seek_end = symbols["patchsek"]["lot7p_patch_seek_end_"]
    if text[seek_end:seek_end+9] != bytes.fromhex("5589e531c089ec5dc3"):
        raise ValueError("Incorrect excluded patch seek companion")
    spans = {}
    for source, (start, template, operands) in claims.items():
        actual = text[start:start+len(template)]
        if source in assembled:
            span = AssembledSpan(start, actual, operands, assembled[source])
        else:
            span = LinkedSpan(start, actual, operands)
        if operands:
            # WLINK chooses its own data and exit addresses. Check each
            # operand and every intervening instruction byte against its OMF.
            fragment = assembled[source] if source in assembled else compiled[source]
            if not span.agrees(fragment):
                raise ValueError(f"Changed WLINK instructions or operands for {source}")
        elif actual != template:
            raise ValueError(f"WLINK changed {source}")
        if source is not None:
            spans[source] = span
    return spans
