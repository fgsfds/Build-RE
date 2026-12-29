"""Verify GRAPH line setup and device fragments, stopping before raster execution."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
import verify_c_leaf as v

ORIGINAL, COPY, STACK, STOP = 0x73988, 0x100000, 0x3ff000, 0x3fff00
ARGS = (r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX)
SAVED = (r.UC_X86_REG_ESI, r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)
ERROR = v.DATA_OFFSETS['_graphics_error']
BOUND = v.FUNCTION_ADDRESSES['_GetStackLow_']


def expected_line(pattern, major, minor, across, down, plot):
    # Fragments come from the active display device. Verify all three
    # lengths, the signed step values and both branches back to the start.
    line = bytearray()
    if pattern != -1:
        line += bytes([0x66, 0xd1, 0xc3, 0x73, len(plot)])
    line += plot
    line += bytes([0x4a, 0x7c, len(across) + len(down) + 16])
    line += across
    line += b'\x81\xee' + pack('<i', minor)
    line += pack('<Bb', 0x7f, -len(line) - 2)
    line += b'\x81\xc6' + pack('<i', major)
    line += down
    line += pack('<BbB', 0xeb, -len(line) - 2, 0xc3)
    return bytes(line)


def exercise(code, base, pattern, steps, lengths, headroom):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(base, code)
    cpu.mem_write(0x1000, pack('<4Q', 0, 0x00cf9b000000ffff, 0x00cf93000000ffff, 0x00cf93000000ffff))
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, 0x1000, 31, 0))
    for reg, selector in ((r.UC_X86_REG_CS, 8), (r.UC_X86_REG_DS, 16), (r.UC_X86_REG_SS, 16),
                          (r.UC_X86_REG_ES, 16)):
        cpu.reg_write(reg, selector)
    major, minor = steps
    surface, selector, color, mask = 0x24156, 24, -125, -2047
    parts = tuple(bytes(range(i, i + n)) for i, n in zip((1, 41, 81), lengths))
    addresses = (0x200001, 0x210001, 0x220001)
    for address, part in zip(addresses, parts):
        cpu.mem_write(address - 1, bytes([len(part)]) + part)
    stack = pack('<Ii2i4I', STOP, mask, major, minor, *addresses, 0xdeadbeef)
    cpu.mem_write(STACK, stack)
    cpu.reg_write(r.UC_X86_REG_ESP, STACK)
    for reg in SAVED:
        cpu.reg_write(reg, 0xa5000000 + reg)
    for reg, value in zip(ARGS, (surface, selector, color, pattern)):
        cpu.reg_write(reg, value & 0xffffffff)
    size = (sum(lengths) + 28) & ~3
    calls = []
    buffers = []
    cpu.mem_write(BOUND, b'\xc3')

    def hook(uc, address, insn_size, _data):
        if address == BOUND:
            top = uc.reg_read(r.UC_X86_REG_ESP) + 4
            calls.append(top)
            uc.reg_write(ARGS[0], top - size - headroom)
        elif address == base + 438:
            # Inspect the finished raster loop as data. Never execute it.
            slot = uc.reg_read(r.UC_X86_REG_EBP) - 36
            ptr, = unpack('<I', uc.mem_read(slot, 4))
            if ptr != calls[0] - size or ptr != uc.reg_read(r.UC_X86_REG_ESP):
                raise ValueError('Incorrect allocation or line start')
            regs = (r.UC_X86_REG_EDI, r.UC_X86_REG_ES, ARGS[0], ARGS[2], ARGS[3], ARGS[1], SAVED[0])
            state = tuple(uc.reg_read(reg) for reg in regs)
            line = expected_line(pattern, major, minor, *parts)
            if len(line) > size or line != bytes(uc.mem_read(ptr, len(line))):
                raise ValueError('Wrong device fragments, steps or raster branches')
            buffers.append((line, state))
            uc.reg_write(r.UC_X86_REG_EIP, address + insn_size)

    for addr in (BOUND, base + 438):
        cpu.hook_add(UC_HOOK_CODE, hook, begin=addr, end=addr)
    cpu.emu_start(base, STOP, count=2000)
    if (len(calls) != 1 or cpu.reg_read(r.UC_X86_REG_EIP) != STOP
            or cpu.reg_read(r.UC_X86_REG_ESP) != STACK + 28
            or any(cpu.reg_read(reg) != 0xa5000000 + reg for reg in SAVED)
            or cpu.reg_read(r.UC_X86_REG_ES) != 16 or cpu.reg_read(r.UC_X86_REG_DS) != 16
            or cpu.mem_read(STACK, len(stack)) != stack):
        raise ValueError('Unexpected stack probe, cleanup or register state')
    error, = unpack('<h', cpu.mem_read(ERROR, 2))
    if headroom <= 256:
        if buffers or error != -5:
            raise ValueError('Failed to reject a short stack')
    else:
        state = tuple(v & 0xffffffff for v in (surface, selector, color, pattern, mask, major // 2, major // 2))
        if error or len(buffers) != 1 or buffers[0][1] != state:
            raise ValueError('Unexpected pixel or line state')
    return buffers, error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    image = args.reference.read_bytes()
    if sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Wrong reference executable')
    original = image[0x98f88:0x99148]
    candidate, _ = v.bind_line_kernel(args.object.read_bytes(), COPY)
    count = 0
    for pattern in (-1, 0, 0x5555, -32768):
        for steps in ((0, 0), (8, 4), (42, 42), (634, 6)):
            for lengths in ((1, 2, 3), (4, 4, 4), (8, 9, 10), (19, 15, 11)):
                for headroom in (255, 256, 257, 1024):
                    case = pattern, steps, lengths, headroom
                    if exercise(candidate, COPY, *case) != exercise(original, ORIGINAL, *case):
                        raise ValueError(f'Line dispatch differs for {case}')
                    count += 1
    print(f'PASS: {count} line-buffer cases')


if __name__ == '__main__':
    main()
