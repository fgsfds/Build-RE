"""Exercise linked status-6 actors and slope reflection on synthetic records."""
import argparse
import json
from math import isqrt
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'play_xyz': 5, 'movesprite': 5, 'krand': 0, 'EGS': 13, 'makeitfall': 1,
        'deletesprite': 1, 'setsprite': 4, 'getangle': 2, 'getglobalz': 1,
        'checkcursectnums': 1, 'findplayer': 2, 'spawn': 2, 'hitasprite': 2,
        'hitradius': 6, 'execute': 3, 'loadtile': 1, 'operatesectors': 2,
        'operatemasterswitches': 1, 'operateactivators': 2, 'check_activator_motion': 1,
        'ksqrt': 1,
    }
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    # Packed strides and field offsets from the original executable images.
    def sprite(index):
        return sym['_sprite'] + 44 * index

    def hit(index):
        return sym['_hittype'] + 71 * index

    def player(index):
        return sym['_ps'] + 1014 * index

    sector = sym['_sector'] + 40 * 4
    head = sym['_headspritestat'] + 2 * 6
    sine = sym['_sintable']
    actor = sprite(3)
    temp = hit(3) + 47
    xyz = (50, -99, 5000)

    def reset(tile, previous=None):
        put(head, 'h', 9 if previous is not None else 3)
        put(sector, '40s', b'')
        put(sector + 4, 'ii', -10000, 10000)
        for index, pic, link in ((3, tile, -1), (9, previous, 3)):
            if pic is None:
                continue
            s = sprite(index)
            put(sym['_nextspritestat'] + 2 * index, 'h', link)
            put(s, '44s', b'')
            put(s, 'iiiHh', *xyz, 256, pic)
            put(s + 20, 'BB', 14, 10)
            put(s + 24, '4h', 4, 6, 0, -1)
            put(hit(index), '71s', b'')
            put(hit(index) + 5, 'h', -1)

    def find(index, who, distance):
        expect('findplayer', sprite(index), None, result=who,
               effect=lambda s, ptr: put(ptr, 'i', distance))

    put(sine + 512 * 2, 'h', 16384)
    put(sine + 1536 * 2, 'h', -16384)
    put(head, 'h', -1)
    call('movestandables')
    reset(1250, 502)
    put(sprite(9) + 24, 'h', -1)
    expect('deletesprite', 9)
    find(3, 2, 3500)
    expect('execute', 3, 2, 3500)
    call('movestandables')
    require(get(hit(3) + 35, '3i') == xyz, 'Invalid sector skipped before next sprite')

    # At entry the six pushes and 36 local bytes place ESP 60 bytes
    # below the return address. Exercise both initial stack contents and
    # a preceding bolt overwriting the phase at ESP+8 in the same tick.
    frame = stack - 60
    for carry in (False, True):
        for phase in (0, 1):
            reset(4525, 634 if carry else None)
            put(frame + 8, 'I', 0xaabbcc00 | (phase ^ carry))
            put(sym['_global_random'], 'h', phase if carry else 1 - phase)
            if carry:
                find(9, 2, 100)
                expect('krand', result=8)
                expect('krand', result=1)
            find(3, 2, 20480)
            expect('krand', result=8)
            expect('krand', result=0)
            call('movestandables')
            require(get(actor + 12, 'Hh') == (256 ^ (phase * 2), 4526), 'Side bolt phase')
            if carry:
                require(get(sprite(9) + 20, 'B') == (phase + 8,), 'Bolt width')

    # A freshly released rider is located *after* the grunt. Its emitter
    # uses a valid prior player word at ESP+20, possibly from a viewscreen.
    for carry in (False, True):
        for prior in (1, 2):
            reset(1222, 502 if carry else None)
            put(frame + 20, 'I', 0xffee0000 | (3 - prior if carry else prior))
            put(actor + 30, 'h', -2)
            put(temp, '5i', 7, 0, 0, 0, 12)
            put(sym['_msy'] + 14 * 4, 'i', 13)
            put(player(3) + 830, 'h', 3)
            for index in (1, 2):
                put(player(index) + 832, 'h', index + 6)
                put(sprite(index + 6), 'iii', index, index * 10, index * 100)
            if carry:
                find(9, prior, 20)
            expect('play_xyz', 38, prior + 6, prior, prior * 10, prior * 100)
            find(3, 3, 50)
            expect('setsprite', 13, 50, -99, 5000 + 1536 - 8704)
            call('movestandables')
            require(get(player(3) + 830, 'h') == (-1,) and get(actor + 30, 'h') == (-1,)
                    and get(temp, 'i') == (8,), 'Crane release')

    reset(1223)
    put(sym['_msy'] + 14 * 4, 'i', 13)
    put(player(2) + 832, 'h', 8)
    put(sprite(8), 'iii', 2, 20, 200)
    put(temp, '5i', 3, 4, 12, 0, 12)
    put(player(2) + 936, 'B', 1)
    put(player(2) + 540, 'i', 8000)
    expect('checkcursectnums', 4, result=2)
    expect('play_xyz', 38, 8, 2, 20, 200)
    call('movestandables')
    require(get(player(2) + 830, 'h') == (3,) and get(actor + 30, 'h') == (-2,)
            and get(temp, '3i') == (4, 4, 0), 'Crane pickup')
    expect('setsprite', 13, 50, -99, 5000 - 8704)
    # Chain coordinates are updated before the next player lookup.
    find(3, 2, 100)
    call('movestandables')
    require(get(player(2) + 540, 'i') == (8000,), 'Crane does not reposition player')

    reset(1222)
    put(sym['_msy'] + 14 * 4, 'i', 13)
    put(temp, '5i', 6, 4, 0, 0, 12)
    put(sym['_msx'] + 12 * 4, 'i', 150)
    put(sym['_msy'] + 12 * 4, 'i', -99)
    put(actor + 32, 'h', 24)
    expect('getglobalz', 3)
    expect('getangle', 100, 0, result=0)
    expect('movesprite', 3, 32, 0, 0, 0x10001)
    expect('setsprite', 13, 50, -99, 5000 - 8704)
    call('movestandables')
    require(get(temp, 'i') == (7,), 'Crane reached target')

    for distance in (512, 513):
        reset(565)
        put(temp, 'i', 19)
        call('movestandables')
        require(get(actor + 14, 'h') == (564,), 'Fountain animation wrap')
        find(3, 2, distance)
        call('movestandables')
        require(get(temp, 'i') == (int(distance == 512),) and
                get(actor + 14, 'h') == (564 if distance == 512 else 563,), 'Fountain reset')

    for width in (11, 12):
        reset(951)
        put(temp, 'ii', 1, 3)
        put(actor + 20, 'B', width)
        expect('krand', result=2)
        if width == 11:
            expect('deletesprite', 3)
        else:
            expect('krand', result=3)
            expect('makeitfall', 3)
        call('movestandables')
        require(get(actor + 20, 'BB') == (width, 10 if width == 11 else 7), 'Burn dimensions')

    reset(160)
    put(sector + 4, 'ii', -2147483648, 0)
    call('movestandables')
    require(get(actor + 8, 'i') == (0,) and get(actor + 20, 'BB') == (14, 10), 'Door shock')

    reset(3)
    put(player(2) + 936, 'B', 1)
    put(player(2) + 540, 'i', 8000)
    put(actor + 38, 'hh', 87, 1)
    put(sector + 38, 'h', 50)
    put(temp + 8, 'i', 10050)
    expect('checkcursectnums', 4, result=2)
    expect('check_activator_motion', 87)
    expect('operatemasterswitches', 87)
    expect('operateactivators', 87, 2)
    call('movestandables')
    require(get(temp, '6i') == (1, 1, 10050, 1, 0, 1), 'Last plate activation')
    expect('checkcursectnums', 4, result=2)
    call('movestandables')
    call('movestandables')
    require(get(player(2) + 540, 'i') == (8050,) and get(sector + 8, 'i') == (10050,)
            and get(temp + 4, 'i') == (0,), 'Plate carries player to stop')


    # A master switch lights a timed charge. Test distinct status and sector
    # lists, the -99 countdown sentinel and the matching tag on an effector.
    reset(8)
    put(actor + 34, 'h', 1)
    put(actor + 40, 'h', 2)
    put(sym['_headspritesect'] + 4 * 2, 'h', 10)
    for index, status, tag, successor in ((10, 3, 3, 11), (11, 6, 1, -1)):
        put(sprite(index) + 14, 'h', 1247)
        put(sprite(index) + 24, 'hh', 4, status)
        put(sprite(index) + 38, 'h', tag)
        put(sym['_nextspritesect'] + index * 2, 'h', successor)
    call('movestandables')
    require(get(actor + 40, 'h') == (1,), 'Master switch countdown')
    expect('operatesectors', 4, 3)
    expect('deletesprite', 3)
    call('movestandables')
    require(get(hit(10) + 63, 'i') == (1,) and get(sprite(11) + 16, 'b') == (-31,),
            'Effector and charge activation')
    put(head, 'h', 11)
    put(sym['_nextspritestat'] + 22, 'h', -1)
    put(sprite(11), '3i', *xyz)
    put(sprite(11) + 40, 'hh', 42, 85)
    put(sprite(10) + 38, 'hh', 13, 42)
    put(sym['_headspritestat'] + 6, 'h', 10)
    put(sym['_nextspritestat'] + 20, 'h', -1)
    put(sym['_seenineblastradius'], 'i', 3200)
    for shade, tag in ((-32, 1), (-32, -99), (-33, -99)):
        call('movestandables')
        require(get(sprite(11) + 16, 'b') == (shade,) and get(sprite(11) + 38, 'h') == (tag,),
                'Charge fuse')
    expect('spawn', 11, 1890, result=17)
    expect('hitradius', 11, 3200, 21, 43, 64, 85)
    expect('play_xyz', 14, 11, 50, -99, 5000 - 8192)
    expect('deletesprite', 11)
    call('movestandables')
    require(get(sym['_earthquaketime'], 'B') == (16,) and get(hit(10) + 55, 'i') == (1,),
            'Linked detonation')

    # A short beam retains the spawned width. The same tick scans again.
    reset(2566)
    put(actor + 40, 'hh', 42, 85)
    put(temp, 'i', 32)
    put(sprite(17), '3i', 82, -99, 4232)
    put(sprite(17) + 12, 'Hh', 0, 2567)
    put(sprite(17) + 20, 'BB', 32, 8)

    def scan(distance):
        expect('setsprite', 3, 82, -99, 4232)
        expect('hitasprite', 3, None, result=distance, effect=lambda i, ptr: put(ptr, 'h', -1))

    scan(777)
    expect('spawn', 3, 2567, result=17)
    expect('setsprite', 17, 82, -99, 4232)
    expect('setsprite', 3, *xyz)
    scan(777)
    expect('setsprite', 3, *xyz)
    call('movestandables')
    require(get(temp, '3i') == (33, 1, 0) and get(hit(3) + 27, 'i') == (777,)
            and get(sprite(17) + 20, 'BB') == (32, 8) and get(sprite(17) + 40, 'h') == (42,),
            'Short laser segment')
    scan(776)
    expect('setsprite', 3, *xyz)
    expect('play_xyz', 16, 3, *xyz)
    call('movestandables')
    require(get(temp + 8, 'i') == (13,), 'Beam interrupted')
    for _ in range(4):
        call('movestandables')
    put(sym['_headspritestat'] + 10, 'h', 17)
    put(sym['_nextspritestat'] + 34, 'h', -1)
    put(sym['_tripbombblastradius'], 'i', 2400)
    expect('play_xyz', 17, 3, *xyz)
    for debris in range(5):
        # Watcom evaluates the stacked arguments before the coordinates.
        for value in (2049, 66, 2051, 20, 8197, 262, 263 + debris):
            expect('krand', result=value)
        expect('EGS', 4, -71 + debris, -221, 2947, 2394, -8, 48, 48, 3, 66, -513, 3, 5,
               result=20 + debris)
    expect('hitradius', 3, 2400, 21, 42, 64, 85)
    expect('spawn', 3, 1890, result=18)
    expect('movesprite', 18, 348, 0, 0, 0x10001)
    expect('deletesprite', 3)
    call('movestandables')
    require(get(sprite(17) + 20, 'BB') == (0, 0), 'Disarm beam on explosion')

    # Cardinal angles give exact initial velocity and surface normals. Check
    # negative projections, midpoint selection, and 32-bit dot product wrap.
    def signed(value, bits):
        sign = 1 << (bits - 1)
        return (value + sign) % (2 * sign) - sign

    reset(0)
    wall = sym['_wall'] + 5 * 32
    put(sector, 'h', 5)
    put(wall, 'iih', -100, 20, 6)
    put(hit(3) + 19, 'ii', 8000, -4000)
    for z, velocity, vertical, slope in (
            (1999, 37, -733, 0), (2000, 37, 733, 0),
            (1999, -105, 89, 1024), (2000, 105, -89, -2048),
            (1500, -20000, -16384, -32768), (3000, 32767, 32767, 32767)):
        put(actor + 8, 'i', z)
        put(sector + 18, 'h', slope if z < 2000 else 512)
        put(sector + 26, 'h', slope if z >= 2000 else 512)
        for angle, (dx, dy) in enumerate(((100, 0), (0, 100), (-100, 0), (0, -100))):
            put(actor + 28, 'h', 0)
            put(actor + 32, '3h', velocity, 0, vertical)
            put(wall + 32, 'ii', -100 + dx, 20 + dy)
            normal = (dy * slope // 100, -dx * slope // 100, 4096)
            original = (velocity * 16, 0, vertical)
            dot = signed(sum(v * n for v, n in zip(original, normal)), 32)
            projection = (abs(dot) << 17) // sum(n * n for n in normal)
            if dot < 0:
                projection = -projection
            vx, vy, vz = (v - ((n * projection) >> 16) for v, n in zip(original, normal))
            length = ((vx * vx + vy * vy) >> 8) & 0xffffffff
            expect('getangle', dx, dy, result=angle * 512)
            expect('ksqrt', length, result=isqrt(length))
            expect('getangle', vx, vy, result=1190 + angle)
            call('bounce', 3)
            require(get(actor + 28, 'h') == (1190 + angle,) and get(actor + 32, '3h') ==
                    (signed(isqrt(length), 16), 0, signed(vz, 16)), 'Slope reflection')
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
        actors = 'actors' if target == 'retail-1.0' else 'actorsu'
        rows = [r for r in registrations() if target in r['targets']
                and r['source'] in ('game/actors', 'game/sprclass', 'game/sndpos')]
        require(len(rows) == 3 and {r['name'] for r in rows} ==
                {actors, 'sprclass', 'sndpos'},
                'Missing or ambiguous actor unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'standable and bounce calls passed')


if __name__ == '__main__':
    main()
