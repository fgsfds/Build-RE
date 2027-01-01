"""Exercise local input, changes of team member and per-player counters."""
import argparse
from itertools import product
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    update = target == 'update'
    stubs = {
        'CONTROL_GetInput': 1, 'FTA': 2, 'swap_member_word': 4,
        'checkavailinven': 1, 'stop_last_voice': 1, 'shoot': 2, 'checkhitswitch': 3,
        'krand': 0, 'spawn': 2,
    }
    if update:
        stubs.update(deletesprite=1, resetweapons=1)
    else:
        stubs.update(setpal=1)
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs)
    if update:
        # Check all aliases of the three whole records. The original leaves
        # an observable copy in scratch. Surround the unaligned array with
        # sentinels so a rounded copy or an extra DWORD is also detected.
        base = 0x4a0000
        records = [bytes(range(i, i + 44)) for i in (0, 44, 88)]
        for first, second, scratch in product(range(3), repeat=3):
            put(base, '134s', b'<' + b''.join(records) + b'>')
            call('swap_records', base + 1 + 44 * first, base + 1 + 44 * second,
                 base + 1 + 44 * scratch)
            result = records.copy()
            result[scratch] = result[first]
            result[first] = result[second]
            result[second] = result[scratch]
            require(get(base, '134s') == (b'<' + b''.join(result) + b'>',),
                    f'Record exchange {first}, {second}, {scratch}')

    player = sym['_ps'] + 1014
    loc = sym['_loc']
    sprites = sym['_sprite']

    def setval(name, value, fmt='i', offset=0):
        put(sym['_' + name] + offset, fmt, value)

    def read(name, fmt='i', offset=0):
        return get(sym['_' + name] + offset, fmt)[0]

    def poll(*buttons, dx=0, dz=0, dyaw=0):
        setval('control_buttons', sum(1 << i for i in buttons), 'Q')
        expect('CONTROL_GetInput', stack - 52,
               effect=lambda p: put(p, '6i', dx, 0, dz, dyaw, 0, 0))

    def packet(avel=0, horz=0, forward=0, side=0, bits=0):
        call('getinput', 1)
        actual = get(loc, 'bbhhI')
        require(actual == (avel, horz, forward, side, bits), f'Input packet {actual}')

    setval('numplayers', 1, 'h')
    if update:
        setval('myconnectindex', 1, 'h')
    setval('panel_timer', 1)
    setval('panel_period', 10)
    setval('move_speed', 20)
    setval('sintable', 16384, 'h', 512 * 2)
    setval('sintable', -16384, 'h', 1536 * 2)

    # Menu, typing and paused input retain only the quit flag.
    setval('gamequit', 1, 'B')
    for mode, pause in ((1, 0), (16, 0), (4, 1)):
        put(player + 930, 'B', mode)
        setval('pause_on', pause, 'h')
        poll(5, 19, dz=-64)
        packet(bits=1 << 26)
    setval('gamequit', 0, 'B')
    setval('KB_KeyDown', 1, 'B', 89)
    setval('KB_KeyDown', 1, 'B', 1)
    poll()
    packet(bits=(1 << 21) | (1 << 31))
    setval('KB_KeyDown', b'', '128s')
    setval('pause_on', 0, 'h')

    # A multiplayer command replaces the complete bit field.
    setval('multiflag', 1, 'b')
    setval('multiwhat', 1, 'b')
    setval('multipos', 6, 'b')
    poll(9, 10, 5)
    packet(bits=(1 << 17) | (1 << 18) | (6 << 19))
    require(read('multiflag', 'b') == 0, 'Command consumed')

    for button, bit in ((9, 0), (10, 1), (5, 2), (17, 3), (18, 4), (7, 5), (13, 6),
                        (14, 7), (48, 12), (11, 13), (12, 14), (34, 15), (35, 16),
                        (41, 18), (42, 19), (30, 20), (49, 22), (32, 24), (33, 25),
                        (31, 27), (36, 28), (6, 29), (29, 30)):
        poll(button)
        packet(bits=1 << bit)
    for number in range(1, 9):
        put(player + 786, 'h', 0)
        poll(18 + number)
        packet()
        selected = number if update or number <= 5 else 0
        require(get(player + 786, 'h') == (selected,), f'Weapon {number}')

    poll(46, dz=372)
    expect('FTA', 45, player)
    packet(horz=2, bits=1 << 23)
    setval('mouseflip', 1)
    poll(46, dz=372)
    packet(horz=-2, bits=1 << 23)
    poll()
    packet(bits=1 << 23)
    poll(46)
    expect('FTA', 44, player)
    packet()
    setval('MouseAiming', 1)
    setval('CONTROL_JoystickEnabled', 1)
    poll(46, 7, dz=372)
    packet(horz=-4, bits=(1 << 5) | (1 << 23))
    poll(4, 2, dyaw=64)
    packet(side=-1024)
    setval('totalclock', 5)
    poll(3)
    packet(avel=5)
    setval('totalclock', 15)
    poll(3)
    packet(avel=10)
    setval('scrollmode', 1, 'B')
    setval('overhead_on', 1, 'B')
    poll(0, dyaw=-128)
    packet()
    require((read('folfvel'), read('folavel')) == (40, -2), 'Map velocities')
    setval('scrollmode', 0, 'B')
    setval('fricxv', -1)
    setval('fricyv', 3)
    setval('numplayers', 2, 'h')
    setval('myang', 512, 'h')
    poll(0)
    packet(forward=-1, side=1283)
    setval('numplayers', 1, 'h')
    setval('fricxv', 0)
    setval('fricyv', 0)

    # Recovery and running consume the old speed for this tick.
    put(player + 648, 'i', 78)
    setval('panel_timer', 80 if update else 30)
    poll(0)
    packet(forward=1280)
    require(get(player + 648, 'i') == (79,) and read('move_speed') == 22 and
            read('panel_period') == (11 if update else 12), 'Recovery tick')
    setval('panel_timer', 20 if update else 100)
    poll(7, 1)
    packet(forward=-2816, bits=32)
    require(get(player + 648, 'i') == (78,) and read('move_speed') == (19 if update else 21)
            and read('panel_period') == (9 if update else 10), 'Running tick')
    setval('move_speed', 3)
    setval('panel_period', 4)
    poll(7, 1)
    packet(forward=-384, bits=32)
    require(read('move_speed') == 1 and read('panel_period') == 2, 'Minimum speed')
    setval('panel_timer', 1)
    poll(dx=-5000, dyaw=20000, dz=320000)
    packet(avel=127, forward=-16704, side=-16704)
    require((read('vel'), read('svel')) == (-2570, 2570), 'Axis limits')

    # For the external swap compare EAX, EDX and the live ECX at every
    # call. Swap exactly four bytes in the two synthetic records. The
    # original helper's DOS scratch address is never dereferenced here.
    stride = 44 if update else 16
    slot = sym['_home']
    other = slot + stride
    src = sprites + 44 * 2
    dst = sprites + 44 * 4
    current = sprites + 44 * 3
    put(player + 832, 'h', 3)
    setval('game_mode', 1)

    def exchange(a, b, _unused, _flag):
        left, = get(a, 'I')
        right, = get(b, 'I')
        put(a, 'I', right)
        put(b, 'I', left)

    def switch(replace):
        put(player + 656, 'i', 0)
        put(slot, '4i', src, 1, 2, 5)
        put(other, '4i', dst, 1, 4, 7)
        put(dst, '3i', -8, 20, 300)
        put(dst + 28, '2h', 1750, 32)
        put(player + 532, '3i', 52, 70, 80)
        put(current + 8, 'i', 230)
        setval('switch_delay', 3 if replace else 0)

        def swap(a, b):
            expect('swap_member_word', a, b, None, replace, effect=exchange)

        if not replace:
            poll(20)
        swap(dst, player + 532)
        swap(dst + 4, player + 536)
        swap(dst + 8, current + 8 if update else player + 540)
        swap(dst + 28, player + 664)
        swap(other + 16 if update else dst + 14, slot + 16 if update else src + 14)
        swap(other + 8, slot + 8)
        if update:
            expect('resetweapons', 1)
        swap(stack - (16 if replace else 72), player + 656)
        if replace:
            if update:
                expect('deletesprite', 4)
            call('switch_to_player', 1, 1, 1)
        else:
            packet()
        require(get(player + 532, '3i') == (-8, 20, 10000 if update else 300), 'Player location')
        require(get(dst, '3i') == (52, 70, 230 if update else 80), 'Other location')
        require(get(player + 664, '2h') == (1750, 32), 'Angle pair')
        require(get(player + 786, 'h') == (7,) and get(player + 656, 'i') == (1,), 'Loadout')
        require(get(slot + 4, '2i') == (1 - replace, 4) and get(other + 8, 'i') == (2,),
                'Active slot and owners')
        if update:
            require(read('counter', offset=8) == -1 and get(other + 40, 'i') == (1,),
                    'Update team markers')
        require(read('switch_delay') == (3 if update else 5), 'Switch delay')

    switch(0)
    switch(1)
    call('switch_to_player', 0, 1, 0)
    require(read('switch_delay') == (3 if update else 4), 'Inactive slot order')

    # The eighth control selects a member in retail. The update
    # restricts it to direct weapon selection outside team mode.
    put(slot + 7 * stride + 4, 'i', 1)
    setval('switch_delay', 2)
    poll(26)
    packet()
    require(read('switch_delay') == (2 if update else 1), 'Eighth control')

    # Expire four inventory items at once, trigger a kick, and check
    # that only the retail path calls the palette routine.
    put(player, '1014s', b'')
    put(player + 832, 'h', 3)
    put(player + 612, 'I', 0x7fffffff)
    put(player + 600, 'i', 5669)
    put(player + 977, 'B', 1)
    put(player + 906, 'h', 1)
    put(player + 976, 'B', 1)
    put(player + 852, 'h', 1)
    put(player + 796, 'h', 1)
    put(player + 971, 'B', 1)
    put(player + 904, 'h', 1)
    put(player + 850, 'h', 9)
    put(current + 34, 'h', 1)
    put(current + 42, 'h', 100)
    expect('checkavailinven', player)
    expect('checkavailinven', player)
    if not update:
        expect('setpal', player)
    expect('checkavailinven', player)
    expect('checkavailinven', player)
    expect('stop_last_voice', 50)
    expect('stop_last_voice', 49)
    expect('shoot', 3, 2521)
    require(call('doincrements', player) & 255 == 0, 'Counter result')
    require(get(player + 612, 'I') == (0x80000000,), 'Time wrap')
    require(get(player + 914, 'h') == (10,) and get(player + 977, 'B') == (0,), 'Holster')
    require(get(player + 910, 'h') == (-1,) and get(player + 976, 'B') == (0,)
            and get(player + 971, 'B') == (0,), 'Inventory state')

    for use_sprite in (0, 1):
        for palette, mask in ((0, 6), (21, 5), (23, 3), (19, 7)):
            destination = sprites + 44 * 6 + 17 if use_sprite else sym['_wall'] + 32 * 6 + 21
            put(destination, 'B', palette)
            put(player + 810, 'h', 11)
            put(player + 816, '2h', 6, 6 if use_sprite else -1)
            put(player + 822, 'h', 7)
            expect('checkhitswitch', 1, 6, use_sprite)
            call('doincrements', player)
            require(get(player + 822, 'h') == (mask,) and get(player + 818, 'h') == (-1,),
                    f'Access card {use_sprite}/{palette}')
    put(player + 810, 'h', 20)
    put(player + 902, 'h', 1)
    put(sym['_sector'] + 34, 'h', 2)
    expect('FTA', 76, player)
    call('doincrements', player)
    require(get(player + 810, 'h') == (0,) and get(player + 969, 'B') == (6,), 'Equip scuba')
    expect('checkavailinven', player)
    call('doincrements', player)
    require(get(player + 974, 'B') == (0,), 'Scuba depleted')
    call('doincrements', player)
    require(get(player + 848, 'h') == (32,), 'Underwater damage')

    splats = (1, 3, 4, 5, 7) if update else (1, 2, 3, 4, 5)
    for weapon in range(-1, 18):
        for choice in range(2):
            put(player + 786, 'h', weapon)
            if 1 <= weapon < 17:
                expect('krand', result=choice)
                setval('weapon_sprites', 1010 + weapon, 'h', weapon * 2)
                if choice or weapon in splats:
                    expect('spawn', 3, 1010 + weapon if choice else 637)
            call('checkweapons', player)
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
        names = ({'swaprec', 'swplayu', 'getinpu', 'incru'} if target == 'update' else
                 {'swplayer', 'getinput', 'incr'})
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous local input units')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'input, switch and inventory calls passed')


if __name__ == '__main__':
    main()
