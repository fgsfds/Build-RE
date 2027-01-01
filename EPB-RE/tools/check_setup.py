"""Run EPB configuration and RTS code with synthetic files, bindings and devices."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def archive(game):
    stubs = {'SafeOpenRead': 2, 'printf': 1, 'SafeRead': 3, 'strncmp': 3, 'IntelLong': 1,
             'stackavail': 0, 'lseek': 3, 'SafeRealloc': 2, 'strncpy': 3, 'SafeMalloc': 1,
             'SafeFileExists': 1, 'memset': 3, 'allocache': 3}
    sym, put, get, expect, call, stack, calls = game('rts', stubs, cdecl=('printf',))
    filename, directory, cache, sample = 0x4a0000, 0x4b0000, 0x4c0000, 0x4d0000
    expect('SafeMalloc', 5, result=directory)
    expect('printf', sym['_rts_start'])
    expect('SafeFileExists', filename)
    call('RTS_Init', filename)
    require(call('RTS_NumSounds', full=True) == 0xffffffff, 'Absent RTS file')

    # RTS_Init saves four registers before calling RTS_AddFile, which
    # pushes six and reserves sixteen bytes above its dynamic allocation.
    header = stack - 4 * (4 + 1 + 6) - 16
    table = header - 32
    expect('SafeMalloc', 5, result=directory)
    expect('printf', sym['_rts_start'])
    expect('SafeFileExists', filename, result=1)
    expect('SafeOpenRead', filename, 0, result=8)
    expect('printf', sym['_adding_rts'])
    expect('SafeRead', 8, header, 12,
           effect=lambda *_: put(header, '4sII', b'IWAD', 2, 128))
    expect('strncmp', header, sym['_iwad_id'], 4)
    expect('IntelLong', 2, result=2)
    expect('IntelLong', 128, result=128)
    expect('stackavail', result=4096)
    expect('lseek', 8, 128, 0)
    expect('SafeRead', 8, table, 32,
           effect=lambda *_: put(table, 'II8sII8s', 12, 0, b'INDEX', 64, 5, b'SAMPLE01'))
    expect('SafeRealloc', sym['_lump_directory'], 40)
    for i, (pos, length) in enumerate(((12, 0), (64, 5))):
        expect('IntelLong', pos, result=pos)
        expect('IntelLong', length, result=length)
        expect('strncpy', directory + i * 20, table + i * 16 + 8, 8,
               effect=lambda d, s, n: put(d, '8s', *get(s, '8s')))
    expect('SafeMalloc', 8, result=cache)
    put(cache, 'II', 1, 2)
    expect('memset', cache, 0, 8, effect=lambda *_: put(cache, 'II', 0, 0))
    call('RTS_Init', filename)
    require(get(directory + 20, '8sIII') == (b'SAMPLE01', 8, 64, 5)
            and get(sym['_rts_started'], 'I') == (1,), 'Loaded RTS directory')
    require(call('RTS_NumSounds') == 1 and call('RTS_SoundLength', 0) == 5
            and call('RTS_GetSoundName', 0, full=True) == directory + 20, 'RTS public slots')
    lock = sym['_lumplockbyte'] + 1
    expect('allocache', cache + 4, 5, lock, effect=lambda d, *_: put(d, 'I', sample))
    expect('lseek', 8, 64, 0)
    expect('SafeRead', 8, sample, 5, effect=lambda *_: put(sample, '5s', b'probe'))
    require(call('RTS_GetSound', 0, full=True) == sample and get(sample, '5s') == (b'probe',)
            and get(lock, 'B') == (200,), 'RTS cache miss')
    for before, after in ((199, 200), (200, 201), (255, 0)):
        put(lock, 'B', before)
        require(call('RTS_GetSound', 0, full=True) == sample and get(lock, 'B') == (after,),
                'RTS cache lock')
    return len(calls)


def defaults(game):
    sym, put, get, _, call, _, calls = game('cfgdef', {})
    expected = {
        'SoundToggle': 1, 'music_enabled': 1, 'VoiceToggle': 1, 'AmbienceToggle': 1,
        'fx_volume': 192, 'music_volume': 128, 'reverse_stereo': 0, 'screen_size': 8,
        'screen_tilting': 1, 'shadows': 1, 'detail': 1, 'lockout': 0, 'crosshair': 0,
        'm_marker': 1, 'm_ffire': 1,
    }
    for key in expected:
        put(sym['_' + key], 'I', 0xabababab)
    put(sym['_setup_password'], '8s', b'password')
    # Only the four-byte aiming field in the first of two players changes.
    players = bytearray(b'X' * (2 * 1014))
    put(sym['_ps'], '2028s', bytes(players))
    players[640:644] = bytes(4)
    for _ in range(2):
        call('CONFIG_SetDefaults')
        for key, value in expected.items():
            require(get(sym['_' + key], 'I') == (value,), 'Default ' + key)
        require(get(sym['_setup_password'], '8s') == (b'\0assword',), 'Clear password head')
        require(get(sym['_ps'], '2028s') == (bytes(players),), 'Player zero aiming reset')
    return len(calls)


def chooser(game):
    stubs = {'strcpy': 2, 'wrap_strlen': 1, 'stricmp': 2, 'printf': 1, 'CheckParm': 1,
             'SafeMalloc': 1, 'SafeFree': 1, '_dos_findfirst': 3, '_dos_findnext': 1,
             'KB_FlushKeyboardQueue': 0, 'KB_ClearKeysDown': 0, 'KB_KeyWaiting': 0,
             'KB_Getch': 0, 'flush_buffer': 1, 'clock': 0}
    sym, put, get, expect, call, stack, calls = game('cfgname', stubs, cdecl=('printf',))
    path, default = sym['_setup_file'], sym['_default_setup']
    found = stack - 20 - 0x17c
    names = (0x4a0000, 0x4a0100)
    put(sym['__argv'], 'I', 0x4b0000)
    put(0x4b0008, 'I', 0x4c0000)

    def copy(dest, src):
        expect('strcpy', dest, src, effect=lambda d, s: put(d, '11s', *get(s, '11s')))

    def find(count, override=0):
        expect('strcpy', path, default, effect=lambda *_: put(path, '11s', b'PaintB.CFG'))
        expect('wrap_strlen', path, result=10)
        expect('strcpy', found + 0x171, path + 6,
               effect=lambda d, s: put(d, '5s', *get(s, '5s')))
        expect('_dos_findfirst', found + 0x170, 0, found, result=int(not count),
               effect=lambda p, *_: require(get(p, '6s') == (b'*.CFG\0',), 'CFG pattern'))
        for i in range(count):
            expect('SafeMalloc', 128, result=names[i])
            expect('strcpy', names[i], found + 30,
                   effect=lambda d, s: put(d, '11s', b'PaintB.CFG' if d == names[0] else b'Other.CFG'))
            expect('_dos_findnext', found, result=int(i + 1 == count))
        expect('CheckParm', sym['_parm_setup'], result=override)

    def finish(count, expected):
        expect('printf', sym['_using_setup'])
        expect('clock', result=1000)
        expect('clock', result=1074)
        expect('clock', result=1075)
        for p in names[:count]:
            expect('SafeFree', p)
        call('CONFIG_GetSetupFilename')
        require(get(path, '11s')[0].rstrip(b'\0') == expected, 'Selected setup')

    find(0)
    finish(0, b'PaintB.CFG')
    find(1)
    copy(path, names[0])
    finish(1, b'PaintB.CFG')
    find(2, 1)
    put(0x4c0000, '11s', b'Forced.CFG')
    copy(path, 0x4c0000)
    finish(0, b'Forced.CFG')
    find(2)
    for label in ('title', 'underline', 'choice', 'letter'):
        expect('printf', sym['_setup_' + label])
    for i, name in enumerate(names):
        expect('stricmp', name, default, result=i)
        expect('printf', sym['_setup_row' if i else '_setup_default_row'])
    expect('printf', sym['_setup_break'])
    expect('printf', sym['_setup_prompt'])
    expect('KB_FlushKeyboardQueue')
    expect('KB_ClearKeysDown')
    for tick in (0, 0, 1, 2):
        expect('clock', result=tick)
    expect('printf', sym['_setup_seconds'])
    expect('flush_buffer', sym['_console_out'])
    expect('clock', result=3)
    expect('KB_KeyWaiting', result=1)
    expect('KB_Getch', result=ord('b'))
    copy(path, names[1])
    expect('printf', sym['_setup_end'])
    finish(2, b'Other.CFG')

    functions = tuple(0x4d0000 + i * 32 for i in range(52))
    put(sym['_function_names'], '52I', *functions)
    for index in (0, 51, 52):
        expected = functions[index] if index < 52 else 0
        require(call('CONFIG_FunctionNumToName', index, full=True) == expected, 'Name lookup')
        for i, address in enumerate(functions[:index + 1]):
            expect('stricmp', path, address, result=int(index != i))
        require(call('CONFIG_FunctionNameToNum', path, full=True)
                == (index if expected else 0xffffffff), 'Action lookup')
    kinds = ('turning', 'strafing', 'moving', 'look')
    for index, expected in enumerate((0, 1, 5, 2, 0xffffffff)):
        for i, name in enumerate(kinds[:index + 1]):
            expect('stricmp', path, sym['_analog_' + name], result=int(index != i))
        require(call('CONFIG_AnalogNameToNum', path, full=True) == expected, 'Axis lookup')
    return len(calls)


def devices(game):
    stubs = {'SCRIPT_NumberEntries': 2, 'SCRIPT_Entry': 3, 'SCRIPT_GetDoubleString': 5,
             'CONFIG_FunctionNameToNum': 1, 'KB_StringToScanCode': 1, 'CONTROL_MapKey': 3,
             'memset': 3, 'sprintf': 3, 'SCRIPT_GetString': 4, 'SCRIPT_GetNumber': 4,
             'CONTROL_MapButton': 3, 'CONTROL_MapDigitalAxis': 3, 'CONTROL_MapAnalogAxis': 2,
             'CONFIG_AnalogNameToNum': 1, 'CONTROL_SetAnalogAxisScale': 2,
             'CONTROL_SetMouseSensitivity': 1}
    sym, put, get, expect, call, stack, calls = game('cfginput', stubs, cdecl=('sprintf',))
    handle = 42
    put(sym['_setup_handle'], 'i', handle)
    primary = stack - 24 - 164 + 80
    alternate = primary - 80
    section = sym['_key_definitions']
    expect('SCRIPT_NumberEntries', handle, section, result=2)
    for i in range(2):
        key = 0x4a0000 + i * 32
        expect('SCRIPT_Entry', handle, section, i, result=key)
        expect('CONFIG_FunctionNameToNum', key, result=12 if i else -1)
    for dest in (primary, alternate):
        expect('memset', dest, 0, 80, effect=lambda d, *_: put(d, '80s', b''))
    expect('SCRIPT_Entry', handle, section, 1, result=key)
    expect('SCRIPT_GetDoubleString', handle, section, key, primary, alternate,
           effect=lambda *_: put(primary, '2s', b'A'))
    expect('KB_StringToScanCode', primary, result=223)
    expect('CONTROL_MapKey', 12, 223, 0)
    call('CONFIG_ReadKeys')

    section = sym['_controls_setup']
    for device, buttons, axes in (('Mouse', 3, 2), ('GamePad', 8, 2), ('Joystick', 8, 4)):
        prefix = '_mouse' if device == 'Mouse' else '_joystick'
        digital = '_gamepad' if device == 'GamePad' else prefix
        frame = stack - 20 - (164 if device == 'GamePad' else 168)
        key, value = (frame + 80, frame) if device == 'Joystick' else (frame, frame + 80)
        function = frame + 160

        def binding(i, pattern, result, analog=False):
            expect('sprintf', key, sym[pattern], i)
            expect('memset', value, 0, 80)
            expect('SCRIPT_GetString', handle, section, key, value)
            expect('CONFIG_AnalogNameToNum' if analog else 'CONFIG_FunctionNameToNum',
                   value, result=result)

        for i in range(buttons):
            for twice, suffix in enumerate(('_button', '_clicked')):
                action = 10 + 2 * i + twice
                binding(i, prefix + suffix, action if i else -1)
                if i:
                    expect('CONTROL_MapButton', action, i, twice)
        # The first scale is absent. Its native read preserves the old
        # machine word. Consecutive absent settings keep the last scale.
        scale = frame + 164
        if device != 'GamePad':
            put(scale, 'i', -123456)
        for i in range(axes):
            if device != 'GamePad':
                binding(i, prefix + '_analog', 5, analog=True)
                expect('CONTROL_MapAnalogAxis', i, 5)
            for side, suffix in enumerate(('_negative', '_positive')):
                action = 22 + 2 * i + side
                binding(i, digital + suffix, action)
                expect('CONTROL_MapDigitalAxis', i, action, side)
            if device != 'GamePad':
                expect('sprintf', key, sym[prefix + '_scale'], i)
                effect = (lambda *args: put(args[3], 'i', 65536)) if i == 1 else None
                expect('SCRIPT_GetNumber', handle, section, key, scale, effect=effect)
                expect('CONTROL_SetAnalogAxisScale', i, 65536 if i else -123456)
        if device == 'Mouse':
            expect('SCRIPT_GetNumber', handle, section, sym['_key_mouse_sensitivity'], function)
            expect('CONTROL_SetMouseSensitivity', action)
        else:
            effect = (lambda *args: put(args[3], 'i', 258)) if device == 'Joystick' else None
            expect('SCRIPT_GetNumber', handle, section, sym['_key_joystick_port'], function,
                   effect=effect)
            if device == 'Joystick':
                expect('SCRIPT_GetNumber', handle, section, sym['_key_enable_rudder'],
                       sym['_enable_rudder'])
        call('CONFIG_Setup' + device, handle)
        if device != 'Mouse':
            require(get(sym['_joystick_port'], 'B') == (2 if device == 'Joystick' else action,),
                    'Joystick port')
    return len(calls)


def settings(game):
    stubs = {'fopen': 2, 'dfread': 4, 'fclose': 1, 'SafeFileExists': 1,
             'CONFIG_SetDefaults': 0, 'SCRIPT_Load': 1, 'SCRIPT_GetString': 4,
             'CheckParm': 1, 'strcpy': 2, 'strchr': 2, 'strcat': 2, 'printf': 2,
             'SCRIPT_GetNumber': 4, 'sprintf': 3, 'CONTROL_ClearAssignments': 0,
             'CONFIG_ReadKeys': 0, 'CONFIG_SetupMouse': 1, 'CONFIG_SetupJoystick': 1,
             'CONFIG_SetupGamePad': 1, 'SCRIPT_PutNumber': 6, 'SCRIPT_PutString': 4,
             'CONTROL_GetMouseSensitivity': 0, 'SCRIPT_Save': 2, 'SCRIPT_Free': 1}
    sym, put, get, expect, call, stack, calls = game('cfgfile', stubs, cdecl=('printf', 'sprintf'))

    def addr(name):
        return sym['_' + name]

    def slot(n):
        return lambda p, mode: require(get(p + 4, 'B') == (48 + n,), 'Save digit')

    version = stack - 28
    for i in range(4):
        file = 0 if i in (0, 2) else 18
        expect('fopen', addr('save_pattern'), addr('save_read_mode'), result=file, effect=slot(i))
        if file:
            expect('dfread', version, 4, 1, file,
                   effect=lambda *_, v=i: put(version, 'I', 117 if v == 1 else 116))
            if i == 1:
                expect('dfread', version, 4, 1, file)
                expect('dfread', addr('savegame') + 22, 19, 1, file)
                expect('fclose', file)
    call('readsavenames')
    for i in range(10):
        expect('fopen', addr('save_pattern'), addr('save_read_mode'), effect=slot(i))
    call('readsavenames')

    call('CONFIG_WriteSetup')
    put(addr('macro_template'), '15s', b'CommbatMacro# ')
    put(sym['__argv'], 'I', 0x4a0000)
    put(0x4a0008, '3I', 0x4b0000, 0, 0x4c0000)
    handle = 27
    frame = stack - 44
    choices = addr('wchoice')
    initial = 3, 4, 5, 7, 8, 6, 0, 2, 9, 1
    choices2 = tuple(reversed(initial))
    put(addr('myconnectindex'), 'h', 1)
    put(choices + 17 * 4, '10i', *choices2)
    aim = addr('ps') + 640
    put(aim + 1014, 'i', -41)
    field = {
        'tilt': 'screen_tilting', 'messages': 'fta_on', 'screen_gamma': 'brightness',
        'out': 'lockout', 'run_mode': 'auto_run', 'crosshairs': 'crosshair',
        'fxdevice': 'FXDevice', 'sound_toggle': 'SoundToggle', 'music_toggle': 'music_enabled',
        'voice_toggle': 'VoiceToggle', 'ambience_toggle': 'AmbienceToggle',
        'num_voices': 'NumVoices', 'controller_type': 'ControllerType',
        'mouse_aiming_flipped': 'mouseflip', 'mouse_aiming': 'MouseAiming',
        'aiming_flag': 'myaimmode',
    }

    def numeric(group, keys, controller):
        for key in keys.split():
            dest = aim if key == 'game_mouse_aiming' else addr(field.get(key, key))
            value = controller if key == 'controller_type' else len(key) * 100 + 7
            expect('SCRIPT_GetNumber', handle, addr(group + '_setup'), addr('key_' + key),
                   dest, effect=lambda *args, v=value: put(args[3], 'i', v))

    def write(group, keys):
        for key in keys.split():
            dest = aim + 1014 if key == 'game_mouse_aiming' else addr(field.get(key, key))
            expect('SCRIPT_PutNumber', handle, addr(group + '_setup'), addr('key_' + key),
                   get(dest, 'i')[0], 0, 0)

    def macro(n):
        def verify(handle, group, key, dest):
            require(get(key, '15s') == (b'CommbatMacro#%d\0' % n,), 'Macro key')
        return verify

    for kind, names in ((1, ('Mouse',)), (2, ('Joystick',)), (3, ('Mouse', 'Joystick')),
                        (4, ('GamePad',)), (5, ('Joystick',)), (6, ('Joystick',)),
                        (0, ('Mouse', 'Joystick')), (99, ('Mouse', 'Joystick'))):
        expect('SafeFileExists', addr('setup_file'), result=1)
        expect('CONFIG_SetDefaults')
        expect('SCRIPT_Load', addr('setup_file'), result=handle)
        for i in range(10):
            expect('SCRIPT_GetString', handle, addr('comm_setup'), frame, addr('ridecule') + i * 40,
                   effect=macro(i))
        expect('SCRIPT_GetString', handle, addr('comm_setup'), addr('key_player_name'),
               addr('local_name'))
        expect('CheckParm', addr('parm_name'), result=1 if kind == 2 else 0)
        if kind == 2:
            expect('strcpy', addr('local_name'), 0x4b0000)
        expect('CheckParm', addr('parm_map'), result=3 if kind in (2, 3) else 0)
        if kind in (2, 3):
            board = addr('boardfilename')
            expect('strcpy', board, 0x4c0000)
            expect('strchr', board, 46, result=0 if kind == 2 else board + 3)
            if kind == 2:
                expect('strcat', board, addr('map_extension'))
            expect('printf', addr('using_level'), board)
        expect('SCRIPT_GetString', handle, addr('comm_setup'), addr('key_rts_name'),
               addr('rts_name'))
        numeric('screen', 'shadows', kind)
        expect('SCRIPT_GetString', handle, addr('screen_setup'), addr('key_password'),
               addr('setup_password'))
        numeric('screen', 'detail tilt messages screen_width screen_height screen_mode '
                          'screen_gamma screen_size out', kind)
        numeric('misc', 'executions run_mode crosshairs', kind)
        if kind == 1:
            for i in range(10):
                expect('sprintf', addr('buf'), addr('weapon_choice'), i)
                expect('SCRIPT_GetNumber', handle, addr('misc_setup'), addr('buf'), choices + i * 4)
        numeric('sound', 'fxdevice music_device fx_volume music_volume sound_toggle music_toggle '
                         'voice_toggle ambience_toggle num_voices num_channels num_bits mix_rate '
                         'midi_port', kind)
        for key in ('blaster_address', 'blaster_type', 'blaster_interrupt', 'blaster_dma8',
                    'blaster_dma16', 'blaster_emu', 'reverse_stereo'):
            effect = (lambda *args: put(args[3], 'i', 7)) if key == 'blaster_interrupt' else None
            expect('SCRIPT_GetNumber', handle, addr('sound_setup'), addr('key_' + key),
                   frame + 16, effect=effect)
        numeric('controls', 'controller_type mouse_aiming_flipped mouse_aiming '
                            'game_mouse_aiming aiming_flag', kind)
        expect('CONTROL_ClearAssignments')
        expect('CONFIG_ReadKeys')
        for name in names:
            expect('CONFIG_Setup' + name, handle)
        call('CONFIG_ReadSetup')
        carry = 10 if kind == 1 else 3 if kind in (2, 3) else 0
        require(get(addr('setup_loaded'), 'i') == (1,) and get(choices, '10i') == initial
                and get(addr('executions'), 'i') == (1008,) and get(aim, 'i') == (1707,)
                and get(addr('blaster_address'), 'i') == (carry,)
                and get(addr('blaster_type'), 'i') == (carry,)
                and get(addr('reverse_stereo'), 'i') == (7,), 'Configuration read')
        write('screen', 'shadows')
        expect('SCRIPT_PutString', handle, addr('screen_setup'), addr('key_password'),
               addr('setup_password'))
        write('screen', 'detail tilt messages out')
        write('sound', 'fx_volume music_volume sound_toggle voice_toggle ambience_toggle '
                       'music_toggle reverse_stereo')
        write('screen', 'screen_size screen_gamma')
        write('misc', 'executions run_mode crosshairs')
        write('controls', 'mouse_aiming_flipped mouse_aiming game_mouse_aiming aiming_flag')
        for i, choice in enumerate(choices2):
            expect('sprintf', addr('buf'), addr('weapon_choice'), i)
            expect('SCRIPT_PutNumber', handle, addr('misc_setup'), addr('buf'), choice, 0, 0)
        if kind == 1:
            expect('CONTROL_GetMouseSensitivity', result=1234)
            expect('SCRIPT_PutNumber', handle, addr('controls_setup'), addr('key_mouse_sensitivity'),
                   1234, 0, 0)
        expect('SCRIPT_Save', handle, addr('setup_file'))
        expect('SCRIPT_Free', handle)
        call('CONFIG_WriteSetup')
    return len(calls)


def check(target, objects, sections, rows, build):
    def game(unit, stubs, **kwargs):
        selected = [r for r in rows if r['name'] == unit and target in r['targets']]
        require(len(selected) == 1, 'Missing or ambiguous ' + unit)
        return scripted_game(target, objects, sections, selected, build, stubs, **kwargs)

    return archive(game) + chooser(game) + defaults(game) + devices(game) + settings(game)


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
        rows = registrations()
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'setup and RTS calls passed')


if __name__ == '__main__':
    main()
