"""Check script dispatch, board loading and status across one native DOS link."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from check_storage import data_scopes
from check_library import CLIB105, LEGACY
from verify import DEMO, report, require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
import bind_level_script_dispatch as dispatch
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, parsed_leaf_object
from verify_c_suite import SCRIPT_UNITS, verify_board_segments

CRT = tuple('''
    sprintf printf exit strcpy strcat strlen labs cstrt386 prtf iob fprtf cmain386 inirt386 seg386
    crwd386 itoa noefgfmt ltoa toupper stinit fputc ioalloc flush stack386 cinit ___argc xmsg
    initfile ioexit seterrno chktty nmalloc qwrit lseek amblksiz enterdb allocfp fclose errno
    isatt memalloc grownear nmemneed heapmod iomode dosret set386 nfree gtpid ftell _clse
    remove minreal heapen sbrk386 __stos tell unlnk
'''.split())
IMAGES = {
    CLIB105: (11392, 1582, '6d0dfcc85f2d6336ce1e53ea75fdbc84fd0940b4caad97c88a96618868a97842'),
    LEGACY: (10832, 1581, 'a9dd651e830adafef8db3b58c46b9bdac5520ad7faa20ae4584b779c832de035'),
}
OBJECTS = ('lvlstub', 'boards', 'brdsp')
# Demo position, segment length, absolute fields, calls and public offsets.
PATROLS = {
    'ptrl23': (0x16aa8, 1651, 106, 26, {'profile_two_mode_three_': 0}),
    'ptrl24': (0x1711b, 1641, 106, 26, {'profile_two_mode_four_': 0}),
    'ptrl25': (0x17784, 1573, 95, 26, {'profile_two_mode_five_': 0}),
    'ptrl15': (0x17da9, 1573, 95, 26, {'profile_one_mode_five_': 0}),
    'ptrl14': (0x183ce, 1641, 106, 26, {'profile_one_mode_four_': 0}),
    'ptrl13': (0x18a37, 1651, 106, 26, {'profile_one_mode_three_': 0}),
    'ptrl16': (0x190aa, 1544, 93, 26, {'profile_one_mode_six_': 0}),
}
GAME = {
    'boardact': (0x26749, 737, 46, 8, {'restore_board_actor_sprites_': 0, 'report_game_error_': 698}),
    'numboard': (0x276e5, 935, 81, 13, {'load_numbered_board_': 0}),
    'adjpstat': (0x29317, 308, 23, 6, {'adjust_player_status_': 0}),
    'prjhit': (0x13115, 941, 61, 10, {'apply_projectile_hit_': 0, 'update_projectiles_': 290}),
    'floupd': (0x136af, 433, 23, 8, {'update_float_sprites_': 0, 'spawn_float_sprite_': 163}),
    'telterm': (0x13d9f, 334, 24, 5, {'check_teleport_terminals_': 0}),
    'savboard': (0x13eed, 582, 41, 14, {'save_level_and_load_board_': 0,
                                       'discard_level_and_load_board_': 349}),
    'gamup': (0x14133, 1245, 113, 20, {'update_gameplay_': 0}),
    'actdisp': (0x14610, 647, 31, 22, {'dispatch_actor_update_': 0}),
    'actcomm': (0x14897, 697, 41, 10, {'update_actor_common_': 0}),
    **PATROLS,
    'actmove': (0x196b2, 326, 12, 6, {'move_actor_': 0}),
    'panreg': (0x11f94, 73, 7, 2, {'register_pan_sector_': 0}),
    'advance': (0x123d6, 203, 16, 1, {'advance_sequences_': 0}),
}
# The startup link also contains the complete sprite creation object.
SPRITES = {
    'sprmake': (0x10f4e, 595, 40, 6, {
        'append_sprite_event_': 0, 'remove_listed_sprite_': 81, 'lookup_record_value_': 165,
        'lookup_type_index_': 231, 'spawn_sprite_at_position_': 293,
    }),
}
ENGINE = {
    'inside': (0x4c88f, 189, 6, 0, {'inside_': 0}),
    'updsect': (0x542c4, 184, 5, 3, {'updatesector_': 0}),
    'krand': (0x562e5, 20, 2, 0, {'krand_': 0}),
}
SUPPORT = {
    'ksqrt': (0x4ca38, 54, 2, 0, {'ksqrt_': 0}),
    'getangle': (0x4c94c, 236, 2, 0, {'getangle_': 0}),
    'statadj': (0x1092e, 203, 14, 2, {'adjust_status_value_': 0}),
    'randcrt': (0x602ca, 58, 1, 2, {'initrandnext_': 0, 'rand_': 6, 'srand_': 42}),
    'intabs': (0x6032c, 7, 0, 0, {'abs_': 0}),
}
CODE = GAME | SPRITES | ENGINE | SUPPORT
STATE = '753b4526d5f18af7e4ba3f805dce4aff0b5f598818d34be9b00b11d2caa9a778'
# Initialized size, public count and trial and demo offsets in LE object two.
STORAGE = {
    'actstate': (2431, 13, 0x5c, 0x225d),
    'termdata': (3864, 11, 0x9dc, 0x3e04),
    'modtext': (160, 13, 0x18f4, 0x58),
    'seqtexts': (384, 10, 0x1994, 0x108),
    'chgtext': (80, 3, 0x1b14, 0x288),
    'acttext': (48, 2, 0x1b64, 0x3e0),
    'loadtext': (270, 13, 0x1b94, 0x410),
    'hlttext': (190, 13, 0x1ca4, 0x51e),
    'sprdefs': (4112, 22, 0x1d64, 0x2bdc),
}
# Exact instruction operands distinguish equal diagnostics with different owners.
MESSAGE_SITES = {
    'boardact': {120: '_restore_actor_sector_error', 716: '_error_newline'},
    'numboard': {100: '_numbered_extension', 173: '_custom_start_missing_numbered_board',
                 247: '_default_start_missing_numbered_board'},
    'adjpstat': {119: '_status_depletion_sound', 197: '_active_status_format', 217: '_depleted_status_message'},
    'floupd': {383: '_float_sprite_overflow'},
    'telterm': {318: '_terminal_table_error'},
    'savboard': {217: '_save_error', 486: '_discard_error'},
    'gamup': {1097: '_mod_extension'},
    'statadj': {20: '_invalid_difficulty_message'},
    'panreg': {28: '_pan_overflow'},
    'sprmake': {28: '_sprite_event_overflow_text', 213: '_record_icon_error', 275: '_record_type_error'},
}
# Each pair also resolves to the same entry or data base in the demo.
ALIASES = {
    'update_periodic_sequences_': 'advance_sequences_',
    'sequence_remove_sprite_': 'remove_listed_sprite_',
    'find_sprite_type_': 'lookup_type_index_',
    'report_sprite_event_error_': 'report_game_error_',
    'format_sprite_event_error_': 'sprintf_',
    '_sprite_visibility': '_show2dsprite',
    '_sprite_event_error_buffer': '_error_buffer',
    '_held_sprite_type': '_button_latch_disabled',
    '_holding_sprite': '_map_mode',
}
# Only two adjacent hooks precede the puzzle and encounter in the demo.
RANGES = [(0x1dae8, 2, 0), (0x1e41d, 815, 55), (dispatch.BASE, dispatch.SIZE, 34)]
RANGES.extend(row[:3] for row in GAME.values())
DISPATCH = 'update_board_actors_and_script_'
TARGETS = DATA_OFFSETS | FUNCTION_ADDRESSES | dispatch.DATA | dispatch.CALLS


def placement(match, name, size, offset, address, demo):
    public, = match['publics']
    require((public['name'], public['local'], public['offset'], match['segment']['size']) ==
            (name, False, offset, size), f'Unexpected script public {name}')
    # A bare return has many possible placements. Only the exact named entry
    # may be used, and WLINK must independently confirm it in the trial.
    positions = [p for p in match['placements'] if p['address'] == address and
                 (demo or p['wlink']['supported'])]
    require(len(positions) == 1, f'Missing or ambiguous entry for {name}')
    return positions[0]


def check_fields(pos, demo, entries, uses):
    for field in pos['bindings']:
        name = field['target'].get('external')
        if not name:
            require(not field['relative'] and field['object'] == 1 and
                    field['inferred_base'] == pos['offset'], 'Switch points outside its segment')
            continue
        uses[name] += 1
        if field['relative']:
            require(field['object'] == 1 and not field['addend'], f'Invalid call to {name}')
            address = 0x10000 + field['offset']
            require(address == entries.setdefault(name, address), f'Call missed entry {name}')
            if demo:
                require(address == TARGETS[name], f'Wrong call target {name}')
        else:
            base = field['inferred_base']
            require(field['object'] == 2 and base == entries.setdefault(name, base) and
                    (not demo or base == TARGETS[name]),
                    f'Unexpected data base for {name}')


def check_switch(pos, entries, demo, uses):
    fields = pos['bindings']
    check_fields(pos, demo, entries, uses)
    table = [(b['site'], b['addend']) for b in fields if 'segment' in b['target']]
    require(table == [(4 * i, 212 + 10 * i) for i in range(25)] + [(208, 0)],
            'Unexpected switch destinations or table pointer')
    calls = [(b['site'], b['target']['external']) for b in fields if b['relative']]
    require(calls == [(169, 'dispatch_actor_update_')] +
            [(213 + 10 * i, f'update_board_{i + 1}_script_') for i in range(25)],
            'Wrong actor or board calls')
    require(len(fields) == 60, 'Unexpected dispatcher fixup count')


def check_map(proof, expected):
    info = proof['wlink_map']
    require(not info['unsupported_inputs'] and not info['diagnostics'] and
            (info['supported_placements'], info['public_names'], info['referenced_names']) == expected,
            'Incomplete script map')


def check_loading(stage, rekit, path, args, demo, start):
    # Search the complete image separately so the tiny script returns stay bounded.
    proof = report(rekit, 'omf-candidates', path, *(stage / (u + '.obj') for u in CODE),
                   *([] if demo else [stage / 'scrhost.obj']), *args, '--all-code', '--min-literal-bytes', '7',
                   *(arg for unit in STORAGE for arg in ('--with-data', '2', stage / (unit + '.obj'))))
    if not demo:
        check_map(proof, (39, 173, 231))
    objects = proof['inputs'][:-len(STORAGE)]
    entries = {}
    for obj, (unit, (size, count, trial, original)) in zip(
            proof['inputs'][-len(STORAGE):], STORAGE.items(), strict=True):
        match, = obj['matches']
        data, = match['placements']
        require(match['segment']['size'] == size and len(match['publics']) == count and
                data['offset'] == (original if demo else trial) and not data['bindings'] and
                (demo or data['wlink']['supported']), f'Changed {unit} data')
        for public in match['publics']:
            name = public['name']
            require(name not in entries, f'Duplicate initialized public {name}')
            entries[name] = data['offset'] + public['offset']
    message_addresses = {name: entries[name] for sites in MESSAGE_SITES.values() for name in sites.values()}
    cursor = start
    absolute_entries = set()
    positions = []
    if not demo:
        harness, = objects.pop()['matches']
    for obj, (unit, (address, size, absolute, relative, names)) in zip(objects, CODE.items(), strict=True):
        match, = obj['matches']
        if unit == 'intabs':
            # abs and labs have identical bodies. Only one public owns the
            # selected address. Verify the other against the actual calls.
            candidates = match['placements']
            absolute_entries = {candidate['address'] for candidate in candidates}
            pos, = (candidate for candidate in candidates
                    if (candidate['address'] == address if demo else candidate['wlink']['supported']))
        else:
            pos, = match['placements']
        require(pos['address'] == (address if demo else cursor) and
                match['segment']['size'] == size and (demo or pos['wlink']['supported']),
                f'Changed {unit} placement')
        require({p['name']: p['offset'] for p in match['publics']} == names and
                all(p['local'] == (unit == 'randcrt' and p['name'] == 'initrandnext_')
                    for p in match['publics']), f'Unexpected {unit} entries')
        for name, offset in names.items():
            entries[name] = pos['address'] + offset
        fields = pos['bindings']
        require(len(fields) == absolute + relative and sum(b['relative'] for b in fields) == relative
                and all('external' in b['target'] for b in fields), f'Unexpected {unit} fields')
        positions.append(pos)
        cursor += size
    if not demo:
        host, = harness['placements']
        require(host['wlink']['supported'] and host['address'] == cursor and
                harness['segment']['size'] == 448, 'Unexpected script harness')
        for public in harness['publics']:
            entries[public['name']] = cursor + public['offset']
    uses = Counter()
    for pos in positions:
        check_fields(pos, demo, entries, uses)
    require(len(absolute_entries) == 2 and absolute_entries == {entries['abs_'], entries['labs_']},
            'The short absolute-value helpers must bind to distinct entry points')
    for name, target in ALIASES.items():
        require(uses[name] and entries[name] == entries[target], f'Split provider for {name}')
    if not demo:
        aliases = proof['wlink_map']['aliases']
        require(len(aliases) == len(ALIASES) and
                {a['alias']: a['target']['symbol'] for a in aliases if a['verified']} == ALIASES,
                'Changed script aliases')
    by_unit = dict(zip(CODE, positions, strict=True))

    for unit, sites in MESSAGE_SITES.items():
        fields = {b['site']: b for b in by_unit[unit]['bindings']}
        for site, name in sites.items():
            field = fields[site]
            require(uses[name] == 1 and field['target'].get('external') == name and
                    not field['relative'] and not field['addend'] and field['offset'] == message_addresses[name],
                    f'Wrong message in {unit} at {site}')

    def calls_from(unit):
        return Counter(b['target']['external'] for b in by_unit[unit]['bindings'] if b['relative'])

    require(calls_from('gamup')['update_periodic_sequences_'] == 1 and
            calls_from('advance') == Counter(sequence_remove_sprite_=1) and
            calls_from('prjhit')['sequence_remove_sprite_'] == 1 and
            calls_from('numboard')['find_sprite_type_'] == 1 and
            calls_from('numboard')['spawn_sprite_at_position_'] == 1 and
            calls_from('floupd')['spawn_sprite_at_position_'] == 1,
            'Changed sprite creation, lookup or removal calls')
    require(calls_from('panreg') == Counter(sprintf_=1, report_game_error_=1) and
            calls_from('sprmake') == Counter(format_sprite_event_error_=1, report_sprite_event_error_=1,
                                             deletesprite_=1, report_game_error_=2, insertsprite_=1),
            'Changed pan or template callbacks')
    dispatch_calls = calls_from('actdisp')
    require(dispatch_calls['update_actor_common_'] == 11 and
            calls_from('actcomm') == Counter(start_sequence_=1, ksqrt_=1, getangle_=1,
                                             abs_=1, rand_=5, play_sound_=1),
            'Changed actor recovery, attack or death calls')
    for unit, (_, _, _, _, symbols) in PATROLS.items():
        public, = symbols
        calls = calls_from(unit)
        require(dispatch_calls[public] == 1 and calls['move_actor_'] == calls['getangle_'] == 1 and
                calls['updatesector_'] == calls['abs_'] == 1 and calls['cansee_'] == 2 and
                calls['rand_'] == 12 and calls['play_sound_'] == 3 and calls['labs_'] == 4,
                f'Unexpected patrol calls in {unit}')
    require(calls_from('actmove') == Counter(labs_=2, abs_=2, getangle_=1, route_actor_toward_target_=1),
            'Movement helper calls changed')
    # Every consumer uses the same base. Count member addends separately
    # to catch accesses that still fall inside the correct object.
    def offsets(symbol):
        return sorted(b['addend'] for pos in positions for b in pos['bindings']
                      if b['target'].get('external') == symbol)

    def members(unit, name):
        return [b['addend'] for b in by_unit[unit]['bindings'] if b['target'].get('external') == name]

    # The inactive board actor reads the same final tile as the sequence step.
    require(members('boardact', '_object_sequence_definitions') == [4] and
            members('advance', '_object_sequence_definitions') == [2, 4, 6] and
            members('advance', '_sprite') == [38, 14, 14, 39, 38, 14, 38] and
            offsets('_active_sequence_sprites') == [0] * 3 and offsets('_active_sequence_count') == [0] * 4,
            'Unexpected sequence fields')
    require(offsets('_listed_sprites') == [0] * 3 and offsets('_moving_sprite_count') == [0] * 4 and
            offsets('_pan_sectors') == [0] and offsets('_pan_sector_count') == [0] * 3 and
            offsets('_sprite_templates') == [0, 2, 3, 4, 5, 6, 7, 8, 9, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 29],
            'Unexpected pan, template or sprite fields')
    require(Counter(offsets('_actor_tiles')) == {0: 3, 2: 3, 4: 6, 6: 2, 8: 2, 10: 25, 12: 1, 9018: 6},
            'Unexpected tile row or actor health field')
    require(offsets('_actor_destinations') == sorted([0, 4, 8, 12] * 4) and
            offsets('_startup_actor_waypoints') == [0] * 3 + [2] * 9 and
            offsets('_patrol_points') == [0] * 3 + [4] * 3, 'Unexpected patrol destination fields')
    require(offsets('_level_icons') == [0, 0, 2, 2, 4, 4], 'Unexpected inventory fields')
    require(offsets('_teleport_terminals') == list(range(0, 24, 4)), 'Unexpected terminal fields')
    return entries, uses


def check_image(stage, rekit, path, *, demo=False):
    args = [] if demo else ['--wlink-map', stage / 'scripts.map', '--wlink-aliases', stage / 'scripts.rsp',
                            '--require-clean-map']
    first, end = (0x1dae8, 0x1e91a) if demo else (0x10010, 0x1050f)
    proof = report(rekit, 'omf-candidates', path, *(stage / (u + '.obj') for u in OBJECTS),
                   *args, '--all-code', '--min-literal-bytes', '1', '--target-range',
                   str(first - 0x10000), str(end - first))
    if not demo:
        check_map(proof, (24, 24, 62))
    entries, uses = check_loading(stage, rekit, path, args, demo, end)
    cursor = first
    for source, (unit, numbers), (base, length, count) in zip(
            proof['inputs'][:2], SCRIPT_UNITS.items(), RANGES[:2], strict=True):
        if demo:
            cursor = base
        start, absolute = cursor, 0
        for match, n in zip(source['matches'], numbers, strict=True):
            name = f'update_board_{n}_script_'
            size = LEAVES[name][1]
            if demo:
                require(cursor == dispatch.CALLS[name], f'Unexpected location for {name}')
            pos = placement(match, name, size, 0, cursor, demo)
            entries[name] = cursor
            check_fields(pos, demo, entries, uses)
            fields = pos['bindings']
            relative = sum(b['relative'] for b in fields)
            actual = len(fields) - relative, relative
            require(actual == {5: (32, 4), 7: (23, 3)}.get(n, (0, 0)), f'{name} fixups')
            absolute += actual[0]
            cursor += size
        require((cursor - start, absolute) == (length, count), f'{unit} size or sites')
    match, = proof['inputs'][2]['matches']
    pos = placement(match, DISPATCH, dispatch.SIZE, dispatch.PREFIX, cursor, demo)
    check_switch(pos, entries, demo, uses)
    require(cursor + dispatch.SIZE == end, 'Unexpected script block end')
    expected = {
        'updatesector_': 11, 'inside_': 3, 'krand_': 1, 'report_game_error_': 11,
        'restore_board_actor_sprites_': 1, 'check_teleport_terminals_': 1,
        'update_float_sprites_': 1, 'update_projectiles_': 1, 'apply_projectile_hit_': 1,
        'dispatch_actor_update_': 1, 'save_level_and_load_board_': 1,
        'adjust_status_value_': 2, 'rand_': 91, 'initrandnext_': 2, 'labs_': 36,
        # Board five moves an actor, and boards five and seven play sounds.
        'abs_': 10, 'getangle_': 9, 'move_actor_': 7 + 1, 'cansee_': 14, 'play_sound_': 21 + 2 + 1,
        '_animatecnt': 1, '_advance_clock': 12, '_actor_templates': 16,
        '_board_script_sprites': 2, '_right_icon': 7,
    }
    require(all(uses[key] == value for key, value in expected.items()), 'Changed board bindings')
    return dict(code=sum(size for _, size, _ in RANGES), scripts=sum(map(len, SCRIPT_UNITS.values())),
                absolute=sum(count for _, _, count in RANGES),
                relative=33 + sum(row[3] for row in GAME.values()),
                initialized=sum(row[0] for row in STORAGE.values()), aliases=len(ALIASES),
                message_sites=sum(len(sites) for sites in MESSAGE_SITES.values()))


def check_crt(stage, rekit, runtime, path, demo=False):
    # Three same-named modules expose both an exact prefix and two misses.
    # Ordinals select original library members only for post-link inspection.
    if runtime == LEGACY:
        ordinals = '108,206,299'
        expected = {'strcat': (55, 0, 0), 'seterrno': (59, 1, 3), 'nfree': (94, 6, 1)}
    else:
        ordinals = '85,193,429'
        expected = {'strcat': (51, 0, 0), 'seterrno': (52, 0, 3), 'nfree': (130, 8, 1)}
        if demo:
            expected = {'seterrno': expected['seterrno']}
    args = [] if demo else ['--wlink-map', stage / 'scripts.map', '--wlink-aliases', stage / 'scripts.rsp',
                            '--require-clean-map', '--require-all-members']
    scan = report(rekit, 'omf-candidates', path, stage / 'lib386/dos/clib3r.lib',
                  '--segment', '_TEXT', '--members', ordinals, *args)
    lib, = scan['inputs']
    require(lib['counts']['compared'] == 3 and not lib['skipped'], 'Incomplete CRT comparison')
    addresses = {'strcat': 0x60223, 'seterrno': 0x64689, 'nfree': 0x6170a}
    found = {}
    for match in lib['matches']:
        name = match['member']['name']
        pos, = match['placements']
        require(pos['address'] == addresses[name] if demo else pos['wlink']['supported'],
                f'Unconfirmed {name} member')
        calls = sum(b['relative'] for b in pos['bindings'])
        found[name] = match['segment']['size'], len(pos['bindings']) - calls, calls
    require(found == expected, 'Changed string, error or allocator runtime member')
    return {name: row[0] for name, row in found.items()}


def verify(stage, rekit, reference=None, controls=None):
    data_scopes(stage, rekit, controls, STORAGE, STATE)
    for unit in (*OBJECTS, *CODE):
        name = unit + '.obj'
        blob = (stage / name).read_bytes()
        if unit in SCRIPT_UNITS:
            verify_board_segments(blob, SCRIPT_UNITS[unit])
        if controls:
            require(parsed_leaf_object(blob) == parsed_leaf_object((controls / name).read_bytes()),
                    f'{name} differs from the exact control')
    runtime = sha256((stage / 'lib386/dos/clib3r.lib').read_bytes()).hexdigest()
    require(runtime in IMAGES, 'Unknown script runtime')
    header, records, digest = IMAGES[runtime]
    crt = re.findall(r'^Module: .*?clib3r\.lib\(([^)]+)\)',
                     (stage / 'scripts.map').read_text('ascii'), re.I | re.M)
    require(tuple(crt) == CRT, 'Unexpected CRT members')
    path = stage / 'scripts.exe'
    info = report(rekit, 'le-summary', path)
    require(info['sha256'] == digest and not info['issues'] and
            (info['header_offset'], info['objects'], info['pages'], info['records'],
             info['unique_sites'], info['cross_page_sites']) == (header, 2, 12, records, records, 0),
            'Unexpected script executable or LE layout')
    result = dict(sha256=digest, records=info['records'], trial=check_image(stage, rekit, path),
                  runtime=check_crt(stage, rekit, runtime, path))
    if reference:
        require(sha256(reference.read_bytes()).hexdigest() == DEMO, 'Unknown reference')
        result['runtime_in_demo'] = check_crt(stage, rekit, runtime, reference, demo=True)
        result['demo'] = check_image(stage, rekit, reference, demo=True)
        require(result['trial'] == result['demo'], 'Script contributions changed')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path)
    parser.add_argument('rekit', type=Path)
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--controls', type=Path)
    parser.add_argument('--repeat', type=Path)
    args = parser.parse_args()
    result = verify(args.stage, args.rekit, args.reference, args.controls)
    if args.repeat:
        require(args.stage.resolve() != args.repeat.resolve(), 'Use a second stage')
        other = verify(args.repeat, args.rekit, controls=args.controls)
        expected = {k: v for k, v in result.items() if k not in ('demo', 'runtime_in_demo')}
        require(other == expected, 'Changed scripts trial')
        for unit in (*OBJECTS, *CODE, *STORAGE, 'scrhost'):
            name = unit + '.obj'
            require((args.stage / name).read_bytes() == (args.repeat / name).read_bytes(),
                    f'Changed object {name}')
    print(json.dumps(result, indent=2))
