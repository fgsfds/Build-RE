"""Run the two verified save routines against in-memory records and checked engine calls."""
import argparse
import json
from pathlib import Path
import struct
import sys

from c_restoration import registrations
from check_game import require, scripted_game
from link_omf import INPUTS


# The stream after the screenshot. Sizes and counts are part of
# the compression contract, even when their product is the same.
# The fixture uses three active entries in the sprite queue.
WORLD = (
    ('numwalls', 2, 1), ('wall', 32, 8192), ('numsectors', 2, 1), ('sector', 40, 1024),
    ('sprite', 44, 4096), ('headspritesect', 2, 1025), ('prevspritesect', 2, 4096),
    ('nextspritesect', 2, 4096), ('headspritestat', 2, 1025), ('prevspritestat', 2, 4096),
    ('nextspritestat', 2, 4096), ('numcyclers', 2, 1), ('cyclers', 12, 256),
    ('ps', 16224, 1), ('po', 256, 1), ('numanimwalls', 2, 1), ('animwall', 3072, 1),
    ('msx', 4, 2048), ('msy', 4, 2048), ('spriteqloc', 2, 1), ('spriteqamount', 2, 1),
    ('spriteq', 2, 3), ('mirrorcnt', 2, 1), ('mirrorwall', 2, 64), ('mirrorsector', 2, 64),
    ('show2dsector', 1, 128), ('actortype', 1, 6144), ('boardfilename', 128, 1),
    ('numclouds', 2, 1), ('clouds', 256, 1), ('cloudx', 256, 1), ('cloudy', 256, 1),
    ('script_mask', 1, 20460), ('script', 4, 20460), ('actorscrptr', 4, 6144),
    ('actor_mask', 1, 4096), ('hittype', 71, 4096), ('lockclock', 4, 1),
    ('pskybits', 2, 1), ('pskyoff', 2, 256), ('animatecnt', 4, 1),
    ('animatesect', 2, 64), ('animateptr', 4, 64), ('animategoal', 4, 64),
    ('animatevel', 4, 64), ('earthquaketime', 1, 1), ('from_bonus', 2, 1),
    ('secretlevel', 2, 1), ('respawn_monsters', 4, 1), ('respawn_items', 4, 1),
    ('respawn_inventory', 4, 1), ('god', 1, 1), ('auto_run', 4, 1), ('crosshair', 4, 1),
    ('monsters_off', 4, 1), ('last_level', 2, 1), ('eog', 1, 1), ('coop', 4, 1),
    ('marker', 4, 1), ('ffire', 4, 1), ('camsprite', 2, 1), ('connecthead', 2, 1),
    ('connectpoint2', 32, 1), ('numplayersprites', 1, 1), ('frags', 512, 1),
    ('randomseed', 4, 1), ('global_random', 2, 1), ('parallaxyscale', 4, 1),
)


