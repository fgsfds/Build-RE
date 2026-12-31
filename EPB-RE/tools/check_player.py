"""Exercise the player routines with the real frame, HUD renderer and sprite classifiers."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    update = target == 'update'
    stubs = {
        'krand': 0, 'EGS': 13, 'updatesector': 3, 'hitscan': 14, 'FindDistance2D': 2,
        'cansee': 8, 'integer_abs': 1, 'rotatesprite': 12, 'displayweapon': 1, 'show_teams': 0,
        'displaymasks': 1, 'moveclouds': 0, 'operatefta': 0, 'menus': 0, 'setbrightness': 2,
    }
    if update:
        stubs['ldist'] = 2
    else:
        stubs['guts'] = 4
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    def write(name, value, fmt='i'):
        put(sym['_' + name], fmt, value)

    def read(name, fmt='i'):
        return get(sym['_' + name], fmt)[0]

    def sprite(index):
        return sym['_sprite'] + 44 * index

    def sector(index):
        return sym['_sector'] + 40 * index

    def sine(index, value):
        put(sym['_sintable'] + 2 * (index & 2047), 'h', value)

    p = sym['_ps'] + 1014
    actor = sprite(9)
    write('screenpeek', 1, 'h')
    write('myconnectindex', 3, 'h')
    put(p + 670, 'h', 7)
    put(p + 798, 'h', -1)
    put(p + 832, 'h', 9)
    put(sector(7) + 29, 'B', 135)
    clip = (3, 6, 615, 447)
    for side, value in zip(('x1', 'y1', 'x2', 'y2'), clip):
        write('window_' + side, value)

    # Half scale and the sector palette come from the real HUD tile code.
    def panel(x, y, tile):
        expect('integer_abs', -2, result=2)
        expect('rotatesprite', (x + 20) << 16, (y + 10) << 16, 32768, 0, tile, 0, 135, 2, *clip)

    write('panel_period', 4)
    for timer, light, next_timer, next_light in [
        (0, 0, 1, 1), (1, 1, 2, 1), (4, 9, 5, 0), (31999, 0, 0, 0), (-1, 0, 0, 0),
    ]:
        write('panel_timer', timer)
        write('panel_light', light)
        panel(-21, 182, 651 if light else 652)
        call('display_panel', -21, 182)
        require((read('panel_timer'), read('panel_light')) == (next_timer, next_light),
                'Panel timer wrap or light state')

    # Test the retail palette priority and the update's shared return.
    for heat, ceiling, tag, palette in [
        (1, 85, 2, 'slimepal'), (0, 200, 0, 'slimepal'), (0, 202, 2, 'slimepal'),
        (0, 199, 2, 'waterpal'), (0, 203, 1, 'palette'),
    ]:
        put(p + 976, 'B', heat)
        put(p + 997, 'I', 0x420000)
        put(sector(7) + 16, 'h', ceiling)
        put(sector(7) + 34, 'h', tag)
        write('restorepalette', 0, 'B')
        call('setpal', p)
        expected = 0x420000 if update else sym['_' + palette]
        require(get(p + 997, 'I') == (expected,) and read('restorepalette', 'B') == int(not update),
                'Player palette selection')

    # Follow displayrest through display_panel to draw_scaled_tile. The update
    # actually executes the alignment before setpal's shared RET.
    write('camerasprite', -1, 'h')
    write('xdim', 640)
    write('ydim', 480)
    write('brightness', 27)
    if not update:
        expect('setbrightness', 6, sym['_palette'])
    expect('displayweapon', 1)
    expect('show_teams')
    panel(270, 150, 652)
    expect('displaymasks', 1)
    expect('moveclouds')
    expect('rotatesprite', 47 << 16, 179 << 16, 65536, 0, 14, 0, 0, 0, 0, 0, 639, 479)
    expect('operatefta')
    expect('menus')
    call('displayrest', 0)
    require(read('panel_timer') == 1 and read('panel_light') == 1
            and not read('restorepalette', 'B'), 'Frame to HUD handoff')

    if not update:
        # Fractional damage precedes shield absorption. A shield that runs
        # out absorbs only what was left, including when the roll rounds down.
        for health, partial, shield, roll, final, remainder, carry in [
            (105, 511, 20, None, 104, 20, 511), (100, 256, 0, None, 99, 0, 0),
            (100, -257, 8, None, 102, 8, -257), (60, 0, 90, 29, 79, 71, 0),
            (60, 0, 4, 59, 64, 0, 0), (99, 0, 10, 30, 99, 10, 0),
        ]:
            put(actor + 42, 'h', health)
            put(p + 674, 'h', 100)
            put(p + 848, 'h', partial)
            put(p + 908, 'h', shield)
            if roll is not None:
                expect('krand', result=roll)
            call('incur_damage', p)
            require(get(actor + 42, 'h') == (final,) and get(p + 908, 'h') == (remainder,)
                    and get(p + 848, 'h') == (carry,), 'Damage or shield accounting')

        for god in (0, 1):
            write('god', god, 'B')
            put(actor + 12, 'H', 0x101)
            put(actor + 42, 'h', 100)
            if not god:
                expect('guts', actor, 2286, 8, 3)
            call('quickkill', p)
            require(get(p + 1008, '3B') == (48,) * 3 and get(p + 628, 'i') == (48,)
                    and get(actor + 12, 'H') == (0x8101,) and get(actor + 42, 'h') == (0,),
                    'Quick kill or palette flash')

    for random, angle in [(0, 64), (128, 0), (255, -64), (0x1181, -1)]:
        put(p + 544, 'I', 0x7fffffff)
        expect('krand', result=random)
        call('forceplayerangle', p)
        require(get(p + 544, 'I') == (0x8000003f,) and get(p + 672, 'h') == (angle,)
                and get(p + 896, 'h') == (angle,) and get(p + 1013, 'B') == (9,),
                'Forced player angle')

    # No direct caller was found for tracers in either image. Call its
    # original entry explicitly, including all three callee-popped words.
    call('tracers', 0, 0, 0, 3000, 83, 10, 1)
    call('tracers', 0, 0, 0, 3084, 0, 10, 0)
    put(sym['_ps'] + 832, 'h', 55)
    put(sector(5) + 34, 'h', 2)

    def change_sector(old, new):
        def update_sector(x, y, addr):
            require(get(addr, 'h') == (old,), 'Tracer sector carry')
            put(addr, 'h', new)
        return update_sector

    expect('updatesector', 750, -21, None, effect=change_sector(-1, 4))
    expect('EGS', 4, 750, -21, 2, 2329, -32, 14, 14, 0, 0, 0, 55, 5)
    expect('updatesector', 1500, -42, None, effect=change_sector(4, -1))
    expect('updatesector', 2250, -63, None, effect=change_sector(-1, 5))
    for value in (0x1234, 6, 7):
        expect('krand', result=value)
    expect('EGS', 5, 2250, -63, 6, 661, -32, 7, 6, 0x234, 0, 0, 55, 5)
    call('tracers', 0, 0, 0, 3000, -84, 11, 3)

    # Intercept the ray only at the Build boundary. Its output pointers
    # must be distinct, and the selected wall or sprite must reach the caller.
    out = 0x460000
    xyz = (-190, 200, 25000)
    put(p + 532, '3i', *xyz)
    put(p + 664, 'h', -5)
    put(actor, '3i', *xyz)
    put(actor + 24, 'h', 7)
    put(actor + 28, 'h', -5)
    sine(-5, -333)
    sine(507, 11222)

    def trace(name, tile, height, wall, masked=False):
        put(out, 'h', -99)
        put(actor + 14, 'h', tile)
        put(sym['_wall'] + 32 * 8 + 14, 'h', 16 if masked else 0)
        player_ray = name == 'hitawall'

        def hit(*args):
            addresses = args[7:13]
            require(len(set(addresses)) == 6, 'Aliased hit outputs')
            for address, value, fmt in zip(addresses, (3, wall, 19, 19, 121, 1000), 'hhhiii'):
                put(address, fmt, value)

        expect('hitscan', -190, 200, 25000 - height * 256, 7, 11222, -333, 0,
               None, out if player_ray else None, out if name == 'hitasprite' else None,
               None, None, None, 0x10001 if player_ray else 0x1000040, effect=hit)
        blocked = name == 'hitasprite' and masked and wall == 8 and tile == 1550
        if not blocked:
            expect('FindDistance2D', 209, -79, result=0x12345)
        args = {'hits': (9,), 'hitasprite': (9, out), 'hitawall': (p, out)}
        distance = call(name, *args[name], full=True)
        require(distance == (1 << 30 if blocked else 0x12345), 'Ray distance')
        require(get(out, 'h') == ({'hits': -99, 'hitasprite': 19, 'hitawall': wall}[name],),
                'Ray output selection')

    trace('hits', 532, 40, -1)
    trace('hits', 1550, 0, 8)
    trace('hitasprite', 1550, 42, 8, True)
    trace('hitasprite', 1550, 42, 8)
    trace('hitasprite', 532, 39, 8, True)
    trace('hitasprite', 77, 0, -1)
    trace('hitawall', 77, 0, 8, True)

    # Synthetic sines define a cone bounded by y = +/- x/2.
    for index, value in ((0, 0), (-16, -8192), (16, 8192), (496, 16384), (512, 16384), (528, 16384)):
        sine(index, value)
    order = (10, 13, 1, 2)
    put(sym['_aim_priorities'], '4h', *order)
    source = sprite(80)
    put(source, 'iii', 0, 0, 12000)
    put(source + 14, 'h', 532)
    put(source + 24, 'h', 7)
    put(source + 34, 'h', 1)
    put(p + 544, 'i', 104)
    put(p + 792, 'h', -4)

    def candidates(*groups):
        for status, group in zip(order, (*groups, (), (), (), ())):
            put(sym['_headspritestat'] + 2 * status, 'h', group[0] if group else -1)
            for i, nxt in zip(group, (*group[1:], -1)):
                put(sym['_nextspritestat'] + 2 * i, 'h', nxt)

    def candidate(i, x=1024, y=0, z=12000, tile=532, *, repeat=40, pal=0, flags=257,
                  health=1, visible=1):
        addr = sprite(i)
        put(addr, 'iiiHh', x, y, z, flags, tile)
        put(addr + 17, 'B', pal)
        put(addr + 20, 'B', repeat)
        put(addr + 24, 'h', 4)
        put(addr + 42, 'h', health)
        if visible is not None:
            expect('cansee', x, y, z if tile in (2360, 2420) else z - 8192, 4,
                   0, 0, 3808, 7, result=visible)

    def aim(expected, weapon=0):
        put(p + 786, 'h', weapon)
        result = call('aim', source, 16)
        require(result == (expected & 65535), f'Aim selected {result} instead of {expected}')

    candidates()
    aim(-1)
    candidates((1, 2, 3, 4), (5,))
    candidate(1, 1536)
    candidate(2, 1024, -512)
    candidate(3, 1024, 512, visible=None)
    candidate(4, 700, visible=0)
    candidate(5, 600, visible=None)
    aim(2)
    candidates((1, 2, 3, 4), (5, 6, 7), (8,), (9,))
    candidate(1, repeat=0, visible=None)
    candidate(2, health=-1, visible=None)
    candidate(3, flags=0x8101, visible=None)
    candidate(4, 512, visible=None)
    candidate(5, 1024, -513, visible=None)
    candidate(6, 1024, 513, visible=None)
    candidate(7, flags=1, visible=None)
    candidate(8, tile=77, visible=None)
    candidate(9, tile=2420)
    aim(9)
    write('coop', 1)
    candidates((1, 2))
    candidate(1, tile=532, visible=None)
    candidate(2, tile=2360)
    aim(2)
    write('coop', 0)
    candidates((1, 2, 3))
    candidate(1, tile=1550, repeat=29, visible=None)
    candidate(2, tile=2370, repeat=1)
    candidate(3, 768, tile=1550, repeat=30)
    aim(3, 14 if update else 11)
    candidates((1, 2))
    candidate(1, tile=1550, pal=1, visible=None)
    candidate(2, tile=1550, pal=0)
    aim(2, 17 if update else 14)
    candidate(1, 1000, z=22000)  # Height 100 still calls cansee, then fails.
    candidate(2, 1000, z=21999)
    aim(2)
    put(source + 14, 'h', 77)
    candidate(1, 1000, z=22000)
    candidate(2, 1000, z=21999, visible=None)
    aim(1)

    # The sprite classifier also honors the runtime actor flags.
    candidates((), (), (1,))
    candidate(1, 1024, 512, tile=77)
    put(sym['_actor_flags'] + 77, 'B', 1)
    aim(1)

    if update:
        # Run both real map classifiers across all 4,096 slots. EPB narrows
        # the distance to signed 16 bits before choosing the nearest tile.
        put(sprite(0), f'{44 * 4096}s', b'')
        for family, tile in (('a', 0x23a), ('b', 0x23c)):
            name = 'nearest_' + family
            put(sprite(4) + 14, 'h', 0x23c if family == 'a' else 0x23a)
            require(call(name, 80, instruction_limit=400000) == 65535, 'Empty tile scan')
            for index, distance in ((1, 107), (6, 107), (4095, 0x1000b)):
                put(sprite(index) + 14, 'h', tile)
                expect('ldist', source, sprite(index), result=distance)
            require(call(name, 80, instruction_limit=400000) == 4095, 'Last candidate or narrowing')
            for index, distance in ((1, 0x8001), (6, 0x8001), (4095, 7)):
                expect('ldist', source, sprite(index), result=distance)
            require(call(name, 80, instruction_limit=400000) == 1, 'Signed distance or tie')
            for index in (1, 6, 4095):
                put(sprite(index) + 14, 'h', 0)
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
        names = {'playeru' if target == 'update' else 'player', 'frame', 'sprclass', 'hudtiles'}
        if target == 'update':
            names.update(('tilea', 'tileb'))
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous player unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'player calls passed')


if __name__ == '__main__':
    main()
