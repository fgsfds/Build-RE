"""Run the camera, glass, controls and launcher file routines in memory."""
import argparse
import json
from pathlib import Path
import struct
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check_effects(link):
    stubs = {'rotatesprite': 12, 'krand': 0, 'EGS': 13, 'updatesector': 3, 'stream_format': 3}
    sym, put, get, expect, call, stack, calls = link({'effects', 'control', 'rtprint'}, stubs)

    # Link the actual MACT flag writer. Poison 53 eight-byte records to
    # distinguish every flag write from a zero-initialized field.
    flags = sym['_CONTROL_Flags']
    put(flags, '424s', b'\xff' * 424)
    call('SetupGameButtons')
    require(get(flags, '52Q') == (256,) * 52 and get(flags + 416, 'Q') == (2**64 - 1,),
            '52 used, inactive non-toggle actions')

    # printf is the CRT stack-call adapter. Check the downstream stream
    # arguments, including its pointer to the first unused argument.
    require(sym['printf_'] == sym['print_output_'], 'Linked printf adapter')

    def print_args(stream, fmt, args):
        require(get(args, 'I') == (stack,), 'Calibration prompt varargs pointer')

    for name, message in (('CenterCenter', 'joystick_center'), ('UpperLeft', 'joystick_upper_left'),
                          ('LowerRight', 'joystick_lower_right'), ('CenterThrottle', 'throttle_center'),
                          ('CenterRudder', 'rudder_center')):
        expect('stream_format', sym['_standard_output'], sym['_' + message], None, effect=print_args)
        call(name)

    window = (-10, 3, 635, 491)
    for field, value in zip(('x1', 'y1', 'x2', 'y2'), window):
        put(sym['_window' + field], 'i', value)

    def draw(x, y, angle, tile, bits):
        expect('rotatesprite', x << 16, y << 16, 65536, angle, tile, 0, 0, bits, *window)

    for tick in (0, 8, 16, 24, 0xffffffff):
        put(sym['_totalclock'], 'I', tick)
        require(call('GetTime', full=True) == tick, '32-bit camera clock')
        state = sym['_hittype'] + 3 * 71 + 47
        put(state, 'i', 0)
        draw(24, 33, 0, 2482, 2)
        draw(294, 34, 0, 2483, 2)
        draw(22, 163, 512, 2483, 6)
        draw(300, 163, 512, 2483, 2)
        if tick & 16:
            draw(46, 32, 0, 2484, 2)
        call('cameratext', 3)
        put(state, 'i', 1)
        for x in range(0, 394, 64):
            for y in range(0, 200, 64):
                draw(x, y, 0, 351, 2 + ((tick << 1) & 48))
        call('cameratext', 3)

    # Glass shards use 13 EGS arguments. Check the order of the random
    # draws as well as the complete register and stack argument list.
    def randoms(*values):
        for value in values:
            expect('krand', result=value)

    def shard(x, y, z, tile, angle, speed, dz, *, owner=3, sect=4, shade=-32, index=17):
        expect('EGS', sect, x, y, z, tile, shade, 36, 36, angle, speed, dz, owner, 5, result=index)

    source = sym['_sprite'] + 3 * 44
    palette = sym['_sprite'] + 17 * 44 + 17
    wall, sector = sym['_wall'], sym['_sector']
    put(source, 'iii', 100, -200, 12000)
    put(source + 17, 'B', 87)
    put(source + 24, '3h', 4, 0, 200)
    for name in ('lotsofglass', 'lotsofcolourglass'):
        call(name, 3, -1, 0)
        call(name, 3, 0, 0)
    call('spriteglass', 3, 0)
    for j in (2, 1, 0):
        randoms(513, 1029, 70)
        shard(100, -200, 12000, 1031 + j, 969, 38, 1019)
    call('lotsofglass', 3, -1, 3)
    randoms(2049, 1029, 70, 775)
    shard(100, -200, 11232, 1031, 1, 38, -5)
    randoms(30)
    call('lotsofcolourglass', 3, -1, 1)
    require(get(palette, 'B') == (14,), 'Four-bit palette for a coloured sprite shard')

    randoms(2057, 16, 2063, 71, 31)
    shard(100, -200, 7904, 1032, 9, 39, -527, shade=15)
    call('spriteglass', 3, 1)
    require(get(palette, 'B') == (87,), 'Copy source sprite palette')

    # One-sided walls do nothing. The two-sided path advances by
    # truncated height / count, so count 2 here produces three shards.
    put(wall + 12, 'h', -1)
    call('vglass', 10, 20, 64, 0, 2)
    put(wall + 12, 'h', 5)
    put(sector + 5 * 40 + 4, 'ii', 10, 15)
    for z in (10, 12, 14):
        randoms(33, 258, 5, 8195)
        shard(10, 20, z - 3, 1031 + (z & 2), 190, 17, 0, owner=-1, sect=5)
    call('vglass', 10, 20, 64, 0, 2)

    put(wall, 'iih', 30, -90, 1)
    put(wall + 32, 'iih', 90, -150, 0)
    put(wall + 64, 'ii', 30, -120)
    put(sector + 4 * 40, 'hhi', 0, 3, -4096)
    for x, y, tile in ((50, -110, 1033), (70, -130, 1032),
                       (70, -140, 1033), (50, -130, 1032)):
        randoms(2049, 18, 35)
        shard(x, y, -3584, tile, 1, 3, 0)
    call('ceilingglass', 3, 4, 2)

    def locate(x, y, previous, new):
        def update(px, py, hint):
            require(get(hint, 'h') == (previous,), 'Saved sector for the next point')
            put(hint, 'h', new)
        expect('updatesector', x, y, None, effect=update)

    # Opposite directions exercise both signs. The first point outside
    # the map is skipped by plain glass. Equality at 8192 keeps the wall Z.
    put(sector + 5 * 40 + 4, 'ii', 0, 8192)
    locate(51, -109, -1, -1)
    locate(71, -129, -1, 5)
    randoms(0, 1031, 80)
    shard(71, -129, 8192, 1032, -824, 48, -7)
    call('lotsofglass', 3, 0, 2)
    put(sector + 5 * 40 + 4, 'ii', 0, 8193)
    locate(59, -121, -1, 5)
    randoms(0, 17000, 1031, 80)
    shard(59, -121, 4424, 1032, -824, 48, -7)
    call('lotsofglass', 3, 1, 1)

    # Coloured glass neither shifts the midpoint nor skips sector -1.
    # Seed the native plane pair before sector[0] separately from sector 5.
    for index, base in ((5, 1000), (-1, -1000)):
        put(sector + index * 40 + 4, 'ii', base - 128, base)
        locate(60, -120, -1, index)
        randoms(255, 1031, 80)
        shard(60, -120, base - 128, 1032, -824, 48, -1031)
        randoms(29)
        put(palette, 'B', 0)
        call('lotsofcolourglass', 3, 0, 1)
        require(get(palette, 'B') == (5,), 'Three-bit palette for a coloured wall shard')

    return len(calls)


