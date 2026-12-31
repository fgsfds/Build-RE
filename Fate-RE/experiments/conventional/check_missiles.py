"""Qualify sprite motion, encounters and projectiles in a connected DOS/4G program."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from
import sys

from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from le_fixups import read_le_fixups
from match_objects import read_object
from verify_c_leaf import (CODE_OFFSETS, DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, LEAF_CODE_SLICES,
                           bind_leaf_details, bind_section_branches, parsed_leaf_object,
                           verify_leaf_relocations)

IMAGES = {
    11392: '0f70f1cff7823d5aba90194202f157c235a17312716205180026a234d7cc34b3',
    10832: '79207f4ed1e4c0f9505630918ee4d0009b1c829d07976cb3768513f14bd24cc6',
}
BASE, SIZE, BSS = 0x10000, 36878, 0x289158
RANGES = [
    (0x111a1, 1159, 97), (0x11fdd, 1017, 50), (0x124a1, 1347, 40),
    (0x129fc, 1817, 56), (0x13860, 1343, 80), (0x19c7d, 834, 13), (0x1df2e, 1263, 64),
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


def loader(stage, rekit):
    path = stage / 'missiles.exe'
    blob = path.read_bytes()
    header = unpack_from('<I', blob, 60)[0]
    link_map = stage / 'missiles.map'
    require(sha256(blob).hexdigest() == IMAGES.get(header) and not list(stage.rglob('*.lib'))
            and '.lib(' not in link_map.read_text('ascii').lower(), 'Unknown sprite link or library')
    options = ['--wlink-map', link_map]
    if header == 10832:
        options.extend(['--wlink-100', *(stage / (name + '.obj') for name in OBJECTS)])
    else:
        for name, (_, _, count, _) in UNITS.items():
            if count:
                options.extend(['--wlink-omf', stage / (name + '.obj')])
    le = report(rekit, 'le-summary', path, *options)
    order = le['wlink_order']
    require(not le['issues'] and not order['diagnostics'] and order['match'] and le['sha256'] == IMAGES[header]
            and le['target_widths'] == {'2': 304, '4': 1300}
            and (le['pages'], le['objects'], le['records'], le['unique_sites']) == (10, 3, 1604, 1603)
            and order['records'] == 1604 and order['model'] == ('10.0' if header == 10832 else '10.5'),
            'Changed sprite loader writes')
    first = header + unpack_from('<I', blob, header + 0x40)[0]
    require([unpack_from('<2I', blob, first + 24*i) for i in range(3)] ==
            [(SIZE, BASE), (BSS, 0x20000), (8192, 0x2b0000)], 'Unexpected sprite address space')
    page = le['layout']['data_pages']
    raw = blob[page['offset']:page['offset'] + page['bytes']]
    require(len(raw) == page['bytes'] == SIZE, 'Unexpected loader CODE extent')
    return le, raw


def ranges(unit):
    public = UNITS[unit][3]
    for key, (name, start, end, extent) in LEAF_CODE_SLICES.items():
        if name in public:
            raw, length = LEAVES[key]
            offset = public[name]
            require(0 <= start < end <= extent and offset + extent <= UNITS[unit][1]
                    and end - start == length, f'Wrong sprite range {key}')
            yield key, offset + start, raw - 0x25600, length


def coverage(selected):
    # Each original instruction and LE site must belong to exactly one context.
    require(len(selected) == 283 and len(UNITS) == 31, 'Missing sprite context or slice')
    blocks = sorted(selected, reverse=True)
    for address, size, count in RANGES:
        cursor, sites = address, 0
        while blocks and blocks[-1][0] < address + size:
            at, length, fields = blocks.pop()
            require(cursor == at and length > 0, f'Sprite gap or overlap at {cursor:#x}')
            cursor += length
            sites += fields
        require((cursor, sites) == (address + size, count), f'Sprite coverage changed at {address:#x}')
    require(not blocks, 'Extra sprite slice')


def check_unit(name, blob, match, native, demo, pointers, symbols):
    """Check every linked fixup, including those outside the credited intervals."""
    pos, = match['placements']
    start, size, absolute, public = UNITS[name]
    require(sha256(blob).hexdigest() == match['sha256'] and pos['wlink']['supported']
            and (pos['address'], pos['offset'], match['segment']['size']) == (BASE + start, start, size)
            and {p['name']: p['offset'] for p in match['publics'] if p['segment'] == 1} == public
            and pos['fixup_order']['unique_sites'] == absolute, f'{name} changed position')
    writes, calls = {}, {}
    for row in pos['bindings']:
        place = start + row['site']
        key = row['target'].get('external')
        require(start <= place <= start + size - 4, f'{name} split operand')
        if key is None:
            require(row['target'] == dict(segment=1, name='_TEXT', size=size, **{'class': 'CODE'})
                    and not row['relative'] and row['object'] == 1 and 0 <= row['addend'] < size,
                    f'Bad local CODE operand in {name}')
            base = start
            writes[place] = (1, start + row['addend'])
        elif row['relative']:
            base = ENTRY[key]
            require(row['object'] == 1 and not row['addend']
                    and native[place-1] == 0xe8
                    and place + 4 + unpack_from('<i', native, place)[0] == base, f'{name} changed call to {key}')
            calls[place] = key
        else:
            base = symbols[key]
            target = base + row['addend']
            require(row['object'] == 2 and 0 <= target < BSS, f'{name} changed global {key}')
            writes[place] = (2, target)
        if not row['relative']:
            require(unpack_from('<I', native, place)[0] == writes[place][1], f'Changed LE word in {name}')
        require((row['inferred_base'], row['offset']) == (base, base + row['addend']),
                f'{name} redirected {key}')
    require(len(writes) == absolute and len(calls) + absolute == len(pos['bindings']), f'{name} missing fixup')
    selected = []
    for symbol, offset, address, length in ranges(name):
        original = demo[address+0x25600:address+0x25600+length]
        code_refs = {}
        expected, refs = bind_leaf_details(blob, symbol, DATA_OFFSETS, address=address,
                                           functions=FUNCTION_ADDRESSES, absolute_code=CODE_OFFSETS,
                                           code_bindings=code_refs)
        verify_leaf_relocations(expected, refs, pointers, address, code_bindings=code_refs)
        require(expected == original, f'{symbol} changed demo bytes')
        first = start + offset
        # Encounter blocks have two layouts. Check the linked branch
        # opcode and compiled destination before comparing the same
        # destination in the demo. Neither executable is rewritten.
        label, lo, hi, extent = LEAF_CODE_SLICES[symbol]
        base = first - lo
        routine = bytearray(native[base:base+extent])
        operands = {at - base + i for at in (*calls, *writes) for i in range(4)}
        bind_section_branches(routine, label, address - lo, FUNCTION_ADDRESSES, operands, lo, hi)
        part = routine[lo:hi]
        fields = {}
        for bind in pos['bindings']:
            rel = bind['site'] - offset
            if rel+4 <= 0 or rel >= length:
                continue
            require(0 <= rel <= length-4, f'{symbol} split fixup')
            key = bind['target'].get('external')
            if key is None:
                fields[rel] = TABLES[name] - BASE + bind['addend']
                require(fields[rel] == code_refs[rel], f'{symbol} redirected table')
            elif bind['relative']:
                require(address + rel + 4 + unpack_from('<i', original, rel)[0] == FUNCTION_ADDRESSES[key],
                        f'{symbol} wrong original destination')
            else:
                fields[rel] = DATA_OFFSETS[key] + bind['addend']
            part[rel:rel+4] = original[rel:rel+4]
        require(part == original and fields == refs, f'{symbol} changed literal, branch or data')
        selected.append((address, length, len(refs)))
    return writes, calls, selected


def verify(stage, rekit, reference, controls=None):
    demo = reference.read_bytes()
    require(sha256(demo).hexdigest() == DEMO, 'Unknown reference')
    pointers = read_le_fixups(demo)['pointers']
    le, body = loader(stage, rekit)
    symbols = storage(stage, body)
    objects = [stage / (name + '.obj') for name in UNITS]
    proof = report(rekit, 'omf-candidates', stage / 'missiles.exe', *objects, '--companions',
                   '--min-literal-bytes', '5', '--fixup-order', '--wlink-map', stage / 'missiles.map',
                   '--require-clean-map')
    link = proof['wlink_map']
    require(proof['image_sha256'] == le['sha256'] and not link['unsupported_inputs'] and not link['diagnostics']
            and (link['supported_placements'], link['public_names'], link['referenced_names']) == (31, 34, 125),
            'Incomplete sprite map')
    writes, calls, slices = {}, {}, []
    for obj, item in zip(objects, proof['inputs'], strict=True):
        blob = obj.read_bytes()
        if controls:
            require(parsed_leaf_object(blob) == parsed_leaf_object((controls / obj.name).read_bytes()),
                    f'Exact build differs for {obj.name}')
        match, = item['matches']
        data, branches, chosen = check_unit(obj.stem, blob, match, body, demo, pointers, symbols)
        writes.update(data)
        calls.update(branches)
        slices.extend(chosen)
    coverage(slices)
    relocations = report(rekit, 'relocs', stage / 'missiles.exe')
    # The field at 0x4ffe crosses a 4 KiB page. Each page must carry
    # its own record, but the loader adds the base to the same word.
    expected = Counter(writes.keys())
    expected[0x4ffe] += 1
    require(len(writes) == 1603 and len(relocations) == 1604 and len(calls) == 405
            and Counter(r['object_offset'] for r in relocations) == expected
            and sorted((r['page'], r['page_offset']) for r in relocations if r['object_offset'] == 0x4ffe)
            == [(4, 4094), (5, -2)]
            and all(r['object'] == 1 and r['kind'] == 'LE:7' and r['width'] == 4 and not r['addend']
                    and r['target'] == dict(zip(('object', 'offset'), writes[r['object_offset']]))
                    for r in relocations), 'Unaccounted sprite relocations or calls')
    return (dict(image=le['sha256'], code=sum(n for _, n, _ in RANGES), sites=sum(k for _, _, k in RANGES),
                 records=len(relocations), linked_sites=len(writes), branches=len(calls),
                 linker=le['wlink_order']['model']), (body, writes, calls, symbols))


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('stage', type=Path)
    args.add_argument('rekit', type=Path)
    args.add_argument('--reference', type=Path, required=True)
    args.add_argument('--repeat', type=Path, required=True)
    args.add_argument('--controls', type=Path, required=True)
    cfg = args.parse_args()
    require(cfg.repeat.resolve() != cfg.stage.resolve(), 'Use a fresh stage for the second build')
    result, inputs = verify(cfg.stage, cfg.rekit, cfg.reference, cfg.controls)
    require(verify(cfg.repeat, cfg.rekit, cfg.reference, cfg.controls) == (result, inputs),
            'Changed repeated sprite link')
    for unit in OBJECTS:
        obj = unit + '.obj'
        require((cfg.stage / obj).read_bytes() == (cfg.repeat / obj).read_bytes(), f'Changed object {obj}')
    from shot_cases import check
    result['cpu'] = check(cfg.reference, inputs, cfg.controls)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
