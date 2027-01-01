"""Check both menu fonts, the slider, save slots and directory entries on synthetic data."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'toupper': 1, 'rotatesprite': 12, 'mini_text': 5, 'strcmp': 2, 'strcpy': 2,
             '_dos_findfirst': 3, '_dos_findnext': 1, 'memcpy': 3}
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs)
    address = 0x4a1000
    put(sym['_xdim'], 'I', 853)
    put(sym['_ydim'], 'I', 479)
    glyphs = dict(zip(b"-.',!?;:", (1014, 3002, 3022, 3003, 3004, 3005, 3006, 3007)))
    glyphs.update(zip(b'0123456789', range(1015, 1025)))
    glyphs.update(zip(b'ABCDEFGHIJKLMNOPQRSTUVWXYZ', range(1025, 1051)))
    widths = {tile: 3 + tile % 17 for tile in glyphs.values()}
    for tile, width in widths.items():
        put(sym['_tilesizx'] + 2 * tile, 'h', width)

    for start in (160, -7, 161):
        for text in (b'', b' ', b'Z9', b'08aAzZ', b':', b';', b"-.',!?;:",
                     b'  a   z ', b'@[]', b'\x01\x80\xff', b' A\0z', bytes(range(1, 128))):
            put(address, str(len(text) + 1) + 's', text + b'\0')
            x = start
            line = text.split(b'\0')[0]
            if start == 160:
                width = 0
                for ch in line:
                    if 97 <= ch <= 122:
                        expect('toupper', ch, result=ch-32)
                    # Both punctuation marks use the semicolon width during centering.
                    tile = glyphs.get(59 if ch == 58 else bytes([ch]).upper()[0])
                    width += 5 if tile is None else widths[tile] - 1
                if width:
                    x = (310 - width) // 2
            for ch in line:
                if 97 <= ch <= 122:
                    expect('toupper', ch, result=ch-32)
                tile = glyphs.get(bytes([ch]).upper()[0])
                if tile is None:
                    x += 5
                    continue
                expect('rotatesprite', x << 16, -3 << 16, 65536, 0, tile,
                       -37, 257, 26, 0, 0, 852, 478)
                x += widths[tile]
            result = call('menutext', start, 9, -37, 257, address, full=True)
            require(result == (x & 0xffffffff), 'menu text advance')
            require(get(address, str(len(text) + 1) + 's') == (text + b'\0',), 'menu input changed')

    # Unlike the first renderer, this one centers every input. Nonletters
    # in the width pass can use punctuation from the first byte.
    punctuation = dict(zip(b'-.,!?;:$', (1179, 3002, 3003, 3004, 3005, 3006,
                                        1327 if target == 'update' else 1326, 1320)))
    letters = dict(zip(b'ABCDEFGHIJKLMNOPQRSTUVWXYZ', range(1280, 1306)))
    digits = dict(zip(b'0123456789', range(1306, 1316)))
    glyphs = {**letters, **digits, **punctuation}
    widths = {tile: 2 + tile % 19 for tile in [0, *glyphs.values()]}
    for tile, width in widths.items():
        put(sym['_tilesizx'] + 2 * tile, 'h', width)

    for text in (b'', b'   ', b'9xA', b'8.9:0', b' A?', b'Z9$-', b'@1,', b'\x80\xff',
                 b'ABC\0D', bytes(range(1, 128)), *(bytes([ch]) + b'3@A ' for ch in punctuation)):
        put(address, str(len(text) + 1) + 's', text + b'\0')
        line = text.split(b'\0')[0]
        width = 0
        for ch in line:
            tile = letters.get(ch, punctuation.get(line[0], digits.get(ch, 0)))
            width += 1 if ch == 32 else widths[tile] + 1
        x = 31 - width // 2
        for ch in line:
            if ch == 32:
                x += 5
                continue
            tile = glyphs.get(ch, 0)
            expect('rotatesprite', x << 16, -5 << 16, 65536, 0, tile,
                   9, -2, 26, 0, 0, 852, 478)
            x += widths[tile] + 1
        result = call('menutextc', 31, 7, 9, -2, address, full=True)
        require(result == (x & 0xffffffff), 'centered menu text advance')
        require(get(address, str(len(text) + 1) + 's') == (text + b'\0',), 'label changed')

    # A direction can come from the arrows, keypad or mouse. Both keys
    # on that side clear together. Reverse mode swaps the decrement side.
    keys = (107, 75, 108, 77)
    for step in (4, -4):
        for value in (1, 62):
            for pressed, yaw, button, active in (
                    (1, 0, 0, 1), (2, 0, 0, 1), (4, 0, 0, 1), (8, 0, 0, 1),
                    (15, 0, 0, 1), (15, 0, 0, 0), (0, 257, 0, 1), (0, 257, 1, 1),
                    (0, -257, 1, 1), (0, 256, 1, 1), (0, -256, 1, 1)):
                put(address, 'hhh', 150, value, -151)
                put(sym['_buttonstat'], 'h', button)
                put(sym['_menu_yaw'], 'i', yaw)
                for n, key in enumerate(keys):
                    put(sym['_KB_KeyDown'] + key, 'B', pressed >> n & 1)
                left = (pressed & 3) or (button and yaw < -256)
                right = (pressed & 12) or (button and yaw > 256)
                down, up = (left, right) if step > 0 else (right, left)
                result = value
                if active and down:
                    result = max(0, result - abs(step))
                if active and up:
                    result = min(63 if step > 0 else 64, result + abs(step))
                x = -13 + (result + 1 if step > 0 else 65 - result)
                expect('rotatesprite', 9 << 16, -2 << 16, 65536, 0, 2489,
                       -1, 2, 10, 0, 0, 852, 478)
                expect('rotatesprite', x << 16, 2 << 16, 65536, 0, 2490,
                       -1, 2, 10, 0, 0, 852, 478)
                call('bar', -13, 3, address + 2, step, active, -1, 2)
                require(get(address, 'hhh') == (150, result, -151), 'slider position')
                state = sum(get(sym['_KB_KeyDown'] + key, 'B')[0] << n
                            for n, key in enumerate(keys))
                require(state == (0 if active else pressed), 'slider key consumption')

    for index in range(10):
        expect('rotatesprite', 251 << 16, (56 + 12 * index) << 16, 65536, 0,
               2495, 24, 0, 10, 0, 0, 852, 478)
    for x, y, angle, tile in ((22, 97, 0, 2496), (180, 97, 1024, 2496),
                              (99, 50, 512, 2494), (103, 144, 1536, 2494)):
        expect('rotatesprite', x << 16, y << 16, 65536, angle, tile, 24, 0, 10, 0, 0, 852, 478)
    for index in range(10):
        expect('mini_text', 224, 48 + 12 * index, sym['_savegame'] + 22 * index, 2, 26)
    call('dispnames')

    # Model only the DOS search buffer and the two string operations.
    # No path is opened. Test both search flags and failure exits.
    names = sym['_menuname']
    count = sym['_menunamecnt']
    record = stack - 12 - 288
    put(sym['_subdir_filter'], '5s', b'SUBD\0')
    put(sym['_all_files'], '4s', b'*.*\0')

    def copy_string(dst, src):
        text = get(src, '16s')[0].split(b'\0')[0] + b'\0'
        put(dst, str(len(text)) + 's', text)

    def found(name, attr):
        def fill(*args):
            put(record + 21, 'B', attr)
            put(record + 30, '13s', name)
        return fill

    for dirs in (False, True):
        for start, records in ((0, ()), (1, ((b'.', 16), (b'..', 16), (b'MAZE.MAP', 0),
                                              (b'BOX', 16))), (255, ((b'TEST', 16),))):
            mask = b'SUBD' if dirs else b'*.MAP'
            put(address, '6s', mask)
            put(count, 'B', start)
            put(names, '4352s', b'~' * 4352)
            expect('strcmp', address, sym['_subdir_filter'], result=0 if dirs else 1)
            if dirs:
                expect('strcpy', address, sym['_all_files'], effect=copy_string)
            expect('_dos_findfirst', address, 16 if dirs else 0, record,
                   result=0 if records else 2, effect=found(*records[0]) if records else None)
            result = bytearray(b'~' * 4352)
            pos = start
            for n, (name, attr) in enumerate(records):
                if name != b'.' and (not dirs or attr & 16):
                    base = 17 * pos
                    expect('strcpy', names + base, record + 30, effect=copy_string)
                    result[base:base + len(name) + 1] = name + b'\0'
                    result[base + 16] = int(dirs)
                    pos = (pos + 1) % 256
                last = n + 1 == len(records)
                expect('_dos_findnext', record, result=18 if last else 0,
                       effect=None if last else found(*records[n + 1]))
            status = call('getfilenames', address, full=True)
            require(status == (0 if records else 0xffffffff), 'file search result')
            require(get(address, '6s')[0].rstrip(b'\0') == (b'*.*' if dirs else mask), 'file mask')
            require(get(count, 'B') == (pos,) and get(names, '4352s')[0] == result, 'file entries')

    def copy_record(dst, src, size):
        require(size == 17, 'file record width')
        put(dst, '17s', get(src, '17s')[0])

    temp = stack - 24 - 20
    for items in ((), (b'TEST',), (b'AB', b'A', b'ABC', b'\x80', b'Z', b'A')):
        entries = [name.ljust(16, b'\0') + bytes([n]) for n, name in enumerate(items)]
        put(count, 'B', len(items))
        put(names, '119s', b''.join(entries))
        for i in range(1, len(items)):
            for j in range(i):
                if entries[i][:16] < entries[j][:16]:
                    a, b = names + 17 * i, names + 17 * j
                    expect('memcpy', temp, a, 17, effect=copy_record)
                    expect('memcpy', a, b, 17, effect=copy_record)
                    expect('memcpy', b, temp, 17, effect=copy_record)
                    entries[i], entries[j] = entries[j], entries[i]
        call('sortfilenames')
        require(get(names, '119s')[0] == b''.join(entries).ljust(119, b'\0'), 'file sort')
        require(get(count, 'B') == (len(items),), 'file count')
    return len(calls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path)
    parser.add_argument('--build', type=Path, default=Path('work/restoration-build'))
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies.resolve()))
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
    units = {row['name']: row for row in registrations()}
    for target, info in versions.items():
        rows = [units['menutxtu' if target == 'update' else 'menutext']]
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'menu calls passed')


if __name__ == '__main__':
    main()
