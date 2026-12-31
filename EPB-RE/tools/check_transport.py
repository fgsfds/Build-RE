"""Exercise the linked transporter in both releases with scripted Build calls."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'changespritesect': 2, 'checkcursectnums': 1, 'spawn': 2, 'setsprite': 4,
        'setpal': 1, 'krand': 0, 'FX_StopAllSounds': 0, 'clearsoundlocks': 0,
        'movesprite': 5,
    }
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    # Original packed records. Gate 3 in sector 4 leads to gate 7 in sector 6.
    def sprite(i):
        return sym['_sprite'] + i * 44

    def hit(i):
        return sym['_hittype'] + i * 71

    def player(i):
        return sym['_ps'] + i * 1014

    head = sym['_headspritestat'] + 9 * 2
    entry = sym['_sector'] + 4 * 40
    exit_sector = sym['_sector'] + 6 * 40
    source, dest, actor = sprite(3), sprite(7), sprite(9)
    p = player(2)
    buttons = sym['_sync'] + 2 * 10 + 6
    xyz = (500, -600, 17654)

    def reset(status=10, *, tile=532, tag=0, floor=1):
        put(head, 'h', 3)
        put(sym['_nextspritestat'] + 6, 'h', -1)
        put(sym['_headspritesect'] + 8, 'h', 9)
        put(sym['_nextspritesect'] + 18, 'h', -1)
        put(entry + 4, 'ii', -10000, 20000)
        put(entry + 34, 'h', tag)
        put(exit_sector + 4, 'ii', -30000, 40000)
        for i in (3, 7, 9):
            put(sprite(i), '44s', b'')
            put(hit(i), '71s', b'')
        put(source, 'iii', 100, -75, 20000)
        put(dest, 'iii', 1850, 600, 40000)
        put(source + 24, '4h', 4, 9, 0, 7)
        put(dest + 24, '4h', 6, 9, 1234, 3)
        put(hit(3) + 63, 'i', floor)
        put(actor, '3iHh', *xyz, 0x8001, tile)
        put(actor + 24, '6h', 4, status, 0, 9, -25, 2)
        put(p, '1014s', b'')
        put(p + 532, '3i', *xyz)
        put(p + 670, 'h', 4)
        put(p + 832, 'h', 9)
        put(p + 936, 'B', 1)
        put(buttons, 'I', 0)
        put(sym['_connecthead'], 'h', -1)
        put(sym['_screenpeek'], 'h', 2)

    def change(index=9):
        def move(i, sector):
            put(sprite(i) + 24, 'h', sector)
            # The engine rewrites the link. Traversal needs the saved successor.
            put(sym['_nextspritesect'] + 2 * i, 'h', -1)
        expect('changespritesect', index, 6, effect=move)

    def run():
        call('movetransports')

    def moved(coords):
        require(get(actor + 24, 'h') == (6,) and get(actor, '3i') == coords
                and get(hit(9) + 35, '3i') == coords, 'Transfer and interpolation')

    put(head, 'h', -1)
    run()
    reset()
    put(source + 30, 'h', 3)
    put(hit(3) + 47, 'i', 8)
    run()
    require(get(hit(3) + 47, 'i') == (8,) and get(p + 931, 'B') == (0,), 'Self link')

    reset()
    put(actor + 30, 'h', -1)
    run()
    require(get(p + 931, 'B') == (0,) and get(p + 670, 'h') == (4,), 'Unowned player')

    # A floor transfer frags only connected players already in the exit sector.
    for paired in (True, False):
        reset()
        put(dest + 30, 'h', 3 if paired else 7)
        put(sym['_connecthead'], 'h', 1)
        for k, link, sector in ((1, 3, 4), (3, 4, 6), (4, -1, 6)):
            put(sym['_connectpoint2'] + k * 2, 'h', link)
            put(player(k) + 670, 'h', sector)
            put(player(k) + 832, 'h', 10 + k)
            put(player(k) + 916, 'h', -1)
            put(sprite(10 + k) + 42, 'h', 100)
        put(source + 17, 'B', int(not paired))
        if paired:
            expect('spawn', 3, 1261, result=20)
        change()
        if paired:
            expect('spawn', 7, 1261, result=21)
        run()
        require(get(p + 532, '3i') == xyz and get(p + 664, 'h') == (1234,)
                and get(p + 670, 'h') == (6,) and get(p + 931, 'B') == (1,), 'Floor pad')
        delay = 13 if paired else 0
        require(get(hit(3) + 47, 'i') == get(hit(7) + 47, 'i') == get(p + 918, 'h') == (delay,),
                'Paired gate cooldown')
        for k in (1, 3, 4):
            require(get(player(k) + 916, 'h') == (-1 if k == 1 else 2,) and
                    get(sprite(10 + k) + 42, 'h') == (100 if k == 1 else 0,), 'Frag credit')

    for offset in (804, 918, 971):
        reset()
        put(p + offset, 'B', 1)
        run()
        require(get(p + 931, 'B') == (1,) and get(p + 670, 'h') == (4,), 'Blocked player')

    # Test both sides of the distance and jetpack thresholds.
    for distance, jetpack, keys, delta in (
            (6144, 0, 0, None), (6143, 0, 0, 6144), (-6143, 11, 0, None),
            (3, 11, 1, -6144), (3, 10, 2, -6144), (3, 11, 2, 6144)):
        reset(floor=0)
        put(p + 540, 'i', 20000 - distance)
        put(p + 971, 'B', jetpack)
        put(buttons, 'I', keys)
        if delta is not None:
            change()
        run()
        if delta is None:
            require(get(p + 670, 'h') == (4,), 'Suspended pad blocked')
        else:
            z = 40000 + delta
            require(get(p + 540, 'i') == get(p + 576, 'i') == (z,) and
                    get(hit(9) + 35, '3i') == (500, -600, z), 'Suspended pad exit')

    for tag, z, keys, speed in ((1, 15904, 2, 0), (1, 15905, 0, 2048), (2, -8464, 0, 0)):
        reset(tag=tag)
        put(p + 540, 'i', z)
        put(p + 596, 'i', speed)
        put(buttons, 'I', keys)
        run()
        require(get(p + 670, 'h') == (4,), 'Water boundary')

    for tag, keys, speed, roll in ((1, 2, 0, 31), (1, 0, 2049, 32), (2, 0, 0, 255)):
        reset(tag=tag)
        entering = tag == 1
        put(p + 540, 'i', 15905 if entering else -8465)
        put(p + 596, 'i', speed)
        put(buttons, 'I', keys)
        if entering:
            put(p + 918, 'h', 4)
            expect('FX_StopAllSounds')
            expect('clearsoundlocks')
            expect('krand', result=8192)
            expect('krand', result=0)
        else:
            put(sym['_screenpeek'], 'h', 1)
        z = -30000 + 1792 if entering else 40000 - 1792
        change()
        expect('setsprite', 9, 500, -600, z + 9728)
        expect('setpal', p)
        expect('krand', result=roll)
        if roll < 32:
            expect('spawn', 9, 1380, result=35)
        if entering:
            for n in range(9):
                put(sprite(40 + n) + 8, 'i', 1000)
                expect('spawn', 9, 661, result=40 + n)
                expect('krand', result=16384 + n)
        run()
        require(get(p + 540, 'i') == get(p + 576, 'i') == (z,) and
                get(p + 670, 'h') == (6,) and get(p + 918, 'h') == (-2,), 'Water exit')
        if entering:
            require(get(p + 588, 'ii') == (-4096, 4096) and
                    all(get(sprite(40 + n) + 8, 'i') == (1000 + n,) for n in range(9)),
                    'Bubble order and impulses')
        else:
            require(get(p + 934, 'B') == (1,) and get(p + 804, 'h') == (0,), 'Surfacing')

    reset(4, tile=2605)
    put(hit(3) + 47, 'i', 2)
    run()
    require(get(hit(3) + 47, 'i') == (2,) and get(actor + 24, 'h') == (4,), 'Busy gate')
    put(hit(3) + 47, 'i', 1)
    expect('spawn', 3, 1261, result=20)
    expect('spawn', 7, 1261, result=21)
    change()
    run()
    moved((2250, 75, 37654))
    require(get(actor + 28, 'h') == (1234,) and get(hit(7) + 47, 'i') == (13,), 'Projectile')

    # Active enemies and these effect tiles never transfer.
    for tile in (1550, 1820, 1920, 2370, 2377, 921, 952, 1261, 1380, 1630,
                 2270, 2271, 2310, 2311, 2566, 2567):
        reset(1, tile=tile)
        put(actor + 42, 'h', 1)
        run()
        require(get(actor + 24, 'h') == (4,), 'Skipped actor ' + str(tile))

    for occupied in (True, False):
        reset(1, tile=1550)
        put(source + 17, 'B', 1)
        expect('checkcursectnums', 4, result=-1)
        expect('checkcursectnums', 6, result=2 if occupied else -1)
        if not occupied:
            change()
        run()
        require(get(actor + 24, 'h') == (4 if occupied else 6,), 'Occupied destination')

    for status in (12, 13):
        for gap in (4096, 4095):
            reset(status, tile=200, floor=0)
            put(actor + 8, 'i', 20000 + gap)
            if gap < 4096:
                change()
            run()
            require(get(actor + 24, 'h') == (6 if gap < 4096 else 4,), 'Sprite height limit')

    # Build's signed absolute value retains INT_MIN. In this case the
    # signed distance passes the test and the coordinate updates wrap.
    reset(4, tile=2605, floor=0)
    put(actor, 'iii', 2147483647, -600, 20000 - 2147483648)
    put(dest + 8, 'i', 2147483647)
    change()
    run()
    moved((-2147483648 + 1749, 75, -2147483648 + 4095))

    # A bubble can follow a moving projectile even when the ordinary status-5
    # path is blocked. Both transfers must survive the sector list mutation.
    reset(4, tile=2605, floor=0)
    put(sym['_nextspritesect'] + 18, 'h', 10)
    put(sym['_nextspritesect'] + 20, 'h', -1)
    put(sprite(10), '3i', 1, 2, 16001)
    put(sprite(10) + 14, 'h', 661)
    put(sprite(10) + 24, 'hh', 4, 5)
    change()
    change(10)
    run()
    moved((2250, 75, 44096))
    require(get(sprite(10), '3i') == (1751, 677, 44096), 'Saved sector list link')

    put(sym['_sintable'] + 1024, 'h', 16384)
    for tag, speed, z, allowed in ((1, 0, 20001, False), (1, 100, 19900, False),
                                   (1, -100, 19901, True), (2, 100, -9900, False),
                                   (2, -32768, -9999, True)):
        reset(4, tile=2605, tag=tag)
        put(actor + 8, 'i', z)
        put(actor + 36, 'h', speed)
        if allowed:
            expect('spawn', 9, 1380, result=32)
            if tag == 1:
                expect('movesprite', 32, -13, 0, 0, 0x10001)
            change()
        run()
        if allowed:
            moved((2250, 75, -30000 + abs(speed) if tag == 1 else 40000 - abs(speed)))
        else:
            require(get(actor + 24, 'h') == (4,), 'Projectile water boundary')

    reset(5, tile=1420, tag=2)
    put(actor + 8, 'i', -9999)
    put(actor + 36, 'h', -100)
    run()
    require(get(actor + 12, 'H') == (1,) and get(actor + 24, 'h') == (4,), 'Water silhouette')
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
                and r['source'] in ('game/actors', 'game/transprt')]
        require(len(rows) == 2 and {r['name'] for r in rows} == {actors, 'transprt'},
                'Missing or ambiguous transporter unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'transporter calls passed')


if __name__ == '__main__':
    main()
