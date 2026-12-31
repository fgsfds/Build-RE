"""Test synchronized player actions and sector interactions with synthetic inputs."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {'FTA': 2, 'play_sprite_sound': 2, 'stop_last_voice': 1, 'MUSIC_Continue': 0,
             'MUSIC_Pause': 0, 'FX_StopAllSounds': 0, 'clearsoundlocks': 0, 'FX_StopSound': 1,
             'release_sound': 1, 'EGS': 13, 'setpal': 1, 'lotsofmoney': 2, 'hitawall': 2,
             'hitasprite': 2, 'neartag': 11, 'hits': 1, 'updatesector': 3, 'krand': 0,
             'nextsectorneighborz': 4}
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs)
    shift = 3 if target == 'update' else 0

    def player(i):
        return sym['_ps'] + 1014 * i

    def sprite(i):
        return sym['_sprite'] + 44 * i

    def sector(i):
        return sym['_sector'] + 40 * i

    def wall(i):
        return sym['_wall'] + 32 * i

    def temp(i):
        return sym['_hittype'] + 71 * i + 47

    def val(addr, fmt='h'):
        return get(addr, fmt)[0]

    def link(kind, slot, *members):
        put(sym['_headsprite' + kind] + 2 * slot, 'h', members[0] if members else -1)
        for i, after in zip(members, [*members[1:], -1]):
            put(sym['_nextsprite' + kind] + 2 * i, 'h', after)

    def note(tag):
        expect('FTA', tag, p)

    def sound(tag, owner=9):
        expect('play_sprite_sound', tag, owner)

    p, s, sync = player(2), sprite(9), sym['_sync'] + 20
    put(sym['_myconnectindex'], 'h', 1)
    put(sym['_max_player_health'], 'i', 100)

    def prepare():
        put(p, '1014x')
        put(p + 532, 'iii', -412, 701, 4010)
        put(p + 568, 'iii', 139, -98, 3300)
        put(p + 664, 'hh2xh', 100, 123, 7)
        put(p + 786, 'hh', 5, -7)
        put(p + 798, 'h', -1)
        put(p + 832, 'h', 9)
        put(p + 910, 'h', -1)
        put(s, '44x')
        put(s + 20, 'B', 48)
        put(s + 24, 'h', 7)
        put(s + 42, 'h', 80)
        put(sync, '10x')
        put(sym['_screenpeek'], 'h', 2)
        put(sym['_pause_on'], 'h', 0)
        put(sym['_text_changed'], 'B', 0)
        put(sym['_status_changed'], 'B', 0)
        link('stat', 1)

    def keys(bits):
        put(sync + 6, 'I', bits)
        call('cheatkeys', 2)
        require(val(sync + 6, 'I') == bits, 'Local input copy')

    for mode in (0, 1, 0x10001):
        for phase in (0, 1):
            prepare()
            put(p + 640, 'i', mode)
            put(p + 844, 'h', phase)
            keys(0)
            require(val(p + 640, 'i') == (mode if phase else 0) and
                    val(p + 1013, 'B') == (9 if mode and not phase else 0), 'Aim and cheat gate')

    for knee, firing in ((True, 0), (True, 1), (False, 1)):
        prepare()
        put(p + 786, 'h', 0 if knee else 5)
        put(p + 820, 'h', firing)
        kick = not (knee and firing)
        if kick:
            note(80)
        keys((1 << 22) | (1 << 23) | (1 << 17))
        require(val(p + 850) == (14 if kick else 0) and val(p + 640, 'i') == 1 and not val(p + 894),
                'Kick precedes the interface gate')

    for enabled in (0, 1):
        for modifier in (0, 32):
            prepare()
            put(sym['_music_enabled'], 'i', enabled)
            put(sym['_KB_KeyDown'] + 0x59, 'B', 1)
            expect('MUSIC_Pause')
            expect('FX_StopAllSounds')
            expect('clearsoundlocks')
            keys((1 << 21) | modifier)
            keys(1 << 21)
            require(val(sym['_pause_on']) == (2 if modifier else 1) and
                    not val(sym['_KB_KeyDown'] + 0x59, 'B'), 'Pause latch')
            keys(0)
            if enabled:
                expect('MUSIC_Continue')
            keys(1 << 21)
            require(not val(sym['_pause_on']) and val(sym['_text_changed'], 'B') == 1 and
                    val(sym['_status_changed'], 'B') == 1, 'Resume and redraw flags')

    amounts = (826, 906, 796, 904, 852, 902, 924)
    messages = (3, 90, 91, 88, 101, 89, 6)
    for direction in (-1, 1):
        for start in range(8):
            for last in (0, 1):
                prepare()
                put(p + 969, 'B', start)
                if last:
                    for offset in amounts:
                        put(p + offset, 'h', 1)
                    icon = ((max(start, 1) - 1 + direction) % 7) + 1
                    note(messages[icon - 1])
                else:
                    icon = 0
                keys(1 << (20 if direction < 0 else 27))
                require(val(p + 969, 'B') == icon and val(p + 556, 'i') == 52, 'Inventory cycle')
    prepare()
    put(p + 996, 'B', 1)
    put(p + 796, 'h', 1)
    note(91)
    keys(1 << 29)
    require(not val(p + 996, 'B') and val(p + 969, 'B') == 3, 'Inventory refresh')

    for icon in (1, 2, 3, 4, 5):
        prepare()
        put(p + 969, 'B', icon)
        put(p + 798, 'h', 7)
        put(p + amounts[icon - 1], 'h', 400)
        keys(1 << 30)
        require(val(p + amounts[icon - 1]) == 400, 'No selected-item use through a camera')

    for heat in (0, 1):
        prepare()
        put(p + 969, 'B', 5)
        put(p + 852, 'h', 1)
        put(p + 976, 'B', heat)
        expect('setpal', p)
        sound(213)
        note(106 + heat)
        keys(1 << 30)
        require(val(p + 976, 'B') == 1 - heat, 'Night vision')
    for dose in (399, 400):
        prepare()
        put(p + 969, 'B', 2)
        put(p + 906, 'h', dose)
        if dose == 400:
            sound(217)
            note(12)
        keys((1 << 30) | (1 << 28))
        require(val(p + 906) == 399 and not val(p + 842), 'Steroids consume this edge')

    for supply in (11, 20, 21):
        prepare()
        put(p + 969, 'B', 1)
        put(p + 906, 'h', 1)
        put(p + 826, 'h', supply)
        sound(216)
        keys(1 << 30)
        require(val(s + 42) == min(100, 80 + supply) and val(p + 826) == max(0, supply - 20) and
                val(p + 969, 'B') == (1 if supply > 20 else 2), 'Medkit and inventory fallback')

    for current, amount in ((-1, 0), (-1, 1), (13, 1)):
        prepare()
        put(p + 969, 'B', 3)
        put(p + 796, 'h', amount)
        put(p + 910, 'h', current)
        put(temp(16) + 12, 'ii', 8, 9)
        put(sprite(16) + 42, 'h', 12)
        if current >= 0:
            sound(70, 13)
            note(48)
        elif amount:
            expect('EGS', 7, -412, 701, 11690, 532, -64, 0, 0, 100, 0, 0, -1, 10, result=16)
            note(47)
            sound(70, 16)
        else:
            note(49)
            sound(70, -1)
        keys(1 << 30)
        created = current < 0 and amount
        require(val(p + 910) == (16 if created else -1), 'Decoy owner')
        if created:
            require(get(temp(16) + 12, 'ii') == (0, 0) and
                    get(sprite(16) + 34, 'h6xh') == (2, 0), 'Decoy initialization')

    for flying, fuel, voice in ((0, 0, -1), (0, 1, 0), (0, 1, 13), (1, 2, 13)):
        prepare()
        put(p + 969, 'B', 4)
        put(p + 971, 'B', flying)
        put(p + 904, 'h', fuel)
        put(p + 926, 'i', voice)
        put(p + 1005, 'B', 6)
        put(p + 596, 'i', 112)
        if flying:
            sound(51)
            expect('stop_last_voice', 50)
            expect('stop_last_voice', 49)
            note(53)
        elif fuel:
            if voice:
                expect('FX_StopSound', voice)
                expect('release_sound', 245)
            sound(49)
            note(52)
        else:
            note(50)
        keys(1 << 30)
        require(val(p + 971, 'B') == int(not flying and fuel) and
                val(p + 926, 'i') == (0 if not flying and fuel else voice), 'Jetpack sound ownership')
        if flying:
            require(not val(p + 1005, 'B') and not val(p + 596, 'i'), 'Landing reset')

    # The real grant routine changes the selected slot and plays its
    # pickup sound. Keys 11 and 12 cycle ten slots even in the update.
    for slot in range(15):
        if slot in (10, 11):
            continue
        for quantity in (0, 3):
            prepare()
            put(p + 979 + slot, 'B', 1)
            put(p + 678 + 2 * slot, 'h', quantity)
            gun = slot - shift
            tracked = gun in (6, 7, 8, 9, 11, 12, 14)
            grant = slot == 0 or tracked or (gun in (10, 13) and quantity > 0)
            if tracked:
                sound({6: 5, 7: 169}.get(gun, 219))
            keys((slot + 1) << 8)
            require(val(p + 786) == (slot if grant else 5), 'Weapon mapping')
            empty = tracked and not quantity
            require(val(p + 900) == (32 if empty else 0) and val(p + 920) == (5 if empty else 0),
                    'Empty weapon display')
    for direction, key in ((-1, 11), (1, 12)):
        prepare()
        pistol = 6 + shift
        put(p + 786, 'h', (pistol - direction) % 10)
        put(p + 979 + pistol, 'B', 1)
        put(p + 678 + 2 * pistol, 'h', 1)
        sound(5)
        keys(key << 8)
        require(val(p + 786) == pistol, 'Weapon cycle wrap')
        prepare()
        keys(key << 8)
        require(val(p + 786) == 0 and val(p + 788) == 5, 'No ammo falls back to slot zero')

    prepare()
    put(p + 820, 'h', 1)
    put(p + 978, 'B', 1)
    keys(1 << 28)
    require(val(p + 794) == -1 and val(p + 842) == -1024, 'Unsigned pending weapon and turn')
    for prior in (0, 1):
        prepare()
        put(p + 978, 'B', prior)
        keys(1 << 28)
        require(val(p + 786) == 5 and val(p + 842) == -1024, 'No-selection byte alias')
    for state in (0, 1):
        prepare()
        put(p + 977, 'B', state)
        put(p + 914, 'h', -9 * state)
        note(73 + state)
        keys(1 << 19)
        require(val(p + 977, 'B') == 1 - state and val(p + 914) == (10 if state else -1),
                'Holster and draw')

    if shift:
        # Slot 14 toggles to slot 19. The grow bit is wider than
        # subweapon, yet a negative short sign-extends into it.
        for sub, weapon in ((0, 14), (-1, 19)):
            prepare()
            put(p + 676, 'h', sub)
            for slot in (14, 19):
                put(p + 979 + slot, 'B', 1)
                put(p + 678 + slot * 2, 'h', 2)
            sound(219)
            keys(15 << 8)
            require(val(p + 786) == weapon and val(sym['_status_changed'], 'B') == 1,
                    'Signed subweapon selection')
        for owned in (0, 1):
            prepare()
            put(p + 979 + 18, 'B', owned)
            put(sprite(13) + 14, 'h', 26)
            put(sprite(13) + 30, 'h', 9)
            link('stat', 1, 13)
            keys(14 << 8)
            require(val(p + 786) == (18 if owned else 5) and val(p + 992, 'B') == 1,
                    'Empty bomb slot finds a remote')

    use, escape = 1 << 29, 1 << 31
    room, item, face = sector(7), sprite(13), wall(6)
    tagsector, tagwall, tagsprite, distance = (
        sym['_neartag' + field] for field in ('sector', 'wall', 'sprite', 'hitdist'))

    def board(tag=0):
        prepare()
        put(room, '80x')
        put(room + 34, 'hh', tag, 77)
        put(item, '44x')
        put(face, '32x')
        put(temp(13), '24x')
        put(sym['_cashman'], 'B', 0)
        put(sym['_coop'], 'i', 0)
        put(sym['_lockout'], 'i', 0)
        put(sym['_numwalls'], 'h', 0)
        put(sym['_numanimwalls'], 'h', -1)
        for status in (0, 3, 6, 8, 11):
            link('stat', status)
        link('sect', 7)
        link('sect', 8)

    def interact(bits=use):
        put(sync + 6, 'I', bits)
        call('checksectors', 2)

    for tag in (32767, -2):
        board(tag)
        put(p + 930, 'B', 16)
        if tag == 32767:
            note(9)
        interact()
        require(not val(room + 34), 'Special tag consumed before typing guard')
        if tag == 32767:
            require(val(p + 1007, 'B') == 1, 'Secret count')
        else:
            require(get(p + 856, 'hh') == (208, 77), 'Delayed exit')

    for level, bonus, after in ((2, 0, 3), (5, 0, 0), (11, 4, 4)):
        board(-1)
        put(sym['_connecthead'], 'h', 2)
        put(sym['_connectpoint2'] + 4, 'hh', 3, -1)
        put(player(1) + 930, 'B', 42)
        put(sym['_from_bonus'], 'h', bonus)
        put(sym['_level_number'], 'i', level)
        put(sym['_volume_number'], 'i', 1)
        interact()
        require(val(sym['_level_number'], 'i') == after and
                val(sym['_m_level_number'], 'i') == after and not val(sym['_from_bonus']),
                'Level wrap and bonus return')
        require(tuple(val(player(i) + 930, 'B') for i in (1, 2, 3)) == (42, 8, 8),
                'Exit uses the connected list')

    for tag in (9999, 10000, 16382, 16383):
        for viewer, coop in ((1, 0), (1, 1), (2, 0)):
            board(tag)
            put(sym['_screenpeek'], 'h', viewer)
            put(sym['_coop'], 'i', coop)
            put(s + 42, 'h', 0)
            audible = 10000 <= tag < 16383
            if audible and (viewer == 2 or coop):
                sound(tag - 10000)
            interact()
            require(val(room + 34) == (0 if audible else tag), 'Sound tag boundaries')

    def scan(index=-1, length=300):
        expect('hitawall', p, None, result=length, effect=lambda obj, addr: put(addr, 'h', index))

    def near(z=4010, *, sector_id=-1, wall_id=-1, sprite_id=-1, flags=1, saved=False):
        def fill(*args):
            put(tagsector, 'h', sector_id)
            put(tagwall, 'h', wall_id)
            put(tagsprite, 'h', sprite_id)
            put(distance, 'i', 72)

        x, y = (139, -98) if saved else (-412, 701)
        expect('neartag', x, y, z, 7, 123, tagsector, tagwall, tagsprite, distance, 1280,
               flags, effect=fill)

    def retries(last=-1):
        scan()
        near()
        near(6058)
        near(8106)
        near(8106, sprite_id=last, flags=3)

    for length, active in ((1279, 0), (1280, 0), (1279, 1)):
        board()
        put(face + 14, 'h', 16)
        put(face + 18, 'h', 560)
        put(face + 26, 'h', 99)
        put(sym['_sample_state'] + 99 * 13 + 9, 'i', active)
        put(sym['_cashman'], 'B', 1)
        expect('lotsofmoney', s, 2)
        scan(6, length)
        if length < 1280 and not active:
            sound(99)
        interact()
        expect('lotsofmoney', s, 2)
        interact()
        require(val(p + 1001, 'B') == 1, 'Hold does not scan again')
        interact(0)
        require(not val(p + 1001, 'B'), 'Release clears the use latch')

    for tile in (603, 753, 1294, 1312, 1317, 1321, 1325, 1323, 1334, 1395, 1336, 3450, 4864, 4866):
        board()
        put(item + 14, 'h', tile)
        retries(13)
        interact()
        require(val(tagsprite) == 13, 'High-tag early return')
    for length, roll in ((511, 15), (-511, 16), (512, 15)):
        board()
        retries(13)
        expect('hits', 9, result=length)
        if abs(length) < 512:
            expect('krand', result=roll)
            sound(207 if roll == 15 else 209)
        interact()
        require(val(tagsprite) == -1, 'High-tag reset and search')

    for length in (1280, 1281):
        board(2)
        put(item + 14, 'h', 563)
        retries()
        expect('hitasprite', 9, tagsprite, result=length, effect=lambda i, addr: put(addr, 'h', 13))
        if length == 1280:
            sound(36)
        else:
            expect('hits', 9, result=512)
        interact()
        require(val(s + 42) == (81 if length == 1280 else 80), 'Underwater sprite distance')

    def select(tile):
        board()
        put(item + 14, 'h', tile)
        scan()
        near(sprite_id=13)

    for tile in (569, 571):
        for health, lock, active in ((90, 0, 0), (91, 1, 1), (100, 0, 1)):
            select(tile)
            put(s + 42, 'h', health)
            put(sym['_lockout'], 'i', lock)
            if not lock:
                sound(28)
            interact()
            require(val(s + 42) == 100 and val(p + 674) == (100 if health == 90 else 0),
                    'Healing cap and last extra')
            require(val(p + 600, 'i') == 5720 and val(p + 918) == 58 and val(p + 914) == -1,
                    'Cooldown and holster')
            interact(0)
            scan()
            near(sprite_id=13)
            put(sym['_sample_state'] + 79 * 13 + 9, 'i', active)
            if not active:
                sound(79)
            interact()
    for palette, overlay in ((4, 0), (0, 0), (4, 1)):
        select(142)
        put(item + 17, 'B', palette)
        put(item + 38, 'h', 23)
        put(face + 18, 'h', overlay)
        put(sym['_secretlevel'], 'h', 27)
        scan(6)
        interact()
        require(val(sym['_secretlevel']) == (27 if overlay else (23 if palette else 0)) and
                val(temp(13), 'i') == int(not overlay), 'Exit button and secret level')
    for hp in (99, 100):
        select(563)
        put(s + 42, 'h', hp)
        if hp < 100:
            sound(36)
        interact()
        require(val(s + 42) == 100 and val(temp(13), 'i') == 1 and val(item + 30) == 9,
                'Fountain ownership and cap')
    select(1069)
    sound(21)
    expect('krand', result=7)
    interact()
    require(val(s + 42) == 75 and get(p + 1008, 'BBB') == (48, 48, 64) and
            val(p + 628, 'i') == 32, 'Plug damage and tint')

    def cameras():
        link('stat', 1, 31, 32, 33)
        for i, tile, busy in [(31, 621, 1), (32, 622, 2), (33, 621, 0)]:
            put(sprite(i) + 14, 'h', tile)
            put(sprite(i) + 24, 'h', 8)
            put(sprite(i) + 34, 'h2xh', busy, 45)

    def restore():
        expect('updatesector', 139, -98, p + 670,
               effect=lambda x, y, room_ptr: put(room_ptr, 'h', 21))
        expect('setpal', p, effect=lambda ptr: require(val(ptr + 670) == 21, 'Restored sector'))

    for tile in (499, 502):
        select(tile)
        cameras()
        put(item + 40, 'h', 45)
        sound(212, 13)
        expect('setpal', p, effect=lambda ptr: require(val(ptr + 670) == 8, 'Camera palette'))
        interact()
        require(val(p + 670) == 7 and val(p + 798) == 33 and val(item + 30) == 33 and
                val(item + 34) == val(sprite(33) + 34) == 1, 'First free matching camera')

    for speed, bits, leave in [(768, 0, False), (-769, 0, True), (0, use, True), (0, escape, True)]:
        board()
        cameras()
        put(p + 798, 'h', 31)
        put(sync + 4, 'h', speed)
        put(sym['_KB_KeyDown'] + 1, 'B', 1)
        if bits == use:
            scan()
            near(3300, saved=True)
        if leave:
            restore()
        interact(bits)
        require(val(p + 798) == (-1 if leave else 31) and
                val(sym['_KB_KeyDown'] + 1, 'B') == int(not leave), 'Camera release threshold')
        if leave:
            require(get(p + 532, 'iii') == (139, -98, 3300) and val(p + 664) == 123 and
                    not val(sprite(31) + 34) and val(sprite(32) + 34) == 2, 'Saved view and peers')

    # A nearby swing door needs an idle effector and no controller.
    for tag, trigger in ((23, 0), (23, 2), (23, 8), (0x4017, 0)):
        board()
        put(sector(8) + 34, 'h', tag)
        put(item + 14, 'h', 1)
        put(item + 24, 'h', 8)
        put(item + 38, 'hh', 11, 24)
        put(temp(13) + 12, 'i', 9)
        link('stat', 3, 13)
        put(sprite(14) + 14, 'h', trigger)
        link('sect', 8, 14, 13)
        scan()
        near(sector_id=8)
        interact()
        moved = tag == 23 and not trigger
        require(val(sector(8) + 34, 'H') == (0x8017 if moved else tag) and
                get(temp(13) + 12, 'ii') == ((-9, 1) if moved else (9, 0)), 'Nearby swing door')

    # An empty query can fall back to the floor beneath the player.
    for trigger in (0, 2, 8):
        board(16)
        for key in ('_animatecnt', '_numinterpolations'):
            put(sym[key], 'i', 0)
        put(room + 38, 'h', 23)
        put(sector(8) + 8, 'i', 911)
        put(item + 14, 'h', trigger)
        link('sect', 7, 13)
        retries()
        if not trigger:
            expect('nextsectorneighborz', 7, 0, 1, 1, result=8)
        interact()
        require(val(tagsector) == 7 and val(sym['_animatecnt'], 'i') ==
                val(sym['_numinterpolations'], 'i') == int(not trigger), 'Floor fallback')
        if not trigger:
            require(val(sym['_animategoal'], 'i') == 911 and val(sym['_animatevel'], 'i') == 23 and
                    val(sym['_curipos'], 'i') == room + 8, 'Floor uses real interpolation')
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
        names = ({'sectoru', 'combatu'} if target == 'update' else
                 {'sector', 'combat'})
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous interaction unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'input and sector interaction calls passed')


if __name__ == '__main__':
    main()
