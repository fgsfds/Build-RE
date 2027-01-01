"""Exercise both EPB setup objects with synthetic audio, network and file services."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def audio(target, objects, sections, rows, build):
    shutdown = ('uninittimer', 'uninitengine', 'CONTROL_Shutdown', 'CONFIG_WriteSetup',
                'KB_Shutdown', 'uninitgroupfile')
    stubs = dict.fromkeys(shutdown, 0)
    stubs.update({
        'FX_Init': 5, 'FX_SetupSoundBlaster': 14, 'FX_SetVolume': 1,
        'FX_GetReverseStereo': 0, 'FX_SetReverseStereo': 1, 'FX_SetCallBack': 1,
        'FX_Shutdown': 0, 'MUSIC_Init': 2, 'MUSIC_SetVolume': 1, 'trigger_handler': 1,
        'unlink': 1, 'puts': 1, 'exit_program': 1,
    })
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, [rows['sndstart'], rows['sndpan']], build, stubs, flat_segments=True)
    require(sym['dos_release_sound_'] == sym['release_sound_'], 'Mixer callback entry')
    put(sym['_FXDevice'], 'i', 13)
    put(sym['_music_device'], 'i', 13)
    call('SoundStartup')
    call('SoundShutdown')
    call('MusicStartup')
    put(sym['_music_device'], 'i', 4)
    put(sym['_midi_port'], 'i', 0x330)
    put(sym['_music_volume'], 'i', 77)
    put(sym['_fx_volume'], 'i', 183)
    put(sym['_reverse_stereo'], 'i', 1)
    put(sym['_num_channels'], 'i', 2)
    put(sym['_num_bits'], 'i', 16)
    put(sym['_mix_rate'], 'i', 22050)
    card = (0x220, 6, 5, 1, 3, 0, 0x620)
    put(sym['_fx_blaster'], '7I', *card)

    def blaster(music=False):
        # The first argument occupies seven stack words by value. The
        # next three are pointers. The four registers are not inputs.
        base = stack - 24
        words = card[:5] + (0x330,) + card[6:] if music else card
        bits, channels = (12, 4) if music else (4, 12)
        expect('FX_SetupSoundBlaster', None, None, None, None, *words,
               base - 8, base - bits, base - channels, result=-1 if music else 0)

    for device, voices, slow in ((0, 8, False), (6, 8, True), (1, 2, True)):
        put(sym['_FXDevice'], 'i', device)
        put(sym['_NumVoices'], 'i', voices)
        put(sym['_mute_network_music'], 'B', slow)
        put(sym['_numplayers'], 'h', 2)
        if slow:
            call('MusicStartup')
        if device in (0, 6):
            blaster()
        if slow:
            expect('FX_Init', device, min(voices, 4), 1, 8, 8000)
        else:
            expect('FX_Init', device, voices, 2, 16, 22050)
        expect('FX_SetVolume', 183)
        expect('FX_GetReverseStereo', result=slow)
        expect('FX_SetReverseStereo', int(not slow))
        expect('FX_SetCallBack', sym['release_sound_'])
        call('SoundStartup')
        expect('FX_Shutdown')
        call('SoundShutdown')

    # Run the actual entry with the unsigned EAX values supplied by
    # AudioLib. The callback interprets the ten high values as RTS slots.
    for slot in range(450):
        lock = sym['_sample_state'] + slot * 13 + 4
        put(lock, 'B', 202)
        call('dos_release_sound', slot)
        require(get(lock, 'B') == (201,), f'Sample {slot}')
    for slot in range(1, 11):
        lock = sym['_lumplockbyte'] + slot
        put(lock, 'B', 201)
        call('dos_release_sound', (1 << 32) - slot)
        require(get(lock, 'B') == (200,), f'RTS lock {slot}')

    put(sym['_FXDevice'], 'i', 0)
    put(sym['_numplayers'], 'h', 1)
    blaster(music=True)
    expect('MUSIC_Init', 4, 0x330)
    expect('MUSIC_SetVolume', 77)
    call('MusicStartup')
    require(get(sym['_fx_blaster'] + 20, 'I') == (0x330,), 'MIDI port propagation')
    put(sym['_FXDevice'], 'i', 1)

    def fail(message):
        expect('FX_Shutdown')
        for name in shutdown:
            expect(name)
        expect('unlink', sym['_temporary_file'])
        expect('puts', sym[message])
        expect('exit_program', -1)

    expect('FX_Shutdown', result=-1)
    expect('puts', sym['_audio_error'])
    expect('trigger_handler', sym['_stop_error'])
    call('SoundShutdown')
    expect('MUSIC_Init', 4, 0x330, result=1)
    fail('_music_error')
    call('MusicStartup')
    put(sym['_reverse_stereo'], 'i', 0)
    expect('FX_Init', 1, 2, 2, 16, 22050)
    expect('FX_SetVolume', 183)
    expect('FX_SetCallBack', sym['release_sound_'], result=-1)
    fail('_audio_error')
    call('SoundStartup')
    return len(calls)


def info_calls(target, objects, sections, rows, build):
    stubs = {'toupper': 1, 'sendpacket': 3, 'waitforeverybody': 0, 'getpackets': 0,
             'trigger_handler': 1, 'fopen': 2, 'fprintf': 9, 'fclose': 1,
             'int386': 3, 'int386x': 4, 'open': 3, 'filelength': 1, 'close': 1,
             'fscanf': 3, 'strcat': 2}
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, [rows['gameinfo']], build, stubs,
        cdecl=('fprintf', 'open', 'fscanf'), flat_segments=True)
    buf = sym['_buf']
    put(sym['_numplayers'], 'h', 1)
    put(sym['_media_missing'], 'B', 1)
    expect('trigger_handler', sym['_media_message'])
    call('getnames')
    put(sym['_local_name'], '4s', b'Abc')
    put(sym['_numplayers'], 'h', 3)
    put(sym['_myconnectindex'], 'h', 1)
    put(sym['_connecthead'], 'h', 0)
    put(sym['_connectpoint2'], '3h', 1, 2, -1)
    put(sym['_ps'] + 640, 'I', 0x1234)
    order = (3, 4, 8, 9, 0, 2, 5, 6, 7, 1)
    put(sym['_wchoice'], '10i', *order)
    for c in b'Abc':
        for _ in range(2):
            expect('toupper', c, result=ord(chr(c).upper()))

    def packet(data):
        def verify(player, address, size):
            require(get(address, f'{size}s') == (data,), f'Packet for player {player}')
        for player in (0, 2):
            expect('sendpacket', player, buf, len(data), effect=verify)

    packet(bytes((6, 117)) + b'ABC\0')
    expect('waitforeverybody')
    packet(bytes((9, *order)))
    packet(bytes((10, 0x34)))
    expect('getpackets')
    call('getnames')
    require(get(sym['_player_names'] + 32, '4s') == (b'ABC\0',)
            and get(sym['_wchoice'] + 68, '10i') == order
            and get(sym['_ps'] + 1014 + 640, 'I') == (0x1234,), 'Local player state')

    expect('fopen', sym['_debug_file'], sym['_debug_mode'], result=0x4a0000)
    expect('fprintf', 0x4a0000, sym['_debug_format'], 1, -2, 3, -4, 5, 6, -7)
    expect('fclose', 0x4a0000)
    call('writestring', 1, -2, 3, 0xfffc, 5, 6, -7)
    expect('fopen', sym['_media_ini'], sym['_media_read'])
    call('copyprotect')
    require(get(sym['_media_missing'], 'B') == (1,), 'Missing drive configuration')

    def interrupt(function, ax, bx):
        def reply(number, source, dest, *extra):
            require(get(source, 'H') == (function,), 'MSCDEX function')
            if function != 0x1500:
                require(get(source + 8, 'H') == (3,), 'Drive number')
            if extra:
                require(get(source + 4, 'H') == (buf & 0xffff,)
                        and get(extra[0], 'H') == (0x10,), 'Segment and offset')
            else:
                require(get(source + 4, 'H') == (0,), 'Drive query')
            put(dest, 'I', ax)
            put(dest + 4, 'I', bx)
        return reply

    def drive(path, result):
        expect('toupper', ord('d'), result=ord('D'))
        expect('int386', 0x2f, None, None, effect=interrupt(0x1500, 0, int(result != 'absent')))
        if result == 'absent':
            return
        expect('int386', 0x2f, None, None,
               effect=interrupt(0x150b, 1, 0 if result == 'drive' else 0xadad))
        if result == 'drive':
            return
        status = {'empty': 0, 'error': 30}.get(result, 1)
        expect('int386x', 0x2f, None, None, None, effect=interrupt(0x1502, status, 0))
        if status != 1:
            return
        expect('open', path, 0, 0x100, result=-1 if result == 'open' else 8)
        if result != 'open':
            expect('filelength', 8, result=0x1c9c0004 if result == 'valid' else 19)
            expect('close', 8)

    filename = 0x4b0000
    put(filename, '2s', b'd')
    for result in ('absent', 'drive', 'empty', 'error', 'open', 'size', 'valid'):
        drive(filename, result)
        require((call('testcd', filename) & 255) == int(result != 'valid'), 'Media ' + result)
    path = stack - 260
    expect('fopen', sym['_media_ini'], sym['_media_read'], result=filename)
    expect('fscanf', filename, sym['_media_drive'], path, effect=lambda *_: put(path, '4s', b'd:'))
    expect('fclose', filename)
    expect('strcat', path, sym['_media_name'])
    drive(path, 'valid')
    call('copyprotect')
    require(get(sym['_media_missing'], 'B') == (0,), 'Valid drive configuration')
    return len(calls)


def menu_sounds(target, objects, sections, rows, build):
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, [rows['sndmenu']], build, {'sound': 1}, flat_segments=True)
    table = (17, 38, 200, 6, 69, 1, 2, 3, 109, 156, 9, 13, 14, 213, 7, 219)
    put(sym['_menu_samples'], '16h', *table)
    cursor = sym['_next_sample']
    put(cursor, 'B', 0)
    # The low half of the caller's saved EBP is signed on entry to sound.
    for ebp, last in ((0x12340000, 0), (0x11117fff, 32767), (0x55558000, -32768),
                      (0x7a3affff, -1), (0xabcdf55d, -2723)):
        for index, value in enumerate((*table, last)):
            def observe(_):
                require(get(cursor, 'B') == (index + 1,), 'Menu index before wrap')
                require(get(stack - 56, '16hI') == (*table, ebp), 'Menu stack and saved EBP')

            expect('sound', value, effect=observe)
            call('intomenusounds', ebp=ebp)
            require(get(cursor, 'B') == ((index + 1) % 17,), 'Menu index after wrap')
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
        rows = {u['name']: u for u in registrations()}
        inputs = (target, info['objects'], layout[target], rows, args.build)
        print(target, audio(*inputs) + info_calls(*inputs) + menu_sounds(*inputs),
              'audio and game information calls passed')


if __name__ == '__main__':
    main()
