"""Check EPB animation timing, decoder calls and event order using only synthetic records."""
import argparse
import json
from pathlib import Path
import struct
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def packet(count):
    """One in-memory LPF page. Each record changes one byte in the output buffer."""
    page = bytearray(0xb00)
    struct.pack_into('<4sHHI', page, 0, b'LPF ', 256, 1, count)
    page[256:1280] = bytes((i * 67 + i // 4) & 255 for i in range(1024))
    records = [bytes(4) + bytes((1, i + 1, 0x80, 0, 0)) for i in range(count)]
    desc = struct.pack('<HHH', 0, count, sum(map(len, records)))
    page[1280:1286] = desc
    lengths = b''.join(struct.pack('<H', len(record)) for record in records)
    return bytes(page) + desc + bytes(2) + lengths + b''.join(records)


def check(target, objects, sections, rows, build):
    stubs = {
        'sound': 1, 'FX_StopAllSounds': 0, 'KB_FlushKeyboardQueue': 0, 'KB_KeyWaiting': 0,
        'kopen4load': 2, 'kfilelength': 1, 'allocache': 3, 'kread': 3, 'kclose': 1,
        'VBE_setPalette': 3, 'getpackets': 0, 'rotatesprite': 12, 'nextpage': 0,
        'memcpy': 3, 'Error': 2,
    }
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl={'Error'})

    def write(name, value):
        put(sym['_' + name], 'i', value)

    def read(name):
        return get(sym['_' + name], 'i')[0]

    # A tuple represents multiple events on the same frame. None stops all channels.
    endings = {
        1: {1: 91, 26: 295, 36: 296, 54: 158, 62: 297, 75: 298, 81: 299, 115: 300, 124: 301},
        2: {1: 308, 98: 38, 102: (158, 69), 124: 30, 134: 29, 158: 14},
    }
    cues = {
        5: ('logoanimsounds', {1: 244, 19: 14}),
        6: ('first4animsounds', {1: 363, 7: 365, 12: 364, 26: 366}),
        7: ('intro4animsounds', {1: 392, 12: 21, 18: 367, 34: 21}),
        8: ('endanimvol41', {3: 48, 35: 384}),
        9: ('intro42animsounds', {10: 368}),
        10: ('endanimvol42', {11: 48, 20: 384, 39: 385, 50: None}),
        11: ('endanimvol43', {1: 370, 40: (384, 48), 50: 393}),
    }

    def events(table, frame):
        value = table.get(frame, ())
        for event in value if isinstance(value, tuple) else (value,):
            if event is None:
                expect('FX_StopAllSounds')
            else:
                expect('sound', event)

    for volume in range(4):
        write('volume_number', volume)
        for frame in (-1, *range(160), 65537):
            events(endings.get(volume, {}), frame)
            call('endanimsounds', frame)
    for name, table in cues.values():
        for frame in (-1, *range(52), 65537):
            events(table, frame)
            call(name, frame)

    # No external files or devices. Run the real primary LPF decoder and check
    # its exact page copies, six-bit palette conversion and first output byte.
    filename, state = 0x450000, 0x460000
    source, pixels = state + 0x20992, state + 0x1068a
    put(filename, '10s', b'test.lpf')
    write('xdim', 640)
    write('ydim', 480)
    write('anim', 0)
    write('lastanimhack', -1)

    def copy(dest, src, count):
        put(dest, f'{count}s', get(src, f'{count}s')[0])

    def run(kind, volume, frames, step, *, allocate=True, abort=None, missing=False):
        tile = 6141 - kind
        lock = sym['_walock'] + tile
        image = sym['_waloff'] + tile * 4
        x, y = [sym[k] + tile * 2 for k in ('_tilesizx', '_tilesizy')]
        old = read('lastanimhack'), read('anim')
        put(lock - 1, '3B', 31, 32, 33)
        put(image, 'I', 0x12345678)
        put(pixels, '2B', 0xa1, 0xa2)
        write('volume_number', volume)
        write('totalclock', 113)
        write('ototalclock', -99)
        if kind not in (7, 9, 10, 11):
            expect('KB_FlushKeyboardQueue')
        expect('KB_KeyWaiting', result=int(abort == 0))
        if abort == 0:
            write('anim_started', 1)
            expect('FX_StopAllSounds')
        elif missing:
            expect('kopen4load', filename, 0, result=-1)
        if abort == 0 or missing:
            call('playanm', filename, kind)
            require(get(lock - 1, '3B') == (31, 32 if missing else 1, 33), 'Early exit lock')
            require((read('lastanimhack'), read('anim')) == old and not read('anim_started')
                    and read('ototalclock') == -99, 'Unexpected early exit state')
            return

        data = packet(frames)
        length = len(data)
        palette = bytes(value >> 2 if i % 4 != 3 else 0
                        for i, value in enumerate(data[256:1280]))

        def load(handle, addr, n):
            require(get(lock, 'B') == (219 + kind,) and read('lastanimhack') == tile,
                    'Cache lock during read')
            require(get(x, 'h') == (200,) and get(y, 'h') == (320,), 'Tile dimensions')
            put(addr, f'{n}s', data)

        def check_palette(start, count, addr):
            require(get(addr, '1024s') == (palette,), 'Palette channels or precision')

        def packets():
            write('totalclock', read('ototalclock'))

        def draw(*args):
            frame = (read('ototalclock') - 123) // step
            require(get(image, 'I') == (pixels,) and get(pixels, '2B') == (frame, 0xa2),
                    'Wrong frame source or decoder result')
            require(read('anim_started') and get(lock, 'B') == (219 + kind,), 'Premature release')

        expect('kopen4load', filename, 0, result=47)
        expect('kfilelength', 47, result=length)
        if allocate:
            expect('allocache', sym['_anim'], length + 0x20992, lock,
                   effect=lambda *_: write('anim', state))
        expect('kread', 47, source, length, result=length, effect=load)
        expect('kclose', 47)
        expect('memcpy', state + 2, source, 128, effect=copy, result=state + 2)
        expect('memcpy', state + 130, source + 1280, 1536, effect=copy, result=state + 130)
        expect('VBE_setPalette', 0, 256, sym['_tempbuf'], effect=check_palette)
        shown = 0
        for frame in range(1, frames):
            expect('KB_KeyWaiting', result=int(frame == abort))
            if frame == abort:
                break
            expect('getpackets', effect=packets)
            if frame == 1:
                expect('memcpy', state + 0x684, source + 0xb00, 6,
                       effect=copy, result=state + 0x684)
                expect('memcpy', state + 0x68a, source + 0xb08, length - 0xb08,
                       effect=copy, result=state + 0x68a)
            expect('rotatesprite', 0, 0, 65536, 512, tile, 0, 0, 94, 0, 0, 639, 479, effect=draw)
            expect('nextpage')
            if kind < 4:
                events(endings.get(volume, {}), frame)
            elif kind in cues:
                events(cues[kind][1], frame)
            shown += 1

        call('playanm', filename, kind, instruction_limit=500000)
        require(read('ototalclock') == 123 + shown * step, 'Frame wait deadline')
        require(read('totalclock') == (123 + (shown - 1) * step if shown else 113), 'Packet clock')
        require(read('anim') == state and read('lastanimhack') == tile and not read('anim_started'),
                'Final cache state')
        require(get(lock - 1, '3B') == (31, 1, 33), 'Final tile lock')
        require(get(image, 'I') == (pixels if shown else 0x12345678,), 'Final tile image')

    run(7, 2, 0, 0, abort=0)
    run(4, 1, 0, 0, missing=True)
    run(5, 1, 20, 9)
    run(5, 1, 20, 9, allocate=False, abort=2)
    write('anim', 0)
    run(5, 1, 20, 9, abort=1)
    run(6, 3, 27, 14)
    run(7, 2, 35, 18)
    run(8, 1, 36, 18)
    run(9, 1, 11, 10)
    run(10, 1, 51, 14)
    run(11, 3, 51, 10)
    run(4, 1, 3, 18)
    run(3, 2, 103, 10)
    run(2, 1, 27, 18)
    run(1, 0, 1, 10)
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
        names = {'animplay', 'animlib'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous animation unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'synthetic animation calls passed')


if __name__ == '__main__':
    main()
