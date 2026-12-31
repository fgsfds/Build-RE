"""Exercise linked status-4 paint, collision and team paths on synthetic records."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    update = target == 'update'
    stubs = {
        'deletesprite': 1, 'getglobalz': 1, 'movesprite': 5, 'FindDistance2D': 2,
        'krand': 0, 'spawn': 2, 'getangle': 2, 'checkhitwall': 6, 'checkhitsprite': 2,
        'checkhitceiling': 1, 'setsprite': 4, 'play_xyz': 5, 'next_player': 0,
        'switch_to_player': 3, 'draw_tag_tile': 6,
    }
    if update:
        stubs.update(draw_player_overlay=2, tag_line=5, tag_number=4, nextpage=0,
                     KB_FlushKeyboardQueue=0, KB_Getch=0, match_message=1)
    else:
        stubs['trigger_handler'] = 1
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    head = sym['_headspritestat'] + 8
    link = sym['_nextspritestat'] + 2 * 3
    shot = sym['_sprite'] + 44 * 3
    victim = sym['_sprite'] + 44 * 9
    hit = sym['_hittype'] + 71 * 3
    sector = sym['_sector'] + 40 * 4
    wall = sym['_wall'] + 32 * 5
    player = sym['_ps'] + 1014 * 2
    score = sym['_results']
    old = (100, -200, 8000)
    moved = (123, -211, 7950)
    other = (88, -18, 8900)
    stride = 44 if update else 16

    def slot(team, number):
        # Compute active addresses from the two production owner lookups.
        return sym['_sound_slots_' + team] - 4 + number * stride

    def reset(pic, width=14, lotag=0, follow=-1):
        put(head, 'h', 3)
        put(link, 'h', -1)
        put(shot, '44s', b'')
        put(shot, '3iHh', *old, 128, pic)
        put(shot + 20, 'BB', width, 131)
        put(shot + 24, '7h', 4, 4, 2047, 12, 47, follow, -300)
        put(hit, '71s', b'')
        put(hit + 19, 'ii', 8100, 7600)
        put(sector, '40s', b'')
        put(sector + 34, 'h', lotag)
        put(victim, '3iHh', *other, 256, 0)
        put(player + 656, 'i', 5)
        put(player + 930, 'h', 6)
        put(sym['_myconnectindex'], 'h', 2)
        put(score, '5i', 20, 21, 22, 23, 24)
        put(sym['_tagged_b'], 'i', 7)
        for team in 'ab':
            put(sym['_sound_count_' + team], 'i', 4)
            for j in range(-1, 8):
                put(slot(team, j), 'ii', 0, -1)
        if update:
            put(sym['_angle_delta'] + 12, 'i', 2)
            put(sym['_tagged_a'], 'i', 7)
        put(sym['_sintable'] + 2 * (1 if update else 2047), 'h', -4096)
        put(sym['_sintable'] + 2 * (513 if update else 511), 'h', 8192)

    def move(collision=0, lost=False):
        def advance(*args):
            put(shot, '3i', *moved)
            if lost:
                put(shot + 24, 'h', -1)
        expect('getglobalz', 3)
        expect('movesprite', 3, 23, -12, -50, 0x1000040, result=collision, effect=advance)

    def splat(pic, xyz=moved, ceiling=1):
        expect('play_xyz', 400, 3, *xyz)
        expect('checkhitceiling', 4, result=ceiling)
        call('moveweapons')
        require(get(shot + 12, 'Hh') == (32 if ceiling else 128, pic)
                and get(shot + 20, 'BB') == (28, 6), 'Splat tile, flags and repeat wrap')

    put(head, 'h', -1)
    call('moveweapons')
    reset(639)
    put(shot + 24, 'h', -1)
    put(link, 'h', 9)
    put(sym['_nextspritestat'] + 18, 'h', -1)
    put(victim + 24, 'h', 4)
    expect('deletesprite', 3, effect=lambda i: put(link, 'h', -1))
    call('moveweapons')
    require(get(hit + 35, '3i') == (0, 0, 0)
            and get(sym['_hittype'] + 71 * 9 + 35, '3i') == other, 'Saved next sprite')
    reset(638, follow=9)
    move(lost=True)
    expect('FindDistance2D', 35, -193, result=12)
    expect('deletesprite', 3)
    call('moveweapons')

    # Each failed parity check stops the nine-draw chain immediately.
    for odds in range(10):
        reset(635 if odds % 2 else 637)
        for _ in range(odds):
            expect('krand', result=3)
        if odds < 9:
            expect('krand', result=2)
        else:
            expect('deletesprite', 3)
        call('moveweapons')

    for pic, tag, width, random in ((639, 2, 10, None), (638, 1, 10, None),
                                    (638, 2, 9, None), (638, 2, 10, 0x72ff),
                                    (638, 2, 10, 0x7300)):
        reset(pic, width, tag)
        move()
        if random is not None:
            expect('krand', result=random)
            if random == 0x7300:
                expect('spawn', 3, 661)
        call('moveweapons')
        require(get(hit + 35, '3i') == old and get(shot, '3i') == moved
                and get(shot + 28, 'h') == (2049 if update else 2047,)
                and get(shot + 36, 'h') == (-50,), 'Projectile state and angle perturbation')

    put(wall, 'iih', 200, 80, 6)
    put(wall + 32, 'ii', 127, 198)
    for pic, tile, overlay in ((639, 560, 1), (639, 1, 560), (638, 560, 560), (639, 1, 1)):
        reset(pic, follow=9)
        put(wall + 16, 'hh', tile, overlay)
        move(0x8005)
        expect('FindDistance2D', 35, -193, result=256)
        if pic == 639 and 560 in (tile, overlay):
            expect('getangle', -73, 118, result=400)
            call('moveweapons')
            require(get(shot + 28, 'hh') == (799 if update else 801, 3), 'Mirror reflection')
        else:
            expect('checkhitwall', 3, 5, *moved, pic)
            splat(637 if pic == 638 else 635, ceiling=0)

    for tag, floor, collision in ((0, 7950, False), (0, 7949, True),
                                  (1, 3854, False), (1, 3853, True)):
        reset(639, lotag=tag)
        put(hit + 19, 'i', floor)
        move()
        if collision:
            expect('setsprite', 3, *old, effect=lambda *args: put(shot, '3i', *old))
            expect('checkhitceiling', 4)
            splat(635, old)
        else:
            call('moveweapons')

    for palette in (0, 1):
        reset(638)
        put(hit + 23, 'i', 7951)
        put(sector + 12, 'H', 1)
        put(sector + 21, 'B', palette)
        move(0x8005)
        expect('setsprite', 3, *old)
        if palette:
            expect('checkhitceiling', 4)
            splat(637)
        else:
            expect('deletesprite', 3)
            call('moveweapons')

    # Override the wall at distance 255. A sprite hit outranks the floor.
    # The team dispatch reads the victim tile again after checkhitsprite.
    def strike(pic, tile):
        reset(pic, follow=9)
        put(hit + 19, 'i', 7949)
        move(0x8005)
        expect('FindDistance2D', 35, -193, result=255)
        expect('checkhitsprite', 9, 3, effect=lambda *args: put(victim + 14, 'h', tile))
        if update and tile != 0:
            expect('play_xyz', 404, 9, *other)

    strike(639, 0)
    splat(635)
    for tile in (0x23c, 0x33c, 0x93c, 0xa3c, 0xb3c, 0xc3c, 0xd3c):
        strike(638, tile)
        if update:
            splat(637)
        else:
            expect('deletesprite', 3)
            call('moveweapons')

    for tile in (0x23a, 0x33a, 0x93a, 0xa3a, 0xb3a, 0xc3a, 0xd3a):
        strike(639, tile)
        put(slot('b', 1), 'ii', 1, 9)
        expect('play_xyz', 2, 9, *other)
        expect('deletesprite', 3)
        call('moveweapons')
        require(get(slot('b', 1), 'ii') == (1, 9) and get(score, '3i') == (20, 21, 22),
                'Different paint color')

    strike(638, 0xd3a)
    put(slot('b', 0), 'ii', 1, 9)
    put(sym['_tagged_b'], 'i', 6)
    expect('play_xyz', 2, 9, *other)
    expect('deletesprite', 3)
    call('moveweapons')
    require(get(sym['_tagged_b'], 'i') == (7,) and get(player + 930, 'h') == (6,),
            'Seventh tag preserves play state')

    for team, paint, tile in (('a', 639, 0xb3c), ('b', 638, 0xb3a)):
        for number, active in ((2, 1), (2, 0), (-1, 1)):
            strike(paint, tile)
            put(slot(team, number), 'ii', active, 9)
            if team == 'b':
                expect('play_xyz', 2, 9, *other)
            accepted = active and (number >= 0 or team == 'b' or not update)
            if team == 'b' and accepted:
                if update:
                    expect('match_message', 499)
                else:
                    expect('trigger_handler', sym['_nice'])
            expect('deletesprite', 3)
            call('moveweapons')
            a = int(accepted and team == 'a')
            b = int(accepted and team == 'b')
            require(get(slot(team, number), 'ii') == (active - a - b, 9)
                    and get(score, '5i') == (20 + 75*b, 21 + 100*b, 22 + 100*a, 23, 24)
                    and get(sym['_tagged_b'], 'i') == (7 + b,), 'Team score and slot')
            if update:
                require(get(sym['_tagged_a'], 'i') == (7 + a,)
                        and get(player + 930, 'h') == (1 if b else 6,), 'Team tag outcome')

    for replacement, count, paint in ((3, 7, 639), (-1, 7, 639), (1, 8, 639), (4, 7, 638)):
        reset(paint)
        put(victim + 14, 'h', 532)
        put(slot('a', 2), 'ii', 1, 9)
        move(0xc009)
        expect('checkhitsprite', 9, 3)
        if update or paint == 639:
            expect('next_player', result=replacement)
        if update:
            put(sym['_tagged_a'], 'i', count)
            expect('play_xyz', 404, 9, *other)
        switch = paint == 639 and replacement >= 0 and (count < 8 or not update)
        if switch:
            if update:
                expect('draw_player_overlay', 2, 65536)
                expect('draw_tag_tile', 160, 100, 635, 1, 0, 8)
                expect('tag_line', 150, 20, 0, 0, sym['_tagged'])
                expect('tag_line', 150, 30, 0, 0, sym['_switching'])
                expect('tag_number', 215, 30, replacement + 1, 1)
                expect('tag_line', 150, 40, 0, 0, sym['_press_key'])
                expect('nextpage')
                expect('KB_FlushKeyboardQueue')
                expect('KB_Getch')
            else:
                expect('draw_tag_tile', 150, 100, 635, 1, 0, 4)
            expect('switch_to_player', replacement, 2, 1)
        elif paint == 639:
            if update:
                expect('match_message', 498)
            else:
                expect('trigger_handler', sym['_lose'])
        expect('deletesprite', 3)
        call('moveweapons')
        require(get(score, '5i') == (20, 21, 122 if paint == 639 else 22, 23, 24),
                'Player score')
        if update:
            require(get(sym['_tagged_a'], 'i') == (count + switch,)
                    and get(player + 930, 'h') == (1 if paint == 639 and not switch else 6,)
                    and get(slot('a', 5), 'i') == (int(switch),)
                    and get(slot('a', replacement), 'i') == (int(switch),), 'Player switch')
        else:
            require(get(slot('a', 2), 'ii') == (int(paint != 639), 9), 'Tagged player')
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
        names = {'actors', 'slotaret', 'slotbret'} if target == 'retail-1.0' else {
            'actorsu', 'slotaupd', 'slotbupd'}
        names.update(('sprclass', 'sndpos'))
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous projectile unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'projectile calls passed')


if __name__ == '__main__':
    main()
