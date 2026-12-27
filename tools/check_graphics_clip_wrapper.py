"""Compare both clipped line entries through device setup and kernel dispatch."""
import argparse
import hashlib
import random
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
import verify_c_leaf as verify

CODE, ORIGINAL, CLIP = 0x100000, 0x71c23, 0x7376b
STACK, STOP = 0x500800, 0x3ff000
START, POSITION, KERNEL, RESET = 0x70052, 0x380000, 0x73988, 0x7005b
DEVICE, STEPS = 0x400000, 0x410000
PATTERN, DISPATCH = 65, 236
DRAW = ORIGINAL + DISPATCH
ARGUMENTS = (r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX)
SAVED = (r.UC_X86_REG_ESI, r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)
SAVED_VALUES = (0x12345678, 0x87654321, 0x11223344)


def bind_object(blob):
    result = bytearray()
    for name, offset in (('_L1SLine_', 0), ('_L1Line_', PATTERN)):
        code, _ = verify.bind_leaf_details(blob, name, verify.DATA_OFFSETS,
                                           address=CODE + offset, functions=verify.FUNCTION_ADDRESSES)
        if len(result) != offset or len(code) != verify.LEAVES[name][1]:
            raise ValueError(f'Unexpected line layout for {name}')
        result.extend(code)
    return bytes(result)


def runner(image, base, code):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x600000)
    cpu.mem_write(base, code)
    # Use the same private dispatcher for both sets of callers. The rebased
    # run has no reference wrapper available to take an accidental shortcut.
    cpu.mem_write(DRAW, image[0x9730f:0x973c4])
    saved = cpu.context_save()
    pattern = color = reject = mutate = clipped = None
    calls = []

    def put(address, fmt, *values):
        cpu.mem_write(address, struct.pack(fmt, *values))

    def read(address, fmt):
        return struct.unpack(fmt, cpu.mem_read(address, struct.calcsize(fmt)))[0]

    draw_action = verify.DATA_OFFSETS['_drawing_action']
    screen = verify.DATA_OFFSETS['_pixel_address']

    def callback(machine, address, _size, _user):
        sp = machine.reg_read(r.UC_X86_REG_ESP)
        args = tuple(machine.reg_read(reg) for reg in ARGUMENTS)
        cleanup = 0
        if address == CLIP:
            pointers = args
            calls.append(('clip', tuple(read(p, '<h') for p in pointers)))
            if not reject:
                for pointer, value in zip(pointers, clipped):
                    put(pointer, '<H', value & 65535)
            if mutate:
                put(verify.DATA_OFFSETS['_line_pattern'], '<H', pattern ^ 0x55aa)
                put(verify.DATA_OFFSETS['_drawing_color'], '<H', (color + 1) & 65535)
            for reg in ARGUMENTS[1:]:
                machine.reg_write(reg, 0x12345678)
            machine.reg_write(ARGUMENTS[0], int(reject))
        elif address == DRAW:
            calls.append(('draw', args, read(sp+4, '<I'), read(sp+8, '<I')))
            return
        elif address == START:
            calls.append(('begin',))
            machine.reg_write(ARGUMENTS[0], 0x11111111)
        elif address == POSITION:
            calls.append(('position', args[:3]))
            put(screen, '<IHHH', 0x654321, 0x2345, 0xfffd, 0x8001)
            for reg in ARGUMENTS[:3]:
                machine.reg_write(reg, 0xa5a5a5a5)
        elif address == KERNEL:
            cleanup = 24
            calls.append(('line', (args[0], args[1] & 0xffff, *args[2:]),
                          struct.unpack('<6I', machine.mem_read(sp + 4, cleanup))))
            for reg in ARGUMENTS:
                machine.reg_write(reg, 0x76543210)
        elif address == RESET:
            calls.append(('end',))
        else:
            return
        machine.reg_write(r.UC_X86_REG_ESP, sp + 4 + cleanup)
        machine.reg_write(r.UC_X86_REG_EIP, read(sp, '<I'))

    def check_write(_cpu, _access, address, size, _value, _user):
        if not STACK-0x100 <= address < address+size <= STACK+4:
            raise ValueError(f'Unexpected clipping wrapper write at {address:#x}')

    for target in (CLIP, DRAW, START, POSITION, KERNEL, RESET):
        cpu.hook_add(UC_HOOK_CODE, callback, begin=target, end=target)
    cpu.hook_add(UC_HOOK_MEM_WRITE, check_write)

    def run(case, action, solid):
        nonlocal pattern, color, reject, mutate, clipped
        points, clipped, pattern, color, reject, mutate = case
        calls.clear()
        cpu.context_restore(saved)
        cpu.mem_write(STACK - 0x100, bytes(0x100))
        cpu.mem_write(screen, bytes(10))
        put(STACK, '<I', STOP)
        put(verify.DATA_OFFSETS['_line_pattern'], '<H', pattern)
        put(verify.DATA_OFFSETS['_drawing_color'], '<H', color & 65535)
        put(verify.DATA_OFFSETS['__ConfigBuffer'] + 22, '<I', DEVICE)
        put(draw_action, '<H', action)
        put(DEVICE + 16, '<I', POSITION)
        for index in range(8):
            put(DEVICE + 20 + index * 4, '<I', STEPS + 16 * index)
        for reg, value in zip(ARGUMENTS, points):
            cpu.reg_write(reg, value & 0xffffffff)
        for reg, value in zip(SAVED, SAVED_VALUES):
            cpu.reg_write(reg, value)
        cpu.reg_write(r.UC_X86_REG_ESP, STACK)
        cpu.emu_start(base if solid else base + PATTERN, STOP, count=2000)
        assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
        assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
        assert tuple(cpu.reg_read(reg) for reg in SAVED) == SAVED_VALUES
        return cpu.reg_read(r.UC_X86_REG_EAX), tuple(calls)

    return run


