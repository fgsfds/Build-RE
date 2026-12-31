"""Check EPB doors, elevators and tagged controllers with synthetic map records."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'play_sprite_sound': 2, 'stop_last_voice': 1, 'nextsectorneighborz': 4, 'spawn': 2}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)
    require(sym['badguypic_'] == sym['picture_actor_'], 'Picture classifier entry')

    def sector(i):
        return sym['_sector'] + 40 * i

    def wall(i):
        return sym['_wall'] + 32 * i

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def temp(i):
        return sym['_hittype'] + 71 * i + 47

    def link(group, slot, *items):
        put(sym['_headsprite' + group] + 2 * slot, 'h', items[0] if items else -1)
        for i, after in zip(items, [*items[1:], -1]):
            put(sym['_nextsprite' + group] + 2 * i, 'h', after)

    def actor(i, tile, tag, group=0, room=7, status=3):
        put(sprite(i), '44x')
        put(sprite(i) + 14, 'h', tile)
        put(sprite(i) + 24, 'hh', room, status)
        put(sprite(i) + 38, 'hh', tag, group)
        put(temp(i), '24x')

    def val(addr, fmt='i'):
        return get(addr, fmt)[0]

    def mark(room, *members):
        # Equal nonzero sound IDs make every call observable, including
        # the alternate sound of a previously activated marker.
        actor(100 + room, 5, 70, 70, room, 0)
        link('sect', room, *members, 100 + room)

    def sound(*items):
        for i in items:
            expect('play_sprite_sound', 70, i)

    def setup(kind, *, top=-120, bottom=400, speed=16, group=15):
        put(sector(7) + 4, 'ii', top, bottom)
        put(sector(7) + 34, 'Hhh', kind, group, speed)
        for key in ('_animatecnt', '_numinterpolations'):
            put(sym[key], 'i', 0)
        link('stat', 3)
        mark(7)

    def results(*goals):
        require(val(sym['_animatecnt']) == val(sym['_numinterpolations']) == len(goals),
                'Animation and interpolation counts')
        for i, (ptr, dest, speed) in enumerate(goals):
            require(val(sym['_animatesect'] + i * 2, 'h') == 7 and
                    val(sym['_animateptr'] + i * 4) == ptr == val(sym['_curipos'] + i * 4) and
                    val(sym['_animategoal'] + i * 4) == dest and
                    val(sym['_animatevel'] + i * 4) == speed and
                    val(sym['_oldipos'] + i * 4) == val(ptr), f'Animation slot {i}')

    def operate():
        call('operatesectors', 7, 3)
        return val(sector(7) + 34, 'H')

    def neighbor(z, side, direction, returns):
        expect('nextsectorneighborz', 7, z, side, direction, result=returns)

    ceiling, floor = sector(7) + 4, sector(7) + 8
    put(sector(8) + 4, 'ii', -2000, 700)
    for kind in (0, 8, 10, 11, 12, 13, 14, 24, 32, 0x3fff, 0xc118):
        setup(kind)
        require(operate() == kind, 'Unrecognized door type')
        results()

    # Single-floor lifts try the greater Z first. Paired lifts search
    # in reverse order and keep the original ceiling-to-floor distance.
    for kind in range(16, 20):
        first = 1 if kind < 18 else -1
        for attempts in (1, 2, 0):
            setup(kind | 0x4000, speed=23)
            neighbor(400, 1, first, 8 if attempts == 1 else -1)
            if attempts != 1:
                neighbor(400, 1, -first, 8 if attempts else -1)
            if attempts:
                sound(3)
            require(operate() == kind | 0x4000, 'Lift flags')
            expected = [(floor, 700, 23)]
            if kind >= 18:
                expected.append((ceiling, 180, 23))
            results(*(expected if attempts else []))
            if attempts:
                operate()
                results(*expected)

    # Ceiling doors retry with their open flag set when there is no
    # higher sector. A type 9 effector supplies the closing height.
    for kind, other, effector, z in [(20, 8, False, -2000), (20, -1, False, 400),
                                      (0x8014, None, False, 400), (20, -1, True, 275)]:
        setup(kind)
        if effector:
            actor(12, 1, 9, status=4)
            actor(13, 1, 9)
            put(sprite(13) + 8, 'i', z)
            mark(7, 12, 13)
        if other is not None:
            neighbor(-120, -1, -1, other)
        sound(3)
        require(operate() == (0x8014 if other == 8 else 20), 'Ceiling retry')
        results((ceiling, z, -16 if z < -120 else 16))

    # Floor doors look up animategoal[sector] but overwrite animategoal[slot].
    # Use different indices, different goals and an unchanged velocity.
    setup(21, top=400)
    neighbor(400, 1, 1, 8)
    sound(3)
    require(operate() == 0x8015, 'Floor opens')
    results((floor, 700, 16))
    put(sym['_animategoal'] + 7 * 4, 'i', 777)
    require(operate() == 0x8015, 'Retarget in place')
    results((floor, 400, 16))
    put(sym['_animategoal'], 'i', 111)
    put(sym['_animategoal'] + 7 * 4, 'i', 400)
    neighbor(400, 1, 1, 8)
    operate()
    results((floor, 700, 16))
    setup(21)
    sound(3)
    operate()
    results((floor, -120, -16))
    setup(21)
    put(sym['_animatecnt'], 'i', 63)
    put(sym['_animateptr'], '252x')
    require(operate() == 0x8015 and val(sym['_numinterpolations']) == 0, 'Full queue is silent')

    setup(22)
    neighbor(400, 1, 1, 8)
    neighbor(-120, -1, -1, 8)
    sound(3)
    require(operate() == 0x8016, 'Split opening')
    results((floor, 700, 16), (ceiling, -2000, -16))
    setup(0xc016, top=-501)
    sound(3)
    require(operate() == 0x4016, 'Close without clearing the lock')
    results((floor, -51, -16), (ceiling, -51, 16))

    # Two coincident panel vertices open away from the centroid. The
    # opposite panel moves in the other direction. When already apart,
    # the axes and the two neighbor offsets define the closing goals.
    for kind in (9, 26):
        for axis in (0, 4):
            for gap in (0, 30):
                setup(kind | 0x4000, speed=64)
                put(sector(7), 'hh', 40, 8)
                points = [(gap, 0), (10, 5), (35, 9), (-10, 5),
                          (-gap, 0), (-10, -5), (-35, -9), (10, -5)]
                for i, (x, y) in enumerate(points):
                    put(wall(40 + i), 'iih', *((y, x) if axis else (x, y)), 40 + (i + 1) % 8)
                goals = []
                if kind == 26:
                    neighbor(400, 1, 1, 8)
                    neighbor(-120, -1, -1, 8)
                    goals.extend([(floor, 700, 64), (ceiling, -2000, -64)])
                sound(3, 3)
                flags = 0xc000 if kind == 26 else 0x4000
                require(operate() == flags | kind and val(sym['_haltsoundhack'], 'B') == 0,
                        'Panel type and one-use sound suppression')
                for start, sign in [(0, 1), (4, -1)]:
                    for delta in (0, -1, 1):
                        ptr = wall(40 + (start + delta) % 8) + axis
                        goal = (0 if delta == 0 else -20 * sign) if gap else val(ptr) + 25 * sign
                        goals.append((ptr, goal, -4 if goal < val(ptr) else 4))
                results(*goals)
                if kind == 26:
                    require(operate() == flags | kind, 'Active split door')
                    results(*goals)

    # On a warp elevator a player already inside can activate the same
    # group twice. Each successful attempt triggers a sound at the origin.
    for tile, room, z, dest, drift, direction, plays in [
            (0, 7, 0, 16, 0, 0, 0), (532, 7, 0, 15, 0, 0, 0),
            (532, 7, 0, 14, 0, 1, 1), (532, 7, 0, 16, 0, -1, 2),
            (532, 7, 0, 16, 5, 1, 2), (532, 8, 399, 16, 0, -1, 1),
            (532, 8, 400, 14, 0, 1, 1)]:
        setup(15)
        actor(3, tile, 0, room=room, status=10)
        actor(12, 1, 17, 11)
        actor(13, 1, 17, 11, 8)
        actor(14, 1, 17, 12, 8)
        put(sprite(12) + 8, 'i', z)
        put(sector(8) + 36, 'h', dest)
        put(temp(12) + 8, 'i', 400 + drift)
        link('stat', 3, 14, 12, 13)
        link('sect', 7, 3, 12)
        for _ in range(plays):
            expect('play_sprite_sound', 71, 12)
        operate()
        require(get(temp(12), 'ii') == get(temp(13), 'ii') == (direction, direction)
                and get(temp(14), 'ii') == (0, 0), 'Warp direction and group')

    # Only idle swing effectors with the same direction and group move.
    setup(23)
    for i, room, group, kind in [(12, 7, 11, 23), (13, 8, 11, 0x4017), (14, 9, 11, 0x8017),
                                  (15, 10, 12, 23), (16, 11, 11, 23)]:
        actor(i, 1, 11, group, room)
        put(sector(room) + 34, 'H', kind)
        put(temp(i) + 12, 'ii', i, int(i == 16))
    link('stat', 3, 14, 13, 12, 15, 16)
    sound(13)
    require(operate() == 0x8017 and val(sector(8) + 34, 'H') == 0xc017, 'Swing flags')
    for i in range(12, 17):
        require(get(temp(i) + 12, 'ii') == (-i if i <= 13 else i, int(i in (12, 13, 16))),
                'Swing effector')

    setup(25)
    require(operate() == 25, 'No sliding effector')
    actor(12, 1, 15, 11)
    actor(13, 1, 15, 11, 8)
    actor(14, 1, 15, 12, 9)
    put(sprite(12) + 28, 'h', 32000)
    put(temp(13) + 16, 'i', 1)
    put(sector(8) + 34, 'H', 0x8019)
    mark(8)
    link('stat', 3, 14, 13, 12)
    sound(13, 13, 12)
    require(operate() == 0x8019 and val(sector(8) + 34, 'H') == 25, 'Sliding toggles')
    require([val(temp(i) + 16) for i in (12, 13, 14)] == [1, 2, 0] and
            [val(sprite(i) + 28, 'h') for i in (12, 13, 14)] == [-32512, 1024, 0],
            'Motion states and wrapped angles')

    setup(27)
    actor(12, 1, 20, room=8)
    actor(13, 1, 0x114)
    link('stat', 3, 12, 13)
    for flag, state in [(0x8000, 1), (0, 2)]:
        sound(3)
        require(operate() == flag | 27 and val(temp(13)) == state and not val(temp(12)),
                'Local bridge in both directions')

    setup(28)
    for i, tag, group in [(12, 21, 33), (13, 0x115, 33), (14, 21, 34), (15, 21, 33)]:
        actor(i, 1, tag, group, room=7 if i == 12 else 8)
    put(temp(15), 'i', 7)
    link('stat', 3, 14, 13, 12, 15)
    mark(7, 12)
    sound(3)
    operate()
    require([val(temp(i)) for i in range(12, 16)] == [1, 1, 0, 7], 'Linked idle group')

    for flags, side, z, vel in [(0, -1, -2000, -16), (0x8000, 1, 700, 16)]:
        setup(29 | flags)
        actor(12, 1, 22, 15, room=9)
        actor(13, 1, 22, 16, room=10)
        link('stat', 3, 13, 12)
        put(sector(9) + 38, 'h', 91)
        neighbor(-120, side, side, 8)
        sound(3)
        require(operate() == (29 | flags) ^ 0x8000 and val(sector(9) + 38, 'h') == -91 and
                get(temp(12), 'ii') == (7, 1) and get(temp(13), 'ii') == (0, 0), 'Linked ceiling')
        results((ceiling, z, vel))

    for angle, initial, final in [(0, 1, 3), (256, 3, 1), (255, 7, 1)]:
        setup(30)
        put(temp(15) - 36, 'h', angle)
        put(sprite(15) + 42, 'h', initial)
        if angle in (0, 256):
            sound(3)
        operate()
        require(val(sprite(15) + 42, 'h') == final, 'Rotation endpoint')
    for initial in (0, 6):
        setup(31)
        put(temp(15) + 16, 'i', initial)
        sound(3)
        operate()
        require(val(temp(15) + 16) == (initial or 1), 'One-shot effector')

    # A spawn can rewrite the chain. Both the built-in enemy list and
    # the runtime flag fallback are real code in the linked picclass unit.
    link('stat', 11)
    call('operaterespawns', 77)
    for disabled in (1, 0):
        put(sym['_monsters_off'], 'i', disabled)
        put(sym['_actor_flags'] + 67, 'B', 1)
        for i, tile, tag, group in [(20, 9, 77, 66), (21, 9, 77, 0x23a),
                                     (22, 9, 78, 68), (23, 9, 77, 67), (24, 8, 77, 69)]:
            actor(i, tile, tag, group, status=11)
            put(sprite(i + 10) + 8, 'i', 10100 + i)
        link('stat', 11, 20, 21, 22, 23, 24)

        def detach(index, tile):
            put(sym['_nextspritestat'] + 2 * index, 'h', -1)

        eligible = (20,) if disabled else (20, 21, 23)
        for i in eligible:
            expect('spawn', i, 1630, result=i + 10, effect=detach)
        call('operaterespawns', 77)
        for i in range(20, 25):
            require(val(sprite(i) + 42, 'h') == (54 if i in eligible else 0) and
                    val(sprite(i + 10) + 8) == 10100 + i - (8192 if i in eligible else 0),
                    'Respawn selection and height')

    # A lock toggles independently of the cycler. The real FTA object
    # displays different quotes for locking and unlocking.
    setup(31)
    link('stat', 11)
    actor(20, 4, 77, status=8)
    actor(21, 4, 78, status=8)
    link('stat', 8, 21, 20)
    put(sym['_numcyclers'], 'h', 2)
    cyclers = sym['_cyclers']
    put(cyclers, '12h', 7, 3, 4, -17, 77, 1, 8, 4, 5, 64, 78, 1)
    put(sector(7), 'hh', 40, 3)
    for i in range(39, 44):
        put(wall(i) + 20, 'b', 24)
    put(sym['_fta_on'], 'i', 1)
    quote = sym['_ps'] + 2 * 1014 + 812
    for p, lock, q in [(2, 0x4000, 4), (2, 0, 8), (-1, 0x4000, 8)]:
        call('operateactivators', 77, p)
        require(val(sector(7) + 34, 'H') == 31 | lock and get(quote, 'hh') == (100, q),
                'Lock state and quote')
        require(val(cyclers + 10, 'h') == int(not lock) and val(cyclers + 22, 'h') == 1 and
                val(sector(7) + 20, 'b') == val(sector(7) + 28, 'b') == -17 and
                [val(wall(i) + 20, 'b') for i in range(39, 44)] == [24, -17, -17, -17, 24],
                'Cycler shade boundaries')
    put(sym['_numcyclers'], 'h', 0)

    # A hitag of 1 requires a closed sector. A hitag of 2 requires
    # an open one. Rejected entries still advance the status chain.
    for condition, height, active in [(1, 0, True), (1, 4, False), (2, 0, False), (2, 4, True)]:
        setup(31, top=0, bottom=height)
        actor(20, 2, 77, condition, status=8)
        actor(21, 4, 77, room=8, status=8)
        put(sector(8) + 34, 'H', 16)
        put(temp(15) + 16, 'i', 0)
        link('stat', 8, 20, 21)
        if active:
            sound(20)
        call('operateactivators', 77, -1)
        require(val(temp(15) + 16) == active and val(sector(8) + 34, 'H') == 0x4010,
                'Conditional trigger and traversal')

    # Low sector types toggle selected effectors. The final respawn
    # call runs only after all the triggered sound callbacks.
    setup(2)
    actor(20, 2, 77, status=8)
    actor(21, 9, 77, 66, status=11)
    link('stat', 8, 20)
    link('stat', 11, 21)
    for i, tag in enumerate((18, 31, 32, 36, 17, 31), 40):
        actor(i, 1, tag, status=3 if i != 45 else 4)
        put(temp(i), 'i', i - 40)
    mark(7, *range(40, 46))
    sound(40, 41, 42, 43)
    expect('spawn', 21, 1630, result=32)
    call('operateactivators', 77, -1)
    require([val(temp(i)) for i in range(40, 46)] == [1, 0, -1, -2, 4, 5] and
            val(sprite(21) + 42, 'h') == 54, 'Effector toggles and respawn')

    # Only the first responding type 22 receives the extra callsound.
    setup(0x8016)
    actor(20, 2, 77, status=8)
    actor(21, 2, 77, room=8, status=8)
    put(sector(8) + 34, 'H', 0x8016)
    mark(8)
    link('stat', 8, 20, 21)
    link('stat', 11)
    sound(20, 20, 21)
    call('operateactivators', 77, -1)
    require(val(sector(7) + 34, 'H') == val(sector(8) + 34, 'H') == 22 and
            val(sym['_animatecnt']) == 4, 'Two split doors')

    for i, tile, tag, state in [(20, 8, 77, 0), (21, 8, 77, 9), (22, 8, 78, 0), (23, 7, 77, 0)]:
        actor(i, tile, tag, status=6)
        put(sprite(i) + 34, 'h', state)
    link('stat', 6, 23, 22, 21, 20)
    call('operatemasterswitches', 77)
    require([val(sprite(i) + 34, 'h') for i in range(20, 24)] == [1, 9, 0, 0], 'Master latch')

    # The extra entry at index numanimwalls participates. The next
    # record is a canary. Only type 30 can clear the wall tag on shutdown.
    for owner, tile, tag, clear in [(-1, 1, 30, False), (3, 1, 30, True),
                                     (3, 1, 29, False), (3, 2, 30, False)]:
        actor(3, tile, tag)
        put(sym['_numanimwalls'], 'h', 5)
        for i, picture in enumerate((663, 664, 665, 230, 666, 663, 230)):
            put(sym['_animwall'] + 6 * i, 'hi', 40 + i, 19)
            put(wall(40 + i) + 14, 'hhh', 0 if i == 2 else 16, 0, picture)
            put(wall(40 + i) + 26, 'h', 78 if i == 3 else 77)
        for requested, states in [(77, [0, 0, 85, 16, 16, 0, 16]),
                                  (-1, [85, 85, 0, 0, 16, 85, 16])]:
            call('operateforcefields', owner, requested)
            require([val(wall(40 + i) + 14, 'h') for i in range(7)] == states, 'Forcefield flags')
            for i in range(7):
                toggled = i in (0, 1, 2, 5) or i == 3 and requested == -1
                removed = clear and toggled and (i != 2 or requested == -1)
                expected = 0 if removed else 78 if i == 3 else 77
                require(val(sym['_animwall'] + 6 * i + 2) == (0 if toggled else 19) and
                        val(wall(40 + i) + 26, 'h') == expected, 'Forcefield timer and tag')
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
        names = ({'sectoru', 'picclass', 'quotes', 'combatu'} if target == 'update' else
                 {'sector', 'picclass', 'quotes', 'combat'})
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous operator unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'operator calls passed')


if __name__ == '__main__':
    main()
