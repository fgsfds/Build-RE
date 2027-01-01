"""Exercise EPB tile and sample caching, mirror setup and viewport scaling."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'badguy': 1, 'kopen4load': 2, 'kfilelength': 1, 'allocache': 3, 'kread': 3, 'kclose': 1,
        'getpackets': 0, 'loadtile': 1, 'setviewtotile': 3, 'drawrooms': 6, 'animatesprites': 4,
        'drawmasks': 0, 'setviewback': 0, 'squarerotatetile': 1, 'flushperms': 0, 'setview': 4,
    }
    sym, put, get, expect, call, _, calls = scripted_game(target, objects, sections, rows, build, stubs)
    got, tiles, sprite = sym['_gotpic'], sym['_waloff'], sym['_sprite'] + 3 * 44

    def clear_marks():
        put(got, '768s', bytes(768))

    def marked(wanted):
        bits = get(got, '768s')[0]
        actual = {n for n in range(6144) if bits[n // 8] & (1 << (n % 8))}
        require(actual == wanted, f'Tile marks differ at {sorted(actual ^ wanted)}')

    for n in (0, 7, 8, 10, 10, 6143):
        call('tloadtile', n)
    marked({0, 7, 8, 10, 6143})

    def actor(tile, wanted, players=1, enemy=None):
        clear_marks()
        put(sprite + 14, 'h', tile)
        put(sym['_multimode'], 'i', players)
        put(sym['_monsters_off'], 'i', int(enemy is not None))
        if enemy is not None:
            expect('badguy', sprite, result=enemy)
        call('cachespritenum', 3)
        marked(set(wanted))

    actor(6143, {6143}, enemy=0)
    actor(1680, set(), enemy=1)
    actor(532, set())
    actor(532, range(523, 629), players=2)
    for base, extra in ((981, 950), (569, 615), (571, 573)):
        actor(base, {base, extra, 921, 922, 923, 924})
    for tile, count in (
        (1062, 2), (921, 4), (1280, 44), (4610, 90), (4611, 90), (2630, 30), (2710, 30),
        (2760, 30), (1820, 38), (1821, 38), (1920, 38), (1921, 38), (1960, 13), (2000, 61),
        (2045, 61), (1550, 30), (100, 14), (1880, 10), (1238, 3), (1247, 3), (1079, 3),
        (1227, 5), (621, 5),
    ):
        actor(tile, range(tile, tile + count))
    for tile in (1680, 1681, 1715, 1725, 1741, 1744):
        actor(tile, set(range(1680, 1752)) | set(range(1768, 1779)))
    for tile in (2120, 2150, 2160, 2165):
        actor(tile, set(range(tile, tile + 80)) | set(range(2201, 2212)))
    actor(904, set(range(904, 909)) | set(range(1026, 1030)))
    put(tiles + 4 * 105, 'i', 1)
    actor(100, set(range(100, 114)) - {105})

    # The view screen, bullet hole and first footprint are always marked.
    loaded = {502, 550, 952, 1083, 2462, 3088}
    for n in loaded:
        put(tiles + 4 * n, 'i', 1)
    common = set()
    for start, count in (
        (1025, 94), (550, 3), (2940, 82), (2270, 14), (2310, 14), (2324, 4), (2524, 3),
        (1890, 21), (2528, 8), (2245, 25), (2400, 19), (2329, 4),
    ):
        common.update(range(start, start + count))
    for size, players, bonus in (
        (7, 2, set()), (8, 1, {2462}), (8, 2, {2462, 2465} | set(range(3072, 3135))),
    ):
        clear_marks()
        put(sym['_multimode'], 'i', players)
        put(sym['_screen_size'], 'i', size)
        call('cachegoodsprites')
        marked(((common | bonus) - loaded) | {502, 550, 952})

    state, lengths, names = sym['_sample_state'], sym['_soundsiz'], sym['_sounds']
    put(sym['_loadfromgrouponly'], 'B', 1)
    for sound, enabled, device in ((450, 1, 0), (65535, 1, 0), (1, 0, 0), (2, 1, 13)):
        put(sym['_SoundToggle'], 'i', enabled)
        put(sym['_FXDevice'], 'i', device)
        require(call('getsound', sound) & 255 == 0, 'Invalid or disabled sample')
    call('precachenecessarysounds')
    put(sym['_FXDevice'], 'i', 1)
    expect('kopen4load', names + 14 * 9, 1, result=-1)
    require(call('getsound', 9) & 255 == 0, 'Missing sample')

    def sample(n, length, allocate, level=0, volume=0, buffer=0x510000):
        record = state + 13 * n
        put(record, 'IBii', 0, 0, -123, 7)
        put(sym['_level_number'], 'i', level)
        put(sym['_volume_number'], 'i', volume)

        def allocate_sample(slot, size, lock):
            require(get(lock, 'B') == (199,), 'Lock before allocation')
            put(slot, 'I', buffer)

        expect('kopen4load', names + 14 * n, 1, result=17)
        expect('kfilelength', 17, result=length)
        if allocate:
            expect('allocache', record, length, record + 4, effect=allocate_sample)
            if buffer:
                expect('kread', 17, buffer, length, result=length)
        expect('kclose', 17)
        require(call('getsound', n) & 255 == 1, 'Sample opened')
        require(get(lengths + n * 4, 'i') == (length,), 'Separate sample length')
        result = (buffer, 199) if allocate else (0, 0)
        require(get(record, 'IBii') == (*result, -123, 7), 'Sample state')

    sample(449, 12287, True)
    sample(0, 12288, False)
    sample(2, 100, True, buffer=0)
    for n in (189, 232, 99, 233, 17):
        sample(n, 13000, True)
    sample(17, 12288, False, level=1)
    sample(189, 13000, False, volume=1)

    # Poll once per eight missing samples, before trying the eighth.
    missing = list(range(2, 35, 2)) + [449]
    for n in range(450):
        put(state + 13 * n, 'I', 0 if n in missing else 0x510000)
    for index, n in enumerate(missing, 1):
        if index % 8 == 0:
            expect('getpackets')
        expect('kopen4load', names + 14 * n, 1, result=-1)
    call('precachenecessarysounds')

    # Base walls gate overpics. The ceiling at 88 does not pull in tiles
    # 89 and 90. Only the first and last visible sprites need new art.
    clear_marks()
    put(sym['_FXDevice'], 'i', 13)
    put(sym['_screen_size'], 'i', 0)
    for n in common | {40, 51}:
        put(tiles + 4 * n, 'i', 1)
    put(sym['_numwalls'], 'h', 4)
    for i, wall in enumerate(((20, 21), (40, 41), (30, -1), (50, 51))):
        put(sym['_wall'] + 32 * i + 16, 'hh', *wall)
    put(sym['_numsectors'], 'h', 2)
    put(sym['_headspritesect'], 'hh', 3, -1)
    for i, (ceiling, floor) in enumerate(((88, 55), (40, 40))):
        put(sym['_sector'] + 40 * i + 16, 'h6xh', ceiling, floor)
    for i, (tile, x, y, flags) in enumerate((
        (60, 1, 1, 0), (61, 0, 1, 0), (62, 1, 0, 0), (63, 1, 1, 32768), (40, 1, 1, 0),
        (1880, 1, 1, 0),
    )):
        put(sprite + i * 44 + 12, 'Hh4xBB', flags, tile, x, y)
        put(sym['_nextspritesect'] + 2 * (3 + i), 'h', -1 if i == 5 else 4 + i)
    for tile in (0, 6143, 40):
        call('tloadtile', tile)
    for i, tile in enumerate((0, 20, 21, 30, 50, 55, 60, 88, *range(1880, 1890), 6143), 1):
        expect('loadtile', tile)
        if i % 8 == 0:
            expect('getpackets')
    put(got - 1, 'B', 0x7a)
    put(got + 768, 'B', 0x42)
    call('cacheit', instruction_limit=150000)
    marked(set())
    require(get(got - 1, 'B') == (0x7a,) and get(got + 768, 'B') == (0x42,), 'Tile mask bounds')

    def mirror_flag(value):
        def check_flag(*args):
            require(get(sym['_display_mirror'], 'B') == (value,), 'Mirror flag')
        return check_flag

    put(sprite, 'iii', -15, 8192, -1024)
    put(sprite + 16, 'b', -19)
    put(sprite + 24, 'h2xh', 9, 1080)
    put(sym['_tilesizx'] + 2 * 560, 'h', 96)
    put(sym['_tilesizy'] + 2 * 560, 'h', 64)
    for resident in (0, 1):
        put(tiles + 4 * 560, 'i', resident)
        if not resident:
            expect('loadtile', 560)
        expect('setviewtotile', 560, 64, 96)
        expect('drawrooms', -15, 8192, -1024, 1080, 81, 9, effect=mirror_flag(0))
        expect('animatesprites', -15, 8192, 1080, 65536, effect=mirror_flag(1))
        expect('drawmasks', effect=mirror_flag(0))
        expect('setviewback')
        expect('squarerotatetile', 560)
        call('xyzmirror', 3, 560)

    put(sym['_xdim'], 'i', 641)
    put(sym['_ydim'], 'i', 479)
    for requested, players, coop, highest, bar in (
        (-5, 1, 0, 0, 0), (0, 2, 0, 1, 0), (1, 2, 0, 1, 8), (7, 1, 0, 0, 0),
        (8, 2, 0, 3, 8), (9, 2, 0, 4, 16), (63, 2, 0, 8, 24), (64, 2, 0, 12, 32),
        (90, 2, 1, 15, 0), (10, 2, 0, 0, 0),
    ):
        put(sym['_screen_size'], 'i', requested)
        put(sym['_multimode'], 'i', players)
        put(sym['_coop'], 'i', coop)
        put(sym['_connecthead'], 'h', highest)
        put(sym['_connectpoint2'] + 2 * highest, 'h', 0)
        put(sym['_connectpoint2'], 'h', -1)
        for name in ('_text_changed', '_status_changed'):
            put(sym[name], 'B', 0)
        size = min(64, max(0, requested))
        border = max(0, size - 8)
        if size == 0:
            expect('flushperms')
        x = border * 641 // 160
        bottom = 200 if size < 8 else 166 - border
        expect('setview', x, (border + bar) * 479 // 200, 640 - x, bottom * 479 // 200 - 1)
        call('vscrn')
        require(get(sym['_screen_size'], 'i') == (size,), 'Screen size clamp')
        for name in ('_text_changed', '_status_changed'):
            require(get(sym[name], 'B') == (1,), 'Refresh ' + name)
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
    units = {u['name']: u for u in registrations()}
    for target, info in versions.items():
        rows = [units['precache']]
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'precache and viewport calls passed')


if __name__ == '__main__':
    main()
