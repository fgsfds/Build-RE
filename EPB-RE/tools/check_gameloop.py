"""Exercise EPB demo handling, movement prediction and game ticks on synthetic state."""
import argparse
import json
from pathlib import Path
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


def check(target, objects, sections, rows, build):
    update = target == 'update'
    on_leave = 'setpal' if update else 'quickkill'
    world = ('movefta', 'moveweapons', 'movetransports', 'moveplayers', 'movefallers',
             'moveexplosions', 'moveactors', 'moveeffectors', 'movestandables', 'doanimations',
             'movefx')
    alternate = ('animatewalls', 'movecyclers', 'pan3dsound')
    no_args = ('flushperms', 'drawbackground', 'menus', 'nextpage', 'KB_KeyWaiting',
               'FX_StopAllSounds', 'clearsoundlocks', 'KB_FlushKeyboardQueue', 'nonsharedkeys',
               'getpackets', 'intomenusounds', 'typemode', 'operatefta', 'updateinterpolations',
               'vscrn', 'krand', 'movedummyplayers')
    stubs = dict.fromkeys(world + alternate + no_args, 0)
    stubs.update({
        'kopen4load': 2, 'kread': 4, 'kclose': 1, 'newgame': 3, 'fopen': 2, 'fwrite': 4,
        'dfwrite': 4, 'fseek': 3, 'fclose': 1, 'palto': 4, 'enterlevel': 1, 'kdfread': 4,
        'displayrooms': 2, 'displayrest': 1, 'CONTROL_GetInput': 1, 'CONTROL_ClearButton': 1,
        'getzrange': 10, 'getflorzofslope': 3, 'updatesector': 3, 'getceilzofslope': 3,
        'badguy': 1, 'getangle': 2, 'clipmove': 10, 'pushmove': 8, 'floorspace': 1,
        'ceilingspace': 1, 'integer_abs': 1, 'saveplayer': 1, 'strcpy': 2, 'strcat': 2,
        'FTA': 2, 'loadplayer': 1, 'gameexit': 1, 'sound': 1, 'sprintf': 3, on_leave: 1,
        'deletesprite': 1, 'adduserquote': 1, 'cheatkeys': 1, 'processinput': 1,
        'checksectors': 1,
    })
    sym, put, get, expect, call, _, calls = scripted_game(
        target, objects, sections, rows, build, stubs, cdecl=('sprintf',))

    def value(key, fmt='i'):
        return get(sym['_' + key], fmt)[0]

    def assign(key, val, fmt='i'):
        put(sym['_' + key], fmt, val)

    def connected(n):
        assign('connecthead', 0, 'h')
        assign('numplayers', n, 'h')
        assign('multimode', n)
        put(sym['_connectpoint2'], 'hh', 1 if n == 2 else -1, -1)

    def byte_call(name, *args):
        return call(name, *args) & 255

    def sequence(names):
        for name in names:
            expect(name)

    ps, sprite = sym['_ps'], sym['_sprite'] + 44 * 3
    rec, sync, fifo = sym['_recsync'], sym['_sync'], sym['_inputfifo']
    first, template = sym['_firstdemofile'], sym['_demo_template']
    header = (
        ('volume_number', 1), ('level_number', 1), ('player_skill', 1), ('m_coop', 1),
        ('m_ffire', 1), ('multimode', 2), ('m_monsters_off', 2), ('m_respawn_monsters', 4),
        ('m_respawn_items', 4), ('m_respawn_inventory', 4), ('playerai', 4),
        ('player_names', 512), ('auto_run', 4), ('boardfilename', 128),
    )

    def open_demo(version, frames=2, players=2):
        expect('kopen4load', first, 1, result=17)
        expect('kread', 17, sym['_reccnt'], 4, None, effect=lambda *_: assign('reccnt', frames))
        expect('kread', 17, None, 1, None, effect=lambda _, addr, *_a: put(addr, 'B', version))
        if version != 117:
            expect('kclose', 17)
            return
        for key, size in header:
            expect('kread', 17, sym['_' + key], size, 1 if key == 'player_names' else None)
        for i in range(players):
            expect('kread', 17, ps + 1014 * i + 640, 1, 1)
        expect('newgame', 2, 3, 4)

    assign('loadfromgrouponly', 1, 'B')
    put(first, 'B', 65)
    expect('kopen4load', template, 1, result=-1)
    require(byte_call('opendemoread', 10) == 0 and get(template + 4, 'c') == (b'x',),
            'Numbered demo fallback')
    open_demo(116)
    require(byte_call('opendemoread', 1) == 0, 'Version gate')
    for k, x in (('volume_number', 2), ('level_number', 3), ('player_skill', 4), ('auto_run', 1)):
        assign(k, x)
    put(sym['_boardfilename'], 'B', 65)
    connected(2)
    open_demo(117)
    require(byte_call('opendemoread', 1) == 1 and value('m_level_number') == 7 and
            value('auto_run') == 0 and value('reccnt') == 2, 'Board override and demo state')

    # Check the two stack-local fields and all persistent header fields.
    def field(addr, size, count, stream):
        require(get(addr, 'B' if size == 1 else 'I')[0] == (117 if size == 1 else 0),
                'Initial demo version and count')

    stream = 0x510000
    assign('recstat', 2)
    expect('kclose', 17)
    expect('fopen', sym['_demo_out'], sym['_demo_write'], result=stream)
    for size in (4, 1):
        expect('fwrite', None, size, 1, stream, effect=field)
    for key, size in header:
        expect('fwrite', sym['_' + key], size, 1, stream)
    for i in range(2):
        expect('fwrite', ps + 1014 * i + 640, 1, 1, stream)
    call('opendemowrite')
    require(value('reccnt') == value('totalreccnt') == 0, 'Reset counters')

    assign('recstat', 1)
    assign('m_recstat', 1)
    block = bytes(range(20))
    put(sync, '20s', block)
    assign('reccnt', 2518)
    expect('dfwrite', rec, 20, 1260, stream)
    call('record')
    require(value('reccnt') == 0 and get(rec + 25180, '20s') == (block,), 'Full buffer')
    call('record')
    require(value('reccnt') == 2 and value('totalreccnt') == 4 and
            get(rec, '20s') == (block,), 'Packed inputs in player order')
    expect('dfwrite', rec, 20, 1, stream)
    expect('fseek', stream, 0, 0)
    expect('fwrite', sym['_totalreccnt'], 4, 1, stream)
    expect('fclose', stream)
    call('closedemowrite')
    require(value('recstat') == value('m_recstat') == 0, 'Partial block closes recording')
    assign('recstat', 1)
    assign('reccnt', 0)
    expect('fclose', stream)
    call('closedemowrite')
    require(value('recstat') == 1, 'Empty close leaves the recording flag set')
    assign('recstat', 0)

    # Run one recorded input through playback and the complete paused tick.
    connected(1)
    put(sync, '20s', bytes(20))
    put(rec, '10s', b'abcdefgh\0\0')
    assign('ready2send', 1, 'B')
    require(call('playback', full=True) == 0, 'Active send gate')
    assign('ready2send', 0, 'B')
    assign('which_demo', 1, 'B')
    assign('totalclock', 6)
    expect('flushperms')
    open_demo(117, frames=1, players=1)
    expect('enterlevel', 2, effect=lambda *_: assign('pause_on', 1, 'h'))
    sequence(('KB_KeyWaiting', 'KB_FlushKeyboardQueue'))
    expect('kdfread', rec, 10, 1, 17)
    expect('updateinterpolations')
    expect('cheatkeys', 0)
    expect('nonsharedkeys')
    expect('displayrooms', 0, 32768)
    expect('displayrest', 32768)
    sequence(('menus', 'operatefta', 'getpackets', 'nextpage'))
    expect('kclose', 17)
    require(call('playback', full=True) == 1, 'End of demo')
    require(get(sync, '10s') == get(fifo, '10s') == get(rec, '10s') and
            value('lockclock') == 4 and value('movefifoend') == 1 and value('reccnt') == 0,
            'Playback input, clock and FIFO')
    assign('recstat', 0)
    put(sync, '20s', bytes(20))

    # Step a live frame and check the exact order of game operations.
    assign('pause_on', 0, 'h')
    assign('movefifoend', 2)
    assign('bufferjitter', 9)
    assign('quotebotgoal', -3)
    assign('lifetime', 1, 'h')
    assign('text_changed', 0, 'B')
    sequence(('getpackets', 'updateinterpolations'))
    expect('krand', result=123)
    expect('movedummyplayers')
    for action in ('cheatkeys', 'processinput', 'checksectors'):
        expect(action, 0)
    sequence(world + alternate)
    require(byte_call('moveloop') == 0 and value('bufferjitter') == 0 and
            value('movefifoplc') == 2 and value('global_random', 'h') == 123 and
            value('quotebot') == -1 and value('text_changed', 'B') == 1, 'Live tick')

    connected(2)
    put(sym['_movefifoend'], 'ii', 3, 2)
    assign('fakemovefifoplc', 3)
    expect('getpackets')
    require(byte_call('moveloop') == 0 and value('movefifoplc') == 2, 'Waiting for peer')
    quote = sym['_fta_quotes'] + 122 * 64
    put(sync + 16, 'I', (1 << 17) | (7 << 19))
    expect('loadplayer', 7)
    expect('strcpy', quote, sym['_player_names'] + 32)
    expect('strcat', quote, sym['_remote_loaded'])
    expect('FTA', 122, ps)
    require(byte_call('domovethings') == 1 and value('movefifoplc') == 2 and
            value('multiflag', 'B') == 0, 'Successful network load returns early')
    put(sync + 16, 'I', 0)
    put(sync + 6, 'I', (3 << 17) | (4 << 19))
    put(fifo + 2 * 160 + 16, 'I', 1 << 26)
    put(ps + 1014 + 832, 'h', 5)
    assign('screenpeek', 1, 'h')
    assign('pause_on', 1, 'h')
    expect('saveplayer', 4)
    expect('strcpy', quote, sym['_local_saved'])
    expect('FTA', 122, ps)
    expect('updateinterpolations')
    expect('sound', 177)
    expect('vscrn')
    expect('sprintf', sym['_buf'], sym['_player_left'], sym['_player_names'] + 32)
    expect(on_leave, ps + 1014)
    expect('deletesprite', 5)
    expect('adduserquote', sym['_buf'])
    expect('cheatkeys', 0)
    require(byte_call('domovethings') == 0 and value('numplayers', 'h') == 1 and
            value('connectpoint2', 'h') == -1 and value('screenpeek', 'h') == 0,
            'Local save and remote player departure')

    # Predict from the last FIFO slot with and without EPB's tripbomb lockout.
    put(ps + 830, 'hh', -1, 3)
    put(sprite + 12, 'h', 0x103)
    put(sprite + 21, 'B', 64)
    put(sprite + 42, 'h', 100)
    assign('running_speed', 65536)
    pointers = tuple(sym['_' + key] for key in ('myx', 'myy', 'myz', 'mycursectnum'))

    def range_result(x, y, z, sector, cz, hz, fz, lz, radius, mask):
        require(get(sprite + 12, 'h') == (2,), 'Temporarily ignore local player')
        for addr, v in ((cz, -32000), (hz, 0), (fz, 10300), (lz, 16384)):
            put(addr, 'i', v)

    def terrain():
        expect('getzrange', 40, 50, 60, 2, None, None, None, None, 163, 65537,
               effect=range_result)
        expect('getflorzofslope', 2, 40, 50, result=10300)

    trip = 16 if update else 13
    for weapon in (13, 16):
        assign('fakemovefifoplc', 255)
        assign('mycursectnum', 2, 'h')
        assign('myang', 20, 'h')
        assign('myhoriz', 100, 'h')
        for key, x in (('myx', 40), ('myy', 50), ('myz', 60), ('myxvel', 0), ('myyvel', 0)):
            assign(key, x)
        put(ps + 786, 'h', weapon)
        put(ps + 820, 'h', 2)
        put(fifo + 255 * 160, 'bbhhI', -6, 0, 100, -40, 0)
        terrain()
        if weapon == trip:
            vx, vy, angle = 0, 0, 20
            expect('integer_abs', 0)
            expect('integer_abs', 0)
        else:
            vx, vy, angle = 25600, -10240, 8
            expect('integer_abs', vx, result=vx)
        expect('clipmove', *pointers, vx, vy, 164, 1024, 5120, 65537)
        expect('pushmove', *pointers, 164, 1024, 1024, 65537)
        call('fakedomovethings')
        require(value('fakemovefifoplc') == 256 and get(sprite + 12, 'h') == (0x103,) and
                get(sym['_myangbak'] + 510, 'h') == (angle,), 'Prediction and weapon lockout')

    # A matching prediction leaves the cursor alone. A mismatch rewinds to
    # the accepted player and replays one frame at wrapped FIFO index 0.
    connected(2)
    put(ps + 532, 'iiii', 40, 50, 60, 100)
    put(ps + 664, 'h', angle)
    put(ps + 670, 'h', 2)
    assign('movefifoplc', 256)
    assign('movefifoend', 257)
    assign('fakemovefifoplc', 271)
    call('fakedomovethingscorrect')
    require(value('fakemovefifoplc') == 271, 'Prediction already matches')
    put(ps + 664, 'h', 91)
    put(sprite + 42, 'h', 0)
    terrain()
    expect('updatesector', 40, 50, sym['_mycursectnum'])
    expect('pushmove', *pointers, 128, 1024, 5120, 65537)
    call('fakedomovethingscorrect')
    require(value('fakemovefifoplc') == 257 and value('myangbak', 'h') == 91 and
            value('myhorizbak') == 100 and get(sprite + 12, 'h') == (0x103,), 'Replayed frame')

    # Two peers contribute to the low-byte consistency sample every eighth tick.
    assign('movefifoplc', 6)
    assign('movefifoend', 7)
    assign('randomseed', 251)
    assign('syncvalhead', 255)
    put(ps + 1014 + 532, 'iiii', 9, -10, 11, 12)
    put(ps + 1014 + 664, 'h', 13)
    put(sync, '20s', bytes(20))
    expect('updateinterpolations')
    expect('cheatkeys', 0)
    expect('cheatkeys', 1)
    sequence(alternate)
    expected = (251 + 40 + 50 + 60 + 100 + 91 + 9 - 10 + 11 + 12 + 13) & 255
    require(byte_call('domovethings') == 0 and value('syncvalhead') == 256 and
            get(sym['_syncval'] + 255, 'B') == (expected,), 'Two-player consistency sample')

    # With two players there is no local demo. The retry path wraps the
    # selector and the menu runs until a new game takes over.
    put(ps + 930, 'B', 1)
    put(sym['_control_buttons'] + 4, 'I', 1 << 5)
    assign('which_demo', 8, 'B')
    assign('camerasprite', 9, 'h')
    assign('inputloc', 8, 'h')
    assign('typebuf', 65, 'B')
    assign('escape_pressed', 1, 'B')
    assign('totalclock', 250)
    sequence(('flushperms', 'flushperms'))
    for shade in range(0, 63, 7):
        expect('palto', 0, 0, 0, shade)
    sequence(('drawbackground', 'menus', 'nextpage'))
    for shade in range(63, 0, -7):
        expect('palto', 0, 0, 0, shade)
    sequence(('FX_StopAllSounds', 'clearsoundlocks', 'KB_FlushKeyboardQueue', 'drawbackground',
              'FX_StopAllSounds', 'clearsoundlocks', 'intomenusounds', 'menus'))
    expect('CONTROL_GetInput', None)
    expect('KB_FlushKeyboardQueue')
    expect('CONTROL_ClearButton', 37)
    expect('operatefta')
    expect('getpackets', effect=lambda: put(ps + 930, 'B', 4))
    expect('nextpage')
    require(call('playback', full=True) == 0 and value('which_demo', 'B') == 1 and
            value('inputloc', 'h') == value('typebuf', 'B') == value('escape_pressed', 'B') == 0 and
            value('camera_time') == 490, 'Demo retry, message button and camera timer')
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
        rows = [units['gloopu' if target == 'update' else 'gameloop']]
        print(target, check(target, info['objects'], layout[target], rows, args.build),
              'demo and game loop calls passed')


if __name__ == '__main__':
    main()
