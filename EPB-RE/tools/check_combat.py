"""Exercise the linked combat, interpolation and movement code on both releases."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'play_xyz': 5, 'krand': 0, 'updatesector': 3, 'checkhitwall': 6,
        'checkhitceiling': 1, 'cansee': 8, 'dist': 2, 'getangle': 2,
        'checkhitsprite': 2, 'clipmove': 10, 'setsprite': 4, 'changespritesect': 2,
    }
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs)
    require(sym['badguy_'] == sym['sprite_actor_'], 'Actor classifier alias')

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def hit(i):
        return sym['_hittype'] + 71 * i

    # Three live coordinates. The last two share the same negative delta.
    s = sprite(3)
    put(s, '3i', 9, 34, -30)
    for address in (s, s + 4, s + 8, s):
        call('setinterpolation', address)
    count = sym['_numinterpolations']
    require(get(count, 'i') == (3,) and get(sym['_oldipos'], '3i') == (9, 34, -30),
            'Register once per address')
    put(s, '3i', 2147483646, 31, -25)
    call('updateinterpolations')
    live = (-2147483646, 22, -34)
    put(s, '3i', *live)
    call('dointerpolations', 32768)
    require(get(s, '3i') == (-2147483648, 26, -30), 'Signed interpolation and wrap')
    call('restoreinterpolations')
    require(get(s, '3i') == live, 'Restore live positions')
    put(sym['_startofdynamicinterpolations'], 'i', 1)
    call('stopinterpolation', s)
    call('stopinterpolation', s + 4)
    require(get(count, 'i') == (2,) and get(sym['_curipos'], 'II') == (s, s + 8) and
            get(sym['_oldipos'] + 4, 'i') == (-25,) and get(sym['_bakipos'] + 4, 'i') == (-34,),
            'Protect static entry and compact all dynamic arrays')
    put(count, 'i', 2048)
    call('setinterpolation', s + 4)
    require(get(count, 'i') == (2048,), 'Full interpolation table')
    put(count, 'i', 0)

    # Call real registration helpers from the linked actor unit. Its
    # clear path only removes this wall and the opposite wall.
    sector = sym['_sector'] + 4 * 40
    wall = sym['_wall']
    put(s + 24, 'h', 4)
    put(sym['_startofdynamicinterpolations'], 'i', 0)
    put(sector, 'hh', 0, 1)
    put(wall + 10, 'h', 1)
    put(wall + 32 + 8, 'h', 2)
    call('setsectinterpolate', 3)
    require(get(count, 'i') == (6,), 'Track both endpoints and the opposite wall')
    call('clearsectinterpolate', 3)
    require(get(count, 'i') == (2,) and set(get(sym['_curipos'], '2I')) == {wall + 64, wall + 68},
            'Retain the opposite endpoint')
    call('stopinterpolation', wall + 64)
    call('stopinterpolation', wall + 68)
    require(get(count, 'i') == (0,), 'Remove remaining wall coordinates')

    for tile, flags, pal, valid in ((80, 1, 0, 1), (84, 3, 0, 1), (81, 1, 0, 0),
                                     (84, 0, 0, 0), (80, 1, 1, 0)):
        put(sector + 12, '3h', flags, flags, tile)
        put(sector + 21, 'B', pal)
        put(sector + 24, 'h', tile)
        for name in ('ceilingspace', 'floorspace'):
            require(call(name, 4) == valid, 'Both sky checks use the ceiling palette')

    # Keep slot tests independent of the C declarations. Player 2 owns sprite 3.
    p = sym['_ps'] + 2 * 1014
    shift = 3 if target == 'update' else 0
    ammo, owned = p + 678, p + 979
    put(s, '44s', b'')
    put(s, 'iii', 10, -15, 32)
    put(s + 34, 'h', 2)

    def reset_player():
        put(p, '1014s', b'')
        put(p + 786, 'hh', 3, -1)
        put(p + 794, 'h', -1)
        put(p + 820, 'h', 4)
        put(p + 832, 'h', 3)
        put(p + 838, 'h', 5)

    reset_player()
    for slot in range(17 + shift):
        put(sym['_max_ammo'] + slot * 4, 'i', 60 + slot)
        call('addammo', slot, p, 110)
        call('addammo', slot, p, -90)
    require(get(ammo, f'{17 + shift}h') == tuple(range(-30, -13 + shift)),
            'Per-slot ammo limits and negative quantities')
    if shift:
        require(get(p + 712, 'h') == (-13,), 'Ammo 17 overlaps wackedbyactor')

    for slot, sound in ((0, None), (10 + shift, None), (13 + shift, None),
                        (15 + shift, None), (6 + shift, 5), (7 + shift, 169), (11 + shift, 219)):
        reset_player()
        put(p + 997, '4B', 77, 66, 55, 44)
        put(owned + slot, 'B', 0)
        holster = sound == 5
        put(p + 977, 'B', int(holster))
        if sound:
            expect('play_xyz', sound, 3, 10, -15, 32)
        call('addweapon', p, slot)
        require(get(owned + slot, 'B') == (1,) and
                get(p + 786, '2h') == (slot, -1 if holster else 3) and
                get(p + 914, 'h') == (10 if holster else -1,) and
                get(p + 977, 'B') == (0,) and get(p + 820, 'h') == get(p + 838, 'h') == (0,),
                'Weapon grant, selection and holster reset')
        if slot == 11 + shift:
            require(get(owned + 16 + shift, 'B') == (1,) and
                    get(p + 997, '4B') == (77, 1 if shift else 66, 55, 44),
                    'Paired weapon grant and palette overlap')
            put(owned + 16 + shift, 'B', 0)
            expect('play_xyz', 219, 3, 10, -15, 32)
            call('addweapon', p, slot)
            require(get(owned + 16 + shift, 'B') == (0,), 'No duplicate paired grant')

    reset_player()
    inventory = (826, 906, 796, 904, 852, 902, 924)
    for field in inventory:
        put(p + field, 'h', 1)
    for icon, field in enumerate(inventory, 1):
        call('checkavailinven', p)
        require(get(p + 969, 'B') == (icon,), 'Inventory priority')
        put(p + field, 'h', -1)
    call('checkavailinven', p)
    require(get(p + 969, 'B') == (0,), 'No available inventory')

    for rounds in (-20, -21):
        reset_player()
        put(p + 794, 'h', 2)
        put(owned + 2, 'BB', 1, 1)
        put(ammo + 4, 'hh', rounds, 1)
        if rounds == -20:
            expect('play_xyz', 219, 3, 10, -15, 32)
        call('checkavailweapon', p)
        require(get(p + 794, 'h') == (-1,) and get(p + 786, 'h') == (2 if rounds == -20 else 3,),
                'Requested weapon threshold and current ammo')
    for choice, selected in ((0, 9), (3, 2), (4, 0)):
        reset_player()
        put(owned + 2, 'BB', 1, 1)
        put(ammo + 4, 'hh', -20, -21)
        put(owned + 9, 'B', 1)
        put(ammo + 18, 'h', 1)
        put(sym['_wchoice'] + 2 * 17 * 4, '10i', *([4] * 9 + [choice]))
        put(p + 977, 'B', 1)
        call('checkavailweapon', p)
        require(get(p + 786, 'hh') == (selected, 3) and get(p + 914, 'h') == (10,) and
                get(p + 977, 'B') == (0,), 'Last preference, zero alias or fallback')

    put(sym['_fta_on'], 'B', 1)
    put(s + 24, 'h', 4)
    for tile, pal, gap, tag, noclip, crushed in (
            (532, 0, 3072, 0, 0, False), (532, 0, 3071, 0, 1, False),
            (532, 0, 3071, 0, 0, True), (2120, 0, 20, 23, 0, False),
            (2120, 0, 20, 0, 0, True), (2120, 1, 8192, 0, 0, False),
            (2120, 1, 8191, 0x8000, 0, False), (2120, 1, 8191, 0, 0, True)):
        reset_player()
        put(s + 14, 'h', tile)
        put(s + 17, 'B', pal)
        put(s + 32, 'h', 30)
        put(sym['_clipping'], 'B', noclip)
        put(sector + 4, 'ii', -10, gap - 10)
        put(sector + 34, 'H', tag)
        require(call('ifsquished', 3, 2) == int(crushed and not pal), 'Clearance and palette')
        require(get(p + 812, 'hh') == ((100, 10) if crushed else (0, 0)), 'Linked quote')
        require(get(s + 32, 'h') == (0 if crushed and tile == 2120 else 30,), 'Actor stop')
    require(get(hit(3) + 1, 'h') == (2595,) and get(hit(3) + 5, 'h') == (1,), 'Frozen hit')

    # This table lives before the tested code. test_combat.py verifies its
    # original bytes and the relocation pointing to the first list number.
    order = (0, 1, 6, 10, 12, 2, 5)
    put(sym['_blast_order'], '7B', *order)

    def list_head(status, index):
        put(sym['_headspritestat'] + status * 2, 'h', index)
        if index >= 0:
            put(sym['_nextspritestat'] + index * 2, 'h', -1)

    def projectile(tile):
        for status in order:
            list_head(status, -1)
        put(s, '44s', b'')
        put(s, '3iHh', 0, 0, 300, 0, tile)
        put(s + 24, '4h', 4, 4, 0, 8)
        put(s + 42, 'h', 10)
        put(hit(7), '71s', b'')

    def radius(*bounds):
        call('hitradius', 3, 300, *(bounds or (10, 20, 30, 40)))

    # Two nearby walls share a sector neighbor. The second call must see
    # the first wall's result in the same native word at entry ESP - 20.
    put(wall, 'iihhh', 12, 20, 1, -1, 5)
    put(wall + 32, 'iihhh', 19, 41, 0, -1, 5)
    put(sector, 'hhi', 0, 2, 0)
    put(sector + 40, 'hhi', 2, 0, 1000000)
    hint = stack - 20

    def update(before, after):
        def trace(x, y, address):
            require(get(address, 'h') == (before,), 'Incoming sector hint')
            if before != after:
                put(address, 'h', after)
        return trace

    for initial in (4, -1):
        projectile(639)
        put(s + 20, 'B', 11)
        put(hint, 'h', initial)
        expect('checkhitceiling', 4)
        expect('updatesector', 7, 15, hint, effect=update(initial, 4))
        expect('cansee', 7, 15, 300, 4, 0, 0, 300, 4, result=1)
        expect('checkhitwall', 3, 0, 12, 20, 300, 639)
        expect('updatesector', 7, 15, hint, effect=update(4, -1))
        expect('krand')
        put(sym['_tempbuf'], 'hhh', -1, -1, -1)
        radius()
        require(get(sym['_tempbuf'], 'hhh') == (4, 5, -1), 'Visit neighbor only once')
    projectile(639)
    put(s + 20, 'B', 10)
    expect('krand')
    radius()

    # Walk all seven lists. Use a flammable tile to exercise the direct
    # hit path even for statuses that usually receive distance-based damage.
    projectile(638)
    expect('krand')
    for index, status in enumerate(order, 11):
        list_head(status, index)
        put(sprite(index) + 14, 'h', 951)
        expect('dist', s, sprite(index), result=1)
        expect('checkhitsprite', index, 3)
    radius()

    victim = sprite(7)
    injury = hit(7)
    for visible in (0, 1):
        projectile(638)
        list_head(0, 7)
        put(victim, '3iHh', 30, -25, 7000, 257, 2120)
        put(victim + 24, 'h', 5)
        expect('krand', result=0)
        expect('dist', s, victim, result=40)
        expect('cansee', 30, -25, 2904, 5, 0, 0, -3796, 4, result=visible)
        if visible:
            expect('checkhitsprite', 7, 3)
        radius()

    for distance, visible, low in ((99, 1, 30), (100, 1, 20), (199, 1, 20),
                                   (200, 1, 10), (299, 1, 10), (300, 1, 0), (25, 0, 0)):
        projectile(638)
        list_head(1, 7)
        put(victim, '44s', b'')
        put(victim, '3iHh', 30, -25, 7000, 257, 2566)
        put(victim + 24, 'hh', 5, 1)
        put(victim + 32, 'h', -5)
        put(victim + 42, 'h', 10)
        expect('krand', result=4096)
        expect('dist', s, victim, result=distance)
        if distance < 300:
            expect('cansee', 30, -25, 4952, 5, 0, 0, -2772, 4, result=visible)
        if low:
            expect('getangle', 30, -25, result=41)
            expect('krand', result=17)
        radius()
        expected_hit = (638, 41, low + 7, 8) if low else (0, 0, 0, 0)
        require(get(injury + 1, '4h') == expected_hit and
                get(victim + 32, 'h') == (40 if low else -5,), 'Damage bands, visibility and push')

    # Shrink skips its owner and small sprites. A full-size target gets
    # the special hit without a damage roll or knockback.
    for owner, size, affected in ((7, 24, False), (8, 23, False), (8, 24, True)):
        projectile(1646)
        put(s + 30, 'h', owner)
        put(s + 42, 'h', 0)
        put(victim + 20, 'B', size)
        put(injury + 5, 'h', 44)
        list_head(1, 7)
        expect('krand')
        if affected:
            expect('dist', s, victim, result=1)
            expect('cansee', 30, -25, 4952, 5, 0, 0, -2772, 4, result=1)
            expect('getangle', 30, -25, result=85)
        radius()
        expected_hit = (1646, 85, 0, 8) if affected else (0, 0, 44, 0)
        require(get(injury + 1, '4h') == expected_hit and get(victim + 32, 'h') == (-5,),
                'Shrink immunity and zero damage')

    # The player is measured at eye height but tested for visibility at
    # the original height. Equal endpoints still yield legal damage.
    projectile(638)
    list_head(10, 7)
    put(victim + 14, 'h', 532)
    put(victim + 26, 'h', 10)
    put(victim + 34, 'h', 2)
    put(p + 798, 'h', 9)
    list_head(1, 9)
    put(sprite(9) + 14, 'h', 621)
    put(sprite(9) + 34, 'h', 1)

    def eye_height(source, target):
        require(get(target + 8, 'i') == (7000 - 38 * 256,), 'Distance from player eye')

    expect('krand')
    expect('dist', s, victim, result=10, effect=eye_height)
    expect('cansee', 30, -25, 4952, 5, 0, 0, -2772, 4, result=1)
    expect('getangle', 30, -25, result=72)
    expect('krand', result=23)
    radius(12, 12, 12, 12)
    require(get(injury + 1, '4h') == (638, 72, 12, 8) and get(victim + 8, 'i') == (7000,) and
            get(sprite(9) + 34, 'h') == (0,), 'Player height restored and camera released')

    # Enter movesprite directly and through the adjacent ssp wrapper.
    mask = 0x010001
    h = hit(3)

    def mover(tile, status=1, size=24):
        put(s, '44s', b'')
        put(s, '3iHh', 201, -300, 4000, 257, tile)
        put(s + 18, 'B', 15)
        put(s + 20, 'BB', size, 7)
        put(s + 24, 'hhh', 4, status, 55)
        put(sym['_tilesizy'] + 2 * tile, 'h', 9)
        put(h, '71s', b'')
        put(h + 13, 'h', -1)
        put(h + 19, 'ii', 4010, 3990)

    def move(z=20):
        return call('movesprite', 3, -12, 16, z, mask)

    def clip(radius, collision=0, candidate=4):
        def slide(x, y, z, sect, *_):
            require(get(z, 'i') == (4000 - 2 * 7 * 9,) and get(sect, 'h') == (4,),
                    'Clip from sprite height and current sector')
            put(x, 'i', 210)
            put(y, 'i', -310)
            put(sect, 'h', candidate)
        expect('clipmove', s, s + 4, None, None, -12 << 13, 16 << 13, radius,
               1024, 1024, mask, effect=slide, result=collision)

    mover(42, status=5)
    put(s + 28, 'h', 0)
    put(s + 32, '3h', -12, 0, 19)
    put(sym['_sintable'] + 512 * 2, 'h', 16384)
    require(call('ssp', 3, mask) == 1 and get(s, '3i') == (189, -300, 4019),
            'Linked ssp and status 5 free movement')
    for tile, actor in ((0x23a, True), (2120, not shift), (532, bool(shift))):
        mover(tile, size=3)
        if actor:
            expect('setsprite', 3, 189, -284, 4020)
        else:
            clip(60)
        require(move() == 0 and get(s, '3i') == ((189, -284, 4020) if actor else (210, -310, 4010)),
                'Release-specific small actor classification')

    for tile in (635, 636, 637, 638, 639):
        mover(tile, status=4)
        clip(8)
        require(move(22) == 16388 and get(s + 8, 'i') == (4000,) and
                get(s + 12, 'H') == (257 if tile == 636 else 32,), 'Projectile floor contact')
    mover(638, status=4)
    clip(8, collision=0x8007)
    require(move(-20) == 0x8007 and get(s + 8, 'i') == (4000,) and get(s + 12, 'H') == (257,),
            'Ceiling equality is blocked and preserves a wall hit')

    for size, flags, radius_value in ((60, 0, 192), (61, 0, 1024), (10, 1, 60)):
        mover(0x23a, size=size)
        put(sym['_actor_flags'] + 0x23a, 'B', flags)
        clip(radius_value, collision=0xc002, candidate=5)
        expect('changespritesect', 3, 5)
        require(move() == 0xc002 and get(s + 28, 'h') == (823,) and
                get(s, '3i') == (210, -310, 4010), 'Actor clip radius, angle and sector')
    put(sym['_actor_flags'] + 0x23a, 'B', 0)

    for candidate in (5, -1):
        mover(0x23a)
        put(h + 13, 'h', 4)
        put(h + 47, 'i', 1)
        put(sym['_sector'] - 6, 'h', 0)
        clip(192, candidate=candidate)
        expect('krand', result=3000)
        expect('setsprite', 3, 201, -300, 4000)
        require(move() == 16384 + max(candidate, 0) and get(s, '3i') == (201, -300, 4000) and
                get(s + 28, 'h') == (952,), 'Reject foreign or invalid sector and undo move')
    if not shift:
        # At -1 retail reads a tag six bytes before sector[0] before clamping.
        for tag in (0, 1):
            mover(2120)
            put(sym['_sector'] - 6, 'h', tag)
            clip(292, candidate=-1)
            if tag:
                expect('krand', result=2010)
            expect('setsprite', 3, 201, -300, 4000)
            require(move() == 16384 and get(s + 28, 'h') == (2010 if tag else 55,),
                    'Native tag preceding sector array')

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
        names = {actors, 'sprclass', 'tilea', 'tileb', 'quotes', 'sndpos',
                 'combat' if target == 'retail-1.0' else 'combatu'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous actor units')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'combat and interpolation calls passed')


if __name__ == '__main__':
    main()
