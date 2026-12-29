"""Optional CPU regressions for an already qualified Build engine object.

Use synthetic maps and in-memory callbacks. No game assets or DOS services.
"""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import struct
import sys

from link_omf import INPUTS, link_section, load_module
from probe_visibility_capacity import make_corridor
from qualify_shared_engine import ORIGINAL, compare


def require(ok, label):
    if not ok:
        raise ValueError(label)


def slope_and_projection_cases(cpu, names, call, set_map, scratch):
    """Exercise wrapped coordinates, DOS slope units and the eight-column interpolator."""
    def put(name, value, offset=0, fmt='i'):
        cpu.mem_write(names['_' + name] + offset, struct.pack('<' + fmt, value))

    call('initksqrt')
    for shift in (0, 0x7ffffff9, 0xfffffffe):
        set_map(1, 512, shift)
        for side, name, z in ((0, 'ceil', -4096), (1, 'flor', 4096)):
            call('align' + name + 'slope', 0, shift + 256, 512, z + (2*side-1)*128)
        require(struct.unpack('<HH', cpu.mem_read(names['_sector'] + 12, 4)) == (2, 2),
                'Slope flags')
        for y in (-1024, -4, 0, 256, 512):
            x = shift + 512
            expected = (-4096 - y//4, 4096 + y//4)
            require(call('getceilzofslope', 0, x, y) == (expected[0] & 0xffffffff)
                    and call('getflorzofslope', 0, x, y) == expected[1], 'Individual heights')
            call('getzsofslope', 0, x, y, scratch, scratch+4)
            require(struct.unpack('<ii', cpu.mem_read(scratch, 8)) == expected, 'Combined heights')
        call('alignceilslope', 0, shift, 512, -4096)
        call('alignflorslope', 0, shift, 512, 4096)
        require(cpu.mem_read(names['_sector'] + 12, 4) == bytes(4), 'Flattened slopes')
        # The segment form excludes its far endpoint. The ray extends past it.
        output = (scratch, scratch+4, scratch+8)
        for offset in (512, 1024):
            across = (shift+offset, 0, shift+offset, 1024)
            for routine in ('lintersect', 'rintersect'):
                end = (1024, 0) if routine == 'rintersect' else (shift+1024, 256)
                vector = (shift, 256, 0, *end, 64)
                cpu.mem_write(scratch, b'\xcc'*12)
                hit = call(routine, *vector, *across, *output)
                expected = routine == 'rintersect' or offset < 1024
                require(hit == expected, 'Ray versus segment endpoint')
                point = struct.pack('<Iii', (shift+offset) & 0xffffffff, 256, offset//16)
                require(cpu.mem_read(scratch, 12) == (point if expected else b'\xcc'*12),
                        'Intersection fraction')

    set_map(1, 512)
    table = b''.join(struct.pack('<I', (2048 << 30)//(2048+i)) for i in range(2048))
    cpu.mem_write(names['_reciptable'], table)
    for name, value in [('xb1', 2), ('xb2', 9), ('yb1', 65536), ('yb2', 65536),
                        ('xdimen', 320), ('ydimen', 200), ('globalhoriz', 100),
                        ('globaluclip', -(1 << 23)), ('globaldclip', 1 << 23),
                        ('globalposx', 512), ('globalposy', 512), ('globalposz', 0),
                        ('xdimenscale', 65536)]:
        put(name, value)

    def columns(routine, args, mask, values):
        cpu.mem_write(scratch, b'\xcc'*24)
        result = call(routine, scratch, 0, *args)
        require(result == mask, 'Projection clip mask')
        require(cpu.mem_read(scratch, 24) == b'\xcc'*4 + struct.pack('<8h', *values) + b'\xcc'*4,
                'Projected columns and guard words')

    for z, mask, height in [(-8192, 3, 0), (-1024, 0, 68), (0, 0, 100),
                            (1024, 0, 132), (8192, 12, 200)]:
        columns('owallmost', (z,), mask, [height]*8)
    put('globaluclip', -(100 << 16))
    put('globaldclip', 100 << 16)
    put('yb1', 32768)
    columns('owallmost', (-2400,), 1, [0, 0, 0, 0, 0, 6, 12, 18])
    columns('owallmost', (2400,), 4, [200, 200, 200, 200, 200, 193, 187, 181])
    put('yb1', 65536)
    put('yb2', 32768)
    columns('owallmost', (-2400,), 2, [25, 16, 8, 0, 0, 0, 0, 0])
    columns('owallmost', (2400,), 8, [175, 183, 191, 200, 200, 200, 200, 200])
    put('yb2', 65536)
    put('sector', 1024, 8)
    columns('wallmost', (0, 1), 0, [132]*8)
    put('thewall', 1, fmt='h')
    put('sector', 2, 14, 'h')
    put('sector', 256, 26, 'h')
    columns('wallmost', (0, 1), 0, range(132, 164, 4))
    put('globaldclip', 48 << 16)
    columns('wallmost', (0, 1), 8, [132, 136, 140, 144, 200, 200, 200, 200])
    put('globaluclip', -(48 << 16))
    put('sector', -1024, 4)
    put('sector', 2, 12, 'h')
    put('sector', -256, 18, 'h')
    columns('wallmost', (0, 0), 2, [68, 64, 60, 56, 0, 0, 0, 0])

    # At constant depth the texture advances 8/5 texels per screen column.
    # Check the 4/2/1 interpolation tails and both directions independently.
    for name, value in [('halfxdimen', 160), ('xdimscale', 65536), ('rx1', -8192),
                        ('rx2', 8192), ('ry1', 65536), ('ry2', 65536), ('xb1', 156)]:
        put(name, value)
    put('wall', 8, 22, 'B')
    for width in range(1, 10):
        put('xb2', 155 + width)
        for flip in (0, 8):
            put('wall', flip, 14, 'h')
            for buf in ('_lwall', '_swall'):
                cpu.mem_write(names[buf]+155*4, b'\xcc'*(4*(width+2)))
            call('prepwall', 0, names['_wall'])
            texture = [(x-140)*8//5 for x in range(156, 156+width)]
            if flip:
                texture = [63-x for x in texture]
            for buf, expected in (('_lwall', texture), ('_swall', [8192]*width)):
                block = struct.pack('<' + 'i'*width, *expected)
                require(cpu.mem_read(names[buf]+155*4, len(block)+8) == b'\xcc'*4 + block + b'\xcc'*4,
                        f'Texture span {buf} width={width} flip={flip}')

    for shift in (0, 0x7ffffff9, 0xfffffffe):
        set_map(1, 512, shift)
        put('globalposx', (shift+512) & 0xffffffff, fmt='I')
        put('thewall', 0, fmt='h')
        put('thewall', 2, 2, 'h')
        require(call('wallfront', 0, 0) == 0xffffffff, 'Coincident walls')
        put('sprite', (shift+512) & 0xffffffff, fmt='I')
        for y in (-128, 128):
            put('globalposy', y)
            put('sprite', y, 4)
            require(call('wallfront', 0, 1) == (y > 0)
                    and call('spritewallfront', names['_sprite'], 0) == (y > 0), 'Wall side')


def clip_limits(cpu, names, call, set_map, scratch):
    """Isolate the last in-range and first overflowing native writes."""
    lines, owners = names['_clipit'], names['_clipobjectval']
    require(names['_hitwalls'] == lines + 512*16 and names['_permfifo'] == lines + 512*16 + 8
            and names['_colhead'] == owners + 512*2, 'Unverified clipping array adjacency')
    for n in (255, 256, 257):
        set_map(1, 2048)
        sprites = bytearray(44*n)
        for i in range(n):
            struct.pack_into('<iiiHh', sprites, 44*i, 1920, 2176, 0, 1, 0)
        cpu.mem_write(names['_sprite'], bytes(sprites))
        cpu.mem_write(names['_headspritesect'], bytes(2))
        cpu.mem_write(names['_nextspritesect'], struct.pack('<' + 'h'*n, *range(1, n), -1))
        cpu.mem_write(lines, b'\xcc' * (515*16))
        cpu.mem_write(owners, b'\xcc' * (515*2))
        cpu.mem_write(scratch, struct.pack('<4i', 2048, 2048, 0, 0))
        result = call('clipmove', scratch, scratch+4, scratch+8, scratch+12,
                      8 << 14, 0, 32, 64, 64, 0x10001)
        require(result == 0 and struct.unpack('<4i', cpu.mem_read(scratch, 16)) == (2056, 2048, 0, 0),
                'Clear move among sprites')
        count = struct.unpack('<h', cpu.mem_read(names['_clipnum'], 2))[0]
        require(count == 2*n, f'Clip count {count} for {n}')
        pair = struct.pack('<8i', 1888, 2144, 1888, 2208, 1952, 2144, 1888, 2144)
        require(cpu.mem_read(lines, 16*(count+1)) == pair*n + b'\xcc'*16, 'Clip coordinates')
        tags = b''.join(struct.pack('<H', 49152+i)*2 for i in range(n))
        require(cpu.mem_read(owners, 2*(count+1)) == tags + b'\xcc'*2, 'Clip owners')


def board_and_view_cases(cpu, names, call, set_map, scratch):
    """Exercise the real engine, substituting only the external file and pitch APIs."""
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ESP

    def address(name, offset=0):
        return names['_' + name] + offset

    def put(name, x, fmt='i', offset=0):
        cpu.mem_write(address(name, offset), struct.pack('<' + fmt, x))

    def get(name, fmt='i', offset=0):
        sample = struct.Struct('<' + fmt)
        return sample.unpack(cpu.mem_read(address(name, offset), sample.size))[0]

    # The PowerSlave-RE btest.c fixtures (6dd1289) suggested the ordering
    # and view checks. EPB uses a v7 map and a different view stack.
    filename = scratch + 256
    points = [scratch + 4*i for i in range(5)]
    pos = struct.pack('<iiih2xh', 3, 1, 2048, 370, 0)
    file = bytearray()
    reads, writes, events, strides = [], [], [], []
    cursor = 0
    handle = 17

    def dispatch(machine, pc, size, api):
        nonlocal cursor
        a, d, b, sp = (machine.reg_read(r) for r in
                       (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ESP))
        result = 0
        if api == 'strlen':
            require(a == filename, 'Map name address')
            result = bytes(machine.mem_read(a, 64)).index(0)
        elif api == 'open':
            path, flags, mode = struct.unpack('<III', machine.mem_read(sp + 4, 12))
            require((path, flags, mode) == (filename, 0x261, 0x80), 'Save open ABI')
            result = handle if machine.mem_read(path, 1) != b'!' else -1
            events.append((api, result))
        elif api == 'kopen4load':
            require(a == filename and d in (0, 1), 'Map open ABI')
            cursor = 0
            result = handle if machine.mem_read(a, 1) != b'!' else -1
            events.append((api, d, result))
        elif api == 'write':
            require(a == handle and 0 < b <= 256, 'Save write ABI')
            file.extend(machine.mem_read(d, b))
            writes.append(b)
            result = b
        elif api == 'kread':
            require(a == handle and 0 < b <= len(file) - cursor, 'Map read bounds')
            machine.mem_write(d, bytes(file[cursor:cursor+b]))
            cursor += b
            reads.append(b)
            result = b
        elif api in ('close', 'kclose'):
            require(a == handle, 'Close ABI')
            events.append((api, a))
        elif api == 'setvlinebpl':
            strides.append(a)
        machine.reg_write(UC_X86_REG_EAX, result & 0xffffffff)

    # The executable's external routines are absent from this isolated image.
    for api in ('strlen', 'open', 'kopen4load', 'write', 'kread', 'close', 'kclose', 'setvlinebpl'):
        pc = names[api + '_']
        require(cpu.mem_read(pc, 1) == b'\0', 'Expected an external provider in the zero-filled image')
        cpu.mem_write(pc, b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, dispatch, api, pc, pc)

    cpu.mem_write(filename, b'!missing\xff\0')
    cpu.mem_write(scratch, pos)
    require(call('loadboard', filename, *points) == 0xffffffff and get('mapversion') == 7,
            'Missing board')
    require(events == [('kopen4load', 1, -1)] and cpu.mem_read(filename, 9) == b'!missing\0',
            'Group-only suffix')
    require(call('saveboard', filename, *points) == 0xffffffff and events[-1] == ('open', -1)
            and not writes, 'Unwritable board')
    cpu.mem_write(filename, b'pair.map\0')
    file.extend(struct.pack('<i', 6))
    require(call('loadboard', filename, *points) == 0xffffffff and get('mapversion') == 6
            and reads == [4] and events[2:] == [('kopen4load', 0, handle)], 'Older map version')
    file.clear()
    reads.clear()
    events.clear()
    put('mapversion', 7)
    set_map(2)
    call('initspritelists')
    for i, (sector, status, pic) in enumerate(((1, 8, 17), (0, 3, 18), (0, 3, 19))):
        require(call('insertsprite', sector, status) == i, 'Sprite allocation')
        put('sprite', pic, 'h', i*44 + 14)
    sectors, walls = make_corridor(2)
    expected = struct.pack('<iiiihhh', 7, 3, 1, 2048, 370, 0, 2) + sectors
    expected += struct.pack('<h', 8) + walls + struct.pack('<h', 3)
    for i in (2, 1, 0):
        expected += cpu.mem_read(address('sprite', i*44), 44)
    require(call('saveboard', filename, *points) == 0 and file == expected, 'Serialized v7 board')
    sizes = [4, 4, 4, 4, 2, 2, 2, 80, 2, 256, 2]
    require(writes == sizes + [44]*3 and events == [('open', handle), ('close', handle)],
            'Board write sequence')
    cpu.mem_write(scratch, bytes(len(pos)))
    for name, count in [('numsectors', 2), ('numwalls', 2), ('sector', 80), ('wall', 256),
                        ('sprite', 132), ('show2dsector', 128), ('show2dwall', 1024), ('show2dsprite', 512)]:
        cpu.mem_write(address(name), b'\xff' * count)
    require(call('loadboard', filename, *points) == 0 and reads == sizes + [132]
            and events[2:] == [('kopen4load', 0, handle), ('kclose', handle)], 'Board read sequence')
    require(cursor == len(file) and cpu.mem_read(scratch, len(pos)) == pos[:-2] + b'\1\0',
            'Sector correction after load')
    require(get('numsectors', 'h') == 2 and get('numwalls', 'h') == 8
            and cpu.mem_read(address('sector'), 80) == sectors
            and cpu.mem_read(address('wall'), 256) == walls
            and cpu.mem_read(address('sprite'), 132) == expected[-132:], 'Board contents')
    for name, count in [('show2dsector', 128), ('show2dwall', 1024), ('show2dsprite', 512)]:
        require(cpu.mem_read(address(name), count) == bytes(count), name)
    for suffix, first, other in [('stat', 3, 8), ('sect', 0, 1)]:
        head = 'headsprite' + suffix
        require([get(head, 'h', i*2) for i in (first, other, 1024)] == [1, 2, 3],
                'Sprite heads ' + suffix)
        require(get('nextsprite' + suffix, 'h', 2) == 0 and get('prevsprite' + suffix, 'h') == 1,
                'Sprite links ' + suffix)

    put('xdim', 320)
    put('ydim', 200)
    put('bytesperline', 320)
    put('frameplace', scratch)
    put('vidoption', 7, 'B')
    call('setview', 2, 1, 12, 6)
    put('startumost', 5, 'h', 4)
    put('startdmost', 3, 'h', 6)
    put('startumost', 4, 'h', 18)

    def view(depth, frame, window, mode, pitch, limit):
        require(get('setviewcnt') == depth and get('vidoption', 'B') == mode
                and get('frameplace') == frame, 'Tile state')
        require(tuple(get('window' + s) for s in ('x1', 'y1', 'x2', 'y2')) == window,
                'Tile window')
        require(all(get('ylookup', 'i', i*4) == pitch*i for i in range(limit+1)), 'Tile scanlines')

    put('waloff', scratch + 1024, 'i', 7*4)
    call('setviewtotile', 7, 6, 5)
    require(get('tilesizx', 'h', 14) == 6 and get('tilesizy', 'h', 14) == 5, 'Tile dimensions')
    view(1, scratch + 1024, (0, 0, 4, 5), 2, 5, 6)
    call('setviewback')
    view(0, scratch, (2, 1, 12, 6), 7, 320, 6)
    require((get('startumost', 'h', 4), get('startdmost', 'h', 6), get('startumost', 'h', 18))
            == (5, 3, 4), 'Full word bounds')
    # Four frame/window backups, but only one pair of saved clipping arrays.
    # Each pop rebuilds ylookup with the screen pitch, even inside another tile.
    for i in range(4):
        put('waloff', scratch + 2048 + i*256, 'i', i*4)
        call('setviewtotile', i, 6+i, 5+i)
        view(i+1, scratch + 2048 + i*256, (0, 0, 4+i, 5+i), 2, 5+i, 6+i)
    for i in (2, 1, 0):
        call('setviewback')
        view(i+1, scratch + 2048 + i*256, (0, 0, 4+i, 5+i), 2, 320, 7+i)
    call('setviewback')
    call('setviewback')
    view(0, scratch, (2, 1, 12, 6), 7, 320, 6)
    require(strides == [5, 320, 5, 6, 7, 8, 320, 320, 320, 320], 'Tile pitch sequence')
    require(get('startumost', 'h', 4) == 0 and get('startumost', 'h', 18) == 4,
            'Nested view overwrites only the shared columns')


def geometry_cases(obj, target, manifest, version):
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_MEM_WRITE
    from unicorn.x86_const import (
        UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX,
        UC_X86_REG_ESP, UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP,
    )

    objects = version['objects']
    rows = [r for r in manifest['targets'][target] if r['sha256'] == ORIGINAL]
    code, = [r for r in rows if r['section'] == 1]
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    for size, origin, *_ in objects:
        cpu.mem_map(origin, (size + 4095) & ~4095)
    names = {name: objects[owner - 1][1] + offset
             for name, (owner, offset) in code['bindings'].items()}
    for index, offset, name in obj[1]:
        if index == 1:
            names[name] = code['address'] + offset
    for row in rows:
        payload, sites = link_section(row, obj, objects)
        for site, (kind, _, owner, offset) in sites.items():
            require(kind in (7, 8), 'Unexpected LE record')
            value = objects[owner - 1][1] + offset
            if kind == 8:
                value -= site + 4
            struct.pack_into('<I', payload, site - row['address'], value & 0xffffffff)
        cpu.mem_write(row['address'], bytes(payload))
    bss = [(off, s) for index, off, s in obj[1] if index == 5]
    bases = {names[s] - off for off, s in bss if s in names}
    require(len(bases) == 1, 'Displaced BSS')
    base = bases.pop()
    names.update({s: base + off for off, s in bss})
    pending = names['_clipsectorlist']
    palette = names['_colnext']
    require(palette == pending + 1024 and names['_clipobjectval'] == palette + 1024,
            'Unverified worklist adjacency')
    # Use isolated input/output buffers and a return sentinel outside the LE.
    scratch, stop, sp = 0x500000, 0x501000, 0x6fff00
    cpu.mem_map(scratch, 8192)
    cpu.mem_map(0x600000, 0x100000)
    registers = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
    saved = (UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)
    initial = cpu.context_save()
    writes = []

    def record(machine, access, address, size, value, user):
        writes.append((address - pending, size, value))

    cpu.hook_add(UC_HOOK_MEM_WRITE, record, None, pending, palette + 1023)

    calls = []

    def call(name, *args):
        calls.append(name)
        cpu.context_restore(initial)
        writes.clear()
        for reg, value in zip(registers, args):
            cpu.reg_write(reg, value & 0xffffffff)
        for i, reg in enumerate(saved):
            cpu.reg_write(reg, 0x345678 + i)
        cpu.mem_write(sp, struct.pack('<I', stop) +
                      b''.join(struct.pack('<I', x & 0xffffffff) for x in args[4:]))
        cpu.reg_write(UC_X86_REG_ESP, sp)
        cpu.emu_start(names[name + '_'], stop, count=10000000)
        require(cpu.reg_read(UC_X86_REG_EIP) == stop, name + ' did not return')
        require(cpu.reg_read(UC_X86_REG_ESP) == sp + 4 + 4 * len(args[4:]), name + ' stack')
        require(all(cpu.reg_read(reg) == 0x345678 + i for i, reg in enumerate(saved)),
                name + ' saved registers')
        return cpu.reg_read(UC_X86_REG_EAX)

    def set_map(n, unit=1, shift=0):
        sectors, walls = map(bytearray, make_corridor(n))
        if unit != 1 or shift:
            for i in range(n):
                struct.pack_into('<ii', sectors, 40*i + 4, -4096, 4096)
            for i in range(4*n):
                x, y = struct.unpack_from('<ii', walls, 32*i)
                struct.pack_into('<II', walls, 32*i, (x*unit + shift) & 0xffffffff, y*unit)
        cpu.mem_write(names['_numsectors'], struct.pack('<h', n))
        cpu.mem_write(names['_numwalls'], struct.pack('<h', 4*n))
        cpu.mem_write(names['_sector'], bytes(sectors))
        cpu.mem_write(names['_wall'], bytes(walls))
        cpu.mem_write(names['_headspritesect'], b'\xff\xff'*n)
        cpu.mem_write(pending, bytes(2048))

    for n in (2, 511, 512, 513, 514, 768, 1024):
        set_map(n)
        result = call('cansee', 1, 1, 0, 0, 2*n-1, 1, 0, n-1)
        require(result == 1 and writes == [(2*i, 2, i) for i in range(n)], 'Sector walk')
        expected = b''.join(struct.pack('<H', i) for i in range(512, n))
        require(cpu.mem_read(palette, 1024) == expected.ljust(1024, b'\0'), 'Palette overlay')

    # Translating the entire corridor across the signed boundary leaves
    # the 32-bit coordinate differences and traversed sectors unchanged.
    for shift in (0x7fffffff, 0x7ffffff9, 0xfffffffe, 0x80000000):
        set_map(6, shift=shift)
        result = call('cansee', 1+shift, 1, 0, 0, 11+shift, 1, 0, 5)
        require(result == 1 and writes == [(2*i, 2, i) for i in range(6)], 'Wrapped coordinates')

    cells = [scratch + i*4 for i in range(6)]
    for n in (2, 3, 6, 31):
        set_map(n, 512)
        cpu.mem_write(names['_sintable'] + 2*512, struct.pack('<h', 16384))
        cpu.mem_write(names['_sector'] + (n-1)*40 + 34, b'\1\0')
        coords = (512, 512, 0, 0)
        cpu.mem_write(scratch, bytes(24))
        r = call('neartag', *coords, 0, *cells[:4], n*1024, 1)
        # lintersect truncates its 24-bit fraction before rescaling.
        reach = n * 1024
        fraction = ((reach - 1536) << 24) // reach
        expected = (n - 1, -1, -1, (reach * fraction) >> 24)
        got = struct.unpack('<h2xh2xh2xi', cpu.mem_read(scratch, 16))
        require(not r and got == expected and len(writes) == n, 'Tagged portal')

        cpu.mem_write(scratch, bytes(24))
        r = call('hitscan', *coords, 1024, 0, 0, *cells, 0x10001)
        expected = (n - 1, 4*n - 3, -1, reach, 512, 0)
        got = struct.unpack('<h2xh2xh2xiii', cpu.mem_read(scratch, 24))
        require(not r and got == expected and len(writes) == n, 'End wall')

        cpu.mem_write(scratch, bytes(24))
        call('getzrange', *coords, *cells[:4], 32, 0x10001)
        got = struct.unpack('<4i', cpu.mem_read(scratch, 16))
        require(got == (-4096, 16384, 4096, 16384) and len(writes) == 2, 'Flat Z range')

        cpu.mem_write(scratch, struct.pack('<4i', *coords))
        r = call('pushmove', *cells[:4], 32, 64, 64, 0x10001)
        got = struct.unpack('<4i', cpu.mem_read(scratch, 16))
        require(not r and got == coords and len(writes) == 1, 'Clear push')

        r = call('clipmove', *cells[:4], 600<<14, 0, 32, 64, 64, 0x10001)
        got = struct.unpack('<4i', cpu.mem_read(scratch, 16))
        require(not r and got == (1112, 512, 0, 1) and len(writes) == n, 'Crossing portal')
    slope_and_projection_cases(cpu, names, call, set_map, scratch)
    board_and_view_cases(cpu, names, call, set_map, scratch)
    # The overflow witness perturbs other state and must run last.
    clip_limits(cpu, names, call, set_map, scratch)
    print(target, 'verified', len(calls), 'calls across', len(set(calls)), 'engine functions')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('object', type=Path)
    parser.add_argument('--dependencies', type=Path)
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies.resolve()))
    import unicorn
    require(unicorn.__version__ == '2.1.4', 'Use Unicorn 2.1.4')
    digest = sha256(args.object.read_bytes()).hexdigest()
    compare(args.object)
    obj = load_module(args.object, digest, include_locals=True)
    manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    for target, version in versions.items():
        geometry_cases(obj, target, manifest, version)


if __name__ == '__main__':
    main()