def signed_word(value):
    return (value + 0x8000) % 0x10000 - 0x8000


def check_line(events, case, action, solid):
    """Predict phase, Bresenham deltas and selected device callbacks independently."""
    original, clipped, pattern, color, reject, mutate = case
    assert events[0] == ('clip', original)
    names = [event[0] for event in events]
    if reject:
        assert names == ['clip']
        return
    assert names == ['clip', 'draw', 'begin', 'position', 'line', 'end']
    # Clipping can change the current color, but style was latched on entry.
    color = signed_word(color + int(mutate)) & 0xffffffff
    if solid:
        pattern = 0xffff
    shift = max(signed_word(abs(a - b)) for a, b in zip(clipped[:2], original[:2])) & 15
    style = ((pattern << shift) | (pattern >> (16 - shift))) & 0xffff
    args = tuple(value & 0xffffffff for value in clipped)
    assert events[1] == ('draw', args, color, style)
    assert events[3] == ('position', (*args[:2], color))

    x1, y1, x2, y2 = clipped
    dx, dy = signed_word(x2 - x1), signed_word(y2 - y1)
    across = 1 if dx < 0 else 3
    down = 0 if dy < 0 else 2
    major, minor = signed_word(abs(dx)), signed_word(abs(dy))
    if major < minor:
        major, minor = minor, major
        across, down = down, across
    registers = (0x654321, 0x2345, 0xfffffffd, signed_word(style) & 0xffffffff)
    stack = (0xffff8001, signed_word(major * 2) & 0xffffffff, signed_word(minor * 2) & 0xffffffff,
             STEPS + 16 * across, STEPS + 16 * down, STEPS + 16 * (4 + action))
    assert events[4] == ('line', registers, stack), (case, events[4], registers, stack)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    image = args.reference.read_bytes()
    if hashlib.sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unknown reference executable')
    code = bind_object(args.object.read_bytes())
    original = runner(image, ORIGINAL, image[0x97223:0x9730f])
    compiled = runner(image, CODE, code)
    cases = []
    for pattern in (0, 1, 0x8000, 0xaaaa, 0xffff, 0x1234):
        for points, clipped in (((0, 0, 10, 10), (0, 0, 10, 10)),
                                ((0, 0, 10, 10), (1, -3, 9, 8)),
                                ((-32768, 32767, 0, 0), (32767, -32768, 1, 2)),
                                ((7, 9, 5, 3), (7, 8, 5, 3))):
            for reject in (False, True):
                for mutate in (False, True):
                    cases.append((points, clipped, pattern, -3, reject, mutate))
    rng = random.Random(551)
    def points():
        return tuple(rng.randrange(-32768, 32768) for _ in range(4))
    for _ in range(600):
        cases.append((points(), points(), rng.randrange(65536), rng.randrange(-32768, 32768),
                      False, bool(rng.randrange(2))))
    count = 0
    for index, case in enumerate(cases):
        for solid in ((False, True) if index < 96 else (False,)):
            action = index % 4
            expected = original(case, action, solid)
            actual = compiled(case, action, solid)
            assert actual == expected, (case, solid, actual, expected)
            check_line(actual[1], case, action, solid)
            count += 1
    print(f'PASS: {count} clipped line and device dispatch cases')


if __name__ == '__main__':
    main()
