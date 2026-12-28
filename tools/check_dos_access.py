"""Verify DOS access checking with a stubbed attribute service and errno call."""
import argparse
from pathlib import Path
from struct import pack

from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_INTR, UC_MODE_32, Uc
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX,
    UC_X86_REG_EFLAGS, UC_X86_REG_EIP, UC_X86_REG_ESP,
)

from check_start_hook import DS, image
from le_fixups import read_le_fixups
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, bind_leaf_details, verify_leaf_relocations

STACK, STOP = 0x3ff000, 0x3fff00
CASES = [(mode, attrs, error) for mode in (0, 2, 4, 6, 0x100, 0x102)
         for attrs in (0, 1, 0x26, 0x27) for error in (0, 5)]


def exercise(memory, entry, body):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, len(memory))
    cpu.mem_write(0, memory)
    cpu.mem_write(entry, body)

    dosret0_args = []

    def dosret0_hook(uc, *_):
        dosret0_args.append((uc.reg_read(UC_X86_REG_EAX), uc.reg_read(UC_X86_REG_EDX)))
        uc.reg_write(UC_X86_REG_EAX, 0xffffffff)

    cpu.hook_add(UC_HOOK_CODE, dosret0_hook, begin=FUNCTION_ADDRESSES['dosret0_'],
                 end=FUNCTION_ADDRESSES['dosret0_'])
    cpu.mem_write(FUNCTION_ADDRESSES['dosret0_'], b'\xc3')

    def dos_43h(uc, interrupt, _):
        assert interrupt == 0x21 and uc.reg_read(UC_X86_REG_EAX) == 0x4300
        assert uc.reg_read(UC_X86_REG_EDX) == 0x1234 and uc.reg_read(UC_X86_REG_EBX) == mode
        flags = uc.reg_read(UC_X86_REG_EFLAGS)
        uc.reg_write(UC_X86_REG_EAX, 0xfeed0000 | (error or 0x4321))
        uc.reg_write(UC_X86_REG_ECX, 0xbeef0000 | attrs)
        uc.reg_write(UC_X86_REG_EFLAGS, flags | 1 if error else flags & ~1)

    cpu.hook_add(UC_HOOK_INTR, dos_43h)
    for mode, attrs, error in CASES:
        dosret0_args.clear()
        cpu.mem_write(STACK, pack('<I', STOP))
        cpu.reg_write(UC_X86_REG_ESP, STACK)
        cpu.reg_write(UC_X86_REG_EAX, 0x1234)
        cpu.reg_write(UC_X86_REG_EDX, mode)
        cpu.reg_write(UC_X86_REG_EBX, 0xabcd4567)
        cpu.reg_write(UC_X86_REG_ECX, 0x56781234)
        cpu.emu_start(entry, STOP, count=80)
        assert cpu.reg_read(UC_X86_REG_EIP) == STOP
        assert cpu.reg_read(UC_X86_REG_ESP) == STACK + 4
        assert cpu.reg_read(UC_X86_REG_EAX) == 0xffffffff
        assert cpu.reg_read(UC_X86_REG_EBX) == 0xabcd4567
        assert cpu.reg_read(UC_X86_REG_ECX) == 0x56781234
        # The denial path clears AL and writes 6 to AH. A DOS error
        # bypasses both mode tests and keeps the original error word.
        denied = (mode & 2) and (attrs & 1)
        if error:
            expected = error, 0xffff
        elif denied:
            expected = 0x600, 0xffff
        else:
            expected = 0x4321, 0
        assert dosret0_args == [expected], (mode, attrs, error, dosret0_args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    exe, obj = args.executable.read_bytes(), args.object.read_bytes()
    memory = image(exe)
    pointers = read_le_fixups(exe)['pointers']
    loaded = {name: DS + offset for name, offset in DATA_OFFSETS.items()}
    raw, size = LEAVES['access_']
    entry = raw - 0x25600
    code, refs = bind_leaf_details(obj, 'access_', DATA_OFFSETS, address=entry,
                                   functions=FUNCTION_ADDRESSES)
    assert size == len(code) == 59 and code == exe[raw:raw + size]
    verify_leaf_relocations(code, refs, pointers, entry)
    # Carry, a read-only request and a writable file all join the same
    # translation block. It has no independent relocated entry.
    for offset, branch in ((12, 0x72), (17, 0x74), (22, 0x74)):
        assert code[offset] == branch and offset + 2 + code[offset + 1] == 29
    assert entry + 29 not in pointers.values()
    body, _ = bind_leaf_details(obj, 'access_', loaded, address=entry,
                                functions=FUNCTION_ADDRESSES)
    for code in (memory[entry:entry + len(body)], bytes(body)):
        exercise(memory, entry, code)
    print(f'PASS: {len(body)} exact bytes, {len(refs)} LE relocations, {len(CASES)} original and {len(CASES)} restored access cases')


if __name__ == '__main__':
    main()
