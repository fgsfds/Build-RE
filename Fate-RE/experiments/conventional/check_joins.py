"""Check the panning switch, player and runtime helpers in a DOS/4G link."""
from pathlib import Path
import sys

from verify import require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from match_objects import read_object
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES
from linked_contexts import Trial, run_checks

IMAGES = {
    11392: '90dc7cdfc23917f173f3f8215f2f162b2f77d44e287420a55b80f7ba9a2dfaf9',
    10832: '7e908a3cfe258e20d161ef065cf86c6fb9328c188e5a5e71b4c7e7d8d1ae0b76',
}
SIZE, BSS = 6654, 0x28a300
RANGES = [
    (0x11e54, 320, 30), (0x19809, 1, 0), (0x19bff, 8, 0), (0x19c58, 4, 0),
    (0x19c60, 3, 0), (0x2b3ed, 9, 0), (0x2b444, 11, 2), (0x2b452, 13, 1),
    (0x2b66f, 24, 2), (0x2c433, 10, 0), (0x6039a, 14, 0), (0x603dc, 2, 0),
    (0x60409, 2, 0), (0x63201, 7, 0), (0x6326a, 8, 0), (0x63320, 11, 0),
]
# CODE offset, full size, absolute operands and public offsets.
UNITS = {
    'rtleaf': (0, 7, 0, {'min_': 0}),
    'rtirq': (7, 5, 0, {'__null_int23_exit_': 0, '_disable_': 1, '_enable_': 3}),
    'portio': (12, 33, 0, {'inp_': 0, 'outpw_': 8, 'outp_': 19}),
    'sectpan': (45, 310, 30, {'update_sector_panning_': 48}),
    'panset': (355, 319, 30, {'pan_clock_setup_': 48}),
    'panguard': (674, 322, 30, {'pan_bounds_': 48}),
    'panidx': (996, 304, 30, {'pan_index_': 48}),
    'actsect': (1300, 3079, 141, {'activate_sector_': 0}),
    'pgeom': (4379, 883, 53, {'update_player_geometry_': 0}),
    'pgfields': (5262, 163, 13, {
        'player_geometry_save_player_': 0,
        'player_geometry_read_player_': 5,
        'player_geometry_input_': 10,
        'player_geometry_player_edi_': 15,
        'player_geometry_player_word_': 19,
        'player_geometry_double_player_': 23,
        'player_geometry_mapped_sprite_': 27,
        'player_geometry_sector_': 35,
        'player_geometry_z_base_': 43,
        'player_geometry_y_base_': 49,
        'player_geometry_x_base_': 55,
        'player_geometry_stride_': 61,
        'player_geometry_read_blocking_': 65,
        'player_geometry_clear_blocking_': 72,
        'player_geometry_store_blocking_': 76,
        'player_geometry_set_blocking_': 83,
        'player_geometry_z_pointer_': 91,
        'player_geometry_y_pointer_': 94,
        'player_geometry_x_pointer_': 97,
        'player_geometry_sector_pointer_': 100,
        'player_geometry_z_value_': 103,
        'player_geometry_y_value_': 110,
        'player_geometry_x_value_': 117,
        'player_geometry_ring_carry_': 124,
        'player_geometry_store_turn_': 132,
        'player_geometry_sum_': 145,
        'player_geometry_input_offset_': 148,
        'player_geometry_has_turn_': 151,
    }),
    'pentry': (5425, 1082, 67, {'player_motion_entry_': 0}),
    'pprefix': (6507, 65, 6, {
        'deferred_clip_fields_player_': 0,
        'deferred_clip_fields_coordinate_offset_': 3,
        'deferred_clip_fields_read_y_': 7,
        'deferred_clip_fields_sector_pointer_': 14,
        'deferred_clip_fields_z_base_': 17,
        'deferred_clip_fields_read_x_': 23,
        'deferred_clip_fields_coordinate_': 30,
        'deferred_clip_fields_save_z_': 33,
        'deferred_clip_fields_reload_z_': 38,
        'deferred_clip_fields_x_pointer_': 43,
        'deferred_clip_fields_save_hit_': 49,
        'deferred_clip_fields_set_active_': 57,
    }),
    'pptail': (6572, 19, 1, {
        'prefix_tail_geometry_player_': 0,
        'prefix_tail_mouse_delta_': 5,
        'prefix_tail_lower_horizon_': 8,
        'prefix_tail_store_horizon_': 12,
    }),
    'movrej': (6591, 11, 0, {'movement_reject_tag_store_': 0}),
    'movsec': (6602, 5, 0, {'movement_read_sprite_sector_': 0}),
    'movcmp': (6607, 12, 0, {'movement_compare_sector_registers_': 0}),
    'movcwde': (6619, 2, 0, {'movement_sign_extend_short_': 0}),
}
STORAGE = (0, 0x1aa30, 0x5ac80, 0x6f870, 0x7f870, 0x2040a0, 0x2300a0, 0x27c3a0, BSS)
PARTS = [f'jd{i:02d}' for i in range(len(STORAGE) - 1)]
OBJECTS = (*UNITS, 'joincall', *PARTS, 'strstart')
HOST = {
    'getanimationgoal_': 0,
    'horizontal_clip_': 2,
    'horizontal_get_range_': 4,
    'horizontal_move_listed_': 6,
    'horizontal_push_': 8,
    'krand_': 10,
    'nextsectorneighborz_': 12,
    'play_positioned_sound_': 14,
    'play_sound_': 16,
    'select_item_': 18,
    'setanimation_': 20,
}
ENTRY = {k: 6624 + v for k, v in HOST.items()}
TABLES = {'panidx': 0x11e5e}
DATA = {
    **DATA_OFFSETS,
    '_deferred_clip_fields_active': 0x630ac,
    '_deferred_clip_fields_force_attack': 0x6f87c,
    '_deferred_clip_fields_hit_x': 0x7097c,
    '_deferred_clip_fields_hit_y': 0x7093c,
    '_deferred_clip_fields_x': 0x5ad9c,
    '_deferred_clip_fields_z': 0x5ad1c,
    '_horizontal_sprites': 0x2040a0,
    '_horizontal_turn': 0x5ac8e,
    '_horizontal_turn_history': 0x8525a,
    '_horizontal_turn_index': 0x85258,
    '_player_geometry_player_sector': 0x5acfc,
    '_player_geometry_player_sprite': 0x62f2c,
    '_player_geometry_sprite_cstat': 0x2040ac,
    '_player_geometry_turn_history': 0x8525a,
    '_player_geometry_turn_index': 0x85258,
    '_player_geometry_x': 0x5ad9c,
    '_player_geometry_y': 0x5ad5c,
    '_player_geometry_z': 0x5ad1c,
    '_prefix_tail_horizon': 0x62f8c,
}

