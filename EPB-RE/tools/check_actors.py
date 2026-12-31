"""Exercise linked actor helpers on synthetic records, with scripted engine calls."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'movesprite': 5, 'krand': 0, 'EGS': 13, 'getflorzofslope': 3,
        'setinterpolation': 1, 'stopinterpolation': 1, 'rotatepoint': 7,
        'dragpoint': 3, 'findplayer': 2, 'updatesector': 3, 'cansee': 8,
        'check_fta_sounds': 1, 'changespritestat': 2, 'deletesprite': 1,
        'setsprite': 4, 'execute': 3, 'findotherplayer': 2, 'getangle': 2,
        'getincangle': 2, 'makeitfall': 1, 'spawn': 2, 'ldist': 2, 'dist': 2,
        'FX_SetReverb': 1, 'FX_SetReverbDelay': 1, 'FX_VoiceAvailable': 1,
        'stopenvsound': 2, 'sound': 1, 'play_xyz': 5,
    }
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)
    require(sym['badguy_'] == sym['sprite_actor_'], 'Actor classifier address')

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
    return len(calls)


def check_fallers(target, objects, sections, rows, build):
    # Link ifhitbyweapon, ssp, movesprite and both space checks. The
    # engine callbacks supply collisions, random values and new sprites.
    stubs = {'krand': 0, 'EGS': 13, 'deletesprite': 1, 'clipmove': 10, 'changespritesect': 2}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def hit(i):
        return sym['_hittype'] + 71 * i

    head = sym['_headspritestat'] + 12 * 2
    links = sym['_nextspritestat']
    sector = sym['_sector'] + 4 * 40
    s, h = sprite(3), hit(3)

    def reset(state=0):
        put(head, 'h', 3)
        put(sym['_gravity'], 'i', 600)
        for i, tile in ((3, 920), (7, 1250), (8, 1255), (9, 1250)):
            a = sprite(i)
            put(links + i * 2, 'h', -1)
            put(a, '44s', b'')
            put(a, '3iHh', 100, -150, 10000, 65, tile)
            put(a + 18, 'B', 7)
            put(a + 24, '4h', 4, 12, 123, -1)
            put(a + 38, '3h', 0, 61 if i != 9 else 62, 10)
            put(hit(i), '71s', b'')
            put(hit(i) + 5, 'h', -1)
            put(hit(i) + 19, 'ii', 60000, 0)
        put(h + 47, 'i', state)
        put(sector, '80s', b'')
        put(sector + 8, 'i', 60000)

    def run():
        call('movefallers')

    put(head, 'h', -1)
    run()  # Jump directly into the shared movefx epilogue.
    for weapon, damage, health, released, pending in (
            (2605, -1, 10, False, -1), (2605, 9, 1, False, -1),
            (123, 10, 10, False, 0), (916, 11, -1, True, -1),
            (2605, 10, 0, True, -1), (1670, 10, 0, True, -1),
            (1247, 10, 0, True, -1), (1079, 10, 0, True, -1)):
        reset()
        put(h + 1, '3h', weapon, 0, damage)
        put(s + 8, 'i', -2147483648)
        run()
        require(get(s + 42, 'h') == (health,) and get(h + 5, 'h') == (pending,) and
                get(h + 47, 'ii') == (int(released), 123), 'Damage type and release threshold')
        require(get(s + 8, 'i') == (-2147483648,) and get(s + 28, 'h') == (123,),
                'Restore height across signed wrap and preserve angle')

    reset()
    put(h + 1, '3h', 2605, 0, 10)
    for i, successor in ((3, 7), (7, 8), (8, 9)):
        put(links + i * 2, 'h', successor)
        put(sprite(successor) + 38, 'h', 9)
    run()
    require(get(s + 12, 'H') == (1,), 'Clear hitscan flag on the triggering sprite')
    for i in (7, 8, 9):
        require(get(sprite(i) + 12, 'H') == (65 if i == 9 else 0x8001,) and
                get(hit(i) + 47, 'i') == (int(i != 9),) and
                get(sprite(i) + 38, 'h') == (9 if i == 9 else 6,),
                'Release matching steam sprites and advance their delay on this tick')

    reset(1)
    put(s + 38, 'h', 4)
    run()
    require(get(s + 36, 'hh') == (0, 1), 'Delay above three')
    expect('krand', result=49)
    expect('krand', result=1027)
    run()
    require(get(s + 32, '4h') == (17, 0, -1027, -2) and get(s + 8, 'i') == (10000,),
            'Set both velocities without moving on the launch tick')

    for ceiling, floor, palette, speed, final in (
            (0, 0, 0, -3, 597), (1, 0, 0, -3, 97), (1, 1, 0, -3, -3),
            (1, 1, 1, -3, 597), (0, 0, 0, 6000, 6144)):
        reset(1)
        put(sector + 12, '3h', ceiling, floor, 84)
        put(sector + 21, 'B', palette)
        put(sector + 24, 'h', 80)
        put(s + 36, 'h', speed)
        run()
        require(get(s + 36, 'h') == (final,) and get(s + 8, 'i') == (10000 + final,),
                'Space gravity and falling speed cap')

    # A move crosses into sector 5, whose floor is both a sky and close
    # enough for impact. Gravity sees the sky, but impact uses sector 4.
    reset(1)
    put(s + 28, 'h', 0)
    put(s + 32, '3h', 21, 0, 10)
    put(sym['_sintable'] + 1024, 'h', 16384)
    put(sector + 40 + 8, 'i', 10010)
    put(sector + 40 + 14, 'h', 1)
    put(sector + 40 + 24, 'h', 80)

    def slide(x, y, z, candidate, *_):
        require(get(candidate, 'h') == (4,) and get(z, 'i') == (10000,), 'Initial clip state')
        put(candidate, 'h', 5)
        put(x, 'i', 113)

    expect('clipmove', s, s + 4, None, None, 13 << 13, 0, 28, 1024, 1024, 0x10001, effect=slide)
    expect('changespritesect', 3, 5, effect=lambda i, n: put(sprite(i) + 24, 'h', n))
    run()
    require(get(s, '3i') == (113, -150, 10015) and get(s + 32, 'h') == (13,),
            'Horizontal drag and sector switch')

    for gap, pieces in ((4096, 0), (4095, 1), (256, 8)):
        reset(1)
        put(sector + 8, 'i', 10000 + gap)
        put(sym['_gravity'], 'i', 0)
        put(links + 6, 'h', 7)
        put(hit(7) + 47, 'i', 1)
        put(sprite(7) + 38, 'h', 12)
        if gap == 256:
            put(s + 36, 'h', -80)
        if pieces:
            expect('krand', result=pieces - 1)
            for j in range(pieces):
                for value in (2049, 66, 2051, 16 + j, 8197, 262, 263):
                    expect('krand', result=value)
                expect('EGS', 4, -21, -272, 7947, 2390 + j, -8, 48, 48, 3, 66, -513, 3, 5,
                       result=17 + j)
            expect('deletesprite', 3, effect=lambda i: put(links + 2 * i, 'h', -1))
        run()
        require(get(sprite(7) + 38, 'h') == (9,), 'Continue from the link saved before deletion')
        require(get(s + 8, 'i') == (10000,), 'No vertical step at the floor clearance limit')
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
        rows = [r for r in registrations() if target in r['targets']
                and r['source'] in ('game/actors', 'game/sprclass', 'game/sndpos')]
        require(len(rows) == 3 and {r['name'] for r in rows} == {actors, 'sprclass', 'sndpos'},
                'Missing or ambiguous actor unit')
        count = check(target, info['objects'], layout[target], rows, args.build)
        names = {actors, 'sprclass', 'tilea', 'tileb',
                 'combat' if target == 'retail-1.0' else 'combatu'}
        fallers = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(fallers) == len(names) and {r['name'] for r in fallers} == names,
                'Missing or ambiguous faller units')
        tested = check_fallers(target, info['objects'], layout[target], fallers, args.build)
        print(target, count, 'actor and', tested, 'faller calls passed')


if __name__ == '__main__':
    main()
