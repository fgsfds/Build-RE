"""Exercise the bonus screens and the update's actor loop with synthetic game state."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'palto': 4, 'setview': 4, 'clearview': 1, 'nextpage': 0, 'flushperms': 0,
        'FX_StopAllSounds': 0, 'FX_SetReverb': 1, 'clearsoundlocks': 0, 'sound': 1,
        'MUSIC_StopSong': 0, 'KB_KeyWaiting': 0, 'KB_FlushKeyboardQueue': 0,
        'getpackets': 0, 'playanm': 2, 'rotatesprite': 12, 'menutext': 5, 'game_text': 5,
        'mini_text': 5, 'sprintf': 5, 'sendscore': 1, 'screencapture': 2, 'rand': 0,
    }
    if target == 'update':
        stubs.update(deletesprite=1, findplayer=2, execute=3)
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl=('sprintf',))
    player = sym['_ps']
    score = sym['_score_text']
    clock = sym['_totalclock']
    key = sym['_KB_KeyDown'] + 88

    def fade(steps):
        for k in steps:
            expect('palto', 0, 0, 0, k)

    def view():
        expect('setview', 0, 0, 319, 199)

    def clear():
        expect('clearview', 0)
        expect('nextpage')

    def stop():
        expect('FX_StopAllSounds')
        expect('clearsoundlocks')

    def flush():
        expect('KB_FlushKeyboardQueue')

    def wait():
        expect('KB_KeyWaiting', result=1)

    def sprite(tile, x=0, y=0, flags=218, shade=0, effect=None):
        expect('rotatesprite', x << 16, y << 16, 65536, 0, tile, shade, 0, flags,
               0, 0, 319, 199, effect=effect)

    def text(x, y, addr, shade=0):
        expect('game_text', x, y, addr, shade, 26)

    def format_score(name, *values):
        # Only the supplied variadic arguments are significant.
        expect('sprintf', score, sym['_' + name], *values, *([None] * (3 - len(values))))

    def start():
        fade(range(0, 64, 7))
        view()
        clear()
        expect('flushperms')
        stop()
        expect('FX_SetReverb', 0)

    def summary():
        flush()
        expect('MUSIC_StopSong')
        stop()

    put(sym['_xdim'], 'i', 320)
    put(sym['_ydim'], 'i', 200)
    put(sym['_numplayers'], 'h', 1)
    put(sym['_eog'], 'B', 1)
    put(sym['_multimode'], 'i', 2)
    put(sym['_last_level'], 'h', 1)
    start()
    summary()
    call('dobonus', 1)

    # Supply just one motion record and one breathing record. At tick
    # 405 the seventh motion slot also matches the first breathing row.
    put(sym['_bonus_motion'], '5i', 0, 20, 2001, 12, 31)
    put(sym['_bonus_breath'], '5i', 0, 20, 2002, 16, 22)
    for volume in range(4):
        put(sym['_volume_number'], 'i', volume)
        start()
        if volume == 0:
            expect('clearview', 0)
            sprite(3260, 0, 50)
            expect('nextpage')
            fade(range(63, -1, -1))
            flush()
            expect('clearview', 0)
            sprite(3260, 0, 50, effect=lambda *_: put(clock, 'i', 405))
            sprite(2001, 12, 31)
            sprite(2002, 16, 22)
            expect('getpackets')
            expect('nextpage')
            wait()
        if volume == 1:
            expect('MUSIC_StopSong')
            clear()
            expect('playanm', sym['_bonus_cinema2'], 1)
            flush()
            clear()
            expect('sound', 14)
        if volume < 2:
            fade(range(64))
            if volume == 1:
                view()
            flush()
            sprite(3292 + volume, flags=90)
            expect('nextpage')
            fade(range(63, 0, -1))
            wait()
            fade(range(64))
            if volume == 0:
                expect('MUSIC_StopSong')
                stop()
        elif volume == 2:
            expect('MUSIC_StopSong')
            clear()
            fade(range(63, -1, -1))
            expect('playanm', sym['_bonus_cinema3'], 2)
            flush()
            expect('getpackets', effect=lambda: put(clock, 'i', 201))
            clear()
            stop()
            expect('playanm', sym['_bonus_logo'], 3)
            for sound in range(289, 294):
                expect('KB_KeyWaiting')
                expect('sound', sound)
            flush()
            wait()
            stop()
            flush()
            expect('clearview', 0)
        else:
            view()
            expect('MUSIC_StopSong')
            clear()
            flush()
            for i, mode in enumerate((8, 10, 11), 1):
                expect('playanm', sym[f'_bonus_end{i}'], mode)
                clear()
            stop()
            expect('sound', 288)
            flush()
            fade([63])
            expect('clearview', 0)
            for i, y in enumerate((60, 76, 92, 118, 134), 1):
                expect('menutext', 160, y, 0, 0, sym[f'_bonus_fans{i}'])
            expect('nextpage')
            fade(range(63, 0, -3))
            flush()
            wait()
            fade(range(0, 64, 3))
            clear()
            expect('playanm', sym['_bonus_team'], 4)
            flush()
            wait()
            clear()
            fade([63])
            stop()
            flush()
        summary()
        call('dobonus', 0)
        require(get(player + 997, 'I') == (sym['_palette'],), 'Palette restore')
        require(get(clock, 'i') == (0,), 'Clock reset')

    # Two players, one negative row total, one positive. Each diagonal
    # uses the self counter. The host sends the raw matrix entries.
    put(sym['_volume_number'], 'i', 0)
    put(sym['_playerswhenstarted'], 'B', 2)
    put(sym['_music_enabled'], 'i', 1)
    put(key, 'B', 1)
    start()
    summary()
    expect('sound', 249)
    sprite(2456, flags=90, shade=16)
    sprite(2499, 160, 34, 10)
    sprite(2503, 260, 36, 10)
    text(160, 60, sym['_bonus_totals'])
    text(160, 68, sym['_level_names'])
    text(160, 165, sym['_bonus_continue'])

    def mini(x, y, addr, tint):
        expect('mini_text', x, y, addr, tint, 154)

    mini(23, 80, sym['_bonus_names'], 8)
    for i in range(2):
        format_score('bonus_kills_fmt', i + 1)
        mini(92 + i * 23, 80, score, 3)
    for i, frags in enumerate(((0, 1), (6, 0))):
        y = 90 + 7 * i
        put(player + 1014 * i + 716, 'h', 2)
        put(player + 1014 * i + 1004, 'B', i + 8)
        put(sym['_frags'] + i * 32, '2h', *frags)
        format_score('decimal_fmt', i + 1)
        mini(30, y, score, 0)
        mini(38, y, sym['_player_names'] + 32 * i, i + 8)
        for j, frag in enumerate(frags):
            format_score('bonus_kills_fmt', 2 if i == j else frag)
            mini(92 + 23 * j, y, score, 2 if i == j else 0)
            format_score('bonus_stats_fmt', i + 1, j + 1, frag)
            expect('sendscore', score)
        format_score('bonus_kills_fmt', (-1, 4)[i])
        mini(285, y, score, 2)
    for i, total in enumerate((8, 3)):
        format_score('bonus_kills_fmt', total)
        mini(92 + 23 * i, 152, score, 2)
    mini(45, 152, sym['_bonus_deaths'], 8)
    expect('nextpage')
    fade(range(63, -1, -7))
    flush()
    expect('KB_KeyWaiting')
    expect('getpackets')
    wait()
    expect('screencapture', sym['_capture_template'], 0)
    call('dobonus', 1)
    require(get(key, 'B') == (0,), 'Cleared F12')

    # Skip the delay with a key, exercise the six closing frames and all
    # four speech slots. A page flip leaves the end-of-level mode.
    put(sym['_playerswhenstarted'], 'B', 1)
    put(sym['_multimode'], 'i', 1)
    put(sym['_music_device'], 'i', 13)
    put(sym['_eog'], 'B', 0)
    put(sym['_volume_number'], 'i', 1)
    put(player + 612, 'i', 26 * 125)
    put(sym['_partime'] + 44, 'i', 26 * 63)
    put(sym['_designertime'] + 44, 'i', 26 * 91)
    put(player + 1006, '2B', 6, 2)
    put(player + 1011, '2B', 9, 3)

    def headings():
        expect('menutext', 160, 14, 0, 0, sym['_level_names'] + 33 * 11)
        expect('menutext', 160, 30, 0, 0, sym['_bonus_completed'])
        text(160, 192, sym['_bonus_continue'], 16)

    def results(first):
        headings()
        for y, name in ((68, 'time'), (78, 'par'), (87, 'designer')):
            text(10, y, sym['_bonus_' + name])
        if first:
            expect('sound', 14)
        for y, minutes, seconds in ((69, 2, 5), (78, 1, 3), (87, 1, 31)):
            format_score('bonus_time_fmt', minutes, seconds)
            text(151, y, score)
        text(10, 103, sym['_bonus_killed'])
        text(10, 112, sym['_bonus_left'])
        if first:
            expect('sound', 244)
            expect('sound', 14)
        format_score('bonus_count_fmt', 3)
        text(150, 102, score)
        format_score('bonus_count_fmt', 6)
        text(150, 112, score)
        text(10, 129, sym['_bonus_found'])
        text(10, 139, sym['_bonus_missed'])
        if first:
            expect('sound', 14)
        format_score('bonus_count_fmt', 2)
        text(150, 129, score)
        format_score('bonus_percent_fmt', 33)
        format_score('bonus_count_fmt', 4)
        text(150, 139, score)

    for choice, frame in enumerate((0, 0, 0, 0, 1, 2, 3, 4, 5, 6)):
        put(player + 930, 'B', 8)
        start()
        summary()
        sprite(3245)
        headings()
        expect('nextpage')
        flush()
        fade(range(63, -1, -1))
        sprite(3245, effect=lambda *_: put(clock, 'i', 780))
        results(True)
        wait()
        closing = next(t for t in range(1000000001, 1000000320) if (t >> 4) % 15 == frame)

        def next_frame():
            require(get(clock, 'i') == (1000000000,), 'Key advances to last frames')
            put(clock, 'i', closing)

        expect('nextpage', effect=next_frame)
        sprite(3245)
        if frame == 0:
            expect('sound', 169)
            expect('rand', result=choice)
            expect('sound', (195, 196, 197, 199)[choice])
        if frame < 6:
            sprite(3249 if frame in (2, 3) else 3248, 199, 31)
        results(False)
        expect('KB_KeyWaiting')
        expect('nextpage', effect=lambda: put(player + 930, 'B', 0))
        call('dobonus', 0)
    require(len(calls) == 16, 'Bonus call count')

    if target == 'update':
        sprites = sym['_sprite']
        hits = sym['_hittype']
        # Zero width, negative and out-of-range sectors all remove a
        # sprite. Both valid sector limits copy all three coordinates.
        valid = {2, 4095}
        for i, sector in ((0, 1), (1, -1), (2, 0), (4094, 1024), (4095, 1023)):
            put(sprites + 44 * i, '3i', i, 31, -46)
            put(sprites + 44 * i + 20, 'B', int(i != 0))
            put(sprites + 44 * i + 24, 'h', sector)
        for i in range(4096):
            if i not in valid:
                expect('deletesprite', i)
            expect('findplayer', sprites + 44 * i, stack - 20, result=i % 8,
                   effect=lambda s, ptr: put(ptr, 'i', s - sprites + 1))
            expect('execute', i, i % 8, i * 44 + 1)
        call('moveactors', instruction_limit=300000)
        for i in range(4096):
            coords = (i, 31, -46) if i in valid else (0, 0, 0)
            require(get(hits + 71 * i + 35, '3i') == coords, f'Position {i}')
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
        names = {'bonus', 'moveactu'} if target == 'update' else {'bonus'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous bonus or actor units')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'bonus and actor calls passed')


if __name__ == '__main__':
    main()
