"""Exercise line and block clipping with each module's own private helpers."""
import argparse
import hashlib
import random
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_MEM_WRITE
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
import verify_c_leaf as v

ORIGINAL, CODE, SIZE = 0x736bf, 0x100000, 713
LINE, BLOCK = 0xac, 0x247
STACK, STOP, POINTS = 0x500800, 0x3ff000, 0x500100
ARGS = (r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX)
SAVED = (r.UC_X86_REG_ESI, r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)
VALUES = (0x12345678, 0x87654321, 0x11223344)
LIMITS = ('_clip_left', '_clip_right', '_clip_top', '_clip_bottom')
ERROR = v.DATA_OFFSETS['_graphics_error']
BOUNDS = (-30, 100, -20, 80)


def bind_object(blob):
    code, bindings = v.bind_graphics_clipping(blob, CODE)
    if len(bindings) != 17:
        raise ValueError('Unexpected clipping data references')
    return code


def runner(base, code):
    if len(code) != SIZE:
        raise ValueError('Expected the complete clipping module')
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x600000)
    cpu.mem_write(base, bytes(code))
    if base == CODE:
        cpu.mem_write(ORIGINAL, b'\xcc' * SIZE)
    saved = cpu.context_save()

    def write(_cpu, _access, address, size, _value, _user):
        if STACK - 0x200 <= address < address + size <= STACK + 4:
            return
        if size == 2 and address in (POINTS, POINTS + 4, POINTS + 8, POINTS + 12, ERROR):
            return
        raise ValueError(f'Unexpected clipping write at {address:#x}, size {size}')

    cpu.hook_add(UC_HOOK_MEM_WRITE, write)

    def run(entry, points, bounds):
        cpu.context_restore(saved)
        cpu.mem_write(STACK - 0x200, bytes(0x200))
        cpu.mem_write(STACK, struct.pack('<II', STOP, 0xfeedabcd))
        cpu.mem_write(ERROR, bytes(2))
        for name, value in zip(LIMITS, bounds):
            cpu.mem_write(v.DATA_OFFSETS[name], struct.pack('<h', value))
        for i, (reg, value) in enumerate(zip(ARGS, points)):
            cpu.mem_write(POINTS + 4 * i, struct.pack('<h', value))
            cpu.reg_write(reg, POINTS + 4 * i)
        for reg, value in zip(SAVED, VALUES):
            cpu.reg_write(reg, value)
        cpu.reg_write(r.UC_X86_REG_ESP, STACK)
        cpu.emu_start(base + entry, STOP, count=3000)
        assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
        assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
        assert cpu.mem_read(STACK + 4, 4) == struct.pack('<I', 0xfeedabcd)
        assert tuple(cpu.reg_read(reg) for reg in SAVED) == VALUES
        coords = struct.unpack('<h2xh2xh2xh2x', cpu.mem_read(POINTS, 16))
        return cpu.reg_read(r.UC_X86_REG_AX), coords, int.from_bytes(cpu.mem_read(ERROR, 2), 'little')

    return run


def line_cases():
    for points in ((0, 0, 10, 10), (-100, 0, 200, 0), (0, -100, 0, 200),
                   (-100, -100, -50, -50), (100, 80, 100, 80), (-30, -20, 100, 80)):
        yield points, BOUNDS
    rng = random.Random(119)
    for _ in range(1200):
        left, top = rng.randrange(-100, 1), rng.randrange(-100, 1)
        bounds = (left, left + rng.randrange(1, 201), top, top + rng.randrange(1, 201))
        yield tuple(rng.randrange(-300, 301) for _ in range(4)), bounds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    image = args.reference.read_bytes()
    if hashlib.sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unknown reference executable')
    raw = ORIGINAL + 0x25600
    original = runner(ORIGINAL, image[raw:raw + SIZE])
    compiled = runner(CODE, bind_object(args.object.read_bytes()))
    for count, (points, bounds) in enumerate(line_cases(), 1):
        expected = original(LINE, points, bounds)
        actual = compiled(LINE, points, bounds)
        assert actual == expected, (points, bounds, actual, expected)

    # Inclusive edges, opposite corners, one clipped endpoint and shared outside bits.
    blocks = (
        ((-30, -20, 100, 80), 0, (-30, -20, 100, 80), 0),
        ((100, 80, 100, 80), 0, (100, 80, 100, 80), 0),
        ((-32768, -32768, 32767, 32767), 0, (-30, -20, 100, 80), 2),
        ((120, -25, -35, 90), 0, (100, -20, -30, 80), 2),
        ((2, 3, 110, 14), 0, (2, 3, 100, 14), 2),
        ((-31, 5, 10, 8), 0, (-30, 5, 10, 8), 2),
        ((-50, -40, -31, -21), 9, (-50, -40, -31, -21), 2),
        ((101, 1, 150, 95), 4, (101, 1, 150, 95), 2),
        ((0, 81, 1, 81), 2, (0, 81, 1, 81), 2),
        ((-30, -22, 100, -21), 1, (-30, -22, 100, -21), 2),
    )
    for points, result, clipped, error in blocks:
        expected = original(BLOCK, points, BOUNDS)
        actual = compiled(BLOCK, points, BOUNDS)
        assert actual == expected == (result, clipped, error), (points, actual, expected)
    print(f'PASS: {count} line and {len(blocks)} block clipping comparisons')


if __name__ == '__main__':
    main()
