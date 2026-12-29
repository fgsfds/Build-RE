"""Optional CPU checks of linked HUD, display and sync routines on synthetic data."""
import argparse
import json
from pathlib import Path
import struct
import sys

from c_restoration import bind_payload, registrations, select_section
from link_omf import INPUTS, link_section
from omf_sections import read_object
from restore import omf_original


def require(ok, label):
    if not ok:
        raise ValueError(label)


def link(cpu, rows, target, sections, objects, build, manifest):
    symbols = {}

    def symbol(name, address):
        require(symbols.setdefault(name, address) == address, 'Conflicting symbol ' + name)

    for row in rows:
        placement = row['targets'][target]
        original = None
        if 'omf' in placement:
            section, original = omf_original(placement, manifest, target)
            code, sites = link_section(section, original, objects)
            expected = [[addr - section['address'], *site] for addr, site in sorted(sites.items())]
        else:
            section = select_section(placement, sections)
            expected = section['relocations']
        data, records = bind_payload(row, placement, section, objects, build, original)
        if original is not None:
            require(data == code, 'Unexpected CRT helper ' + row['name'])
        require([list(r) for r in records] == expected, 'Unexpected HUD bindings')
        image = bytearray(data)
        for site, kind, _, obj, offset in records:
            require(kind == 7, 'Unexpected loader operand')
            struct.pack_into('<I', image, site, objects[obj - 1][1] + offset)
        cpu.mem_write(section['address'], bytes(image))
        for name, (obj, offset) in placement['bindings'].items():
            symbol(name, objects[obj - 1][1] + offset)
        _, publics = read_object((build / (row['name'] + '.obj')).read_bytes())
        for segment, offset, name in publics:
            if segment == placement['section']:
                symbol(name, section['address'] + offset)
    return symbols


def check_display(test, symbols, read, write, buf):
    """Drive the real case conversion, integer formatting and four-slot copy."""
    def tile(x, glyph, scale, shade, palette, flags):
        return (x << 16, -4 << 16, scale, 0, glyph, shade, palette, flags, 0, 0, 639, 479)

    write(symbols['_tile_width'] + 2 * 1025, struct.pack('<hh', 11, 18))
    write(buf, b'A B1C\0')
    # The '1' fails EPB's range check even though the original still
    # includes digit advance code. The two renderers share a return.
    for x in (160, -3):
        left = 151 if x == 160 else x
        calls = [tile(left, 1025, 32768, 253, 0, -2),
                 tile(left + 10, 1026, 32768, 253, 0, -2)]
        require(test('game_text', (x, -4, buf, 253, -2), calls) == left + 19, 'Half width')
        left = 143 if x == 160 else x
        calls = [tile(left, 1025, 65536, 250, 200, 26),
                 tile(left + 16, 1026, 65536, 250, 200, 26)]
        require(test('game_text_palette', (x, -4, buf, 250, 200), calls) == left + 34,
                'Full width')
    for index, start, end in ((0, 160, 160), (1, 155, 171), (-1, 143, 177)):
        calls = [tile(start, 1025, 65536, 4, int(index == 0), 26)]
        if index:
            calls.append(tile(start + 16, 1026, 65536, 4, int(index == 1), 26))
        require(test('game_text_part', (160, -4, buf, 4, index), calls) == end, 'Highlight')
    for value in (-2147483648, 0, 2147483647):
        test('game_number', (160, 0, value, 1), [])
    for shaded in (False, True):
        write(buf, b'a !\0')
        shade, base = (235, 3072) if shaded else (0, 1025)
        calls = [tile(2, base + 32, 65536, shade, 97, 254),
                 tile(11, base, 65536, shade, 97, 254)]
        if shaded:
            cursor = test('mini_text_shaded', (2, -4, buf, shade, 97, 254), calls)
        else:
            cursor = test('mini_text', (2, -4, buf, 97, 254), calls,
                          captions=((2, 0xfffffffc, b'a !', 97, 254),))
        require(cursor == 15 and read(buf, 4) == b'A !\0', 'In-place uppercase')

    slots = symbols['_messages']
    for n in (0, 1, 2, 126, 127):
        labels = [b'A', b'BC', b'D' * 127, b'EF']
        write(slots, b''.join(s.ljust(128, b'\0') for s in labels))
        write(symbols['_lifetime'], struct.pack('<4h', 1, -1, 8, 9))
        write(symbols['_text_changed'], b'\0')
        text = b'x' * n
        write(buf, text + b'\0')
        test('post_message', (buf,), [])
        result = [bytes(read(slots + 128 * i, 128)).split(b'\0')[0] for i in range(4)]
        require(result == [text] + labels[:3] and read(symbols['_text_changed'], 1) == b'\1'
                and read(symbols['_lifetime'], 8) == struct.pack('<4h', 180, 1, -1, 8),
                'Message queue')


