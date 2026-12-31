"""Qualify four actor routines and the dispatch path in a connected DOS/4G program."""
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
from verify_c_leaf import (DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, LEAF_CODE_SLICES,
                           bind_leaf_details, parsed_leaf_object, verify_leaf_relocations)

IMAGES = {
    11392: 'd9ced673eeaf8be27d13e6b80500b3eb67904f112f04c154c0c072f364035a0b',
    10832: 'd19a50096d18fa6fc7a1de5c44ebd2e6936b9beda5a57e8c136c3f34dcec80de',
}
BASE, DS, SIZE, BSS = 0x10000, 0x20000, 46978, 290640
# Original CODE offset, size and distinct LE sites. The ranges are adjacent.
RANGES = [(0x14b50, 2241, 132), (0x15411, 2550, 156),
          (0x15e07, 1515, 83), (0x163f2, 1718, 89)]

# Linked offset, full extent, data addresses and CODE exports. Every
# context is linked in full, including instructions outside its slices.
UNITS = {
    'actdisp': (0, 647, 31, {'dispatch_actor_update_': 0}),
    'actcomm': (647, 697, 41, {'update_actor_common_': 0}),
    'act1m1': (1344, 2546, 156, {'profile_one_mode_one_': 0}),
    'act1turn': (3890, 2550, 155, {'profile_one_turn_': 0}),
    'act1time': (6440, 2561, 156, {'profile_one_timing_': 0}),
    'act1tile': (9001, 2563, 157, {'profile_one_tiles_': 0}),
    'act1strf': (11564, 2566, 156, {'profile_one_strafe_': 0}),
    'act1sid': (14130, 20, 0, {'profile_one_sidestep_transform_': 0}),
    'act1m2': (14150, 1713, 89, {'profile_one_mode_two_': 0}),
    'act1step': (15863, 1720, 89, {'profile_one_step_': 0}),
    'act1aim': (17583, 1718, 89, {'profile_one_sample_': 0}),
    'act2m1': (19301, 2241, 132, {'profile_two_mode_one_': 0}),
    'act2side': (21542, 2237, 132, {'profile_two_sidestep_': 0}),
    'act2clk': (23779, 2230, 132, {'profile_two_clock_': 0}),
    'act2walk': (26009, 2225, 132, {'profile_two_walk_': 0}),
    'act2ang': (28234, 2203, 132, {'profile_two_angle_': 0}),
    'act2m2': (30437, 1515, 83, {'profile_two_mode_two_': 0}),
    'act2aim': (31952, 1516, 83, {'profile_two_sample_': 0}),
    'act2z': (33468, 1514, 83, {'profile_two_height_': 0}),
    'ptrl23': (34982, 1651, 106, {'profile_two_mode_three_': 0}),
    'ptrl24': (36633, 1641, 106, {'profile_two_mode_four_': 0}),
    'ptrl25': (38274, 1573, 95, {'profile_two_mode_five_': 0}),
    'ptrl15': (39847, 1573, 95, {'profile_one_mode_five_': 0}),
    'ptrl14': (41420, 1641, 106, {'profile_one_mode_four_': 0}),
    'ptrl13': (43061, 1651, 106, {'profile_one_mode_three_': 0}),
    'ptrl16': (44712, 1544, 93, {'profile_one_mode_six_': 0}),
    'actmove': (46256, 326, 12, {'move_actor_': 0}),
    'randcrt': (46582, 58, 1, {'initrandnext_': 0, 'rand_': 6, 'srand_': 42}),
    'ksqrt': (46640, 54, 2, {'ksqrt_': 0}),
    'getangle': (46694, 236, 2, {'getangle_': 0}),
    'intabs': (46930, 7, 0, {'abs_': 0}),
    'labs': (46937, 7, 0, {'labs_': 0}),
}
OBJECTS = (*UNITS, 'acthost', 'actworld', 'strstart')
HOST = {'activate_sprite_at_position_': 0, 'adjust_status_value_': 4, 'cansee_': 6,
        'changespritesect_': 10, 'clipmove_': 12, 'getzrange_': 16, 'play_sound_': 20,
        'route_actor_toward_target_': 22, 'start_sequence_': 24, 'updatesector_': 26}
ENTRY = {k: 46944 + v for k, v in HOST.items()}
ENTRY.update({name: start + offset for start, _, _, exports in UNITS.values()
              for name, offset in exports.items()})
PROFILES = {public: unit for unit, (_, _, _, exports) in UNITS.items()
            if unit.startswith(('act1', 'act2')) for public in exports}


