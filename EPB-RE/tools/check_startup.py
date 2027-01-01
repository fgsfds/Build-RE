"""Run the EPB command-line, startup and ordering screens on synthetic state."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    shutdown = ('save_results', 'SoundShutdown', 'MusicShutdown', 'uninittimer',
                'uninitengine', 'CONTROL_Shutdown', 'CONFIG_WriteSetup', 'KB_Shutdown')
    stubs = dict.fromkeys(shutdown + (
        'KB_FlushKeyboardQueue', 'KB_KeyWaiting', 'getpackets', 'flushperms', 'nextpage',
        'MUSIC_StopSong', 'waitforeverybody', 'KB_Startup', 'CONFIG_GetSetupFilename',
        'CONFIG_ReadSetup', 'initengine', 'inittimer', 'genspriteremaps', 'read_menu_palettes',
        'readsavenames', 'SetupGameButtons', 'MusicStartup', 'SoundStartup', 'getnames'), 0)
    stubs.update({
        'puts': 1, 'printf': 1, 'atol': 1, 'strchr': 2, 'strcat': 2, 'strcpy': 2,
        'SafeFileExists': 1, 'initgroupfile': 1, 'setpackettimeout': 2,
        'setview': 4, 'palto': 4, 'clearview': 1, 'sound': 1, 'rotatesprite': 12,
        'kopen4load': 2, 'kfilelength': 1, 'kread': 3, 'MUSIC_RegisterTimbreBank': 1,
        'kclose': 1, 'loadefs': 2, 'CONTROL_Startup': 3, 'loadpics': 1, '__STOSB': 4,
        'initmultiplayers': 3, 'read_game_data': 1, 'trigger_handler': 1, 'resetplayerstats': 1,
        'wrap_strlen': 1, 'genericmultifunction': 4,
    })
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl=('printf',))

    def addr(name):
        return sym['_' + name]

    def read(name, fmt='i'):
        return get(addr(name), fmt)[0]

    def message(name):
        expect('puts', addr(name))

    def parse(*options):
        argv = 0x500000
        words = ('epb', *options)
        for i, text in enumerate(words):
            buf = argv + (i + 1) * 256
            put(argv + i * 4, 'I', buf)
            put(buf, '256s', text.encode('ascii'))
        call('checkcommandline', len(words), argv)

    put(addr('god'), 'BBB', 4, 5, 6)
    parse()
    require(get(addr('god'), 'BBB') == (0, 0, 0), 'Command reset')
    require(read('fta_on') == 1 and read('player_skill') == read('m_player_skill') == 2,
            'Command defaults')
    for digit in range(1, 6):
        if digit == 1:
            message('level_label')
        put(addr('coords_enabled'), 'i', 0)
        parse('/' + str(digit), '/w')
        require(read('match_level') == digit - 1 and not read('coords_enabled'), 'Early return')
    parse('/9', '-8', '/w')
    require(read('warp_on', 'B') == 11 and read('mute_network_music', 'B') == 1
            and read('coords_enabled') == 1, 'Warp and display options')
    message('sound_off')
    message('music_off')
    expect('printf', addr('network_mode'))
    expect('setpackettimeout', 0x3fffffff, 0x3fffffff)
    parse('/ns', '/NM', '/i1', '/f4')
    require(read('no_sound') == 2 and read('no_music') == 1 and read('networkmode', 'B') == 1
            and read('movesperpacket', 'B') == 4, 'Command audio and transport')
    for i, kind in enumerate(('mode_spawn', 'mode_coop', 'mode_no_spawn')):
        message(kind)
        parse('/C' + str(i + 1))
        require(read('m_coop') == i, 'Cooperative mode')
    for command, result in (('/t1', (0, 1, 0)), ('/T2', (1, 0, 0)),
                            ('/T3', (0, 0, 1)), ('/t', (1, 1, 1))):
        message('respawn_on')
        parse(command)
        require(get(addr('m_respawn_items'), '3i') == result, 'Respawn choices')
    for option, value in enumerate((12, 3, 9), 2):
        expect('atol', 0x500000 + option * 256 + 2, result=value)
    parse('/L12', '/v3', '/S9')
    require(read('level_number') == 0 and read('volume_number') == 2 and read('player_skill') == 4
            and read('m_respawn_monsters') == 1, 'Game selection')
    for option, name, order in (
            ('/U', 'order_default', (3, 4, 5, 7, 8, 6, 0, 2, 9, 1)),
            ('/u783', 'order_preferred', (7, 8, 3, 2, 2, 2, 2, 2, 2, 1))):
        message(name)
        parse(option)
        require(get(addr('wchoice'), '10i') == order, 'Weapon order')
    expect('strcpy', addr('confilename'), 0x500202)
    expect('SafeFileExists', 0x500202, result=1)
    expect('printf', addr('con_use'))
    expect('strchr', 0x500302, 46)
    expect('strcat', 0x500302, addr('group_extension'))
    expect('initgroupfile', 0x500302, result=6)
    expect('printf', addr('group_use'))
    expect('strchr', 0x500402, 46, result=0x500406)
    expect('printf', addr('play_demo'))
    expect('strcpy', addr('firstdemofile'), 0x500402)
    parse('/xtrial', '/gtiles', '/Ddemo.dmo')
    require(read('groupfile') == 6, 'Group handle')

    text = 0x500100
    screen = 0xb8000 + 2 * (80 * 4 + 13)
    put(text, '4s', b'EPB')
    put(screen - 2, '5H', *([0x1111] * 5))
    call('printstr', 13, 4, text, 0x9f)
    require(get(screen - 2, '5H') == (0x1111, 0x9f45, 0x9f50, 0x9f42, 0x1111),
            'Text screen characters and attributes')

    put(addr('xdim'), 'i', 640)
    put(addr('ydim'), 'i', 480)
    put(addr('myconnectindex'), 'h', 1)
    palette = addr('ps') + 1014 + 997
    for count in (1, 2):
        put(addr('multimode'), 'i', count)
        put(addr('ready2send'), 'B', 1)
        expect('KB_FlushKeyboardQueue')
        expect('setview', 0, 0, 639, 479)
        expect('clearview', 0)
        expect('palto', 0, 0, 0, 63)
        expect('flushperms')
        expect('nextpage')
        expect('MUSIC_StopSong')
        if count > 1:
            expect('nextpage')
        expect('waitforeverybody')
        expect('flushperms')
        expect('clearview', 0)
        expect('nextpage')
        expect('sound', 213)
        expect('palto', 0, 0, 0, 0)
        expect('clearview', 0)
        call('Logo')
        require(not read('ready2send', 'B') and get(palette, 'I') == (addr('palette'),),
                'Opening screen')

    expect('setview', 0, 0, 639, 479)
    for tile in range(3270, 3274):
        for i in range(0, 63, 7):
            expect('palto', 0, 0, 0, i)
        expect('KB_FlushKeyboardQueue')
        expect('rotatesprite', 0, 0, 65536, 0, tile, 0, 0, 90, 0, 0, 639, 479)
        expect('nextpage')
        for i in range(63, 0, -7):
            expect('palto', 0, 0, 0, i)
        expect('KB_KeyWaiting')
        expect('getpackets')
        expect('KB_KeyWaiting', result=1)
    put(palette, 'I', 0)
    call('doorders')
    require(not read('totalclock') and get(palette, 'I') == (addr('palette'),), 'Order pages')

    expect('kopen4load', addr('timbre_file'), 0, result=22)
    expect('kfilelength', 22, result=8000)
    expect('kread', 22, stack - 8012, 8000)
    expect('MUSIC_RegisterTimbreBank', stack - 8012)
    expect('kclose', 22)
    call('loadtmb')
    put(addr('ControllerType'), 'i', 0x302)
    for count in (1, 2):
        put(addr('numplayers'), 'h', count)
        put(addr('loadfromgrouponly'), 'B', count - 1)
        put(addr('networkmode'), 'B', 255 if count == 1 else 0)
        put(addr('SoundToggle'), 'i', 1)
        put(addr('music_enabled'), 'i', 1)
        for kind in ('tilesizx', 'tilesizy'):
            put(addr(kind) + 560 * 2, 'h', 1)
        message('startup_header')
        expect('KB_Startup')
        expect('loadefs', addr('confilename'), addr('hittype'))
        if count == 2:
            expect('printf', addr('writing_defaults'))
            expect('loadefs', addr('confilename'), addr('hittype'))
        expect('CONFIG_GetSetupFilename')
        expect('CONFIG_ReadSetup')
        expect('CONTROL_Startup', 2, sym['GetTime_'], 120)
        expect('initengine')
        expect('inittimer')
        message('abort_help')
        message('loading_art')
        expect('loadpics', addr('art_path'))
        message('progress_line')
        message('loading_palette')
        expect('genspriteremaps')
        expect('read_menu_palettes')
        message('progress_line')
        expect('readsavenames')
        expect('__STOSB', addr('playerreadyflag'), 0, 0, 16)
        expect('initmultiplayers', 0, 0, 0)
        if count > 1:
            message('network_ready')
        expect('SetupGameButtons')
        message('start_music')
        expect('MusicStartup')
        message('start_sound')
        expect('SoundStartup')
        message('opening_data')
        expect('read_game_data', 0, result=-1 if count == 1 else 1)
        if count == 1:
            message('data_error')
            expect('trigger_handler', addr('trigger_message'))
        else:
            message('data_ready')
        expect('kopen4load', addr('timbre_file'), 0, result=-1)
        message('load_profiles')
        expect('getnames')
        expect('resetplayerstats', 1)
        call('Startup')
        require(read('labelcode') == addr('sector') and read('label') == addr('sprite')
                and read('mymembuf') == addr('hittype'), 'Compiler scratch pointers')
        require(read('const_visibility') == 512 and read('max_player_health') == 1
                and read('max_armour_amount') == 1 and read('running_speed') == 40000
                and read('spriteqamount', 'h') == 64, 'Startup defaults')
        require(not read('music_enabled') and not read('SoundToggle')
                and read('networkmode', 'B') == 2 - count, 'Startup toggles')
        for kind in ('tilesizx', 'tilesizy'):
            require(get(addr(kind) + 560 * 2, 'h') == (0,), 'Mirror dimensions')
        if count > 1:
            expect('wrap_strlen', text, result=3)
            expect('genericmultifunction', -1, text, 4, 5)
        call('sendscore', text)
    for name in shutdown:
        expect(name)
    call('Shutdown')
    return len(calls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path, help='directory containing Unicorn')
    parser.add_argument('--build', type=Path, default=Path('work/restoration-build'))
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies))
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
    for target, info in versions.items():
        names = {'keys', 'startup', 'gloopu' if target == 'update' else 'gameloop'}
        rows = [r for r in registrations() if target in r['targets'] and r['name'] in names]
        require(len(rows) == len(names) and {r['name'] for r in rows} == names,
                'Missing or ambiguous startup units')
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'command, startup and order screen calls passed')


if __name__ == '__main__':
    main()