def check_timer_and_peers(cpu, test, symbols, regs, word, handle):
    from unicorn import UC_HOOK_CODE

    read, write = cpu.mem_read, cpu.mem_write
    timer, clock = symbols['_timer_handle'], symbols['_totalclock']
    log = []

    def record(cpu, address, size, name):
        a, d, b, c = map(cpu.reg_read, regs)
        if name == 'TS_ScheduleTask':
            log.append((name, a, d, b, c))
            cpu.reg_write(regs[0], handle)
        elif name == 'TS_Terminate':
            log.append((name, a))
        elif name == 'getpackets':
            write(clock, struct.pack('<I', (word(clock) + 1) & 0xffffffff))
        elif name == 'sendpacket':
            require(d == symbols['_packbuf'] and b == 1 and read(d, 1) == b'\x7f',
                    'Leave packet payload')
            log.append(a)
        else:
            log.append((name, word(timer)))

    for name in ('TS_ScheduleTask', 'TS_Dispatch', 'TS_Terminate', 'TS_Shutdown',
                 'getpackets', 'sendpacket'):
        address = symbols[name + '_']
        write(address, b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, record, name, address, address)

    test('start_game_timer', (), [])
    write(clock, b'\xff' * 4)
    test('advance_clock_counter', (handle,), [])
    require(word(clock) == 0, 'Clock wrap')
    test('stop_game_timer', (), [])
    test('stop_game_timer', (), [])
    require(log == [('TS_ScheduleTask', symbols['advance_clock_counter_'], 120, 1, 0),
                    ('TS_Dispatch', handle), ('TS_Terminate', handle),
                    ('TS_Shutdown', 0), ('TS_Shutdown', 0)], 'Timer lifecycle')

    write(symbols['_myconnectindex'], struct.pack('<h', 1))
    write(symbols['_connecthead'], struct.pack('<h', 2))
    write(symbols['_connectpoint2'], struct.pack('<3h', -1, 0, 1))
    for escape, ticks in ((False, 32), (True, 4)):
        log.clear()
        write(symbols['_escape_pressed'], bytes([escape]))
        write(symbols['_ready2send'], b'\1')
        write(clock, struct.pack('<i', -2))
        test('leave_session', (), [])
        require(log == ([] if escape else [2, 0] * 8)
                and read(symbols['_ready2send'], 1) == b'\0' and word(clock) == ticks - 2,
                'Peer order, clock or escape')


