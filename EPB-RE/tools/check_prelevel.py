"""Exercise level initialization on synthetic maps without loading game assets."""
import argparse
import json
from pathlib import Path
import struct
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build,
        {'spawn': 2, 'deletesprite': 1, 'gameexit': 1, 'tloadtile': 1})

    def sector(i):
        return sym['_sector'] + i * 40

    def wall(i):
        return sym['_wall'] + i * 32

    def sprite(i):
        return sym['_sprite'] + i * 44

    def link(status, indices):
        put(sym['_headspritestat'] + 2 * status, 'h', indices[0] if indices else -1)
        for i, following in zip(indices, [*indices[1:], -1]):
            put(sym['_nextspritestat'] + 2 * i, 'h', following)
            put(sprite(i) + 26, 'h', status)

    def reset(sectors=0, walls=0):
        put(sym['_numsectors'], 'h', sectors)
        put(sym['_numwalls'], 'h', walls)
        put(sym['_numplayers'], 'h', 1)
        put(sym['_spriteqamount'], 'h', 0)
        put(sym['_numclouds'], 'h', 41)
        put(sym['_mirrorcnt'], 'h', 18)
        put(sym['_numanimwalls'], 'h', 33)
        put(sym['_numcyclers'], 'h', 19)
        put(sector(0), '5200s', b'')
        put(wall(0), '16416s', b'')
        unused = struct.pack('<26x h 16x', 1024)
        put(sprite(0), '180224s', unused * 4096)
        link(0, [])
        link(3, [])

    def run(mode=8):
        call('prelevel', mode, instruction_limit=430000)

    def tile(index, value):
        put(sym['_waloff'] + index * 4, 'i', value)

    def expect_remove(i):
        def remove(index):
            # Invalidate the old list link during deletion. The next
            # marker must be reached through the saved successor.
            addr = sym['_nextspritestat'] + 2 * index
            put(sym['_headspritestat'], 'h', *get(addr, 'h'))
            put(addr, 'h', -1)
            put(sprite(index) + 26, 'h', 1024)

        expect('deletesprite', i, effect=remove)

    # The empty map still clears all three discovery arrays, then
    # passes the transition mode to the real resetprestat.
    reset()
    p = sym['_ps']
    maps = [('show2dsector', 128), ('show2dwall', 1024), ('show2dsprite', 512)]
    for field, count in maps:
        put(sym['_' + field] - 1, f'{count + 2}s', b'\x5d' * (count + 2))
    put(p + 786, 'h', 3)
    run()
    for field, count in maps:
        require(get(sym['_' + field] - 1, f'{count + 2}s') ==
                (b'\x5d' + bytes(count) + b'\x5d',), field)
    for key in ('_numclouds', '_numcyclers', '_mirrorcnt', '_numanimwalls'):
        require(get(sym[key], 'h') == (0,), key)
    require(get(p + 786, 'h') == (3,) and get(p + 834, 'h') == (-1,), 'Retained weapon or sky')

    # Door sectors skip the sky path. Load only uncached tiles of the
    # five-tile skyline. The secret count and exit wall are independent.
    for cached in (0, 1):
        reset(6)
        for i, lotag in enumerate((20, 22, 32767, 32767, -1, 0)):
            put(sector(i) + 34, 'h', lotag)
            put(sector(i) + 38, 'h', 41)
            put(sector(i) + 4, 'iih', 200, 199 if i == 1 else 201, int(i <= 3))
            put(sector(i) + 16, 'h', 88 if i == 2 else 79)
        put(sector(4), 'h', 3)
        put(wall(3), 'ii', 191200, -172703)
        tile(88, cached)
        tile(89, -1)
        tile(91, 44)
        if not cached:
            for index in (88, 90, 92):
                expect('tloadtile', index)
        run(0)
        require(get(p + 786, 'h') == (1,), 'Fresh weapon')
        require(get(sector(0) + 34, 'H') == (0x8014,) and get(sector(1) + 34, 'H') == (22,),
                'Door height comparison')
        require(all(get(sector(i) + 38, 'h') == (256,) for i in range(6)), 'Initial sector speed')
        require(get(p + 834, 'h') == (2,) and get(p + 1006, 'B') == (2,), 'First sky or secrets')
        require(get(p + 4, 'ii') == (191200, -172703), 'Wall exit')
        require(get(sym['_numclouds'], 'h') == (1,) and get(sym['_clouds'], 'h') == (3,), 'Cloud')
        require(get(sym['_parallaxyscale'], 'i') == (65536,), 'Full sky carryover')

    reset(129)
    for i in range(129):
        put(sector(i) + 12, 'h', 1)
        put(sector(i) + 16, 'h', 79)
    put(sym['_clouds'] + 2 * 127, 'h', -42)
    run()
    require(get(sym['_numclouds'], 'h') == (127,) and
            get(sym['_clouds'], '128h') == (*range(127), -42), 'Cloud list limit')

    # The two marker kinds are removed before spawning. The final slot
    # is live, and effector 14 runs after the regular sprites.
    reset(2)
    put(sector(1) + 28, 'b', -77)
    put(sector(0) + 34, 'h', -1)
    put(wall(0), 'ii', 11, 22)
    link(0, [18, 4, 9, 5, 17, 2, 4095])
    link(3, [20, 21, 22])
    put(sprite(18) + 14, 'h', 10)
    put(sprite(18) + 38, 'h', 1387)
    for i, angle in [(4, 1536), (9, 1535)]:
        put(sprite(i) + 14, 'hb', 7, -19)
        put(sprite(i) + 24, 'h', 1)
        put(sprite(i) + 28, 'h', angle)
        put(sprite(i) + 38, 'hh', 112, -817)
    for i in (18, 4, 9):
        expect_remove(i)
    put(sprite(5), 'ii', -910000, 800055)
    put(sprite(5) + 12, 'hh', 16, 7)
    put(sprite(5) + 38, 'h', -1)
    for i, pic, tag in [(2, 1, 14), (17, 163, -2), (4095, 162, 66)]:
        put(sprite(i) + 14, 'h', pic)
        put(sprite(i) + 38, 'h', tag)
    for i, lotag, hitag in [(20, 12, -2), (21, 12, 66), (22, 11, -2)]:
        put(sprite(i) + 38, 'hh', lotag, hitag)
        put(sym['_hittype'] + i * 71 + 47, 'ii', 771, -85)
    for i in (5, 17, 20, 21, 22, 4095, 2):
        expect('spawn', -1, i)
    run()
    require(get(p + 4, 'ii') == (-910000, 800055), 'Sprite exit overrides wall exit')
    require(get(sector(0) + 38, 'h') == (1387,), 'Speed marker')
    require(get(sym['_numcyclers'], 'h') == (2,), 'Cycler count')
    for i in range(2):
        require(get(sym['_cyclers'] + 12 * i, '6h') == (1, 112, -19, -77, -817, 1 - i), 'Cycler')
    for i in (20, 21, 22):
        require(get(sym['_hittype'] + i * 71 + 47, 'ii') == (1 if i == 20 else 771, -85),
                'Active switch target')

    # The fan sets flags on wall zero. The two force field paths test
    # shade 31 and 32, paired lotags and the immediate continue.
    for locked in (0, 1):
        reset(2, 13)
        put(sym['_lockout'], 'i', locked)
        put(sector(1), 'hh', 11, 2)
        for i in (1, 2):
            put(wall(i) + 12, 'hhhh', 1, 32, 77, 560)
            put(wall(i) + 30, 'h', 86)
        put(wall(3) + 14, 'hhh', 2, 92, 407)
        for i, over in ((4, 663), (5, 664), (6, 230)):
            put(wall(i) + 10, 'hhhhh', 10 if i == 4 else -1, 0, 8, 336, over)
            put(wall(i) + 20, 'b', 27 + i)
            put(wall(i) + 26, 'hhh', -92, 0, 113)
        for i, pic in enumerate((1280, 1289, 1298, 336), 7):
            put(wall(i) + 16, 'h', pic)
        tile(663, locked)
        tile(337, 17)
        for index in ((336, 338) if locked else (663, 664, 665, 336, 338)):
            expect('tloadtile', index)
        run()
        require(get(sym['_mirrorcnt'], 'h') == (1,), 'Duplicate mirror')
        require(get(sym['_mirrorwall'], 'h') == (1,) and get(sym['_mirrorsector'], 'h') == (1,),
                'Mirror list')
        require(get(sector(1) + 16, 'h') == (560,) and get(sector(1) + 24, 'h') == (560,),
                'Mirror ceiling and floor')
        require(get(wall(1) + 30, 'h') == (86,) and get(wall(2) + 30, 'h') == (-1,),
                'Mirror path')
        require(all(get(wall(i) + 16, 'hh') == (560, 560) for i in (11, 12)), 'Mirror textures')
        require([get(wall(i) + 14, 'h')[0] for i in (0, 3, 4, 5, 6)] == [65, 2, 349, 0, 8],
                'Fan or barrier flags')
        require(get(wall(10) + 26, 'h') == (-92,) and get(wall(4) + 30, 'h') == (113,),
                'Paired barrier tag')
        require(get(sym['_numanimwalls'], 'h') == (7,), 'Animated walls')
        for i, original in enumerate((1280, 1289, 1298), 7):
            pic = (1293 if i == 7 else 268) if locked else original
            require(get(wall(i) + 16, 'h') == (pic,) and get(wall(i) + 30, 'h') == (original,),
                    'Wall picture')
        for i in range(7):
            tag = 0 if i < 4 else get(wall(3 + i) + 16, 'h')[0]
            require(get(sym['_animwall'] + i * 6, 'hi') == (3 + i, tag), 'Animated wall record')

    # Exercise the four capacity checks. Intercept the nonreturning
    # error at its call boundary, before any invalid record can be written.
    class MapLimit(Exception):
        pass

    def stop(message):
        raise MapLimit

    def overflow(kind):
        expect('gameexit', sym['_too_many_' + kind], effect=stop)
        try:
            run()
        except MapLimit:
            return
        raise ValueError('Missing map limit check for ' + kind)

    for unique in (64, 65):
        reset()
        link(0, list(range(65)))
        for i in range(65):
            put(sprite(i) + 14, 'h', 135)
            put(sprite(i) + 38, 'h', i % unique)
            expect('spawn', -1, i)
        if unique == 64:
            run()
        else:
            overflow('switches')

    reset(65, 65)
    for i in range(65):
        put(wall(i) + 12, 'hhhh', i, 32, 77, 560)
    overflow('mirrors')

    reset(0, 513)
    for i in range(513):
        put(wall(i) + 18, 'h', 230)
    overflow('walls')

    reset(1)
    link(0, list(range(257)))
    for i in range(257):
        put(sprite(i) + 14, 'h', 7)
        if i < 256:
            expect_remove(i)
    overflow('cyclers')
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
        names = ({'prelevu', 'premapu'} if target == 'update' else {'prelevel', 'premap'})
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous prelevel unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'prelevel returns and four limits passed')


if __name__ == '__main__':
    main()
