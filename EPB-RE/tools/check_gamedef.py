"""Check GAMEDEF.C angle, token, contact and gravity helpers on synthetic records."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'getzrange': 10, 'badguy': 1, 'ssp': 2, 'floorspace': 1, 'ceilingspace': 1}
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    # A half-turn takes the sign of the difference in signed Build
    # coordinates (-1023..1024), including the special 0 <-> 1024 pair.
    values = (-32768, -2049, -1025, -1024, -1, 0, 1, 2, 511, 512, 1023,
              1024, 1025, 1536, 2046, 2047, 2048, 2049, 3072, 32767)
    for a in values:
        for b in values:
            delta = ((b - a + 1024) % 2048) - 1024
            if delta == -1024 and (b + 1023) % 2048 > (a + 1023) % 2048:
                delta = 1024
            result = call('getincangle', a, b)
            require(result == (delta & 65535), f'angle {a} to {b}')

    line, ctype = sym['_line_number'], sym['__IsTable']
    put(line - 2, 'HHH', 0xa1a2, 65535, 0xb1b2)
    # Synthetic Watcom class bits deliberately include the wrapped
    # entry at index zero and irrelevant low bits.
    table = bytes((0x20, 0x40, 0x80, 0x1f, 0x00, 0x08, 0x04)[i % 7] for i in range(256))
    put(ctype, '256s', table)
    for ch in range(256):
        result = call('ispecial', 0xabcd0000 | ch) & 255
        require(result == (ch in (10, 13, 32)), f'separator {ch}')
        require(get(line - 2, 'HHH') == (0xa1a2, 65535 if ch < 10 else 0, 0xb1b2),
                f'line counter and adjacent words {ch}')
        result = call('isaltok', 0xa1b20000 | ch) & 255
        expected = bool(table[(ch + 1) % 256] & 224 or ch in b'{}/*-_.')
        require(result == expected, f'token lookup {ch}')
    require(get(ctype, '256s') == (table,), 'class table changed')
    put(ctype, '256x')
    for ch in range(256):
        result = call('isaltok', ch) & 255
        require(result == (ch in b'{}/*-_.'), f'punctuation {ch}')
    put(line, 'H', 32767)
    call('ispecial', 10)
    require(get(line, 'H') == (32768,), 'signed line boundary')

    index, sector, other = 13, 7, 4095
    s, h = sym['_sprite'] + index * 44, sym['_hittype'] + index * 71
    r, near = sym['_sector'] + sector * 40, sym['_sprite'] + other * 44

    def setup(status, z=3000, vel=203, tag=0, gravity=176):
        put(s - 1, 'B44xB', 0x72, 0x73)
        put(h - 1, 'B71xB', 0x81, 0x82)
        put(s, 'iii', -115, 117, z)
        put(s + 24, 'hh', sector, status)
        put(s + 30, 'hh', other, 44)
        put(s + 36, 'h', vel)
        put(h + 15, 'h', 77)
        put(h + 19, 'ii', 197, -123)
        put(r, '40x')
        put(r + 4, 'ii', -8000, 16000)
        put(r + 34, 'h', tag)
        put(near, '44x')
        put(sym['_gc'], 'i', gravity)

    def bounds(z, radius, *, contact=0, falling=False):
        lz = stack - (32 if falling else 36)
        hz = lz + 4

        def deliver(x, y, height, room, ceil_addr, top, floor_addr, bottom, rad, mask):
            put(ceil_addr, 'i', -4200)
            put(floor_addr, 'i', 13000)
            put(top, 'i', 0)
            put(bottom, 'i', contact)

        expect('getzrange', -115, 117, z - 256, sector, h + 23, hz, h + 19, lz,
               radius, 65537, effect=deliver)

    def sentinels():
        require(get(s - 1, 'B44xB') == (0x72, 0x73) and
                get(h - 1, 'B71xB') == (0x81, 0x82), 'packed record boundary')

    # Only the listed moving statuses use getzrange. Projectiles
    # pass a smaller radius and keep their own owner exception.
    for status in (-1, 0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 13, 99):
        setup(status)
        ranged = status in (1, 2, 4, 6, 10)
        if ranged:
            bounds(3000, 4 if status == 4 else 127, contact=0xbfff)
        call('getglobalz', index)
        require(get(h + 19, 'ii') == ((13000, -4200) if ranged else (16000, -8000)),
                f'contact status {status}')
        sentinels()

    for status, flags, tile, pal, enemy, moving, owns, effect in (
            (1, 16, 532, 0, 1, 1, True, 'ignore'),
            (2, 32, 532, 0, 1, 1, True, 'ignore'),
            (1, 0, 400, 0, 1, 0, True, 'bounce'),
            (1, 0, 400, 1, 1, 0, True, 'ignore'),
            (4, 0, 400, 0, 1, 0, True, 'ignore'),
            (4, 0, 532, 0, 0, 0, True, 'sector'),
            (4, 0, 532, 0, 0, 0, False, 'ignore'),
            (4, 0, 532, 1, 1, 1, True, 'bounce'),
            (6, 0, 532, 0, 0, 1, False, 'bounce'),
            (6, 0, 531, 0, 0, 1, False, 'ignore'),
            (10, 8, 532, 1, 1, 0, True, 'ignore')):
        setup(status)
        put(near + 12, 'hhxB', flags, tile, pal)
        put(s + 30, 'h', other if owns else -1)
        bounds(3000, 4 if status == 4 else 127, contact=0xffff)
        if not (flags & 48):
            expect('badguy', near, result=enemy)
            if tile == 532 and (not enemy or pal == 1):
                expect('badguy', s, result=moving)
        if effect == 'bounce':
            def pushed(i, mask):
                require(get(s + 32, 'h') == (-256,) and get(h + 15, 'h') == (-4,),
                        'velocity and shadow before ssp')
            expect('ssp', index, 65537, effect=pushed)
        call('getglobalz', index)
        require(get(h + 19, 'ii') == ((16000, -8000) if effect == 'sector' else (13000, -4200)),
                f'contact bounds {effect}')
        require(get(h + 15, 'h') == ((-4,) if effect == 'bounce' else (77,)) and
                get(s + 32, 'h') == ((-256,) if effect == 'bounce' else (44,)), 'contact outcome')
        sentinels()

    # Exercise the exact water threshold, both sides of the terminal
    # velocity test, a negative gravity quotient and both landing paths.
    for status in (0, 1, 2, 4, 6, 10, 13):
        for tag, floor, ceiling, z, velocity, gravity, delta in (
                (0, 0, 0, 3000, 0, 176, 176),
                (0, 0, 1, 3000, -100, 179, 29),
                (0, 0, 1, 3000, -100, -179, -29),
                (2, 0, 0, 3000, 3122, 176, 29),
                (2, 0, 0, 3000, 3123, 176, 29),
                (2, 1, 0, 3000, 3123, 176, 0),
                (0, 1, 0, 3000, -200, 176, 0),
                (0, 0, 0, 3000, 6143, 176, 176),
                (0, 0, 0, 3000, 6144, 176, 176),
                (0, 0, 0, 3000, 6145, 176, 176),
                (0, 0, 0, 12568, 0, 176, 176),
                (0, 0, 0, 12744, -300, 176, 176),
                (0, 0, 0, 15744, -400, 176, 176),
                (0, 0, 0, 16200, -500, 176, 176)):
            setup(status, z, velocity, tag, gravity)
            expect('floorspace', sector, result=floor)
            if not floor:
                expect('ceilingspace', sector, result=ceiling)
            ranged = status in (1, 2, 6, 10)
            if ranged:
                bounds(z, 127, falling=True)
            floorz, ceilingz = (13000, -4200) if ranged else (16000, -8000)
            limit = floorz - 256
            speed = 3144 if tag == 2 and velocity > 3122 else velocity
            speed = 6144 if speed >= 6144 else speed + delta
            expected = (limit, 0) if z >= limit or z + speed >= limit else (z + speed, speed)
            call('makeitfall', index)
            require(get(h + 19, 'ii') == (floorz, ceilingz), 'fall bounds')
            require(get(s + 8, 'i24xh') == expected,
                    f'gravity status {status} z={z} v={velocity} tag={tag}')
            sentinels()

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
        rows = [r for r in registrations() if target in r['targets'] and r['name'] == 'gamedef']
        require(len(rows) == 1,
                'Missing or ambiguous game definition helpers')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'angle, token, contact and gravity calls passed')


if __name__ == '__main__':
    main()