def check_session(cpu, test, symbols, regs, word, buf):
    """Use compiled keyboard and text code. Confine all DOS effects to hooks."""
    from unicorn import UC_HOOK_CODE, UC_HOOK_INTR

    read, write = cpu.mem_read, cpu.mem_write
    write(symbols['_tile_width'] + 2 * 1025, struct.pack('<h', 10))
    write(symbols['_totalclock'], struct.pack('<I', 8))
    write(symbols['_sintable'] + 2 * 128, bytes(2))

    def edit(keys, mode, limit, expected, result, sprites=()):
        write(buf, bytes(48))
        write(symbols['_inputloc'], bytes(2))
        write(symbols['_Keyhead'], struct.pack('<I', 255))
        write(symbols['_Keytail'], struct.pack('<I', (255 + len(keys)) & 255))
        for i, key in enumerate(keys):
            write(symbols['_KeyboardQueue'] + ((255 + i) & 255), bytes([key]))
        value = test('strget', (10, 8, buf, limit, mode), sprites)
        require(value & 65535 == result & 65535 and read(buf, len(expected) + 1) == expected + b'\0'
                and read(symbols['_inputloc'], 2) == struct.pack('<h', len(expected)),
                'Input length, case or return')

    edit(b'\x08a\x08b\rc', 1, 30, b'B', 1)
    edit(b'x\x1b', 1, 30, b'X', -1)
    edit(b'\0\x01a\0\x68', 1, 30, b'A', 1)
    edit(b'a' * 32 + b'\r', 1, 30, b'A' * 30, 1)
    edit(b'b' * 21, 999, 19, b'B' * 19, 0)
    glyph = (10 << 16, 8 << 16, 32768, 0, 1025, 1, 0, 26, 0, 0, 639, 479)

    def cursor(x):
        return (x << 16, 12 << 16, 32768, 0, 2814, 4, 0, 10, 0, 0, 639, 479)

    edit(b'a', 1, 30, b'A', 0, [glyph, cursor(23)])
    edit(b'a' * 40, 998, 40, b'A' * 40, 0, [cursor(18)])

    log = []

    def intercept(cpu, address, size, name):
        a, d, b, _ = map(cpu.reg_read, regs)
        if name == 'kopen4load':
            require(a == symbols['_bin_name'] and d == 1, 'Text screen name')
            cpu.reg_write(regs[0], handle & 0xffffffff)
        elif name == 'kread':
            require((a, d, b) == (handle, 0xb8000, 4000), 'Text mode destination')
        elif name == 'kclose':
            require(a == handle, 'Text screen handle')
        elif name == 'unlink':
            require(a == symbols['_temp_name'], 'Temporary name')
        elif name == 'close_file':
            require(a == buf, 'Replay stream')
        elif name == 'exit_program':
            require(a == 0, 'Exit status')
        log.append(name)

    def bios(cpu, number, data):
        require(number == 0x10 and cpu.reg_read(regs[0]) == 3, 'BIOS video mode')
        log.append('mode3')

    cpu.hook_add(UC_HOOK_INTR, bios)
    for name in ('kopen4load', 'kread', 'kclose', 'uninitmultiplayers', 'closedemowrite',
                 'close_file', 'Shutdown', 'uninitgroupfile', 'unlink', 'exit_program'):
        address = symbols[name + '_']
        write(address, b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, intercept, name, address, address)
    for handle in (-1, 7):
        log.clear()
        test('binscreen', (), [])
        require(log == ['kopen4load'] + ([] if handle == -1 else ['kread', 'kclose']),
                'Text screen reads')
    write(symbols['_myconnectindex'], bytes(2))
    write(symbols['_frecfilep'], struct.pack('<I', buf))
    for mode, actions in enumerate(([], ['closedemowrite'], ['close_file'])):
        log.clear()
        write(symbols['_numplayers'], struct.pack('<h', 1 + int(mode != 0)))
        write(symbols['_recstat'], struct.pack('<I', mode))
        write(symbols['_escape_pressed'], b'\1')
        write(symbols['_ps'] + 997, bytes(4))
        write(buf, b'x\0' if mode else b'\0')
        test('gameexit', (buf,), [])
        require(log == (['uninitmultiplayers'] if mode else []) + actions
                + ['Shutdown', 'mode3', 'uninitgroupfile', 'unlink', 'exit_program']
                and word(symbols['_ps'] + 997) == (symbols['_palette'] if mode else 0),
                'Exit order or palette')


def check_clouds(test, symbols, read, write):
    write(symbols['_screenpeek'], struct.pack('<h', 1))
    write(symbols['_ps'] + 1014 + 664, struct.pack('<h', 2047))
    write(symbols['_sintable'] + 2 * 511, struct.pack('<h', 1024))
    write(symbols['_sintable'] + 2 * 2047, struct.pack('<h', -512))
    write(symbols['_numclouds'], struct.pack('<h', 1))
    write(symbols['_clouds'], struct.pack('<h', 3))
    pan = symbols['_sector'] + 3 * 40 + 22
    for now, update in ((92, True), (93, False), (100, False), (101, True)):
        write(symbols['_cloudtotalclock'], struct.pack('<I', 100))
        write(symbols['_totalclock'], struct.pack('<I', now))
        write(symbols['_cloudx'], struct.pack('<h', 32767))
        write(symbols['_cloudy'], bytes(2))
        write(pan, b'xy')
        test('moveclouds', (), [])
        require(read(symbols['_cloudtotalclock'], 4) == struct.pack('<I', now + 6 if update else 100)
                and read(symbols['_cloudx'], 2) == struct.pack('<h', -32767 if update else 32767)
                and read(symbols['_cloudy'], 2) == struct.pack('<h', -1 if update else 0)
                and read(pan, 2) == (b'\0\xff' if update else b'xy'), 'Cloud clock or panning')


