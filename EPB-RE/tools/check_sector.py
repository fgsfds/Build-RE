"""Exercise sector mechanics in isolated x86 code with synthetic Build records."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'play_sprite_sound': 2, 'stop_last_voice': 1, 'FindDistance2D': 2,
             'FindDistance3D': 3, 'xyzmirror': 2, 'krand': 0}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def player(i):
        return sym['_ps'] + 1014 * i

    def hit(i):
        return sym['_hittype'] + 71 * i

    def temp(i):
        return hit(i) + 47

    def sector(i):
        return sym['_sector'] + 40 * i

    def read(key, fmt='i'):
        return get(sym['_' + key], fmt)[0]

    def write(key, value, fmt='i'):
        put(sym['_' + key], fmt, value)

    def link(head, next_, index, order):
        put(sym['_' + head] + 2 * index, 'h', order[0] if order else -1)
        for item, successor in zip(order, [*order[1:], -1]):
            put(sym['_' + next_] + 2 * item, 'h', successor)

    def status(index, *items):
        link('headspritestat', 'nextspritestat', index, items)

    def members(index, *items):
        link('headspritesect', 'nextspritesect', index, items)

    # Only AL is a result for the char predicates. Check every low
    # byte in the two operator tests, with the high flags set as well.
    doors = {*range(150, 160), 395, 447, 448, 449, 717, 781, 1102, 1144, 1169, 1178, 1179, 4391}
    for tile in sorted({d + delta for d in doors for delta in (-1, 0, 1)} | {-1, 0, 32767}):
        require(call('isadoorwall', tile) & 255 == (tile in doors), f'Door {tile}')
    under = {15, 16, 17, 18, 19, 22, 26}
    near = {9, *range(15, 24), 25, 26, 29}
    for hi in (0, 0xc000):
        for lo in range(256):
            require(call('isanunderoperator', hi | lo) & 255 == (lo in under), 'Under operator')
            require(call('isanearoperator', hi | lo) & 255 == (lo in near), 'Near operator')

    # Intercept every voice operation. Suppression consumes one call,
    # markers with tag 1000 are skipped, and the return value is a tag.
    members(6, 25, 26, 27)
    for i, tile, tag in [(25, 4, 11), (26, 5, 1000), (27, 5, 71)]:
        put(sprite(i) + 14, 'h', tile)
        put(sprite(i) + 24, 'h', 6)
        put(sprite(i) + 38, 'hh', tag, 73)
    write('haltsoundhack', 1, 'B')
    require(call('callsound', 6, -1) == 0xffff and not read('haltsoundhack', 'B'),
            'Single suppressed call')
    for active, flags, sector_tag, alt, owner, actions, final in [
            (0, 0, 0, 73, -1, [(71, 27), (73,)], 1),
            (1, 0, 0, 73, 99, [(73, 99), (71,)], 0),
            (1, 1, 0, 0, -1, [(71,)], 0),
            (1, 0, 0, 450, -1, [], 1),
            (0, 16, 0, 73, -1, [], 0),
            (0, 0, 0x4016, 71, 89, [(71, 89)], 0),
            (0, 0, 23, 449, -1, [(71, 27), (449,)], 1)]:
        put(temp(27), 'i', active)
        put(sym['_soundm'] + 71, 'B', flags)
        put(sector(6) + 34, 'h', sector_tag)
        put(sprite(27) + 40, 'h', alt)
        for args in actions:
            expect('play_sprite_sound' if len(args) == 2 else 'stop_last_voice', *args)
        require(call('callsound', 6, owner) == 71 and get(temp(27), 'i') == (final,), 'Sound latch')
    members(6, 25, 26)
    require(call('callsound', 6, -1) == 0xffff, 'Missing marker')

    status(8, 1, 7)
    status(3, 2, 4)
    put(sprite(7) + 38, 'h', 84)
    put(sprite(7) + 24, 'h', 21)
    put(sprite(4) + 24, 'h', 21)
    put(sprite(2) + 24, 'h', 22)
    put(sprite(2) + 38, 'h', 18)
    put(temp(2), 'i', 1)
    write('animatecnt', 2)
    put(sym['_animatesect'], 'hh', 21, 42)
    require(call('check_activator_motion', 84) == 1, 'Active sector goal')
    write('animatecnt', 0)
    for tag in (11, 18, 20, 30, 31, 32, 36):
        put(sprite(4) + 38, 'h', tag)
        for state in (0, 4):
            put(temp(4), '5i', *[int(i == state) for i in range(5)])
            moving = (tag in (11, 30) if state == 4 else tag in (18, 20, 31, 32))
            require(call('check_activator_motion', 84) == moving, 'Effector slot')
    require(call('check_activator_motion', 85) == 0, 'Different activator')

    # Horizontal distance adds one. Vertical deltas round down before
    # the three-dimensional call, even for negative values.
    put(sprite(12), 'iii', 301, -130, 51)
    put(sprite(10), 'iii', 100, 110, 84)
    expect('FindDistance2D', 201, -240, result=65100)
    require(call('ldist', sprite(12), sprite(10), full=True) == 65101, 'Planar distance')
    expect('FindDistance3D', 201, -240, -3, result=100231)
    require(call('dist', sprite(12), sprite(10), full=True) == 100231, 'Spatial distance')

    order = [3, 8, 1, 9]
    link('connecthead', 'connectpoint2', 0, order)
    write('myconnectindex', 3, 'h')
    for i, health, delta in [(3, 0, 0), (8, -1, 1), (1, 2, 3), (9, 80, -3)]:
        put(player(i) + 832, 'h', i + 40)
        put(player(i) + 568, 'iii', 100 + delta, 108, 84 - 7168 - 31)
        put(sprite(i + 40) + 24, 'h', 10 if i == 9 else i)
        put(sprite(i + 40) + 42, 'h', health)
    require(call('checkcursectnums', 10) == 9 and call('checkcursectnums', 9) == 0xffff,
            'Occupant uses the sprite sector')
    result = 0x521000
    write('multimode', 1)
    require(call('findplayer', sprite(10), result) == 3 and get(result, 'i') == (3,),
            'Single-player selection')
    write('multimode', 4)
    require(call('findplayer', sprite(10), result) == 1 and get(result, 'i') == (6,),
            'Living players tied on previous positions')
    put(player(1) + 532, 'iii', 100, 110, 84)
    require(call('findotherplayer', 1, result) == 9 and get(result, 'i') == (454,),
            'Self excluded and no vertical bias')
    for i in (1, 9):
        put(sprite(i + 40) + 42, 'h', 0)
    require(call('findplayer', sprite(10), result) == 0 and get(result, 'i') == (0x7fffffff,),
            'No live players')
    require(call('findotherplayer', 1, result) == 1 and get(result, 'i') == (0x7fffffff,),
            'No live opponent')

    # The actual combat unit maintains the interpolation arrays.
    # A replacement updates one goal and keeps a single registration.
    floor = sector(18) + 8
    ceiling = sector(19) + 4
    put(floor, 'i', 20000)
    put(ceiling, 'i', -22000)
    write('numinterpolations', 0)
    write('startofdynamicinterpolations', 0)
    require(call('getanimationgoal', floor, full=True) == 0xffffffff, 'Absent goal')
    require(call('setanimation', 18, floor, 18000, 19, full=True) == 0, 'New floor goal')
    require(read('animatevel') == -19 and read('oldipos') == 20000, 'Negative velocity')
    require(call('setanimation', 18, floor, 20007, 3, full=True) == 0, 'Replacement')
    require(read('animatecnt') == read('numinterpolations') == 1 and
            read('curipos', 'I') == floor and read('animatevel') == 3, 'Interpolation deduplication')
    require(call('setanimation', 19, ceiling, -22003, 8) == 1, 'Second goal')
    require(call('getanimationgoal', ceiling, full=True) == 1, 'Ceiling slot')
    write('animatecnt', 63)
    require(call('setanimation', 18, floor, 0, 1, full=True) == 0xffffffff and
            read('animategoal') == 20007, 'Capacity precedes replacement')
    write('animatecnt', 2)
    members(18, 31, 32)
    for i in (31, 32):
        put(sprite(i) + 8, 'i', 19920)
        put(sprite(i) + 26, 'h', 3 if i == 32 else 1)
    for i, index, z, owner in [(3, 18, 19000, 0), (8, 18, 20000 - 16384, 5),
                               (1, 18, 19500, -1), (9, 19, 19700, 4)]:
        put(player(i) + 670, 'h', index)
        put(player(i) + 540, 'i', z)
        put(player(i) + 596, 'i', -33)
        put(sprite(i + 40) + 30, 'h', owner)
    write('movefifoplc', 0)
    write('myz', 18700)
    write('myzvel', -17)
    call('doanimations')
    require(get(floor, 'i') == (20007,) and get(ceiling, 'i') == (-22003,), 'Goal clamps')
    require(get(player(3) + 540, 'i') == (19012,) and get(player(3) + 596, 'i') == (0,),
            'Local rider takes a full step')
    require((read('myz'), read('myzvel')) == (18712, 0) and
            get(sym['_myzbak'] + 255 * 4, 'i') == (19012,), 'Prediction ring wrap')
    for i, z in [(8, 20000 - 16384), (1, 19500), (9, 19700)]:
        require(get(player(i) + 540, 'i') == (z,) and get(player(i) + 596, 'i') == (-33,),
                'Excluded rider')
    require(get(sprite(31) + 8, 'i') == (19932,) and get(sprite(32) + 8, 'i') == (19920,),
            'Effector sprite stays put')
    require(get(hit(31) + 43, 'i') == (19920,) and get(hit(31) + 19, 'i') == (20012,),
            'Sprite history and unclamped floor')
    require(read('animatecnt') == 2 and read('numinterpolations') == 2, 'No early completion')

    # Finishing slot zero swaps in a still-moving ceiling. Its tag
    # suppresses the floor's completion event before callsound can run.
    put(sector(19) + 34, 'h', 18)
    put(sym['_animategoal'] + 4, 'i', -22100)
    write('haltsoundhack', 1, 'B')
    call('doanimations')
    require((read('animatecnt'), read('numinterpolations'), read('haltsoundhack', 'B')) ==
            (1, 1, 1), 'Ceiling swap suppression')
    require(get(ceiling, 'i') == (-22035,) and read('animateptr', 'I') == ceiling and
            read('animatesect', 'h') == 19 and read('animatevel') == -8 and
            read('animategoal') == -22100 and read('curipos', 'I') == ceiling, 'Goal swap')
    put(sector(19) + 34, 'h', 21)
    put(ceiling, 'i', -22100)
    call('doanimations')
    require(read('animatecnt') == read('numinterpolations') == read('haltsoundhack', 'B') == 0,
            'Final completion')
    call('doanimations')

    # Camera updates happen after the counter reaches eleven. The
    # distance threshold is strict and ownership has priority.
    write('screenpeek', 8, 'h')
    write('camsprite', 0, 'h')
    call('animatecamsprite')
    write('camsprite', 10, 'h')
    put(player(8) + 798, 'h', 121)
    put(player(8) + 832, 'h', 12)
    put(sprite(10) + 30, 'h', -1)
    put(sprite(10) + 14, 'h', 75)
    put(temp(10), 'i', 10)
    call('animatecamsprite')
    require(get(temp(10), 'i') == (11,) and get(sprite(10) + 30, 'h') == (-1,), 'Camera delay')
    call('animatecamsprite')
    require(get(temp(10), 'i') == (0,) and get(sprite(10) + 30, 'h') == (121,), 'Camera owner')
    put(player(8) + 798, 'h', -1)
    for distance in (2048, 2047):
        put(temp(10), 'i', 12)
        expect('FindDistance3D', 201, -240, -3, result=distance)
        if distance < 2048:
            expect('xyzmirror', 121, 75)
        call('animatecamsprite')
        require(get(temp(10), 'i') == (0,), 'Camera reset')

    # Tags on these four force fields exercise reset, panning, random
    # reseeding and the exact probability boundary. Two controls stay put.
    write('numanimwalls', 6, 'h')
    for i, tile, tag, flags, extra in [(0, 663, 1024, 16, 1), (1, 664, 1024, 16, 0),
                                       (2, 665, 1920, 16, 0), (3, 663, 1921, 16, 0),
                                       (4, 662, 1024, 16, 0), (5, 663, 1024, 8, 0)]:
        put(sym['_animwall'] + 6 * i, 'hi', 9 + i, tag)
        wall = sym['_wall'] + (9 + i) * 32
        put(wall + 14, 'hhh', flags, 263, tile)
        put(wall + 22, '4B', 11, 13, 0, 27)
        put(wall + 30, 'h', extra)
    for value in (31, 7, 32):
        expect('krand', result=value)
    call('animatewalls')
    for i, (tile, tag) in enumerate([(664, 0), (663, 1152), (665, 1024), (664, 2049),
                                     (662, 1024), (663, 1024)]):
        wall = sym['_wall'] + (9 + i) * 32
        require(get(wall + 16, 'hh') == (263, tile) and get(wall + 30, 'h') == (0,),
                'Force field tile and reset')
        require(get(sym['_animwall'] + 6 * i, 'hi') == (9 + i, tag), 'Animated wall record')
        require(get(wall + 22, 'BB') == (11, 13), 'Wall repeats')
        require(get(wall + 24, 'BB') == ((255, 26) if i < 4 else (0, 27)), 'Force field panning')

    # Equal displacement is insufficient on its own. A matching
    # destination sector can still start the entire linked group.
    status(3, 14, 15, 16, 17)
    put(sprite(13) + 24, 'h', 21)
    put(sprite(13) + 40, 'h', 66)
    put(sector(21) + 8, 'i', 900)
    put(sector(21) + 36, 'h', 41)
    put(temp(13) + 8, 'i', 915)
    for i, tag, group in [(14, 16, 66), (15, 17, 65), (16, 17, 66), (17, 17, 66)]:
        put(sprite(i) + 24, 'h', i)
        put(sprite(i) + 34, 'h', 15)
        put(sprite(i) + 38, 'hh', tag, group)
    for direction, destination, tolerance, sound in [
            (1, 41, 15, None), (1, 40, 15, 71), (-1, 42, 15, 71), (0, 64, 14, 73)]:
        put(sector(16) + 36, 'h', destination)
        put(sprite(16) + 34, 'h', tolerance)
        for i in range(14, 18):
            put(temp(i), 'ii', 48, 51)
        if sound is not None:
            expect('play_sprite_sound', sound, 13)
        require(call('activatewarpelevators', 13, direction) & 255 == (sound is None),
                'Warp destination')
        for i in range(14, 18):
            expected = (direction, direction) if i >= 16 and sound is not None else (48, 51)
            require(get(temp(i), 'ii') == expected, 'Warp group')
    # Both Watcom switch tables have their own local _TEXT binding.
    # The premap and sector objects must still share the active counts.
    premap = 'premapu' if target == 'update' else 'premap'
    unit = 'sectoru' if target == 'update' else 'sector'
    require(sym[unit + '/@segment:_TEXT'] == sym['callsound_'] and
            sym[premap + '/@segment:_TEXT'] == sym['pickrandomspot_'] and
            sym['callsound_'] != sym['pickrandomspot_'], 'Distinct text bases')
    require(call('setanimation', 18, floor, 22000, 7) == 0, 'Goal before reset')
    write('spriteqamount', 0, 'h')
    write('numplayers', 1, 'h')
    call('resetprestat', 3, 8)
    require(read('animatecnt') == read('numinterpolations') == read('numanimwalls', 'h') == 0 and
            read('camsprite', 'h') == -1, 'Shared premap and sector state')
    call('doanimations')
    call('animatewalls')
    call('animatecamsprite')
    require(get(floor, 'i') == (20007,), 'No stale floor movement')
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
        names = ({'sectoru', 'combatu', 'premapu'} if target == 'update' else
                 {'sector', 'combat', 'premap'})
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous sector unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'sector calls passed')


if __name__ == '__main__':
    main()
