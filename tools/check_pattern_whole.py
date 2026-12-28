"""Exercise the complete Watcom planar span loop in isolated synthetic memory."""
import argparse
from itertools import product
from pathlib import Path
from struct import pack

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_INSN, UC_HOOK_MEM_WRITE, UC_MODE_32
from unicorn import x86_const as x

from match_objects import read_object
from omf_fixups import Fixup, read_externals, read_fixups

START, STOP, VIDEO, STACK = 0x1000, 0x2000, 0x5000, 0x8000
PORT = 0x3ce


def routine(blob):
    segments, publics = read_object(blob)
    # The sole external has zero addend. Map the test flag at its unlinked
    # address so the object runs without rewriting the instruction.
    if (publics != [(1, 0, 'draw_pattern_whole_')]
            or read_externals(blob) != [None, '_pattern_transparent']
            or read_fixups(blob) != [Fixup(1, 18, 4, 9, False, (1, 2), (2, 1), 0)]):
        raise ValueError('Unexpected whole-pattern entry or transparency binding')
    code = bytes(segments[1]['data'])
    if len(code) != 69 or code[18:22] != bytes(4):
        raise ValueError('Unexpected pattern code size or flag addend')
    return code


def check(code, pixels, transparent, pattern, color):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x10000)
    cpu.mem_write(START, code)
    cpu.mem_write(STACK, pack('<I', STOP))
    cpu.mem_write(0, pack('<H', transparent))
    cpu.mem_write(VIDEO - 1, b'\xa5' * 66)
    cpu.reg_write(x.UC_X86_REG_EBP, pixels)
    cpu.reg_write(x.UC_X86_REG_EBX, color << 8 | pattern)
    cpu.reg_write(x.UC_X86_REG_ESP, STACK)
    cpu.reg_write(x.UC_X86_REG_EDI, VIDEO)
    cpu.reg_write(x.UC_X86_REG_EDX, PORT)
    events = []

    def output(cpu, port, size, value, data):
        events.append(('out', port, size, value))

    def store(cpu, access, address, size, value, data):
        if not STACK - 12 <= address < STACK:
            events.append(('write', address, size, value))

    cpu.hook_add(UC_HOOK_INSN, output, None, 1, 0, x.UC_X86_INS_OUT)
    cpu.hook_add(UC_HOOK_MEM_WRITE, store)
    cpu.emu_start(START, STOP, count=2048)

    count = pixels // 8
    expected = []
    if count:
        passes = [(pattern, color)]
        if not transparent:
            passes.insert(0, (pattern ^ 255, 0))
        for mask, value in passes:
            expected.append(('out', PORT, 2, mask << 8 | 8))
            expected.extend(('write', VIDEO + i, 1, value) for i in range(count))
    if (events != expected or cpu.reg_read(x.UC_X86_REG_EDI) != VIDEO + count
            or cpu.reg_read(x.UC_X86_REG_EIP) != STOP or cpu.reg_read(x.UC_X86_REG_ESP) != STACK + 4
            or cpu.reg_read(x.UC_X86_REG_ECX) != 0 or cpu.reg_read(x.UC_X86_REG_EBP) != pixels
            or cpu.mem_read(VIDEO - 1, count + 2) != bytes([165] + [color] * count + [165])):
        raise ValueError(f'Pattern loop differs for {pixels=} {transparent=} {pattern=} {color=}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('object', type=Path)
    code = routine(parser.parse_args().object.read_bytes())
    sizes = (0, 1, 7, 8, 9, 15, 16, 17, 31, 64, 255, 512)
    cases = list(product(sizes, (0, 1, 256), (0, 0x3c, 255), (0, 0xf6)))
    for case in cases:
        check(code, *case)
    print(f'PASS: {len(cases)} whole-pattern cases')


if __name__ == '__main__':
    main()
