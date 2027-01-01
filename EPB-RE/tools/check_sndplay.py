"""Exercise both EPB builds with synthetic sample headers, voices and pickups."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    stubs = {
        'kopen4load': 2, 'kread': 3, 'kfilelength': 1, 'kclose': 1, 'allocache': 3,
        'FTA': 2, 'sprintf': 4, 'FX_VoiceAvailable': 1, 'FX_PlayLoopedVOC': 9,
        'FX_PlayLoopedWAV': 9, 'FX_PlayVOC3D': 6, 'FX_PlayWAV3D': 6, 'FX_Pan3D': 3,
        'FX_StopSound': 1, 'getangle': 2, 'FindDistance3D': 3, 'cansee': 8, 'rand': 0,
        'badguy': 1, 'stop_last_voice': 1,
    }
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl=('sprintf',))
    ps = sym['_ps'] + 1014
    sprite = sym['_sprite'] + 44 * 3
    state, voices, n, buf = sym['_sample_state'], sym['_sample_voices'], 21, 0x510000
    sample, playing, name = state + 13 * n, voices + 24 * n, sym['_sounds'] + 14 * n
    mode, pr = sym['_soundm'] + n, sym['_soundpr'] + n
    put(sym['_myconnectindex'], 'h', 1)
    put(sym['_screenpeek'], 'h', 1)
    put(sym['_loadfromgrouponly'], 'B', 1)
    put(pr, 'B', 82)

    def load(num):
        return call('loadsound', num) & 255

    require(load(n) == 0, 'Sound toggle')
    put(sym['_SoundToggle'], 'i', 1)
    put(sym['_FXDevice'], 'i', 13)
    require(load(n) == 0, 'No sound device')
    put(sym['_FXDevice'], 'i', 0)
    require(load(450) == 0, 'Sample limit')
    expect('kopen4load', name, 1, result=-1)
    expect('sprintf', sym['_fta_quotes'] + 113 * 64, sym['_missing_sound'], name, n)
    expect('FTA', 113, ps)
    require(load(n) == 0, 'Missing sample')
    expect('kopen4load', name, 1, result=7)
    expect('kfilelength', 7, result=123)
    expect('allocache', sample, 123, sample + 4, effect=lambda addr, *_: put(addr, 'I', buf))
    expect('kread', 7, buf, 123)
    expect('kclose', 7)
    require(load(n) == 1 and get(sample, 'IBii') == (buf, 200, 0, 0) and
            get(sym['_soundsiz'] + 4 * n, 'i') == (123,), 'File, cache and lock')

    def available():
        expect('FX_VoiceAvailable', 82, result=1)

    def play(result):
        require(call('play_xyz', n, 3, 10, 20, 30, full=True) == (result & 0xffffffff),
                f'Expected voice {result}')

    put(mode, 'B', 8)
    put(sym['_lockout'], 'i', 1)
    call('sound', n)
    play(-1)
    put(mode, 'B', 4)
    call('sound', n)
    available()
    play(-1)
    put(sym['_VoiceToggle'], 'i', 1)
    put(sprite + 14, 'h', 532)
    put(sym['_multimode'], 'i', 2)
    available()
    play(-1)
    put(sym['_coop'], 'i', 1)
    put(state + 13 * 449 + 9, 'i', 1)
    put(sym['_soundm'] + 449, 'B', 4)
    available()
    play(-1)
    put(state + 13 * 449 + 9, 'i', 0)
    put(sample + 9, 'i', 4)
    play(-1)
    put(sample + 9, 'i', 0)
    for offset, value in ((856, 78), (930, 1)):
        put(ps + offset, 'h', value)
        available()
        play(-1)
        put(ps + offset, 'h', 0)

    # Non-positional redirect, format selection and failed voice rollback.
    put(mode, 'B', 128)
    available()
    available()
    expect('FX_PlayWAV3D', buf, 0, 0, 105, 82, n, result=-1)
    play(0)
    require(get(sample + 4, 'B') == (200,), 'Failed allocation released lock')
    put(mode, 'B', 1)
    put(buf + 20, 'H', 60000)
    for code, fmt in ((b'C', 'VOC'), (b'R', 'WAV')):
        put(buf, 'c', code)
        available()
        expect('FX_PlayLooped' + fmt, buf, 60000, 60123, 0, 150, 150, 150, 82, n, result=4)
        call('sound', n)
    require(get(sample + 4, 'B') == (202,), 'Playback lock count')

    # Positional playback reuses the pitch span as listener X after distance.
    put(ps + 568, 'iii', 110, 220, 350)
    put(ps + 664, 'h', 200)
    put(ps + 670, 'hh', 2, 56)
    put(sprite, 'iii', 10, 20, 30)
    put(sprite + 14, 'h', 23)
    put(sprite + 24, 'h', 4)
    put(mode, 'B', 0)
    put(sym['_soundps'] + n * 2, 'h', 100)
    put(sym['_soundpe'] + n * 2, 'h', -100)
    for dist in (31445, 8192):
        available()
        expect('FindDistance3D', 100, 200, 20, result=dist)
        expect('rand', result=250)
        expect('cansee', 200, 220, 350 - 6144, 2, 10, 20, 30 - 6144, 4)
        if dist > 31444:
            play(-1)
        else:
            expect('getangle', 190, 200, result=64)
            expect('FX_PlayWAV3D', buf, -50, 3, 132, 82, n, result=42)
            play(42)
    require(get(playing, 'hi') == (3, 42) and get(sample + 9, 'i') == (1,), 'Positional voice')
    call('stopenvsound', n, 2)
    expect('FX_StopSound', 42)
    call('stopenvsound', n, 3)
    call('release_sound', n)
    require(get(playing, 'h') == (-1,) and get(sample + 9, 'i') == (0,), 'Voice released')

    # A range marker scales distance. Panning uses the camera when present.
    put(mode, 'B', 1)
    put(buf, 'c', b'C')
    put(sprite + 14, 'h', 5)
    put(sprite + 38, 'hh', 998, 8191)
    available()
    expect('FindDistance3D', 100, 200, 20, result=8192)
    expect('rand', result=90)
    expect('getangle', 190, 200, result=128)
    expect('FX_PlayLoopedVOC', buf, 60000, 60123, -10, 256, 256, 0, 82, n, result=99)
    play(99)
    put(sym['_numenvsnds'], 'i', -1)
    put(sym['_camerasprite'], 'h', -1)
    expect('getangle', 100, 200, result=128)
    expect('FindDistance3D', 100, 200, 20, result=8192)
    expect('FX_Pan3D', 99, 2, 256)
    call('pan3dsound')
    require(get(sym['_numenvsnds'], 'i') == (1,), 'Ambient count')
    put(sym['_camerasprite'], 'h', 7)
    camera = sym['_sprite'] + 7 * 44
    put(camera, 'iii', 1000, 2000, 46)
    put(camera + 28, 'h', 320)
    put(sprite + 14, 'h', 23)
    expect('getangle', 990, 1980, result=64)
    expect('FindDistance3D', 990, 1980, 1, result=32000)
    expect('cansee', 1000, 2000, 46 - 6144, 0, 10, 20, 30 - 6144, 4, result=1)
    expect('stop_last_voice', n)
    call('pan3dsound')
    require(get(sym['_numenvsnds'], 'i') == (0,), 'Ambient count reset')
    put(sprite + 14, 'h', 532)
    put(sprite + 34, 'h', 1)
    expect('FX_Pan3D', 99, 0, 105)
    call('pan3dsound')
    put(sprite + 14, 'h', 5)
    latch = sym['_hittype'] + 3 * 71 + 47
    put(latch, 'i', 1)
    put(sample + 9, 'i', 2)
    put(playing + 6, 'hi', 8, 101)
    call('release_sound', n)
    require(get(latch, 'i') == (0,) and get(playing, 'hih') == (8, 101, -1) and
            get(sample + 9, 'i') == (1,), 'Ambient latch and slot compaction')
    call('release_sound', n)
    rts = sym['_lumplockbyte']
    put(rts + 9, 'BB', 198, 201)
    call('release_sound', -10)
    call('release_sound', -9)
    require(get(rts + 9, 'BB') == (198, 200), 'RTS callback')
    put(state + 13 * 449 + 4, 'B', 255)
    call('clearsoundlocks')
    require(get(rts + 9, 'BB') == (198, 199) and get(sample + 4, 'B') == (199,) and
            get(state + 13 * 449 + 4, 'B') == (199,), 'Lock reset')

    def score(tile, value):
        require(call('getspritescore', 1, tile, full=True) == value, f'Score for tile {tile}')

    for tile, value in enumerate((5, 50, 200, 25, 80, 60, 50, 120, 120), 21):
        score(tile, value)
    score(60, 1)
    score(9999, 0)
    for tile, slot, value in ((37, 14, 10), (40, 7, 10), (41, 8, 20), (42, 12, 25),
                              (44, 9, 50), (46, 11, 10), (47, 10, 30), (49, 7, 25)):
        slot += 3 if target == 'update' else 0
        put(sym['_max_ammo_amount'] + 4 * slot, 'i', 33)
        put(ps + 678 + 2 * slot, 'h', 32)
        score(tile, value)
        put(ps + 678 + 2 * slot, 'h', 33)
        score(tile, 0)
    put(ps + 832, 'h', 3)
    put(sym['_max_player_health'], 'i', 150)
    for tile, offset, limit, value in (
        (51, 0, 100, 10), (52, 0, 100, 30), (100, 0, 150, 50), (53, 826, 100, 100),
        (54, 908, 100, 50), (55, 906, 400, 30), (56, 902, 6400, 30), (57, 904, 1600, 100),
        (59, 852, 1200, 10), (61, 924, 200, 50), (1348, 796, 2400, 30),
    ):
        field = ps + offset if offset else sprite + 42
        put(field, 'h', limit - 1)
        score(tile, value)
        put(field, 'h', limit)
        score(tile, 0)
    return len(calls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path)
    parser.add_argument('--build', type=Path, default=Path('work/restoration-build'))
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies.resolve()))
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
    units = {u['name']: u for u in registrations()}
    for target, info in versions.items():
        rows = [units['sndplay'], units['sndpan'], units['pickupu' if target == 'update' else 'pickup']]
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'playback and pickup calls passed')


if __name__ == '__main__':
    main()
