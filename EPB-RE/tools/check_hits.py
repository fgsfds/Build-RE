"""Run isolated EPB switch and collision code against synthetic game records."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'play_sprite_sound': 2, 'play_xyz': 5, 'lotsofglass': 3, 'lotsofcolourglass': 3,
             'ceilingglass': 3, 'updatesector': 3, 'EGS': 13, 'getangle': 2, 'krand': 0}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    def player(i):
        return sym['_ps'] + 1014 * i

    def wall(i):
        return sym['_wall'] + 32 * i

    def sector(i):
        return sym['_sector'] + 40 * i

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def temp(i):
        return sym['_hittype'] + 71 * i + 47

    def val(addr, fmt='h'):
        return get(addr, fmt)[0]

    def link(group, slot, *items):
        put(sym['_headsprite' + group] + 2 * slot, 'h', items[0] if items else -1)
        for i, after in zip(items, [*items[1:], -1]):
            put(sym['_nextsprite' + group] + 2 * i, 'h', after)

    def actor(i, tile, tag, group=0, *, room=7, status=0):
        put(sprite(i), '44x')
        put(sprite(i) + 14, 'h', tile)
        put(sprite(i) + 24, 'hh', room, status)
        put(sprite(i) + 38, 'hh', tag, group)
        put(temp(i), '24x')

    def sound(tag, owner):
        expect('play_sprite_sound', tag, owner)

    p = player(2)
    put(p + 832, 'h', 43)
    put(p + 540, 'i', 601)
    put(sym['_myconnectindex'], 'h', 1)
    put(sym['_screenpeek'], 'h', 3)
    put(sym['_fta_on'], 'i', 1)
    put(sym['_numwalls'], 'h', 8)
    put(sym['_numanimwalls'], 'h', -1)
    for status in (0, 3, 6, 8, 11):
        link('stat', status)

    def xyz(tag, owner):
        expect('play_xyz', tag, owner, 125, -92, 601)

    def prepare(tile, on_sprite, tag=31, group=0, pal=0):
        put(wall(0), '256x')
        if on_sprite:
            actor(5, tile, tag, group)
            put(sprite(5), 'ii', 125, -92)
            put(sprite(5) + 17, 'B', pal)
            link('stat', 0, 5)
            return sprite(5) + 14
        link('stat', 0)
        put(wall(5), 'ii', 125, -92)
        put(wall(5) + 16, 'h', tile)
        put(wall(5) + 21, 'B', pal)
        put(wall(5) + 26, 'hh', tag, group)
        return wall(5) + 16

    def press(on_sprite):
        return call('checkhitswitch', 2, 5, int(on_sprite)) & 255

    require(not (call('checkhitswitch', 2, -1, 0) & 255), 'Negative switch')
    for on_sprite in (False, True):
        for tile, tag in ((134, 0), (777, 31)):
            pic = prepare(tile, on_sprite, tag)
            require(not press(on_sprite) and val(pic) == tile, 'Unknown switch or untagged')
        for tile in (150, 4391):
            pic = prepare(tile, on_sprite)
            require(press(on_sprite) == 1 and val(pic) == tile, 'Door tile')
        # The access request records exactly one index on first use.
        # A later callback performs the toggle and uses normal audio rules.
        for pal, key, quote in ((0, 1, 70), (21, 2, 71), (23, 4, 72)):
            tile = 170 if on_sprite else 130
            pic = prepare(tile, on_sprite, pal=pal)
            put(p + 810, '5h', 0, 0, 0, -11, -22)
            put(p + 822, 'h', 7 ^ key)
            require(not press(on_sprite) and get(p + 810, '5h') == (0, 100, quote, -11, -22),
                    'Missing key and linked quote')
            put(p + 822, 'h', key)
            pair = (-11, 5) if on_sprite else (5, -22)
            require(not press(on_sprite) and val(p + 810) == 1 and get(p + 816, 'hh') == pair
                    and val(pic) == tile, 'Access target')
            xyz(76, 5 if on_sprite else 43)
            require(press(on_sprite) == 1 and val(pic) == tile + 1, 'Access callback')

        # Ordinary switches share their tag across walls and sprites.
        # The Frankenstein switch is deliberately absent from the wall loop.
        for tile in (132, 134, 136, 138, 140, 164, 168, 712, 860, 862, 864, 1111, 1122):
            for active in (0, 1):
                pic = prepare(tile + active, on_sprite)
                actor(9, 134, 31)
                link('stat', 0, *([9, 5] if on_sprite else [9]))
                put(wall(6) + 16, 'h', 135)
                put(wall(6) + 26, 'h', 31)
                xyz(76, 5 if on_sprite else 43)
                new = active if tile == 140 and not on_sprite else 1 - active
                require(press(on_sprite) == 1 and val(pic) == tile + new and
                        val(sprite(9) + 14) == 135 and val(wall(6) + 16) == 134,
                        'Linked binary switch states')

        for flags in (0, 4):
            prepare(134, on_sprite, group=91)
            put(sym['_soundm'] + 91, 'B', flags)
            if on_sprite and not flags:
                xyz(91, 5)
            else:
                sound(91, 43)
            require(press(on_sprite) == 1, 'Sound owner')

        for tile in (162, 166, 1142):
            for active in (0, 1):
                pic = prepare(tile + active, on_sprite)
                actor(9, 163, 31, 0)
                link('stat', 0, *([5, 9] if on_sprite else [9]))
                put(wall(6) + 16, 'h', 166)
                put(wall(6) + 26, 'hh', 31, 0)
                xyz(272 if tile == 1142 else 76, 5 if on_sprite else 43)
                require(not press(on_sprite) and val(pic) == tile + 1 - active,
                        'Unsolved DIP still moves')
                put(sprite(9) + 40, 'h', 1)
                xyz(272 if tile == 1142 else 76, 5 if on_sprite else 43)
                xyz(83, 43)
                require(press(on_sprite) == 1 and val(pic) == tile + active, 'Solved DIP')

    # The four-way switch adds its old state to the activation tag.
    # Exercise linked lights, the quote target, master switch and force field.
    for offset in range(4):
        pic = prepare(146 + offset, True)
        tag = 31 + offset
        actor(12, 1, 12, tag, status=3)
        actor(13, 1, 21, tag, status=3)
        actor(14, 1, 24, tag, status=3)
        actor(15, 8, tag, status=6)
        link('stat', 3, 12, 13, 14)
        link('stat', 6, 15)
        put(sector(7) + 29, 'B', 41)
        put(temp(12), 'i', 1)
        put(temp(14) + 16, 'i', offset & 1)
        put(sym['_numanimwalls'], 'h', 0)
        put(sym['_animwall'], 'hi', 7, 172)
        put(wall(7) + 18, 'h', 663)
        put(wall(7) + 26, 'h', tag)
        xyz(76, 5)
        require(press(True) == 1 and val(pic) == 146 + (offset + 1) % 4, 'Multi-switch frame')
        require(val(sector(7) + 29, 'B') == 0 and val(temp(12), 'i') == 3 and
                val(temp(14) + 16, 'i') == 1 - (offset & 1) and val(sprite(15) + 34) == 1,
                'Effector group and master switch')
        require(val(wall(7) + 14) == 85 and val(sym['_animwall'] + 2, 'i') == 0 and
                val(p + 814) == (2 if offset & 1 else 15) and val(player(3) + 814) == 2,
                'Force field and both quote recipients')

    put(sym['_numanimwalls'], 'h', -1)
    actor(12, 1, 11, status=3)
    actor(13, 2, 31, status=8)
    link('stat', 3, 12)
    link('stat', 8, 13)
    put(temp(12) + 16, 'i', 1)
    pic = prepare(134, False)
    require(not press(False) and val(pic) == 134, 'Moving sector blocks switch')
    for status in (3, 6, 8):
        link('stat', status)

    # Only the local player enters the end-of-level mode. A bonus return
    # takes priority over the normal five- and ten-level wrap checks.
    for volume, level, bonus, expected in [(0, 4, 0, 5), (0, 5, 0, 0), (1, 9, 0, 10),
                                          (1, 10, 0, 0), (0, 5, 11, 11)]:
        prepare(134, False, -1)
        put(sym['_level_number'], 'i', level)
        put(sym['_volume_number'], 'i', volume)
        put(sym['_from_bonus'], 'h', bonus)
        put(player(1) + 930, 'B', 1)
        put(p + 930, 'B', 4)
        require(press(False) == 1 and val(sym['_from_bonus']) == 0 and
                val(sym['_level_number'], 'i') == val(sym['_m_level_number'], 'i') == expected and
                val(player(1) + 930, 'B') == 8 and val(p + 930, 'B') == 4, 'Local level transition')

    actor(20, 1, 17)
    actor(21, 2, 41)
    actor(22, 2, 42)
    actor(24, 4, 42, room=9, status=8)
    put(sector(7) + 34, 'hh', 31, 20)
    put(sector(9) + 34, 'h', 22)
    link('sect', 7, 21, 22)
    link('stat', 8, 24)
    call('activatebysector', 7, 3)
    require(val(sector(9) + 34) == 0x4016 and not val(temp(20) + 16, 'i'),
            'Later activator suppresses direct fallback')
    link('sect', 7, 20)
    call('activatebysector', 7, 3)
    require(val(temp(20) + 16, 'i') == 1, 'Direct activation fallback')

    w, other = wall(44), wall(45)

    def surface(overlay, bits=85, *, tile=0, neighbor=8, twin=45, top=-110, bottom=900):
        put(w, 'iihhhHhh10xh', 511, -92, 45, twin, neighbor, bits, tile, overlay, 11)
        put(other, 'ii6xH2xh', 20, -40, 255, overlay)
        put(sector(8) + 4, 'ii', top, bottom)

    def impact(weapon=-1):
        call('checkhitwall', 43, 44, -993, 711, 601, weapon)

    def lookup(result, x=-993, y=711):
        def select(px, py, addr):
            require(val(addr) == -1, 'Initial hit sector')
            put(addr, 'h', result)

        expect('updatesector', x, y, None, effect=select)

    # Only two vending tiles break. Other thresholds in the remaining
    # comparison tree still return without changing the wall.
    for tile in (120, 293, 297, 301, 304, 305, 306, 307, 805, 806, 807, 1211, 1212, 1213,
                 1214, 1215, 1216, 1288, 1289, 1298, 3370, 4134, 4136, 4138, 4140, 4142, 4181):
        surface(0, tile=tile)
        changes = tile in (1212, 1215)
        if changes:
            sound(18, 43)
            sound(20, 43)
            expect('lotsofglass', 43, 44, 10)
            sound(18, 43)
        impact()
        require(val(w + 16) == tile + 2 * changes, 'Vending machine selection')
    for weapon in (26, 1670, 2605, 981, 1247, 1079, 1238, 2536):
        surface(560)
        if weapon != 2536:
            expect('lotsofglass', 43, 44, 70)
            sound(20, 43)
        impact(weapon)
        require(get(w + 14, 'hhh') == ((85, 0, 560) if weapon == 2536 else (69, 0, 70)),
                'Mirror weapon whitelist')

    for twin in (45, -1):
        surface(407, twin=twin)
        sound(18, 43)
        sound(19, 43)
        impact()
        require(get(w + 14, 'h2xh') == (20, 411) and
                get(other + 14, 'h2xh') == ((190, 411) if twin >= 0 else (255, 407)),
                'Fan on a one- or two-sided wall')

        for tile in (503, 510):
            surface(tile, twin=twin)
            lookup(-1)
            impact()
            require(get(w + 14, 'h2xh') == (85, tile), 'Missing sector preserves glass')
            lookup(6)
            if tile == 503:
                put(player(0) + 664, 'h', 691)
                expect('lotsofglass', 43, 44, 10)
                expect('EGS', 6, -993, 711, 601, 1, 0, 0, 0, 691, 0, 0, 43, 3, result=53)
                sound(19, 53)
            else:
                expect('lotsofcolourglass', 43, 44, 80)
                sound(18, 43)
                sound(19, 43)
            impact()
            require(get(w + 14, 'h2xh') == (0, 504 if tile == 503 else 510) and
                    val(other + 14) == (0 if twin >= 0 else 255), 'Glass and opposite wall')
            if tile == 503:
                require(val(sprite(53) + 38) == 128 and get(temp(53) + 4, 'ii') == (5, 44),
                        'Glass effector setup')

    def ripple(xrepeat, yrepeat, x=-993, y=711):
        lookup(6, x, y)
        put(sprite(55) + 12, 'h', 1)
        expect('EGS', 6, x, y, 601, 1671, -127, xrepeat, yrepeat, 0, 0, 0, 43, 5, result=55)
        expect('getangle', 491, -52, result=143)
        sound(35, 55)

    for bits, adjacent, top, bottom in [(69, 8, -110, 900), (85, -1, -110, 900),
                                         (85, 8, -110, 601), (85, 8, 900, 900)]:
        surface(663, bits, neighbor=adjacent, top=top, bottom=bottom)
        impact()
        require(val(w + 30) == 11, 'Force field geometry gate')
    surface(663)
    lookup(-1)
    impact()
    require(val(w + 30) == 1, 'Animation request precedes sector lookup')

    put(sprite(43) + 20, 'BB', 21, 29)
    for overlay in (663, 664, 665, 230):
        for weapon, repeat in [(-1, (8, 8)), (2536, (37, 45)), (2605, (32, 32))]:
            surface(overlay, 1 if overlay == 230 else 85, top=1000)
            ripple(*repeat)
            impact(weapon)
            require(val(w + 30) == (11 if overlay == 230 else 1) and
                    val(sprite(55) + 12) == 0x93 and val(sprite(55) + 28) == -369,
                    'Ripple dimensions, flags and perpendicular angle')

    # The sprite and wall paths use different cooldown rules. Force
    # fields call checkhitwall with the player's own sprite as source.
    def reset_player(delay):
        put(p + 800, 'h', delay)
        put(p + 628, 'i', -3)
        put(p + 1008, 'BBB', 4, 5, 6)
        put(sprite(43) + 42, 'h', 2)
        put(p + 588, 'ii', 90, -90)

    def verify_player(damaged, delay):
        require(val(sprite(43) + 42) == (-3 if damaged else 2) and val(p + 800) == delay,
                'Health and delay')
        require(val(p + 628, 'i') == (32 if damaged else -3) and
                get(p + 1008, 'BBB') == ((32, 0, 0) if damaged else (4, 5, 6)), 'Damage tint')

    for tile, delay, hurts in [(911, 7, True), (911, 8, False), (910, 0, False)]:
        reset_player(delay)
        actor(12, tile, 0)
        if hurts:
            sound(211, 43)
        call('checkplayerhurt', p, 0xf000 | 12)
        verify_player(hurts, 16 if hurts else delay)

    put(p + 532, 'ii', -1000, 715)
    put(p + 664, 'h', 1900)
    put(sym['_sintable'] + 1900 * 2, 'h', -1537)
    put(sym['_sintable'] + 364 * 2, 'h', 3585)
    for tile, flags, delay, result in [(663, 85, 1, 0), (663, 2, 0, 0), (666, 85, 0, 0),
                                       (663, 85, 0, 16), (664, 85, -1, 16), (665, 85, 0, 16),
                                       (230, 1, 0, 26)]:
        reset_player(delay)
        surface(tile, flags)
        if result == 16:
            sound(211, 43)
        if result:
            ripple(8, 8)
        call('checkplayerhurt', p, 0xa000 | 44)
        verify_player(result == 16, result)
        expected = (-3585 * 256, 1537 * 256) if result == 16 else (90, -90)
        require(get(p + 588, 'ii') == expected, 'Signed knockback and cooldown')
    reset_player(2)
    call('checkplayerhurt', p, 0x4000 | 44)
    verify_player(False, 2)

    # For a ceiling without a hitag, only the first local type 12
    # supplies the extra group. Type 3 lights use the sector's own tag.
    put(player(1) + 832, 'h', 61)
    put(player(3) + 832, 'h', 63)
    for tile in (120, 122, 124, 701, 703, 705):
        for group in (0, 31):
            put(sector(7) + 16, 'h', tile)
            put(sector(7) + 36, 'h', group)
            actor(31, 1, 12, 87)
            actor(32, 1, 12, 88)
            link('sect', 7, 31, 32)
            for i, tag in enumerate((87, 88, 0, 31), 40):
                actor(i, 1, 3, tag, status=3)
            link('stat', 3, 42, 43, 41, 40)
            expect('ceilingglass', 61, 7, 10)
            sound(19, 63)
            expect('krand', result=tile)
            require(call('checkhitceiling', 7) & 255 == 1 and val(sector(7) + 16) == tile + 1,
                    'Ceiling tile')
            require(val(temp(40) + 12, 'i') == int(not group) and not val(temp(41) + 12, 'i'),
                    'First matching effector')
            for i, tag in [(42, 0), (43, 31)]:
                require(get(temp(i) + 8, 'iii') == ((tile & 1, 0, 1) if tag == group else (0, 0, 0)),
                        'Light tag and random parity')
            require(not (call('checkhitceiling', 7) & 255), 'Broken lights ignore another hit')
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
                'Missing or ambiguous switch unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'switch and collision calls passed')


if __name__ == '__main__':
    main()
