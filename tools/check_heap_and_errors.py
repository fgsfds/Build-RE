"""Check the Watcom heap flag exchange and both error address accessors."""
import argparse
from pathlib import Path
from struct import pack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn import x86_const as r

from check_start_hook import DS, image
from verify_c_leaf import DATA_OFFSETS, LEAVES, bind_leaf_details

STACK, STOP = 0x3ff000, 0x3fff00
HEAP = '_heapenable_'
ERRORS = {'__get_errno_ptr_': '_errno', '__get_doserrno_ptr_': '__doserrno'}
GUARD = b'\xa5\x5a\x96\x69'


def call(cpu, entry, value):
    cpu.mem_write(STACK, pack('<I', STOP) + GUARD)
    cpu.reg_write(r.UC_X86_REG_ESP, STACK)
    cpu.reg_write(r.UC_X86_REG_EAX, value)
    cpu.reg_write(r.UC_X86_REG_EDX, 0xdeadbeef)
    cpu.emu_start(entry, STOP, count=32)
    assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
    assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
    assert cpu.reg_read(r.UC_X86_REG_EDX) == 0xdeadbeef
    assert cpu.mem_read(STACK + 4, 4) == GUARD
    return cpu.reg_read(r.UC_X86_REG_EAX)


def check(exe, build):
    memory = image(exe)
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, len(memory))
    loaded = {name: DS + offset for name, offset in DATA_OFFSETS.items()}
    entries = {}
    for filename, symbols in (('dosstate.obj', (HEAP,)), ('erraddr.obj', ERRORS)):
        blob = (build / filename).read_bytes()
        for symbol in symbols:
            raw, size = LEAVES[symbol]
            entry = raw - 0x25600
            # Check both the file operands and the loader's relocated DATA addresses.
            for offsets, expected in ((DATA_OFFSETS, exe[raw:raw + size]),
                                      (loaded, memory[entry:entry + size])):
                code, _ = bind_leaf_details(blob, symbol, offsets, address=entry)
                if code != expected:
                    raise ValueError(f'Runtime state bytes differ for {symbol}')
            cpu.mem_write(entry, bytes(code))
            entries[symbol] = entry

    flag = loaded['___heap_enabled']
    previous = 1
    assert memory[flag:flag + 4] == pack('<I', previous)
    cpu.mem_write(flag - 4, GUARD + pack('<I', previous) + GUARD)
    for value in (0, 1, 0x81234567, 0xffffffff, 0):
        assert call(cpu, entries[HEAP], value) == previous
        assert cpu.mem_read(flag - 4, 12) == GUARD + pack('<I', value) + GUARD
        previous = value

    first = loaded['__doserrno']
    assert loaded['_errno'] == first + 4
    block = GUARD + pack('<II', 0x12345678, 0x87654321) + GUARD
    cpu.mem_write(first - 4, block)
    for symbol, target in ERRORS.items():
        assert call(cpu, entries[symbol], 0xfeedabcd) == loaded[target]
        assert cpu.mem_read(first - 4, len(block)) == block


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    check(args.reference.read_bytes(), args.build)
    print('PASS: 5 heap flag exchanges and 2 runtime error addresses')