def storage(stage, body):
    host, symbols = read_object((stage / 'acthost.obj').read_bytes())
    world, board = read_object((stage / 'actworld.obj').read_bytes())
    require(body[46944:46972] == host[1]['data'] and not world[1]['data']
            and body[46944:46972] == bytes.fromhex('ccc20800 ccc3 ccc21000 ccc3 ccc21800 '
                                                  'ccc21800 ccc3 ccc3 ccc3 ccc3')
            and body[46972:] == bytes.fromhex('66 b8 00 4c cd 21')
            and {k: x for seg, x, k in symbols if seg == 1} == HOST,
            'Changed service boundary or DOS exit')
    # rand owns the first initialized dword. The second BSS contribution
    # starts after a two-byte alignment gap following the sprite array.
    split = 225872
    require(host[3]['name'] == world[3]['name'] == '_BSS' and len(host[3]['data']) == 225866
            and split + len(world[3]['data']) == BSS, 'Actor BSS changed')
    result = {'_next': 0}
    result.update({k: 4 + x for seg, x, k in symbols if seg == 3})
    result.update({k: split + x for seg, x, k in board if seg == 3})
    groups = [('player_action', 4), ('advance_clock', 2), ('patrol_points', 256*8),
              ('rotate_player_input_word', 2), ('player_sector', 32), ('player_z', 64),
              ('player_y', 64), ('player_x', 64), ('player_horizon', 64), ('player_angle', 32),
              ('force_attack_frame', 2), ('player_hit_timer', 32), ('player_hit_y', 64),
              ('player_hit_x', 64), ('defer_mode_change', 2), ('actor_destinations', 501*16),
              ('actor_clock', 4), ('startup_actor_waypoints', 501*4), ('actor_z_offset', 501*4),
              ('actor_x', 501*4), ('actor_y', 501*4), ('ticks_per_step', 4), ('actor_tiles', 501*20),
              ('actor_sector', 501*2), ('actor_sprite_index', 501*2), ('actor_target', 2),
              ('alternate_fire_requested', 2), ('actor_has_fired', 501), ('actor_engaged', 501),
              ('actor_sequence_initial', 501), ('actor_profile', 501), ('actor_projectile_type', 501),
              ('actor_kind', 501), ('actor_recovery_counter', 501), ('actor_visibility_timer', 501),
              ('actor_mode', 501), ('previous_mode', 501), ('profile_two_last_frame_clock', 501*4),
              ('profile_two_frame_counter', 501*4), ('profile_two_action', 501*2),
              ('actor_last_frame_clock', 501*4), ('actor_frame_counter', 501*4), ('target_distance', 4),
              ('actor_action', 501*2), ('sprite', 4096*44 + 2), ('sqrtable', 4096*2),
              ('tilesizy', 4096*2), ('sintable', 2048*2), ('radarang', 1280*2),
              ('palette', 768), ('sector', 1024*40)]
    cursor = 4
    for key, size in groups:
        require(result['_' + key] == cursor, f'Misplaced actor storage {key}')
        cursor += size
    require(cursor == BSS and len(result) == len(groups) + 1, 'Unexpected actor state')
    return result


def loader(stage, rekit):
    path = stage / 'actors.exe'
    blob = path.read_bytes()
    header = unpack_from('<I', blob, 60)[0]
    link_map = stage / 'actors.map'
    require(sha256(blob).hexdigest() == IMAGES.get(header) and not list(stage.rglob('*.lib'))
            and '.lib(' not in link_map.read_text('ascii').lower(), 'Unknown actor link or library')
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
            and le['target_widths'] == {'2': 2582, '4': 170}
            and (le['pages'], le['objects'], le['records'], le['unique_sites']) == (13, 3, 2752, 2752)
            and order['records'] == 2752 and order['model'] == ('10.0' if header == 10832 else '10.5'),
            'Changed actor loader writes')
    first = header + unpack_from('<I', blob, header + 0x40)[0]
    require([unpack_from('<2I', blob, first + 24*i) for i in range(3)] ==
            [(SIZE, BASE), (BSS, DS), (8192, 0x70000)], 'Unexpected actor address space')
    page = le['layout']['data_pages']
    raw = blob[page['offset']:page['offset'] + page['bytes']]
    require(len(raw) == page['bytes'] == 49153 and raw[SIZE:] == bytes(49152-SIZE) + b'\x01',
            'Unexpected actor CODE padding or random seed')
    return le, raw[:SIZE]


def ranges(unit):
    for symbol, (public, start, end, size) in LEAF_CODE_SLICES.items():
        if PROFILES.get(public) == unit:
            raw, length = LEAVES[symbol]
            require(size == UNITS[unit][1] and end-start == length, f'Changed actor range {symbol}')
            yield symbol, start, raw - 0x25600, length


def coverage(selected):
    # Each original instruction and LE site must belong to exactly one context.
    require(len(selected) == 175 and len(PROFILES) == 17, 'Missing actor context or slice')
    blocks = sorted(selected, reverse=True)
    for address, size, count in RANGES:
        cursor, sites = address, 0
        while blocks and blocks[-1][0] < address + size:
            at, length, fields = blocks.pop()
            require(cursor == at and length > 0, f'Actor gap or overlap at {cursor:#x}')
            cursor += length
            sites += fields
        require((cursor, sites) == (address + size, count), f'Actor coverage changed at {address:#x}')
    require(not blocks, 'Extra actor slice')


