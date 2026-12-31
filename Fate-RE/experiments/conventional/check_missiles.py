"""Qualify sprite motion, encounters and projectiles in a connected DOS/4G program."""
from pathlib import Path
import sys

from verify import require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from match_objects import read_object
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES
from linked_contexts import Trial, run_checks

IMAGES = {
    11392: '0f70f1cff7823d5aba90194202f157c235a17312716205180026a234d7cc34b3',
    10832: '79207f4ed1e4c0f9505630918ee4d0009b1c829d07976cb3768513f14bd24cc6',
}
BASE, SIZE, BSS = 0x10000, 36878, 0x289158
RANGES = [
    (0x111a1, 1159, 97), (0x11fdd, 1017, 50), (0x124a1, 1347, 40),
    (0x129e4, 1841, 62), (0x13860, 1343, 80), (0x19c7d, 834, 13), (0x1de8e, 1423, 64),
]
# CODE offset, entire object size, LE fields and public offsets.
UNITS = {
    'startseq': (0, 1017, 50, {'start_sequence_': 0}),
    'seqmove': (1024, 1030, 49, {'sequence_move_layout_': 0}),
    'playproj': (2054, 1347, 40, {'fire_player_projectile_': 0}),
    'ppstore': (3401, 1346, 40, {'player_shot_store_': 0}),
    'pporig': (4747, 1348, 40, {'player_shot_origin_': 0}),
    'pptrace': (6095, 1351, 40, {'player_shot_trace_': 0}),
    'ppsector': (7446, 1343, 40, {'player_shot_sector_': 0}),
    'ppaim': (8789, 1360, 40, {'player_shot_aim_': 0}),
    'encexit': (10149, 1385, 64, {'encounter_exit_context_': 160}),
    'enclatch': (11534, 1409, 64, {'encounter_latch_context_': 160}),
    'actreset': (12943, 10, 1, {'reset_second_trigger_': 0}),
    'encspawn': (12953, 1428, 64, {'encounter_spawn_context_': 160}),
    'encbyte': (14381, 112, 0, {'encounter_byte_context_': 0}),
    'pathtarg': (14493, 838, 13, {'select_sprite_path_target_': 0}),
    'ptrace': (15331, 834, 13, {'trace_sprite_target_': 0}),
    'preload': (16165, 849, 13, {'reload_trace_sector_': 0}),
    'pcache': (17014, 836, 13, {'cache_sprite_target_': 0}),
    'ptidx': (17850, 18, 0, {'sign_extend_waypoint_index_': 0, 'double_waypoint_index_': 4, 'sign_extend_waypoint_sector_': 8, 'read_origin_sector_': 12}),
    'movphys': (17868, 1343, 80, {'update_moving_sprite_physics_': 0}),
    'mpkick': (19211, 1341, 80, {'motion_kick_': 0}),
    'mpfall': (20552, 1365, 80, {'motion_fall_': 0}),
    'mpwall': (21917, 1358, 80, {'motion_wall_': 0}),
    'mploop': (23275, 1326, 80, {'motion_loop_': 0}),
    'mpfloor': (24601, 1338, 80, {'motion_floor_': 0}),
    'heldspr': (25939, 1159, 97, {'update_mouse_held_sprite_': 0}),
    'heldproj': (27098, 1153, 97, {'held_projection_setup_': 0}),
    'helddx': (28251, 1151, 97, {'held_projection_delta_': 0}),
    'actshot': (29402, 1841, 62, {'activate_sprite_at_position_': 24}),
    'apaim': (31243, 1841, 62, {'actor_aim_': 24}),
    'apfloor': (33084, 1837, 62, {'actor_origin_': 24}),
    'apcall': (34921, 1863, 62, {'actor_calls_': 24}),
}
STORAGE = (0, 0x127f0, 0x5acf0, 0x6fcb0, 0x851a0, 0x1ecfa0, 0x2040a0, 0x2300a0, 0x27c3a0, BSS)
PARTS = [f'sm{i:02d}' for i in range(len(STORAGE) - 1)]
OBJECTS = (*UNITS, 'shotcall', *PARTS, 'strstart')
HOST = {
    '__CHP': 0,
    '__init_387_emulator': 2,
    'abs_': 4,
    'absolute_int_': 6,
    'activate_sector_': 8,
    'add_listed_sprite_': 10,
    'adjust_status_value_': 12,
    'append_sprite_event_': 14,
    'apply_projectile_hit_': 16,
    'apply_sprite_blast_': 18,
    'cansee_': 20,
    'changespritesect_': 22,
    'clipmove_': 24,
    'deletesprite_': 26,
    'find_sprite_type_': 28,
    'format_sequence_error_': 30,
    'get_z_range_': 32,
    'getangle_': 34,
    'getzrange_': 36,
    'hitscan_': 38,
    'insertsprite_': 40,
    'integer_square_root_': 42,
    'ksqrt_': 44,
    'move_sprite_toward_target_': 46,
    'near_encounter_position_': 48,
    'play_sound_': 50,
    'rand_': 52,
    'random_value_': 54,
    'remove_listed_sprite_': 56,
    'report_error_': 58,
    'report_game_error_': 60,
    'report_sequence_error_': 62,
    'sequence_append_movement_': 64,
    'sequence_move_': 66,
    'sequence_random_': 68,
    'sequence_sound_': 70,
    'sequence_spawn_': 72,
    'set_sprite_motion_': 74,
    'spawn_sprite_at_position_': 76,
    'sprintf_': 78,
    'update_actor_common_': 80,
    'update_sprite_sequence_state_': 82,
    'updatesector_': 84,
}
ENTRY = {k: 36784 + v for k, v in HOST.items()}
ENTRY.update({name: start + offset for start, _, _, exports in UNITS.values()
              for name, offset in exports.items()})
