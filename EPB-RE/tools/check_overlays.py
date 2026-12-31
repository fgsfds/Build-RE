"""Exercise player overlays in memory with intercepted drawing calls and synthetic records."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'rotatesprite': 12, 'integer_abs': 1, 'displayweapon': 1, 'show_teams': 0,
        'moveclouds': 0, 'operatefta': 0, 'menus': 0,
    }
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    index = 2
    p = sym['_ps'] + index * 1014
    actor = sym['_sprite'] + 44 * 9
    floor = sym['_sector'] + 40 * 7 + 29
    full = (0, 0, 639, 479)
    clip = (9, 7, 623, 455)
    put(sym['_screenpeek'], 'h', index)
    put(sym['_myconnectindex'], 'h', 1)
    put(sym['_xdim'], 'i', 640)
    put(sym['_ydim'], 'i', 480)
    for side, value in zip(('x1', 'y1', 'x2', 'y2'), clip):
        put(sym['_window' + side], 'i', value)
    put(p + 670, 'hh', 7, -37)
    put(p + 832, 'h', 9)
    put(actor + 42, 'h', 100)
    put(floor, 'B', 139)
    put(p + 544, 'i', 93)
    put(p + 792, 'h', -4)
    put(p + 1004, 'BB', 114, 3)
    put(sym['_sync'] + index * 10, 'bb', -17, 15)

    # Reproduce the four short tables outside the compiled overlay span.
    knee = (0, -8, -16, -32, -64, -84, -108, -108, -108, -72, -32, -8)
    hand = (0, -8, -16, -32, -64, -84, *([-108] * 10), -96, -72, -64, -32, -16)
    put(sym['_knee_table'], '12h', *knee)
    put(sym['_knuckle_table'], '11h', 0, 1, 2, 2, 3, 3, 3, 2, 2, 1, 0)
    for name in ('tip', 'access'):
        put(sym['_' + name + '_table'], '21h', *hand)

    def sine(i, value):
        put(sym['_sintable'] + 2 * (i & 2047), 'h', value)

    def draw(x, y, tile, shade, pal, *, angle=0, zoom=65536, flags=2, box=clip):
        expect('rotatesprite', x << 16, y << 16, zoom, angle, tile, shade, pal, flags, *box)

    def animate(name, expected, shade=-13):
        result = call('animate' + name, shade, index)
        require(result & 255 == expected, name + ' return byte')

    # Signed angular velocity, independent x/y arrays and full-screen clipping.
    put(p + 524, 'ii', 2, 0)
    call('displayloogie', index)
    put(p + 12, 'ii', -21, 41)
    put(p + 268, 'ii', 5, -7)
    put(p + 528, 'i', 5)
    sine(5 << 5, -8192)
    sine(6 << 5, 2048)
    sine(5 << 6, -2048)
    sine(6 << 6, 4096)
    draw(-6, 185, 1637, 0, 0, angle=0, zoom=6656, box=full)
    draw(62, 173, 1637, 0, 0, angle=192, zoom=6912, box=full)
    call('displayloogie', index)
    put(p + 528, 'i', 0)

    # Two different low zoom constants, the high clamp and the phase ceiling.
    for phase in (-1, 0):
        put(p + 840, 'h', phase)
        animate('fist', 0)
    for phase, wave, zoom, palette in [(1, 6154, 40920, 0), (2, 6155, 40290, 1),
                                        (16, -6270, 90612, 0), (33, 0, 65536, 0)]:
        put(p + 840, 'h', phase)
        put(actor + 17, 'B', palette)
        step = min(phase, 32)
        sine(512 + (step << 6), wave)
        sine((6 + step) << 7, -1536)
        draw(220 - step, 195, 1640, -257, palette or 139, zoom=zoom, box=full)
        animate('fist', 1, shade=-257)

    # The real draw_pal_tile receives a narrowed shade. The knee alone
    # falls back to the player's palette when the floor palette is zero.
    for frame in (0, 12):
        put(p + 808, 'h', frame)
        animate('knee', 0)
    for frame, sprite_pal, floor_pal, expected in [(1, 1, 139, 1), (6, 0, 0, 114), (11, 2, 215, 215)]:
        put(actor + 17, 'B', sprite_pal)
        put(floor, 'B', floor_pal)
        put(p + 808, 'h', frame)
        draw(122 + (knee[frame] >> 2), 254 + knee[frame], 2521, -1, expected,
             angle=1024, flags=6)
        animate('knee', 1, shade=-257)
    put(actor + 42, 'h', 0)
    animate('knee', 0)
    put(actor + 42, 'h', 100)

    # Both images clear the counter, then take the zero branch even when
    # a live sprite and a positive knuckle phase were supplied.
    for phase in (0, 2, 20):
        put(p + 1001, '3B', 71, phase, 82)
        animate('knuckles', 0)
        require(get(p + 1001, '3B') == (71, 0, 82), 'Knuckle reset or neighbor overwrite')

    put(floor, 'B', 139)
    put(actor + 17, 'B', 0)
    animate('tip', 0)
    animate('access', 0)
    put(sym['_sprite'] + 44 * 17 + 17, 'B', 224)
    for frame in (1, 3, 10, 11, 16, 20):
        put(p + 790, 'h', frame)
        put(p + 810, 'h', frame)
        put(p + 818, 'h', 17 if frame & 1 else -1)
        draw(187, 214 + (hand[frame] >> 1), 2577 if frame <= 10 else 2576, -13, 139)
        animate('tip', 1)
        early = frame <= 10
        draw(187 + (hand[frame] >> 2), 240 + hand[frame],
             2568 if early else 2563 + (frame >> 3), -13, 224 if frame & 1 else 0,
             angle=1024 if early else 0, flags=6 if early else 2)
        animate('access', 1)
    # Equal table contents have distinct addresses. Changing the tip sample
    # must leave the access animation alone.
    put(sym['_tip_table'] + 40, 'h', -6)
    draw(187, 211, 2576, -13, 139)
    animate('tip', 1)
    draw(183, 224, 2565, -13, 0)
    animate('access', 1)
    put(actor + 42, 'h', -1)
    animate('access', 0)
    put(actor + 42, 'h', 100)

    def masks(y, palette):
        draw(43, y, 2581, 0, palette, flags=18)
        draw(277, y, 2581, 0, palette, flags=22, angle=1024)

    put(sym['_tilesizy'] + 2581 * 2, 'h', 79)
    call('displaymasks', index)
    put(p + 974, 'B', 1)
    for size, y, palette in [(4, 121, 1), (5, 113, 0)]:
        put(sym['_screen_size'], 'i', size)
        put(actor + 17, 'B', palette)
        masks(y, palette or 139)
        call('displaymasks', index)

    # Real displayrest, panel, HUD and mask entries share screenpeek.
    put(sym['_panel_period'], 'I', 5)
    put(sym['_camerasprite'], 'h', -1)
    put(p + 798, 'h', -1)
    expect('displayweapon', index)
    expect('show_teams')
    expect('integer_abs', -2, result=2)
    draw(290, 160, 652, 0, 139, zoom=32768)
    masks(113, 139)
    expect('moveclouds')
    draw(47, 179, 14, 0, 0, flags=0, box=full)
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
        names = {'playeru' if target == 'update' else 'player', 'frame', 'overlays', 'hudtiles'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous overlay unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'overlay calls passed')


if __name__ == '__main__':
    main()
