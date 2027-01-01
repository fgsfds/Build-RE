"""Exercise the engine routines in isolation at both sets of WLINK addresses."""
from itertools import product
from pathlib import Path
import sys
from struct import pack, pack_into

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EDX,
    UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_EIP, UC_X86_REG_ESP,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from check_rotatepoint import cases, exercise, signed
from verify import require


STACK, STOP = 0x3f0000, 0x3e0000
SAVED = (UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)


def call(cpu, entry, *args):
    for register, value in zip((UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX), args):
        cpu.reg_write(register, value & 0xffffffff)
    for i, register in enumerate(SAVED):
        cpu.reg_write(register, 0x73400000 + i)
    cpu.reg_write(UC_X86_REG_ESP, STACK)
    frame = pack('<I', STOP) + b'\x5a' * 16
    cpu.mem_write(STACK, frame)
    cpu.emu_start(entry, STOP, count=4096)
    require(cpu.reg_read(UC_X86_REG_EIP) == STOP and cpu.reg_read(UC_X86_REG_ESP) == STACK + 4 and
            cpu.mem_read(STACK, len(frame)) == frame and
            all(cpu.reg_read(r) == 0x73400000 + i for i, r in enumerate(SAVED)),
            'Incorrect register or stack restore')
    return signed(cpu.reg_read(UC_X86_REG_EAX))


def walls(cpu, drag, previous, wall):
    # Two triangular sectors. The second triangle winds through indices 3, 5, 4.
    # Side 0 and side 3 are the two faces of their common wall.
    count = 0
    for connected in (False, True):
        buf = bytearray(b'\xa5' * (32 * 6))
        following = (1, 2, 0, 5, 3, 4)
        for i, point in enumerate(following):
            partner = 3 - i if connected and i in (0, 3) else -1
            pack_into('<hh', buf, i * 32 + 8, point, partner)
        for start in range(6):
            cpu.mem_write(wall, bytes(buf))
            require(call(cpu, previous, start) == following.index(start), 'Wrong preceding wall')
            expected = buf.copy()
            x, y = -0x80000000 + start, 0x7fffffff - start
            pack_into('<ii', expected, start * 32, x, y)
            other = {0: 5, 5: 0, 1: 3, 3: 1}
            if connected and start in other:
                pack_into('<ii', expected, other[start] * 32, x, y)
            call(cpu, drag, start, x, y)
            require(cpu.mem_read(wall, len(buf)) == expected, f'Wrong wall drag at {start}')
            count += 1
    return count


def animations(cpu, entry, clock, tiles):
    count = 0
    for mode, length, shift, tick in product((0, 64, 128, 192), (0, 1, 3, 63), (0, 3, 15),
                                             (0, 1, 3, 4, 6, 127, 0x7fffffff)):
        index = (count * 131) & 4095
        cpu.mem_write(tiles + index * 4, pack('<I', mode | length | (shift << 24)))
        cpu.mem_write(clock, pack('<I', tick))
        elapsed = tick >> shift
        expected = 0
        if mode == 64 and length:
            expected = length - abs(elapsed % (2 * length) - length)
        elif mode in (128, 192):
            expected = elapsed % (length + 1) * (1 if mode == 128 else -1)
        require(call(cpu, entry, index, -16384) == expected, 'Wrong tile animation')
        count += 1
    return count


def exercise_engine(code, symbols, providers, column):
    """Place test data at the operand offsets. Neither image nor any CODE field is edited."""
    def address(name):
        return symbols[name + '_'][column]

    def data(name):
        obj, offset = providers['_' + name]
        require(obj == 2, f'Wrong engine storage for {name}')
        return offset

    def body(entry, length):
        start = entry - 0x10000
        require(0 <= start <= len(code) - length, 'Missing engine routine')
        return code[start:start + length]

    clip, rotate = address('clipinsideboxline'), address('rotatepoint')
    exercise(rotate, body(rotate, 146), clip, body(clip, 225), sine=data('sintable'))

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0x10000, 0x3f0000)
    drag, animate, reset = map(address, ('dragpoint', 'animateoffs', 'reset_frame_timing'))
    for entry, size in ((drag, 253), (animate, 139), (reset, 23)):
        cpu.mem_write(entry, body(entry, size))
    clock = data('totalclocklock')
    moves = walls(cpu, drag, address('lastwall'), data('wall'))
    tiles = animations(cpu, animate, clock, data('picanm'))
    counters = data('frame_count'), data('totalclock'), clock
    require(counters[0] == data('save_state_287e74') and len(set(counters)) == 3,
            'Wrong frame counter sharing')
    for i, counter in enumerate(counters):
        cpu.mem_write(counter, pack('<I', 1 + i))
    call(cpu, reset)
    require(all(cpu.mem_read(counter, 4) == bytes(4) for counter in counters), 'Incomplete timer reset')
    return dict(rotations=len(list(cases())), wall_drags=moves, tile_offsets=tiles, resets=1)
