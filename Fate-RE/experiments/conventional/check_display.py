"""Verify the gameplay frame and menu renderers with two WLINK releases."""
from pathlib import Path
import sys

from verify import require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from match_objects import read_object
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES
from linked_contexts import Trial, run_checks

IMAGES = {
    11392: '320c7bfc266c57b15e421872fba523c9a01877783b0caa3c7dc9dcb3d56171c0',
    10832: '1ce45b8872e365ba06ee1700f48a58303bf8bc19caa064dfa2661f30cf128d80',
}
SIZE, BSS = 37874, 0x28a300
# Two height additions use independent named sections outside this trial.
RANGES = [(0x2c43d, 3456, 237), (0x38a16, 496, 26),
          (0x38c08, 6, 0), (0x38c15, 1191, 35)]

# CODE offset, full size, absolute operands and public offsets.
UNITS = {
    'entdraw': (0, 1378, 53, {'draw_menu_entries_': 28}),
    'menurwy': (1378, 104, 7, {'menu_row_initial_y_': 0}),
    'mnplain': (1482, 182, 4, {'menu_plain_context_': 0}),
    'mnstep': (1664, 14, 1, {'menu_plain_row_step_': 0}),
    'mncenter': (1678, 58, 2, {'menu_center_context_': 0}),
    'mnslider': (1736, 289, 8, {'menu_slider_context_': 0}),
    'mnspace': (2025, 33, 1, {'slider_spacing_': 0}),
    'mntoggle': (2058, 192, 6, {'menu_toggle_context_': 0}),
    'mnright': (2250, 58, 2, {'menu_right_context_': 0}),
    'mnrowadv': (2308, 14, 1, {'menu_row_advance_': 0}),
    'mnhgtsum': (2322, 105, 2, {'menu_height_prepass_': 0}),
    'mntgrght': (2427, 98, 2, {'menu_toggle_right_context_': 0}),
    'mnframe': (2525, 1588, 56, {'menu_local52_': 28}),
    'mnreturn': (4113, 2760, 112, {
        'draw_small_tile_text_': 0,
        'draw_menu_text_': 223,
        'request_menu_redraw_': 524,
        'draw_intro_screen_': 532,
        'draw_animated_intro_': 739,
        'show_intro_': 1058,
        'menu_shared_return_': 1228,
    }),
    'mnfocus': (6873, 1735, 58, {'menu_focus_rows_': 28}),
    'mnswitch': (8608, 1560, 56, {'menu_row_switch_': 28}),
    'mnbar': (10168, 1592, 56, {'menu_slider_rows_': 28}),
    'mnlabel': (11760, 1576, 56, {'menu_toggle_rows_': 28}),
    'mnloop': (13336, 1565, 55, {'menu_row_loop_': 28}),
    'frcamera': (14901, 3419, 237, {'render_camera_pass_': 80}),
    'frselect': (18320, 3419, 237, {'render_selection_pass_': 80}),
    'frover': (21739, 3456, 237, {'render_overlay_pass_': 80}),
    'frviews': (25195, 3453, 237, {'render_viewport_pass_': 80}),
    'frcheck': (28648, 3417, 237, {'render_grid_check_': 80}),
    'rhud': (32065, 166, 13, {'render_gameplay_hud_': 0}),
    'rview': (32231, 167, 9, {'render_gameplay_view_': 0}),
    'rviewfld': (32398, 57, 0, {
        'render_view_fields_read_horizon_': 0,
        'render_view_fields_read_angle_': 5,
        'render_view_fields_read_y_': 11,
        'render_view_fields_read_x_': 16,
        'render_view_fields_read_z_': 21,
        'render_view_fields_reload_y_': 26,
        'render_view_fields_reload_x_': 31,
        'render_view_fields_world_horizon_': 36,
        'render_view_fields_world_y_': 41,
        'render_view_fields_map_angle_': 46,
        'render_view_fields_map_zoom_': 52,
    }),
    'vwzfld': (32455, 5, 0, {'render_view_fields_world_z_': 0}),
    'vport': (32460, 508, 9, {'render_gameplay_viewport_': 0}),
    'vpcase': (32968, 6, 0, {'viewport_case_top_origin_': 0, 'viewport_case_max_bottom_': 3}),
    'closehit': (32974, 188, 18, {'render_gameplay_close_hit_': 0}),
    'rfinish': (33162, 134, 9, {'render_gameplay_finish_': 0}),
    'rmid': (33296, 584, 32, {'render_gameplay_middle_': 0}),
    'rsetup': (33880, 1201, 64, {'render_gameplay_setup_': 261, 'render_gameplay_view_selected_': 1185}),
    'rcamera': (35081, 206, 20, {'render_gameplay_coordinates_': 0}),
    'rcamfld': (35287, 11, 1, {'camera_prior_z_': 0, 'camera_z_delta_': 8}),
    'rangle': (35298, 86, 5, {'render_gameplay_angle_': 0}),
    'rangsum': (35384, 3, 0, {'camera_angle_sum_': 0}),
    'rselect': (35387, 529, 38, {'render_gameplay_selection_': 0, 'render_gameplay_selection_visible_': 513}),
    'rworld': (35916, 833, 49, {
        'render_gameplay_split_advance_': 0,
        'render_gameplay_split_continue_': 18,
        'render_gameplay_world_': 29,
    }),
    'rtimed': (36749, 205, 12, {'render_gameplay_timed_message_': 0}),
    'rparam': (36954, 27, 0, {
        'render_parameter_player_si_': 0,
        'render_parameter_player_ax_': 9,
        'render_parameter_player_dx_': 18,
    }),
    'rclip': (36981, 154, 9, {
        'render_overlay_clip_before_': 0,
        'render_overlay_clip_after_': 90,
        'render_overlay_clip_store_': 145,
    }),
    'rweapon': (37135, 134, 11, {'render_gameplay_weapon_': 0}),
    'rlisten': (37269, 152, 11, {'render_listener_rank_': 0}),
    'rsector': (37421, 74, 3, {'render_sector_visibility_': 0, 'render_sector_visibility_mask_': 67}),
    'rlfinish': (37495, 290, 20, {'render_listener_finish_': 0}),
}
STORAGE = (0, 0x12c20, 0x2ca20, 0x5ac80, 0x77090, 0x173fe0, 0x18fd70, 0x1eb6a0, 0x1ffca0, 0x27c3a0, BSS)
PARTS = [f'vd{i:02d}' for i in range(len(STORAGE) - 1)]
OBJECTS = (*UNITS, 'viewcall', *PARTS, 'strstart')
HOST = {
    'allocache_': 0,
    'animate_ripple_texture_': 2,
    'apply_crush_view_kick_': 4,
    'classify_sector_hit_': 6,
    'clearview_': 8,
    'dispatch_ticks_': 10,
    'dointerpolations_': 12,
    'draw_inventory_panel_': 14,
    'draw_map_overlays_': 16,
    'draw_screen_text_': 18,
    'draw_status_banner_': 20,
    'draw_status_panel_': 22,
    'draw_weapon_overlay_': 24,
    'drawmapview_': 26,
    'drawmasks_': 28,
    'drawrooms_': 30,
    'finalize_board_state_': 32,
    'format_string_': 34,
    'measure_message_': 36,
    'menu_glyph_tile_': 38,
    'menu_plain_next_row_': 40,
    'menu_right_continue_': 42,
    'menu_slider_continue_': 44,
    'menu_toggle_continue_': 46,
    'menu_toggle_right_continue_': 48,
    'nextpage_': 50,
    'play_sound_': 52,
    'presentation_input_': 54,
    'presentation_reset_': 56,
    'restore_saved_registers_': 58,
    'restoreinterpolations_': 60,
    'rotatesprite_': 62,
    'selection_squared_distance12_': 64,
    'setview_': 66,
    'setviewback_': 68,
    'setviewtotile_': 70,
    'status_banner_cleanup_': 72,
    'strlen_': 74,
    'update_sprite_view_': 76,
}
ENTRY = {k: 37788 + v for k, v in HOST.items()}
ENTRY.update({name: start + offset for start, _, _, exports in UNITS.values()
              for name, offset in exports.items()})
