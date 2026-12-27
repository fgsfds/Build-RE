"""Compare span drawing with bounded graphics-device callbacks."""
import argparse
import hashlib
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
import verify_c_leaf as verify

ORIGINAL, CANDIDATE = 0x735c4, 0x100000
DEVICE, LOCATE, SOLID, PATTERN = 0x210000, 0x120000, 0x120100, 0x120200
STACK, STOP, GDT = 0x500800, 0x3ff000, 0x400000
SCREEN = 0x2891ec
CLIP, SIZE = 182, 251
LIMITS = verify.DATA_OFFSETS['__ConfigBuffer'] + 26
FILL = bytes((0x81, 0x42, 0x24, 0x18, 0x55, 0xaa, 0xf0, 0x0f))


def run(code, base, x, y, width, color, action, enabled, origin_x, origin_y, mutate, limits=None):
    if len(code) != SIZE:
        raise ValueError('Expected both graphics span entries')
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x600000)
    cpu.mem_write(base, bytes(code))
    cpu.mem_write(GDT+16, bytes.fromhex('ffff00000093cf00'))
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, GDT, 0x1f, 0))
    for reg in (r.UC_X86_REG_DS, r.UC_X86_REG_ES, r.UC_X86_REG_SS):
        cpu.reg_write(reg, 0x10)

    def put(address, fmt, *values):
        cpu.mem_write(address, struct.pack(fmt, *values))

    put(STACK, '<II', STOP, 0xfeedabcd)
    if limits is not None:
        put(LIMITS, '<4h', *limits)
    put(verify.DATA_OFFSETS['_graphics_device'], '<I', DEVICE)
    for off, ptr in ((0x10, LOCATE), (0x38, SOLID), (0x3c, PATTERN)):
        put(DEVICE+off, '<I', ptr)
    for name, value in (('_drawing_color', color), ('_pixel_bit_offset', action),
                        ('_pattern_origin_x', origin_x), ('_pattern_origin_y', origin_y)):
        put(verify.DATA_OFFSETS[name], '<H', value & 0xffff)
    put(verify.DATA_OFFSETS['_fill_pattern_enabled'], '<B', enabled)
    cpu.mem_write(verify.DATA_OFFSETS['_fill_pattern'], FILL)
    put(SCREEN, '<IH', 0x300000, 0x10)
    regs = ((r.UC_X86_REG_EAX, x), (r.UC_X86_REG_EDX, y), (r.UC_X86_REG_EBX, width),
            (r.UC_X86_REG_ECX, 0x12345678), (r.UC_X86_REG_ESI, 0x11223344),
            (r.UC_X86_REG_EDI, 0x55667788), (r.UC_X86_REG_EBP, 0x76543210),
            (r.UC_X86_REG_ESP, STACK))
    for reg, value in regs:
        cpu.reg_write(reg, value & 0xffffffff)
    calls = []
    visits = []

    def callback(machine, address, _size, _user):
        if address in (ORIGINAL, CANDIDATE):
            visits.append((address, *(machine.reg_read(reg) for reg, _ in regs[:3])))
            return
        if address not in (LOCATE, SOLID, PATTERN):
            return
        args = tuple(machine.reg_read(reg) for reg in (r.UC_X86_REG_EAX, r.UC_X86_REG_EDX,
                     r.UC_X86_REG_ECX, r.UC_X86_REG_EBX))
        if address != LOCATE:
            args += (machine.reg_read(r.UC_X86_REG_ES), machine.reg_read(r.UC_X86_REG_EDI))
        calls.append((address, args))
        if address == LOCATE and mutate:
            put(verify.DATA_OFFSETS['_pixel_bit_offset'], '<H', (action + 3) & 0xffff)
            put(verify.DATA_OFFSETS['_drawing_color'], '<H', (color + 1) & 0xffff)
            put(SCREEN, '<IH', 0x300004, 0x10)
        sp = machine.reg_read(r.UC_X86_REG_ESP)
        ret = struct.unpack('<I', machine.mem_read(sp, 4))[0]
        machine.reg_write(r.UC_X86_REG_ESP, sp+4)
        machine.reg_write(r.UC_X86_REG_EIP, ret)

    def write(_cpu, _access, address, size, _value, _user):
        if not STACK-0x100 <= address < address+size <= STACK+4:
            raise ValueError(f'Unexpected graphics span write at {address:#x}')

    cpu.hook_add(UC_HOOK_CODE, callback)
    cpu.hook_add(UC_HOOK_MEM_WRITE, write)
    cpu.emu_start(base if limits is None else base + CLIP, STOP, count=2000)
    assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
    assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK+4
    assert [cpu.reg_read(reg) for reg, _ in regs[3:7]] == [value for _, value in regs[3:7]]
    assert cpu.reg_read(r.UC_X86_REG_ES) == 0x10
    assert cpu.mem_read(STACK + 4, 4) == struct.pack('<I', 0xfeedabcd)
    if limits is not None:
        # The clipping entry receives left, right, row in EAX, EDX, EBX.
        left, right, row = x, y, width
        xmin, xmax, ymin, ymax = limits
        if row < ymin or row > ymax:
            assert not visits and not calls
            return calls
        left = max(left, xmin)
        right = min(right, xmax)
        # Horizontal rejection happens inside the callee after signed word narrowing.
        count = ((right - left + 1 + 0x8000) & 0xffff) - 0x8000
        assert visits == [(base, left & 0xffffffff, row & 0xffffffff, count & 0xffffffff)]
        if count <= 0:
            assert not calls
        else:
            pattern = ((abs(left - origin_x) & 7) << 8) + FILL[abs(row - origin_y) & 7]
            assert calls == [
                (LOCATE, (left & 0xffffffff, row & 0xffffffff, DEVICE, color & 0xffffffff)),
                (PATTERN if enabled else SOLID,
                 (color + mutate, (action + 3 * mutate) << 8, count, pattern if enabled else 0,
                  0x10, 0x300000 + 4 * mutate)),
            ], (limits, x, y, width, calls)
    return calls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    image = args.reference.read_bytes()
    if hashlib.sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unknown reference executable')
    code, _ = verify.bind_graphics_span(args.object.read_bytes(), CANDIDATE)
    raw = ORIGINAL + 0x25600
    original = image[raw:raw + SIZE]
    cases = [(x, y, width, color, action, enabled, ox, oy, mutate)
             for x, y, ox, oy in ((0, 0, 0, 0), (13, 9, 2, 3), (-8, -9, 4, 7),
                                   (32767, -32768, -32768, 32767))
             for width in (-1, 0, 1, 80, 32767)
             for color, action in ((0, 0), (3, 2), (-1, -1)) for enabled in (0, 1) for mutate in (0, 1)]
    bounds = (-4, 10, -2, 5)
    clipped = [
        (-9, 16, -3, bounds), (-9, 16, 6, bounds),  # Vertical rejects.
        (-9, 16, -2, bounds), (-4, 10, 5, bounds),  # Inclusive limits.
        (-8, -4, 1, bounds), (10, 18, 1, bounds),   # One surviving pixel.
        (-8, -5, 0, bounds), (12, 18, 0, bounds), (5, 3, 0, bounds),
        (-7, 6, 1, bounds), (2, 13, 2, bounds), (3, 3, 4, bounds),
        (-32768, 32767, 0, bounds),
        (0, 32766, 0, (0, 32767, 0, 0)), (0, 32767, 0, (0, 32767, 0, 0)),
        (-32768, 32767, 0, (-32768, 32767, 0, 0)),
    ]
    cases.extend((left, right, row, 3, 2, enabled, 2, 3, enabled, limits)
                 for left, right, row, limits in clipped for enabled in (0, 1))
    for case in cases:
        assert run(original, ORIGINAL, *case) == run(code, CANDIDATE, *case), case
    print(f'PASS: {len(cases)} bounded graphics-span cases')


if __name__ == '__main__':
    main()
