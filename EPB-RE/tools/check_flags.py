"""Exercise team displays and flag capture with the production tile renderer."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    update = target == 'update'
    stubs = {'setup_teams': 0, 'integer_abs': 1, 'rotatesprite': 12, 'tag_number': 4,
             'scan_sound_sprites': 0}
    if update:
        stubs.update(deletesprite=1, match_message=1)
    else:
        stubs['gameexit'] = 1
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def slot(team, i):
        return sym['_' + team] + i * (44 if update else 16)

    def write(name, value):
        put(sym['_' + name], 'i', value)

    def read(name):
        return get(sym['_' + name], 'i')[0]

    player = sym['_ps'] + 2 * 1014
    home = (3000, -1300)
    away = (-900, 2500)
    clip = (3, 5, 621, 467)
    scores = (11, 22, 33, 44, 55)
    home_tiles = (532, 0x23c, 0x33c, 0x93c, 0xa3c, 0xb3c, 0xc3c, 0xd3c)
    away_tiles = (0, 0x23a, 0x33a, 0x93a, 0xa3a, 0xb3a, 0xc3a, 0xd3a)
    icons = (33, 33, 32, 32, 30, 34, 34, 31)
    put(sym['_myconnectindex'], 'h', 2)
    put(sym['_my_index'], 'h', 3)
    put(sym['_player_sectors'] + 3 * 1014, 'h', 7)
    put(sym['_sectors'] + 7 * 40 + 29, 'B', 135)
    for side, value in zip(('x1', 'y1', 'x2', 'y2'), clip):
        write('window_' + side, value)

    def reset():
        write('game_mode', 1)
        write('deleted', 0)
        write('needs_teams', 0)
        write('panel_x', 17)
        write('panel_y', -4)
        put(player + 532, 'ii', 0, 0)
        put(player + 930, 'BB', 6, 91)
        put(sym['_results'], '5i', *scores)
        for name, (x, y) in [('home', home), ('away', away)]:
            write(name + '_x', x)
            write(name + '_y', y)
        if update:
            put(sym['_numplayers'], 'h', 1)
            write('blink_state', 0)
            write('blink_timer', 5)
            write('panel_col', 97)
        for i in range(8):
            # Keep the owner's tile and the slot's sprite at distinct
            # addresses. A lookup uses the low word of the owner ID.
            for team, base, tile in [('home', 100, home_tiles[i]), ('away', 300, away_tiles[i])]:
                actor = sprite(base + 100 + i)
                put(actor, 'ii', 0, 0)
                put(actor + 17, 'B', 73)
                put(sprite(base + i) + 14, 'h', tile)
                put(slot(team, i), 'Iii', actor, int(i not in (0, 6)), 65536 + base + i)
            if update:
                put(slot('home', i) + 16, 'i', home_tiles[i])
                put(slot('home', i) + 40, 'i', int(i == 0))
                put(sym['_team_icon'] + i * 4, 'i', 65536 + 40 + i)

    def draw(x, tile, splat=False):
        if not splat:
            expect('integer_abs', -2, result=2)
        expect('rotatesprite', x << 16, -4 << 16, 131072 if splat else 32768,
               1024, tile, 0, 135, 6, *clip)

    def frame(capture=None, blink=0, start=17):
        final = {'player': (1011, 622, 33, 44, 55), 'home': (1011, 622, 33, 44, 55),
                 'away': (11, 22, 633, 44, 55), None: scores}[capture]

        def message(value):
            # Only the update's lost-flag message precedes score credit.
            before = scores if update and capture == 'away' else final
            require(get(sym['_results'], '5i') == before and get(player + 930, 'B') == (6,),
                    'Score and player state at message')

        for i in range(8):
            x = start + 30 * i
            draw(x, 40 + i if update else icons[i])
            if update and i == 0:
                draw(x, 11 + blink)
            elif i in (0, 6):
                draw(x, 635, splat=True)
                if update:
                    expect('deletesprite', 65536 + 100 + i)
            if not update or i != 6:
                expect('tag_number', x, 11, i + 1, 0)
            if (capture == 'player' and i == 0 or capture == 'home' and i == 1 or
                    capture == 'away' and i == 3):
                if update:
                    expect('match_message', 498 if capture == 'away' else 499, effect=message)
                else:
                    expect('gameexit', sym['_finish'], effect=message)

        def scan():
            require(read('panel_x') == 50 and (not update or read('panel_col') == 80),
                    'Reset panel before sprite scan')

        expect('scan_sound_sprites', effect=scan)
        call('show_teams')
        require(get(sym['_results'], '5i') == final
                and get(player + 930, 'BB') == (1 if update and capture else 6, 91)
                and get(slot('home', 0) + 4, 'i') == (int(update),), 'Match result')
        for i in range(1, 8):
            require(get(sprite(200 + i) + 17, 'B') == (0,)
                    and get(sprite(400 + i) + 17, 'B') == (2,), 'Team palettes')

    reset()
    write('game_mode', 0)
    write('deleted', 1)
    write('needs_teams', 1)
    call('show_teams')
    require(read('panel_x') == 17 and (not update or read('blink_timer') == 6),
            'Skip after deleted sprites')
    write('deleted', 0)
    if update:
        put(sym['_numplayers'], 'h', 2)
        call('show_teams')
        require(read('blink_timer') == 0 and read('blink_state') == 1, 'Blink before skip')
        put(sym['_numplayers'], 'h', 1)
    expect('setup_teams')
    frame(blink=1)
    if update:
        write('blink_timer', 6)
        write('needs_teams', 0)
        frame(start=50)
        require(read('blink_state') == read('blink_timer') == 0, 'Second blink transition')

    # Unknown home tiles disappear in retail. The update keeps the
    # icon and paints a splat. A tile with only the low word matching
    # a known ID must also take the update's default branch.
    reset()
    for i in range(8):
        put(sprite(100 + i) + 14, 'h', 0)
        put(sprite(300 + i) + 14, 'h', 0)
        if update:
            put(slot('home', i) + 16, 'i', 0x1023c)
            put(slot('home', i) + 40, 'i', 0)
            draw(17 + 30 * i, 40 + i)
            draw(17 + 30 * i, 635, splat=True)
    expect('scan_sound_sprites')
    call('show_teams')
    require(get(sprite(201) + 17, 'B') == (73,), 'Unknown tile leaves palette intact')

    for side, address, flag, radius in [('player', player + 532, away, 150 if update else 100),
                                        ('home', sprite(201), away, 350 if update else 100),
                                        ('away', sprite(403), home, 350 if update else 100)]:
        # Retail's away test accepts the quadrant beyond both positive
        # edges, even a point far outside the flag square.
        points = [(radius, radius, True), (-radius, -radius, True),
                  (radius + 1, radius, False), (-radius, -radius - 1, False),
                  (radius, radius + 1, False), (-radius - 1, -radius, False)]
        if side == 'away' and not update:
            points = [(100, 100, True), (1000, 2000, True), (99, 101, False),
                      (100, 99, False), (-100, -100, False), (0, 0, False)]
        for dx, dy, hit in points:
            reset()
            put(address, 'ii', flag[0] + dx, flag[1] + dy)
            frame(side if hit else None)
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
        names = {'flags' if target == 'retail-1.0' else 'flagsu', 'hudtiles'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous flag unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'flag and display calls passed')


if __name__ == '__main__':
    main()
