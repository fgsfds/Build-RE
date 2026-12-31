"""Exercise both locator searches and sprite creation using synthetic records."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    update = target == 'update'
    stubs = {'insertsprite': 2, 'gameexit': 1}
    if update:
        stubs['ldist'] = 2
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def hit(i):
        return sym['_hittype'] + 71 * i

    def marker(i, room, tag=123, tile=6, palette=0):
        put(sprite(i) + 14, 'h1xB', tile, palette)
        put(sprite(i) + 24, 'h', room)
        put(sprite(i) + 38, 'hh', tag, 456)

    def locate(tag, room, match):
        result = call('LocateTheLocator', tag, room, instruction_limit=100000)
        require(result == match & 65535, 'Locator order or filters')

    marker(0, 2, tag=456)
    marker(1, 3, tile=4)
    marker(2, 7, palette=3)
    marker(3, 5)
    marker(4, 7)
    marker(4095, 1, tag=-4)
    if update:
        locate(123, -1, 3)
        locate(123, 7, 3)
        locate(-4, -1, 4095)
        locate(456, 98, 0)
        locate(7, -1, -1)

        def nearest(source, result, edi=0x1234abcd):
            value = call('nearest_locator', 91, source, edi=edi, instruction_limit=100000)
            require(value == result & 65535, 'Nearest colored locator')

        # With no qualifying markers, 200001 never equals the final
        # sentinel 20001. The compiled function returns the incoming DI.
        for register in (0x12345678, 0xffffffff, 0):
            nearest(-1, register, register)
        marker(1, 5, tile=4, palette=1)
        marker(2, 8, palette=1)
        marker(5, 1, palette=2)
        marker(4095, 1, palette=1)
        for source, distances, winner in (
                (-1, (17, 16, 16), 5), (3, (17, 0x8000, 0xffff), 5),
                (-1, (20001, 20002, 20001), -1), (8, (20002, 20003, 20004), 2),
                (-1, (0, 0x10001, 65535), 4095)):
            for i, d in zip((2, 5, 4095), distances):
                expect('ldist', sprite(source), sprite(i), result=d)
            nearest(source, winner)
    else:
        put(sym['_headspritestat'] + 14, 'h', 4)
        for i, following in ((4, 3), (3, 1), (1, 4095), (4095, -1)):
            put(sym['_nextspritestat'] + 2 * i, 'h', following)
        locate(123, -1, 4)
        locate(123, 5, 3)
        locate(123, 3, 1)
        locate(-4, 1, 4095)
        locate(456, -1, -1)
        locate(123, 2, -1)

    # Exercise every adjacent boundary, including the gap at 131.
    switches = {130, *range(132, 142), *range(146, 150), *range(162, 171),
                712, 713, *range(860, 866), 1111, 1112, 1122, 1123, 1142, 1143, 1155, 1156}
    for tile in sorted({v + d for v in switches for d in (-1, 0, 1)} | {-32768, -1, 0, 32767}):
        put(sprite(15) + 14, 'h', tile)
        result = call('wallswitchcheck', 15)
        require(result & 255 == int(tile in switches), 'Switch tile ' + str(tile))

    script = 0x510000
    put(script, 'iiii', 0x1000b, 7654321, -124568, 0x1ffff)

    def allocate(tile, owner):
        return (19, -351, 410, 12345, tile, -31, -2, 101, 1025, -270, 0x10007, owner, -4)

    for tile in (17, 532, 533):
        for scripted in (False, True):
            for slot, owner, shown in ((0, 22, True), (31, -1, False), (4095, 12, True)):
                # Fill with nonzero bytes to distinguish clearing from untouched fields.
                s, h = sprite(slot), hit(slot)
                put(s, '44s', b'\x53' * 44)
                put(h, '71s', b'\x37' * 71)
                put(sprite(owner) + 14, 'h', 63)
                put(hit(owner) + 19, 'ii', 9981, -5413)
                put(sym['_actorscrptr'] + tile * 4, 'I', script if scripted else 0)
                bit = 1 << (slot & 7)
                address = sym['_show2dsprite'] + (slot >> 3)
                put(address, 'B', 0x55 & ~bit if shown else 0xaa | bit)
                put(sym['_show2dsector'] + 2, 'B', 0xff if not shown else 0)
                put(sym['_show2dsector'] + 4, 'B', 0x41 if shown else 0x40)

                def insert(room, status):
                    # Map visibility follows the inserted sprite's sector,
                    # which can differ from the requested sector.
                    put(s + 24, 'hh', 32, -4)

                expect('insertsprite', 19, -4, result=slot, effect=insert)
                require(call('EGS', *allocate(tile, owner)) == slot, 'Allocation index')
                size = {17: (30, 30), 532: (26, 32) if update else (36, 42)}.get(tile, (254, 101))
                require(get(s, 'iiihhbBBB') == (-351, 410, 12345, 0, tile, -31, 0, 0, 0x53),
                        'Sprite coordinates, attributes or filler')
                require(get(s + 20, 'BBBB10h') == (
                    *size, 0, 0, 32, -4, 1025, owner, -270, 0, 7, 0, -int(scripted),
                    11 if scripted else 0), 'Sprite repeats, motion, tags or script strength')
                require(get(h, 'B9h') == (0, 63, 0x3737, -1, owner, 0, 0, -1, 0, 0),
                        'Owner and hit state')
                require(get(h + 19, '7i') == (9981, -5413, 0, 0, -351, 410, 12345),
                        'Inherited planes and prior position')
                require(get(h + 47, '6i') == (0, -124568 if scripted else 0, 0, 0,
                                               7654321 if scripted else 0, 0), 'Script slots')
                require(get(address, 'B') == ((0x55 | bit) if shown else (0xaa & ~bit),),
                        'Map visibility and adjacent bits')

    class SpriteLimit(Exception):
        pass

    def stop(message):
        raise SpriteLimit

    expect('insertsprite', 19, -4, result=-1)
    expect('gameexit', sym['_sprite_limit'], effect=stop)
    try:
        call('EGS', *allocate(17, 22))
    except SpriteLimit:
        return len(calls)
    raise ValueError('Allocation failure did not exit')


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
        name = 'createu' if target == 'update' else 'create'
        rows = [r for r in registrations() if target in r['targets'] and r['name'] == name]
        require(len(rows) == 1, 'Missing or ambiguous sprite-creation unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'creation and locator calls plus one allocation failure passed')


if __name__ == '__main__':
    main()
