"""Check camera traces, temporary stacked sectors and room views on synthetic data."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'getzsofslope': 5, 'inside': 3, 'hitscan': 14, 'getangle': 2, 'nextpage': 0,
             'palto': 4, 'drawrooms': 6, 'animatesprites': 4, 'drawmasks': 0,
             'dointerpolations': 1, 'restoreinterpolations': 0, 'animatecamsprite': 0,
             'setaspect': 2, 'allocache': 3, 'setviewtotile': 3, 'setviewback': 0,
             'preparemirror': 10, 'completemirror': 0, 'rotatesprite': 12}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    def player(i):
        return sym['_ps'] + 1014 * i

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def sector(i):
        return sym['_sector'] + 40 * i

    def wall(i):
        return sym['_wall'] + 32 * i

    def val(addr, fmt='h'):
        return get(addr, fmt)[0]

    def slope(room, x, y, ceiling=-8192, floor=16384):
        def fill(_, xx, yy, c, f):
            put(c, 'i', ceiling)
            put(f, 'i', floor)

        expect('getzsofslope', room, x, y, None, None, effect=fill)

    def inside(room, x, y, result=1):
        expect('inside', x, y, room, result=result)

    p, s, eye = player(2), sprite(7), 0x510000
    sect = eye + 12
    put(p + 832, 'h', 7)
    put(sym['_screenpeek'], 'h', 2)
    put(sym['_numsectors'], 'h', 4)
    put(sector(1), 'hh', 8, 3)
    for n, other in enumerate((-1, 2, 0), 8):
        put(wall(n) + 12, 'h', other)

    # Nonzero suffices for the starting sector. Portals and the reverse scan
    # require exactly one. A rejected height must skip the inside test.
    for z in (-8192, 16384):
        put(sect, 'h', 1)
        slope(1, 40, -80)
        inside(1, 40, -80, -1)
        call('updatesectorz', 40, -80, z, sect)
        require(val(sect) == 1, 'Inclusive starting height')
    for match in (0, 3, -1):
        put(sect, 'h', 1)
        slope(1, 40, -80, 101)
        slope(2, 40, -80)
        inside(2, 40, -80, -1)
        slope(0, 40, -80)
        inside(0, 40, -80, int(match == 0))
        if match:
            slope(3, 40, -80)
            inside(3, 40, -80, int(match == 3))
            if match == -1:
                for n in (2, 1, 0):
                    slope(n, 40, -80, floor=99)
        call('updatesectorz', 40, -80, 100, sect)
        require(val(sect) == match, 'Adjacent sector, reverse fallback or no hit')

    # A chase trace temporarily clears bits 0 and 8. Distinguish wall, sprite,
    # open-space, out-of-map and no-obstruction paths on both dominant axes.
    put(wall(3), 'iih', 37, 12, 4)
    put(wall(4), 'ii', -31, 77)
    put(sym['_sintable'] + 2 * 100, 'h', 16384)

    def trace(dx, dy, kind, distance):
        put(sym['_sintable'] + 2 * 1536, 'h', dx * 16)
        put(sym['_sintable'] + 2 * 1024, 'h', dy * 16)
        put(sym['_cameradist'], 'i', 65536)
        put(sym['_cameraclock'], 'i', 20)
        put(sym['_totalclock'], 'i', 22)
        put(s + 12, 'h', 0x357)
        put(eye, 'iiih', 10, -30, 50, 1)
        slope(1, 10, -30)
        inside(1, 10, -30, int(kind != 'outside'))
        if kind == 'outside':
            for n in (2, 0, 3, 2, 1, 0):
                slope(n, 10, -30, 51)

        def hit(*args):
            require(val(s + 12) == 0x256, 'Player still in chase trace')
            divisor = 1 if kind == 'far' else 2
            values = (2, 3 if kind == 'wall' else -1, 9 if kind == 'sprite' else -1,
                      10 + dx // divisor, -30 + dy // divisor, 0)
            for addr, fmt, v in zip(args[7:13], 'hhhiii', values):
                put(addr, fmt, v)

        expect('hitscan', 10, -30, 50, -1 if kind == 'outside' else 1, dx, dy, 256,
               None, None, None, None, None, None, 0x1000040, effect=hit)
        if kind == 'wall':
            expect('getangle', -68, 65, result=100)
        room = 1 if kind == 'far' else 2
        pos = (10 + (dx * distance >> 16), -30 + (dy * distance >> 16),
               50 + (256 * distance >> 16), room)
        if kind != 'outside':
            slope(room, *pos[:2])
            inside(room, *pos[:2])
        call('view', p, eye, eye + 4, eye + 8, sect, 0, 102)
        require(val(s + 12) == 0x357, 'Lost player flags after trace')
        if kind == 'outside':
            require(get(eye, 'iiih') == (10, -30, 50, -1) and
                    val(sym['_cameraclock'], 'i') == 20, 'Invalid chase sector')
        else:
            require(get(eye, 'iiih') == pos and val(sym['_cameraclock'], 'i') == 22 and
                    val(sym['_cameradist'], 'i') == min(65536, distance + 2048),
                    'Clipped camera or subsequent zoom')

    for dx, dy in ((1024, -128), (256, -1024)):
        trace(dx, dy, 'wall', 32768 - dx * 4)
        trace(dx, dy, 'sprite', 32768)
        trace(dx, dy, 'open', 30720)
        trace(dx, dy, 'outside', 0)
        trace(dx, dy, 'far', 65536)

    put(sym['_myconnectindex'], 'h', 1)
    put(sym['_screen_size'], 'i', 10)
    put(sym['_multimode'], 'i', 6)
    put(sym['_ydim'], 'i', 480)
    pal = player(1) + 997
    for first, menu, ready in ((1, 3, 1), (0, 3, 0), (0, 0, 0)):
        put(pal, 'I', 0x12345678)
        put(sym['_current_menu'], 'i', menu)
        put(sym['_ready2send'], 'B', ready)
        put(sym['_recstat'], 'i', 0 if menu else 2)
        before = sym['_mmain_colors'] if first else 0x12345678
        expect('nextpage', effect=lambda: require(val(pal, 'I') == before, 'Pre-flip palette'))
        expect('palto', 0, 0, 0, 48)
        call('drawbackground')
        require(val(sym['_background_ready'], 'i') == 1 and
                val(pal, 'I') == (before if menu else sym['_mmain_colors']), 'Page palette')

    # A status-15 marker triggers the matching pair only once. Check the
    # transient state during the final mask pass and after both rescans.
    status, bit = sym['_headspritestat'] + 30, sym['_gotpic'] + 1
    put(p + 670, 'h', 8)
    put(status, 'h', 11)
    for marker, nxt in ((11, 12), (12, 13), (13, 14), (14, -1)):
        put(sym['_nextspritestat'] + 2 * marker, 'h', nxt)

    def mark(index, tag, room, link=9, angle=512):
        addr = sprite(index)
        put(addr, 'ii', index * 100, -index * 7)
        put(addr + 14, 'h', 1)
        put(addr + 24, 'h2xh', room, angle)
        put(addr + 38, 'hh', tag, link)

    mark(11, 41, 8)
    mark(12, 43, 7)
    mark(13, 42, 8, angle=511)
    mark(14, 42, 8)
    put(bit, 'B', 0x25)
    call('SE40_Draw', 13, 11, 14, 3000, 10, 9, 2000)
    require(val(bit, 'B') == 0x25, 'Wrong angle consumed stacked-sector bit')
    put(bit, 'B', 0x05)
    call('se40code', 11, 14, 3000, 10, 9, 2000)
    for tag in (42, 43, 44, 45):
        floor = tag & 1
        source, dest = 40 + floor, 41 - floor
        mark(11, 46, 8)
        mark(12, tag, 7)
        mark(14, tag, 8)
        mark(15, source, 4, 8)
        mark(16, source, 5)
        mark(17, dest, 6)
        mark(18, dest, 9)
        mark(19, dest + 2, 10, 8)
        mark(20, dest + 2, 11)
        mark(4095, dest + 2, 12)
        put(bit, 'B', 0x25)
        offset, tile = (8, 24) if floor else (4, 16)
        for room, z in ((10, 7), (11, 37001), (12, -36000)):
            put(sector(room) + offset, 'i', z)
            put(sector(room) + tile, 'h', -room)

        def masked():
            require(val(bit, 'B') == 5 and val(sector(10) + offset, 'i') == 7,
                    'Wrong stacked-sector tag or visibility')
            for room, z, steps in ((11, 37001, -1), (12, -36000, 1)):
                expected = z + 32768 * (steps + (1 if floor else -1))
                require(val(sector(room) + offset, 'i') == expected and
                        val(sector(room) + tile) == 13 and
                        val(sym['_tempsectorz'] + 4 * room, 'i') == z and
                        val(sym['_tempsectorpicnum'] + 4 * room, 'i') == -room,
                        'Shifted plane or saved plane')

        expect('drawrooms', 111, 7, 3000, 10, 9, 6)
        expect('animatesprites', 11, 14, 10, 2000)
        expect('drawmasks', effect=masked)
        call('se40code', 11, 14, 3000, 10, 9, 2000, instruction_limit=300000)
        for room, z in ((11, 37001), (12, -36000)):
            require(val(sector(room) + offset, 'i') == z and val(sector(room) + tile) == -room,
                    'Stacked-sector restoration')
    put(status, 'h', -1)

    def prepare():
        put(p, '1014x')
        put(p + 532, 'iiiiii', 300, -30, 4000, 108, 90, 4)
        put(p + 568, 'iiiii', 100, -90, 2000, 30, 10)
        put(p + 604, 'ii4xi', 16384, -8192, 213)
        put(p + 664, 'hh2xhh', 12, 2040, 8, 5)
        put(p + 792, 'h4xh', -6, -1)
        put(p + 830, 'hh', -1, 7)
        put(s, '44x')
        put(s + 21, 'B', 36)
        put(sym['_hittype'] + 71 * 7 + 19, 'ii', 9700, 600)
        put(sym['_camerasprite'], 'h', -1)
        put(sym['_oyrepeat'], 'i', 65536)
        put(sym['_yxaspect'], 'i', 55555)
        put(sym['_detail'], 'i', 1)
        put(sym['_screen_tilting'], 'i', 0)
        put(sym['_totalclock'], 'i', 54)
        put(sym['_lastvisinc'], 'i', 55)
        put(sym['_const_visibility'], 'i', 180)
        put(sym['_visibility'], 'i', 71)
        put(sym['_numplayers'], 'h', 1)
        put(sym['_myconnectindex'], 'h', 1)
        put(sym['_pause_on'], 'h', 0)
        for key in ('_screencapt', '_earthquaketime', '_show_help', '_overhead_on', '_text_changed'):
            put(sym[key], 'B', 0)

    def begin(ratio=32768):
        expect('dointerpolations', ratio)
        expect('animatecamsprite')

    def draw(x=200, y=-60, z=3020, a=2055, h=98, room=8, ratio=32768):
        expect('drawrooms', x, y, z, a, h, room)
        expect('animatesprites', x, y, a, ratio)
        expect('drawmasks')

    def finish(ratio=32768, visibility=204):
        expect('restoreinterpolations')
        call('displayrooms', 2, ratio)
        require(val(p + 616, 'i') == visibility, 'Visibility recovery after the draw')

    for reason in ('map', 'help', 'missing', 'too low', 'too high'):
        prepare()
        if reason == 'map':
            put(sym['_overhead_on'], 'B', 2)
            put(sym['_text_changed'], 'B', 1)
            expect('nextpage')
            expect('palto', 0, 0, 0, 48)
        elif reason == 'help':
            put(sym['_show_help'], 'B', 1)
        else:
            put(p + 670, 'h', {'missing': -1, 'too low': -2, 'too high': 1024}[reason])
        call('displayrooms', 2, 30000)
        require(val(sym['_text_changed'], 'B') == 0 and
                val(sym['_visibility'], 'i') == (213 if reason.startswith('too') else 71),
                'Early exit and background order')

    for request, pause, crane, ratio in (
            (-15, 0, -1, 0), (32768, 0, -1, 32768), (65538, 0, -1, 65536),
            (17, 2, -1, 65536), (1234, 0, 0, 65536)):
        prepare()
        put(sym['_pause_on'], 'h', pause)
        put(p + 830, 'h', crane)
        put(sym['_oyrepeat'], 'i', 0)
        begin(ratio)
        expect('setaspect', 65536, 55555)
        pos = {0: (100, -90, 2010, 2045, 94), 32768: (200, -60, 3020, 2055, 98),
               65536: (300, -30, 4030, 2065, 102)}[ratio]
        slope(8, *pos[:2])
        draw(*pos, ratio=ratio)
        finish(request)
        require(val(sym['_oyrepeat'], 'i') == 65536, 'Changed player aspect')

    for yvel, final in ((-1, -100), (0, 0), (199, 199), (200, 300)):
        prepare()
        put(sym['_camerasprite'], 'h', 22)
        put(sprite(22), 'iii', -71, 89, 7000)
        put(sprite(22) + 24, 'h2xh4xh', 42, 2040, yvel)
        put(sym['_hittype'] + 71 * 22 + 11, 'h', 12)
        put(sym['_lastvisinc'], 'i', 54)
        begin()
        draw(-71, 89, 5976, 2, final, 42)
        finish(visibility=180)
        require(val(sprite(22) + 34) == final, 'Camera pitch saturation')

    # Predicted position wraps at the signed 32-bit boundary. The angle
    # crosses zero the short way. Keep the player's look and height offsets.
    prepare()
    put(sym['_myconnectindex'], 'h', 2)
    put(sym['_numplayers'], 'h', 2)
    for key, old, new, fmt in (('x', 2147483640, -2147483640, 'i'), ('y', 20, 80, 'i'),
                               ('z', 4, 40, 'i'), ('ang', 6, 2046, 'h'),
                               ('horiz', 200, 300, 'h'), ('horizoff', -30, 10, 'h')):
        put(sym['_omy' + key], fmt, old)
        put(sym['_my' + key], fmt, new)
    put(sym['_mycursectnum'], 'h', 14)
    begin()
    slope(14, -2147483648, 50)
    draw(-2147483648, 50, 42, 7, 240, 14)
    finish()

    # Taking over another view overrides prediction and forces full sprite
    # interpolation. The world had already interpolated at the original ratio.
    prepare()
    put(p + 798, 'h', 22)
    put(sprite(22) + 16, 'b', -69)
    put(sprite(22) + 24, 'h', 13)
    begin()
    slope(13, 300, -30)
    draw(300, -30, 4000, 17, 31, 13, 65536)
    finish()

    for ground, quake, pal, bridge, ceiling, floor, expected in (
            (1, 1, 1, 0, -8192, 16384, -1844), (1, 2, 0, 0, -8192, 16384, 3276),
            (0, 1, 0, 0, 2600, 16384, 3624), (1, 3, 0, 1, -8192, 3000, 1976)):
        prepare()
        put(p + 936, 'B', ground)
        put(p + 972, 'B', bridge)
        put(s + 17, 'B', pal)
        put(sym['_earthquaketime'], 'B', quake)
        begin()
        slope(8, 200, -60, ceiling, floor)
        draw(z=expected, a=2063 if ground and quake == 1 else 2055)
        finish()

    for ceiling, floor, pitch, z, h in ((2100, 16000, 350, 1624, 299),
                                        (-10000, 4000, -215, 8676, -99)):
        prepare()
        put(p + 604, 'ii', floor, ceiling)
        put(p + 544, 'iii', pitch, pitch, 0)
        put(p + 792, 'h', 0)
        begin()
        slope(8, 200, -60)
        draw(z=z, h=h)
        finish()

    # The reflection uses the first nearest wall. Only sprite animation
    # sees the mirror flag. Restore visibility before drawing the main view.
    for valid in (False, True):
        prepare()
        put(sym['_gotpic'] + 70, 'B', 0x81)
        put(sym['_mirrorcnt'], 'h', 3)
        put(sym['_mirrorwall'], 'hhh', 3, 4, 5)
        put(sym['_mirrorsector'], 'hhh', 31, 32, 33)
        for n, x, y in ((3, 170, -60), (4, 210, -55), (5, 200, -75)):
            put(wall(n), 'ii', x, y)
            put(wall(n) + 18, 'h', 560 if valid or n != 4 else 0)

        def reflect(*args):
            for addr, fmt, value in zip(args[-3:], 'iih', (-15, 24, 108)):
                put(addr, fmt, value)

        def mirror(flag):
            def inspect(*args):
                require(val(sym['_display_mirror'], 'B') == flag and
                        val(sym['_visibility'], 'i') == 159, 'Mirror draw state')
            return inspect

        begin()
        slope(8, 200, -60)
        if valid:
            expect('preparemirror', 200, -60, 3020, 2055, 98, 4, 32, None, None, None, effect=reflect)
            expect('drawrooms', -15, 24, 3020, 108, 98, 1056, effect=mirror(0))
            expect('animatesprites', -15, 24, 108, 32768, effect=mirror(1))
            expect('drawmasks', effect=mirror(0))
            expect('completemirror', effect=mirror(0))
        draw()
        finish()
        require(val(sym['_gotpic'] + 70, 'B') == 0x80 and val(sym['_visibility'], 'i') == 213,
                'Consumed mirror bit and restored visibility')

    for capture, tilt, detail, cached in ((1, 512, 0, 0), (1, 0, 1, 1), (0, 512, 1, 0),
                                           (0, 512, 0, 1), (0, 0, 0, 0)):
        prepare()
        tile = 6143 if capture else 6142
        put(sym['_screencapt'], 'B', capture)
        put(sym['_screen_tilting'], 'i', int(bool(tilt)))
        put(p + 896, 'h', tilt)
        put(sym['_detail'], 'i', detail)
        put(sym['_sintable'], 'h', 0)
        put(sym['_sintable'] + 1024, 'h', 16384)
        for key, value in zip(('x1', 'y1', 'x2', 'y2'), (15, 20, 325, 198)):
            put(sym['_window' + key], 'i', value)
        for key in ('_startumost', '_startdmost'):
            put(sym[key], '320h', *([9] * 320))
        begin()
        cache = sym['_waloff'] + tile * 4
        lock = sym['_walock'] + tile
        image = sym['_picanm'] + tile * 4
        put(cache, 'i', cached)
        put(image, 'I', 0x12345678)
        if not cached:
            expect('allocache', cache, 16000 if capture else 102400, lock,
                   effect=lambda *_: put(cache, 'i', 1))

        def tile_lock(*args):
            require(val(lock, 'B') == (199 if capture else 255), 'View tile lock')

        if capture:
            expect('setviewtotile', tile, 100, 160, effect=tile_lock)
        else:
            expect('setviewtotile', tile, (320 if tilt else 200) >> (1 - detail),
                   320 >> (1 - detail), effect=tile_lock)
            expect('setaspect', 65536, 55555)
        slope(8, 200, -60)
        draw()
        expect('setviewback')
        if not capture:
            expect('rotatesprite', 160 << 16, 100 << 16, 131072 >> detail, tilt + 512, tile, 0,
                   0, 70, 15, 20, 325, 198, effect=tile_lock)
        finish()
        require(val(sym['_screencapt'], 'B') == 0 and val(lock, 'B') == 199 and
                val(image, 'I') == (0x12345678 if capture else 0x12000078), 'Released view tile')
        for key, value in (('_startumost', 1), ('_startdmost', 0)):
            edges = [9] * 320
            if tilt and not capture:
                width = 60 >> (1 - detail)
                right = 260 >> (1 - detail)
                edges[:width] = edges[right:right + width] = [value] * width
            require(get(sym[key], '320h') == tuple(edges), 'Tilted view clipping bounds')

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
        names = {'camera', 'fof', 'rooms'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous room-view unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'isolated room and camera calls passed')


if __name__ == '__main__':
    main()
