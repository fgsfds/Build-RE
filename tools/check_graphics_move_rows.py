"""Compare GRAPH's private GrShift entry with a protected-mode raster device."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES, bind_scroll_module

STACK, STOP, GDT, DEVICE, VIDEO = 0x500800, 0x3ff000, 0x400000, 0x220000, 0x300000
LOCATE, DRAW, CAPTURE = 0x120000, 0x120100, 0x120200
ORIGINAL, BASE, SIZE, GRAPHICS = 0x6f5cf, 0x100000, 986, 455
ARGS = (r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX)
SAVED = {r.UC_X86_REG_ESI: 0x11223344, r.UC_X86_REG_EDI: 0x55667788,
         r.UC_X86_REG_EBP: 0x12345678, r.UC_X86_REG_ES: 0x10}
# Different contents on each scan line expose wrong-direction and overlap bugs.
INITIAL = bytes((i * 37 + (i // 128) * 11) & 255 for i in range(0x10000))


def run(code, base, case, limit):
    source, dest, step, count, left, right, bits = case
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x600000)
    cpu.mem_write(base, code)
    cpu.mem_write(GDT + 16, bytes.fromhex('ffff00000093cf00') * 2)
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, GDT, 0x1f, 0))
    for reg in (r.UC_X86_REG_DS, r.UC_X86_REG_ES, r.UC_X86_REG_SS):
        cpu.reg_write(reg, 0x10)

    def read32(address):
        return unpack('<I', cpu.mem_read(address, 4))[0]

    def pixel(row):
        return (row + 100) * 128 + (left + 100) // 8

    cpu.mem_write(STACK, pack('<IIII', STOP, left, right, 0xfeedabcd))
    cpu.mem_write(DATA_OFFSETS['_graphics_device'], pack('<I', DEVICE))
    cpu.mem_write(DEVICE + 0x10, pack('<I', LOCATE))
    cpu.mem_write(DEVICE + 0x40, pack('<II', DRAW, CAPTURE))
    cpu.mem_write(DATA_OFFSETS['_bitmap_bits_per_pixel'], pack('<h', bits))
    cpu.mem_write(DATA_OFFSETS['_pixel_selector'], pack('<H', 0x18))
    cpu.mem_write(VIDEO, INITIAL)
    for reg, value in zip(ARGS, (source, dest, step, count)):
        cpu.reg_write(reg, value & 0xffffffff)
    for reg, value in SAVED.items():
        cpu.reg_write(reg, value)
    cpu.reg_write(r.UC_X86_REG_ESP, STACK)
    width = right - left + 1
    measured = ((width + 7) // 8) * bits
    rowbytes = (measured + 3) & ~3
    action = 2
    calls = []
    funcs = {FUNCTION_ADDRESSES[key]: key for key in
             ('_RowLen_', '_GetStackLow_', '_setplotaction_', '_StartDevice_', '_ResetDevice_')}
    funcs.update({LOCATE: 'setup', DRAW: 'draw', CAPTURE: 'capture'})

    def check_write(_cpu, _access, address, size, _value, _user):
        if (STACK - 0x1000 <= address and address + size <= STACK
                or address == DATA_OFFSETS['_graphics_error'] and size == 2):
            return
        raise AssertionError(f'Unexpected raster write at {address:#x}')

    def hook(cpu, addr, _size, _data):
        nonlocal action
        if base + GRAPHICS <= addr < base + 760:
            return
        name = funcs[addr]
        calls.append(name)
        a, d, b, c = (cpu.reg_read(reg) for reg in ARGS)
        if name == '_RowLen_':
            assert a == width
            cpu.reg_write(r.UC_X86_REG_EAX, measured)
        elif name == '_GetStackLow_':
            cpu.reg_write(r.UC_X86_REG_EAX, STACK - limit)
        elif name == '_setplotaction_':
            cpu.reg_write(r.UC_X86_REG_EAX, action)
            action = a
        elif name == 'setup':
            assert a == left and b == 0 and action == 3
            row = unpack('<h', pack('<H', d & 0xffff))[0]
            cpu.mem_write(DATA_OFFSETS['_pixel_address'], pack('<I', VIDEO + pixel(row)))
            cpu.mem_write(DATA_OFFSETS['_pixel_bit_offset'], pack('<h', left & 7))
        elif name in ('capture', 'draw'):
            ptr = cpu.reg_read(r.UC_X86_REG_EDI)
            es = cpu.reg_read(r.UC_X86_REG_ES)
            si = cpu.reg_read(r.UC_X86_REG_ESI) & 0xffff
            assert c == width
            if name == 'capture':
                assert (si, es, d, b) == (0x18, 0x10, left & 7, 0)
                video, buffer = a, ptr
            else:
                assert (si, es, d, b) == (0x10, 0x18, (left & 7) << 8, rowbytes // bits)
                video, buffer = ptr, a
            assert VIDEO <= video and video + rowbytes <= VIDEO + len(INITIAL)
            assert buffer == STACK - 72 - rowbytes
            cpu.mem_write(ptr, bytes(cpu.mem_read(a, rowbytes)))
            cpu.reg_write(r.UC_X86_REG_EDI, 0x11223344)
        if addr in (LOCATE, CAPTURE, DRAW):
            # setup preserves ECX, which carries the draw width across the call.
            for reg in (ARGS[:3] if addr == LOCATE else ARGS):
                cpu.reg_write(reg, 0xaabbccdd)
        sp = cpu.reg_read(r.UC_X86_REG_ESP)
        cpu.reg_write(r.UC_X86_REG_ESP, sp + 4)
        cpu.reg_write(r.UC_X86_REG_EIP, read32(sp))

    cpu.hook_add(UC_HOOK_MEM_WRITE, check_write)
    cpu.hook_add(UC_HOOK_CODE, hook)
    cpu.emu_start(base + GRAPHICS, STOP, count=5000)
    assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP and cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 12
    assert read32(STACK + 12) == 0xfeedabcd
    assert all(cpu.reg_read(reg) == value for reg, value in SAVED.items())
    expected = bytearray(INITIAL)
    trace = ['_RowLen_', '_GetStackLow_']
    # Saved registers, ENTER and four spilled arguments occupy 72 bytes.
    enough = limit - 72 - rowbytes > 256
    if enough:
        trace += ['_setplotaction_', '_StartDevice_']
        for i in range(count):
            start, end = pixel(source + i * step), pixel(dest + i * step)
            expected[end:end + rowbytes] = expected[start:start + rowbytes]
            trace += ['setup', 'capture', 'setup', 'draw']
        trace += ['_ResetDevice_', '_setplotaction_']
    error = unpack('<h', cpu.mem_read(DATA_OFFSETS['_graphics_error'], 2))[0]
    screen = cpu.mem_read(VIDEO, len(INITIAL))
    assert screen == expected and calls == trace and action == 2
    assert error == (0 if enough else -5)
    return calls, screen, error


def check(image, compiled):
    if sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Wrong reference image')
    raw = ORIGINAL + 0x25600
    original = image[raw:raw + SIZE]
    cases = [(s, d, step, count, left, left + width - 1, bits)
             for s, d, step in ((0, 10, 1), (10, 0, -1), (1, 1, 1), (1, 0, 1), (2, 3, -1))
             for count in (0, 1, 3) for left, width in ((0, 1), (3, 8), (7, 19)) for bits in (1, 2, 4)]
    trials = [(case, 0x2000) for case in cases]
    for case in cases[::9]:
        trials.extend((case, limit) for limit in (300, 330, 332, 333, 350, 400))
    for case, limit in trials:
        assert run(original, ORIGINAL, case, limit) == run(compiled, BASE, case, limit), (case, limit)
    return len(trials)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    cases = check(args.executable.read_bytes(), bind_scroll_module(args.object.read_bytes(), BASE))
    print(f'PASS: {cases} graphics row comparisons')


if __name__ == '__main__':
    main()
