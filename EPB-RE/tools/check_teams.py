"""Exercise both roster setup loops and their player and owner lookups."""
import argparse
import json
from pathlib import Path
import sys

import build_crt
from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS, link_section, load_module


def check(target, objects, sections, rows, build):
    update = target == 'update'
    stubs = {'deletesprite': 1, 'getglobalz': 1, 'movesprite': 5, 'checkhitsprite': 2,
             'play_xyz': 5, 'match_message' if update else 'trigger_handler': 1}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)
    if update:
        # Use the actual Watcom fill, including its register calling convention.
        manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
        row = build_crt.placement(manifest, target, '__stos')
        digest = row['sha256']
        module = load_module(INPUTS / 'omf' / manifest['inputs'][digest]['file'], digest)
        code, sites = link_section(row, module, objects)
        entry, = [off for seg, off, name in module[1] if name == '__STOSD' and seg == 1]
        require(not sites and row['address'] + entry == sym['__STOSD'], 'Dword fill entry')
        put(row['address'], f'{len(code)}s', code)

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def slot(team, i):
        return sym['_' + team] + (44 if update else 16) * i

    def read_int(name):
        return get(sym['_' + name], 'i')[0]

    def put_int(name, value):
        put(sym['_' + name], 'i', value)

    # Check all eight positions, including an unavailable active player
    # before the first replacement and the full-width failure value.
    for first in range(9):
        for i in range(8):
            put(slot('home', i) + 4, 'i', int(i >= first or update))
            if update:
                put(slot('home', i) + 40, 'i', int(i < first))
        require(call('next_player', full=True) == (first if first < 8 else 0xffffffff),
                'First replacement or no active slot')
    if update:
        put(slot('home', 1) + 40, 'i', 0)
        put(slot('home', 1) + 4, 'i', 0)
        put(slot('home', 5) + 40, 'i', 0)
        require(call('next_player') == 5, 'Skip inactive and current slots')

    arrays = ['counter', 'direction']
    if update:
        arrays.append('saved_counter')
    for array in arrays:
        put(sym['_' + array], '16384s', b'Z' * 16384)
    call('reset_teams')
    for array in arrays:
        require(get(sym['_' + array], '4096i') == ((-1 if update else 0),) * 4096,
                'Reset all entries in ' + array)

    # Each tuple gives a name initial, first roster value, home tile and
    # icon, and away tile. The ranges for F and G depend on the first value.
    uniform = [('A', 1, 0xa3c, 32, 0xd3a), ('F', 1, 0xa3c, 32, 0xd3a),
               ('G', 1, 0xb3c, 30, 0xb3a), ('Q', 1, 0xd3c, 31, 0xd3a),
               ('E', 0, 0xd3c, 31, 0x93a), ('F', 0, 0x93c, 32, 0x93a),
               ('Q', 0, 0x23c, 33, 0x23a), ('P', 1, 0xb3c, 30, 0xb3a)]
    player = sym['_ps'] + 2 * 1014
    for mode, players, multi in ([(1, 1, 1), (0, 1, 1), (1, 2, 2), (1, 1, 2)] if update
                                 else [(1, 1, 1), (0, 1, 1)]):
        put(sprite(0), f'{4096 * 44}s', b'')
        for team, extra in [('home', 0), ('away', 100)]:
            for i, (initial, flag, *_) in enumerate(uniform):
                put(slot(team, i), '44s' if update else '16s', b'')
                entry = sym['_' + team + '_roster'] + 71 * i
                put(entry, '51s5i', initial.encode(), flag, 12, 34, 56, 65536 + extra + i)
        put(slot('home', 7), 'I', sprite(3))
        put(sprite(3) + 8, 'i', -8000)
        put(sprite(4) + 14, 'h', 532)
        put(sprite(6), '3iHh', 11, 12, 13, 0, 0xea0)
        put(sprite(7), '3iHh', 21, 22, 23, 0, 0xea3)
        put(sprite(4095), '3iHh', 31, 32, 33, 0, 0xea3)
        put(sym['_myconnectindex'], 'h', 2)
        put(player + 532, '3i', 500, -700, 900)
        put(player + 656, 'i', -1)
        put(player + 664, 'h', 1929)
        put(player + 786, 'h', -1)
        for name in ('deleted', 'home_count', 'away_count'):
            put_int(name, 0)
        put_int('needs_teams', 1)
        put_int('game_mode', mode)
        for index in range(8):
            for base, tile in ((10, 0x23c), (20, 0x23a)):
                put(sprite(base + index) + 14, 'h', tile)
                put(sprite(base + index) + 20, 'BB', 4, 5)
        if update:
            put(sym['_numplayers'], 'h', players)
            put_int('multimode', multi)
            put(sym['_sprite_state'], '16384s', b'Z' * 16384)
            put(sym['_team_icon'], '8i', *([-7] * 8))
        else:
            # Retail follows groups 0 through 14. Deletion unlinks the
            # current sprite, so continuing the scan needs the saved link.
            put(sym['_headspritestat'], '16h', *([-1] * 16))
            for group, indices in [(0, [4, 6, 7]), (3, list(range(10, 18))),
                                   (14, list(range(20, 28))), (15, [4095])]:
                put(sym['_headspritestat'] + 2 * group, 'h', indices[0])
                for index, link in zip(indices, indices[1:] + [-1]):
                    put(sym['_nextspritestat'] + 2 * index, 'h', link)

        def unlink(index):
            if update:
                # Mark a slot already visited. Only the final fill can erase it.
                put(sym['_sprite_state'], 'i', 1234)
            else:
                put(sym['_nextspritestat'] + 2 * index, 'h', -1)

        if update:
            expect('deletesprite', 17, effect=unlink)
        elif not mode:
            for index in range(10, 18):
                expect('deletesprite', index, effect=unlink)
        if not mode or players > 1:
            for index in range(20, 28):
                expect('deletesprite', index, effect=unlink)

        # Setup includes a reset and, in the update, a full 4096-sprite
        # scan followed by a second clear through the runtime.
        call('setup_teams', instruction_limit=180000)
        require(tuple(read_int('home_' + axis) for axis in 'xyz') ==
                ((31, 32, 33) if update else (21, 22, 23))
                and tuple(read_int('away_' + axis) for axis in 'xyz') == (11, 12, 13),
                'Status boundary or last sprite')
        if players == 1:
            require(get(sprite(3), '3i') == (500, -700, 900 if update else -8000)
                    and get(sprite(3) + 14, 'h') == (532,)
                    and get(sprite(3) + 28, 'h') == (1929,)
                    and get(slot('home', 7), 'Iiii') == (sprite(3), 1, 4, 65543)
                    and get(player + 656, 'i') == (7,) and get(player + 786, 'h') == (7,),
                    'Reserved local slot, coordinates and 16-bit weapon')
            if update:
                require(get(slot('home', 7) + 40, 'i') == (1,)
                        and get(sym['_team_icon'] + 28, 'i') == (33,), 'Current player')
        else:
            require(get(sprite(4) + 12, 'H') == (10,) and get(player + 656, 'i') == (-1,),
                    'Multiplayer player marker')

        away = 8 if mode and players == 1 else 0
        home = 7 if mode or update else 0
        deleted = (1 if mode else 9) if update else (0 if mode else 16)
        require(read_int('sound_count_a') == home + 1 and read_int('sound_count_b') == away
                and read_int('home_count') == read_int('needs_teams') == 0
                and read_int('away_count') == (0 if update else away)
                and read_int('deleted') == deleted,
                'Counts, overflow deletion and reset')
        if update:
            require(get(sym['_sprite_state'], '4096i') == (0,) * 4096, 'Dword fill')
        for team, count, base, extra, lookup in [('home', home, 10, 0, 'find_sound_owner_a'),
                                                  ('away', away, 20, 100, 'find_sound_owner_b')]:
            for i in range(count):
                entry = slot(team, i)
                actor = sprite(base + i)
                require(get(entry, 'Iiii') == (actor, 1, base + i, 65536 + extra + i)
                        and call(lookup, base + i, full=True) == i, 'Slot and owner lookup')
                tile = uniform[i][2 if team == 'home' else 4]
                size = 15 if tile in (0x23a, 0x23c) or (not update and team == 'away') else 20
                if team == 'home' and update:
                    require(get(sym['_team_icon'] + 4 * i, 'i') == (uniform[i][3] if mode else -7,)
                            and get(entry + 16, 'i') == (tile if mode else 0,)
                            and get(entry + 40, 'i') == (0,), 'Stored home uniform')
                if not mode:
                    tile = 0x23c
                elif team == 'away' and multi >= 2:
                    tile = 532
                require(get(actor + 14, 'h') == (tile,) and get(actor + 20, 'BB') ==
                        ((size, size) if mode else (4, 5)), 'Uniform and size')
                require(get(sym['_counter'] + (base + i) * 4, 'i') ==
                        (-1 if update else 0 if team == 'away' else 50,), 'Initial counter')
            require(call(lookup, 99, full=True) == 0xffffffff, 'Unknown sprite')
        require(call('next_player', full=True) == (0 if home else 7), 'Available player')

        if (mode, players, multi) == (1, 1, 1):
            # Tag the last local player using the newly populated table.
            # Retail removes slot 7 before the search. The update skips
            # the current player, leaving the active flag set.
            for i in range(7):
                put(slot('home', i) + 4, 'i', 0)
            put(sym['_headspritestat'] + 8, 'h', 48)
            put(sym['_nextspritestat'] + 96, 'h', -1)
            put(sprite(48) + 14, 'h', 639)
            put(sprite(48) + 24, 'hh', 1, 4)
            put(sprite(48) + 34, 'hh', -1, -250)
            put(sym['_results'], '5i', 0, 0, 0, 0, 0)
            put(player + 930, 'BB', 6, 91)
            expect('getglobalz', 48)
            expect('movesprite', 48, 0, 0, 0, 0x1000040, result=0xc004)
            expect('checkhitsprite', 4, 48)
            if update:
                put_int('tagged_a', 0)
                expect('play_xyz', 404, 4, 0, 0, 0)
                expect('match_message', 498)
            else:
                expect('trigger_handler', sym['_lose'])
            expect('deletesprite', 48)
            call('moveweapons')
            require(get(slot('home', 7) + 4, 'i') == (int(update),)
                    and get(player + 930, 'BB') == (1 if update else 6, 91)
                    and get(sym['_results'], '5i') == (0, 0, 100, 0, 0), 'Last local tag')
    return len(calls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path, help='directory containing Unicorn')
    parser.add_argument('--build', type=Path, default=Path('work/restoration-build'))
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies.resolve()))
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
    for target, info in versions.items():
        names = {'teams', 'slotaret', 'slotbret', 'matchio'} if target == 'retail-1.0' else {
            'teamsu', 'slotaupd', 'slotbupd', 'matchiou'}
        names.update(('actors' if target == 'retail-1.0' else 'actorsu', 'sprclass', 'sndpos'))
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous team unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'team calls passed')


if __name__ == '__main__':
    main()
