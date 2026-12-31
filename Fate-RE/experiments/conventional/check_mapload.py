"""Qualify initial and destination board loads in a connected DOS/4G program."""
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
import board_setup
import board_loader
from match_objects import read_object
from verify_c_leaf import (DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, LEAF_CODE_SLICES,
                           bind_leaf_details, parsed_leaf_object, verify_leaf_relocations)

IMAGES = {
    11392: '003d6f6c247e8c5a5ccf3cd5672983740d4c9b1a5c1d40115b30ce6fde5072ec',
    10832: '397919f02433ab56c198ff9b820c8317292ee6c5fea8f5442c94477d4980144a',
}
BASE, SIZE, BSS = 0x10000, 42314, 0x289158
RANGES = [(0x26a2a, 3259, 259), (0x27a8c, 3204, 243)]
# Linked offset, full size, data fields and exported CODE symbols.
UNITS = {
    'boardset': (0, 3203, 243, {'prepare_loaded_board_': 0}),
    'bsslots': (3203, 3211, 243, {'setup_slots_': 0}),
    'bsdepth': (6414, 3208, 243, {'setup_depth_': 0}),
    'bswalls': (9622, 3198, 243, {'setup_walls_': 0}),
    'bscenter': (12820, 3206, 243, {'setup_center_': 0}),
    'bsmode': (16026, 3213, 243, {'setup_mode_': 0}),
    'bsheight': (19239, 3206, 243, {'setup_height_': 0}),
    'bsangle': (22445, 3214, 243, {'setup_angle_': 0}),
    'destload': (25659, 3258, 260, {'initialize_destination_': 0}),
    'destavg': (28917, 3271, 261, {'destination_door_center_': 0}),
    'destaxis': (32188, 3268, 261, {'destination_pivot_': 0}),
    'destcopy': (35456, 3255, 259, {'destination_players_': 0}),
    'desttags': (38711, 3271, 260, {'destination_tags_': 0}),
    'panreg': (41982, 73, 7, {'register_pan_sector_': 0}),
    'interp': (42055, 200, 20, {'setinterpolation_': 0, 'stopinterpolation_': 70, 'updateinterpolations_': 165}),
}
STORAGE = (0, 0x19000, 0x2c000, 0x55000, 0x62000, 0x70000, 0x18f000, 0x1f4000,
           0x204000, 0x230000, 0x27c000, BSS)
PARTS = [f'bm{i:02d}' for i in range(len(STORAGE) - 1)]
OBJECTS = (*UNITS, 'maphost', *PARTS, 'strstart')
HOST = {
    'activate_initial_crushers_': 0,
    'exit_': 2,
    'finalize_board_state_': 4,
    'init_crush_bank_': 6,
    'initialize_board_entry_': 8,
    'initialize_board_sprite_state_': 10,
    'loadboard_': 12,
    'lookup_type_index_': 16,
    'printf_': 18,
    'report_game_error_': 20,
    'restore_board_actor_sprites_': 22,
    'set_sprite_motion_': 24,
    'shutdown_step_b_': 28,
    'shutdown_step_d_': 30,
    'shutdown_step_e_': 32,
    'spawn_sprite_at_position_': 34,
    'sprintf_': 36,
    'strcat_': 38,
    'strcpy_': 40,
    'uninitengine_': 42,
    'uninitgroupfile_': 44,
    'uninitmultiplayers_': 46,
    'updatesector_': 48,
}
ENTRY = {k: 42256 + v for k, v in HOST.items()}
ENTRY.update({name: start + offset for start, _, _, exports in UNITS.values()
              for name, offset in exports.items()})
CONTEXTS = {**board_setup.PUBLICS, **board_loader.PUBLICS}


def storage(stage, body):
    host, symbols = read_object((stage / 'maphost.obj').read_bytes())
    # LOADBOARD and SET_SPRITE_MOTION pop their extra stack arguments.
    stubs = b'\xcc\xc3'*6 + bytes.fromhex('cc c2 08 00') + b'\xcc\xc3'*4
    stubs += bytes.fromhex('cc c2 0c 00') + b'\xcc\xc3'*11
    require(body[42255] == 0 and body[42256:42306] == host[1]['data'] == stubs
            and body[42306:] == bytes.fromhex('00 00 66 b8 00 4c cd 21')
            and {k: x for seg, x, k in symbols if seg == 1} == HOST,
            'Changed map services or DOS exit')
    result = {}
    for part, start, end in zip(PARTS, STORAGE[:-1], STORAGE[1:], strict=True):
        segments, labels = read_object((stage / (part + '.obj')).read_bytes())
        require(not segments[1]['data'] and not segments[2]['data'] and segments[3]['name'] == '_BSS'
                and len(segments[3]['data']) == end - start and labels, f'Changed map state {part}')
        for seg, offset, name in labels:
            require(seg == 3 and name not in result and 0 <= offset < min(65536, end-start)
                    and start + offset == DATA_OFFSETS[name], f'Misplaced board field {name}')
            result[name] = start + offset
    require(len(result) == 118, 'Incomplete board layout')
    return result


