"""Exercise the two sprite passes with synthetic records and checked calls."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'badguy': 1, 'getangle': 2, 'getincangle': 2, 'ldist': 2, 'rand': 0, 'memcpy': 3}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def hit(i):
        return sym['_hittype'] + 71 * i

    def val(addr, fmt='h'):
        return get(addr, fmt)[0]

    def copy(dst, src, size):
        put(dst, '44s', val(src, '44s'))

    def append(index):
        dst = t + 44 * index
        expect('memcpy', dst, t, 44, result=dst, effect=copy)
        return dst

    slot, owner = 12, 9
    s, h, t = sprite(slot), hit(slot), sym['_tsprite']
    parent, count = sprite(owner), sym['_spritesortcnt']
    room, p = sym['_sector'] + 40 * 7, sym['_ps'] + 1014 * 2
    action = 0x510000

    def reset(tile, *, status=2, flags=16, angle=384, source=owner):
        put(s, '44x')
        put(s, 'iii', 100, -201, 901)
        put(s + 12, 'hhbB', flags, tile, -11, 3)
        put(s + 20, 'BB', 26, 32)
        put(s + 24, 'hhhh', 7, status, angle, source)
        put(s + 34, 'h', 2)
        put(s + 42, 'h', 40)
        put(h, '71x')
        put(h + 15, 'h', 88)
        put(h + 19, 'i', 40000)
        put(h + 35, 'iii', -1, 2, -100)
        put(t, '132x')
        copy(t, s, 44)
        put(t + 30, 'h', slot)
        put(parent, '44x')
        put(hit(owner), '71x')
        put(room, '40x')
        put(room + 8, 'i', 50000)
        put(room + 20, 'b', -128)
        put(room + 28, 'b', 17)
        put(p, '1014x')
        put(p + 532, 'iii', 30, 10, 1500)
        put(p + 568, 'iii', 10, 30, 1000)
        put(p + 798, 'h', -1)
        put(p + 830, 'hh', -1, slot)
        put(p + 1004, 'B', 22)
        put(sym['_actorscrptr'] + tile * 4, 'I', 0)
        for key in ('_marker', '_lockout', '_shadows', '_recstat', '_lastvisinc'):
            put(sym[key], 'i', 0)
        for key in ('_display_mirror', '_showweapons', '_restorepalette'):
            put(sym[key], 'B', 0)
        for key in ('_numplayers', '_screenpeek', '_myconnectindex'):
            put(sym[key], 'h', 2)
        put(sym['_multimode'], 'i', 2)
        put(sym['_camerasprite'], 'h', -1)
        put(sym['_camsprite'], 'h', -1)
        put(sym['_totalclock'], 'i', 40)
        put(count, 'i', 1)

    def draw(*, ratio=32768, viewer=128, enemy=0, limit=50000):
        if enemy is not None:
            expect('badguy', s, result=enemy)
        call('animatesprites', 50, -1, viewer, ratio, instruction_limit=limit)

    reset(23)
    original = val(t, '44s')
    put(count, 'i', 0)
    draw(enemy=None)
    require(val(t, '44s') == original and val(h + 15) == 88, 'Empty sprite list')

    # Pass one classifies the copy. Pass two calls badguy on its owner.
    for sky, enemy, hp, shade in ((0, 0, 40, 17), (1, 0, 40, -127),
                                  (1, 1, 40, -11), (0, 1, 0, 17)):
        reset(23, flags=0)
        put(room + 12, 'h', sky)
        put(t + 42, 'h', hp)
        expect('badguy', t, result=enemy)
        draw()
        require(val(t + 16, 'b') == shade and val(s + 16, 'b') == -11, 'Ambient shade')
    for tile in (3190, 3200, 3210):
        for visible in (0, 1):
            reset(tile)
            put(sym['_marker'], 'i', visible)
            draw()
            require(get(t + 20, 'BB') == ((26, 32) if visible else (0, 0)), 'Respawn marker')
    for tile, lock, pal, shade, hidden in (
            (2296, 0, 6, -127, False), (2296, 1, 6, 16, True), (2297, 0, 1, 16, False),
            (952, 0, 6, 16, False), (925, 0, 3, -11, False), (4890, 0, 3, -127, False),
            (1312, 1, 3, -11, True), (1312, 0, 3, -11, False)):
        reset(tile)
        put(sym['_lockout'], 'i', lock)
        put(t + 17, 'B', pal)
        draw(enemy=None if tile == 1312 and lock else 0)
        require(val(t + 16, 'b') == shade and
                get(t + 20, 'BB') == ((0, 0) if hidden else (26, 32)), 'Tile shade or lockout')
    for recording, tag, clock, tile in ((0, 27, 8, 1), (1, 26, 8, 1), (1, 27, 7, 11), (1, 27, 8, 12)):
        reset(1, status=99)
        put(sym['_recstat'], 'i', recording)
        put(sym['_totalclock'], 'i', clock)
        put(t + 38, 'h', tag)
        draw(enemy=None)
        require(get(t + 12, 'hh') == (144 if tile != 1 else 16, tile) and
                val(t + 20, 'B') == (0 if tile == 1 else 26) and val(h + 15) == 88,
                'Owner tile checks precede the temporary status skip')

    for status in (0, 1, 4, 5, 6, 10):
        for ratio, xyz in ((0, (-1, 2, -100)), (32768, (50, -99, 401)), (65536, (100, -201, 901))):
            reset(23, status=status)
            draw(ratio=ratio)
            require(get(t, 'iii') == xyz and get(s, 'iii') == (100, -201, 901), 'Sprite interpolation')
    reset(1221, status=0)
    draw(ratio=0)
    require(get(t, 'iii') == (100, -201, 901), 'Crane pole interpolation exception')

    # Frame selection consults the action view count. Three and four
    # share a destination, and six takes the default inside the table.
    for views, frame, flip in ((1, 0, False), (2, 1, False), (3, 1, True), (4, 1, True),
                               (5, 3, True), (6, 0, False), (7, 4, True), (8, 5, False),
                               (9, 0, False)):
        reset(23)
        put(sym['_actorscrptr'] + 4 * 23, 'I', action)
        put(h + 59, 'iI', 2, action)
        if views in (3, 4):
            put(s + 28, 'h', 768)
        put(action, 'iii', 15, 0, views)
        if views in (5, 7):
            expect('getangle', 50, -200, result=128)
        pic = 23 + 15 + 2 * views + frame
        put(sym['_tilesizx'] + 2 * pic, 'h', 9)
        draw()
        require(get(t + 12, 'hh') == (20 if flip else 16, pic) and
                val(h + 15) == pic, f'Action view count {views}')

    reset(23)
    put(sym['_actorscrptr'] + 4 * 23, 'I', action)
    put(h + 63, 'I', action)
    put(action, 'iii', 15, 0, 2)
    put(sym['_tilesizx'] + 2 * 35, 'hhhhh', 4, 0, 0, 0, 0)
    draw()
    require(val(t + 14) == 35, 'Backtrack whole views over empty tiles')
    reset(23)
    put(sym['_actorscrptr'] + 4 * 23, 'I', action)
    put(sym['_display_mirror'], 'B', 1)
    put(room + 24, 'h', 560)
    draw()
    require(val(t + 12) == 20 and get(t + 20, 'BB') == (0, 0), 'Mirror action and mirror floor')

    # Every positive weapon index is copied. The update exposes three
    # extra cases, and each version has a separate small icon index.
    update = target == 'update'
    icons = (630, 630, 631, 632, 633, 633, 634, 634) if update else (630, 631, 632, 633, 634)
    for weapon in range(-1, 15):
        reset(532, status=10, source=slot)
        put(sym['_display_mirror'], 'B', 1)
        put(sym['_showweapons'], 'B', 1)
        put(p + 786, 'h', weapon)
        if weapon > 0:
            icon = append(1)
        draw()
        require(get(t, 'iii') == (90, -191, 11490) and
                val(count, 'i') == (2 if weapon > 0 else 1), 'Player and weapon copy count')
        if weapon > 0:
            tile = icons[weapon - 1] if weapon <= len(icons) else 532
            repeat = 10 if weapon == (13 if update else 10) else 16
            require(get(icon + 8, 'ihhbB') == (-1572, 0, tile, -11, 0) and
                    get(icon + 20, 'BB') == (repeat, repeat) and
                    get(icon + 26, 'hhh') == (99, 384, slot), f'Weapon {weapon} icon')
            require(val(h + 15) == 532, 'No recursion into the appended icon')

    for reason in ('self', 'single', 'disabled', 'dead'):
        reset(532, status=10, source=slot)
        put(p + 786, 'h', 3)
        put(sym['_display_mirror'], 'B', int(reason != 'self'))
        put(sym['_showweapons'], 'B', int(reason != 'disabled'))
        if reason == 'single':
            put(sym['_multimode'], 'i', 1)
        if reason == 'dead':
            put(s + 42, 'h', 0)
        draw(enemy=None if reason == 'self' else 0)
        require(val(count, 'i') == 1 and val(t + 30) == (-1 if reason == 'self' else slot) and
                get(t + 20, 'BB') == ((0, 0) if reason == 'self' else (26, 32)),
                'Suppressed player or weapon ' + reason)
    for water, gap, palette, tile in ((2, 0, 0, 1798), (1, 16385, 6, 595), (1, 16384, 0, 535)):
        reset(532, status=10, source=-1)
        put(sym['_showweapons'], 'B', 1)
        put(p + 786, 'h', 1)
        put(h + 19, 'i', 901 + gap)
        put(room + 34, 'h', water)
        put(room + 29, 'B', palette)
        icon = append(1)
        draw(enemy=None)
        require(val(t + 14) == tile and val(t + 17, 'B') == (palette or 22) and
                val(icon + 8, 'i') == 901 - 51 * 256 and val(icon + 14) == 630,
                'Detached player frames and icon height')

    reset(532, status=10, source=slot)
    put(p + 836, 'h', 1)
    for key, value in (('x', -120), ('y', 16), ('z', 3400)):
        put(sym['_omy' + key], 'i', value)
        put(sym['_my' + key], 'i', value + 300)
    put(sym['_omyang'], 'h', 2040)
    put(sym['_myang'], 'h', 12)
    put(sym['_mycursectnum'], 'h', 8)
    draw()
    require(get(t, 'iiih') == (30, 166, 13790, 18) and
            get(t + 24, 'hhh') == (8, 10, 2050), 'Over-shoulder interpolation and angle wrap')

    # Shadow projection takes a different floor for projectile and effect
    # sprites. The source repeat clamp occurs after the shadow was copied.
    for status, floor in ((2, 40000), (4, 50000), (5, 50000), (13, 40000)):
        reset(23, status=status)
        put(sym['_shadows'], 'i', 1)
        put(p + 852, 'h', 1)
        put(p + 976, 'B', 1)
        put(t + 21, 'B', 3)
        if status != 13:
            expect('badguy', s, result=1)
        shadow = append(1)
        draw(enemy=None)
        require(val(count, 'i') == 2 and get(shadow + 8, 'ihhbB') == (floor, 18, 23, 127, 4)
                and get(shadow + 20, 'BB') == (26, 0) and val(shadow + 26) == 99,
                'Shadow placement, size and palette')
        require(get(t + 16, 'bB') == (0, 6) and val(t + 21, 'B') == 4, 'Heat and repeat clamp')
    for viewer, z, projected in ((39999, 42047, True), (40000, 42047, False), (39999, 42048, False)):
        reset(23, status=13)
        put(sym['_shadows'], 'i', 1)
        put(s + 8, 'i', z)
        put(p + 540, 'i', viewer)
        if projected:
            append(1)
        draw(enemy=None)
        require(val(count, 'i') == 1 + projected, 'Shadow height boundaries')
    for used in (1021, 1022):
        reset(23, status=13)
        put(sym['_shadows'], 'i', 1)
        put(count, 'i', used)
        # Inert sprites still exercise the loop counters in both passes.
        put(t + 44, '44x')
        put(t + 44 + 14, 'h', 925)
        put(t + 44 + 26, 'h', 99)
        put(t + 44, f'{44 * used}s', val(t + 44, '44s') * used)
        if used == 1021:
            append(used)
        draw(enemy=None, limit=500000)
        require(val(count, 'i') == 1022 and val(t + 44 * used + 17, 'B') == (4 if used == 1021 else 0),
                'Shadow slot reserve')
    reset(23, status=13)
    put(sym['_shadows'], 'i', 1)
    put(h + 15, 'h', -1)
    draw(enemy=None)
    require(val(count, 'i') == 1 and val(h + 15) == 0, 'Delayed shadow countdown')

    # Force-sphere visibility compares both angle and distance strictly.
    for delta, distance, hidden in ((512, 80, False), (-513, 90, False),
                                    (513, 89, True), (-513, 89, True)):
        reset(2590, status=5)
        put(parent, 'ii', 120, 80)
        expect('getangle', 90, 70, result=101)
        expect('getangle', 70, 179, result=102)
        expect('getincangle', 101, 102, result=delta)
        if abs(delta) > 512:
            expect('ldist', parent, t, result=distance)
            expect('ldist', s, parent, result=90)
        draw(enemy=None)
        require(get(t + 20, 'BB') == ((0, 0) if hidden else (26, 32)), 'Force sphere cutoff')
    for tile, state, turn, frame in ((1960, 3, 64, 1964), (1960, 4, -65, 1971),
                                      (2605, 0, 0, 2609)):
        reset(tile)
        put(h + 47, 'i', state)
        put(h + 59, 'i', turn)
        expect('getangle', 50, -200, result=128)
        draw()
        require(get(t + 12, 'hhb') == (20, frame, -127 if tile == 2605 else -11),
                'Mirrored vehicle or projectile frame')
    for mirror, tree in ((0, False), (1, False), (1, True)):
        reset(2270)
        put(sym['_display_mirror'], 'B', mirror)
        put(parent, 'ii', 120, 80)
        put(parent + 14, 'h', 908 if tree else 0)
        put(parent + 26, 'h', 10)
        put(parent + 34, 'h', 2)
        if mirror:
            put(sym['_sintable'] + 2 * 128, 'h', 2048)
            put(sym['_sintable'] + 2 * 640, 'h', -2048)
            expect('getangle', -50, 200, result=128)
        draw()
        require(get(t, 'ii') == ((118, 82) if mirror else (100, -201)) and
                val(t + 8, 'i') == (901 if tree else 50000) and val(t + 20, 'B') == 26 * mirror,
                'Burning owner and tree exception')
    for tile, camera, active in ((499, 1, 1), (502, 1, 1), (502, 1, 0), (499, -1, 1)):
        reset(tile)
        put(sym['_camsprite'], 'h', camera)
        put(hit(owner) + 47, 'i', active)
        static = camera >= 0 and active
        if static:
            expect('rand', result=0x2d)
        draw()
        require(get(t + 12, 'hh') == ((28, 351) if static else (16, tile)) and
                get(t + 20, 'BB') == ((34, 40) if static else (26, 32)), 'Viewscreens')

    for source, shown, shade, flash in ((637, 1890, -127, True), (637, 637, -127, False),
                                         (1890, 1890, -11, False)):
        reset(source)
        put(t + 14, 'h', shown)
        put(sym['_totalclock'], 'i', 0x7ffffff0)
        draw()
        require(val(t + 16, 'b') == shade and val(p + 616, 'i') == (-127 if flash else 0)
                and val(sym['_lastvisinc'], 'I') == (0x80000010 if flash else 0)
                and val(sym['_restorepalette'], 'B') == int(flash), 'Owner and displayed explosion')
    for tile, frame in ((1646, 1648), (2448, 2450), (1380, 1383), (578, 584), (1360, 1354),
                        (2533, 2534), (2400, 2403)):
        reset(tile)
        put(h + 47, 'iii', 3, 3, 6)
        draw()
        require(val(t + 14) == frame and val(h + 15) == frame, 'Displayed frame cache')
    for state, flags in ((1, 28), (2, 24), (3, 16)):
        reset(2535)
        put(h + 47, 'i', state)
        draw()
        require(val(t + 12) == flags, 'Shotgun shell flip thresholds')
    reset(4095)
    put(parent + 12, 'hhbB', 8, 11, -12, 14)
    put(parent + 28, 'h', 71)
    put(hit(owner) + 15, 'h', 888)
    draw()
    require(get(t + 12, 'hhbB') == (10, 888, -12, 14) and val(t + 28) == 71,
            'Frame effect copies owner appearance')

    # A visible player can add an icon followed by a shadow. Both use
    # the player copy, and neither causes additional copies on this pass.
    reset(532, status=10, source=slot)
    put(sym['_display_mirror'], 'B', 1)
    put(sym['_showweapons'], 'B', 1)
    put(sym['_shadows'], 'i', 1)
    put(p + 786, 'h', 1)
    icon = append(1)
    expect('badguy', s)
    shadow = append(2)
    draw(enemy=None)
    require(val(count, 'i') == 3 and val(icon + 14) == 630 and val(shadow + 14) == 532 and
            val(icon + 26) == val(shadow + 26) == 99, 'Ordered icon and shadow')
    require(set(calls) == {'animatesprites'}, 'Unexpected sprite entry')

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
        names = {'renderu' if target == 'update' else 'render'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous sprite pass')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'temporary sprite calls passed')


if __name__ == '__main__':
    main()