def check_files(link, updated):
    stubs = {'fopen': 2, 'fwrite': 4, 'fclose': 1,
             'open': 2, 'read': 3, 'close': 1, 'min': 2}
    if updated:
        stubs['krand'] = 0
    unit = 'matchiou' if updated else 'matchio'
    sym, put, get, expect, call, _, calls = link({unit, 'cache1d'}, stubs, cdecl=('open',))
    mode, results, params = sym['_game_mode'], sym['_results'], sym['_match_data']
    stream = 0x530000
    for value in (0, 1, 2):
        put(mode, 'i', value)
        put(results, '5i', 10, 20, 30, 40, 50)
        put(params, '3i', 99, -123, 15)
        if value == 2:
            expect('fopen', sym['_result_file'], sym['_write_mode'])
        require(call('save_results', full=True) == (0xffffffff if value == 2 else 1),
                'Write disabled or result file open failed')
        require(get(results, 'i') == (260 if updated else 10,) and
                get(params + 4, 'i') == (-6 if updated and value == 2 else -123,),
                'Order of bonus, mode test and scaling')

    put(mode, 'i', 0)
    put(results, 'I', 0x7fffffff)
    call('save_results')
    require(get(results, 'I') == (0x800000f9 if updated else 0x7fffffff,), '32-bit bonus wrap')

    for edi, short_write in ((0x134782ac, False), (0xf5941221, True)):
        put(mode, 'i', 3)
        put(results, '5i', 10, 20, 30, 40, 50)
        put(params, '3i', 99, 127, 15)
        written = bytearray()

        def write(ptr, size, count, file):
            written.extend(get(ptr, f'{count}s')[0])

        expect('fopen', sym['_result_file'], sym['_write_mode'], result=stream)
        if updated:
            expect('fwrite', results, 1, 12, stream, result=3 if short_write else 12, effect=write)
            expect('fwrite', params + 4, 1, 4, stream, result=4, effect=write)
            expect('krand', result=0x1735)
            expect('fwrite', params + 8, 1, 4, stream, result=4, effect=write)
        else:
            expect('fwrite', results, 1, 20, stream, result=3 if short_write else 20, effect=write)
        expect('fclose', stream)
        require(call('save_results', edi=edi, full=True) == edi, 'Saved EDI success result')
        expected = (260, 20, 30, 6, 5) if updated else (10, 20, 30, 40, 50)
        require(struct.unpack('<5i', written) == expected, 'Offered return.dat payload')

    # Run Build's kopen4load, kread and kclose on a synthetic file table.
    handles = sym['_filehan']
    put(handles, '64i', *([-1] * 64))
    put(sym['_numgroupfiles'], 'i', 0)
    expect('open', sym['_game_file'], 0x200, result=-1)
    require(call('read_game_data', full=True) == 0xffffffff, 'Missing game.dat')

    def read(file, dest, data, request=None):
        def transfer(handle, address, n):
            put(address, f'{len(data)}s', data)
        expect('read', file, dest, request or len(data), result=len(data), effect=transfer)

    def roster(team, side):
        for i in range(8):
            p = team + i * 71
            origin = side * 1000 + i * 10
            name = f'player {origin}'.encode().ljust(51, b'\0')
            read(17, p, name)
            for field, offset in enumerate((51, 55, 63, 59, 67)):
                read(17, p + offset, struct.pack('<i', origin + field))

    for scale in (-1, 49, 50):
        expect('open', sym['_game_file'], 0x200, result=17)
        read(17, mode, struct.pack('<i', 4))
        roster(sym['_home_roster'], 1)
        roster(sym['_away_roster'], 2)
        read(17, params, struct.pack('<i', 320))
        read(17, params + 4, struct.pack('<i', scale))
        read(17, params + 8, struct.pack('<i', 95))
        expect('close', 17)
        require(call('read_game_data', full=True) == 1 and get(mode, 'i') == (4,),
                'Read both teams')
        for side, team in enumerate(('_home_roster', '_away_roster'), 1):
            for i in range(8):
                p = sym[team] + i * 71
                origin = side * 1000 + i * 10
                require(get(p, '51s')[0].rstrip(b'\0') == f'player {origin}'.encode() and
                        get(p + 51, '5i') == tuple(origin + j for j in (0, 1, 3, 2, 4)),
                        'Packed roster field order')
        converted = scale * 20 if updated and scale < 50 else scale
        require(get(params, '3i') == (320, converted, 95), 'Update scaling boundary')
        require(get(handles, '64i') == (-1,) * 64, 'Build file table released')

    # Fail at every open in turn, then complete a pass with a short
    # read. Each palette has a distinct destination and test pattern.
    names = ('mtext', 'mmain', 'mdepot', 'mroster', 'cexc68', 'cp86',
             'cpgp', 'cvm68', 'quit', 'mpaint', 'mair')
    for failure in range(len(names) + 1):
        expected = {}
        for i, name in enumerate(names):
            dest = sym['_' + name + '_colors']
            blank = b'\xee' * 768
            put(dest, '768s', blank)
            expected[dest] = blank
            if i > failure:
                continue
            expect('open', sym['_' + name + '_file'], 0x200, result=-1 if i == failure else 31)
            if i == failure:
                continue
            length = 357 if i == 5 else 768
            block = bytes([i + 1]) * length
            read(31, dest, block, 768)
            expected[dest] = block + blank[length:]
            expect('close', 31)
        status = -1 if failure < len(names) else 1
        require(call('read_menu_palettes', full=True) == (status & 0xffffffff), 'Palette open order')
        require(len(expected) == 11 and all(get(ptr, '768s') == (block,)
                                            for ptr, block in expected.items()), 'Palette bounds')
        require(get(handles, '64i') == (-1,) * 64, 'No leaked palette handles')

    # A missing loose file can still be found in a group archive.
    # Only the first palette is present. Build keeps the archive open.
    directory, offsets = 0x531000, 0x531100
    put(sym['_mtext_file'], '10s', b'mtext.pal')
    put(sym['_mmain_file'], '10s', b'mmain.pal')
    put(sym['_toupperlookup'], '256s', bytes(range(256)).upper())
    put(sym['_numgroupfiles'], 'i', 1)
    put(sym['_gnumfiles'], 'i', 1)
    put(sym['_groupfil'], 'i', 23)
    put(sym['_groupfilpos'], 'i', 0)
    put(sym['_gfilelist'], 'I', directory)
    put(sym['_gfileoffs'], 'I', offsets)
    put(directory, '16s', b'MTEXT.PAL')
    put(offsets, 'ii', 0, 768)
    expect('open', sym['_mtext_file'], 0x200, result=-1)
    expect('min', 768, 768, result=768)
    read(23, sym['_mtext_colors'], b'\xab' * 768)
    expect('open', sym['_mmain_file'], 0x200, result=-1)
    require(call('read_menu_palettes', full=True) == 0xffffffff and
            get(sym['_mtext_colors'], '768s') == (b'\xab' * 768,) and
            get(sym['_groupfilpos'], 'i') == (768,) and get(handles, '64i') == (-1,) * 64,
            'Archive fallback, case folding and group position')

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
    manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
    for target, info in versions.items():
        def link(names, stubs, **kwargs):
            rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
            require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                    'Missing or ambiguous game unit')
            return scripted_game(target, info['objects'], layout[target], rows, args.build,
                                 stubs, manifest=manifest, **kwargs)

        print(target, check_effects(link), 'effects and input calls,',
              check_files(link, target == 'update'), 'file calls passed')


if __name__ == '__main__':
    main()