def check_unit(name, blob, match, native, demo, pointers, symbols):
    """Check every linked fixup, including those outside the credited intervals."""
    # abs and labs have identical bodies but distinct owners and callers.
    options = match['placements']
    if name in ('intabs', 'labs'):
        require(len(options) == 2 and {x['offset'] for x in options} == {ENTRY['abs_'], ENTRY['labs_']},
                'Missing absolute value candidate')
    else:
        require(len(options) == 1, f'Ambiguous placement for {name}')
    pos, = (x for x in options if x['wlink']['supported'])
    start, size, absolute, public = UNITS[name]
    require(sha256(blob).hexdigest() == match['sha256'] and pos['wlink']['supported']
            and (pos['address'], pos['offset'], match['segment']['size']) == (BASE + start, start, size)
            and {p['name']: p['offset'] for p in match['publics'] if p['segment'] == 1} == public
            and pos['fixup_order']['unique_sites'] == absolute, f'{name} changed position')
    writes, calls = {}, {}
    for row in pos['bindings']:
        place = start + row['site']
        key = row['target']['external']
        private = key in ('_next', 'initrandnext_')
        require(row['target']['local'] == private and (not private or name == 'randcrt')
                and start <= place <= start+size-4, f'{name} private fixup')
        if row['relative']:
            base = ENTRY[key]
            require(row['object'] == 1 and not row['addend']
                    and native[place-1] == 0xe8
                    and place + 4 + unpack_from('<i', native, place)[0] == base, f'{name} changed call to {key}')
            calls[place] = key
        else:
            base = symbols[key]
            target = base + row['addend']
            require(row['object'] == 2 and 0 <= target < BSS
                    and unpack_from('<I', native, place)[0] == target, f'{name} changed global {key}')
            writes[place] = target
        require((row['inferred_base'], row['offset']) == (base, base + row['addend']),
                f'{name} redirected {key}')
    require(len(writes) == absolute and len(calls) + absolute == len(pos['bindings']), f'{name} missing fixup')
    selected = []
    for symbol, offset, address, length in ranges(name):
        original = demo[address+0x25600:address+0x25600+length]
        expected, refs = bind_leaf_details(blob, symbol, DATA_OFFSETS, address=address,
                                            functions=FUNCTION_ADDRESSES, code_bindings={})
        verify_leaf_relocations(expected, refs, pointers, address, code_bindings={})
        require(expected == original, f'{symbol} changed demo bytes')
        first = start + offset
        part = bytearray(native[first:first+length])
        fields = {}
        for bind in pos['bindings']:
            rel = bind['site'] - offset
            if rel+4 <= 0 or rel >= length:
                continue
            require(0 <= rel <= length-4, f'{symbol} split fixup')
            key = bind['target']['external']
            if bind['relative']:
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
    proof = report(rekit, 'omf-candidates', stage / 'actors.exe', *objects, '--companions',
                   '--min-literal-bytes', '7', '--fixup-order', '--wlink-map', stage / 'actors.map',
                   '--require-clean-map')
    link = proof['wlink_map']
    require(proof['image_sha256'] == le['sha256'] and not link['unsupported_inputs'] and not link['diagnostics']
            and (link['supported_placements'], link['public_names'], link['referenced_names']) == (32, 33, 79),
            'Incomplete actor map')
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
    relocations = report(rekit, 'relocs', stage / 'actors.exe')
    require(len(writes) == len(relocations) == 2752 and len(calls) == 520
            and Counter(r['object_offset'] for r in relocations) == Counter(writes.keys())
            and all(r['object'] == 1 and r['kind'] == 'LE:7' and r['width'] == 4 and not r['addend']
                    and r['target'] == {'object': 2, 'offset': writes[r['object_offset']]} for r in relocations),
            'Unaccounted actor loader writes or calls')
    return (dict(image=le['sha256'], code=sum(n for _, n, _ in RANGES), sites=sum(k for _, _, k in RANGES),
                 records=len(relocations), linked_sites=len(writes), branches=len(calls),
                 linker=le['wlink_order']['model']), (body, writes, calls, symbols))


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('stage', type=Path)
    args.add_argument('rekit', type=Path)
    args.add_argument('--reference', type=Path, required=True)
    args.add_argument('--repeat', type=Path, required=True)
    args.add_argument('--controls', type=Path)
    cfg = args.parse_args()
    require(cfg.repeat.resolve() != cfg.stage.resolve(), 'Use a fresh stage for the second build')
    result, inputs = verify(cfg.stage, cfg.rekit, cfg.reference, cfg.controls)
    require(verify(cfg.repeat, cfg.rekit, cfg.reference, cfg.controls) == (result, inputs),
            'Changed repeated actor link')
    for unit in OBJECTS:
        obj = unit + '.obj'
        require((cfg.stage / obj).read_bytes() == (cfg.repeat / obj).read_bytes(), f'Changed object {obj}')
    from actor_cases import check
    result['cpu'] = check(cfg.reference, inputs)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
