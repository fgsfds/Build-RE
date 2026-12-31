"""Exercise the relocated premap and palette code with synthetic players and rosters."""
import argparse
import json
from pathlib import Path
import struct
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    update = target == 'update'
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, {'krand': 0})
    index = 2
    p = sym['_ps'] + 1014 * index
    pistol, bomb, remote = (9, 13, 18) if update else (6, 10, 15)
    capacities = (12, 20, 40, 75, 75, 75, 100, 100) if update else (12, 40, 75, 75, 100)
    ammo = (200, 200, 400, 320, 400, 400, 400, 400) if update else (200, 400, 320, 400, 400)
    armour = 32613
    put(sym['_max_armour_amount'], 'h', armour)

    # Check the whole packed player, including the two adjacent records'
    # boundary bytes. Every unset field starts with a nonzero pattern.
    expected = bytearray(1022)

    def set_field(at, fmt, *values):
        struct.pack_into('<' + fmt, expected, at + 4, *values)

    def seed(*fields):
        expected[:] = bytes(1 + (j * 71) % 255 for j in range(len(expected)))
        for field in fields:
            set_field(*field)
        put(p - 4, '1022s', expected)

    def verify(name):
        actual, = get(p - 4, '1022s')
        changed = [j - 4 for j, v in enumerate(expected) if v != actual[j]]
        require(not changed, f'{name} unexpected player offsets {changed}')

    # Solo and co-op use the player's own spawn. Other multiplayer
    # modes use exactly one full-width RNG result modulo the spot count.
    put(sym['_numplayersprites'], 'B', 5)
    for players, coop, random, slot in [(1, 0, None, 2), (3, 1, None, 2),
                                         (3, 0, 65543, 3), (2, 2, 9, 4)]:
        seed()
        put(sym['_multimode'], 'i', players)
        put(sym['_coop'], 'i', coop)
        coords = (-200000 + slot, 310000 + slot, -105000 + slot)
        put(sym['_po'] + slot * 16, 'iiihh', *coords, -31, 7)
        if random is not None:
            expect('krand', result=random)
        call('pickrandomspot', index)
        set_field(532, 'iii', *coords)
        set_field(560, 'ii', *coords[:2])
        set_field(568, 'iii', *coords)
        set_field(664, 'h', -31)
        set_field(670, 'h', 7)
        verify('pickrandomspot')

    # The six columns are permuted in each record. Fill the hole in
    # the first eight records with a canary and include an embedded NUL.
    team, reserve = sym['_starting_roster'], sym['_reserve_members']
    team_image = bytearray([0x9d] * 504)
    reserve_image = bytearray([0x7a] * 460)
    struct.pack_into('<iiii', team_image, 0, 9000, 0, 0, 0)
    for slot in range(18):
        ptr = 0x510000 + 32 * slot
        name = bytes((65 + slot, 0, *range(88 + slot, 96 + slot)))
        put(ptr, '10s', name)
        put(sym['_member_names'] + 4 * slot, 'I', ptr)
        record, at = ((team_image, 136 + 46 * slot) if slot < 8 else
                      (reserve_image, 46 * (slot - 8)))
        record[at:at + 10] = name
        for column, offset in enumerate((22, 34, 26, 38, 42, 30)):
            value = -120000 + 83000 * column + 97 * slot
            put(sym[f'_stat{column}'] + 4 * slot, 'i', value)
            if slot >= 8 or column != 5:
                struct.pack_into('<i', record, at + offset, value)

    def clear_roster():
        put(team - 1, '506s', b'\x9d' * 506)
        put(reserve - 1, '462s', b'\x7a' * 462)

    def roster():
        set_field(644, 'i', 0)
        set_field(652, 'I', team)
        require(get(team - 1, '506s') == (b'\x9d' + team_image + b'\x9d',), 'Starting roster')
        require(get(reserve - 1, '462s') == (b'\x7a' + reserve_image + b'\x7a',), 'Reserves')

    clear_roster()
    seed()
    call('init_roster', index)
    roster()
    verify('init_roster')

    def magazines():
        set_field(720, f'{len(capacities)}h', *capacities)
        set_field(752, '17h', *([0] * 17))

    def weapons():
        set_field(678 + 2, '16h', *ammo, *([0] * (16 - len(ammo))))
        set_field(979, '17B', 0, *([1] * len(ammo)), *([0] * (16 - len(ammo))))
        set_field(979 + remote, 'B', 0)
        set_field(786, 'hh', 1, -1)
        set_field(820, 'h', 5)
        set_field(914, 'h', 6)
        set_field(900, 'h', 0)
        set_field(600, 'i', 0)
        set_field(977, 'B', 0)
        if update:
            magazines()

    def inventory():
        set_field(969, 'B', 0)
        set_field(924, 'h', 0)
        for at in (974, 976, 971):
            set_field(at, 'B', 0)
        for at in (902, 852, 904, 796, 826, 906):
            set_field(at, 'h', 0)
        set_field(908, 'hh', armour, -1)

    for name, fields in [('resetweapons', weapons), ('resetinventory', inventory)]:
        seed()
        call(name, index)
        fields()
        verify(name)

    # The retail fill follows a real water or slime palette selection.
    # The update leaves the initial palette and both magazine arrays alone.
    for players, coop, drug, level, gun, sky, palette in [
            (1, 0, 399, 0, pistol, 200, '_slimepal'),
            (2, 0, 400, 1, 1, 203, '_waterpal'),
            (3, 1, -1, 2, pistol, 202, '_slimepal'),
            (2, 2, 401, 3, remote, 0, '_waterpal')]:
        clear_roster()
        seed((670, 'h', 7), (786, 'h', gun), (906, 'h', drug))
        put(sym['_sector'] + 40 * 7 + 16, 'h', sky)
        put(sym['_sector'] + 40 * 7 + 34, 'h', 2)
        for key, value in [('multimode', players), ('coop', coop), ('level_number', level),
                           ('fricxv', -431), ('fricyv', 115)]:
            put(sym['_' + key], 'i', value)
        for key in ('show_help', 'showallmap', 'status_changed'):
            put(sym['_' + key], 'B', 87)
        if not update:
            put(sym['_restorepalette'], 'B', 0)
        call('resetplayerstats', index)
        roster()
        set_field(648, 'i', 100)
        for at in (528, 556, 580, 584, 588, 592, 596, 600, 612, 620, 624):
            set_field(at, 'i', 0)
        for at in (668, 676, 790, 792, 800, 802, 804, 808, 812, 814, 824, 838,
                   840, 842, 844, 848, 850, 896, 898, 900, 912, 918, 920, 922):
            set_field(at, 'h', 0)
        for at in (712, 794, 798, 818, 828, 830, 846, 854, 910):
            set_field(at, 'h', -1)
        for at in (931, 932, 934, 935, 936, 970, 971, 972, 975, 976, 977, 978,
                   996, 1001, 1002, 1003, 1005):
            set_field(at, 'B', 0)
        set_field(544, 'ii', 140, 140)
        set_field(636, 'i', 777)
        set_field(672, 'h', -512 if level & 1 else 512)
        set_field(806, 'h', 390)
        set_field(822, 'h', 7 if players > 1 and coop != 1 else 0)
        set_field(820, 'h', 5 if gun == pistol else 0)
        set_field(914, 'h', 6)
        set_field(997, 'I', sym['_palette' if update else palette])
        set_field(1013, 'B', 9)
        if drug < 400:
            set_field(906, 'h', 0)
            set_field(969, 'B', 0)
        if not update:
            magazines()
            require(get(sym['_restorepalette'], 'B') == (1,), 'Retail palette refresh')
        verify('resetplayerstats')
        for key in ('show_help', 'showallmap', 'status_changed'):
            require(get(sym['_' + key], 'B') == (int(key == 'status_changed'),), key)
        for key in ('fricxv', 'fricyv'):
            require(get(sym['_' + key], 'i') == (0,), key)

    # Retain a remote on transition and co-op, but return a bomb and
    # change the active slot. Non-cooperative multiplayer always resets.
    globals_ = {
        'h': ('spriteqloc', 'screenpeek', 'numanimwalls', 'numcyclers', 'pause_on',
              'camerasprite', 'camsprite'),
        'B': ('parallaxtype', 'eog', 'earthquaketime'),
        'i': ('animatecnt', 'randomseed', 'tempwallptr', 'numinterpolations',
              'startofdynamicinterpolations'),
    }
    values = {'randomseed': 17, 'screenpeek': 5, 'camsprite': -1, 'camerasprite': -1}
    for count, coop, mode, current, queued, reset in [
            (1, 1, 0, remote, 5, True), (1, 0, 8, remote, 0, False),
            (3, 1, 0, remote, 4, False), (3, 0, 8, remote, 2, True),
            (2, 1, 9, pistol, 0, False), (2, 2, 1, pistol, 3, True)]:
        seed((786, 'h', current), (678 + 2 * bomb, 'h', 32767))
        put(sym['_numplayers'], 'h', count)
        put(sym['_coop'], 'i', coop)
        put(sym['_const_visibility'], 'i', -271101)
        put(sym['_myconnectindex'], 'h', 5)
        put(sym['_spriteqamount'], 'h', queued)
        put(sym['_spriteq'] - 2, '7h', *range(7))
        for fmt, keys in globals_.items():
            for key in keys:
                put(sym['_' + key], fmt, 93)
        call('resetprestat', index, mode)
        for fmt, keys in globals_.items():
            for key in keys:
                require(get(sym['_' + key], fmt) == (values.get(key, 0),), key)
        require(get(sym['_spriteq'] - 2, '7h') == (0, *([-1] * queued), *range(queued + 1, 7)),
                'Sprite queue length')
        for at in (933, 977, 1001, 1006, 1007, 1011, 1012, 973):
            set_field(at, 'B', 0)
        for at in (844, 856, 858, 892, 900):
            set_field(at, 'h', 0)
        set_field(628, 'i', 0)
        set_field(616, 'i', -271101)
        set_field(600, 'i', 0)
        set_field(914, 'h', 6)
        set_field(820, 'h', 5)
        set_field(788, 'h', -1)
        set_field(834, 'h', -1)
        if reset:
            weapons()
            inventory()
        elif current == remote:
            set_field(678 + 2 * bomb, 'h', -32768)
            set_field(786, 'h', bomb)
        verify('resetprestat')

    for sky, initial, scale in [(79, 1, 32768), (80, 1, 65536), (81, 65536, 65536),
                                (84, 0, 65536), (87, 65535, 32768), (88, -4, 65536),
                                (89, 65537, 32768), (-1, -1, 32768)]:
        put(sym['_parallaxyscale'], 'i', initial)
        put(sym['_pskybits'], 'h', 9)
        put(sym['_pskyoff'] - 2, '258h', *range(1, 259))
        call('setupbackdrop', sky)
        require(get(sym['_parallaxyscale'], 'i') == (scale,), 'Backdrop scale')
        require(get(sym['_pskybits'], 'h') == (3,), 'Backdrop bits')
        require(get(sym['_pskyoff'] - 2, '258h') == (1, *([0] * 256), 258), 'Backdrop offsets')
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
        names = {'playeru', 'premapu'} if target == 'update' else {'player', 'premap'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous premap unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'premap calls passed')


if __name__ == '__main__':
    main()