TABLES = {'frviews': 0x2c43d, 'mnswitch': 0x38aa4}

# Context-specific labels in the frame section maps use the same
# offsets as the original data object.
DATA = {
    **DATA_OFFSETS,
    '_close_hit_bottom': 0x286b90,
    '_close_hit_left': 0x286b9c,
    '_close_hit_right': 0x286b98,
    '_close_hit_top': 0x286b94,
    '_close_hit_totalclock': 0x287e88,
    '_gameplay_hud_cachecount': 0x13bc0,
    '_gameplay_hud_cursor_mode': 0x3be5,
    '_gameplay_hud_error_buffer': 0x67e3c,
    '_gameplay_hud_keys': 0x6793c,
    '_gameplay_hud_status_mode': 0x2265,
    '_gameplay_hud_window_bottom': 0x286b90,
    '_gameplay_hud_window_left': 0x286b9c,
    '_gameplay_hud_window_right': 0x286b98,
    '_gameplay_hud_window_top': 0x286b94,
    '_gameplay_viewport_height': 0x287e8c,
    '_gameplay_viewport_players': 0x13ce0,
    '_gameplay_viewport_width': 0x287e90,
    '_offscreen_tile_handle': 0x203c98,
    '_offscreen_tile_lock': 0x1f9c9e,
    '_player_in_split_view': 0x6772c,
    '_player_zoom': 0x5ae1c,
    '_previous_angle': 0x209fc,
    '_previous_horizon': 0x2ca2c,
    '_previous_x': 0x2caac,
    '_previous_y': 0x2caec,
    '_previous_z': 0x2ca6c,
    '_previous_zoom': 0x2cb2c,
    '_render_view_angle': 0x6308c,
    '_render_view_horizon': 0x62f8c,
    '_render_view_sector': 0x5acfc,
    '_render_view_x': 0x5ad9c,
    '_render_view_y': 0x5ad5c,
    '_render_view_z': 0x5ad1c,
    '_viewport_age': 0x678bc,
    '_world_scale_shift': 0x3ce8,
    '_world_sectors': 0x27c3a0,
}
JUMPS = {
    ('mnplain', 60, 'menu_plain_next_row_'): b'\xe9',
    ('mnplain', 154, 'menu_plain_next_row_'): b'\xe9',
    ('mnplain', 178, 'menu_plain_next_row_'): b'\xe9',
    ('mnslider', 285, 'menu_slider_continue_'): b'\xe9',
    ('mntoggle', 188, 'menu_toggle_continue_'): b'\xe9',
    ('mnright', 54, 'menu_right_continue_'): b'\xe9',
    ('mntgrght', 94, 'menu_toggle_right_continue_'): b'\xe9',
    ('mnreturn', 735, 'restore_saved_registers_'): b'\xe9',
    ('mnreturn', 1054, 'status_banner_cleanup_'): b'\xe9',
    ('rlfinish', 266, 'restoreinterpolations_'): b'\x0f\x86',
    ('rlfinish', 286, 'restoreinterpolations_'): b'\xe9',
}


