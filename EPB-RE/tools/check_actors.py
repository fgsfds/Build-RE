"""Exercise linked actor helpers on synthetic records, with scripted engine calls."""
import argparse
from collections import deque
import json
from pathlib import Path
import struct
import sys

from c_restoration import registrations
from check_game import link, require
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX,
                                   UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP,
                                   UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_EDI)

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0x10000, 0x600000)
    stack, end = 0x580000, 0x5f0000
    sym = link(cpu, rows, target, sections, objects, build, None)
    require(sym['badguy_'] == sym['sprite_actor_'], 'Actor classifier address')
    regs = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
    saved = (UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)
    reg = cpu.reg_read
    expected = deque()
    calls = 0

    def put(addr, fmt, *values):
        cpu.mem_write(addr, struct.pack('<' + fmt, *values))

    def get(addr, fmt):
        return struct.unpack('<' + fmt, cpu.mem_read(addr, struct.calcsize('<' + fmt)))

    def expect(name, *args, result=0, effect=None):
        expected.append((name, args, result, effect))

    def external(cpu, address, size, stub):
        name, argc = stub
        require(expected, 'Unexpected call to ' + name)
        wanted, args, result, effect = expected.popleft()
        actual = tuple(reg(r) for r in regs[:argc])
        if argc > 4:
            actual += get(reg(UC_X86_REG_ESP) + 4, 'I' * (argc - 4))
        require(name == wanted and len(args) == argc and
                all(a is None or (a & 0xffffffff) == v for a, v in zip(args, actual)),
                f'Expected {wanted}{args}, got {name}{actual}')
        if effect:
            effect(*actual)
        cpu.reg_write(UC_X86_REG_EAX, result & 0xffffffff)

    # Watcom passes the first four arguments in registers and the callee
    # removes any remaining arguments from the stack.
    for name, argc in {'movesprite': 5, 'krand': 0, 'EGS': 13, 'getflorzofslope': 3,
                       'setinterpolation': 1, 'stopinterpolation': 1, 'rotatepoint': 7,
                       'dragpoint': 3, 'findplayer': 2, 'updatesector': 3, 'cansee': 8,
                       'check_fta_sounds': 1, 'changespritestat': 2, 'deletesprite': 1,
                       'setsprite': 4, 'execute': 3, 'findotherplayer': 2, 'getangle': 2,
                       'getincangle': 2, 'makeitfall': 1, 'spawn': 2, 'ldist': 2, 'dist': 2,
                       'FX_SetReverb': 1, 'FX_SetReverbDelay': 1, 'FX_VoiceAvailable': 1,
                       'stopenvsound': 2, 'sound': 1, 'play_xyz': 5}.items():
        addr = sym[name + '_']
        cpu.mem_write(addr, b'\xc3' if argc <= 4 else struct.pack('<BH', 0xc2, 4 * (argc - 4)))
        cpu.hook_add(UC_HOOK_CODE, external, (name, argc), addr, addr)

    def call(name, *args):
        nonlocal calls
        for i, r in enumerate(regs):
            cpu.reg_write(r, (args[i] if i < len(args) else 0xbad00000 + i) & 0xffffffff)
        markers = (0xa1147521, 0xc771da3e, 0x1918f55d)
        for r, marker in zip(saved, markers):
            cpu.reg_write(r, marker)
        put(stack, 'II', end, 0x13572468)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.emu_start(sym[name + '_'], end, count=50000)
        require(reg(UC_X86_REG_EIP) == end and reg(UC_X86_REG_ESP) == stack + 4 and
                get(stack + 4, 'I') == (0x13572468,) and tuple(map(reg, saved)) == markers,
                'Bad return from ' + name)
        require(not expected, f'Missing calls in {name}: {expected}')
        calls += 1
        return reg(UC_X86_REG_EAX) & 0xffff

    # Offsets come from the two original images, independently of the C headers.
    actor = sym['_sprite'] + 44 * 3
    owner = sym['_sprite'] + 44 * 7
    spawned = sym['_sprite'] + 44 * 17
    hit = sym['_hittype'] + 71 * 3
    player = sym['_ps'] + 1014 * 2
    sector = sym['_sector'] + 40 * 4
    wall = sym['_wall'] + 32 * 5
    sine = sym['_sintable']
    head = sym['_headspritestat']
    put(actor, 'iii', 50, -99, 30000)
    put(actor + 24, '7h', 4, 2, 2047, 7, -45, 2, -144)
    put(sine + 2 * 511, 'h', -16384)
    put(sine + 2 * 2047, 'h', 8192)
    put(player + 832, 'h', 7)

    for moved in (0, 0x4002):
        expect('movesprite', 3, 45, -23, -144, 0x81003, result=moved)
        require(call('ssp', 3, 0x81003) == int(moved == 0), 'Movement result')

    put(actor + 20, 'BB', 9, 10)
    call('insertspriteq', 3)
    require(get(actor + 20, 'BB') == (0, 0), 'Disabled queue')
    put(sym['_spriteqamount'], 'h', 2)
    put(sym['_spriteq'], 'hh', -1, 7)
    put(owner + 20, 'BB', 8, 8)
    for index in (3, 17):
        call('insertspriteq', index)
    require(get(sym['_spriteq'], 'hh') == (3, 17) and get(sym['_spriteqloc'], 'h') == (0,)
            and get(owner + 20, 'BB') == (0, 8), 'Queue eviction and wrap')

    def randoms(*values):
        for value in values:
            expect('krand', result=value)

    for name, tile in (('lotsofmoney', 1233), ('lotsofmail', 4410), ('lotsofpaper', 4460)):
        call(name, actor, 0)
        for i in range(2):
            randoms(2050 + i, 12033 + i)
            expect('EGS', 4, 50, -99, 29999 - i, tile, -32, 8, 8, 2 + i, 0, 0, 0, 5,
                   result=17 + i)
            randoms(3 + 4 * i)
        call(name, actor, 2)
        require(get(spawned + 12, 'h') == (0,) and get(spawned + 56, 'h') == (4,), name)

    # Simulate the spawn record that guts subsequently shrinks and recolors.
    put(actor + 14, 'h', 1920)
    put(actor + 17, 'B', 6)
    put(actor + 20, 'B', 10)
    put(spawned + 14, 'h', 2250)
    put(spawned + 20, 'BB', 8, 8)
    expect('getflorzofslope', 4, 50, -99, result=25000)
    randoms(2053, 2054, 35, 8194, 257, 255)
    expect('EGS', 4, 177, -226, 16806, 2250, -32, 8, 8, 5, 51, -518, 7, 5, result=17)
    call('guts', actor, 2250, 1, 2)
    require(get(spawned + 20, 'BB') == (2, 2) and get(spawned + 17, 'B') == (6,), 'Gib size')

    put(actor + 14, 'h', 777)
    for flag, repeat in ((0, 32), (1, 8)):
        put(sym['_actor_flags'] + 777, 'B', flag)
        expect('getflorzofslope', 4, 50, -99, result=35000)
        randoms(2053, 2054, 131)
        expect('EGS', 4, 50, -99, 27952, 2251, -32, repeat, repeat, 5, 259, -518, 7, 5)
        call('gutsdir', actor, 2251, 1, 2)

    put(sector, 'hh', 5, 2)
    put(wall + 10, 'h', 8)
    put(wall + 32 + 10, 'h', -1)
    put(wall + 96 + 8, 'h', 9)
    for name, callback, order in (('setsectinterpolate', 'setinterpolation', (5, 8, 9, 6)),
                                  ('clearsectinterpolate', 'stopinterpolation', (5, 8, 6))):
        for index in order:
            for offset in (0, 4):
                expect(callback, sym['_wall'] + 32 * index + offset)
        call(name, 3)

    def rotate(ox, oy, x, y, angle, tx, ty):
        put(tx, 'i', -y)
        put(ty, 'i', x)

    put(hit + 51, 'ii', 12, 2560)
    for i in range(2):
        put(sym['_msx'] + 4 * (12 + i), 'i', 23 + i)
        put(sym['_msy'] + 4 * (12 + i), 'i', 19 + i)
        expect('rotatepoint', 0, 0, 23 + i, 19 + i, 512, None, None, effect=rotate)
        expect('dragpoint', 5 + i, 76 - i, -99 + i)
    call('ms', 3)
    require(get(actor, 'ii') == (95, -122), 'Moving sector origin')

    put(head + 2 * 2, 'h', 3)
    put(sym['_nextspritestat'] + 2 * 3, 'h', -1)
    put(player + 568, 'iii', 130, 141, 1000)
    put(player + 670, 'h', 6)
    put(owner + 42, 'h', 75)
    put(sector + 20, 'b', -16)
    put(sector + 28, 'b', 23)

    def nearest(sprite, distance):
        put(distance, 'i', 300)

    # Both sector queries deliberately receive the same player coordinates.
    expect('findplayer', actor, None, result=2, effect=nearest)
    randoms(1, 2)
    expect('updatesector', 193, 203, None)
    randoms(3, 4)
    expect('updatesector', 193, 203, None)
    randoms(5, 6)
    expect('cansee', 156, -62, 29994, 4, 193, 203, 995, 6, result=1)
    expect('check_fta_sounds', 3)
    expect('changespritestat', 3, 1)
    call('movefta')
    require(get(actor + 16, 'b') == (23,), 'Actor floor shade')
    put(actor + 14, 'h', 1062)
    put(sector + 12, 'h', 1)
    for visible in (0, 1):
        expect('findplayer', actor, None, result=2, effect=nearest)
        randoms(1, 2)
        expect('cansee', 95, -122, 29488, 4, 130, 141, 744, 6, result=visible)
        if visible:
            expect('changespritestat', 3, 6)
        call('movefta')
        require(get(hit + 17, 'h') == (0,), 'Wake timer')
    require(get(actor + 16, 'b') == (-16,), 'Prop ceiling shade')

    put(head + 2 * 5, 'h', 7)
    put(sym['_nextspritestat'] + 2 * 7, 'h', 3)
    put(actor + 14, 'h', 1890)
    for index, result in ((4, 3), (5, 0xffff)):
        require(call('ifhitsectors', index) == result, 'Sector explosion lookup')

    put(actor + 14, 'h', 532)
    put(actor + 42, 'h', 16)
    put(owner + 14, 'h', 532)
    put(owner + 34, 'h', 1)
    put(player + 832, 'h', 3)
    put(hit + 1, '4h', 2605, 2047, 17, 7)
    for god, coop in ((1, 0), (0, 1)):
        put(sym['_god'], 'B', god)
        put(sym['_coop'], 'i', coop)
        require(call('ifhitbyweapon', 3) == 0xffff and get(actor + 42, 'h') == (16,)
                and get(hit + 5, 'h') == (17,), 'God mode or friendly fire')
    put(sym['_ffire'], 'i', 1)
    put(player + 588, 'ii', -2147483648, 2147483647)
    require(call('ifhitbyweapon', 3) == 2605 and get(actor + 42, 'h') == (0,)
            and get(hit + 5, 'hh') == (-1, 3) and get(player + 712, 'h') == (7,)
            and get(player + 916, 'h') == (1,), 'Lethal damage and attribution')
    require(get(player + 588, 'ii') == (2146369536, -2146926593), 'Wrapped velocity')
    put(actor + 14, 'h', 777)
    put(hit + 1, '3h', 1646, 0, 0)
    require(call('ifhitbyweapon', 3) == 0xffff and get(hit + 5, 'h') == (0,), 'Small target')

    put(sym['_numcyclers'], 'h', 1)
    put(wall + 14, 'h', 2)
    put(wall + 32 + 28, 'h', 1)
    put(sector + 38, 'h', -3)
    for angle, shade in ((511, 6), (2047, 13)):
        put(sym['_cyclers'], '6h', 4, angle, 6, 13, 0, 1)
        call('movecyclers')
        require(get(sym['_cyclers'] + 2, 'h') == (angle - 3,)
                and all(get(p, 'b') == (shade,) for p in
                        (wall + 20, wall + 96 + 20, sector + 20, sector + 28))
                and get(wall + 32 + 20, 'b') == (0,), 'Cycling sector and linked wall')

    put(head + 2 * 13, 'h', 3)
    put(owner + 34, 'h', 2)
    put(player + 532, 'ii', 120, 163)
    put(player + 664, 'h', 768)
    put(player + 830, 'hh', -1, 7)
    put(player + 846, 'h', 3)
    put(player + 931, 'B', 1)
    put(player + 936, 'B', 1)
    put(sym['_sector'] + 40 * 6 + 34, 'h', 1)
    put(sector + 4, 'i', 400)
    put(hit + 47, 'i', 8)
    expect('setsprite', 3, 85, -100, 7312)
    call('movedummyplayers')
    require(get(actor + 12, 'h') == (257,) and get(actor + 28, 'h') == (768,)
            and get(hit + 47, 'i') == (0,), 'Water reflection')
    put(player + 830, 'h', 1)
    expect('deletesprite', 3)
    call('movedummyplayers')
    require(get(player + 846, 'h') == (-1,), 'Dummy deletion')

    # Player movement shares movedummyplayers' return, including the empty list.
    put(head + 2 * 10, 'h', -1)
    call('moveplayers')
    put(head + 2 * 10, 'h', 3)
    put(actor + 16, 'b', 12)
    put(sector + 20, 'b', -16)
    put(player + 666, 'h', 120)
    put(player + 798, 'h', 7)
    expect('setsprite', 3, 130, 141, 10728)
    call('moveplayers')
    require(get(actor + 16, 'b') == (-2,) and get(actor + 28, 'h') == (120,)
            and get(hit + 43, 'i') == (10728,), 'Camera pose and shade')

    put(player + 798, 'h', -1)
    put(player + 664, 'h', 4)
    put(owner, 'ii', 155, 101)
    expect('execute', 3, 2, 0)
    expect('getangle', 25, -40, result=1800)
    expect('getincangle', 4, 1800, result=-11)
    call('moveplayers')
    require(get(actor + 28, 'h') == (2046,) and get(player + 532, 'iii') == (130, 141, 5608),
            'Death pose and signed half-turn')

    put(sym['_multimode'], 'i', 2)
    put(sym['_ps'] + 1014 + 832, 'h', 7)
    put(sym['_god'], 'B', 1)
    put(sym['_max_player_health'], 'h', 100)
    put(actor + 21, 'B', 40)
    expect('findotherplayer', 2, None, result=1, effect=nearest)
    expect('execute', 3, 2, 300)
    call('moveplayers')
    require(get(player + 808, 'h') == (1,) and get(player + 854, 'h') == (7,)
            and get(player + 914, 'h') == (-1,), 'Knee attack selection')
    require(get(actor + 42, 'h') == (100,) and get(hit + 7, 'h') == (3,)
            and get(player + 904, 'h') == (1599,), 'God mode replenishment')

    put(actor + 30, 'h', -1)
    put(actor + 20, 'BB', 4, 35)
    put(actor + 36, 'h', 0)
    put(actor + 42, 'h', 7)
    put(player + 664, 'h', 2047)
    expect('movesprite', 3, -128, 64, 0, 0x10001)
    call('moveplayers')
    require(get(actor + 20, 'BB') == (8, 39) and get(actor + 42, 'h') == (8,),
            'Decoy growth and linked ssp')
    put(sector + 34, 'h', 1)
    expect('makeitfall', 3)
    expect('setsprite', 3, 130, 141, 18920)
    call('moveplayers')
    require(get(actor + 28, 'h') == (0,) and get(actor + 21, 'B') == (36,), 'Mirrored decoy')
    put(player + 910, 'h', -1)
    expect('deletesprite', 3)
    call('moveplayers')

    put(head + 2 * 11, 'h', 3)
    put(actor + 14, 'h', 9)
    put(actor + 40, 'hh', 612, 65)
    call('movefx')
    require(get(actor + 42, 'h') == (66,), 'Respawn countdown')
    expect('spawn', 3, 612, result=17)
    expect('deletesprite', 3)
    call('movefx')

    put(actor + 14, 'h', 5)
    put(actor + 38, 'hh', 1019, 100)
    put(sym['_screenpeek'], 'h', 2)
    put(sym['_SoundToggle'], 'i', 1)
    for distance, mode in ((99, 19), (100, 0)):
        expect('ldist', owner, actor, result=distance)
        expect('FX_SetReverb', mode)
        if not mode:
            expect('FX_SetReverbDelay', 0)
        call('movefx')
        require(get(hit + 47, 'ii') == (int(mode != 0), 1), 'Reverb boundary')

    # Use the compiled sprite sound wrapper down to the coordinate callback.
    put(sym['_AmbienceToggle'], 'i', 1)
    put(sym['_NumVoices'], 'i', 8)
    put(actor + 38, 'h', 35)
    put(sym['_soundm'] + 35, 'B', 2)
    put(sym['_soundpr'] + 35, 'B', 5)
    expect('dist', owner, actor, result=80)
    expect('FX_VoiceAvailable', 4, result=1)
    expect('play_xyz', 35, 3, 130, 141, 18920)
    call('movefx')
    require(get(hit + 47, 'i') == (1,), 'Ambient sound activation')
    expect('dist', owner, actor, result=120)
    expect('stopenvsound', 35, 3)
    call('movefx')
    require(get(hit + 47, 'i') == (0,), 'Ambient sound cutoff')
    put(sym['_soundm'] + 35, 'B', 16)
    put(actor + 40, 'h', 5)
    put(sym['_global_random'], 'h', 1039)
    put(sym['_myconnectindex'], 'h', 2)
    put(sym['_connecthead'], 'h', 2)
    put(sym['_connectpoint2'] + 4, 'h', -1)
    put(player + 670, 'h', 4)
    expect('sound', 36)
    call('movefx')
    call('movefx')
    require(get(hit + 63, 'i') == (2078,), 'Random ambient interval')

    for sound in (-1, 450):
        require(call('play_sprite_sound', sound, 3) == 0xffff, 'Rejected sample')
    expect('play_xyz', 449, 3, 130, 141, 18920, result=43)
    require(call('play_sprite_sound', 449, 3) == 43, 'Last valid sample')
    return calls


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
        rows = [r for r in registrations() if target in r['targets']
                and r['source'] in ('game/actors', 'game/sprclass', 'game/sndpos')]
        require(len(rows) == 3 and {r['name'] for r in rows} == {'actors', 'sprclass', 'sndpos'},
                'Missing or ambiguous actor unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'actor calls passed')


if __name__ == '__main__':
    main()
