"""Check isolated EPB sprite hits and warp elevators on synthetic records."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'play_sprite_sound': 2, 'sound': 1, 'lotsofglass': 3, 'lotsofcolourglass': 3,
             'lotsofmoney': 2, 'krand': 0, 'shoot': 2, 'guts': 4, 'EGS': 13, 'spawn': 2,
             'deletesprite': 1, 'changespritesect': 2, 'changespritestat': 2, 'setpal': 1,
             'updatesector': 3, 'pushmove': 8, 'getangle': 2}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)
    update = target == 'update'
    require(sym['badguy_'] == sym['sprite_actor_'], 'Real actor classifier')

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def hit(i):
        return sym['_hittype'] + 71 * i

    def sector(i):
        return sym['_sector'] + 40 * i

    def player(i):
        return sym['_ps'] + 1014 * i

    def val(addr, fmt='h'):
        return get(addr, fmt)[0]

    def link(status, *items):
        put(sym['_headspritestat'] + 2 * status, 'h', items[0] if items else -1)
        for i, after in zip(items, [*items[1:], -1]):
            put(sym['_nextspritestat'] + i * 2, 'h', after)

    victim, source, owner, debris = map(sprite, (5, 6, 8, 9))
    record = hit(5) + 1
    old_hit = (-11, -12, -13, -14)
    put(sym['_myconnectindex'], 'h', 3)
    put(sector(7) + 8, 'i', 40000)

    def prepare(tile, projectile=2595, *, status=1, flags=257, size=36, parent=8, damage=11):
        put(victim, '220x')
        put(victim, 'iiiHh', 131, -109, 30000, flags, tile)
        put(victim + 20, 'BB', size, 47)
        put(victim + 24, 'hhhhhhh', 7, status, 301, 8, -91, 2, -91)
        put(source, 'iii', -212, 90, -200)
        put(source + 14, 'h', projectile)
        put(source + 28, 'hh', 1307, parent)
        put(source + 42, 'h', damage)
        put(owner + 14, 'h', 127)
        put(owner + 34, 'h', 4)
        put(hit(5), '71x')
        put(record, 'hhhh', *old_hit)
        put(sym['_actor_flags'] + tile, 'B', 0)
        put(sym['_player_skill'], 'i', 2)
        put(player(2) + 798, 'h', -1)

    def impact(index=5):
        call('checkhitsprite', index, 6)

    def sound(sound_id):
        expect('play_sprite_sound', sound_id, 5)

    def randoms(*values):
        for value in values:
            expect('krand', result=value)

    for tile in range(971, 976):
        prepare(tile)
        expect('spawn', 5, 2329)
        expect('deletesprite', 5)
        impact(0xc005)
        require(get(record, 'hhhh') == old_hit, 'Masked target skips damage')

    for ball in (901, 902):
        for other in (901, 902):
            for count in (1, 2):
                prepare(ball, other)
                put(sym['_sample_state'] + 8 * 13 + 9, 'i', count)
                expect('getangle', 343, -199, result=212)
                if count < 2:
                    sound(8)
                impact()
                require(val(victim + 28) == -300 and get(source + 28, 'h2xh') == (-319, -69),
                        'Signed pool collision')
        for roll in (4, 5):
            prepare(ball)
            randoms(roll)
            if roll == 4:
                expect('lotsofglass', 5, -1, 3)
                expect('deletesprite', 5)
            impact()
            require(get(victim + 28, 'h2xh') == ((301, -91) if roll == 4 else (1307, 164)),
                    'Pool direction or break')

    for tile in (908, 910, 990, 978, 951):
        for incoming in (1670, 2605, 1625, 981, 26, 2595):
            prepare(tile, incoming, flags=289)
            burn = incoming != 2595
            if burn:
                expect('spawn', 5, 2270)
            impact()
            impact()
            require(val(hit(5) + 47, 'i') == int(burn) and val(victim + 12) == (32 if burn else 289),
                    'Only the first burning hit spawns fire')

    # Distinct return values check Watcom's right-to-left evaluation of
    # the fragment arguments. Each EGS result has its own palette byte.
    for tile, incoming, pieces in [(911, 2595, 0), (911, 2605, 64), (981, 2595, 5 if update else 0)]:
        prepare(tile, incoming)
        put(sprite(20), '2816x')
        if tile == 981:
            expect('spawn', 5, 921)
        for i in range(pieces):
            randoms(4099 + i, 66, 2051, 17, 12294 + i)
            expect('EGS', 7, 131, -109, 29994 - i, 2409, -8, 48, 48, 3, 66, 20 - i, 5, 5,
                   result=20 + i)
        if tile == 981:
            sound(20)
        impact()
        for i in range(64):
            pal = (2 if tile == 981 else 8) if i < pieces else 0
            require(val(sprite(20 + i) + 17, 'B') == pal, 'Hydrant and cactus fragments')
        if tile == 981:
            require(get(victim + 12, 'hh') == (257, 950), 'Hydrant flags')
        else:
            require(get(victim + 12, 'hh') == ((0, 939) if pieces else (257, 911)), 'Cactus flags')

    for tile in (979, 4465):
        prepare(tile)
        for i in range(6):
            randoms(4099, 66, 2051, 16 + i)
            expect('EGS', 7, 131, -109, 27952, 2400 + i, -8, 48, 48, 3, 66, 20, 5, 5)
        sound(20)
        expect('deletesprite', 5)
        impact()

    for tile in (407, 680, 686, 678, 669, 685, 689, 694, 695, 697, 4444):
        for shadow in ((412, 413) if tile == 407 else (413,)):
            prepare(tile)
            put(sector(7) + 24, 'h', shadow)
            sound(20)
            for i in range(16):
                randoms(2049, 66, 2051, 16 + i, 8197, 262, 263)
                expect('EGS', 7, 10, -231, 27947, 2390 + i, -8, 48, 48, 3, 66, -513, 5, 5)
            if tile != 407:
                expect('deletesprite', 5)
            impact()
            if tile == 407:
                require(get(victim + 12, 'hh') == (0, 411), 'Fan breaks')
                require(val(sector(7) + 24) == (416 if shadow == 412 else shadow), 'Fan shadow')

    put(sym['_actorscrptr'] + 2595 * 4, 'I', 0x501000)
    put(0x501000, 'i', 11)
    for tile in (516, 517, 602, 607):
        for damage in (11, 12):
            prepare(tile, damage=damage)
            if damage != 11:
                for i in range(15):
                    randoms(515, 194, 2051, 16 + i)
                    expect('EGS', 7, 131, -109, 36928 - 512 * i, 2400 + i, -8, 64, 64,
                           3, 130, -259, 5, 5)
                expect('spawn', 5, 1890)
                expect('deletesprite', 5)
            impact()
            require(get(record, 'hhhh') == old_hit, 'Script-defined impact threshold')

    for tile in (*range(954, 958), 1012, 1013, 1014, *range(1157, 1167), 567, 551,
                 768, 769, 774, 779, 792, 716, 765, 869, 753):
        prepare(tile)
        if tile == 1157:
            randoms(6)
            expect('lotsofmoney', victim, 6)
        if tile in (869, 753):
            expect('lotsofcolourglass', 5, -1, 40)
            sound(20)
        if tile == 765:
            expect('lotsofglass', 5, -1, 40)
        sound(19)
        randoms(3000)
        expect('lotsofglass', 5, -1, 8)
        expect('deletesprite', 5)
        impact()
        require(val(victim + 28) == 952, 'Glass angle')

    for tile, broken in ((1358, 1359), (969, 1003), (1359, 1359), (1025, 1025)):
        prepare(tile)
        if tile == 1359:
            for _ in range(48):
                expect('shoot', 5, 2296)
            sound(20)
            sound(69)
        sound(19)
        expect('lotsofglass', 5, -1, 10)
        if tile in (1359, 1025):
            expect('deletesprite', 5)
        impact()
        require(val(victim + 14) == broken and val(victim + 28) == (16285 if tile == 1359 else 301),
                'Glass fallthrough')

    prepare(2590)
    put(hit(8) + 47, 'iii', 1, -3, 29)
    for toggle, count in ((0, 30), (1, 31)):
        expect('spawn', 5, 1890)
        impact()
        require(get(hit(8) + 47, 'iii') == (32, toggle, count) and not val(victim + 20, 'B'),
                'Force sphere toggles its owner')
    prepare(1003)
    sound(19)
    expect('lotsofglass', 5, -1, 5)
    impact()
    impact()
    require(val(victim + 8, 'i') == 34096 and not val(victim + 12), 'Plant breaks only once')

    for tile, broken, noise in ((569, 615, 19), (571, 573, 20)):
        for mask in (0, 1):
            prepare(tile, flags=289)
            randoms(8 + mask)
            expect('spawn', 5, 921)
            sound(noise)
            impact()
            require(get(victim + 12, 'hh') == (32 + mask * 4, broken), 'Plumbing flags')
    for tile in range(563, 567):
        prepare(tile)
        expect('spawn', 5, 921)
        impact()
        require(val(victim + 14) == 567, 'Fountain variant')
    for tile, broken in ((595, 596), (1113, 1114), (342, 341), (343, 341), (4099, 4100)):
        prepare(tile, flags=289)
        sound(18)
        impact()
        require(get(victim + 12, 'hh') == (32, broken), 'Panel or grate')
    for tile, broken in ((619, 617), (616, 633), (618, 700), (996, 997), (994, 1005), (995, 1260)):
        prepare(tile)
        expect('spawn', 5, 1250, result=9)
        impact()
        require(val(victim + 14) == broken and val(debris + 8, 'i') == 31808, 'Pipe steam')
    for tile in (556, 557):
        prepare(tile)
        impact()
        require(get(victim + 12, 'hh') == (0, 559), 'Chair')

    for tile in (1352, 1354, 1355, 4943, 1353):
        for hp in (12, 11, 10):
            prepare(tile)
            put(victim + 38, 'hhh', 82, 171, hp)
            if tile != 1353:
                sound(82)
                expect('spawn', 5, 171)
            if hp <= 11:
                for i, tag in enumerate((2296, 2298, 2297, 2299) * 2):
                    randoms(2058 + i)
                    expect('shoot', 5, tag)
                for tag, count in ((2245, 1), (2250, 2), (2255, 3), (2260, 4), (2265, 1), (2255, 6)):
                    expect('guts', victim, tag, count, 3)
                expect('sound', 69)
                expect('deletesprite', 5)
            impact()
            require(val(victim + 42) == hp - 11 and val(victim + 28) == (17 if hp <= 11 else 301),
                    'Health and death threshold')

    # The real classifier sees both built-in actors and script flags.
    # Test self hits, facing-wall immunity and dormant non-actors first.
    incoming_hit = (2595, 1307, -2, 8)
    for status, flags, tag, parent, ignored in [
            (0, 16, 0, 8, True), (0, 16, 1, 8, False), (0, 0, 0, 8, False),
            (1, 16, 0, 8, False), (1, 0, 0, 5, True), (2, 0, 0, 8, True), (4, 0, 0, 8, True)]:
        prepare(133, status=status, flags=flags, parent=parent)
        put(victim + 38, 'h', tag)
        impact()
        require(get(record, 'hhhh') == (old_hit if ignored else incoming_hit), 'Impact filter')

    for enabled in (0, 1):
        for parent, pal in ((5, 0), (8, 0), (8, 1)):
            prepare(532, 1641, status=10, parent=parent)
            put(sym['_freezerhurtowner'], 'B', enabled)
            put(victim + 17, 'B', pal)
            impact()
            blocked = pal or (parent == 5 and not enabled)
            require(get(record, 'hhhh') == (old_hit if blocked else (1641, 1307, -2, parent)),
                    'Frozen player and owner immunity')

    def move(destination=7, *, wake=False):
        def push(x, y, z, room, *args):
            require(val(room) == 7 and val(victim + 24) == 7, 'Temporary sector')
            put(room, 'h', destination)
            put(z, 'i', 40512)

        expect('pushmove', victim, victim + 4, victim + 8, None, 128, 1024, 1024, 0x10001, effect=push)
        if 0 <= destination < 1024 and destination != 7:
            expect('changespritesect', 5, destination)
        if wake:
            expect('changespritestat', 5, 1, effect=lambda i, s: put(sprite(i) + 26, 'h', s))

    def fragment():
        expect('spawn', 6, 2286, result=9)
        randoms(121)

    for destination in (-1, 0, 7, 1023, 1024):
        for weapon in (7, 10):
            prepare(1680, 2605, status=2)
            put(source + 17, 'B', 6)
            put(owner + 14, 'h', 532)
            put(player(4) + 786, 'h', weapon)
            fragment()
            if weapon == (10 if update else 7):
                for tag in (2297, 2296, 2298, 2299):
                    expect('shoot', 5, tag)
            move(destination, wake=True)
            impact()
            require(get(debris + 8, 'i5xB2xBB') == (1024, 6, 24, 24) and
                    get(debris + 28, 'h2xh') == (-25, 16), 'Colored fragment')
            require(val(victim + 8, 'i') == 40512 and get(victim + 28, 'h2xh') == (283, -88),
                    'RPG angle and doubled knockback')
            require(val(source + 42) == 22 and val(hit(5) + 17) == 1536 and
                    get(record, 'hhhh') == (2605, 1307, 9, 8), 'Wake before recording damage')

    for tile in (1880, 1920, 2360, *range(2370, 2378), 1975, 2630, 4740, 2710, 2760, 1960):
        prepare(tile, flags=16)
        if tile == 1975:
            put(sym['_actor_flags'] + tile, 'B', 1)
        if tile in (2630, 4740, 2710, 2760, 1960):
            fragment()
        movable = tile in (1880, 1920, *range(2370, 2378))
        if movable:
            move()
        impact()
        require(get(record, 'hhhh') == incoming_hit and
                get(victim + 28, 'h2xh') == (301, -44 if movable else -91), 'Actor exclusions')

    for tile, size in ((1680, 23), (1680, 24), (1550, 32), (128, 26)):
        prepare(tile, 1646, status=2, size=size)
        if tile == 128:
            put(sym['_actor_flags'] + tile, 'B', 1)
        else:
            fragment()
        move(wake=True)
        impact()
        ignored = size < 24 or tile == 1550
        require(val(hit(5) + 17) == 1536 and
                get(record, 'hhhh') == (old_hit if ignored else (1646, 1307, -2, 8)),
                'Shrink exceptions follow wake-up')

    # A water proxy redirects to the real player. Camera release comes
    # before the small-player shrink check, and skill changes the source
    # after the unscaled contribution has been added to the hit record.
    p = player(2)
    for skill in (2, 3):
        for gunner in (127, 532):
            for camera in (-1, 12):
                for size in (23, 24):
                    prepare(532, 1646, status=10, size=size)
                    put(sprite(10) + 14, 'h', 1420)
                    put(sprite(10) + 30, 'h', 5)
                    put(owner + 14, 'h', gunner)
                    put(sym['_player_skill'], 'i', skill)
                    put(p + 798, 'h', camera)
                    put(p + 532, 'iii', 601, -402, 73)
                    put(p + 568, 'iii', -11, 81, 702)
                    put(p + 664, 'hh', 712, 932)
                    put(p + 670, 'h', 17)
                    link(1, 12, 13, 14)
                    for i, tile in enumerate((621, 622, 621), 12):
                        put(sprite(i) + 14, 'h', tile)
                        put(sprite(i) + 34, 'h', 5)
                    if camera >= 0:
                        expect('updatesector', -11, 81, p + 670,
                               effect=lambda x, y, room: put(room, 'h', 33))
                        expect('setpal', p)
                    impact(10)
                    scaled = skill == 3 and gunner != 532 and size == 24
                    require(get(record, 'hhhh') == (1646, 1307, -2, 8) and
                            val(source + 42) == (16 if scaled else 11), 'Damage before scaling')
                    pos = get(p + 532, 'iii') + get(p + 664, 'h4xh')
                    restored = (-11, 81, 702, 932, 33) if camera >= 0 else (601, -402, 73, 712, 17)
                    require(pos == restored and val(p + 798) == -1, 'Camera release')
                    viewers = tuple(val(sprite(i) + 34) for i in (12, 13, 14))
                    require(viewers == ((0, 5, 0) if camera >= 0 else (5, 5, 5)), 'Camera list')

    # Two shaded sources in one group are order-dependent. The first
    # source already overwrote the second when that source gets its turn.
    link(3)
    call('alignwarpelevators')
    for first, second in ((14, 16), (16, 14)):
        for i, (tag, group, shade) in enumerate([(17, 21, 16), (17, 21, 17), (17, 22, 16),
                                                (17, 21, 127), (16, 21, 18), (17, 22, -1)], 13):
            put(sprite(i) + 16, 'b', shade)
            put(sprite(i) + 24, 'h', 20 + i)
            put(sprite(i) + 38, 'hh', tag, group)
            put(sector(20 + i) + 4, 'ii', -3000 - i, 5000 + i)
        link(3, 13, first, 15, second, 17, 18)
        call('alignwarpelevators')
        for i in range(13, 19):
            parent = first if i in (13, 14, 16) else i
            require(get(sector(20 + i) + 4, 'ii') == (-3000 - parent, 5000 + parent),
                    'Warp elevator shade, tag, group and order')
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
        names = ({'sectoru', 'sprclass', 'combatu'} if target == 'update' else
                 {'sector', 'sprclass', 'combat'})
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous sprite-hit unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'sprite-hit and elevator calls passed')


if __name__ == '__main__':
    main()
