"""Check map and child sprite initialization on synthetic sectors and actors."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'insertsprite': 2, 'gameexit': 1, 'changespritestat': 2, 'makeitfall': 1,
             'setsprite': 4, 'krand': 0, 'getceilzofslope': 3, 'getflorzofslope': 3,
             'badguy': 1, 'ssp': 2, 'updatesector': 3, 'insertspriteq': 1, 'getangle': 2,
             'check_fta_sounds': 1, 'getglobalz': 1, 'setinterpolation': 1,
             'nextsectorneighborz': 4, 'FindDistance2D': 2, 'labs': 1, 'sprintf': 4,
             'callsound': 2, 'setsectinterpolate': 1}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl={'sprintf'})

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def hit(i):
        return sym['_hittype'] + 71 * i

    def sector(i):
        return sym['_sector'] + 40 * i

    def wall(i):
        return sym['_wall'] + 32 * i

    def val(addr, fmt='h'):
        return get(addr, fmt)[0]

    def status(n):
        expect('changespritestat', slot, n, effect=lambda i, k: put(sprite(i) + 26, 'h', k))

    def temp(i):
        return val(h + 47 + 4 * (i - 1), 'i')

    slot = 12
    s, h, room = sprite(slot), hit(slot), sector(7)
    parent, local = sprite(9), sym['_ps'] + 1014
    script = 0x510000

    def reset(tile, tag=0, *, palette=0, angle=512, link=9, z=3000):
        put(s, '44x')
        put(s, 'iii', 55, -49, z)
        put(s + 14, 'hbB', tile, -4, palette)
        put(s + 20, 'BB', 22, 33)
        put(s + 24, 'hhh', 7, 0, angle)
        put(s + 38, 'hh', tag, link)
        put(h, '71s', b'\x37' * 71)
        put(parent, '44x')
        put(room, '40x')
        put(room, 'hhii', 31, 2, -8000, 12000)
        put(room + 20, 'bB', -13, 3)
        put(room + 26, 'hbB', -42, 15, 6)
        put(room + 34, 'hhh', 0, -1, -13)
        put(sector(5), '40x')
        for index, x, y, neighbor, shade in ((31, 17, -21, -1, 23), (32, 69, 80, 5, 7)):
            put(wall(index), '32x')
            put(wall(index), 'ii2xhh', x, y, -1, neighbor)
            put(wall(index) + 20, 'b', shade)
        put(sym['_numplayers'], 'h', 1)
        put(sym['_myconnectindex'], 'h', 1)
        put(sym['_connecthead'], 'h', 1)
        put(local + 1011, 'B', 0)
        put(sym['_actorscrptr'] + 4 * tile, 'I', 0)
        put(sym['_actortype'] + tile, 'B', 0)
        put(sym['_multimode'], 'i', 1)
        put(sym['_coop'], 'i', 0)
        put(sym['_player_skill'], 'i', 3)
        put(sym['_monsters_off'], 'i', 0)
        put(sym['_recstat'], 'i', 1)
        put(sym['_tempwallptr'], 'i', 37)
        put(sym['_msx'] + 148, '12x')
        put(sym['_msy'] + 148, '12x')
        put(sym['_headspritestat'], 'h', -1)

    def load(limit=50000):
        require(call('spawn', -1, slot, instruction_limit=limit) == slot, 'Map slot return')

    def child(tile):
        put(parent, 'iii', 123, -900, 24)
        put(parent + 14, 'h', 9)
        put(parent + 17, 'B', 4)
        put(parent + 24, 'h', 7)
        put(parent + 28, 'h', 888)
        put(hit(9) + 19, 'ii', 10001, -6500)

        def add(room_id, kind):
            put(s, '44x')
            put(s + 24, 'hh', room_id, kind)

        expect('insertsprite', 7, 0, result=slot, effect=add)

    def born(tile):
        require(call('spawn', 9, tile) == slot and val(h + 1) == 9 and
                get(h + 19, 'ii') == (10001, -6500) and get(h + 35, 'iii') == (123, -900, 24),
                'Child allocation, owner or inherited hit state')

    # Tiles omitted from the inherited dispatch take the default path.
    for tile in (13, 569, 571, 825, 827, 829, 3743, 3745, 3746, 3748, 6000):
        reset(tile)
        load()
        require(get(s + 20, 'BB') == (22, 33) and val(s + 30) == slot and
                val(h + 1) == tile and val(h + 7) == slot and val(h + 13) == -1 and
                get(h + 19, '7i') == (12000, -8000, 0, 0, 55, -49, 3000) and
                get(h + 47, '6i') == (0,) * 6, 'Default map state')

    # Real wallswitchcheck and EGS are linked with spawn. The palette gate
    # must not hide either access switch. A tagged nonswitch uses status 12.
    for tile, players, coop, hidden in ((132, 1, 0, True), (132, 2, 1, True),
                                       (132, 2, 0, False), (130, 1, 0, False),
                                       (170, 2, 1, False)):
        reset(tile, 3, palette=4)
        put(s + 12, 'H', 16)
        put(sym['_multimode'], 'i', players)
        put(sym['_coop'], 'i', coop)
        load()
        require(val(s + 12) == (0 if hidden else 273) and
                val(s + 17, 'B') == (4 if hidden or tile != 132 else 0) and
                get(s + 38, 'hh') == ((0, 0) if hidden else (3, 9)), 'Palette switch')
    reset(6000)
    put(s + 12, 'H', 32)
    put(sym['_impact_damage'], 'i', 187)
    status(12)
    load()
    require(val(s + 42) == 187 and val(s + 12) == 289, 'Tagged breakable')
    reset(132)
    put(s + 12, 'H', 16)
    put(s + 16, 'b', 127)
    load()
    require(val(s + 12) == 16, 'Hidden wall sprite entered switch path')

    for child_path, enabled, tag, flags in ((False, True, 3, 3), (True, True, 0, 3),
                                             (False, True, 4, 1), (False, False, 3, 1),
                                             (True, True, 0, 0)):
        reset(6000, tag, link=0)
        put(script, '4i', 75, -1400, 1320, 39)
        put(sym['_actorscrptr'] + 24000, 'I', script)
        put(sym['_actortype'] + 6000, 'B', flags)
        put(sym['_monsters_off'], 'i', int(not enabled))
        if child_path:
            child(6000)
        if not enabled or tag > 3:
            status(5)
        elif flags:
            expect('makeitfall', slot)
            status(1 if child_path else 2)
        else:
            status(1)
        if child_path:
            born(6000)
        else:
            load()
        require(val(s + 42) == 75 and val(s + 40) == 39 and temp(2) == 1320 and temp(5) == -1400,
                'Actor script slots')
        if not enabled or tag > 3:
            require(get(s + 20, 'BB') == (0, 0), 'Skill or monster gate')
        elif flags:
            require(val(h + 13) == 7 and val(s + 18, 'B') == 80 and
                    val(local + 1011, 'B') == 1, 'Stay-put actor')
            if child_path:
                require(val(h + 11) == 4 and val(s + 17, 'B') == 4 and val(s + 28) == 888,
                        'Respawn palette and angle')
        else:
            require(val(s + 30) == slot and val(s + 18, 'B') == 40, 'Scripted prop')

    for tile in (570, 572, 826, 828):
        for spawned in (False, True):
            reset(tile, 3)
            if spawned:
                child(tile)
            expect('makeitfall', slot)
            if spawned:
                expect('check_fta_sounds', slot)
            status(1 if spawned else 2)
            if spawned:
                born(tile)
            else:
                load()
            require(get(s + 20, 'BB') == (40, 40) and val(s + 18, 'B') == 80 and
                    val(s + 12) == 257 and val(local + 1011, 'B') == 1, 'EPB actor cases')

    for tile in (3744, 3747):
        for spawned in (False, True):
            reset(tile, 3)
            if spawned:
                child(tile)
                expect('ssp', slot, 0x10001)
                expect('krand', result=5)
                status(1)
                born(tile)
                require(val(s + 8, 'i') == 24 - 8192 and val(s + 36) == -1024 and val(s + 12) == 4,
                        'Child pickup motion')
            else:
                status(2)
                expect('makeitfall', slot)
                load()
            require(get(s + 20, 'BB') == (32, 32) and val(s + 16, 'b') == -17, 'EPB pickup')

    for players, coop, tag, result in ((1, 0, 0, 5), (2, 1, 1, 10), (2, 2, 0, 10), (2, 0, 1, 5)):
        reset(532, tag)
        put(sym['_multimode'], 'i', players)
        put(sym['_coop'], 'i', coop)
        status(result)
        load()
        require(get(s + 20, 'BB') == (0, 0), 'Player start dimensions')

    for status_before, palette, z in ((1, 1, -328), (1, 0, -1608), (10, 0, 4024), (0, 1, 4024)):
        reset(660)
        put(sprite(-1) + 26, 'h', status_before)
        put(sprite(-1) + 17, 'B', palette)
        put(local + 532, 'ii', 25, 19)
        if status_before == 1:
            expect('getangle', -30, 68, result=602)
            expect('krand', result=73)
            expect('ssp', slot, 0x10001)
        else:
            expect('krand', result=203)
        status(6)
        load()
        require(val(s + 8, 'i') == z and get(s + 20, 'BB') == (24, 24), 'Water drip plane')
        if status_before == 1:
            require(val(s + 28) == 602 and val(s + 32) == 39, 'Preceding sprite flags')
        else:
            require(temp(1) == z and temp(2) == 75, 'Drip delay')

    reset(1222)
    put(sym['_headspritestat'], 'h', 3)
    put(sym['_nextspritestat'] + 6, 'hh', 4, -1)
    for index, tag in ((3, 8), (4, 9)):
        put(sprite(index), 'ii', 416, 277)
        put(sprite(index) + 14, 'h', 1221)
        put(sprite(index) + 24, 'h', 5)
        put(sprite(index) + 40, 'h', tag)
    expect('setsprite', 4, 55, -49, 4288)
    status(6)
    load()
    require(get(sym['_msx'] + 148, 'iii') == (55, 416, 4288) and
            get(sym['_msy'] + 148, 'iii') == (-49, 277, 4) and
            val(sym['_tempwallptr'], 'i') == 40 and temp(5) == 37 and temp(2) == 5 and
            val(s + 14) == 1224 and get(sprite(4) + 20, 'BB') == (48, 128), 'Crane and pole')

    # Exercise all 37 entries in the sector-effector table, both sides of
    # the unsigned bound and each of the stacked-sector status tags.
    moving = (0, 2, 5, 6, 11, 14, 15, 16, 26, 30)
    for tag in (-1, *range(47)):
        reset(1, tag)
        put(sprite(10), '44x')
        if tag in (0, 7):
            put(sprite(10) + 14, 'h', 1)
            put(sprite(10) + 38, 'hh', 1 if tag == 0 else 23, 9)
            put(sprite(10), 'ii', -80, 99)
        if tag == 17:
            put(sector(5) + 4, 'i', 7700)
            put(sector(6) + 8, 'i', -5700)
            expect('nextsectorneighborz', 7, 12000, -1, -1, result=5)
            expect('nextsectorneighborz', 7, -8000, 1, 1, result=6)
            expect('setinterpolation', room + 8)
            expect('setinterpolation', room + 4)
        elif tag == 20:
            for _ in range(2):
                expect('FindDistance2D', 38, -28, result=31)
                expect('FindDistance2D', -14, -129, result=31)
        elif tag in (25, 31, 32):
            expect('setinterpolation', room + (8 if tag == 31 else 4))
        elif tag in (6, 14):
            expect('callsound', 7, slot, result=-1 if tag == 6 else 208)
        if tag in (0, 1, 5, 6, 11, 14, 15, 16, 26, 30):
            expect('setsectinterpolate', slot)
        if tag in (7, 23):
            status(9)
        elif tag in (40, 41, 43, 44, 45):
            status(15)
        else:
            status(3)
        load()
        require(val(s + 34) == (-26 if tag == 24 else -13), 'Effector speed')
        require(get(s + 20, 'BB') == ((64, 64) if tag == 27 else (0, 0)), 'Effector dimensions')
        require(val(s + 12, 'H') == (0 if tag in (7, 23, 27) else 32768), 'Effector flags')
        if tag in moving:
            expected_x = (97, 149) if tag == 0 else (-38, 14)
            expected_y = (-120, -19) if tag == 0 else (28, 129)
            require(temp(2) == 37 and val(sym['_tempwallptr'], 'i') == 39 and
                    get(sym['_msx'] + 148, 'ii') == expected_x and
                    get(sym['_msy'] + 148, 'ii') == expected_y, 'Relative moving-wall offsets')
        if tag == 0:
            require(get(s, 'ii') == (-80, 99) and val(s + 30) == 10, 'Pivot alignment')
        elif tag == 1:
            require(val(s + 30) == -1 and temp(1) == 1, 'Pivot initialization')
        elif tag == 2:
            require(temp(6) == -42 and val(room + 26) == 0, 'Flattened floor slope')
        elif tag == 3:
            require(val(s + 30) == 0x306 and temp(4) == 15 and val(room + 20, 'b') == -4 and
                    val(room + 28, 'b') == -4 and val(wall(31) + 20, 'b') == -4, 'Wall shade')
        elif tag == 4:
            require(val(s + 30) == 0x306 and (temp(3), temp(4)) == (15, 23), 'Maximum shade')
        elif tag in (5, 6, 14, 30):
            require(val(room + 36) == slot and val(s + 42) == 0 and val(s + 30) == -1
                    and temp(1) == 5 and temp(4) == (0 if tag == 30 else 9), 'Subway neighbor')
            if tag in (6, 14):
                require(val(h + 27, 'i') == (75 if tag == 6 else 208), 'Subway sound fallback')
        elif tag in (7, 23):
            require(val(s + 30) == (10 if tag == 7 else slot) and temp(5) == 0, 'Transport pair')
        elif tag in (8, 9):
            require(get(h + 47, '4i') == (15, -13, 23, 1), 'Light shades')
        elif tag == 11:
            require(temp(4) == -2, 'Swing direction')
        elif tag == 12:
            require((temp(2), temp(3)) == (15, -13), 'Previous shades')
        elif tag == 13:
            require((temp(1), temp(2)) == (-8000, 12000) and val(s + 30) == 0 and
                    get(room + 4, 'ii') == (-8000, 3000), 'Closer floor')
        elif tag == 16:
            require(temp(4) == -8000, 'Moving ceiling')
        elif tag == 17:
            require(get(h + 55, '3i') == (12000, 7700, -5700), 'Elevator stops')
        elif tag == 18:
            require(temp(2) == -8000 and val(room + 4, 'i') == -8000 and val(s + 40) == 36,
                    'Ceiling motion with palette zero')
        elif tag == 19:
            require(val(s + 30) == -1, 'Owner reset')
        elif tag == 20:
            require((temp(2), temp(3)) == (31, 32), 'Two nearest distinct walls on a tie')
        elif tag == 25:
            require((temp(4), temp(5)) == (-8000, 1) and val(room + 4, 'i') == 3000, 'Piston')
        elif tag == 26:
            require((temp(4), temp(5)) == (55, -49) and val(s + 36) == 256 and
                    val(s + 16, 'b') == 0, 'Moving platform')
        elif tag == 28:
            require(temp(6) == 65, 'Effector timer')
        elif tag in (31, 32):
            require(temp(2) == (12000 if tag == 31 else -8000) and
                    temp(3) == (9 if tag == 32 else 0) and val(wall(32) + 28) == 9999 and
                    val(room + (8 if tag == 31 else 4), 'i') == 3000, 'Floor or ceiling target')
        elif tag == 35:
            require(val(room + 4, 'i') == 3000, 'Ceiling height')

    for distance in (1024, 1025):
        reset(1, 9, z=-8000 + distance)
        put(room + 34, 'H', 6)
        expect('labs', -distance, result=distance)
        status(3)
        load()
        require(val(room + 34, 'H') == (6 if distance == 1024 else 32774), 'Light cutoff')
    for z, owner, sky in ((1999, 1, 0), (2000, 0, 1)):
        reset(1, 13, z=z)
        put(room + 12, 'H', 1)
        put(sector(5) + 16, 'h2xb', 219, -17)
        status(3)
        load()
        require(val(s + 30) == owner and val(room + 12) == sky and temp(4) == 1 - sky and
                get(room + 16, 'h2xb') == (219, -17), 'Parallax transfer and height tie')
    for angle in (512, 1536):
        reset(1, 18, angle=angle, palette=3, link=-20000)
        status(3)
        load()
        require(val(room + (4 if angle == 512 else 8), 'i') == 3000 and
                val(s + 40) == -14464, 'Colored plane and wrapped speed')
    for tag in (6, 14, 30):
        reset(1, tag)
        put(sym['_numplayers'], 'h', 2)
        if tag != 30:
            expect('callsound', 7, slot, result=55)
        status(3)
        load()
    reset(1, 15)
    put(sym['_tempwallptr'], 'i', 2045)
    expect('setsectinterpolate', slot)
    status(3)
    load()
    require(val(sym['_tempwallptr'], 'i') == 2047 and
            get(sym['_msx'] + 4 * 2045, 'ii') == (-38, 14), 'Last successful moving wall')

    # Each failure must format the right coordinates before gameexit.
    # Stop at the exit callback. The following code assumes it cannot return.
    class MapError(Exception):
        pass

    def stop(_):
        raise MapError

    for tag, label, x, y in ((0, 'lonely_effector', 55, -49), (5, 'missing_subway', 55, -49),
                              (15, 'moving_overflow', 69, 80)):
        reset(1, tag)
        put(sprite(10), '44x')
        put(wall(32) + 12, 'h', -1)
        if tag == 15:
            put(sym['_tempwallptr'], 'i', 2046)
        expect('sprintf', sym['_tempbuf'], sym['_' + label], x, y)
        expect('gameexit', sym['_tempbuf'], effect=stop)
        try:
            load(200000)
        except MapError:
            if tag == 15:
                require(val(sym['_tempwallptr'], 'i') == 2048 and
                        val(sym['_msx'] + 4 * 2047, 'i') == 14, 'Write before wall limit')
        else:
            raise ValueError('Missing map exit for ' + label)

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
        names = {'spawn', 'createu' if target == 'update' else 'create'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous spawn units')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'map and child sprite calls and three map exits passed')


if __name__ == '__main__':
    main()
