"""Check level entry with synthetic maps, deterministic clocks and intercepted engine calls."""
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
        'palto': 4, 'vscrn': 0, 'clearview': 1, 'nextpage': 0, 'KB_FlushKeyboardQueue': 0,
        'rotatesprite': 12, 'FX_StopAllSounds': 0, 'clearsoundlocks': 0, 'FX_SetReverb': 1,
        'wrap_strlen': 1, 'loadboard': 6, 'sprintf': 3, 'gameexit': 1,
        'prelevel': 1, 'alignwarpelevators': 0, 'resetpspritevars': 1, 'cacheit': 0,
        'playmusic': 1, 'opendemowrite': 0, 'resetweapons': 1, 'resetinventory': 1,
        'setpal': 1, 'flushperms': 0, 'flushpackets': 0, 'waitforeverybody': 0,
        'drawbackground': 0, 'displayrooms': 2, 'clearfrags': 0, 'resettimevars': 0,
    }
    stubs.update({'tag_line': 5, 'getch': 0} if update else {'menutext': 5})
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl=('sprintf',))

    def write(name, value, fmt='i'):
        put(sym['_' + name], fmt, value)

    def read(name, fmt='i'):
        return get(sym['_' + name], fmt)[0]

    def player(i):
        return sym['_ps'] + i * 1014

    local = 5
    p = player(local)
    write('myconnectindex', local, 'h')
    write('xdim', 640)
    write('ydim', 480)

    def front(record, draw):
        # Advance only at scripted calls. The first page lands exactly
        # on the initial deadline. Only a moving deadline gets page two.
        start = 0x10001
        if update:
            write('totalclock', start)
        if not update and record == 2:
            expect('clearview', 0)
            expect('palto', 0, 0, 0, 0)
            expect('rotatesprite', 160 << 16, 100 << 16, 65536, 0, 3281, 0, 0, 74, 0, 0, 639, 479)
            expect('menutext', 160, 105, 0, 0, sym['_loading_text'])
            expect('nextpage')
            return
        for i in range(0, 63, 7):
            expect('palto', 0, 0, 0, i)
        expect('vscrn')
        expect('clearview', 0, effect=(lambda _: write('totalclock', start + 400))
               if update and not draw else None)
        if update:
            if draw:
                for now, after in [(start, start + 400), (start + 400, start + 402)]:
                    expect('vscrn')
                    expect('clearview', 0)
                    expect('rotatesprite', 160 << 16, 100 << 16, 65536, now << 4,
                           3813, 0, 0, 10, 0, 0, 639, 479)
                    expect('tag_line', 280, 185, 0, 0, sym['_loading_text'])
                    expect('nextpage', effect=lambda t=after: write('totalclock', t))
            expect('vscrn')
            expect('clearview', 0)
        expect('nextpage')
        for i in range(63, 0, -7):
            expect('palto', 0, 0, 0, i)
        expect('KB_FlushKeyboardQueue')

    for record in (0, 2):
        write('recstat', record)
        write('screen_size', 0x12085)
        put(p + 997, 'I', 0)
        front(record, record == 2)
        call('dofrontscreens')
        require(read('screen_size') == 0x12085 and get(p + 997, 'I') == (sym['_palette'],),
                'Front screen state')

    # Check every byte, including the end of the 256 x 16 input FIFO.
    # The lag and sync-head arrays are adjacent in both releases.
    fields = ('syncvaltail', 'syncvaltottail', 'mymaxlag', 'otherminlag', 'movefifoplc',
              'movefifosendplc', 'fakemovefifoplc', 'avgfvel', 'avgsvel', 'avgavel', 'avghorz',
              'avgbits')
    buffers = {'myminlag': 64, 'syncvalhead': 64, 'movefifoend': 64, 'loc': 10, 'sync': 160,
               'inputfifo': 40960}
    for name in fields:
        write(name, 321)
    write('bufferjitter', -4)
    write('syncstat', 191, 'B')
    for name, n in buffers.items():
        put(sym['_' + name], f'{n}s', b'\x47' * n)
    fifo = sym['_inputfifo']
    put(fifo - 1, 'B', 57)
    put(fifo + 40960, 'B', 76)
    call('clearfifo')
    require(not any(map(read, fields)) and read('bufferjitter') == 1 and
            read('syncstat', 'B') == 0, 'Lag, sync or motion reset')
    for name, n in buffers.items():
        require(read(name, f'{n}s') == bytes(n), 'FIFO reset for ' + name)
    require(get(fifo - 1, 'B') == (57,) and get(fifo + 40960, 'B') == (76,), 'FIFO guard bytes')

    def prediction():
        require(all(read('my' + key) == read('omy' + key) == value
                    for key, value in zip('xyz', (80031, -90043, 279177))), 'Local coordinates')
        require(not any(read('my' + key + 'vel') for key in 'xyz'), 'Prediction velocity')
        for key, value in [('ang', 1027), ('horiz', -123), ('horizoff', -921)]:
            require(read('my' + key, 'h') == read('omy' + key, 'h') == value, 'Local ' + key)
        require(read('mycursectnum', 'h') == 3 and read('myjumpingcounter', 'h') == -723,
                'Local sector or jump counter')
        for key, value in [('jumpingtoggle', 191), ('onground', 209), ('hardlanding', 231),
                           ('returntocenter', 251)]:
            require(read('my' + key, 'B') == value, 'Local ' + key)

    put(p + 532, 'iiii', 80031, -90043, 279177, 0x1ff85)
    for offset, value in [(664, 1027), (670, 3), (792, -921), (804, -723)]:
        put(p + offset, 'h', value)
    for offset, value in [(934, 191), (936, 209), (1005, 231), (1013, 251)]:
        put(p + offset, 'B', value)
    for axis in 'xyz':
        write('my' + axis + 'vel', -700)
    call('resetmys')
    prediction()

    # Use a distinct name pointer and table slot. Probe the stack copy
    # at the loader boundary, before the function discards its locals.
    write('volume_number', 1)
    write('level_number', 4)
    filename = sym['_level_file_names'] + 15 * 128
    map_ptr = 0x530000
    write('map_name', map_ptr)
    put(map_ptr, '10s', b'ACTIVE')
    put(filename, '128s', b'TABLE-MAP')
    starts = [player(0) + n for n in (532, 536, 540, 664, 670)]
    keys = ('respawn_monsters', 'respawn_items', 'respawn_inventory', 'monsters_off',
            'coop', 'marker', 'ffire')
    order = [2, 5, 9, 14]
    pistol = 9 if update else 6
    floors = (859, 1082, 200, 201)
    write('connecthead', order[0], 'h')
    for n, i in enumerate(order):
        put(sym['_connectpoint2'] + 2 * i, 'h', (order[1:] + [-1])[n])
        put(player(i) + 832, 'h', 80 + n)
        put(sym['_sprite'] + 44 * (80 + n) + 24, 'h', 32 + n)
        put(sym['_sector'] + 40 * (32 + n) + 24, 'h', floors[n])

    class MissingBoard(Exception):
        pass

    def stop(message):
        raise MissingBoard

    def loading(*args):
        require(get(stack - 20 - 260, '11s') == (b'TABLE-MAP\xff\0',), 'Marked stack copy')
        require(read('screen_size') == -7, 'Short screen-size restore')

    for mode, pending, record, gm, demo, fail in [
            (4, 1, 1, 4, True, False), (8, 2, 0, 4, False, False),
            (32, 1, 1, 4, False, False), (34, 1, 2, 2, False, False),
            (2, 0, 2, 91, False, False), (0, 0, 0, 91, False, False),
            (4, 1, 1, 4, False, True)]:
        write('recstat', 2)
        write('m_recstat', pending)
        write('screen_size', 65529)
        for i, key in enumerate(keys):
            write('m_' + key, 13 + i)
            write(key, -1)
        put(p + 930, 'B', 91)
        put(p + 836, 'h', 781)
        for i in order:
            base = player(i)
            put(base + 979 + pistol, 'B', 7)
            for pos in (678 + 2 * pistol, 786, 820):
                put(base + pos, 'h', 174)
        for key in ('everyothertime', 'cachedebug', 'automapping', 'restorepalette'):
            write(key, 46, 'B')
        write('global_random', 765, 'h')
        # The counter is 32-bit. Entry narrows the loop index to a short.
        write('numinterpolations', 0x10003)
        put(sym['_curipos'], 'III', 0x520000, 0x520008, 0x520004)
        put(0x520000, 'iii', 944, -21, 7833)
        put(sym['_bakipos'], 'iiii', 0, 0, 0, -777)
        put(sym['_playerquitflag'], '17s', b'\x02' * 17)
        put(sym['_gotpic'], '769s', b'\x78' * 769)
        write('movefifoplc', 16)
        write('myx', -100)
        expect('FX_StopAllSounds')
        expect('clearsoundlocks')
        expect('FX_SetReverb', 0)
        front(record, False)
        expect('vscrn')
        expect('wrap_strlen', filename, result=9)
        expect('loadboard', map_ptr, *starts, effect=loading, result=-1 if fail else 0)
        if fail:
            expect('sprintf', sym['_tempbuf'], sym['_map_error'], filename)
            if update:
                expect('getch')
            expect('gameexit', sym['_tempbuf'], effect=stop)
            try:
                call('enterlevel', mode)
            except MissingBoard:
                require(read('gotpic', 'B') == 120, 'Failed board cleared tile state')
                continue
            raise ValueError('Missing board exit')
        expect('prelevel', mode)
        expect('alignwarpelevators')
        expect('resetpspritevars', mode)
        expect('cacheit')
        expect('playmusic', sym['_level_music'])
        if demo:
            expect('opendemowrite')
        for i in order[:3]:
            expect('resetweapons', i)
            expect('resetinventory', i)
        expect('palto', 0, 0, 0, 0)
        expect('setpal', p)
        expect('flushperms')
        expect('flushpackets')
        expect('waitforeverybody')
        expect('palto', 0, 0, 0, 0)
        expect('vscrn')
        expect('clearview', 0)
        expect('drawbackground')
        expect('displayrooms', local, 65536)
        expect('clearfrags')
        expect('resettimevars')
        call('enterlevel', mode)
        require(read('recstat') == record and get(p + 930, 'B') == (gm,), 'Recording or mode')
        require(all(read(key) == 13 + i for i, key in enumerate(keys)), 'Pending settings')
        require(read('gotpic', '769s') == bytes(768) + b'\x78', 'Visible tile mask')
        require(read('playerquitflag', '17s') == b'\x01' * 16 + b'\x02', 'Player flags')
        require(get(p + 836, 'h') == (0,) and get(p + 997, 'I') == (sym['_palette'],),
                'Camera and palette')
        require(get(sym['_bakipos'], 'iiii') == (944, 7833, -21, -777), 'Interpolation snapshot')
        require(read('last_level', 'h') == 5 and read('restorepalette', 'B') == 1,
                'Level or palette request')
        require(not any(read(key, 'B') for key in ('cachedebug', 'automapping', 'everyothertime'))
                and read('global_random', 'h') == read('movefifoplc') == 0, 'Entry resets')
        for n, i in enumerate(order):
            base = player(i)
            require(get(base + 979 + pistol, 'B') == (0 if n < 3 else 7,), 'Pistol ownership')
            for pos in (678 + 2 * pistol, 786, 820):
                require(get(base + pos, 'h') == (0 if n < 3 else 174,), 'Hazard start')
        prediction()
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
        name = 'entryu' if target == 'update' else 'entry'
        row, = [r for r in registrations() if target in r['targets'] and r['name'] == name]
        print(target, check(target, info['objects'], layout[target], [row], args.build),
              'level-entry returns and one missing board passed')


if __name__ == '__main__':
    main()