def check(target, objects, sections, row, build):
    stubs = {
        'kopen4load': 2, 'kdfread': 4, 'FTA': 2, 'kclose': 1, 'vscrn': 0, 'drawbackground': 0,
        'menutext': 5, 'nextpage': 0, 'waitforeverybody': 0, 'FX_StopAllSounds': 0,
        'clearsoundlocks': 0, 'MUSIC_StopSong': 0, 'allocache': 3, 'cacheit': 0,
        'playmusic': 1, 'play_sprite_sound': 2, 'setpal': 1, 'FX_SetReverb': 1,
        'setinterpolation': 1, 'setsectinterpolate': 1, 'resetmys': 0, 'flushpackets': 0,
        'clearfifo': 0, 'resettimevars': 0, 'fopen': 2, 'dfwrite': 4, 'fclose': 1, 'strcpy': 2,
    }
    sym, put, get, expect, call, stack, calls = scripted_game(
        target, objects, sections, [row], build, stubs)

    def read_bytes(addr, size):
        return get(addr, f'{size}s')[0]

    def write_bytes(addr, data):
        put(addr, f'{len(data)}s', data)

    name, remote = sym['_save_name'], sym['_net_save_name']
    put(name, '10s', b'game0.sav')
    put(remote, '13s', b'gameA_00.sav')
    put(sym['_myconnectindex'], 'h', 2)
    player = sym['_ps'] + 2 * 1014
    put(sym['_totalclock'], 'I', 0x87654321)
    for op, what in [('loadplayer', 0), ('saveplayer', 1)]:
        for slot in (-1, -10):
            put(sym['_multiwhat'], 'B', 9)
            require(call(op, slot, full=True) == 0xffffffff, 'Queue status')
            require(get(sym['_multiflag'], 'B') == (1,) and get(sym['_multiwhat'], 'B') == (what,)
                    and get(sym['_multipos'], 'B') == (-slot-1,), 'Queue request')
    # Even with the network flag set, the local player uses gameN.sav.
    put(sym['_multiflag'], 'B', 2)
    put(sym['_multiwho'], 'b', 2)
    put(sym['_ready2send'], 'B', 7)
    expect('kopen4load', name, 0, result=-1)
    require(call('loadplayer', 4, full=True) == 0xffffffff, 'Open for read failed')
    expect('waitforeverybody')
    expect('fopen', name, sym['_write_binary'], result=0)
    require(call('saveplayer', 3, full=True) == 0xffffffff, 'Open for write failed')
    require(get(sym['_ready2send'], 'B') == (7,), 'File open changed network state')

    # The count mismatch closes the file before printing. Version
    # mismatch prints first. Both paths restart the network clock.
    put(sym['_numplayers'], 'h', 3)
    put(sym['_multimode'], 'i', 3)
    put(sym['_multiwho'], 'b', 1)
    for version in (116, 117):
        put(sym['_ototalclock'], 'I', 0)
        expect('kopen4load', remote, 0, result=5)
        expect('kdfread', stack - 32, 4, 1, 5, effect=lambda *args: put(args[0], 'i', version))
        if version == 117:
            expect('kdfread', stack - 36, 4, 1, 5, effect=lambda *args: put(args[0], 'i', 1))
            expect('kclose', 5)
            expect('FTA', 124, player)
        else:
            expect('FTA', 114, player)
            expect('kclose', 5)
        require(call('loadplayer', 4, full=True) == 1, 'Header mismatch')
        require(read_bytes(remote, 13) == b'gameE_01.sav\0', 'Remote slot name')
        require(get(sym['_ready2send'], 'B') == (1,) and
                get(sym['_ototalclock'], 'I') == (0x87654321,), 'Clock after header mismatch')

    # Seed a world that exercises both ends of the script interval,
    # all eight actor masks, inactive actors and moving floor pointers.
    script, actor = sym['_script'], sym['_actorscrptr']
    hit, spr = sym['_hittype'], sym['_sprite']
    sec, anim = sym['_sector'], sym['_animateptr']
    limit = script + 20460 * 4
    put(script, '6I', script, limit - 4, limit, script - 1, 0, 0xffffffff)
    put(limit - 4, 'I', script + 28)
    put(actor + 12 * 4, 'I', script + 84)
    put(actor + 6143 * 4, 'I', limit - 4)
    for i in range(9):
        put(spr + i * 44 + 14, 'h', 12 if i < 8 else 13)
        for bit, offset in enumerate((51, 63, 67)):
            value = script + 100 + i * 4 if i == 8 or i & (1 << bit) else limit
            put(hit + i * 71 + offset, 'I', value)
    put(sym['_animatecnt'], 'i', 2)
    put(anim, 'III', sec + 48, sec + 84, 0x123456)
    put(sec + 48, 'i', 18765)
    put(sec + 84, 'i', -128)
    put(sym['_headspritestat'] + 6, 'h', 0)
    for i, tag in enumerate((31, 32, 25, 17, 5, 42)):
        put(sym['_nextspritestat'] + 2 * i, 'h', -1 if i == 5 else i + 1)
        put(spr + i * 44 + 24, 'h', i + 1)
        put(spr + i * 44 + 38, 'h', tag)
    put(sym['_spriteqamount'], 'h', 3)
    put(sym['_spriteq'], 'hhh', 8, -1, 22)
    put(sym['_numanimwalls'], 'h', 4)
    for i in range(4):
        put(sym['_animwall'] + 6 * i, 'h', i)

    # Keep both an independent snapshot and the stream handed to dfwrite.
    # A load must reconstruct all the original pointers after memory is cleared.
    watched = ((script, 20460 * 4), (actor, 6144 * 4), (hit, 4096 * 71), (anim, 64 * 4))
    baseline = [read_bytes(p, n) for p, n in watched]
    source, destination = 0x4a0000, 0x4b0000
    pixel_data = bytes(range(250)) * 64
    write_bytes(source, pixel_data)
    put(sym['_waloff'] + 6143 * 4, 'I', source)
    handle = sym['_waloff'] + 6141 * 4
    lock = sym['_walock'] + 6141
    file_id = 0x490000
    for players in (1, 12):
        network = players > 1
        slot = 5
        put(sym['_multiflag'], 'B', 2 if network else 0)
        put(sym['_multiwho'], 'b', 11)
        put(sym['_numplayers'], 'h', players)
        put(sym['_multimode'], 'i', players)
        put(sym['_volume_number'], 'i', 2)
        put(sym['_level_number'], 'i', 4)
        put(sym['_player_skill'], 'i', 3)
        put(sym['_lockout'], 'i', int(network))
        put(player + 836, 'h', 2 if network else 0)
        put(player + 832, 'h', 777)
        put(player + 971, 'B', int(network))
        put(sym['_recstat'], 'i', 4)
        for i, tile in enumerate((1280, 1289, 1298, 57)):
            put(sym['_wall'] + i * 32 + 16, 'h', tile)
            put(sym['_wall'] + i * 32 + 30, 'h', -1 if i == 3 else i + 31)
        title = sym['_savegame'] + slot * 22
        put(title, '22s', b'fixture for slot 05XYZ')
        path = remote if network else name

        def layout(writing):
            mask = stack - (0x500c if writing else 0x5010)
            yield 'version', stack - 32, 4, 1
            yield 'players', sym['_multimode'] if writing else stack - 36, 4, 1
            yield 'title', title if writing or not network else sym['_buf'], 19, 1
            for key in ('volume_number', 'level_number', 'player_skill'):
                yield key, sym['_' + key], 4, 1
            yield 'preview', source if writing else destination, 160, 100
            for key, size, count in WORLD:
                ptr = mask if key.endswith('_mask') else sym['_' + key]
                yield key, ptr, size, count

        blocks = {}

        def capture(key):
            def write(ptr, size, count, stream):
                require(get(sym['_ready2send'], 'B') == (0,), 'Network active during write')
                blocks[key] = read_bytes(ptr, size * count)
            return write

        expect('waitforeverybody')
        expect('fopen', path, sym['_write_binary'], result=file_id)
        for key, ptr, size, count in layout(True):
            expect('dfwrite', ptr, size, count, file_id, effect=capture(key))
        expect('fclose', file_id)
        if not network:
            expect('strcpy', sym['_fta_quotes'] + 122 * 64, sym['_saved_quote'])
            expect('FTA', 122, player)
        expect('waitforeverybody')
        require(call('saveplayer', slot, full=True, instruction_limit=1500000) == 0, 'Save failed')
        require(len(blocks) == 75 and blocks['version'] == struct.pack('<I', 117), 'Record count')
        require([read_bytes(p, n) for p, n in watched] == baseline, 'Save changed live pointers')
        require(blocks['script_mask'] == b'\1\1' + bytes(20457) + b'\1', 'Script mask')
        require(struct.unpack_from('<4I', blocks['script']) == (0, 81836, limit, script - 1),
                'Script offset bounds')
        require(struct.unpack_from('<I', blocks['actorscrptr'], 48) == (84,), 'Tile script offset')
        require(blocks['actor_mask'] == bytes(range(8)) + bytes(4088), 'Actor masks')
        require(struct.unpack_from('<III', blocks['animateptr']) == (48, 84, 0x123456),
                'Sector offsets and untouched tail')
        require(blocks['preview'] == pixel_data, 'Screenshot source')
        require(get(sym['_ready2send'], 'B') == (1,), 'Send after save')
        if network:
            require(read_bytes(path, 13) == b'gameF_1;.sav\0', 'Writable remote filename')
        else:
            require(read_bytes(path, 10) == b'game5.sav\0', 'Local filename')

        def restore(key):
            def read(ptr, size, count, stream):
                require(get(sym['_ready2send'], 'B') == (0,), 'Network active during load')
                require(len(blocks[key]) == size * count, 'Read size for ' + key)
                write_bytes(ptr, blocks[key])
            return read

        for p, n in watched:
            write_bytes(p, bytes(n))
        write_bytes(destination, bytes(16000))
        write_bytes(title, b'?' * 22)
        put(handle, 'I', destination if network else 0)
        put(lock, 'B', 0)
        put(sym['_gotpic'], '768s', b'x' * 768)
        put(sym['_playerquitflag'], '16s', bytes(16))
        put(sym['_numinterpolations'], 'i', 99)
        put(sym['_startofdynamicinterpolations'], 'i', 99)
        put(sym['_cameradist'], 'i', 1200)
        put(sym['_cameraclock'], 'i', 1201)
        put(sym['_music_select'], 'B', 0)
        put(sym['_restorepalette'], 'B', 0)
        put(sym['_show_shareware'], 'I', 111)
        put(sym['_everyothertime'], 'B', 44)
        put(sym['_spriteqamount'], 'h', 58)
        expect('kopen4load', path, 0, result=5)
        for key, ptr, size, count in layout(False):
            if key == 'title':
                if network:
                    expect('vscrn')
                    expect('drawbackground')
                    expect('menutext', 160, 100, 0, 0, sym['_loading_save'])
                    expect('nextpage')
                expect('waitforeverybody')
                expect('FX_StopAllSounds')
                expect('clearsoundlocks')
                expect('MUSIC_StopSong')
            if key == 'preview' and not network:
                expect('allocache', handle, 16000, lock, effect=lambda *_: put(handle, 'I', destination))
            expect('kdfread', ptr, size, count, 5, effect=restore(key))
        expect('kclose', 5)
        expect('clearsoundlocks')
        expect('cacheit')
        expect('playmusic', sym['_music_fn'] + 26 * 13)
        if network:
            expect('play_sprite_sound', 50, 777)
        expect('setpal', player)
        expect('vscrn')
        expect('FX_SetReverb', 0)

        def interpolate(ptr):
            n, = get(sym['_numinterpolations'], 'i')
            require(0 <= n < 8, 'Interpolation count')
            put(sym['_curipos'] + n * 4, 'I', ptr)
            put(sym['_numinterpolations'], 'i', n + 1)

        for pos in (48, 84, 128, 124, 168, 164):
            expect('setinterpolation', sec + pos, effect=interpolate)
        expect('setsectinterpolate', 4)
        for pos in (84, 48):
            expect('setinterpolation', sec + pos, effect=interpolate)
        for hook in ('resetmys', 'flushpackets', 'clearfifo', 'waitforeverybody', 'resettimevars'):
            expect(hook)
        require(call('loadplayer', slot, full=True, instruction_limit=1500000) == 0, 'Load failed')
        require([read_bytes(p, n) for p, n in watched] == baseline, 'Rebased world pointers')
        require(get(sym['_numinterpolations'], 'i') == (8,) and
                get(sym['_startofdynamicinterpolations'], 'i') == (0,) and
                get(sym['_bakipos'], 'ii') == (18765, -128), 'Interpolation baseline')
        require(get(sym['_music_select'], 'B') == (26,) and
                get(sym['_recstat'], 'i') == (0,) and get(sym['_restorepalette'], 'B') == (1,),
                'Level and palette state')
        require(get(lock, 'B') == (1,) and read_bytes(destination, 16000) == pixel_data,
                'Preview loaded into tile 6141')
        require(get(sym['_spriteq'], 'hhh') == (8, -1, 22), 'Restored queue')
        require(read_bytes(sym['_gotpic'], 768) == bytes(768) and
                read_bytes(sym['_playerquitflag'], 16) == bytes([1]) * 16, 'Build byte fills')
        require(get(sym['_ready2send'], 'B') == (1,) and get(sym['_show_shareware'], 'i') == (0,)
                and get(sym['_everyothertime'], 'B') == (0,), 'Post-load flags')
        pics = [get(sym['_wall'] + i * 32 + 16, 'h')[0] for i in range(4)]
        require(pics == ([1293, 268, 268, 57] if network else [31, 32, 33, 57]), 'Wall tiles')
        if network:
            require(read_bytes(path, 13) == b'gameF_11.sav\0', 'Readable remote filename')
            require(read_bytes(title, 22) == b'?' * 22 and
                    read_bytes(sym['_buf'], 19) == blocks['title'], 'Shared save title')
            require(get(player + 836, 'h') == (1,) and get(sym['_cameradist'], 'i') == (0,) and
                    get(sym['_cameraclock'], 'i') == (0,), 'Third-person camera reset')
        else:
            require(read_bytes(title, 22) == blocks['title'] + b'???', 'Local save title')
            require(get(sym['_cameradist'], 'i') == (1200,), 'First-person camera distance')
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
    row, = [u for u in registrations() if u['name'] == 'savegame']
    for target, info in versions.items():
        print(target, check(target, info['objects'], layout[target], row, args.build),
              'savegame calls passed')


if __name__ == '__main__':
    main()
