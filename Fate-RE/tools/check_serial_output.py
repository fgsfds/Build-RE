"""Exercise the polling and IRQ paths that feed the serial transmit register."""
import argparse
from pathlib import Path
from struct import pack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_INSN
from unicorn import x86_const as r

from check_far_move import descriptor
from check_start_hook import DS, image
from le_fixups import read_le_fixups
from verify_c_leaf import (DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES,
                           bind_leaf_details, verify_leaf_relocations)

STOP, STACK, GDT = 0x3fc000, 0x3fd000, 0x3fe000
STATE, QUEUE, MASK = 0x300000, 0x310000, 16383
GETDS = FUNCTION_ADDRESSES['__GETDS']
POINTERS = dict(comport=STATE, outbufplc=STATE + 2, outbufend=STATE + 4,
                comresend=STATE + 6, comerror=STATE + 7, incnt=STATE + 8,
                comtype=STATE + 9, outbuf=QUEUE)


def cases(irq):
    # FIFO capacity, resend and error counters, queued bytes, expected writes,
    # final counters and number of bytes consumed from the ring.
    yield 1, 0, 0, b'', b'', (0, 0, 0)
    yield 1, 2, 2, b'X', b'\x83', (1, 2, 0)
    yield 1, 1, 2, b'X', b'\x8f', (0, 2, 0)
    yield 1, 0, 2, b'X', b'\x83', (0, 1, 0)
    yield 1, 0, 1, b'X', b'\xe5', (0, 0, 0)
    yield 1, 0, 0, b'\xffZ', b'\xff', (0, 0, 1)
    if irq:
        yield 16, 2, 2, b'\x00Z', b'\x83\x8f\x83\xe5\x00Z', (0, 0, 2)
        yield 16, 0, 0, bytes(range(18)), bytes(range(16)), (0, 0, 16)
    else:
        # The UART is busy. Neither priority traffic nor the ring may advance.
        yield 0, 2, 1, b'X', b'', (2, 1, 0)


def replay(code, entry, helper, irq):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(entry, code)
    for name, ptr in POINTERS.items():
        cpu.mem_write(DS + DATA_OFFSETS['_' + name], pack('<I', ptr))

    # IRQ entry starts with a foreign DS. Run the real __GETDS and IRETD.
    cpu.mem_write(GETDS, helper + pack('<H', 0x10))
    text = bytearray(descriptor(0))
    text[5] = 0x9b
    cpu.mem_write(GDT + 8, bytes(text) + descriptor(0) + descriptor(0x100000))
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, GDT, 0x1f, 0))
    cpu.reg_write(r.UC_X86_REG_CS, 8)
    cpu.reg_write(r.UC_X86_REG_SS, 0x10)
    cpu.reg_write(r.UC_X86_REG_DS, 0x18 if irq else 0x10)
    frame = pack('<III', STOP, 8, 0x643) if irq else pack('<I', STOP)
    saved = {r.UC_X86_REG_EBX: 0xa1234567, r.UC_X86_REG_EDX: 0x89abcdef}
    if irq:
        saved.update({r.UC_X86_REG_EAX: 0xc0010203, r.UC_X86_REG_EBP: 0x81234567,
                      r.UC_X86_REG_DS: 0x18})

    def read_port(machine, port, width, _):
        assert width == 1 and port == base + (2 if irq else 5)
        events.append(('read', port))
        return status.pop(0)

    def write_port(machine, port, width, value, _):
        assert width == 1 and machine.reg_read(r.UC_X86_REG_DS) == 0x10
        events.append((port, value))

    cpu.hook_add(UC_HOOK_INSN, read_port, None, 1, 0, r.UC_X86_INS_IN)
    cpu.hook_add(UC_HOOK_INSN, write_port, None, 1, 0, r.UC_X86_INS_OUT)
    count = 0
    for base, head in ((0x3f8, 13), (0x2f8, MASK)):
        for capacity, resend, error, data, output, final in cases(irq):
            tail = (head + len(data)) & MASK
            cpu.mem_write(STATE, pack('<HHHBBBB', base, head, tail, resend, error, 0xe5, capacity))
            for i, value in enumerate(data):
                cpu.mem_write(QUEUE + ((head + i) & MASK), bytes([value]))
            status = [0xc2, 0xc1] if irq else [0x60 if capacity else 0x20]
            events = []
            cpu.mem_write(STACK, frame)
            for reg, value in saved.items():
                cpu.reg_write(reg, value)
            cpu.reg_write(r.UC_X86_REG_ESP, STACK)
            cpu.reg_write(r.UC_X86_REG_EFLAGS, 0x402 if irq else 0x202)
            cpu.emu_start(entry, STOP, count=1600)
            assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
            assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + len(frame)
            assert all(cpu.reg_read(reg) == value for reg, value in saved.items())
            expected = [('read', base + (2 if irq else 5))]
            expected.extend((base, b) for b in output)
            if irq:
                assert cpu.reg_read(r.UC_X86_REG_EFLAGS) == 0x643
                expected.extend([('read', base + 2), (0x20, 0x20)])
            assert not status and events == expected, (events, expected)
            resend, error, consumed = final
            assert cpu.mem_read(STATE, 10) == pack('<HHHBBBB', base, (head + consumed) & MASK,
                                                    tail, resend, error, 0xe5, capacity)
            count += 1
    return count


def check(exe, build):
    memory = image(exe)
    pointers = read_le_fixups(exe)['pointers']
    loaded = {name: DS + offset for name, offset in DATA_OFFSETS.items()}
    helper = bytes(memory[GETDS:GETDS + 9])
    total = 0
    for unit, symbol, count in (('startcom', 'startcom_', 17), ('comhandl', 'comhandler_', 29)):
        blob = (build / (unit + '.obj')).read_bytes()
        raw, size = LEAVES[symbol]
        entry = raw - 0x25600
        code, refs = bind_leaf_details(blob, symbol, DATA_OFFSETS, address=entry,
                                       functions=FUNCTION_ADDRESSES)
        assert len(refs) == count and code == exe[raw:raw + size]
        verify_leaf_relocations(code, refs, pointers, entry)
        irq = unit == 'comhandl'
        total += replay(bytes(memory[entry:entry + size]), entry, helper, irq)
        for pc in (entry, 0x280000):
            body, _ = bind_leaf_details(blob, symbol, loaded, address=pc, functions=FUNCTION_ADDRESSES)
            replay(body, pc, helper, irq)
    print(f'PASS: {total} UART cases on original and two Watcom placements, 46 LE fields, '
          'transmit priority, FIFO limit, ring wrap, EOI and interrupt return')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must remain enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    check(args.exe.read_bytes(), args.build)
