"""Exercise the two GAMEDEF.C loader and movement objects on synthetic records."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def loader(target, objects, sections, rows, build, nested=False):
    # All file, console and keyboard operations are checked test doubles.
    stubs = {'SafeFileExists': 1, 'kopen4load': 2, 'kfilelength': 1, 'kread': 3,
             'kclose': 1, 'fopen': 2, 'fwrite': 4, 'fclose': 1, 'KB_KeyWaiting': 0,
             'KB_FlushKeyboardQueue': 0, 'KB_Getch': 0, 'puts': 1, 'printf': 3,
             'sprintf': 3, 'gameexit': 1}
    stubs.update({'strcmp': 2} if nested else {'passone': 0})
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl=('printf', 'sprintf'))
    filename, text = 0x4b0000, 0x4b0100
    group = sym['_loadfromgrouponly']
    script = sym['_script']

    def verify_array(addr, count):
        require(get(addr, f'{count}s') == (bytes(count),), 'cleared array')
        require(get(addr - 1, 'B') == (0xa5,) and get(addr + count, 'B') == (0xa5,),
                'array sentinels')

    def begin(internal, exists=True, named=True):
        put(group, 'B', internal)
        put(sym['_groupfile'], 'i', 1 if named else -1)
        expect('SafeFileExists', filename, result=int(exists))

    def source(payload, internal):
        expect('kopen4load', filename, internal, result=41)
        expect('printf', sym['_compiling'], filename, None)
        expect('kfilelength', 41, result=len(payload))
        expect('kread', 41, text, len(payload), result=len(payload),
               effect=lambda *_: put(text, f'{len(payload)}s', payload))
        expect('kclose', 41)
        put(sym['_actorscrptr'] - 1, '16386s', b'\xa5' * 16386)
        put(sym['_actortype'] - 1, '4098s', b'\xa5' * 4098)
        put(sym['_labelcnt'], 'i', 73)
        put(sym['_warning'], 'B', 93)
        put(sym['_error'], 'B', 81)
        put(sym['_line_number'], 'H', 500)
        put(sym['_total_lines'], 'H', 1050)

    if nested:
        # Link through the real passone, parsecommand and transword entries.
        # The synthetic keyword selects a no-argument command at index 12.
        begin(0)
        source(b'X \r\n', 0)
        put(sym['__IsTable'], '256x')
        put(sym['__IsTable'] + ord('X') + 1, 'B', 0x40)
        for i in range(13):
            word = text + 128 + 2 * i
            put(sym['_keyw'] + i * 4, 'I', word)
            put(word, '2s', b'X' if i == 12 else b'Y')
            expect('strcmp', sym['_tempbuf'], word, result=int(i != 12))
        expect('printf', sym['_code_size'], 4, 0)
        call('loadefs', filename, text)
        require(get(script, 'II') == (script + 8, 12), 'compiled first-pass output')
        require(get(sym['_textptr'], 'I') == (text + 1,), 'consumed synthetic input')
        return len(calls)

    def copy():
        buffer = sym['_hittype']
        for i, (file, stream) in enumerate(((15, 91), (0, -1), (16, -1))):
            name = filename + 32 * (i + 1)
            put(sym['_defaultcons'] + 4 * i, 'I', name)
            expect('kopen4load', name, 1, result=file)
            expect('fopen', name, sym['_con_write_mode'], result=stream)
            if i == 0:
                expect('kfilelength', file, result=17)
                expect('kread', file, buffer, 17, result=17)
                expect('fwrite', buffer, 17, 1, stream, result=1)
                expect('kclose', file)
                expect('fclose', stream)
            elif i == 1:
                expect('fclose', -1)
            # The final input is left open on the original -1 output path.

    def answer(key, *, waiting=False):
        expect('KB_FlushKeyboardQueue')
        expect('KB_KeyWaiting', result=int(not waiting))
        expect('KB_KeyWaiting', result=int(waiting))
        expect('KB_Getch', result=ord(key))

    copy()
    call('copydefaultcons')
    for internal, key in ((0, 'n'), (0, 'Y'), (1, None)):
        begin(internal, exists=False)
        if not internal:
            expect('puts', sym['_missing_external'])
            expect('puts', sym['_copy_question'])
            answer(key)
            if key == 'Y':
                expect('puts', sym['_yes'])
                copy()
        expect('kopen4load', filename, internal)
        if internal:
            expect('gameexit', sym['_missing_con'])
        call('loadefs', filename, text)
        require(get(group, 'B') == (1,), 'retry with the group file')

    for warnings, errors, internal, key in ((0, 0, 0, None), (1, 0, 0, 'Y'), (2, 0, 0, 'n'),
                                            (1, 0, 1, None), (1, 1, 1, None), (0, 1, 0, 'n'),
                                            (0, 1, 0, 'y'), (0, 1, 0, None)):
        begin(internal, named=bool(key or internal))
        source(b'abcd\r\n', internal)

        def passone():
            verify_array(sym['_actorscrptr'], 16384)
            verify_array(sym['_actortype'], 4096)
            require(get(text, '6s') == (b'abcd\0\n',), 'CR/LF trimming')
            for name, fmt, want in (('textptr', 'I', text), ('last_used_text', 'I', text),
                                    ('last_used_size', 'I', 6), ('scriptptr', 'I', script + 4),
                                    ('labelcnt', 'I', 0), ('line_number', 'H', 1),
                                    ('total_lines', 'H', 0), ('warning', 'B', 0), ('error', 'B', 0)):
                require(get(sym['_' + name], fmt) == (want,), 'before passone ' + name)
            put(sym['_scriptptr'], 'I', script + 32)
            put(sym['_labelcnt'], 'I', 4)
            put(sym['_line_number'], 'H', 19)
            put(sym['_total_lines'], 'H', 21)
            put(sym['_warning'], 'B', warnings)
            put(sym['_error'], 'B', errors)

        expect('passone', effect=passone)
        if warnings or errors:
            expect('printf', sym['_found_errors'], warnings, errors)
        if errors and internal:
            expect('sprintf', sym['_buf'], sym['_con_error'], filename)
            if target == 'retail-1.0':
                expect('gameexit', sym['_buf'])
        if key:
            prefix = 'error' if errors else 'warning'
            expect('printf', sym['_backup_' + prefix], filename, None)
            expect('puts', sym['_' + prefix + '_question'])
            expect('puts', sym['_' + prefix + '_defaults'])
            answer(key, waiting=bool(errors))
            if key.lower() == 'y':
                expect('puts', sym['_yes'])
            elif errors:
                expect('gameexit', sym['_quit_text'])
        retry = key in ('y', 'Y')
        finished = not errors and not retry
        if finished:
            expect('printf', sym['_code_size'], 28, 4)
        call('loadefs', filename, text)
        require(get(script, 'I') == (script + 32,), 'end pointer in script header')
        require(get(group, 'B') == (int(internal or retry),), 'group selection')
        require(get(sym['_total_lines'], 'H') == (40 if finished else 21,), 'line total')
    return len(calls)


def movement(target, objects, sections, rows, build):
    update = target == 'update'
    stubs = {'krand': 0, 'hitscan': 14, 'cansee': 8, 'getangle': 2, 'setsprite': 4,
             'movesprite': 5, 'deletesprite': 1, 'getflorzofslope': 3, 'getceilzofslope': 3,
             'parse': 0}
    if update:
        stubs.update(find_sound_owner_a=1, find_sound_owner_b=1, map_tile_family_a=1,
                     map_tile_family_b=1)
    else:
        stubs.update(hits=1, badguy=1)
    sym, put, get, expect, call, _, calls = scripted_game(target, objects, sections, rows, build, stubs)
    tmp, vector, out, code = 0x4a0000, 0x4a0100, 0x4a0200, 0x4a0300
    index, other = 13, 4095
    actor = sym['_sprite'] + index * 44
    projectile = sym['_sprite'] + other * 44
    hit = sym['_hittype'] + index * 71
    player = sym['_ps'] + 1014
    sector = sym['_sector'] + 3 * 40
    put(sym['_g_i'], 'h', index)
    put(sym['_g_p'], 'h', 1)
    put(sym['_g_sp'], 'I', actor)
    put(sym['_g_t'], 'I', tmp)
    put(sym['_sintable'], '2048h', *(16384 if i == 512 else -16384 if i == 1536 else 0
                                     for i in range(2048)))

    def setup(*, tile=777, tag=0, angle=0, phase=0, vx=0, vz=0):
        put(actor, '44x')
        put(projectile, '44x')
        put(actor, 'iii2xh', 100, 200, 300, tile)
        put(actor + 24, 'h2xhhh2xh2xhh', 3, angle, -1, vx, vz, tag, 5)
        put(projectile, 'iii2xh', 400, 200, 700, 637)
        put(projectile + 24, 'h2xhh', 3, 1024, 7)
        put(tmp, 'II', phase, vector)
        put(vector, 'ii', vx, 0)
        put(hit, '71x')
        put(hit + 35, 'iii', 100, 200, 300)
        put(player + 532, 'ii', 150, 185)
        put(player + 588, 'ii', 1536, -768)
        put(player + 832, 'h', 18)
        put(player + 854, 'h', -1)
        put(player + 910, 'h', -1)
        put(sym['_headspritestat'] + 8, 'h', other)
        put(sym['_nextspritestat'] + other * 2, 'h', -1)
        put(sym['_multimode'], 'i', 1)
        put(sym['_player_skill'], 'i', 1)
        put(sym['_g_x'], 'i', 960)
        put(sector, '40x')
        if update:
            put(sym['_sprite_state'] + index * 4, 'I', 0)

    # Dot products and the strict 64*65536 cross-product bound.
    for x, y, heading, owner, area, tile, random in (
        (400, 200, 1024, 7, 3, 637, 0), (400, 455, 1024, 7, 3, 637, 1024),
        (400, 456, 1024, 7, 3, 637, None), (90, 200, 1024, 7, 3, 637, None),
        (400, 200, 0, 7, 3, 637, None), (400, 200, 1024, other, 3, 637, None),
        (400, 200, 1024, 7, 2, 637, None), (400, 200, 1024, 7, 3, 639, None if update else 0),
        (400, 200, 1024, 7, 3, 638, None if update else 0),
    ):
        setup()
        put(projectile, 'ii6xh', x, y, tile)
        put(projectile + 24, 'h2xhh', area, heading, owner)
        if update and owner != other and area == 3:
            expect('find_sound_owner_b', index, result=-1 if tile == 639 else 0)
            if tile != 639:
                expect('find_sound_owner_a', index, result=3 if tile == 638 else 0)
        if random is not None:
            expect('krand', result=random)
        result = call('dodge', actor) & 255
        require(result == int(random is not None), 'dodge result')
        require(get(actor + 28, 'h') == (0 if random is None else -512 - random,), 'dodge angle')

    def ray(x, height, dx, dz, target_x, region=7):
        def hitpoint(*args):
            for addr, fmt, value in zip(args[7:13], ('h', 'h', 'h', 'i', 'i', 'i'),
                                        (region, -1, -1, target_x, 200, 700), strict=True):
                put(addr, fmt, value)
        expect('hitscan', x, 200, height, 3, dx, 0, dz, *([None] * 6), 0x1000040, effect=hitpoint)

    for phase, tile, distances in ((0, 777, (50, 60)), (2, 777, (40, 40)), (3, 532, (90, 21))):
        setup(tile=tile, phase=phase)
        ray(100, 300 - 2048, 16384, 0, 100 + distances[0])
        ray(100, 300 - 2048, -16384, 0, 100 - distances[1])
        require(call('furthestangle', index, 2) == (1024 if distances[1] > distances[0] else 0),
                'furthest angle and ties')
    setup(angle=1900, phase=3)
    require(call('furthestangle', index, 2) == 2924, 'unmasked half turn')

    for phase, skill, visible in ((1, 1, False), (0, 1, False), (0, 1, True), (64, 3, True)):
        setup(phase=phase)
        put(sym['_player_skill'], 'i', skill)
        put(out, 'ii', 77, 88)
        if phase != 1:
            if skill == 3:
                expect('krand', result=1)
            expect('krand', result=16385)
            ray(400, 700 - 4096, -16384, -1, 110)
            expect('krand', result=0)
            expect('krand', result=123)
            ray(400, 700 - 4096, 16384, 16261, 401)
            expect('cansee', 401, 200, 700, 7, 100, 200, 300 - 4096, 3, result=int(visible))
            if not visible:
                expect('krand', result=0)
        result = call('furthestcanseepoint', index, projectile, out, out + 4)
        require(result == (7 if visible else 65535), 'visible sector')
        require(get(out, 'ii') == ((401, 200) if visible else (77, 88)), 'point writeback')

    for phase, vx, vz in ((1, 15, -11), (1, -18, 648), (32, 7, 647)):
        setup(phase=phase, vx=vx, vz=vz)
        put(vector, 'ii', 4, -2)
        if phase == 32:
            put(actor + 28, 'h', 123)
        call('alterang', 1024, full=True)
        require(get(actor + 32, 'h2xh') ==
                (vx + int((4 - vx) / 5), vz + int((-32 - vz) / 5) if vz < 648 else vz),
                'velocity approach and vertical cutoff')
        if phase == 32:
            require(get(actor + 28, 'hh') == (1147, 18), 'furthest owner')
    for distance in (843, 844):
        setup(phase=1, vx=21)
        if not update:
            put(sym['_sprite'] + 18 * 44, 'ii', 150, 185)
            expect('getangle', 50, -15, result=32)
            expect('krand', result=0)
            expect('hits', index, result=distance)
        call('alterang', 512)
        require(get(actor + 28, 'hh') == (128 if not update and distance == 844 else 0,
                                          -1 if update else 18), 'retail seek and undo')

    def classify(a=0, b=0):
        if update:
            expect('map_tile_family_a', actor, result=a)
            if not a:
                expect('map_tile_family_b', actor, result=b)
        else:
            expect('badguy', actor, result=a)

    for dead, changed in ((False, False), (False, True), (True, False)):
        setup(phase=0xffffffff)
        if update:
            classify()
        if dead:
            put(actor + 42, 'h', 0)
        if changed:
            put(hit + 39, 'i', -10)
        classify(1)
        if dead or changed:
            expect('setsprite', index, 100, 200, 300)
        call('move')
        require(get(tmp, 'I') == (0,) and get(hit + 35, 'ii') == (100, 200), 'idle actor reset')

    for goal in (28, 2044):
        setup(tag=64)
        put(tmp + 4, 'I', 0)
        if update:
            expect('map_tile_family_a', actor, result=1)
        expect('getangle', 52, -16, result=goal)
        if update:
            expect('map_tile_family_b', actor)
        classify()
        call('move')
        require(get(actor + 28, 'h') == (7 if goal == 28 else 0,), 'predicted aim and dead zone')
    if update:
        setup()
        put(sym['_sprite_state'] + index * 4, 'I', projectile)
        put(projectile + 32, 'hh', 768, -1536)
        classify(0, 1)
        expect('getangle', 301, -2, result=801)
        classify()
        call('move')
        require(get(actor + 28, 'h') == (801,), 'family B sets the full goal angle')

    for speed in (-6, -5, 5, 6, 31):
        setup(tile=532, tag=2, vx=speed)
        put(hit + 23, 'i', 10)
        classify()
        if abs(speed) >= 6:
            expect('movesprite', index, speed, 0, 0, 0x10001, result=0x8012)
        call('move')
        active = abs(speed) >= 6
        require(get(actor + 32, 'h') == (speed if active else 0,), 'velocity threshold')
        require(get(hit + 9, 'H') == (0x8012 if active else 0,), 'collision flags')
        require(get(actor + 8, 'i') == (8202 if active else 300,), 'player clearance')

    for distance in (511, 512, 959, 960):
        setup(tag=2, phase=3, vx=8)
        put(actor + 20, 'B', 17)
        put(sym['_g_x'], 'i', distance)
        put(sym['_running_speed'], 'i', 0xa000)
        put(sector + 24, 'h', 560)
        put(sector + 28, 'b', -7)
        classify(0 if update else 1)
        if not update and distance < 960:
            expect('getangle', 50, -15, result=0)
        speed = 8 if update else distance - 1024 if distance < 960 else 16
        expect('movesprite', index, speed, 0, 0, 0x10001)
        if not update:
            expect('deletesprite', index)
        call('move')
        velocity = (1536, -768) if update or distance >= 960 else (0, 0) if distance < 512 else (768, -384)
        require(get(player + 588, 'ii') == velocity, 'near-player damping')
        require(get(actor + 16, 'b') == (0 if update else -4,), 'shade and update actor flag')

    # Retail runs movement every second easy tick or fourth hard tick.
    # The update clears the gate and always moves by the unscaled speed.
    for skill in (1, 2):
        for phase in range(4):
            setup(tag=2, vx=8, phase=phase)
            put(sym['_player_skill'], 'i', skill)
            classify(0 if update else 1)
            stride = 1 if update else 2 if skill == 1 else 4
            active = (phase + 1) % stride == 0
            if active:
                expect('movesprite', index, 8 * stride, 0, 0, 0x10001, result=111)
            call('move')
            require(get(hit + 9, 'H') == (111 if active else 0,), 'movement phase')
            require(get(actor + 40, 'h') == (2,), 'original tag')

    # The update skips the actor-only slope checks. Retail clamps both
    # floor and ceiling and records both heights for the commander.
    setup(tile=1920, tag=2, vx=10, vz=15)
    put(vector, 'ii', 10, 1)
    classify(0 if update else 1)
    if not update:
        expect('getflorzofslope', 3, 100, 200, result=2110)
        expect('getceilzofslope', 3, 100, 200, result=-1000)
    expect('movesprite', index, 10, 0, 15 if update else 0, 0x10001)
    call('move')
    require(get(actor + 8, 'i') == (300 if update else 19480,), 'commander altitude')
    require(get(hit + 19, 'ii') == ((0, 0) if update else (2110, -1000)), 'commander slopes')

    for condition, opcode, steps in ((1, 7, 2), (-1, 10, 2), (0, 10, 6), (0, 7, 4)):
        put(sym['_insptr'], 'I', code)
        put(code, '6I', 0, code + 16, 0, 0, opcode, 0)
        if steps != 4:
            expect('parse', effect=lambda: require(get(sym['_insptr'], 'I') == (code + steps * 4,),
                                                   'branch target before parse'))
        call('parseifelse', condition)
        require(get(sym['_insptr'], 'I') == (code + steps * 4,), 'branch target')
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
        wanted = 'condefsu' if target == 'update' else 'condefs'
        rows = [r for r in registrations() if target in r['targets'] and
                r['name'] in ('gamedef', 'tokens', 'parser', wanted)]
        require(len(rows) == 4, 'Missing or ambiguous GAMEDEF.C units')
        args_base = target, info['objects'], layout[target]
        single = [r for r in rows if r['name'] == wanted]
        count = loader(*args_base, single, args.build)
        count += loader(*args_base, rows, args.build, nested=True)
        actors = [r for r in rows if r['name'] in (wanted, 'gamedef')]
        moves = movement(*args_base, actors, args.build)
        print(target, count, 'loader and', moves, 'movement and branch calls passed')


if __name__ == '__main__':
    main()