def check_quotes(cpu, test, symbols, regs, word):
    from unicorn import UC_HOOK_CODE

    read, write = cpu.mem_read, cpu.mem_write
    player = symbols['_ps'] + 1014
    text = symbols['_text_changed']
    status = symbols['_status_changed']
    for active, timer, old, new, accepted in (
            (0, 5, 9, 26, False), (2, 2, 13, 98, False), (1, 1, 115, 2, False),
            (1, 100, 116, 24, False), (1, 0, 115, 26, True), (1, 2, 115, 116, True),
            (1, 2, 116, 115, True), (1, 8, 26, 26, True), (1, 8, 44, 44, True)):
        write(symbols['_fta_on'], struct.pack('<i', active))
        write(player + 812, struct.pack('<hh', timer, old))
        write(text, b'\0')
        write(status, b'\0')
        test('FTA', (new, player), [])
        changed = bytes([accepted and (old != new or new == 26)])
        expected = (100, new) if accepted else (timer, old)
        require(read(player + 812, 4) == struct.pack('<hh', *expected)
                and read(text, 1) == read(status, 1) == changed, 'Quote priority or redraw')

    def glyph(y, flags):
        return (158 << 16, y << 16, 32768, 0, 1025, 0, 0, flags, 0, 0, 639, 479)

    write(symbols['_myconnectindex'], struct.pack('<h', 1))
    write(symbols['_screenpeek'], struct.pack('<h', 0))
    write(symbols['_tile_width'] + 2 * 1025, struct.pack('<h', 10))
    write(symbols['_multimode'], struct.pack('<i', 2))
    write(symbols['_screen_size'], struct.pack('<i', 1))
    write(symbols['_coop'], bytes(4))
    write(symbols['_quotebot'], struct.pack('<i', 193))
    write(symbols['_quotebotgoal'], struct.pack('<i', 196))
    write(player + 930, b'\x10')
    write(symbols['_lifetime'], struct.pack('<4h', 5, 3, 2, 0))
    for i in range(4):
        write(symbols['_messages'] + 128 * i, b'A\0')
    chat = [glyph(155, 26), glyph(147, 27), glyph(139, 59)]
    for peer, y in ((3, 8), (4, 16), (8, 16), (9, 24), (12, 24), (13, 32)):
        write(symbols['_connecthead'], struct.pack('<h', 0))
        write(symbols['_connectpoint2'], struct.pack('<h', peer))
        write(symbols['_connectpoint2'] + 2 * peer, struct.pack('<h', -1))
        for quote in (10, 115, 116):
            write(symbols['_fta_quotes'] + 64 * quote, b'A\0')
            for timer, flags in ((5, 26), (4, 27), (2, 59), (1, None)):
                write(symbols['_ps'] + 812, struct.pack('<hh', timer, quote))
                extra = [] if not flags else [glyph(y if quote == 10 else 127, flags)]
                test('operatefta', (), chat + extra)
                require(word(symbols['_quotebot']) == 155 and word(symbols['_quotebotgoal']) == 147,
                        'Typing offset or bottom limit')

    # Keep the actual queue flush, key check and shared return. Inject a
    # key into the empty queue on a chosen tick, or let the time run out.
    log = []
    clock = symbols['_totalclock']
    head, tail = symbols['_Keyhead'], symbols['_Keytail']

    def record(cpu, address, size, name):
        if name == 'KB_KeyWaiting':
            require(word(head) == word(tail) == 0, 'Queue was not flushed')
            if word(clock) == key:
                write(tail, struct.pack('<I', 1))
        elif name == 'palto':
            a, d, b, c = map(cpu.reg_read, regs)
            require((a | d | b) & 255 == 0, 'Fade colour')
            log.append(c)
        elif name == 'setview':
            log.append(tuple(map(cpu.reg_read, regs)))
        else:
            if name == 'clearview':
                require(cpu.reg_read(regs[0]) == 0, 'Clear colour')
            log.append(name)

    for name in ('setview', 'flushperms', 'palto', 'clearview', 'nextpage', 'KB_KeyWaiting'):
        address = symbols[name + '_']
        if name != 'KB_KeyWaiting':
            write(address, b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, record, name, address, address)
    for key in (0, 4, None):
        log.clear()
        write(tail, struct.pack('<I', 7))
        write(player + 997, bytes(4))
        test('showtwoscreens', (), [(0, 0, 65536, 0, 2500, 0, 0, 90, 0, 0, 639, 479)])
        require(log == [(0, 0, 639, 479), 'flushperms', *range(0, 64, 7), 'clearview',
                        'nextpage', *range(63, 0, -7)]
                and word(player + 997) == symbols['_palette']
                and word(clock) == (2400 if key is None else key), 'Screen sequence or timeout')


