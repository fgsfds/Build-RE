"""Exercise the linked game packet, timer, cache, chat and recognition code in memory."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'gameexit': 1, 'getpacket': 2, 'loadplayer': 1, 'strcpy': 2, 'adduserquote': 1,
        'sound': 1, 'resetweapons': 1, 'resetinventory': 1, 'newgame': 3, 'enterlevel': 1,
        'RTS_GetSound': 1, 'FX_PlayVOC3D': 6, 'FX_PlayWAV3D': 6, 'printf': 2,
        'getoutputcirclesize': 0, 'getinput': 1, 'computergetinput': 2, 'sendpacket': 3,
        'sprintf': 3, 'draw_text': 6, 'strcat': 2, 'wrap_strlen': 1, 'game_text': 5,
        'mini_text_shaded': 6, 'mini_text': 5, 'KB_KeyWaiting': 0, 'KB_Getch': 0,
        'strget': 5,
    }
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl=('printf', 'sprintf'))

    def setval(name, x, fmt='i', offset=0):
        put(sym['_' + name] + offset, fmt, x)

    def read(name, fmt='i', offset=0):
        return get(sym['_' + name] + offset, fmt)[0]

    def players(local, count=2, interval=1):
        setval('connecthead', 0, 'h')
        setval('numplayers', count, 'h')
        setval('multimode', count)
        setval('myconnectindex', local, 'h')
        setval('movesperpacket', interval, 'B')
        for i in range(count):
            setval('connectpoint2', i + 1 if i + 1 < count else -1, 'h', 2 * i)
            setval('playerquitflag', 1, 'B', i)
            setval('movefifoend', 0, offset=4 * i)
            setval('syncvalhead', 0, offset=4 * i)
            setval('myminlag', 0x7fffffff, offset=4 * i)
        for key in ('movefifosendplc', 'syncvaltail', 'mymaxlag', 'bufferjitter', 'otherminlag'):
            setval(key, 0)

    packet = sym['_packbuf']
    keys = sym['_KB_KeyDown']

    def incoming(sender, data):
        def feed(who, buf):
            put(who, 'h', sender)
            put(buf, f'{len(data) + 1}s', data)
        expect('getpacket', None, packet, result=0x12340000 + len(data), effect=feed)

    def drain():
        expect('getpacket', None, packet, result=0x12340000)
        call('getpackets')

    def outgoing(recipient, data, buf=packet):
        def verify(other, addr, n):
            actual, = get(addr, f'{n}s')
            require(actual == data, f'Packet for {other} expected {data!r}, got {actual!r}')
        expect('sendpacket', recipient, buf, len(data), effect=verify)

    def fifo(frame, player):
        return sym['_inputfifo'] + 10 * (16 * (frame & 255) + player)

    def tick(local, count=2, interval=1, peer=0):
        players(local, count, interval)
        setval('networkmode', peer, 'B')
        setval('totalclock', 104)
        setval('ototalclock', 100)
        setval('ready2send', 1, 'B')
        if count >= 2:
            expect('getpacket', None, packet)
        expect('getoutputcirclesize')
        expect('getinput', local)

    # Single-player polling, the three-key exit chord and its one-shot latch.
    players(0, 1)
    call('getpackets')
    for index in (29, 56, 95):
        put(keys + index, 'B', 1)
    expect('gameexit', sym['_quick_exit'])
    call('getpackets')
    require(read('qe', 'B') == 1, 'Exit latch')
    call('getpackets')
    for index in (29, 56, 95):
        put(keys + index, 'B', 0)
    setval('qe', 0, 'B')

    # Every delta mask. The wire order differs from the packed ten-byte
    # structure. Exercise the timer's client path, then decode its bytes
    # through the actual game dispatch on the other side of a ring wrap.
    fields = [(2, b'\xe3\x81'), (4, b'\x71\x35'), (0, b'\xa3'), (6, b'\x43'),
              (7, b'\x82'), (8, b'\x61'), (9, b'\x93'), (1, b'\xed')]
    for mask in range(256):
        current = bytearray(10)
        data = bytearray([1, mask])
        for bit, (start, value) in enumerate(fields):
            if mask & (1 << bit):
                data.extend(value)
                current[start:start + len(value)] = value
        tick(1)
        put(fifo(-1, 1), '10s', b'')
        setval('loc', bytes(current), '10s')
        outgoing(0, bytes(data))
        call('faketimerhandler')
        require(get(fifo(0, 1), '10s') == (bytes(current),), 'Local delta')
        players(0)
        put(fifo(0, 1), '10s', b'z' * 10)
        incoming(1, bytes(data))
        drain()
        require(get(fifo(0, 1), '10s') == (bytes(current),) and
                read('movefifoend', offset=4) == 1, f'Remote delta {mask}')

    # Reset and peer data retain unmodified fields. Synchronization bytes
    # are queued separately and duplicated movement advances by the interval.
    players(1, interval=2)
    for key in ('movefifoend', 'movefifoplc', 'movefifosendplc', 'fakemovefifoplc',
                'syncvalhead', 'syncvaltottail'):
        setval(key, 77)
    put(fifo(-1, 0), 'bbhhI', -1, 31, -20, 45, 0x12345678)
    incoming(0, bytes([16, 0xfb, 0x14, 0x9b, 0x88, 5, 3]))
    incoming(0, bytes([17, 0x80, 0xf2, 1]))
    drain()
    for i in range(4):
        require(get(fifo(i, 0), 'bbhhI') == (-101, 31 if i < 2 else -14, -20, 45, 0x12348878),
                'Peer FIFO copy')
    require(read('movefifoend') == 4 and read('otherminlag') == -5 and
            read('syncvalhead') == 3 and read('syncval', '3s') == b'\x05\x03\x01', 'Peer sync')
    require(not any(read(k) for k in ('movefifoplc', 'movefifosendplc', 'fakemovefifoplc',
                                      'syncvaltottail')), 'Peer reset')

    # The middle mask describes this player's own input, which stays intact.
    players(1, 3, 2)
    put(fifo(-1, 0), '10s', b'')
    put(fifo(0, 1), '10s', b'x' * 10)
    put(fifo(-1, 2), '10s', b'')
    setval('syncvalhead', 255)
    incoming(0, bytes([0, 0xfa, 2, 1, 255, 64, 23, 0]) + bytes(range(10)) + bytes([4, 10, 11]))
    drain()
    require(get(sym['_movefifoend'], 'iii') == (2, 0, 2)
            and read('movefifosendplc') == 2 and read('otherminlag') == -6, 'Master timing')
    require(get(fifo(1, 0), 'bbhhI') == (0, 0, 23, 0, 0) and
            get(fifo(0, 1), '10s') == (b'x' * 10,) and
            get(fifo(1, 2), 'bbhhI') == (0, 0, 0, 0, 1 << 26), 'Master inputs')
    require(not read('playerquitflag', 'B', 2) and read('syncvalhead') == 257 and
            read('syncval', 'B', 255) == 10 and read('syncval', 'B') == 11 and
            read('syncval', '2s', 512) == b'\x0a\x0b', 'Master quit and sync')

    # Session options and two different uses of byte ten. Packet 8 copies
    # the map name beginning at that byte and also updates friendly fire.
    players(0)
    for opcode in (5, 8):
        options = bytes([opcode, 2, 1, 3, 0, 1, 0, 1, 2, 1])
        incoming(1, options + (b'\x01' if opcode == 5 else b'FIELD.MAP\0'))
        for i in range(2):
            expect('resetweapons', i)
            expect('resetinventory', i)
        expect('newgame', 1, 2, 3)
        expect('enterlevel', 4)
        drain()
        names = ('level_number', 'volume_number', 'player_skill', 'monsters_off',
                 'respawn_monsters', 'respawn_items', 'respawn_inventory', 'coop', 'marker')
        for key, val in zip(names, options[1:], strict=True):
            require(read(key) == read('m_' + key) == val, 'Packet option ' + key)
        require(read('ffire') == read('m_ffire') == (1 if opcode == 5 else ord('F')),
                'Friendly fire')
    require(read('boardfilename', '10s') == b'FIELD.MAP\0', 'Custom board')

    def loading(slot):
        require(slot == 3 and read('multiwho', 'B') == 1 and read('multipos', 'B') == 3 and
                read('multiflag', 'B') == 2 and not read('multiwhat', 'B'), 'Remote load')

    incoming(1, bytes([126, 3]))
    expect('loadplayer', 3, effect=loading)
    incoming(1, bytes([6, 117]) + b'DANA\0')
    incoming(1, bytes([9, 6, 7, 2]))
    incoming(1, bytes([127]))
    incoming(1, bytes([250]))
    incoming(1, bytes([250]))
    incoming(1, b'\x04Hi')
    text = sym['_recbuf']
    expect('strcpy', text, packet + 1, effect=lambda d, s: put(d, '3s', get(s, '3s')[0]))
    expect('adduserquote', text)
    expect('sound', 243)
    drain()
    require(not read('multiflag', 'B') and read('player_names', '5s', 32) == b'DANA\0' and
            get(sym['_wchoice'] + 68, 'iii') == (6, 7, 2) and
            read('playerreadyflag', 'B', 1) == 2, 'Name, choices and readiness')
    require(read('recbuf', '3s') == b'Hi\0' and
            read('text_changed', 'B') == read('status_changed', 'B') == 1, 'Message')
    for notice, data in [('version_error', bytes([6, 116, 0])), ('quit_notice', b'\xff')]:
        class Exit(Exception):
            pass

        def stop(_):
            raise Exit

        incoming(1, data)
        expect('gameexit', sym['_' + notice], effect=stop)
        try:
            call('getpackets')
        except Exit:
            continue
        raise ValueError('Missing exit for ' + notice)

    # Only an in-memory sentinel identifies the effect format. All playback
    # calls are hooks with checked argument and stack layouts.
    cue = 0x511000
    for name, value in (('numlumps', 8), ('SoundToggle', 1), ('lockout', 0), ('FXDevice', 0)):
        setval(name, value)
    for name, value in (('numlumps', 0), ('SoundToggle', 0), ('lockout', 1), ('FXDevice', 13)):
        prev = read(name)
        setval(name, value)
        incoming(1, bytes([7, 2]))
        drain()
        setval(name, prev)
    for tag, routine in [(b'C', 'FX_PlayVOC3D'), (b'R', 'FX_PlayWAV3D')]:
        put(cue, '1s', tag)
        incoming(1, bytes([7, 2]))
        expect('RTS_GetSound', 1, result=cue)
        expect(routine, cue, 0, 0, 0, 255, -2)
        drain()
        require(read('rtsptr') == cue and read('rtsplaying', 'B') == 7, 'Voice cue')

    # Early returns for time, readiness, output congestion and missing input.
    players(0)
    for ready, clock in ((1, 103), (0, 104)):
        setval('ready2send', ready, 'B')
        setval('ototalclock', 100)
        setval('totalclock', clock)
        call('faketimerhandler')
        require(read('ototalclock') == 100, 'Timer gate')
    setval('ready2send', 1, 'B')
    setval('movefifoend', 201)
    for size in (16, 0):
        setval('totalclock', read('ototalclock') + 4)
        expect('getpacket', None, packet)
        expect('getoutputcirclesize', result=size)
        call('faketimerhandler')
    require(read('ototalclock') == 108 and read('movefifoend') == 201, 'Timer backpressure')

    # A tick between sends repeats the previous input and accumulates
    # movement for the next average. Bots advance only on the send tick.
    tick(0, 1, 2)
    setval('movefifoend', 1)
    put(fifo(0, 0), '10s', b'a' * 10)
    put(sym['_loc'], 'bbhhI', 7, -15, -133, 19, 0x102)
    call('faketimerhandler')
    require(read('movefifoend') == 2 and get(fifo(1, 0), '10s') == (b'a' * 10,) and
            read('avgfvel') == -133, 'Repeated input')
    setval('totalclock', 108)
    setval('connectpoint2', 1, 'h')
    setval('connectpoint2', -1, 'h', 2)
    setval('multimode', 2)
    setval('playerai', 1)
    put(sym['_loc'], 'bbhhI', 2, 2, 6, 15, 0x201)
    expect('getoutputcirclesize')
    expect('getinput', 0)
    expect('computergetinput', 1, fifo(0, 1))
    call('faketimerhandler')
    require(get(fifo(2, 0), 'bbhhI') == (4, -6, -63, 17, 0x303) and
            read('movefifoend', offset=4) == 1 and
            not any(read(key) for key in ('avgfvel', 'avgsvel', 'avgavel', 'avghorz', 'avgbits')),
            'Averaged input')

    # Peer host broadcasts, sent sync bytes and per-peer lag saturation.
    tick(0, 3, peer=1)
    setval('movefifoend', 170, offset=4)
    setval('syncvalhead', 257)
    setval('syncvaltail', 255)
    setval('syncval', 23, 'B', 255)
    setval('syncval', 12, 'B')
    setval('mymaxlag', 6)
    put(fifo(-1, 0), '10s', b'')
    put(sym['_loc'], 'bbhhI', 0, 0, 56, 0, 0x1200)
    for i in (1, 2):
        outgoing(i, bytes([16, 128, 0, 17, 56, 0, 18, 23, 12]))
    call('faketimerhandler')
    require(read('syncvaltail') == 257 and read('bufferjitter') == 2 and
            read('myminlag', offset=4) == 0x7fffffff, 'Peer lag and sync')
    setval('totalclock', 108)
    expect('getpacket', None, packet)
    expect('getoutputcirclesize')
    expect('getinput', 0)
    for i in (1, 2):
        outgoing(i, bytes([17, 0]))
    call('faketimerhandler')

    # Lag correction on a client uses three magnitudes in both protocols.
    for mode in (0, 1):
        for delta, adjustment in ((-13, -7), (-3, -1), (2, 0), (8, 1), (10, 5)):
            tick(1, peer=mode)
            setval('movefifoend', 32, offset=4)
            setval('movefifoend', 32 - delta)
            setval('bufferjitter', 11)
            put(fifo(31, 1), '10s', b'')
            setval('loc', b'', '10s')
            outgoing(0, bytes([17 if mode else 1, 0]))
            call('faketimerhandler')
            require(read('totalclock') == 104 - 4 * adjustment and
                    read('otherminlag') == adjustment and
                    read('bufferjitter') == 11 - ((12 - max(0, delta)) >> 2), 'Clock correction')

    # A master first requests the missing client frame. A complete
    # position emits a combined packet and retires a quitting client.
    tick(0)
    outgoing(1, b'\x7f')
    call('faketimerhandler')
    tick(0)
    setval('movefifoend', 1, offset=4)
    for i in (0, 1):
        put(fifo(-1, i), '10s', b'')
    put(fifo(0, 1), 'bbhhI', -1, 14, 0, 0, 1 << 26)
    put(sym['_loc'], 'bbhhI', 0, 0, 0, -5, 0)
    outgoing(1, bytes([0, 255, 2, 196, 251, 255, 255, 4, 14]))
    call('faketimerhandler')
    require(read('movefifosendplc') == 1 and not read('playerquitflag', 'B', 1), 'Retirement')

    # The cache display tests the byte pointed to by each lock, skips
    # unlocked entries and leaves one blank line before voice locks.
    score = sym['_score_text']
    setval('cacnum', 3)
    for i, lock in enumerate((199, 200, 241)):
        put(cue + i, 'B', lock)
        put(sym['_cac'] + 12 * i, 'III', 0, 120 + i, cue + i)
    for i in (0, 1, 10, 11):
        setval('lumplockbyte', 200, 'B', i)
    for i, y, kind in [(1, 0, 'cache'), (2, 6, 'cache'), (1, 18, 'rts'), (10, 24, 'rts')]:
        expect('sprintf', score, sym['_locked_' + kind], i)
        expect('draw_text', 0, y, 31, -1, score, 1)
    call('caches')

    # The health gate silences all boss cues. A live fourth boss with
    # palette one emits both the recognition and first-sight sounds.
    sprite = sym['_sprite'] + 44 * 6
    for pic, pal, cues in [(1680, 1, ()), (2045, 0, ()), (2370, 1, ()), (410, 2, ()),
                           (2630, 0, (97,)), (2710, 1, (102,)), (2710, 0, (294,)),
                           (2760, 1, (151,)), (2760, 2, (284,)),
                           (4740, 1, (342, 371)), (4741, 0, (371,))]:
        put(sprite + 14, 'h', pic)
        put(sprite + 17, 'B', pal)
        for hp in (-1, 0, 1):
            put(sprite + 42, 'h', hp)
            if hp > 0:
                for cue_id in cues:
                    expect('sound', cue_id)
            call('check_fta_sounds', 6)

    players(1, 3)
    gm = sym['_ps'] + 1014 + 930
    typed = sym['_typebuf']
    for state, size, mode in ((0, 0, 20), (-1, 1, 4), (1, 1, 84)):
        put(gm, 'B', 20)
        put(keys + 28, 'B', 1)
        setval('text_changed', 0, 'B')
        setval('screen_size', size)
        expect('strget', 160, 155 if size else 192, typed, 30, 1, result=state)
        call('typemode')
        require(get(gm, 'B') == (mode,) and read('text_changed', 'B') == (state == 0)
                and get(keys + 28, 'B') == (state != 1,), 'Chat entry')

    def line(x, y, label):
        addr = sym['_' + label]
        expect('mini_text_shaded', x + 1, y + 1, addr, 26, 0, 26)
        expect('mini_text', x, y, addr, 0, 26)

    for key, command in [(None, -1), (ord('2'), 1), (27, -22), (13, 3), (ord('a'), 3)]:
        setval('sendmessagecommand', -1)
        put(keys, '32s', b'\1' * 32)
        expect('game_text', 160, 50, sym['_send_prompt'], 0, 26)
        expect('sprintf', sym['_buf'], sym['_player_number'], 1)
        line(114, 58, 'buf')
        line(120, 65, 'all_players')
        expect('sprintf', sym['_buf'], sym['_player_number'], 3)
        line(114, 72, 'buf')
        line(116, 79, 'abort_text')
        expect('game_text', 160, 155, typed, 0, 26)
        expect('KB_KeyWaiting', result=key is not None)
        if key is not None:
            expect('KB_Getch', result=key)
        call('typemode')
        require(read('sendmessagecommand') == command and get(gm, 'B') == (84,), 'Recipient')
        for index in range(32):
            cleared = key is not None and index in (*range(1, 10), 28, 30)
            require(get(keys + index, 'B') == (not cleared,), 'Recipient key cleanup')

    def concat(dest, src):
        left = get(dest, '64s')[0].split(b'\0')[0]
        right = get(src, '32s')[0].split(b'\0')[0]
        put(dest + len(left), f'{len(right) + 1}s', right)

    setval('name_separator', b': ', '3s')
    setval('typebuf', b'Hello', '6s')
    message = b'\x04DANA: Hello'
    for count, interval, command, recipients in [(3, 1, 0, (0,)), (3, 1, 3, (0, 2)),
                                                 (3, 4, -1, (0, 2)), (2, 1, -1, (0,))]:
        players(1, count, interval)
        put(gm, 'B', 84)
        setval('sendmessagecommand', command)
        setval('quotebot', 60)
        setval('quotebotgoal', 72)
        for src in (sym['_player_names'] + 32, sym['_name_separator'], typed):
            expect('strcat', text, src, effect=concat)
        expect('wrap_strlen', text, result=len(message) - 1)
        expect('strcat', score + 1, text, effect=concat)
        for other in recipients:
            outgoing(other, message, score)
        if command:
            expect('adduserquote', text)
        call('typemode')
        require(get(gm, 'B') == (4,) and read('sendmessagecommand') == -1 and
                read('quotebot') == (68 if command else 60) and
                read('quotebotgoal') == (68 if command else 72), 'Chat completion')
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
        names = {'netrecv', 'nettick', 'chat', 'checkfta'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous packet or chat units')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'packet, timer, cache, chat and sound calls passed')


if __name__ == '__main__':
    main()