# Only these two contexts supply CODE operands inside credited instructions.
TABLES = {'actshot': 0x129e4, 'encexit': 0x1de8e}


def storage(stage, body):
    host, symbols = read_object((stage / 'shotcall.obj').read_bytes())
    require(body[1017:1024] == bytes(7) and body[36784:36870] == host[1]['data'] == b'\xcc\xc3' * 43
            and body[36870:] == bytes.fromhex('00 00 66 b8 00 4c cd 21')
            and {k: x for seg, x, k in symbols if seg == 1} == HOST,
            'Changed sprite services, alignment or DOS exit')
    result = {}
    for part, start, end in zip(PARTS, STORAGE[:-1], STORAGE[1:], strict=True):
        segments, labels = read_object((stage / (part + '.obj')).read_bytes())
        require(not segments[1]['data'] and not segments[2]['data'] and segments[3]['name'] == '_BSS'
                and len(segments[3]['data']) == end - start and labels, f'Changed sprite state {part}')
        for seg, offset, name in labels:
            require(seg == 3 and name not in result and 0 <= offset < min(65536, end-start)
                    and start + offset == DATA_OFFSETS[name], f'Misplaced sprite field {name}')
            result[name] = start + offset
    require(len(result) == 83, 'Incomplete sprite layout')
    return result


TRIAL = Trial('missiles', IMAGES, SIZE, BSS, UNITS, OBJECTS, ENTRY, TABLES, RANGES, storage,
              widths={'2': 304, '4': 1300}, page_count=10, site_count=1603, branch_count=405,
              embedded=(('actshot', 0, 0x129e4, 24, 6), ('encspawn', 0, 0x1de8e, 128, 0),
                        ('encspawn', 128, 0x1df0e, 32, 0)),
              interval_count=286, map_counts=(31, 34, 125), min_literal=5, data=DATA_OFFSETS,
              functions=FUNCTION_ADDRESSES, split_sites=(0x4ffe,))


if __name__ == '__main__':
    from shot_cases import check
    run_checks(TRIAL, __doc__, check)