# The other placements of these compiler contexts belong to earlier trials.
SELECTED = {
    'sectpan': ('panning_entry_', 'panning_cases_'),
    'panset': ('panning_sector_tag_', 'panning_clear_index_', 'panning_read_clock_', 'panning_clock_values_'),
    'panguard': ('panning_range_check_',),
    'panidx': ('panning_switch_',),
    'actsect': ('inventory_panel_c_epilogue_',),
    'pgeom': ('player_geometry_282_', 'player_geometry_28c_'),
    'pgfields': ('player_geometry_field_291_',),
    'pentry': ('player_entry_0_', 'player_entry_69_', 'player_entry_return_'),
    'pprefix': (
        'deferred_clip_fields_z_base',
        'deferred_clip_fields_read_x',
        'deferred_clip_fields_save_z',
        'deferred_clip_fields_reload_z',
    ),
    'pptail': ('prefix_tail_geometry_player',),
    'movrej': ('movement_reject_tag_store_',),
    'movsec': ('movement_read_sprite_sector_',),
    'movcmp': ('movement_compare_sector_registers_',),
    'movcwde': ('movement_sign_extend_short_',),
}
WHOLE = {
    'rtleaf': ('min_',),
    'rtirq': ('_disable_', '_enable_'),
    'portio': ('outp_', 'inp_', 'outpw_'),
}


def storage(stage, body):
    host, symbols = read_object((stage / 'joincall.obj').read_bytes())
    require(body[6621:6624] == bytes(3) and body[6624:6646] == host[1]['data'] == b'\xcc\xc3' * 11
            and body[6646:] == bytes.fromhex('00 00 66 b8 00 4c cd 21')
            and {k: x for seg, x, k in symbols if seg == 1} == HOST,
            'Changed joined services, alignment or DOS exit')
    result = {}
    for part, start, end in zip(PARTS, STORAGE[:-1], STORAGE[1:], strict=True):
        segments, labels = read_object((stage / (part + '.obj')).read_bytes())
        require(not segments[1]['data'] and not segments[2]['data'] and segments[3]['name'] == '_BSS'
                and len(segments[3]['data']) == end - start and labels, f'Changed player state {part}')
        for seg, offset, name in labels:
            require(seg == 3 and name not in result and 0 <= offset < min(65536, end-start)
                    and start + offset == DATA[name], f'Misplaced player field {name}')
            result[name] = start + offset
    require(len(result) == 54, 'Incomplete player layout')
    return result


TRIAL = Trial('joins', IMAGES, SIZE, BSS, UNITS, OBJECTS, ENTRY, TABLES, RANGES, storage,
              widths={'2': 83, '4': 318}, page_count=2, site_count=401, branch_count=38,
              interval_count=31, map_counts=(17, 62, 65), min_literal=1, data=DATA,
              functions=FUNCTION_ADDRESSES, selected=SELECTED, whole=WHOLE,
              embedded=(('sectpan', 0, 0x11e5e, 48, 12),))


if __name__ == '__main__':
    from join_cases import check
    run_checks(TRIAL, __doc__, check)