def check_sync(cpu, test, symbols, regs, word):
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_ESP

    write, read = cpu.mem_write, cpu.mem_read
    tail, heads = symbols['_syncvaltottail'], symbols['_syncvalhead']
    peers, samples = symbols['_connectpoint2'], symbols['_syncval']
    status, missed = symbols['_syncstat'], symbols['_syncstate']
    warnings = []

    def record(cpu, address, size, data):
        x, y, colour, bg = map(cpu.reg_read, regs)
        stack = cpu.reg_read(UC_X86_REG_ESP)
        require((x, colour, bg, word(stack + 8)) == (4, 31, 0, 0), 'Warning format')
        warnings.append((y, word(stack + 4)))

    address = symbols['printext256_']
    write(address, b'\xc2\x08\0')
    cpu.hook_add(UC_HOOK_CODE, record, None, address, address)
    lost = [(130, symbols['_sync_lost']), (138, symbols['_sync_help'])]
    packet = [(160, symbols['_missed_packet']), (138, symbols['_packet_help'])]

    def sync(index, bad, messages):
        warnings.clear()
        test('checksync', (), [])
        require(word(tail) == index and read(status, 1) == bytes([bad])
                and warnings == messages, 'Sync tail, flags or diagnostic text')

    # The head player is slot 1. A disagreement just before wrap remains
    # visible after the matching sample at zero, until more data arrives.
    write(symbols['_connecthead'], struct.pack('<h', 1))
    write(peers, struct.pack('<hh', -1, 0))
    write(heads, struct.pack('<II', 1, 2))
    write(tail, b'\xff' * 4)
    write(samples + 255, b'\x19')
    write(samples + 511, b'\x20')
    write(missed, b'\1')
    sync(1, 1, lost + packet)
    write(missed, b'\0')
    sync(1, 1, lost)
    write(heads, struct.pack('<I', 2))
    sync(2, 0, [])
    write(peers + 2, struct.pack('<h', -1))
    write(status, b'\1')
    write(missed, b'\1')
    sync(2, 0, packet)


