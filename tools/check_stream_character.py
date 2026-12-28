"""Exercise the linked fputc body with allocation, errno and flush callbacks."""
import argparse
from itertools import product
from pathlib import Path
from struct import pack, unpack

from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn import x86_const as r

from verify_c_leaf import FUNCTION_ADDRESSES, LEAVES, bind_leaf_details

ENTRY = FUNCTION_ADDRESSES['fputc_']
RAW, SIZE = LEAVES['fputc_']
ALLOCATE, ERRNO, FLUSH = (FUNCTION_ADDRESSES[name] for name in
                          ('allocate_stream_buffer_', 'set_errno_', 'flush_stream_'))
STREAM, BUFFER, REBASED, STACK, STOP = 0x200000, 0x210000, 0x280000, 0x3ff000, 0x3fff00
SAVED = (r.UC_X86_REG_EBX, r.UC_X86_REG_ECX, r.UC_X86_REG_ESI,
         r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)


def cases():
    for ch, flags in product((0, 10, 0xff, 0x10a, -1), (0, 2, 0x42, 0x202, 0x402, 0x242)):
        for capacity, used in ((4, None), (4, 1), (4, 2), (4, 3), (1, 0)):
            yield ch, flags, capacity, used, 0
    # Fail the inserted CR, the following LF, or the only byte.
    yield 10, 2, 1, 0, 1
    yield 10, 2, 1, 0, 2
    yield 0xff, 0x402, 4, 0, 1


def expected(ch, flags, capacity, used, fail):
    calls = []
    if not flags & 2:
        return 0xffffffff, flags | 0x20, used, [('errno', 4)], []
    if used is None:
        calls.append(('allocate', STREAM))
        used = 0
    writes = []
    flushes = 0
    if ch == 10 and not flags & 0x40:
        writes.append(13)
    writes.append(ch & 255)
    for i in range(len(writes)):
        used += 1
        final = i == len(writes) - 1
        line_flush = flags & 0x400 or (ch == 10 and flags & 0x200)
        if used == capacity or (final and line_flush):
            calls.append(('flush', used))
            flushes += 1
            if flushes == fail:
                return 0xffffffff, flags | 0x1000, used, calls, writes[:i + 1]
            used = 0
    return ch & 255, flags | 0x1000, used, calls, writes


def stream(flags, capacity, used):
    return pack('<6I', BUFFER + used if used is not None else 0, used or 0,
                BUFFER if used is not None else 0, flags, 7, capacity)


def replay(body, start):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(start, bytes(body))
    for callback in (ALLOCATE, ERRNO, FLUSH):
        cpu.mem_write(callback, b'\xc3')
    visited = set()
    calls = []
    saved = {reg: 0x11111111 * i for i, reg in enumerate(SAVED, 1)}

    def hook(machine, address, _size, _data):
        if start <= address < start + SIZE:
            visited.add(address - start)
            return
        arg = machine.reg_read(r.UC_X86_REG_EAX)
        if address == ERRNO:
            calls.append(('errno', arg))
        elif address == ALLOCATE:
            calls.append(('allocate', arg))
            machine.mem_write(STREAM, pack('<3I', BUFFER, 0, BUFFER))
            machine.reg_write(r.UC_X86_REG_EAX, BUFFER)
        else:
            assert address == FLUSH and arg == STREAM
            ptr, n = unpack('<II', machine.mem_read(STREAM, 8))
            assert ptr == BUFFER + n and 0 < n <= capacity
            assert unpack('<I', machine.mem_read(STREAM + 12, 4))[0] == flags | 0x1000
            before = (b'\xa5' * (used or 0) + bytes(writes))
            offset = sum(length for name, length in calls if name == 'flush')
            assert machine.mem_read(BUFFER, n) == before[offset:offset + n], case
            calls.append(('flush', n))
            failed = sum(name == 'flush' for name, _ in calls) == fail
            machine.reg_write(r.UC_X86_REG_EAX, int(failed))
            if not failed:
                machine.mem_write(STREAM, pack('<II', BUFFER, 0))

    cpu.hook_add(UC_HOOK_CODE, hook)
    for number, case in enumerate(cases(), 1):
        ch, flags, capacity, used, fail = case
        result, new_flags, count, trace, writes = expected(*case)
        calls.clear()
        memory = bytearray(b'\xa5' * (capacity + 2))
        cpu.mem_write(BUFFER - 1, bytes(memory))
        cpu.mem_write(STREAM, stream(flags, capacity, used))
        cpu.mem_write(STACK, pack('<I', STOP))
        cpu.reg_write(r.UC_X86_REG_ESP, STACK)
        cpu.reg_write(r.UC_X86_REG_EAX, ch & 0xffffffff)
        cpu.reg_write(r.UC_X86_REG_EDX, STREAM)
        for reg, value in saved.items():
            cpu.reg_write(reg, value)
        cpu.emu_start(start, STOP, count=128)
        assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP and cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
        assert all(cpu.reg_read(reg) == value for reg, value in saved.items()), case
        assert cpu.reg_read(r.UC_X86_REG_EAX) == result and calls == trace, (case, calls, trace)
        assert cpu.mem_read(STREAM, 24) == stream(new_flags, capacity, count), case
        for i, byte in enumerate(writes):
            memory[1 + ((used or 0) + i) % capacity] = byte
        assert cpu.mem_read(BUFFER - 1, len(memory)) == memory, case
    assert visited == {ins.address for ins in Cs(CS_ARCH_X86, CS_MODE_32).disasm(body, 0)}
    return number


def check(exe, obj):
    for start in (ENTRY, REBASED):
        body, refs = bind_leaf_details(obj, 'fputc_', {}, address=start, functions=FUNCTION_ADDRESSES)
        assert len(body) == SIZE and not refs
        if start == ENTRY:
            assert body == exe[RAW:RAW + SIZE]
        count = replay(body, start)
    print(f'PASS: {count} fputc cases at two placements, all instructions reached')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    check(args.executable.read_bytes(), args.object.read_bytes())
