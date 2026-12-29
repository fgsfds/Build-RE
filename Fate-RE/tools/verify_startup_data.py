"""Verify the packed C data and its consumers in the original Fate demo."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse

from bind_initialized_data import bind_data_fields, verify_data_span
from check_start_hook import image
from compare_exe import TARGET_SHA256
from le_fixups import read_le_fixups
from match_objects import read_object
from omf_fixups import read_externals, read_fixups
from omf_identity import records

# DS offsets and sizes are independent of Watcom's segment numbering.
# Public names, byte offsets and incoming LE counts follow in storage order.
UNITS = {
    'gmflags': ('initial game flags', 0x0, 4, (
        ('_startup_flags', 0, 0),
    )),
    'modtext': ('level modification and status strings', 0x58, 160, (
        ('_restore_extension', 0, 1), ('_restore_copy_prefix', 7, 1),
        ('_restore_space', 13, 1), ('_restore_mod_extension', 15, 1),
        ('_restore_copy_options', 20, 1), ('_restore_copy_error', 33, 1),
        ('_save_extension', 72, 1), ('_save_copy_prefix', 79, 1),
        ('_save_mod_extension_and_space', 85, 1), ('_save_copy_options', 91, 1),
        ('_save_copy_error', 104, 1), ('_number_format', 140, 4),
        ('_invalid_difficulty_message', 144, 1),
    )),
    'chgtext': ('level transition diagnostics and modification extension', 0x288, 80, (
        ('_save_error', 0, 1), ('_discard_error', 36, 1), ('_mod_extension', 72, 1),
    )),
    'pathtext': ('sprite path and navigation diagnostics', 0x2d8, 264, (
        ('_destination_scan_limit_message', 0, 1),
        ('_destination_search_limit_message', 33, 1), ('_sprite_scan_limit_message', 77, 1),
        ('_sprite_search_limit_message', 111, 1), ('_route_bad_waypoint', 160, 1),
        ('_route_missing_terminator', 210, 1),
    )),
    'acttext': ('actor restoration diagnostic and fatal error newline', 0x3e0, 48, (
        ('_restore_actor_sector_error', 0, 1), ('_error_newline', 44, 1),
    )),
    'loadtext': ('board loader extensions, diagnostics and sounds', 0x410, 270, (
        ('_destination_map_extension', 0, 1), ('_modified_map_extension', 5, 1),
        ('_numbered_board_extension', 10, 1), ('_custom_start_missing_board', 17, 1),
        ('_default_start_missing_board', 48, 1), ('_door_limit_message', 79, 1),
        ('_numbered_extension', 116, 1), ('_custom_start_missing_numbered_board', 123, 1),
        ('_default_start_missing_numbered_board', 154, 1),
        ('_board_not_found_message', 188, 1), ('_board_door_limit_message', 205, 1),
        ('_door_sound', 244, 4), ('_status_depletion_sound', 260, 1),
    )),
    'hlttext': ('player status, effects and network diagnostics', 0x51e, 190, (
        ('_active_status_format', 0, 1), ('_depleted_status_message', 12, 1),
        ('_door_close_sound', 26, 2), ('_slime_sound', 42, 1), ('_impact_sound', 52, 2),
        ('_water_sound', 61, 3), ('_switch_sound', 71, 2), ('_listener_view_format', 82, 1),
        ('_frame_out_of_sync_text', 102, 1), ('_frame_missed_packet_text', 115, 1),
        ('_teleport_sound_name', 138, 2), ('_rotate_local_lead_message', 150, 1),
        ('_rotate_remote_lead_format', 168, 1),
    )),
    'crushtxt': ('crusher setup, activation and update diagnostics', 0x1368, 992, (
        ('_crush_invalid_sector_text', 0, 1), ('_crush_invalid_bank_text', 31, 1),
        ('_crush_init_invalid_text', 62, 1), ('_crush_init_limit_text', 93, 1),
        ('_dispatch_invalid_bank', 126, 1), ('_dispatch_disabled_bank', 158, 1),
        ('_lookup_invalid_bank', 193, 1), ('_lookup_disabled_bank', 217, 1),
        ('_crusher_bad_sector', 244, 1), ('_crusher_null_record', 281, 1),
        ('_crushed_sprite_bad_sector', 315, 1), ('_crushed_sprite_null_record', 352, 1),
        ('_null_crusher_sound', 385, 1), ('_crusher_index_error', 414, 1),
        ('_crusher_inactive_error', 445, 1), ('_crusher_sector_error', 489, 1),
        ('_crusher_lookup_error', 522, 1), ('_trigger_bad_bank', 566, 1),
        ('_trigger_inactive_bank', 596, 1), ('_trigger_bad_sector', 640, 1),
        ('_trigger_bad_entry', 672, 1), ('_crusher_update_bad_bank', 716, 1),
        ('_crusher_update_disabled', 745, 1), ('_crusher_update_bad_sector', 781, 1),
        ('_activate_bad_bank', 808, 1), ('_activate_disabled', 837, 1),
        ('_activate_bad_sector', 869, 1), ('_activate_bad_slot', 900, 1),
        ('_invalid_flatten_sector', 936, 1), ('_invalid_crush_sprite', 970, 1),
    )),
    'ipxtext': ('network startup diagnostics', 0x18cc, 120, (
        ('_ipx_missing_error', 0, 1), ('_ipx_socket_error', 22, 1),
        ('_ipx_allocation_error', 50, 1), ('_conventional_memory_error', 81, 1),
    )),
    'filetext': ('stream allocation diagnostic', 0x1ec0, 48, (
        ('_allocation_error_message', 0, 1),
    )),
    'puzdefs': ('navigation and puzzle state defaults', 0x127e4, 16, (
        ('_route_loaded_board', 0, 2), ('_puzzle_clock_alignment', 2, 0),
        ('_last_tile_step', 4, 2), ('_puzzle_solved', 8, 4), ('_key_sprite_consumed', 12, 2),
    )),
    'pandefs': ('input and audio pan defaults', 0x12c28, 200, (
        ('_weapon_charge', 0, 3), ('_input_defaults', 2, 0), ('_close_hit_last_tick', 6, 5),
        ('_close_hit_frame', 10, 3), ('_adjust_view_held', 12, 4),
        ('_mouse_history_index', 13, 4), ('_primary_button_latch', 15, 4),
        ('_secondary_button_latch', 17, 4), ('_button_alternate', 19, 4),
        ('_input_alignment', 21, 0), ('_audio_pan_table', 24, 1), ('_audio_driver', 168, 7),
        ('_audio_flag_a', 172, 4), ('_audio_flag_b', 176, 4), ('_audio_level_a', 180, 5),
        ('_audio_level_b', 184, 5), ('_audio_reserved', 188, 0),
        ('_sample_bytes_read', 196, 1),
    )),
    'crshdefs': ('crusher sound and view state', 0x13bb0, 16, (
        ('_dispatch_crush_silent', 0, 2), ('_crush_view_kick', 4, 5),
        ('_crush_view_reserved', 5, 0),
    )),
    'viddefs': ('Build video and capture defaults', 0x13fe6, 430, (
        ('_video_alignment', 0, 0), ('_video_dos_buffer_size', 2, 2),
        ('_video_dos_allocation', 6, 6), ('_software_framebuffer', 10, 22),
        ('_vesa_probe_attempted', 14, 3), ('_vesa_pm_set_window', 15, 7),
        ('_vesa_pm_set_display_start', 19, 3), ('_permanentupdate', 23, 4),
        ('_current_vesa_bank', 24, 5), ('_moustat', 28, 2), ('_chainstat', 29, 39),
        ('_chainnumpages', 30, 11), ('_transarea', 34, 16), ('_totalarea', 38, 6),
        ('_beforedrawrooms', 42, 4), ('_stereofps', 46, 10), ('_current_brightness', 50, 8),
        ('_palette_lock', 54, 3), ('_art_tile_cache', 55, 3), ('_art_size', 59, 4),
        ('_art_cache_bytes', 63, 5), ('_pow2char', 67, 55), ('_pow2long', 75, 22),
        ('_smostwallcnt', 203, 23), ('_xdimen', 207, 26), ('_tablesloaded', 211, 2),
        ('_qsetmode', 212, 26), ('_translucency_table', 216, 6), ('_paletteloaded', 220, 4),
        ('_coldist', 221, 3), ('_permhead', 229, 7), ('_permtail', 233, 6),
        ('_capture_sequence', 237, 6), ('_pcx_header', 239, 1),
        ('_capture_palette16', 367, 1), ('_editstatus', 415, 8), ('_picking_x', 417, 10),
        ('_shutdown_art_handle', 421, 6), ('_debug_tile_loads', 425, 1),
        ('_view_stack_depth', 426, 6),
    )),
    'argdefs': ('DOS extender selectors and argument defaults', 0x14194, 16, (
        ('__GDAptr', 0, 3), ('__D16Infoseg', 4, 3), ('__x386_zero_base_selector', 6, 2),
        ('__argc', 8, 3), ('__argv', 12, 6),
    )),
    'fpudefs': ('coprocessor detection flags', 0x141a8, 4, (
        ('__8087', 0, 3), ('__real87', 1, 4), ('_fpu_alignment', 2, 0),
    )),
    'exithook': ('runtime exit hooks', 0x141ac, 12, (
        ('_atexit_hook', 0, 2), ('_int23_exit_hook', 4, 2), ('_fpe_exit_hook', 8, 1),
    )),
    'crtdefs': ('CRT startup fields and FPU callback', 0x14465, 147, (
        ('_startup_alignment', 0, 0), ('__dynend', 3, 1), ('__curbrk', 7, 12),
        ('__LpCmdLine', 11, 4), ('__LpPgmName', 15, 2), ('__psp', 19, 6),
        ('__STACKLOW', 23, 4), ('__STACKTOP', 27, 2), ('_argument_workspace_size', 31, 2),
        ('_argument_workspace_end', 35, 1), ('_pending_console_char', 39, 4),
        ('_console_reserved', 43, 0), ('_exec_in_progress', 47, 2), ('__no87', 51, 2),
        ('_extender_reserved', 52, 0), ('__Extender', 53, 31), ('__ExtenderSubtype', 54, 5),
        ('__X32VM', 55, 5), ('__Envptr', 56, 2), ('__osmajor', 62, 3), ('__osminor', 63, 1),
        ('_exception_hook', 64, 2), ('_fpu_padding', 68, 0), ('_extender_config', 71, 5),
        ('_saved_vector_offset', 135, 2), ('_saved_vector_selector', 139, 2),
        ('_saved_msw_bits', 141, 5), ('_fpu_handler_installed', 143, 3),
        ('_timer_alignment', 144, 0),
    )),
    'maskdefs': ('file creation mask', 0x16ab0, 4, (
        ('_file_creation_mask', 0, 1),
    )),
    'execdefs': ('environment and DOS EXEC storage', 0x173d8, 48, (
        ('__environ', 0, 8), ('___env_mask', 4, 1), ('_exec_environment', 8, 2),
        ('_exec_environment_selector', 12, 1), ('_exec_command_tail', 14, 1),
        ('_exec_command_selector', 18, 1), ('_exec_fcb1_offset', 20, 1),
        ('_exec_fcb1_selector', 24, 1), ('_exec_fcb2_offset', 26, 1),
        ('_exec_fcb2_selector', 30, 1), ('_exec_reserved_1', 32, 1),
        ('_exec_reserved_2', 36, 1), ('_exec_saved_stack_pointer', 40, 2),
        ('_exec_saved_stack_selector', 44, 2), ('_exec_saved_data_selector', 46, 2),
    )),
    'bmpdefs': ('graphics bitmap dispatch defaults', 0x199ac, 8, (
        ('_masked_byte_op', 0, 7), ('_byte_run_op', 4, 5),
    )),
}

# Ten interior PCX header bytes and the selector of the far environment
# pointer are addressed individually, in addition to the public starts.
INTERIOR = {
    'viddefs': {247: 2, 248: 2, 249: 2, 250: 2, 251: 3, 252: 3, 253: 2, 254: 2, 305: 2, 306: 2},
    'crtdefs': {60: 3},
}

# Original CODE entries. The three exit hooks share an empty return,
# while the two bitmap callbacks must never be interchanged.
CALLBACKS = {
    'exithook': {i: ('__null_int23_exit_', 0x60352) for i in (0, 4, 8)},
    'crtdefs': {64: ('crt_argument_noop_', 0x63414)},
    'bmpdefs': {0: ('replace_masked_byte_', 0x73b60), 4: ('replace_byte_run_', 0x73b6f)},
}


def bind_callbacks(name, segment, data, externals, fixups):
    expected = CALLBACKS[name]
    symbols = {symbol: target - 0x10000 for symbol, target in expected.values()}
    if externals != [None, *symbols] or [fix.offset for fix in fixups] != list(expected):
        raise ValueError(f'{name} callback names or order differ')
    for fix in fixups:
        symbol, _ = expected[fix.offset]
        if (fix.target != (2, externals.index(symbol))
                or data[fix.offset:fix.offset + 4] != bytes(4)):
            raise ValueError(f'{name} wrong callback or addend at {fix.offset}')
    return bind_data_fields(segment, data, externals, fixups, symbols)


def sections(name, blob):
    """Require complete initialized storage, including iterated zero fills."""
    kind, ds, size, fields = UNITS[name]
    storage = blob
    if name in CALLBACKS:
        # Parse dependencies on the unmodified object. The strict scalar
        # reader can then validate continuity of LEDATA and LIDATA alone.
        storage = b''.join(row for row in records(blob) if row[0] not in (0x8c, 0x9c, 0x9d))
    segments, publics = read_object(storage, scalar_size=size)
    segment, = (i for i, part in enumerate(segments) if part and part['data'])
    part = segments[segment]
    if (part['name'] != '_DATA' or part['cls'] != 'DATA'
            or publics != [(segment, off, symbol) for symbol, off, _ in fields]):
        raise ValueError(f'{name} initialized public layout differs')
    data = bytes(part['data'])
    targets = {}
    if name in CALLBACKS:
        data, targets = bind_callbacks(name, segment, data, read_externals(blob),
                                       read_fixups(blob, allow_unfixed_lidata=True))
    return {'_DATA': (kind, ds, data, targets, set(targets))}


def check_consumers(name, pointers):
    from bind_network_init import DATA as network
    from verify_c_leaf import DATA_OFFSETS

    _, ds, size, fields = UNITS[name]
    for symbol, offset, _ in fields:
        for addresses in (DATA_OFFSETS, network):
            if symbol in addresses and addresses[symbol] != ds + offset:
                raise ValueError(f'{name} conflicts with the CODE binding for {symbol}')
    base = 0x80000 + ds
    wanted = Counter({offset: uses for _, offset, uses in fields if uses})
    wanted.update(INTERIOR.get(name, {}))
    actual = Counter(value - base for value in pointers.values() if base <= value < base + size)
    if wanted != actual:
        raise ValueError(f'{name} incoming DATA references differ')
    return sum(actual.values())


def verify(name, exe, blob, loaded=None, pointers=None):
    if loaded is None:
        if sha256(exe).hexdigest() != TARGET_SHA256:
            raise ValueError('Unknown FATE.EXE')
        loaded = image(exe)
    if pointers is None:
        pointers = read_le_fixups(exe)['pointers']
    kind, ds, payload, targets, code_sites = sections(name, blob)['_DATA']
    count = check_consumers(name, pointers)
    row = verify_data_span(exe, blob, name + '.obj', kind, ds, payload, targets,
                           code_sites=code_sites, loaded=loaded, pointers=pointers)
    return [dict(row, object_segment='_DATA', incoming_sites=count)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    exe = args.exe.read_bytes()
    if sha256(exe).hexdigest() != TARGET_SHA256:
        raise ValueError('Unknown FATE.EXE')
    loaded, pointers = image(exe), read_le_fixups(exe)['pointers']
    rows = [verify(name, exe, (args.build / (name + '.obj')).read_bytes(), loaded, pointers)[0]
            for name in UNITS]
    print(f"PASS: {len(rows)} DATA objects, {sum(r['bytes'] for r in rows)} initialized bytes, "
          f"{sum(r['incoming_sites'] for r in rows)} incoming sites and "
          f"{sum(r['le_targets'] for r in rows)} callback pointers")


if __name__ == '__main__':
    main()