def loader(stage, rekit):
    path = stage / 'mapload.exe'
    blob = path.read_bytes()
    header = unpack_from('<I', blob, 60)[0]
    link_map = stage / 'mapload.map'
    require(sha256(blob).hexdigest() == IMAGES.get(header) and not list(stage.rglob('*.lib'))
            and '.lib(' not in link_map.read_text('ascii').lower(), 'Unknown map link or library')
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
            and le['target_widths'] == {'2': 229, '4': 3043}
            and (le['pages'], le['objects'], le['records'], le['unique_sites']) == (11, 3, 3272, 3272)
            and order['records'] == 3272 and order['model'] == ('10.0' if header == 10832 else '10.5'),
            'Changed map loader writes')
    first = header + unpack_from('<I', blob, header + 0x40)[0]
    require([unpack_from('<2I', blob, first + 24*i) for i in range(3)] ==
            [(SIZE, BASE), (BSS, 0x20000), (8192, 0x2b0000)], 'Unexpected map address space')
    page = le['layout']['data_pages']
    raw = blob[page['offset']:page['offset'] + page['bytes']]
    require(len(raw) == page['bytes'] == SIZE, 'Unexpected loader CODE extent')
    return le, raw


def ranges(unit):
    if unit not in CONTEXTS:
        return
    public, size, _ = CONTEXTS[unit]
    require(UNITS[unit][1] == size and UNITS[unit][3] == {public: 0}, f'Wrong context for {unit}')
    for key, (name, start, end, extent) in LEAF_CODE_SLICES.items():
        if name == public:
            raw, length = LEAVES[key]
            require(extent == size and end - start == length, f'Wrong map range {key}')
            yield key, start, raw - 0x25600, length


def coverage(selected):
    # Each original instruction and LE site must belong to exactly one context.
    require(len(selected) == 125 and len(CONTEXTS) == 13, 'Missing board context or slice')
    blocks = sorted(selected, reverse=True)
    for address, size, count in RANGES:
        cursor, sites = address, 0
        while blocks and blocks[-1][0] < address + size:
            at, length, fields = blocks.pop()
            require(cursor == at and length > 0, f'Board gap or overlap at {cursor:#x}')
            cursor += length
            sites += fields
        require((cursor, sites) == (address + size, count), f'Board coverage changed at {address:#x}')
    require(not blocks, 'Extra board slice')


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
        key = row['target']['external']
        require(not row['target']['local'] and start <= place <= start+size-4, f'{name} private fixup')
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
    proof = report(rekit, 'omf-candidates', stage / 'mapload.exe', *objects, '--companions',
                   '--min-literal-bytes', '7', '--fixup-order', '--wlink-map', stage / 'mapload.map',
                   '--require-clean-map')
    link = proof['wlink_map']
    require(proof['image_sha256'] == le['sha256'] and not link['unsupported_inputs'] and not link['diagnostics']
            and (link['supported_placements'], link['public_names'], link['referenced_names']) == (15, 17, 143),
            'Incomplete board map')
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
    relocations = report(rekit, 'relocs', stage / 'mapload.exe')
    require(len(writes) == len(relocations) == 3272 and len(calls) == 345
            and Counter(r['object_offset'] for r in relocations) == Counter(writes.keys())
            and all(r['object'] == 1 and r['kind'] == 'LE:7' and r['width'] == 4 and not r['addend']
                    and r['target'] == {'object': 2, 'offset': writes[r['object_offset']]} for r in relocations),
            'Unaccounted board loader writes or calls')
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
            'Changed repeated board link')
    for unit in OBJECTS:
        obj = unit + '.obj'
        require((cfg.stage / obj).read_bytes() == (cfg.repeat / obj).read_bytes(), f'Changed object {obj}')
    from map_cases import check
    result['cpu'] = check(cfg.reference, inputs)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
