"""Check new-game setup with synthetic player starts, remaps and intercepted external calls."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'dobonus': 1, 'playmusic': 1, 'flushperms': 0, 'setview': 4,
        'clearview': 1, 'nextpage': 0, 'playanm': 2, 'FX_StopAllSounds': 0,
        'EGS': 13, 'memcpy': 3, 'updatesector': 3, 'deletesprite': 1,
        'kopen4load': 2, 'kread': 3, 'makepalookup': 6, 'kclose': 1,
        'gameexit': 1, 'sendpacket': 3, 'getpackets': 0,
    }
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)
    update = target == 'update'
    first = sym['_ps']
    weapon, remote = (12, 18) if update else (9, 15)

    def write(key, value, fmt='i'):
        put(sym['_' + key], fmt, value)

    def read(key, fmt='i'):
        return get(sym['_' + key], fmt)[0]

    def player(i):
        return first + 1014 * i

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def chain(order):
        write('connecthead', order[0] if order else -1, 'h')
        for i, next_ in zip(order, [*order[1:], -1]):
            put(sym['_connectpoint2'] + 2 * i, 'h', next_)

    # Send once per peer, then wait for both. Unsigned byte comparison
    # matters when the local counter crosses 127 and when it wraps to zero.
    ready = sym['_playerreadyflag']
    packet = sym['_packbuf']
    write('numplayers', 3, 'h')
    write('myconnectindex', 1, 'h')
    chain([3, 1, 7])
    for start, polls in [(127, 2), (255, 1)]:
        put(ready, '8B', 0, start, 0, 127, 0, 0, 0, 129)
        put(packet, 'BB', 0, 71)
        for peer in (3, 7):
            expect('sendpacket', peer, packet, 1)
        expect('getpackets')
        if polls == 2:
            expect('getpackets', effect=lambda: put(ready + 3, 'B', 128))
        call('waitforeverybody')
        require(get(packet, 'BB') == (250, 71) and get(ready + 1, 'B') == ((start + 1) & 255,),
                'Ready packet or counter')

    write('numplayers', 1, 'h')
    write('myconnectindex', 0, 'h')
    write('xdim', 640)
    write('ydim', 480)
    # The special intro uses external pointers only. Every playback,
    # sound and drawing operation is intercepted by the call script.
    for volume, level, count, mode, record, locked, bonus, intro in [
            (3, 0, 1, 0, 0, 0, False, True), (3, 0, 1, 1, 0, 1, False, False),
            (3, 0, 4, 0, 0, 0, True, False), (2, 7, 3, 1, 2, 0, False, False),
            (255, 191, 16, 0, 2, 0, False, False)]:
        put(first, '1014s', b'\x5b' * 1014)
        for key, value in [('m_recstat', record), ('m_coop', mode), ('coop', 0),
                           ('multimode', count), ('lockout', locked), ('parallaxyscale', 81)]:
            write(key, value)
        for key in ('last_level', 'lastsavedpos', 'secretlevel', 'from_bonus'):
            write(key, 2, 'h')
        write('ready2send', 1, 'B')
        write('display_mirror', 43, 'B')
        write('globalskillsound', 4, 'h')
        put(sym['_sample_state'] + 4 * 13 + 4, 'B', 199)
        if bonus:
            expect('dobonus', 1)
        if intro:
            expect('playmusic', sym['_intro_music'])
            expect('flushperms')
            expect('setview', 0, 0, 639, 479)
            expect('clearview', 0)
            expect('nextpage')
            expect('playanm', sym['_clip_a'], 6)
            expect('clearview', 0)
            expect('nextpage')
            expect('playanm', sym['_clip_b'], 7)
            expect('playanm', sym['_clip_c'], 9)
            expect('clearview', 0)
            expect('nextpage')
            expect('FX_StopAllSounds')
        call('newgame', volume, level, 199)
        require((read('volume_number'), read('level_number'), read('player_skill')) ==
                (volume, level, 199), 'Unsigned start parameters')
        require(read('show_shareware') == 884 and read('parallaxyscale') == 0, 'Game timing')
        require(all(read(key, 'h') == -1 for key in ('globalskillsound', 'last_level', 'lastsavedpos')),
                'Cleared indices')
        require(not any(read(key, 'h') for key in ('secretlevel', 'from_bonus')), 'Bonus flags')
        require(read('ready2send', 'B') == read('display_mirror', 'B') == 0, 'Display state')
        require(get(first, 'i') == (768,) and get(first + 930, 'B') == (0,), 'Player defaults')
        require(read('connecthead', 'h') == 0 and
                get(sym['_connectpoint2'], f'{count}h') == (*range(1, count), -1), 'Local chain')
        require(get(first + 786, 'hh') == ((0x5b5b, 0x5b5b) if mode else (weapon, -1)),
                'Cooperative weapon')
        require(get(first + 678 + 2 * weapon, 'h') == (0x5b5b if mode else 32000,), 'Weapon ammo')
        for slot, grant in ((0, 0), (weapon, 1), (remote, 0)):
            require(get(first + 979 + slot, 'B') == (0x5b if mode else grant,), 'Initial ownership')

    # Exercise the real resetplayerstats and setpal before the 15 copies.
    # Record a nontrivial player order and keep one more start than players.
    def copy(dst, src, count):
        put(dst, '1014s', *get(src, '1014s'))

    def update_sector(x, y, ptr):
        put(ptr, 'h', x - 10000 + 51)

    for i in range(18):
        put(sym['_member_names'] + 4 * i, 'I', 0x511000)
    put(0x511000, '10s', b'RESERVE')
    put(sym['_sector'] + 40 * 5 + 16, 'h', 0)
    write('max_player_health', 123, 'h')
    write('multimode', 10)
    write('level_number', 1)
    order = [2, 5, 8, 0, 1, 14, 11, 15, 3, 13]
    starts = [42, 9, 1, 27, 6, 3, 51, 8, 41, 14, 22]
    chain(order)
    for record, coop, last, transition, health in [
            (0, 1, 0, 8, 73), (0, 0, 1, 0, 73), (0, 1, -1, 8, 0), (2, 1, 1, 8, 46)]:
        write('recstat', record)
        write('coop', coop)
        write('last_level', last, 'h')
        for i in range(16):
            p = player(i)
            put(p, '1014s', b'')
            put(p + 640, 'i', 0x1c0 + i)
            put(p + 786, 'h', i + 1)
            put(p + 678, '17h', *range(i * 19, i * 19 + 17))
            put(p + 979, '17B', *range(i * 13, i * 13 + 17))
            put(p + 969, 'B', 50 + i)
            for offset in (908, 826, 906, 796, 904, 852, 902, 924):
                put(p + offset, 'h', 700 + offset + i)
        put(first + 532, 'iii', -19191, 725, -4401)
        put(first + 664, 'h', 256)
        put(first + 670, 'hhh', 5, 0, health)
        put(sym['_headspritestat'] + 20, 'h', starts[0])
        for n, i in enumerate(starts):
            s = sprite(i)
            put(s, '44s', b'\x34' * 44)
            put(s, 'iii', 10000 + n, -80000 - n, -501 + n)
            put(s + 17, 'B', 31 if n == 2 else 0)
            put(s + 24, 'h', 37 + n)
            put(s + 28, 'h', 200 + n)
            put(sym['_nextspritestat'] + 2 * i, 'h', starts[n + 1] if n < 10 else -1)
        expect('EGS', 5, -19191, 725, -4401, 532, 0, 0, 0, 256, 0, 0, 0, 10)
        for i in range(1, 16):
            expect('memcpy', player(i), first, 1014, effect=copy)
        for n, i in enumerate(order):
            expect('updatesector', 10000 + n, -80000 - n, player(i) + 670, effect=update_sector)
        expect('deletesprite', starts[-1])
        call('resetpspritevars', transition)
        require(read('numplayersprites', 'B') == 11 and read('which_palookup', 'h') == 10,
                'Player starts or color rotation')
        for n, s in enumerate(starts):
            coords = (10000 + n, -80000 - n, -501 + n)
            require(get(sym['_po'] + 16 * n, 'iiihh') == (*coords, 200 + n, 37 + n),
                    'Player start record')
            if n >= len(order):
                continue
            i = order[n]
            p = player(i)
            actor = sprite(s)
            hit = sym['_hittype'] + 71 * s
            tint = (9, 10, 31, 11, 12, 13, 14, 15, 16, 9)[n]
            require(get(actor + 12, 'h') == (257,) and get(actor + 16, 'BBB') == (0, tint, 64),
                    'Avatar collision or color')
            require(get(actor + 20, 'BBB') == (42, 36, 0), 'Avatar size')
            require(get(actor + 30, 'h') == (s,) and get(actor + 34, 'h') == (i,), 'Avatar owner')
            require(get(p + 832, 'h') == (s,) and get(p + 916, 'h') == (i,), 'Player identity')
            require(get(p + 1004, 'B') == (tint,) and get(hit + 7, 'h') == (s,), 'Owner or palette')
            require(get(p + 670, 'h') == (51 + n,) and get(p + 664, 'hh') == (200 + n,) * 2,
                    'Sector or facing')
            require(get(p + 532, 'iii') == get(p + 568, 'iii') == get(hit + 35, 'iii') == coords and
                    get(p + 560, 'ii') == coords[:2], 'Spawn coordinates')
            hp = health if transition and health else 123
            require(get(p + 674, 'h') == get(actor + 42, 'h') == (hp,), 'Starting health')

        for i in range(16):
            p = player(i)
            owner = i if record != 2 and coop and last >= 0 else 0
            require(get(p + 640, 'i') == (0x1c0 if record == 2 else 0xc0 + i,), 'Aim truncation')
            require(get(p + 786, 'h') == (1 + owner,) and get(p + 969, 'B') == (50 + owner,),
                    'Co-op equipment')
            require(get(p + 678, '17h') == tuple(range(owner * 19, owner * 19 + 17)), 'Ammo copy')
            require(get(p + 979, '17B') == tuple(range(owner * 13, owner * 13 + 17)), 'Weapon copy')
            for offset in (908, 826, 906, 796, 904, 852, 902, 924):
                require(get(p + offset, 'h') == (700 + offset + owner,), 'Co-op inventory')

    for i in range(16):
        put(player(i) + 712, 'hhhh', 113, -98, -7, 51)
    put(sym['_frags'] - 2, '258h', *range(1, 259))
    call('clearfrags')
    require(get(sym['_frags'] - 2, '258h') == (1, *([0] * 256), 258), 'Frag matrix')
    require(all(get(player(i) + 712, 'hhhh') == (113, 0, 0, 51) for i in range(16)), 'Frag fields')
    clocks = ('vel', 'svel', 'angvel', 'horiz', 'totalclock', 'cloudtotalclock', 'ototalclock',
              'lockclock')
    for key in clocks:
        write(key, 59999)
    write('ready2send', 0, 'B')
    call('resettimevars')
    require(not any(read(key) for key in clocks) and read('ready2send', 'B') == 1, 'Timer reset')

    # Feed only synthetic bytes. The count is unsigned and the slot
    # byte is signed. Only three of the six final color triplets clear.
    def read_byte(value):
        return lambda fd, dst, size: put(dst, 'B', value & 255)

    for count in (0, 2, 128):
        palettes = ('waterpal', 'slimepal', 'titlepal', 'drealms', 'endingpal')
        for key in (*palettes, 'palette'):
            put(sym['_' + key] + 764, '4B', 71, 77, 79, 83)
        expect('kopen4load', sym['_lookup_file'], 0, result=13)
        expect('kread', 13, None, 1, effect=read_byte(count), result=1)
        for slot in range(count):
            value = slot - 128
            expect('kread', 13, None, 1, effect=read_byte(value), result=1)
            expect('kread', 13, sym['_tempbuf'], 256, result=256)
            expect('makepalookup', value, sym['_tempbuf'], 0, 0, 0, 1)
        for key in palettes:
            expect('kread', 13, sym['_' + key], 768, result=768)
        expect('kclose', 13)
        call('genspriteremaps')
        for key in (*palettes, 'palette'):
            last = (0, 0, 0) if key in ('waterpal', 'slimepal', 'palette') else (77, 79, 83)
            require(get(sym['_' + key] + 764, '4B') == (71, *last), 'Palette tail')
    class SetupExit(Exception):
        pass

    def stop(message):
        raise SetupExit

    def fail(name, message, *args):
        expect('gameexit', sym['_' + message], effect=stop)
        try:
            call(name, *args)
        except SetupExit:
            return
        raise ValueError('Expected setup failure in ' + name)

    expect('kopen4load', sym['_lookup_file'], 0, result=-1)
    fail('genspriteremaps', 'lookup_missing')

    # A seventeenth start would overwrite the first player record.
    # All sixteen valid starts count, even without connected players.
    chain([])
    write('recstat', 2)
    put(first, '1014s', b'')
    put(first + 670, 'h', 5)
    put(sym['_headspritestat'] + 20, 'h', 0)
    expect('EGS', 5, 0, 0, 0, 532, 0, 0, 0, 0, 0, 0, 0, 10)
    for i in range(1, 16):
        expect('memcpy', player(i), first, 1014, effect=copy)
    for i in range(16):
        put(sym['_nextspritestat'] + 2 * i, 'h', i + 1)
        put(sprite(i), 'i', 500 + i)
        expect('deletesprite', i)
    fail('resetpspritevars', 'too_many_players', 0)
    require(read('numplayersprites', 'B') == 16 and
            get(sym['_po'] + 15 * 16, 'i') == (515,), 'Sixteenth player start')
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
        names = ({'prelevu', 'premapu', 'playeru'} if target == 'update' else
                 {'prelevel', 'premap', 'player'})
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous new-game unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'new-game returns and two limits passed')


if __name__ == '__main__':
    main()
