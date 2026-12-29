"""Check DOS path splitting and assembly through the linked runtime entries."""
import argparse
from pathlib import Path
from struct import pack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn import x86_const as r

from check_spawn_process import REGS, SAVED, STACK, RETURN
from check_start_hook import image
from verify_c_leaf import FUNCTION_ADDRESSES

INPUT, OUTPUT, SLOTS = 0x310000, 0x320000, 0x321000
GUARD = b'\xa5' * 8


def invoke(cpu, name, args, expected):
    stack = pack('<' + 'I' * (len(args) - 3), RETURN, *args[4:])
    cpu.mem_write(STACK, stack + GUARD)
    cpu.mem_write(OUTPUT - len(GUARD), GUARD + b'\xcc' * len(expected) + GUARD)
    for reg, value in zip(REGS, args):
        cpu.reg_write(reg, value)
    for reg in SAVED:
        cpu.reg_write(reg, 0x12340000 + reg)
    cpu.reg_write(r.UC_X86_REG_ESP, STACK)
    cpu.emu_start(FUNCTION_ADDRESSES[name], RETURN, count=20000)
    assert cpu.reg_read(r.UC_X86_REG_EIP) == RETURN
    assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + len(stack)
    assert cpu.mem_read(STACK + len(stack), len(GUARD)) == GUARD
    assert all(cpu.reg_read(reg) == 0x12340000 + reg for reg in SAVED)
    assert cpu.reg_read(r.UC_X86_REG_ES) == 0x10
    result = cpu.mem_read(OUTPUT - len(GUARD), len(expected) + 2 * len(GUARD))
    assert result == GUARD + expected + GUARD, (name, expected, result)


def split(cpu, path, parts):
    cpu.mem_write(INPUT, path + b'\0')
    # Omitted outputs consume no buffer space and leave their pointer slots untouched.
    slots = bytearray(b'\xcc' * 16)
    cpu.mem_write(SLOTS - len(GUARD), GUARD + slots + GUARD)
    expected = b''
    args = [INPUT, OUTPUT]
    for i, part in enumerate(parts):
        args.append(0 if part is None else SLOTS + 4*i)
        if part is not None:
            slots[4*i:4*i+4] = pack('<I', OUTPUT + len(expected))
            expected += part + b'\0'
    invoke(cpu, '_splitpath2_', args, expected)
    assert cpu.reg_read(r.UC_X86_REG_EAX) == OUTPUT + len(expected)
    assert cpu.mem_read(SLOTS - len(GUARD), 16 + 2 * len(GUARD)) == GUARD + slots + GUARD


def make(cpu, parts, expected):
    args = [OUTPUT]
    for i, part in enumerate(parts):
        address = INPUT + 256*i
        args.append(0 if part is None else address)
        if part is not None:
            cpu.mem_write(address, part + b'\0')
    invoke(cpu, '_makepath_', args, expected + b'\0')


def check(memory):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, len(memory))
    cpu.mem_write(0, memory)
    cpu.mem_write(0x1000, pack('<QQQ', 0, 0x00cf9a000000ffff, 0x00cf92000000ffff))
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, 0x1000, 23, 0))
    for reg in (r.UC_X86_REG_DS, r.UC_X86_REG_ES, r.UC_X86_REG_SS):
        cpu.reg_write(reg, 0x10)

    splits = [
        (b'', (b'', b'', b'', b'')),
        (b'run', (b'', b'', b'run', b'')),
        (b'D:run.exe', (b'D:', b'', b'run', b'.exe')),
        (b'\\v.1/sub\\a.b.c', (b'', b'\\v.1/sub\\', b'a.b', b'.c')),
        (b'/dir.name/', (b'', b'/dir.name/', b'', b'')),
        (b'.hidden', (b'', b'', b'', b'.hidden')),
        (b'file.', (b'', b'', b'file', b'.')),
        (b'C:/bin/tool.com', (None, None, b'tool', b'.com')),
        (b'C:/bin/tool.com', (b'C:', b'/bin/', None, None)),
        (b'C:/bin/tool.com', (None, None, None, None)),
        (b'a' * 146 + b'.x', (b'', b'', b'a' * 146, b'.x')),
        (b'd' * 146 + b'/' + b'a' * 147 + b'.' + b'x' * 150,
         (b'', b'd' * 146, b'a' * 146, b'.' + b'x' * 145)),
    ]
    builds = [
        ((None, None, None, None), b''),
        ((b'', b'', b'run', b''), b'run'),
        ((b'D:', None, b'run', b'exe'), b'D:run.exe'),
        ((b'C', b'bin', b'run', b'.com'), b'C:bin\\run.com'),
        ((None, b'/a\\b/', b'\\c\\d', None), b'/a/b/c/d'),
        ((None, b'\\a/b', b'c/d', b'txt'), b'\\a\\b\\c\\d.txt'),
        ((None, b'/dir', None, None), b'/dir/'),
        ((None, None, None, b'log'), b'.log'),
        ((b'C', b'\\', b'a.b', b'.c'), b'C:\\a.b.c'),
    ]
    for path, parts in splits:
        split(cpu, path, parts)
    for parts, expected in builds:
        make(cpu, parts, expected)
    print(f'PASS: {len(splits)} DOS path splits and {len(builds)} path builds')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    check(image(parser.parse_args().executable.read_bytes()))
