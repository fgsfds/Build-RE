"""Exercise the compiled linear and planar pixel paths with a recorded VGA bus."""
import argparse
from pathlib import Path
from struct import pack

from unicorn import UC_HOOK_INSN, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MEM_READ
from unicorn import x86_const as r

from check_bios_display import STACK, STOP, bind_display_routines, display_machine
from verify_c_leaf import DATA_OFFSETS

WRITE, READ = 'plotpixel_', 'getpixel_'
PLANAR, LINEAR = 0xa0000, 0xb8000


def exercise(code, chain, x, y, color):
    cpu = display_machine(code)
    trace = []
    row = 0x200 + 320 * y
    address = PLANAR + row + (x >> 2) if chain else LINEAR + row + x
    cpu.mem_write(DATA_OFFSETS['_chainstat'], bytes([chain]))
    cpu.mem_write(DATA_OFFSETS['_chainplace'], pack('<I', PLANAR))
    cpu.mem_write(DATA_OFFSETS['_frameplace'], pack('<I', LINEAR))
    cpu.mem_write(DATA_OFFSETS['_ylookup'] + 4 * y, pack('<I', row))
    cpu.mem_write(address - 1, b'\x55\x5a\xaa')

    def output(cpu, port, size, value, _):
        trace.append(('out', port, size, value))

    def aperture(cpu, access, offset, size, value, _):
        if access == UC_MEM_READ:
            trace.append(('read', offset, size))
        else:
            trace.append(('write', offset, size, value))

    cpu.hook_add(UC_HOOK_INSN, output, None, 1, 0, r.UC_X86_INS_OUT)
    cpu.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, aperture, begin=PLANAR, end=0xcffff)
    saved = {r.UC_X86_REG_ECX: 0x55aa55aa, r.UC_X86_REG_EDI: 0x1357, r.UC_X86_REG_ESI: 0x2468}
    for name in (WRITE, READ):
        for reg, value in saved.items():
            cpu.reg_write(reg, value)
        cpu.reg_write(r.UC_X86_REG_ESP, STACK)
        cpu.reg_write(r.UC_X86_REG_EAX, x & 0xffffffff)
        cpu.reg_write(r.UC_X86_REG_EDX, y)
        cpu.reg_write(r.UC_X86_REG_EBX, 0xfedcba00 | color)
        cpu.emu_start(code[name][0], STOP, count=90)
        assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
        assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
        assert all(cpu.reg_read(reg) == value for reg, value in saved.items())
        assert cpu.mem_read(address - 1, 3) == bytes([0x55, color, 0xaa])
    assert cpu.reg_read(r.UC_X86_REG_AL) == color
    if chain:
        plane = x & 3
        assert trace == [('out', 0x3c4, 2, 2 | (0x100 << plane)), ('write', address, 1, color),
                         ('out', 0x3ce, 2, 4 | (plane << 8)), ('read', address, 1)], trace
    else:
        assert trace == [('write', address, 1, color), ('read', address, 1)], trace


def check(exe, build):
    pixels = (build / 'pixels.obj').read_bytes()
    ports = (build / 'portio.obj').read_bytes()
    code = bind_display_routines(exe, {WRITE: pixels, READ: pixels, 'outpw_': ports})
    count = 0
    for chain in (0, 1, 0x80):
        for x in (-1, 0, 1, 2, 3, 4, 319):
            for y, color in ((0, 0), (7, 0x81), (31, 0xff)):
                exercise(code, chain, x, y, color)
                count += 1
    return count


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must remain enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    print(f'PASS: {check(args.exe.read_bytes(), args.build)} linear and planar pixel round trips')
