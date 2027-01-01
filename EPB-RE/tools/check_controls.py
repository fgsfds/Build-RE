"""Check in-game command dispatch, local controls, help and status bar with synthetic state."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'KB_KeyWaiting': 0, 'KB_Getch': 0, 'tolower': 1, 'addammo': 3, 'FTA': 2,
        'sendpacket': 3, 'KB_FlushKeyboardQueue': 0, 'operatesectors': 2, 'operateforcefields': 2,
        'CONTROL_GetInput': 1, 'screencapture': 2, 'CONTROL_ClearButton': 1,
        'strcpy': 2, 'strcat': 2, 'playmusic': 1, 'adduserquote': 1, 'wrap_strlen': 1,
        'RTS_NumSounds': 0, 'RTS_GetSound': 1, 'FX_PlayVOC3D': 6, 'FX_PlayWAV3D': 6,
        'cmenu': 1, 'FX_StopAllSounds': 0, 'clearsoundlocks': 0, 'vscrn': 0,
        'setbrightness': 2, 'printf': 1, 'puts': 1, 'ltoa': 3, 'rotatesprite': 12,
        'mini_text': 5, 'sprintf': 3, 'draw_inventory_count': 5, 'draw_weapon_amounts': 4,
    }
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl=('printf', 'sprintf'))
    update = target == 'update'

    def setval(key, value, fmt='i', offset=0):
        put(sym['_' + key] + offset, fmt, value)

    def read(key, fmt='i', offset=0):
        return get(sym['_' + key] + offset, fmt)[0]

    def key(index, pressed=1):
        setval('KB_KeyDown', pressed, 'B', index)

    def clear():
        setval('KB_KeyDown', b'', '128s')
        setval('control_buttons', b'', '8s')

    def button(index):
        pos = 4 * (index >> 5)
        bits = read('control_buttons', 'I', pos)
        setval('control_buttons', bits | (1 << (index & 31)), 'I', pos)
        expect('CONTROL_ClearButton', index)

    player = sym['_ps']
    phase = player + 844
    gm = player + 930
    score = sym['_score_text']

    def quote(index):
        expect('FTA', index, player)

    def flush():
        expect('KB_FlushKeyboardQueue')

    def typed(letter):
        expect('KB_KeyWaiting', result=1)
        expect('KB_Getch', result=ord(letter))
        expect('tolower', ord(letter), result=ord(letter.lower()))

    setval('numplayers', 1, 'h')
    setval('multimode', 1)
    setval('connectpoint2', -1, 'h')
    # Activation, multiplayer guard, menu guard and skill rejection.
    key(32)
    for players, recording, mode in [(2, 0, 0), (1, 1, 0), (1, 0, 1), (1, 0, 16)]:
        setval('numplayers', players, 'h')
        setval('recstat', recording)
        put(gm, 'B', mode)
        call('cheats')
        require(get(phase, 'h') == (0,), 'Command guard')
    put(gm, 'B', 4)
    call('cheats')
    require(get(phase, 'h') == (-1,), 'Armed')
    key(49)
    setval('player_skill', 4)
    quote(22)
    flush()
    call('cheats')
    require(get(phase, 'h') == (0,), 'Skill guard')
    setval('player_skill', 1)
    flush()
    call('cheats')
    clear()
    require(get(phase, 'h') == (1,) and not read('cheatbuflen', 'B'), 'Read mode')
    expect('KB_KeyWaiting')
    call('cheats')
    setval('cheatquotes', b'abc', '14s')
    typed('A')
    call('cheats')
    require(get(phase, 'h') == (1,) and read('cheatbuf', '2s') == b'a\0', 'Partial match')
    typed('x')
    call('cheats')
    require(get(phase, 'h') == (0,), 'Unknown prefix')
    put(phase, 'h', 1)
    typed('!')
    call('cheats')
    require(get(phase, 'h') == (0,), 'Punctuation')

    # Substitute one synthetic command at a time. Exercise every slot of
    # the 26-entry table, including slots unused by the supplied strings.
    def command(index, spelling='x', pattern=None):
        put(phase, 'h', 1)
        put(gm, 'B', 4)
        setval('cheatquotes', b'', '364s')
        setval('cheatquotes', (pattern or spelling).encode(), '14s', 14 * index)
        setval('cheatbuf', spelling[:-1].encode(), '10s')
        setval('cheatbuflen', len(spelling) - 1, 'B')
        typed(spelling[-1])

    sprite = sym['_sprite'] + 44 * 3
    hit = sym['_hittype'] + 71 * 3
    put(player + 832, 'h', 3)
    put(hit + 47, '24s', b'z' * 24)
    setval('max_player_health', 119)
    for slot, enabled in [(0, 1), (18, 0)]:
        command(slot)
        quote(17 if enabled else 18)
        flush()
        call('cheats')
        require(read('god', 'B') == enabled and get(sprite + 42, 'h') == (119,) and
                get(sprite + 12, 'h') == (257,) and get(hit + 47, '6i') == (0,) * 6, 'Health')
    for index in (1, 21):
        put(player + 979, '17s', b'')
        command(index)
        first = 9 if update else 6
        for slot in range(first, 17):
            setval('max_ammo', 10 * slot, offset=4 * slot)
            expect('addammo', slot, player, 10 * slot)
        if index == 1:
            quote(5)
        flush()
        if index == 21:
            quote(119)
        call('cheats')
        require(get(player + 979, '17B') == (0,) * first + (1,) * (17 - first), 'Weapon slots')
        if index == 1:
            require(get(player + 678 + 2 * (19 if update else 16), 'h') == (50,), 'Alternate slot')
    for slot, q in [(8, 5), (12, 37), (22, 120), (23, 121)]:
        command(slot)
        if slot >= 22:
            flush()
        quote(q)
        if slot < 22:
            flush()
        call('cheats')
        require(get(player + 822, 'h') == (7,) and get(player + 826, 'h') == (119,) and
                get(player + 906, 'h') == (399 if slot == 12 else 400,), 'Inventory')
    for digits, valid in [('106', True), ('107', False), ('211', True),
                          ('212', False), ('501', True), ('601', False)]:
        command(2, 'abcdef' + digits, 'abcdef###')
        flush()
        call('cheats')
        require(get(gm, 'B') == (36 if valid else 4,), 'Level guard')
        if valid:
            require(read('volume_number') == read('m_volume_number') == int(digits[0]) - 1 and
                    read('level_number') == read('m_level_number') == int(digits[1:]) - 1,
                    'Volume and level')
    setval('numplayers', 2, 'h')
    put(sym['_connectpoint2'], 'hh', 1, -1)
    command(10, 'abcde3', 'abcde#')
    expect('sendpacket', 0, score, 11)
    expect('sendpacket', 1, score, 11)
    flush()
    call('cheats')
    require(read('score_text', '4s') == bytes([5, 0, 4, 2]), 'Host restart')
    setval('numplayers', 1, 'h')
    setval('numsectors', 5, 'h')
    for i, tag in enumerate((-1, 32767, 2, 0x4003, 20)):
        setval('sector', tag, 'h', 40 * i + 34)
    command(6)
    expect('operatesectors', 4, 3)
    expect('operatesectors', 3, 3)
    expect('operateforcefields', 3, -1)
    quote(100)
    flush()
    call('cheats')
    require(read('sector', 'h', 154) == 3, 'Sector lock')
    for state, q in ((1, 111), (0, 1)):
        command(17)
        quote(q)
        flush()
        call('cheats')
        for name, size in (('show2dsector', 128), ('show2dwall', 1024)):
            require(read(name, f'{size}s') == bytes([255 * state]) * size, 'Map state')
    for slot, q in [(3, 0), (4, 22), (5, 21), (7, 0), (9, 0), (11, 105), (13, 0),
                    (14, 0), (15, 0), (16, 99), (19, 79), (20, 113), (24, 0), (25, 0)]:
        command(slot)
        if slot == 20:
            flush()
        if q:
            quote(q)
        if slot not in (7, 19, 20):
            flush()
        if slot == 24:
            expect('KB_KeyWaiting')
        call('cheats')
        if slot in (14, 15, 25):
            require(get(gm, 'B') == (8 if slot == 15 else 12,), 'End mode')
        else:
            require(get(phase, 'h') == (0,), 'Completed command')
    require(all(read(k, 'B') for k in ('actor_tog', 'debug_on', 'eog', 'clipping', 'cashman'))
            and read('coords_enabled') == read('tickrate') == 1, 'Toggle commands')

    # F12 is handled before the in-menu and command entry gates.
    put(phase, 'h', 0)
    put(gm, 'B', 1)
    setval('recstat', 2)
    expect('CONTROL_GetInput', None)
    key(88)
    expect('screencapture', sym['_capture_template'], 0)
    quote(103)
    call('nonsharedkeys')
    require(not read('KB_KeyDown', 'B', 88), 'Screenshot latch')
    put(gm, 'B', 4)
    setval('recstat', 0)
    setval('multimode', 2)
    setval('coop', 1)
    button(45)
    button(43)
    expect('FTA', 81, player + 1014)
    button(47)
    expect('FTA', 20, player + 1014)
    call('nonsharedkeys')
    require(read('screenpeek', 'h') == 1 and read('restorepalette', 'B'), 'Peer view')
    clear()
    button(45)
    call('nonsharedkeys')
    require(not read('screenpeek', 'h'), 'View wrap')
    clear()
    setval('inputloc', 3, 'h')
    setval('typebuf', b'old', '4s')
    flush()
    button(37)
    call('nonsharedkeys')
    require(get(gm, 'B') == (20,) and not read('inputloc', 'h') and
            not read('typebuf', 'B'), 'Chat key')
    put(gm, 'B', 4)
    clear()
    # Two Shift function keys select only the last message.
    for i in (42, 59, 68):
        key(i)
    line = sym['_ridecule'] + 9 * 40
    expect('adduserquote', line)
    expect('strcat', score + 1, line)
    expect('wrap_strlen', line, result=12)
    expect('sendpacket', 1, score, 13)
    call('nonsharedkeys')
    require(read('score_text', 'B') == 4 and
            not any(read('KB_KeyDown', 'B', i) for i in (59, 68)), 'Message selection')
    put(player + 812, 'hh', 1, 26)
    setval('music_select', 43, 'B')
    for index in (0, 1):
        key(63)
        expect('strcpy', score, sym['_playing_label'])
        expect('strcat', score, sym['_music_fn'] + 13 * index)
        expect('playmusic', sym['_selected_track'])
        expect('strcpy', sym['_fta_quotes'] + 26 * 64, score)
        quote(26)
        call('nonsharedkeys')
        require(read('music_select', 'B') == index, 'Label selection')
    clear()
    key(101)
    setval('SoundToggle', 1)
    setval('VoiceToggle', 1)
    for tag, routine in [(b'C', 'FX_PlayVOC3D'), (b'R', 'FX_PlayWAV3D')]:
        key(60)
        setval('rtsplaying', 0, 'B')
        put(0x512000, '1s', tag)
        expect('RTS_NumSounds', result=4)
        expect('RTS_GetSound', 1, result=0x512000)
        expect(routine, 0x512000, 0, 0, 0, 255, -2)
        expect('sendpacket', 1, score, 2)
        call('nonsharedkeys')
        require(read('score_text', '2s') == b'\x07\x02' and read('rtsplaying', 'B') == 7,
                'Voice key')
    clear()
    setval('multimode', 1)
    key(68)
    setval('ototalclock', 91)
    setval('ready2send', 1, 'B')
    expect('cmenu', 500)
    expect('FX_StopAllSounds')
    expect('clearsoundlocks')
    call('nonsharedkeys')
    require(get(gm, 'B') == (5,) and read('totalclock') == 91 and
            not read('ready2send', 'B'), 'Quit menu')
    put(gm, 'B', 4)
    put(player + 798, 'h', -1)
    setval('overhead_on', 2, 'B')
    setval('scrollmode', 1, 'B')
    key(1)
    expect('vscrn')
    button(8)
    quote(86)
    call('nonsharedkeys')
    require(read('last_overhead', 'B') == 2 and not read('overhead_on', 'B') and
            not read('scrollmode', 'B') and read('auto_run') == 1, 'Map escape and run')
    for mode in (2, 0, 1, 2, 0):
        clear()
        button(38)
        expect('vscrn')
        call('nonsharedkeys')
        require(read('overhead_on', 'B') == mode, 'Map cycle')
    put(player + 997, 'I', 0x514000)
    for initial, shift, final, message in [(0, 1, 28, 98), (28, 0, 0, 29), (12, 0, 16, 33)]:
        clear()
        setval('brightness', initial)
        key(87)
        key(54, shift)
        expect('setbrightness', final >> 2, 0x514000)
        quote(message)
        call('nonsharedkeys')
        require(read('brightness') == final, 'Brightness wrap')

    # The two printf calls have different argument counts. Check the
    # format pointer on both and all intermediate puts in order.
    put(0x510000, 'I', 0x510100)
    expect('printf', sym['_option_usage'])
    for topic in ('help level volume skill record demo monsters sound music respawn mode players '
                  'ai network interval group script order slot memory map name').split():
        expect('puts', sym['_option_' + topic])
    expect('printf', sym['_option_net'])
    call('comlinehelp', 0x510000)

    # Call the complete status routine directly. The linked digital
    # number helper passes values to ltoa. An empty conversion suppresses
    # glyph drawing, which check_hud covers separately.
    put(player, '1014s', b'')
    put(player + 832, 'h', 3)
    setval('xdim', 640)
    setval('ydim', 400)
    setval('screen_size', 4)
    setval('current_menu', 405)
    put(gm, 'B', 1)
    call('coolgaugetext', 0)
    put(gm, 'B', 4)
    setval('screen_size', 3)
    call('coolgaugetext', 0)
    put(sprite + 17, 'B', 1)
    remote, bomb = (18, 13) if update else (15, 10)
    put(player + 786, 'h', remote)
    put(player + 678 + 2 * bomb, 'h', 47)
    put(player + 908, 'h', 16)
    put(player + 910, 'h', 3)
    put(player + 971, 'B', 0)
    put(player + 976, 'B', 1)
    for offset, value in [(826, 50), (906, 125), (796, 100), (904, 80),
                          (852, 96), (902, 65), (924, 191)]:
        put(player + offset, 'h', value)

    def tile(x, y, pic, palette=0, flags=26):
        expect('rotatesprite', x << 16, y << 16, 65536, 0, pic, 0, palette, flags, 0, 0, 639, 399)

    def patch(left, top, right, bottom):
        expect('rotatesprite', 0, 166 << 16, 65536, 0, 2462, 4, 0, 218,
               left * 2, top * 2, right * 2 - 1, bottom * 2 - 1)

    def digits(value):
        expect('ltoa', value, None, 10)
        expect('wrap_strlen', None)

    icons = [2460, 2469, 2470, 2467, 2461, 2468, 2463]
    amounts = [50, 32, 4, 5, 8, 2, 95]
    for compact in (True, False):
        setval('screen_size', 4 if compact else 8)
        flags, shift = (26, 158) if compact else (154, 0)
        for icon in range(8):
            put(player + 969, 'B', icon)
            if compact:
                tile(5, 172, 30, 21)
                if icon:
                    tile(69, 170, 33, 21)
                digits(1)
                tile(37, 172, 31, 21)
            else:
                setval('status_changed', 1, 'B')
                patch(0, 0, 320, 200)
                expect('draw_weapon_amounts', player, 96, 182, -1)
                digits(1)
                digits(16)
            digits(47)
            if icon:
                tile(231 - shift, 179, icons[icon - 1], flags=flags)
                expect('mini_text', 262 - shift, 190, sym['_percent'], 6, flags)
                if compact:
                    expect('draw_inventory_count', 96, 194, amounts[icon - 1], 0, 10)
                if icon in (3, 5):
                    expect('mini_text', 258 - shift, 180, sym['_item_on'], 0, flags)
                elif icon == 4:
                    expect('mini_text', 254 - shift, 180, sym['_item_off'], 2, flags)
                elif icon >= 6:
                    expect('mini_text', 249 - shift, 180, sym['_automatic'], 2, flags)
                if not compact:
                    expect('draw_inventory_count', 254, 194, amounts[icon - 1], 0, 138)
            call('coolgaugetext', 0)
            if not compact:
                require(not read('status_changed', 'B'), 'Full refresh consumed')
                call('coolgaugetext', 0)

    # Partial redraws use scaled clip rectangles. The last counter
    # belongs to bit 16 while the first eight use bits 2 through 9.
    put(player + 674, 'h', 19)
    put(player + 908, 'h', 12)
    put(player + 822, 'h', 7)
    put(player + 924, 'h', 23)
    patch(275, 182, 299, 194)
    tile(275, 182, 2471, 23, 154)
    tile(288, 182, 2471, 21, 154)
    tile(281, 189, 2471, 0, 154)
    patch(20, 183, 43, 193)
    digits(19)
    patch(52, 183, 75, 193)
    digits(12)
    patch(250, 190, 261, 195)
    expect('draw_inventory_count', 254, 194, 11, 0, 138)
    call('coolgaugetext', 0)
    for i in range(1, 10):
        put(player + 678 + i * 2, 'h', 15 + i)
        put(player + 979 + i, 'B', 1)
        mask = (2 << i if i < 9 else 65536) | 1024
        expect('draw_weapon_amounts', player, 96, 182, mask)
        patch(196, 183, 219, 193)
        digits(47)
        call('coolgaugetext', 0)
        call('coolgaugetext', 0)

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
        names = {'keys', 'cheatsu' if target == 'update' else 'cheats',
                 'hudindu' if target == 'update' else 'hudindic'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous control or HUD units')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'command, key, help and gauge calls passed')


if __name__ == '__main__':
    main()
