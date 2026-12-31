"""Check actor execution and the retail CON interpreter in isolated x86 memory."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def execution(target, objects, sections, rows, build):
    stubs = {'badguy': 1, 'deletesprite': 1, 'parse': 0, 'move': 0, 'changespritestat': 2}
    sym, put, get, expect, call, _, calls = scripted_game(target, objects, sections, rows, build, stubs)
    script, action = 0x4a1000, 0x4a1100
    index, player, distance = 4095, 2, -8123
    actor = sym['_sprite'] + index * 44
    hit = sym['_hittype'] + index * 71
    temp = hit + 47
    owner = sym['_ps'] + player * 1014

    def setup(tile=532, sector=1023, status=1, sleep=3):
        put(actor, '44x')
        put(actor + 14, 'h', tile)
        put(actor + 24, 'hh', sector, status)
        put(hit, '71x')
        put(hit + 17, 'h', sleep)
        put(owner + 854, 'h', index)
        put(owner + 1012, 'B', 255)
        put(sym['_actorscrptr'] + tile * 4, 'I', script)
        put(sym['_killit_flag'], 'B', 93)
        put(sym['_insptr'], 'I', 0x55443322)
        for name in ('_respawn_items', '_respawn_monsters'):
            put(sym[name], 'i', 0)

    def run():
        call('execute', index, player, distance)
        for key, fmt, value in (('_g_i', 'h', index), ('_g_p', 'h', player), ('_g_x', 'i', distance),
                                ('_g_sp', 'I', actor), ('_g_t', 'I', temp)):
            require(get(sym[key], fmt) == (value,), 'actor context ' + key)

    def parse(flag=0):
        def first():
            require(get(sym['_insptr'], 'I') == (script + 16,), 'skip four header words')
            require(get(sym['_killit_flag'], 'B') == (0,), 'reset kill flag')
            put(sym['_killit_flag'], 'B', flag)

        expect('parse', result=0x5500, effect=first)
        expect('parse', result=1)

    setup()
    put(sym['_actorscrptr'] + 532 * 4, 'I', 0)
    run()
    require(get(sym['_killit_flag'], 'B') == (93,) and
            get(sym['_insptr'], 'I') == (0x55443322,), 'missing actor script')
    for sector, enemy in ((-1, 1), (1024, 0)):
        setup(sector=sector)
        expect('badguy', actor, result=enemy)
        expect('deletesprite', index)
        run()
        require(get(owner + 1012, 'B') == (0 if enemy else 255,), 'bad-sector kill counter')

    for delay, step, frame, expected in (
        (7, 2, 2, (8, 2, 7)), (6, 2, 2, (9, 4, 0)), (6, -2, -4, (9, 0, 0)),
        (6, 2, 4, (9, 0, 0)), (7, -2, 7, (8, 0, 7)),
    ):
        setup(sector=0, status=0)
        put(temp + 8, 'iiI', 8, frame, action)
        put(action, 'iiiii', 98, 3, 12, step, delay)
        put(actor + 38, 'h', 3)
        parse()
        expect('move')
        run()
        require(get(temp + 8, 'ii') + get(actor + 38, 'h') == expected, 'frame step and wrap')

    for flag, squashed in ((1, index), (1, index - 1), (2, index)):
        setup(status=0)
        put(owner + 854, 'h', squashed)
        parse(flag)
        if flag == 1:
            expect('deletesprite', index)
        else:
            expect('move')
        run()
        want = -1 if flag == 1 and squashed == index else squashed
        require(get(owner + 854, 'h') == (want,), 'squashed actor ownership')

    for enemy, size, health, respawn, cstat, sleep, expected in (
        (1, 60, 0, 0, 0, 2, 1), (1, 61, 0, 0, 0, 2, 2),
        (1, 30, 0, 1, 0, 2, 2), (1, 30, 1, 1, 0, 2, 1),
        (0, 61, 0, 1, 0x8000, 2, 2), (0, 30, 0, 2, 0x8000, 2, 1),
        (0, 30, 0, 1, 0, 1, 1), (0, 30, 0, 0, 0, 0, 0),
    ):
        setup(sleep=sleep)
        put(actor + 12, 'H', cstat)
        put(actor + 20, 'B', size)
        put(actor + 42, 'h', health)
        put(sym['_respawn_monsters' if enemy else '_respawn_items'], 'i', respawn)
        parse()
        expect('move')
        expect('badguy', actor, result=enemy)
        if sleep == 1:
            expect('changespritestat', index, 2)
        run()
        require(get(hit + 17, 'h') == (expected,), 'active actor sleep')

    # Sleep is tested after move, including the endpoints of each tile range.
    accepted = {675, 904, 1026, 1062, 1227, 1228, 1229, 1232, 1238, 1240, 2566}
    for tile in sorted(accepted | {674, 903, 1025, 1063, 1226, 1230, 1233, 1239, 2567}):
        setup(tile, sleep=1)
        parse()
        expect('move', effect=lambda: put(actor + 26, 'h', 6))
        if tile in accepted:
            expect('changespritestat', index, 2)
        run()
    return len(calls)


def interpreter(target, objects, sections, rows, build):
    stubs = {'parseifelse': 1, 'spawn': 2, 'addammo': 3, 'addweapon': 2, 'krand': 0,
             'play_sprite_sound': 2, 'stop_last_voice': 1, 'hitradius': 6}
    sym, put, get, expect, call, _, calls = scripted_game(target, objects, sections, rows, build, stubs)
    script, sub = 0x4a1000, 0x4a1100
    index, player = 17, 3
    actor = sym['_sprite'] + index * 44
    hit = sym['_hittype'] + index * 71
    temp = hit + 47
    owner = sym['_ps'] + player * 1014

    def setup():
        for key, fmt, val in (('_g_i', 'h', index), ('_g_p', 'h', player), ('_g_sp', 'I', actor),
                              ('_g_t', 'I', temp), ('_killit_flag', 'B', 0), ('_g_x', 'i', 410)):
            put(sym[key], fmt, val)
        put(actor, '44x')
        put(actor + 14, 'h', 532)
        put(actor + 24, 'h', 3)
        put(hit, '71x')
        put(owner, '1014x')

    def step(*words, advance=None, done=0, flag=0):
        put(script, 'I' * len(words), *words)
        put(sym['_insptr'], 'I', script)
        require(call('parse') & 255 == done, 'parse result ' + str(words))
        length = len(words) if advance is None else advance
        require(get(sym['_insptr'], 'I') == (script + length * 4,), 'cursor ' + str(words))
        require(get(sym['_killit_flag'], 'B') == (flag,), 'kill flag ' + str(words))

    for opcode in (0, 1, 19, 20, 39, 54, 55, 57, 60, 76, 79, 98, 107, 108, 112, 113, 114, 118,
                   0xffffffff):
        setup()
        step(opcode, advance=0, flag=1)
        step(117, advance=0, flag=1, done=1)
    setup()
    for opcode in (4, 12, 18):
        step(opcode, advance=0, done=1)
    step(30, done=1)
    step(115, advance=0)
    for opcode in (16, 106):
        step(opcode)
    put(sym['_fscore'], 'I', 0xfffffffe)
    put(sym['_oscore'], 'I', 19)
    step(117)
    require(get(sym['_fscore'], 'I') == (98,), 'first score wraps')
    step(116)
    require(get(sym['_oscore'], 'I') == (119,), 'second score')
    put(sub, 'III', 116, 117, 18)
    step(17, sub)
    step(29, 117, 30)
    require(get(sym['_fscore'], 'I') + get(sym['_oscore'], 'I') == (298, 219), 'state and block')

    for opcode, x, bound, result, sleep in ((8, 409, 410, 1, 0), (8, 410, 410, 0, 0),
                                            (9, 16384, 410, 1, 0), (9, 16385, 16385, 0, 1536)):
        put(sym['_g_x'], 'i', x)
        expect('parseifelse', result)
        step(opcode, bound, advance=1)
        require(get(hit + 17, 'h') == (sleep,), 'distance and sleep threshold')
    put(temp, '6i', 5, 6, 7, 8, 9, 10)
    step(7, sub)
    require(get(temp, '6i') == (5, 6, 0, 0, sub, 10), 'action reset')
    put(sub, 'III', 40, 41, 8)
    expect('krand', result=2050)
    step(24, sub)
    require(get(temp, '6i') == (0, 41, 0, 0, 40, sub) and
            get(actor + 28, 'h') == (2,), 'AI action and random angle')
    step(99, 25, 18)
    step(28, 35, 12)
    require(get(actor + 20, 'BB') == (26, 17), 'signed size steps')
    for sector in (-1, 0, 1023, 1024):
        put(actor + 24, 'h', sector)
        if 0 <= sector < 1024:
            expect('spawn', index, 672)
        step(31, 672)
    expect('hitradius', index, 21, 22, 23, 24, 25)
    step(50, 21, 22, 23, 24, 25)

    # Run both 11-entry secondary switches, including holes and the overrun path.
    put(sym['_max_player_health'], 'i', 100)
    for item in range(12):
        put(owner, '1014x')
        step(48, item, 103)
        expect('parseifelse', int(item == 6))
        step(75, item, 103, advance=2)
        expect('parseifelse', int(item not in (1, 5, 8, 11)))
        step(75, item, 104, advance=2)

    put(owner, '1014x')
    put(sym['_coop'], 'i', 1)
    put(sym['_multimode'], 'i', 2)
    put(actor + 30, 'h', index)
    put(owner + 892, 'h', 15)
    expect('parseifelse', 1)
    step(94, 1, advance=1)
    require(get(owner + 890, 'hh') == (532, 16), 'last available weapon record')
    step(94, 1, advance=1)
    expect('parseifelse', 1)
    step(94, 0, advance=1)
    put(owner + 678 + 6, 'h', 7)
    put(sym['_max_ammo_amount'] + 12, 'i', 8)
    expect('addammo', 3, owner, 9)
    step(2, 3, 9)
    put(owner + 678 + 6, 'h', 8)
    step(2, 3, 9, advance=1, flag=2)
    setup()
    for count in (0, 1):
        put(sym['_sample_state'] + 13 * 41 + 9, 'i', count)
        if not count:
            expect('play_sprite_sound', 41, index)
        step(87, 41)
        if count:
            expect('stop_last_voice', 41)
        step(89, 41)
    return len(calls)


def nested(target, objects, sections, rows, build):
    # Run execute -> parse -> parseifelse -> parse on synthetic words.
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, {'move': 0, 'deletesprite': 1})
    script, index, player = 0x4a1000, 18, 1
    actor = sym['_sprite'] + index * 44
    put(actor, '44x')
    put(actor + 14, 'h', 532)
    put(sym['_actorscrptr'] + 532 * 4, 'I', script)
    put(sym['_fscore'], 'I', 0)
    put(sym['_oscore'], 'I', 0)
    put(script, '16x9I', 8, 12, script + 32, 117, 10, script + 44, 116, 4, 4)
    for distance in (11, 12):
        expect('move')
        call('execute', index, player, distance)
    require(get(sym['_fscore'], 'I') + get(sym['_oscore'], 'I') == (100, 100), 'nested branches')
    put(script + 16, 'I', 22)
    expect('deletesprite', index)
    call('execute', index, player, 2)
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
    units = {r['name']: r for r in registrations()}
    for target, info in versions.items():
        def check(fn, *names):
            return fn(target, info['objects'], layout[target], [units[n] for n in names], args.build)

        count = check(execution, 'execute')
        print(target, count, 'actor execution calls passed')
        if target == 'retail-1.0':
            count = check(interpreter, 'conparse')
            count += check(nested, 'execute', 'conparse', 'condefs')
            print(target, count, 'interpreter and integrated calls passed')


if __name__ == '__main__':
    main()