def storage(stage, body):
    host, symbols = read_object((stage / 'viewcall.obj').read_bytes())
    require(body[37785:37788] == bytes(3) and body[37788:37866] == host[1]['data'] == b'\xcc\xc3' * 39
            and body[37866:] == bytes.fromhex('00 00 66 b8 00 4c cd 21')
            and {k: x for seg, x, k in symbols if seg == 1} == HOST,
            'Changed display services, alignment or DOS exit')
    result = {}
    for part, start, end in zip(PARTS, STORAGE[:-1], STORAGE[1:], strict=True):
        segments, labels = read_object((stage / (part + '.obj')).read_bytes())
        require(not segments[1]['data'] and not segments[2]['data'] and segments[3]['name'] == '_BSS'
                and len(segments[3]['data']) == end - start and labels, f'Changed display state {part}')
        for seg, offset, name in labels:
            require(seg == 3 and name not in result and 0 <= offset < min(65536, end-start)
                    and start + offset == DATA[name], f'Misplaced display field {name}')
            result[name] = start + offset
    require(len(result) == 157, 'Incomplete display layout')
    return result


TRIAL = Trial('display', IMAGES, SIZE, BSS, UNITS, OBJECTS, ENTRY, TABLES, RANGES, storage,
              widths={'2': 369, '4': 1687}, page_count=10, site_count=2056, branch_count=428,
              whole={'mnreturn': ('show_intro_',)},
              embedded=(('frviews', 0, 0x2c43d, 80, 20), ('mnreturn', 1198, 0x38aa2, 2, 0),
                        ('mnswitch', 0, 0x38aa4, 28, 7)),
              interval_count=589, map_counts=(47, 74, 199), min_literal=2, data=DATA,
              functions=FUNCTION_ADDRESSES, jumps=JUMPS,
              local_symbols={'rsetup': {'multiply_pair_': 0, 'scale16_': 143, 'squared_distance12_': 178}})


if __name__ == '__main__':
    from display_cases import check
    run_checks(TRIAL, __doc__, check)
