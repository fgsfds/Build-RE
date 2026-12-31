"""Qualify the sector dispatcher and puzzle in a connected DOS/4G program."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from
import sys

from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
import sector_activation as doors
from le_fixups import read_le_fixups
from match_objects import read_object
from verify_c_leaf import (DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, LEAF_CODE_SLICES,
                           bind_leaf_details, parsed_leaf_object, verify_leaf_relocations)

BASE, DS, SIZE, BSS = 0x10000, 0x20000, 8638, 514484
IMAGES = {
    10832: '530164883274c681432653fae0e730a3c96eb674c81ef2a8db7a974b004db455',
    11392: '7a37495fb0455f6fe48322f6eb2ade1c71923d630b1fc833ce9d6e9e8047674a',
}
# Both configurations compile the whole routine. Each original instruction
# contributes once, in the configuration that reproduces its context.
BLOCKS = [('puzzle_tile_solution_', 'puzact', 0x1daea, 474, 31),
          ('puzzle_key_effect_exit_', 'sectpuz', 0x1dcc4, 458, 28)]
BLOCKS.extend((symbol, unit, doors.ENTRY + a, b - a, count)
              for (symbol, unit, a, b), count in
              zip(doors.placements(), (2, 3, 65, 3, 9, 0, 8, 33, 0, 18), strict=True))
RANGES = [entry[2:] for entry in BLOCKS]
# Start, size, number of absolute fixups and callable offsets in each object.
UNITS = {
    'puzact': (0, 930, 59, {'puzzle_activation_context_': 0}),
    'sectpuz': (930, 933, 59, {'update_level_sector_puzzle_': 0}),
    'actsect': (1863, 3079, 141, {'activate_sector_': 0}),
    'actframe': (4942, 3081, 141, {'activate_sector_frame_': 0}),
    'anim': (8023, 148, 10, {'getanimationgoal_': 0, 'setanimation_': 31}),
    'interp': (8171, 200, 20, {'setinterpolation_': 0, 'stopinterpolation_': 70, 'updateinterpolations_': 165}),
    'neighz': (8371, 208, 5, {'nextsectorneighborz_': 0}),
    'krand': (8579, 20, 2, {'krand_': 0}),
    'labs': (8599, 7, 0, {'labs_': 0}),
}
OBJECTS = (*UNITS, 'doorhost', 'doorwrld', 'strstart')
HOST = {'finish_neighbor_height_': 0, 'play_sound_': 7, 'play_positioned_sound_': 9,
        'select_item_': 13, 'remove_sprite_': 15, 'spawn_level_effect_': 17}
ENTRY = {k: 8608 + v for k, v in HOST.items()}
ENTRY.update({key: start + off for start, _, _, exports in UNITS.values() for key, off in exports.items()})
ENTRY['absolute_long_'] = ENTRY['labs_']


def storage(stage, body, demo):
    """Check the original height-search exit, service traps and both BSS contributions."""
    host, symbols = read_object((stage / 'doorhost.obj').read_bytes())
    world, board = read_object((stage / 'doorwrld.obj').read_bytes())
    at = FUNCTION_ADDRESSES['finish_neighbor_height_'] + 0x25600
    require(body[8606:8608] == bytes(2) and body[8608:8615] == demo[at:at+7]
            and body[8608:8629] == host[1]['data'] and not world[1]['data']
            and body[8615:8629] == bytes.fromhex('cc c3 cc c2 08 00 cc c3 cc c3 cc c2 04 00')
            and body[8629:] == bytes.fromhex('00 00 00 66 b8 00 4c cd 21')
            and {key: x for seg, x, key in symbols if seg == 1} == HOST,
            'Changed height exit, service boundary or DOS entry')
    split = len(host[3]['data'])
    require(host[3]['name'] == world[3]['name'] == '_BSS'
            and split == 211380 and split + len(world[3]['data']) == BSS, 'Sector BSS changed')
    result = {key: x for seg, x, key in symbols if seg == 3}
    result.update({key: split + x for seg, x, key in board if seg == 3})
    # Sizes include the explicit alignment gaps after the counts and level.
    groups = [('current_board', 1), ('door_sound', 31), ('left_icon', 2), ('middle_icon', 2),
              ('right_icon', 2), ('level_sector_count', 26*2 + 2), ('level_sector_ids', 26*32*4),
              ('level_sector_x', 26*32*8), ('randomseed', 4), ('game_clock', 4),
              ('player_y', 64), ('player_x', 64), ('last_tile_step', 4), ('puzzle_solved', 4),
              ('key_sprite_consumed', 4), ('trigger_count', 2), ('trigger_sprite', 101*4),
              ('transition_marker', 2), ('destination_level', 4), ('destination_x', 4),
              ('destination_y', 4), ('previous_effect_active', 4), ('effect_active', 4),
              ('effect_x', 12), ('animatecnt', 4), ('animateptr', 512*4), ('animategoal', 512*4),
              ('animatevel', 512*4), ('animateacc', 512*4), ('numinterpolations', 4),
              ('startofdynamicinterpolations', 4), ('curipos', 1024*4), ('oldipos', 1024*4),
              ('bakipos', 1024*4), ('sprite', 4096*44), ('sector', 1024*40), ('wall', 8192*32)]
    cursor = 0
    for name, size in groups:
        require(result['_' + name] == cursor, f'Moved sector storage for {name}')
        cursor += size
    require(cursor == BSS and len(groups) == len(result), 'Unexpected sector storage')
    return result


def loader(stage, rekit):
    path = stage / 'sectors.exe'
    blob = path.read_bytes()
    header = unpack_from('<I', blob, 60)[0]
    link_map = stage / 'sectors.map'
    require(sha256(blob).hexdigest() == IMAGES.get(header) and not list(stage.rglob('*.lib'))
            and '.lib(' not in link_map.read_text('ascii').lower(), 'Unknown sector link or library')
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
            and le['target_widths'] == {'2': 226, '4': 212}
            and (le['pages'], le['objects'], le['records'], le['unique_sites']) == (3, 3, 438, 437)
            and order['records'] == 438 and order['model'] == ('10.0' if header == 10832 else '10.5'),
            'Changed sector loader writes')
    first = header + unpack_from('<I', blob, header + 0x40)[0]
    require([unpack_from('<2I', blob, first + 24*i) for i in range(3)] ==
            [(SIZE, BASE), (BSS, DS), (8192, 0xa0000)], 'Unexpected sector address space')
    page = le['layout']['data_pages']
    require(page['bytes'] == SIZE, 'Unexpected sector CODE size')
    return le, blob[page['offset']:page['offset'] + page['bytes']]


def ranges(unit):
    """Return the credited puzzle and door blocks or the previously linked helpers."""
    _, extent, _, exports = UNITS[unit]
    if unit in ('actsect', 'actframe', 'sectpuz', 'puzact'):
        for name, owner, address, length, count in BLOCKS:
            if unit == owner:
                public, start, end, size = LEAF_CODE_SLICES[name]
                require(public in exports and size == extent and end - start == length, 'Changed sector range')
                yield name, start, address, length, count
    else:
        for name, start in exports.items():
            raw, length = LEAVES[name]
            yield name, start, raw - 0x25600, length, None


def check_unit(name, blob, match, native, demo, pointers, symbols):
    """Check every linked fixup, including those outside the credited intervals."""
    pos, = match['placements']
    start, size, absolute, public = UNITS[name]
    require(sha256(blob).hexdigest() == match['sha256'] and pos['wlink']['supported']
            and (pos['address'], pos['offset'], match['segment']['size']) == (BASE + start, start, size)
            and {p['name']: p['offset'] for p in match['publics'] if not p['local']} == public
            and pos['fixup_order']['unique_sites'] == absolute, f'{name} changed position')
    writes, calls = {}, {}
    for row in pos['bindings']:
        place = start + row['site']
        key = row['target']['external']
        require(not row['target']['local'] and start <= place <= start+size-4, f'{name} private fixup')
        if row['relative']:
            base = ENTRY[key]
            require(row['object'] == 1 and not row['addend']
                    and native[place-1] == (0xe9 if key == 'finish_neighbor_height_' else 0xe8)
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
    for symbol, offset, address, length, count in ranges(name):
        original = demo[address+0x25600:address+0x25600+length]
        expected, refs = bind_leaf_details(blob, symbol, DATA_OFFSETS, address=address,
                                            functions=FUNCTION_ADDRESSES, code_bindings={})
        verify_leaf_relocations(expected, refs, pointers, address, code_bindings={})
        require(expected == original and (count is None or len(refs) == count), f'{symbol} changed demo bytes')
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
    return writes, calls


def verify(stage, rekit, reference, controls=None):
    demo = reference.read_bytes()
    require(sha256(demo).hexdigest() == DEMO, 'Unknown reference')
    pointers = read_le_fixups(demo)['pointers']
    le, body = loader(stage, rekit)
    symbols = storage(stage, body, demo)
    objects = [stage / (name + '.obj') for name in UNITS]
    proof = report(rekit, 'omf-candidates', stage / 'sectors.exe', *objects, '--companions',
                   '--min-literal-bytes', '7', '--fixup-order', '--wlink-map', stage / 'sectors.map',
                   '--wlink-aliases', stage / 'sectors.rsp', '--require-clean-map')
    link = proof['wlink_map']
    alias, = link['aliases']
    require(proof['image_sha256'] == le['sha256'] and not link['unsupported_inputs'] and not link['diagnostics']
            and (link['supported_placements'], link['public_names'], link['referenced_names']) == (9, 12, 50)
            and alias['verified'] and alias['alias'] == 'absolute_long_' and alias['target']['symbol'] == 'labs_',
            'Incomplete sector map or missing absolute value alias')
    writes, calls = {}, {}
    for obj, item in zip(objects, proof['inputs'], strict=True):
        blob = obj.read_bytes()
        if controls:
            require(parsed_leaf_object(blob) == parsed_leaf_object((controls / obj.name).read_bytes()),
                    f'Exact build differs for {obj.name}')
        match, = item['matches']
        data, branches = check_unit(obj.stem, blob, match, body, demo, pointers, symbols)
        writes.update(data)
        calls.update(branches)
    # The field at 0xfff straddles a page. It has entries in both page lists.
    relocations = report(rekit, 'relocs', stage / 'sectors.exe')
    require(len(writes) == 437 and len(relocations) == 438 and len(calls) == 82
            and Counter(r['object_offset'] for r in relocations) == Counter(writes.keys()) + Counter([4095])
            and {r['page_offset'] for r in relocations if r['object_offset'] == 4095} == {4095, -1}
            and all(r['object'] == 1 and r['kind'] == 'LE:7' and r['width'] == 4 and not r['addend']
                    and r['target'] == {'object': 2, 'offset': writes[r['object_offset']]} for r in relocations),
            'Unaccounted sector loader writes or calls')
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
            'Changed repeated sector link')
    for unit in OBJECTS:
        obj = unit + '.obj'
        require((cfg.stage / obj).read_bytes() == (cfg.repeat / obj).read_bytes(), f'Changed object {obj}')
    from sector_cases import check
    result['cpu'] = check(cfg.reference, inputs)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
