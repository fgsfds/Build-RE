"""Exercise unmodified engine code at its original and WLINK addresses."""
from struct import pack, pack_into, unpack

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_BLOCK, UC_MODE_32, UC_PROT_EXEC, UC_PROT_READ, UC_PROT_WRITE
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX,
    UC_X86_REG_EIP, UC_X86_REG_ESP,
)

from group_engine_cases import SAVED, STACK, STOP, signed
from check_slope_height import TABLE, expected
from verify import require


ARGS = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
RESULT, FRAME, COLORS = 0x380000, 0x390000, 0x3a0000


def exercise_move(code, symbols, providers, column):
    """Use the operand offsets for test data and keep the whole tested CODE range read-only."""
    def entry(name):
        return symbols[name + '_'][column]

    def data(name):
        obj, base = providers['_' + name]
        require(obj == 2, f'Expected DATA for {name}')
        return base

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0x10000, 0x3f0000, UC_PROT_READ | UC_PROT_WRITE)
    first, last = entry('ceilscan'), entry('getzsofslope') + 301
    body = code[first - 0x10000:last - 0x10000]
    cpu.mem_write(first, body)
    pages = first & ~4095
    cpu.mem_protect(pages, ((last + 4095) & ~4095) - pages, UC_PROT_READ | UC_PROT_EXEC)

    def call(name, *args):
        for reg, v in zip(ARGS, args):
            cpu.reg_write(reg, v & 0xffffffff)
        for i, reg in enumerate(SAVED):
            cpu.reg_write(reg, 0x5a510000 + i)
        frame = pack('<I', STOP) + b''.join(pack('<I', v & 0xffffffff) for v in args[4:])
        cpu.mem_write(STACK, frame + b'guard')
        cpu.reg_write(UC_X86_REG_ESP, STACK)
        cpu.emu_start(entry(name), STOP, count=500000 if name == 'initksqrt' else 40000)
        require(cpu.reg_read(UC_X86_REG_EIP) == STOP and cpu.reg_read(UC_X86_REG_ESP) == STACK + len(frame)
                and cpu.mem_read(STACK + len(frame), 5) == b'guard'
                and all(cpu.reg_read(reg) == 0x5a510000 + i for i, reg in enumerate(SAVED)),
                f'Wrong stack or register restore in {name}')
        return signed(cpu.reg_read(UC_X86_REG_EAX))

    call('initksqrt')
    require(cpu.mem_read(data('sqrtable'), 4096) == pack('<2048H', *TABLE), 'Incorrect engine square roots')
    visited = set()
    cpu.hook_add(UC_HOOK_BLOCK, lambda _cpu, address, size, _: visited.add(address))
    # Two squares meet at x=1024. Walls 1 and 7 face each other.
    sectors = bytearray(80)
    walls = bytearray(8 * 32)
    for i in range(2):
        pack_into('<hhii', sectors, i * 40, i * 4, 4, -12000, 12000)
        for j, (x, y) in enumerate(((-1024, -1024), (1024, -1024), (1024, 1024), (-1024, 1024))):
            pack_into('<iihhh', walls, (i * 4 + j) * 32, x + i * 2048, y, i * 4 + (j + 1) % 4, -1, -1)
    write = cpu.mem_write
    write(data('numsectors'), pack('<h', 2))
    write(data('numwalls'), pack('<h', 8))
    write(data('headspritesect'), pack('<hh', -1, -1))
    write(data('wall'), bytes(walls))
    write(data('sector'), bytes(sectors))
    write(data('editstatus'), bytes(2))
    heights = (-12000, 12000)
    count = 0
    for flags, slopes in (((0, 0), (0, 0)), ((2, 0), (-123, 0)), ((0, 2), (0, 159)), ((2, 2), (95, -65))):
        pack_into('<HHh', sectors, 12, *flags, 0)
        pack_into('<h', sectors, 18, slopes[0])
        pack_into('<h', sectors, 26, slopes[1])
        write(data('sector'), bytes(sectors))
        for point in ((-17, -1024), (110, -509), (0, 0), (71, 987)):
            for combined in (False, True):
                want = tuple(expected(h, f, delta, (-1024, -1024), (1024, -1024), point, combined)
                             for h, f, delta in zip(heights, flags, slopes))
                if combined:
                    write(RESULT, b'\xa5' * 8)
                    call('getzsofslope', 0, *point, RESULT, RESULT + 4)
                    got = unpack('<ii', cpu.mem_read(RESULT, 8))
                else:
                    got = tuple(call(n, 0, *point) for n in ('getceilzofslope', 'getflorzofslope'))
                require(got == want, f'Changed slope heights at {point}')
                count += 1
    pack_into('<HH', sectors, 12, 0, 0)
    write(data('sector'), bytes(sectors))

    def trace():
        write(RESULT, b'\xa5' * 20)
        call('hitscan', 900, 0, 0, 0, 16384, 0, 0, RESULT, RESULT + 2, RESULT + 4,
             RESULT + 8, RESULT + 12, RESULT + 16)
        return unpack('<hhh2xiii', cpu.mem_read(RESULT, 20))

    def move(dx, dy):
        write(RESULT, pack('<iiih', 900, 0, 0, 0) + b'guard')
        hit = call('clipmove', RESULT, RESULT + 4, RESULT + 8, RESULT + 12, dx << 14, dy << 14,
                   32, 256, 256, 0)
        require(cpu.mem_read(RESULT + 14, 5) == b'guard', 'Overrun writing sector')
        return (hit, *unpack('<iiih', cpu.mem_read(RESULT, 14)))

    def bounds(room):
        write(RESULT, b'\xa5' * 16)
        call('getzrange', 1000, 0, 0, room, RESULT, RESULT + 4, RESULT + 8, RESULT + 12, 32, 0)
        return unpack('<iiii', cpu.mem_read(RESULT, 16))

    def see(z):
        return call('cansee', 900, 0, z, 0, 1130, 0, z, 1)

    require(trace() == (0, 1, -1, 1024, 0, 0) and see(0) == 0, 'Ray escaped through a solid wall')
    require(move(256, 128) == (-32767, 991, 128, 0, 0) and move(200, 0) == (-32767, 991, 0, 0, 0),
            'Incorrect wall slide or first-hit code')
    require(bounds(0) == (-12000, 16384, 12000, 16384)
            and bounds(-1) == (-2147483648, -1, 2147483647, -1), 'Wrong sector or invalid-sector limits')
    for w, opposite, room in ((1, 7, 1), (7, 1, 0)):
        pack_into('<hh', walls, 32*w + 10, opposite, room)
    write(data('wall'), bytes(walls))
    require(trace() == (1, 5, -1, 3072, 0, 0) and move(256, 128) == (0, 1156, 128, 0, 1),
            'Open portal failed to transfer the ray or player')
    require([see(z) for z in (-12000, 0, 12000)] == [0, 1, 0], 'Visibility at a portal boundary')
    pack_into('<ii', sectors, 44, -3000, 5000)
    write(data('sector'), bytes(sectors))
    require(bounds(0) == (-3000, 16385, 5000, 16385) and
            [see(z) for z in (-3001, -3000, -2999, 4999, 5000)] == [0, 0, 1, 1, 0], 'Narrow portal')
    write(data('wall') + 32 + 14, pack('<H', 32))
    require(see(0) == 0 and trace() == (1, 5, -1, 3072, 0, 0), 'Visibility and hit masks must differ')

    # Reuse a 32-pixel-wide view. Keep aspect and width unchanged so the
    # window setup needs neither a horizon table nor a video driver.
    for name, value in (('xdim', 40), ('ydim', 25), ('bytesperline', 40), ('xdimen', 32),
                        ('viewingrange_reciprocal', 65536), ('frameplace', FRAME), ('palookup', COLORS)):
        write(data(name), pack('<I', value))
    write(data('chainstat'), b'\0')
    write(data('ylookup'), pack('<25I', *range(0, 1000, 40)))
    write(COLORS + 17, b'\xab')
    call('setview', 4, 3, 35, 20)
    lines = (
        ((-5, 9, 43, 9), range(9*40 + 4, 9*40 + 36)),
        ((14, 24, 14, -2), range(3*40 + 14, 21*40 + 14, 40)),
        ((29, 8, 9, 8), range(8*40 + 9, 8*40 + 29)),
        ((0, 1, 38, 1), ()),
        ((4, 4, 16, 16), range(4*41, 16*41, 41)),
    )
    for line, pixels in lines:
        frame = bytearray(b'\x5a' * 1016)
        write(FRAME - 8, bytes(frame))
        call('drawline256', *(v << 12 for v in line), 17)
        for pixel in pixels:
            frame[pixel + 8] = 0xab
        require(cpu.mem_read(FRAME - 8, len(frame)) == frame, f'Wrong line clip at {line}')
    routines = ('inside', 'cansee', 'hitscan', 'lintersect', 'rintersect', 'clipmove', 'getcliplines',
                'addclipline', 'keepaway', 'raytrace', 'drawline256', 'getzrange', 'setview', 'setaspect',
                'getceilzofslope', 'getflorzofslope', 'getzsofslope')
    require(all(entry(n) in visited for n in routines), 'Missing engine calls')
    require(cpu.mem_read(first, len(body)) == body, 'Unexpected engine write')
    return dict(height_pairs=count, lines=len(lines), routines=len(routines) + 1)
