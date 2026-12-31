"""Exercise displayrest and the linked team, cloud, camera, quote and interpolation code."""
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
        'palto': 4, 'setbrightness': 2, 'rotatesprite': 12, 'gameexit': 1, 'vscrn': 0,
        'displayweapon': 1, 'display_panel': 2, 'displaymasks': 1, 'draw_scaled_tile': 6,
        'scan_sound_sprites': 0, 'clearview': 1, 'drawmapview': 4, 'drawoverheadmap': 4,
        'mini_text': 5, 'FX_StopAllSounds': 0, 'clearsoundlocks': 0, 'intomenusounds': 0,
        'cmenu': 1, 'typemode': 0, 'menus': 0, 'menutext': 5, 'coords': 1, 'tics': 0,
    }
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    def write(name, value, fmt='i'):
        put(sym['_' + name], fmt, value)

    def read(name, fmt='i'):
        return get(sym['_' + name], fmt)[0]

    def player(index):
        return sym['_ps'] + index * 1014

    viewed, local = player(1), player(2)
    clip = (3, 6, 617, 454)
    full = (0, 0, 639, 479)
    write('myconnectindex', 2, 'h')
    write('xdim', 640)
    write('ydim', 480)
    for side, value in zip(('x1', 'y1', 'x2', 'y2'), clip):
        write('window' + side, value)

    def reset():
        for name in ('restorepalette', 'escape_pressed', 'show_help', 'scrollmode',
                     'overhead_on', 'last_tile_lock', 'ready2send'):
            write(name, 0, 'B')
        for name in ('current_menu', 'recstat', 'screen_size', 'crosshair', 'coords_enabled',
                     'tickrate', 'game_mode', 'cloudtotalclock', 'numinterpolations',
                     'quotebotgoal'):
            write(name, 0)
        write('screenpeek', 1, 'h')
        write('numplayers', 1, 'h')
        write('pause_on', 0, 'h')
        write('camerasprite', -1, 'h')
        write('multimode', 1)
        write('deleted', 1)
        write('totalclock', 32)
        write('ototalclock', 73)
        write('cameraclock', 51)
        write('cameradist', 121)
        write('show2dsector', 0, 'I')
        for p in (viewed, local):
            put(p, 'i', 151)
            put(p + 528, 'i', 0)
            put(p + 628, 'i', 0)
            put(p + 670, 'hh', 9, -13)
            put(p + 798, 'h', -1)
            put(p + 836, 'h', 0)
            put(p + 930, 'B', 0)

    def tile(x, y, pic, flags=0, angle=0, bounds=full):
        expect('rotatesprite', x << 16, y << 16, 65536, angle, pic, 0, 0, flags, *bounds)

    def weapon(index=1, masks=True, teams=False):
        expect('displayweapon', index)
        if teams:
            if update:
                for i in range(8):
                    put(sym['_home'] + 44 * i + 16, 'i', 532)
                    put(sym['_team_icon'] + 4 * i, 'i', 51 + i)
                    expect('draw_scaled_tile', 17, 0, 51 + i, 0, 4, -2)
            expect('scan_sound_sprites')
        # EDX carries the second coordinate across the real team call.
        expect('display_panel', 270, 150)
        if masks:
            expect('displaymasks', index)

    def camera():
        tile(24, 33, 2482, 2, 0, clip)
        tile(294, 34, 2483, 2, 0, clip)
        tile(22, 163, 2483, 6, 512, clip)
        tile(300, 163, 2483, 2, 512, clip)

    # A flash takes precedence over a pending restore. With an obstruction,
    # restore once, then use the green fade. Help bypasses the sector scan.
    reset()
    write('show_help', 1, 'B')
    write('brightness', 27)
    write('restorepalette', 1, 'B')
    put(viewed + 628, 'i', 19)
    put(viewed + 997, 'I', 0x482000)
    put(viewed + 1008, 'BBB', 17, 85, 209)
    expect('palto', 17, 85, 209, 147)
    tile(0, 0, 3280, 90)
    call('displayrest', 0)
    require(read('restorepalette', 'B') == 1, 'Palette restore requested')
    put(viewed + 528, 'i', 11)
    write('show_help', 2, 'B')
    expect('setbrightness', 6, 0x482000)
    tile(0, 0, 2445, 90)
    call('displayrest', 0)
    require(read('restorepalette', 'B') == 0, 'Palette restored once')
    expect('palto', 0, 64, 0, 133)
    tile(0, 0, 2445, 90)
    call('displayrest', 0)
    require(read('show2dsector') == 0 and read('quotebotgoal') == 0, 'Help bypass')

    # gameexit normally terminates. A returning stub exposes the instructions
    # following the call without running the DOS shutdown or exit code.
    for players, record, resumes in [(1, 0, True), (2, 0, False), (1, 2, False)]:
        reset()
        write('show_help', 1, 'B')
        write('escape_pressed', 1, 'B')
        write('multimode', players)
        write('recstat', record)
        tile(0, 0, 3280, 90)
        expect('gameexit', sym['_empty'])
        expect('vscrn')
        call('displayrest', 0)
        require(not read('escape_pressed', 'B') and not read('show_help', 'B')
                and read('ready2send', 'B') == resumes
                and read('totalclock') == (73 if resumes else 32), 'Help exit path')

    # Test each side of the portal, the tag exclusion and the strict height check.
    reset()
    write('game_mode', 1)
    write('panel_x', 17)
    write('crosshair', 1)
    write('pause_on', 1, 'h')
    write('coords_enabled', 1)
    write('tickrate', 1)
    sector = sym['_sector']
    wall = sym['_wall']
    put(sector + 9 * 40, 'hh', 5, 8)
    for i, (next_sector, near, far, tag, floor) in enumerate([
            (-1, 0, 0, 0, 3), (10, 1, 0, 0, 3), (11, 0, 16, 0, 3),
            (12, 0, 0, 32767, 3), (13, 0, 0, 0, 2), (14, 0, 0, 0, 1),
            (15, 2, 8, 0, 3), (24, 0, 0, 0, 3)]):
        put(wall + (5 + i) * 32 + 10, 'hhh', 50 + i, next_sector, near)
        put(wall + (50 + i) * 32 + 14, 'h', far)
        if next_sector >= 0:
            put(sector + next_sector * 40 + 4, 'ii', 2, floor)
            put(sector + next_sector * 40 + 34, 'h', tag)
    write('show2dsector', 4)
    weapon(teams=True)
    tile(47, 179, 14)
    tile(167, 100, 2523, 3, 0, clip)
    expect('menus')
    expect('menutext', 160, 100, 0, 0, sym['_game_paused'])
    expect('coords', 1)
    expect('tics')
    call('displayrest', 0)
    require(read('show2dsector') == (4 | 1 << 9 | 1 << 15 | 1 << 24), 'Visible neighbors')
    require(read('panel_x') == 50 and read('cloudtotalclock') == 38
            and read('quotebotgoal') == 192, 'Team, cloud and quote handoff')
    put(sector + 9 * 40 + 2, 'h', 0)

    # The camera overlay and crosshair read different players here.
    reset()
    put(viewed + 798, 'h', 4)
    write('crosshair', 1)
    camera()
    tile(47, 179, 14)
    tile(167, 100, 2523, 3, 0, clip)
    expect('menus')
    call('displayrest', 0)
    require(read('cloudtotalclock') == 38, 'Camera still moves clouds')
    reset()
    write('camerasprite', 4, 'h')
    write('crosshair', 1)
    tile(47, 179, 14)
    expect('menus')
    call('displayrest', 0)
    require(read('cloudtotalclock') == 0, 'Camera sprite bypass')
    reset()
    put(viewed + 836, 'h', 1)
    weapon(masks=False)
    tile(47, 179, 14)
    expect('menus')
    call('displayrest', 0)

    # The real interpolation routines temporarily alter a world position.
    # Observe it inside the draw callback, and again after the restore.
    world_pos = 0x482000
    for origin, mode, ratio, expected, position, size in [
            ('player', 1, -1, -50, (100, -120, 2040), 0),
            ('player', 2, 32768, 50, (-1, 0, 2050), 1),
            ('player', 2, 65537, 150, (-101, 120, 2060), 0),
            ('local', 2, 32768, 50, (-2147483648, 350, -2), 1),
            ('single', 1, 32768, 50, (-1, 0, 2050), 0),
            ('remote', 2, 32768, 50, (-1, 0, 2050), 0),
            ('camera', 1, 32768, 50, (100, -120, 2040), 0),
            ('scroll', 2, 32768, 50, (26, 7, 65536), 1)]:
        reset()
        write('screen_size', size)
        write('volume_number', 2)
        write('level_number', 7)
        write('overhead_on', mode, 'B')
        write('crosshair', 1)
        write('escape_pressed', 1, 'B')
        write('numinterpolations', 1)
        write('curipos', world_pos)
        write('oldipos', -50)
        put(world_pos, 'i', 150)
        write('numplayers', 2 if origin in ('local', 'remote') else 1, 'h')
        index = 2 if origin in ('local', 'single') else 1
        write('screenpeek', index, 'h')
        p = player(index)
        put(p + 568, 'ii', 100, -120)
        put(p + 532, 'ii', -101, 120)
        put(p + 664, 'hh', 12, 2040)
        write('omyx', 0x7ffffff0)
        write('myx', -0x7ffffff0)
        write('omyy', 340)
        write('myy', 360)
        write('omyang', 4, 'h')
        write('myang', 2040, 'h')
        if origin == 'camera':
            put(p + 798, 'h', 4)
            camera()
        elif mode == 1:
            weapon(index)
        if origin == 'scroll':
            write('scrollmode', 1, 'B')
            write('folavel', 19)
            write('folfvel', 12)
            write('fola', 65534)
            write('folx', 20)
            write('foly', 10)
            put(sym['_sintable'] + 512 * 2, 'h', 8192)
            put(sym['_sintable'] + 1024 * 2, 'h', -4096)

        def during_map(*args):
            require(get(world_pos, 'i') == (expected,), origin + ' interpolation')

        x, y, angle = position
        if mode == 2:
            expect('clearview', 0)
            expect('drawmapview', x, y, 151, angle, effect=during_map)
        # The second renderer takes the signed low word of the map angle.
        expect('drawoverheadmap', x, y, 151, (angle + 32768) % 65536 - 32768, effect=during_map)
        if mode == 2:
            line = 147 if size else 182
            expect('mini_text', 1, line + 6, sym['_volume_names'] + 2 * 33, 0, 26)
            expect('mini_text', 1, line + 12, sym['_level_names'] + 29 * 33, 0, 26)
        tile(47, 179, 14)
        expect('menus')
        call('displayrest', ratio)
        require(get(world_pos, 'i') == (150,) and read('bakipos') == 150, 'World restored')
        require(read('escape_pressed', 'B') and read('cloudtotalclock') == (38 if mode == 1 else 0),
                'Map key and cloud handling')
        if origin == 'scroll':
            require((read('folx'), read('foly'), read('fola')) == position, 'Panning')

    # Escape acts on the local player even while looking through another player.
    for gm, players, record, menu in [(4, 1, 0, 500), (0, 1, 0, 0), (4, 2, 0, 500), (4, 1, 2, 500)]:
        reset()
        put(local + 930, 'B', gm)
        write('multimode', players)
        write('recstat', record)
        write('escape_pressed', 1, 'B')
        write('ready2send', 1, 'B')
        write('pause_on', 1, 'h')
        write('coords_enabled', 1)
        weapon()
        tile(47, 179, 14)
        expect('FX_StopAllSounds')
        expect('clearsoundlocks')
        expect('intomenusounds')
        expect('cmenu', menu)
        expect('menus')
        expect('coords', 2)
        call('displayrest', 0)
        require(not read('escape_pressed', 'B') and read('screenpeek', 'h') == 2
                and read('ready2send', 'B') == (players > 1 or record == 2)
                and get(local + 930, 'B') == (gm | 1,) and not get(viewed + 930, 'B')[0],
                'Enter local menu')

    for menu, players, record, closed, resumes in [
            (50, 1, 0, True, True), (51, 1, 0, False, False),
            (50, 2, 0, True, False), (50, 1, 2, True, False)]:
        reset()
        write('current_menu', menu)
        write('multimode', players)
        write('recstat', record)
        write('escape_pressed', 1, 'B')
        put(local + 930, 'B', 5)
        weapon()
        tile(47, 179, 14)
        if closed:
            expect('vscrn')
        expect('menus')
        call('displayrest', 0)
        require(read('escape_pressed', 'B') == int(not closed)
                and get(local + 930, 'B') == (4 if closed else 5,)
                and read('last_tile_lock', 'B') == (199 if closed else 0), 'Menu cutoff')
        require(read('ready2send', 'B') == resumes and read('totalclock') == (73 if resumes else 32)
                and read('cameraclock') == (73 if resumes else 51)
                and read('cameradist') == (65536 if resumes else 121), 'Resume clocks')

    for typing in (True, False):
        reset()
        put(local + 930, 'B', 16 if typing else 0)
        put(local + 798, 'h', -1 if typing else 5)
        write('escape_pressed', 1, 'B')
        write('crosshair', 1)
        weapon()
        tile(47, 179, 14)
        if typing:
            tile(167, 100, 2523, 3, 0, clip)
        expect('typemode' if typing else 'menus')
        call('displayrest', 0)
        require(read('escape_pressed', 'B') and read('screenpeek', 'h') == 1
                and read('quotebotgoal') == (184 if typing else 192), 'Blocked Escape')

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
        names = {'frame', 'clouds', 'effects', 'quotes'}
        names.update(('combat', 'flags') if target == 'retail-1.0' else ('combatu', 'flagsu'))
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous frame unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'display calls passed')


if __name__ == '__main__':
    main()