def check(target, objects, sections, rows, build, manifest):
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn import x86_const as x86
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX,
                                   UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP,
                                   UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_EDI)

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    for size, base, *_ in objects:
        cpu.mem_map(base, (size + 4095) & ~4095)
    arena = (max(base + size for size, base, *_ in objects) + 4095) & ~4095
    cpu.mem_map(arena, 0x4000)
    # As in Fate-RE's CRT checks, make SS explicitly 32-bit for POP ES
    # in strlen. Give ES a distinct flat selector to test its restoration.
    flat = 0x00cf92000000ffff
    cpu.mem_write(arena, struct.pack('<4Q', 0, 0x00cf9a000000ffff, flat, flat))
    cpu.reg_write(x86.UC_X86_REG_GDTR, (0, arena, 31, 0))
    cpu.reg_write(x86.UC_X86_REG_DS, 0x10)
    cpu.reg_write(x86.UC_X86_REG_SS, 0x10)
    cpu.reg_write(x86.UC_X86_REG_ES, 0x18)
    stack, end = arena + 0x2000, arena + 0x3000
    symbols = link(cpu, rows, target, sections, objects, build, manifest)
    regs = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
    saved = (UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)
    read, write, reg = cpu.mem_read, cpu.mem_write, cpu.reg_read
    clip = (4, 8, 308, 195)
    names = ('_window_x1', '_window_y1', '_window_x2', '_window_y2', '_xdim', '_ydim')
    for key, value in zip(names, clip + (640, 480)):
        write(symbols[key], struct.pack('<I', value))
    write(symbols['_decimal_fmt'], b'%ld\0')
    write(symbols['_score_format'], b'%d\0')
    drawn = []
    formatted = []
    labels = []

    def word(p):
        return int.from_bytes(read(p, 4), 'little')

    # Use the compiled integer formatter, strlen, sprintf adapter and
    # absolute value routine. Observe the rendering and decimal backend.
    def external(cpu, address, size, name):
        args = tuple(map(reg, regs))
        if name == 'format_engine_':
            buf, fmt, cursor, writer = args
            score = buf == symbols['_score_text']
            require(fmt == symbols['_score_format' if score else '_decimal_fmt']
                    and writer == symbols['sprintf_putc_'],
                    'Unexpected sprintf arguments')
            if not formatted and not score:
                require(read(buf, 80) == bytes(80), 'Missing zero initializer')
            n = struct.unpack('<i', read(word(cursor), 4))[0]
            formatted.append(n)
            text = str(n).encode('ascii')
            write(buf, text)
            cpu.reg_write(UC_X86_REG_EAX, len(text))
        elif name == 'mini_text_':
            x, y, buf, color = args
            text = bytes(read(buf, 32)).split(b'\0')[0]
            labels.append((x, y, text, color, word(reg(UC_X86_REG_ESP) + 4)))
        else:
            drawn.append(args + struct.unpack('<8I', read(reg(UC_X86_REG_ESP) + 4, 32)))
            for r in regs:
                cpu.reg_write(r, 0xbadf00d)

    for name, pop in (('format_engine_', 0), ('rotatesprite_', 32), ('mini_text_', None)):
        address = symbols[name]
        # Observe calls to mini_text and allow the compiled routine to draw each glyph.
        if pop is not None:
            write(address, struct.pack('<BH', 0xc2, pop))
        cpu.hook_add(UC_HOOK_CODE, external, name, address, address)

    state = cpu.context_save()
    calls = 0

    def test(name, args, expected, numbers=(), captions=()):
        nonlocal calls
        drawn.clear()
        formatted.clear()
        labels.clear()
        cpu.context_restore(state)
        write(stack - 256, b'\xcd' * 256)
        write(stack, struct.pack('<I', end) + b''.join(struct.pack('<I', n & 0xffffffff)
                                                       for n in args[4:]))
        cpu.reg_write(UC_X86_REG_ESP, stack)
        for r, v in zip(regs, args):
            cpu.reg_write(r, v & 0xffffffff)
        for i, r in enumerate(saved):
            cpu.reg_write(r, 0x57210 + i)
        # The full timeout runs 2,401 real keyboard polls plus 2,400 packet calls.
        budget = 50000 if name == 'showtwoscreens' else 30000
        cpu.emu_start(symbols[name + '_'], end, count=budget)
        require(reg(x86.UC_X86_REG_ES) == 0x18, 'ES was not restored by ' + name)
        require(reg(UC_X86_REG_EIP) == end and reg(UC_X86_REG_ESP) == stack + 4 * max(1, len(args) - 3)
                and all(reg(r) == 0x57210 + i for i, r in enumerate(saved)), 'ABI ' + name)
        require(tuple(formatted) == numbers, f'{name}{args} formatted {formatted}')
        require(tuple(labels) == captions, f'{name}{args} text {labels}')
        require(drawn == [tuple(v & 0xffffffff for v in d) for d in expected],
                f'{name}{args} drew {drawn}')
        calls += 1
        return reg(UC_X86_REG_EAX)

    for flags in range(256):
        x, y = 257 * flags - 50000, 10000 - flags * 96
        tile, shade, pal = 257 * flags - 32768, flags - 128, 255 - flags
        player, sector = flags % 16, flags * 3 + 75
        write(symbols['_my_index'], struct.pack('<h', player))
        write(symbols['_player_sectors'] + player * 1014, struct.pack('<h', sector))
        write(symbols['_sectors'] + sector * 40 + 29, bytes([pal]))

        def tile_call(zoom, palette):
            return (x << 16, y << 16, zoom, 1024 if flags & 4 else 0,
                    tile, shade, palette, flags | 2, *clip)

        args = (x, y, tile, shade, flags)
        test('draw_pal_tile', args + (flags,), [tile_call(65536, flags)])
        test('draw_sprite_tile', args, [tile_call(65536, pal)])
        for scale in (-32768, -999, -3, -2, -1, 0, 1, 2, 3, 999, 32767):
            zoom = scale << 16 if scale >= 0 else 65536 // -scale
            test('draw_scaled_tile', args + (scale,), [tile_call(zoom, pal)])

    def panel(x, tile, shade, pal=0, flags=138, y=97):
        return (x << 16, y << 16, 65536, 0, tile, shade, pal, flags, 0, 0, 639, 479)

    for n in range(256):
        text = str(n)
        digits = [panel(6 - 4 * len(text) + i * 4, 3010 + int(ch), 255 - n, flags=n)
                  for i, ch in enumerate(text)]
        test('draw_inventory_count', (-2, 97, n, 255 - n, n), digits, (n,))

    def weapon_row(width, weapon, a, b, shade, x=0, y=97):
        def tile(dx, pic, tint, pal=0):
            return panel(x + dx, pic, tint, pal, y=y)

        expected = [tile(-7, 3011 + weapon, shade - 10, 7),
                    tile(-3 if width == 2 else -4, 3020, shade),
                    tile(9 if width == 2 else 13, 3021, shade)]
        numbers = (min(a, 99), min(b, 99)) if width == 2 else (a, b)
        for side, value in enumerate(numbers):
            count = min(width, 1 + (value > 9) + (value > 99))
            start = (width - count) * 4
            if side:
                start = 13 if width == 2 else (25 if count == 1 else 17)
            for i, ch in enumerate(str(value)[:count]):
                expected.append(tile(start + 4 * i, 3010 + ord(ch) - 48, shade))
        return expected, numbers

    bounds = (-2147483648, -1, 0, 9, 10, 99, 100, 999, 1000, 2147483647)
    for width, name in ((2, 'draw_weapon_pair'), (3, 'draw_weapon_triple')):
        for a in bounds:
            for b in bounds:
                for shade, weapon in ((0, -1 if width == 2 else 255), (255, 8)):
                    test(name, (weapon, 0, 97, a, b, shade), *weapon_row(width, weapon, a, b, shade))

    # Run through the real counter entries. The updated game stacks four
    # counters at the top-left and ignores five more slot masks.
    updated = target == 'update'
    slots = (6, 5, 1, 4, 3, 14, 15, 16, 17) if updated else (5, 4, 1, 3, 2, 11, 12, 13, 14)
    masks = (4, 8, 16, 32, 64, 128, 256, 512, 65536)
    player = arena + 0x100
    maxima = [100 + j for j in range(20)]
    write(symbols['_max_ammo'], struct.pack('<20i', *maxima))
    for current in range(20):
        ammo = [(j * 13 + current) % 128 for j in range(20)]
        if current % 2:
            ammo[slots[4]] = 0
        owned = bytes((j + current) % 3 != 1 for j in range(20))
        write(player + 678, struct.pack('<20h', *ammo))
        write(player + 786, struct.pack('<h', current))
        write(player + 979, owned)
        for subweapon in (32767, -32768):
            write(player + 676, struct.pack('<h', subweapon))
            for mask in (0, *masks, 0xffff, 0xffffffff):
                expected, numbers = [], []
                for i, slot in enumerate(slots):
                    if not (updated and i < 6 or mask & masks[i]):
                        continue
                    column, row = divmod(i, 3)
                    x = (0, 39, 70)[column]
                    y = 97 + 6 * row
                    if mask != 0xffffffff and not (updated and i == 0):
                        left = (96, 135, 166)[column]
                        right = left + (12 if column == 0 else 8)
                        top = 178 + row * 6
                        expected.append((0, 166 << 16, 65536, 0, 2462, 4, 0, 218,
                                         left * 2, top * 480 // 200, right * 2 - 1,
                                         (top + 6) * 480 // 200 - 1))
                    for index in ((7, 8, 2, 6) if updated and i == 0 else (slot,)):
                        j = slots[5] + 5 if i == 5 and subweapon < 0 else index
                        dim = i != 0 and (not owned[j] or (i == 4 and not ammo[j]))
                        emphasis = 20 if i == 0 else 19 if i in (3, 4) else 18
                        shade = (12 + 9 * dim - emphasis * (current == j)) & 255
                        tiles, values = weapon_row(3 if not column else 2, -1 if i == 8 else index,
                                                   ammo[j], maxima[j], shade, x, y)
                        expected.extend(tiles)
                        numbers.extend(values)
                test('draw_weapon_amounts', (player, 0, 97, mask), expected, tuple(numbers))

    # Width is measured using the minus sign as well as every decimal digit.
    advances = {ch: i + 2 for i, ch in enumerate('-0123456789')}
    for ch, advance in advances.items():
        pic = 2472 + ord(ch) - 48
        write(symbols['_tile_width'] + 2 * pic, struct.pack('<h', advance - 1))
    for n in (*bounds, -1000000000, 1234567890):
        text = str(n)
        x = 3 - sum(advances[ch] for ch in text) // 2
        expected = []
        for ch in text:
            expected.append(panel(x, 2472 + ord(ch) - 48, 219, flags=129))
            x += advances[ch]
        test('draw_digital_number', (3, 97, n, 219, 129), expected)

    icons = ((826, 2460, 0, 0), (906, 2469, 1, 0), (796, 2470, 2, 0),
             (904, 2467, 0, 0), (852, 2461, 0, 0), (902, 2468, 0, 0), (924, 2463, 0, -1))
    for mask in range(128):
        for i, (offset, *_) in enumerate(icons):
            amount = 1 if mask & (1 << i) else -(i % 2)
            write(player + offset, struct.pack('<h', amount))
        for size, players, adjust, y in ((3, 1, 0, 172), (4, 1, 65, 172),
                                         (4, 2, 56, 172), (5, 2, 0, 154)):
            write(symbols['_screen_size'], struct.pack('<I', size))
            write(symbols['_multimode'], struct.pack('<I', players))
            for selected in (0, 1 + mask % 7):
                write(player + 969, bytes([selected]))
                x = 160 - 11 * mask.bit_count() + adjust
                expected = []
                for i, (_, pic, dx, dy) in enumerate(icons):
                    if mask & (1 << i):
                        expected.append(((x + dx) << 16, (y + dy) << 16, 65536, 0,
                                         pic, 0, 0, 18, *clip))
                        if selected == i + 1:
                            expected.append(((x + 20) << 16, (y + 19) << 16, 65536, 1024,
                                             20, -32, 0, 18, *clip))
                        x += 22
                test('draw_inventory', (player,), expected)

    # The highest connected index sets the number of rows, independently
    # of the list length. Sprite and player indices are deliberately distinct.
    for order in ([], [0], [3, 1], [4], [8, 7, 2], [15, 0, 10], list(range(16))):
        write(symbols['_connecthead'], struct.pack('<h', order[0] if order else -1))
        captions, points = [], []
        for i, following in zip(order, order[1:] + [-1]):
            write(symbols['_connectpoint2'] + 2 * i, struct.pack('<h', following))
            base = symbols['_player_sectors'] + 1014 * i
            sprite, color = 70 - i, 255 - i
            write(base + 162, struct.pack('<h', sprite))
            write(base + 44, struct.pack('<hh', 4 * i - 17, i))
            write(symbols['_sprite_palettes'] + 44 * sprite, bytes([color]))
            label = f'P{i}'.encode()
            write(symbols['_player_names'] + i * 32, label + b'\0')
            x, y = 73 * (i % 4), 2 + 8 * (i // 4)
            points.append(3 * i - 17)
            captions.append((x + 21, y, label, color, 154))
            captions.append((x + 67, y, str(points[-1]).encode(), color, 154))
        bars = [(319 if i else 0, (8 * i) << 16, 65600, 0, 2465, 0, 0, 218, 0, 0, 639, 479)
                for i in range(1 + max(order, default=0) // 4)]
        for x, y, text, color, flags in captions:
            for glyph in text:
                bars.append((x << 16, y << 16, 65536, 0, 1025 + glyph - 33, 0, color, flags,
                             0, 0, 639, 479))
                x += 4
        test('draw_frag_bar', (), bars, tuple(points), tuple(captions))
    check_display(test, symbols, read, write, arena + 0x400)
    check_timer_and_peers(cpu, test, symbols, regs, word, arena + 0x500)
    check_session(cpu, test, symbols, regs, word, arena + 0x400)
    check_clouds(test, symbols, read, write)
    check_quotes(cpu, test, symbols, regs, word)
    check_sync(cpu, test, symbols, regs, word)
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
    manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
    sources = {'game/drawtile', 'game/hudtiles', 'game/hudammo', 'game/hudindic',
               'game/quotes', 'game/netsync', 'game/keyboard', 'game/session', 'game/clouds',
               'game/display', 'runtime/strfmt', 'runtime/ltoa', 'runtime/rtstrlen',
               'runtime/strcpy', 'runtime/crtupper'}
    for target, info in versions.items():
        rows = [r for r in registrations() if target in r['targets'] and r['source'] in sources]
        require(len(rows) == len(sources) and {r['source'] for r in rows} == sources,
                'Missing or ambiguous HUD or CRT unit')
        calls = check(target, info['objects'], layout[target], rows, args.build, manifest)
        print(target, calls, 'calls passed')


if __name__ == '__main__':
    main()
