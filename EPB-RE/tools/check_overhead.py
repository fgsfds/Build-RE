"""Run palto and drawoverheadmap with simulated VGA status and checked drawing calls."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    status = []

    def read_port(cpu, port, width, data):
        require(port == 0x3da and width == 1 and status, 'Unexpected simulated VGA read')
        return status.pop(0)

    stubs = {
        'setbrightness': 2, 'drawline256': 5, 'rotatesprite': 12,
        'dointerpolations': 1, 'restoreinterpolations': 0, 'clearview': 1, 'drawmapview': 4,
        'mini_text': 5, 'operatefta': 0, 'menus': 0,
    }
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs, read_port=read_port)

    def write(name, value, fmt='i'):
        put(sym['_' + name], fmt, value)

    def player(i):
        return sym['_ps'] + 1014 * i

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def wall(i):
        return sym['_wall'] + 32 * i

    def sector(i):
        return sym['_sector'] + 40 * i

    def tile(i, w, h, xoff=0, yoff=0):
        put(sym['_tilesizx'] + 2 * i, 'h', w)
        put(sym['_tilesizy'] + 2 * i, 'h', h)
        put(sym['_picanm'] + 4 * i + 1, 'bb', xoff, yoff)

    viewed, local = player(1), player(2)
    write('myconnectindex', 2, 'h')
    write('screenpeek', 1, 'h')
    write('brightness', 27)
    write('xdim', 320)
    write('ydim', 200)
    clip = (11, 12, 304, 180)
    for side, value in zip(('x1', 'y1', 'x2', 'y2'), clip):
        write('window' + side, value)

    # Source colors belong to the local player even while spectating.
    source = bytes((i * 37 + 5) & 255 for i in range(768))
    put(local + 997, 'I', 0x482000)
    put(viewed + 997, 'I', 0x483000)
    put(0x482000, '768s', source)
    colors = (6, 200, 49)

    def check_palette(amount):
        expected = bytes((value + ((colors[i % 3] - value) * amount >> 6)) & 255
                         for i, value in enumerate(source))

        def verify(brightness, palette):
            require(not status, 'Incomplete retrace wait')
            require(get(palette, '768s') == (expected,), 'Blended RGB triplets')
            require(get(0x482000, '768s') == (source,), 'Local palette overwritten')
        return verify

    for level, video, vga, wait in [(0, 1, 0, False), (64, 1, 1, True), (9, 2, 0, True),
                                    (127, 1, 2, False), (128 + 13, 1, 1, False),
                                    (128 + 64, 2, 0, False)]:
        write('vidoption', video, 'B')
        write('vgacompatible', vga, 'B')
        if wait:
            # Already in retrace, then out, then in again. Ignore the other bits.
            status.extend([8, 0x89, 0x80, 0x40, 0, 8])
        expect('setbrightness', 6, stack - 0x310, effect=check_palette(level & 127))
        call('palto', *colors, level)

    # displayrest supplies the viewed player's flash and bypasses the wait.
    write('show_help', 1, 'B')
    put(viewed + 628, 'i', 28)
    put(viewed + 1008, 'BBB', *colors)
    expect('setbrightness', 6, None, effect=check_palette(28))
    expect('rotatesprite', 0, 0, 65536, 0, 3280, 0, 0, 90, 0, 0, 319, 199)
    call('displayrest', 0)
    write('show_help', 0, 'B')
    write('restorepalette', 0, 'B')
    put(viewed + 628, 'i', 0)

    # With zoom 4 and the chosen sine values, each world unit maps to
    # one fixed-point line unit. The camera is intentionally off the origin.
    cx, cy = 320 << 11, 200 << 11
    eye = (100, -30, 4, 1536)

    def line(x1, y1, x2, y2, color=24, effect=None):
        expect('drawline256', cx + x1, cy + y1, cx + x2, cy + y2, color, effect=effect)

    write('yxaspect', 65536)
    write('connecthead', -1, 'h')
    write('numsectors', 3, 'h')
    put(sym['_sintable'] + 2 * 512, 'h', 16384)
    put(sym['_headspritesect'], 'hhh', -1, -1, -1)
    put(sector(0), 'hhii', 4, 1, -3, 15)
    put(wall(4), 'iihhh', 102, -29, 5, 7, 1)
    put(wall(5), 'ii', 97, -29)
    for visible, floor, near, far, drawn in [
            (0, 20, 1, 0, False), (1, 15, 1, 0, False), (1, 15, 16, 0, True),
            (1, 15, 0, 32, True), (1, 20, 1, 0, True), (3, 20, 1, 0, False)]:
        write('show2dsector', visible, 'B')
        put(sector(1) + 4, 'ii', -3, floor)
        put(wall(4) + 14, 'h', near)
        put(wall(7) + 14, 'h', far)
        if drawn:
            line(2, 1, -3, 1)
        call('drawoverheadmap', *eye)

    # Combining the two products before shifting yields Y coordinates
    # 1 and -1 here. Shifting each separately would yield 0 and -2.
    write('show2dsector', 1, 'B')
    write('yxaspect', 98304)
    put(sym['_sintable'] + 2 * 513, 'h', 16000)
    put(sym['_sintable'] + 2, 'h', 8000)
    line(0, 1, -2, -1)
    call('drawoverheadmap', 100, -30, 2, 1535)
    write('yxaspect', 65536)

    # A connected wall reuses the projected endpoint even if a draw
    # callback changes its coordinates. Empty textures are skipped.
    put(sector(0) + 2, 'h', 4)
    for i in range(4, 8):
        put(wall(i), 'iihhhhh', 100 + i, -30 - i, i + 1, -1, -1, 0, 10 + i)
    tile(14, 8, 9)
    tile(15, 2, 3)
    tile(16, 0, 1)
    tile(17, 1, 0)
    line(4, -4, 5, -5, effect=lambda *args: put(wall(5), 'ii', 400, 400))
    line(5, -5, 6, -6)
    call('drawoverheadmap', *eye)
    put(sector(0) + 2, 'h', 0)

    def chain(*indices):
        write('headspritesect', indices[0] if indices else -1, 'h')
        for i, j in zip(indices, (*indices[1:], -1)):
            put(sym['_nextspritesect'] + 2 * i, 'h', j)

    def place(i, flags, pic, dx, dy, angle=512):
        addr = sprite(i)
        put(addr, 'ii', 100 + dx, -30 + dy)
        put(addr + 12, 'Hh', flags, pic)
        put(addr + 20, 'BBbb', 4, 8, 1, -1)
        put(addr + 28, 'h', angle)

    # Index 5 starts out excluded. Drawing sprite 4 replaces that index
    # with half the tile width plus its signed X offset, here 4 - 2 + 1.
    # Sprite 3 is skipped and the previously excluded laser becomes visible.
    put(viewed + 832, 'h', 5)
    tile(2567, 8, 4, -2)
    place(4, 0x11, 2567, 10, 11)
    place(3, 0x11, 2567, 30, 17)
    place(5, 0x114, 2567, 20, 15)
    chain(5)
    call('drawoverheadmap', *eye)
    chain(4, 3, 5)
    line(7, 11, 15, 11, 234)
    line(15, 15, 23, 15, 71)
    call('drawoverheadmap', *eye)
    chain(3)
    line(27, 17, 35, 17, 234)
    call('drawoverheadmap', *eye)

    # Suppress hidden, unscaled and non-laser wall sprites.
    chain(4)
    for flags, pic, repeat in [(0x8011, 2567, 1), (0x11, 2567, 0), (0x11, 2566, 4),
                               (0x10, 2567, 4), (0x101, 2567, 4), (1, 2567, 4)]:
        place(4, flags, pic, 10, 11)
        put(sprite(4) + 20, 'B', repeat)
        call('drawoverheadmap', *eye)

    # Signed offsets from both the sprite and tile affect each corner.
    # Flipping one axis changes only one coordinate at this orientation.
    tile(12, 8, 6, 0, 2)
    for flip, right, top in [(0, 38, 15), (4, 38, 17), (8, 34, 15), (12, 34, 17)]:
        place(4, 0x21 | flip, 12, 30, 20, angle=0)
        left, bottom = right - 12, top + 8
        line(right, top, right, bottom, 234)
        line(right, bottom, left, bottom, 234)
        line(left, bottom, left, top, 234)
        line(left, top, right, top, 234)
        call('drawoverheadmap', *eye)
    chain()

    # Only co-op draws other players. In scroll mode even the centered
    # player disappears. The two icons exercise both bounds on zoom.
    put(local + 832, 'h', 8)
    write('connecthead', 1, 'h')
    put(sym['_connectpoint2'] + 2, 'hh', 2, -1)
    write('totalclock', 48)
    for p, i, velocity, depth, shade, palette in [
            (viewed, 5, 17, 12, -7, 3), (local, 8, 16, 400, 13, 11)]:
        place(i, 2, 26, 7, -2, angle=1)
        put(sprite(i) + 16, 'bB', shade, palette)
        put(sprite(i) + 21, 'B', 32)
        put(sprite(i) + 32, 'h', velocity)
        put(p + 936, 'B', 1)
        put(p + 540, 'i', -380)
        put(p + 604, 'i', -380 - depth * 256)
    for coop, scroll in [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1)]:
        write('scrollmode', scroll, 'B')
        write('coop', coop)
        if not scroll:
            expect('rotatesprite', cx << 4, cy << 4, 22528, 0, 1403, -7, 3, 1, *clip)
        if coop == 1:
            expect('rotatesprite', (cx + 7 * 128) << 4, (cy - 2 * 128) << 4, 131072,
                   513, 1400, 13, 11, 1, *clip)
        call('drawoverheadmap', 100, -30, 512, 1536)
    write('scrollmode', 0, 'B')
    write('coop', 0)
    put(viewed + 936, 'B', 0)
    expect('rotatesprite', cx << 4, cy << 4, 22000, 0, 1400, -7, 3, 1, *clip)
    call('drawoverheadmap', *eye)
    write('connecthead', -1, 'h')

    # A full map frame marks the sector, then the actual overlay sees it.
    write('show2dsector', 0, 'B')
    write('overhead_on', 2, 'B')
    write('camerasprite', -1, 'h')
    put(viewed, 'i', 4)
    put(viewed + 568, 'ii', 100, -30)
    put(viewed + 666, 'h', 1536)
    put(viewed + 670, 'h', 0)
    put(viewed + 798, 'h', -1)
    put(sector(0) + 2, 'h', 1)
    put(wall(5), 'ii', 105, -35)
    expect('dointerpolations', 0)
    expect('clearview', 0)
    expect('drawmapview', *eye)
    line(4, -4, 5, -5)
    expect('restoreinterpolations')
    expect('mini_text', 1, 188, sym['_volume_names'], 0, 26)
    expect('mini_text', 1, 194, sym['_level_names'], 0, 26)
    expect('rotatesprite', 47 << 16, 179 << 16, 65536, 0, 14, 0, 0, 0, 0, 0, 319, 199)
    expect('operatefta')
    expect('menus')
    call('displayrest', 0)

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
        names = {'frame', 'overhead'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous overhead unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'palette and map calls passed')


if __name__ == '__main__':
    main()
