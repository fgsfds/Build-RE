"""Check the send queue drain, PIC mask and UART shutdown at the DOS ABI."""
import argparse
from pathlib import Path
from struct import pack

from unicorn import UC_HOOK_INSN
from unicorn.x86_const import UC_X86_INS_IN, UC_X86_INS_OUT

from check_start_hook import DS, image
from differential import Contract, Machine
from le_fixups import read_le_fixups
from verify_c_leaf import (DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES,
                           bind_leaf_details, verify_leaf_relocations)

SYMBOL = 'shutdown_serial_network_'
ENTRY = FUNCTION_ADDRESSES[SYMBOL]
CONTRACT = Contract(ENTRY, 0x3fff00, 0x3f0000, 4, instruction_limit=512,
                    preserved=('ebx', 'ecx', 'edx', 'esi', 'edi', 'ebp'), flags_mask=0x200)
HEAD, TAIL, PORT = 0x300000, 0x300002, 0x300004


def exercise(code, irq, pic, base, uart, queued):
    machine = Machine(CONTRACT, code)
    for name, value in (('_outbufplc', HEAD), ('_outbufend', TAIL),
                        ('_comport', PORT), ('_comvect', 0x08 + irq)):
        machine.write(DS + DATA_OFFSETS[name], pack('<I', value))
    machine.write(DS + DATA_OFFSETS['_serial_uses_uart'], bytes([uart]))
    machine.write(HEAD, pack('<HHH', 0, queued, base))

    def transmit(m):
        m.record('startcom')
        cursor = int.from_bytes(m.read(HEAD, 2), 'little')
        m.write(HEAD, pack('<H', cursor + 1))
        return {'eax': 0xfeedbeef}

    def interrupts(m, enabled):
        m.record('enable' if enabled else 'disable')
        return {'eflags': (m.register('eflags') & ~0x200) | (0x200 if enabled else 0)}

    def read_port(cpu, port, width, user):
        machine.record('in', port, width, machine.register('eflags') & 0x200)
        return pic

    def write_port(cpu, port, width, value, user):
        machine.record('out', port, width, value, machine.register('eflags') & 0x200)

    machine.stub(FUNCTION_ADDRESSES['startcom_'], transmit)
    machine.stub(FUNCTION_ADDRESSES['disable_interrupts_'], lambda m: interrupts(m, False))
    machine.stub(FUNCTION_ADDRESSES['enable_interrupts_'], lambda m: interrupts(m, True))
    machine.stub(FUNCTION_ADDRESSES['uninstallbicomhandlers_'], lambda m: m.record('uninstall'))
    hooks = [machine.cpu.hook_add(UC_HOOK_INSN, read_port, None, 1, 0, UC_X86_INS_IN),
             machine.cpu.hook_add(UC_HOOK_INSN, write_port, None, 1, 0, UC_X86_INS_OUT)]
    try:
        result = machine.run(dict(eax=0x12345678, ebx=0x91234567, ecx=0x23456789, edx=0x34567890,
                                  esi=0x456789ab, edi=0x56789abc, ebp=0x6789abcd, eflags=0x202))
    finally:
        for hook in hooks:
            machine.cpu.hook_del(hook)
    expected = [('startcom',)] * queued
    expected.extend([('disable',), ('in', 0x21, 1, 0), ('out', 0x21, 1, pic | (1 << irq), 0)])
    if uart:
        expected.extend([('out', base + 1, 1, 0, 0), ('out', base + 4, 1, 0, 0)])
    expected.extend([('enable',), ('uninstall',)])
    assert result.calls == tuple(expected), (result.calls, expected)
    assert result.registers['eflags'] == 0x200
    assert machine.read(HEAD, 6) == pack('<HHH', queued, queued, base)


def check(executable, obj):
    memory = image(executable)
    raw, size = LEAVES[SYMBOL]
    code, refs = bind_leaf_details(obj, SYMBOL, DATA_OFFSETS, address=ENTRY, functions=FUNCTION_ADDRESSES)
    assert len(code) == size and code == executable[raw:raw + size]
    verify_leaf_relocations(code, refs, read_le_fixups(executable)['pointers'], ENTRY)
    candidate, _ = bind_leaf_details(obj, SYMBOL, {k: DS + v for k, v in DATA_OFFSETS.items()},
                                     address=ENTRY, functions=FUNCTION_ADDRESSES)
    cases = [(irq, pic, port, uart, count) for irq in range(8)
             for pic, port, uart, count in ((0, 0x3f8, 1, 0), (0xff, 0x2f8, 0, 3),
                                            (0x55, 0x3e8, 0x80, 1), (0xaa, 0x2e8, 0, 0))]
    for body in (bytes(memory[ENTRY:ENTRY + size]), candidate):
        for case in cases:
            exercise(body, *case)
    return len(cases)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    parser.add_argument('obj', type=Path)
    args = parser.parse_args()
    count = check(args.exe.read_bytes(), args.obj.read_bytes())
    print(f'PASS: {count} original and {count} restored serial shutdown cases')
