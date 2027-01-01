"""Exercise premap and all sixteen team and save menu entries on synthetic data."""
import argparse
import json
from pathlib import Path
import struct
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'menutextc': 5, 'tag_number': 4, 'getangle': 2, 'rotatesprite': 12,
             'fopen': 2, 'fwrite': 4, 'fclose': 1, 'kopen4load': 2, 'kclose': 1,
             'kdfread': 4, 'FTA': 2, 'allocache': 3}
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs)
    team, reserve, preview = sym['_starting_roster'], sym['_reserve_members'], sym['_roster_rows']
    members = team + 136
    player = sym['_ps'] + 2 * 1014
    put(sym['_myconnectindex'], 'h', 2)
    for slot in range(18):
        text = 0x480000 + 16 * slot
        put(text, '10s', f'M{slot:02}'.encode())
        put(sym['_member_names'] + 4 * slot, 'I', text)
        for j in range(6):
            put(sym[f'_stat{j}'] + 4 * slot, 'i', 70000 * j + 3 * slot - 7)
    call('init_roster', 2)
    require(get(player + 652, 'I') == (team,) and get(team, 'ii') == (9000, 0),
            'Initial team and gun inventory')

    # All eight slots get 62-byte rectangles, but only four preview
    # rows and four reserve rows are drawn. Preserve every member byte.
    put(preview - 1, '498s', b'!' * 498)
    call('setup_roster_rows', 0, -8, 20)
    expected = bytearray(b'!')
    for j in range(8):
        y = 20 + j * 15
        expected += struct.pack('<4i', -8, y, 292, y + 10)
        expected += get(members + 46 * j, '46s')[0]
    require(get(preview - 1, '498s')[0] == expected + b'!', 'Packed roster rectangles')

    def draw(base, stride, count, extra=False):
        columns = [(55, 22), (95, 26), (150, 42), (208, 38)]
        if extra:
            columns.append((255, 30))
        for j in range(count):
            at, y = base + j * stride, 51 + 8 * j
            expect('menutextc', 7, y, 0, 0, at)
            for x, off in columns:
                expect('tag_number', 7 + x, y, get(at + off, 'i')[0], 0)

    draw(preview + 16, 62, 4)
    call('draw_roster_rows', 17, 7, 51)
    draw(members, 46, 8)
    require(call('draw_roster', 7, 51, 0, full=True) == 1, 'Draw roster')
    draw(reserve, 46, 4, True)
    require(call('draw_reserves', 7, 51, full=True) == 1, 'Draw reserves')

    def supplies(x, y):
        expect('menutextc', x, y, 0, 0, sym['_surplus_paint'])
        expect('tag_number', x + 50, y, 1234, 0)
        expect('menutextc', x, y + 8, 0, 0, sym['_surplus_air'])
        expect('tag_number', x + 50, y + 8, 5678, 0)

    put(team + 8, 'ii', 1234, 5678)
    supplies(30, 17)
    call('draw_surplus', 0, 30, 17)
    expect('menutextc', 20, 164, 0, 0, sym['_no_guns'])
    supplies(130, 184)
    call('draw_guns', 20, 164)
    # The balance check precedes the capacity check. A rejected
    # purchase leaves the entire team untouched.
    put(team + 16, '120s', b'Z' * 120)
    expected = bytearray(get(team, '504s')[0])
    guns = (0, 1, 2, 3, 99, 2, 0, 1, 3)
    for j, gun in enumerate(guns):
        require(call('buy_gun', gun, 1000, full=True) == 1, 'Buy gun')
        struct.pack_into('<ii', expected, 0, 8000 - 1000 * j, j + 1)
        struct.pack_into('<i', expected, 16 + 12 * j, gun)
        require(get(team, '504s')[0] == expected, 'Gun stride and balance')
    for cost, result in [(1, -1), (0, -2)]:
        require(call('buy_gun', 3, cost, full=True) == (result & 0xffffffff), 'Purchase rejection')
        require(get(team, '504s')[0] == expected, 'Rejected gun changed team')
    for j, gun in enumerate(g for g in guns if g < 4):
        key = ('exc', 'p68', 'pgp', 'vm68')[gun]
        expect('menutextc', 20 + 90 * (j // 2), 164 + 8 * (j % 2), 0, 0, sym['_gun_' + key])
    supplies(130, 174)
    call('draw_guns', 20, 164)

    # Pointer identity selects a row. The two adjustments cap only
    # the upper bound and preserve the other five stats.
    for addr, result in [(members, 1), (members + 7 * 46, 1), (members + 1, -1), (reserve, -1)]:
        require(call('find_member', 0, addr, 511, full=True) == (result & 0xffffffff),
                'Membership test')
    for column, offset in ((2, 26), (0, 22)):
        call(f'reset_stat{column}', 0)
        for j in range(8):
            struct.pack_into('<i', expected, 136 + 46 * j + offset, 100)
        require(get(team, '504s')[0] == expected, 'Reset column')
        for n, delta, value in ((7, -17, 83), (7, 18, 100), (0, -127, -27)):
            result = call(f'adjust_stat{column}', 0, members + 46 * n, delta, full=True)
            struct.pack_into('<i', expected, 136 + 46 * n + offset, value)
            require(result == 1 and get(team, '504s')[0] == expected, 'Adjust stat')
        result = call(f'adjust_stat{column}', 0, reserve, 17, full=True)
        require(result == 0xffffffff and get(team, '504s')[0] == expected, 'Non-member adjustment')

    for menu in (0, 32767, 0x14800, -5):
        put(sym['_lastprobey'], 'h', 86)
        put(sym['_menu_label'], 'I', 0x1234)
        call('cmenu', menu)
        require(get(sym['_lastprobey'], 'h') == (-1,) and
                get(sym['_current_menu'], 'i') == (((menu + 32768) & 0xffff) - 32768,) and
                get(sym['_menu_label'], 'I') == (sym['_menu_empty'],), 'Menu change')
    for stream in (0, 0x490100):
        expect('fopen', 0x490000, sym['_write_binary'], result=stream)
        if stream:
            expect('fwrite', 0x490200, 0x10203, 1, stream)
            expect('fclose', stream)
        call('savetemp', 0x490000, 0x490200, 0x10203)

    put(sym['_connecthead'], 'h', -1)
    call('getangplayers', 2)
    put(sym['_connecthead'], 'h', 3)
    put(sym['_xdim'], 'i', 800)
    put(sym['_ydim'], 'i', 600)
    put(player + 532, 'ii', 90000, -50000)
    put(player + 664, 'h', 117)
    table = [((i * 307) & 32767) - 16384 for i in range(2048)]
    put(sym['_sintable'], '2048h', *table)
    for i, successor in [(3, 2), (2, 0), (0, -1)]:
        put(sym['_connectpoint2'] + i * 2, 'h', successor)
    for i, angle in [(3, 1900), (0, 31)]:
        other = sym['_ps'] + i * 1014
        put(other + 532, 'ii', i - 5000, i + 600)
        put(other + 1004, 'B', 250 + i)
        expect('getangle', i - 95000, i + 50600, result=angle)
        a = 117 + angle - 1024
        x = 320 + (table[(a + 512) & 2047] >> 7)
        y = 320 - (table[a & 2047] >> 8)
        scale = abs(table[((a >> 1) + 768) & 2047] << 2)
        expect('rotatesprite', x << 15, y << 15, scale, 0, 532, 0, 250 + i,
               0, 0, 0, 799, 599)
    call('getangplayers', 2)

    # Simulate all file and cache traffic. The version and player count
    # precede 19 bytes of text and the map and skill fields.
    tile = 6141
    lock, handle = sym['_walock'] + tile, sym['_waloff'] + 4 * tile
    sx, sy = sym['_tilesizx'] + tile * 2, sym['_tilesizy'] + tile * 2
    name, text = sym['_save_name'], sym['_tempbuf']
    args = (0x4a0000, 0x4a0004, 0x4a0008, 0x4a000c)
    pixels = 0x4b0000

    def read(dest, value):
        expect('kdfread', dest, 4, 1, 18, effect=lambda *_: put(dest, 'i', value))

    for slot, version, cached in [(0, None, False), (3, 116, False), (5, 117, False), (9, 117, True)]:
        put(name, '10s', b'game?.sav')
        put(lock, 'B', 19)
        put(handle, 'I', pixels if cached else 0)
        put(sx, 'h', 8)
        put(sy, 'h', 7)
        put(args[0], '4i', 0, 0, 0, 0)
        expect('kopen4load', name, 0, result=-1 if version is None else 18)
        if version is not None:
            read(stack - 24, version)
            if version != 117:
                expect('FTA', 114, player)
            else:
                read(args[3], 4)
                expect('kdfread', text, 19, 1, 18)
                for ptr, value in zip(args, (2, 8, 3)):
                    read(ptr, value)
                if not cached:
                    expect('allocache', handle, 16000, lock, effect=lambda *_: put(handle, 'I', pixels))
                expect('kdfread', pixels, 160, 100, 18)
            expect('kclose', 18)
        result = call('loadpheader', slot, *args, full=True)
        require(get(name, '10s') == (f'game{slot}.sav\0'.encode(),), 'Slot filename')
        require(get(lock, 'B')[0] == (19 if version is None else 255), 'Preview lock')
        require(result == (0xffffffff if version is None else int(version != 117)), 'Header status')
        require(get(args[0], '4i') == ((2, 8, 3, 4) if version == 117 else (0, 0, 0, 0)),
                'Saved map fields')
        require((get(sx, 'h')[0], get(sy, 'h')[0]) == ((100, 160) if version == 117 else (8, 7)),
                'Rotated preview dimensions')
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
        rows = [units['teammenu'], units['premapu' if target == 'update' else 'premap']]
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'team menu calls passed')


if __name__ == '__main__':
    main()
