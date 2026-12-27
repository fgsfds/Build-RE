"""Exercise the DOS spawn dispatcher through its native path and launch wrappers."""

import argparse
from pathlib import Path
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_INTR, UC_MODE_32
from unicorn.x86_const import (
    UC_X86_REG_DS, UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_EBX,
    UC_X86_REG_ECX, UC_X86_REG_EDI, UC_X86_REG_EDX, UC_X86_REG_EIP,
    UC_X86_REG_ES, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_GDTR, UC_X86_REG_SS,
)

from check_start_hook import DS, image
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES


PROGRAM, ARGV, ENVP = 0x310000, 0x310100, 0x310200
ARG1, ARG2, SHELL_RETURN = 0x310300, 0x310310, 0x3ff120
PATH, TAIL, ENVIRONMENT = 0x320000, 0x321000, 0x322000
ERRNO, INTERPRETER = 0x323000, 0x323010
ARGUMENTS = b'-SETUP TEST'
STACK, RETURN = 0x3ff000, 0x3fff00
SAVE, RESTORE = 0x3ff100, 0x3ff110
SAVED = (UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_EDI)
REGS = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)


def exercise(memory, mode, environment_ok, heap_path, expected, *,
             suffix=b'.EXE', attempts=(b'.EXE',), probe=None, relative=False):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, len(memory))
    cpu.mem_write(0, memory)
    cpu.mem_write(0x1000, pack('<QQQ', 0, 0x00cf9a000000ffff, 0x00cf92000000ffff))
    cpu.reg_write(UC_X86_REG_GDTR, (0, 0x1000, 23, 0))
    for reg in (UC_X86_REG_DS, UC_X86_REG_ES, UC_X86_REG_SS):
        cpu.reg_write(reg, 0x10)

    def put(address, value):
        cpu.mem_write(address, pack('<I', value))

    def get(address):
        return unpack('<I', cpu.mem_read(address, 4))[0]

    def string(address):
        return bytes(cpu.mem_read(address, 144)).split(b'\0', 1)[0]

    program = (b'FATE' if relative else b'C:\\DOS\\FATE') + suffix
    stem = b'.\\FATE' if relative else b'C:\\DOS\\FATE'
    path_size = len(program) + 154
    for address, data in ((PROGRAM, program), (ARG1, b'-SETUP'), (ARG2, b'TEST'),
                          (INTERPRETER, b'C:\\COMMAND.COM')):
        cpu.mem_write(address, data + b'\0')
    cpu.mem_write(ARGV, pack('<4I', PROGRAM, ARG1, ARG2, 0))
    cpu.mem_write(DS + DATA_OFFSETS['_dos_major_version'], b'\x05')
    cpu.mem_write(SHELL_RETURN, b'\xc3')
    put(DS + DATA_OFFSETS['_environment_vector'], ENVP)
    put(DS + DATA_OFFSETS['_save_spawn_state'], SAVE)
    put(DS + DATA_OFFSETS['_restore_spawn_state'], RESTORE)
    calls = []
    snapshots = []
    allocations = iter((PATH if heap_path else 0, TAIL))
    pending = iter(attempts)
    path = switch = None
    return_sizes = {'check_stack_': 4, 'build_child_environment_': 12}
    # Observe the actual wrappers and stop at DOS exec or the nested shell launch.
    observe = ('split_path_', 'make_path_', 'prepare_spawn_', 'build_command_tail_',
               'select_shell_switch_', 'spawn_with_arguments_', 'spawnve_')
    names = (*return_sizes, *observe, 'malloc_', 'free_', 'set_errno_', 'stackavail_',
             'get_errno_address_', 'probe_executable_', 'getenv_', 'dos_exec_')
    hooks = {FUNCTION_ADDRESSES[name]: name for name in names} | {SAVE: 'save', RESTORE: 'restore'}

    def dos_switch(engine, number, _data):
        # DOS function 37h, subfunction zero returns the switch character in DL.
        assert number == 0x21 and engine.reg_read(UC_X86_REG_EAX) & 0xffff == 0x3700
        engine.reg_write(UC_X86_REG_EDX, ord('/'))

    def visit(engine, address, _size, _data):
        nonlocal path, switch
        name = hooks[address]
        eax, edx, ebx, ecx = (engine.reg_read(reg) for reg in REGS)
        sp = engine.reg_read(UC_X86_REG_ESP)
        if name == 'spawnve_' and sp == STACK:
            return
        calls.append((name, eax) if name in ('set_errno_', 'free_', 'malloc_') else name)
        if name == 'check_stack_':
            assert get(sp + 4) == 0xe4
        elif name == 'build_child_environment_':
            assert (eax, edx, get(sp + 12)) == (ARGV, ENVP, 0)
            if environment_ok:
                put(ebx, ENVIRONMENT)
                put(ecx, ENVIRONMENT)
                put(get(sp + 4), 0)
                put(get(sp + 8), 144)
            engine.reg_write(UC_X86_REG_EAX, 2 if environment_ok else 0xffffffff)
        elif name == 'malloc_':
            engine.reg_write(UC_X86_REG_EAX, next(allocations))
        elif name == 'stackavail_':
            engine.reg_write(UC_X86_REG_EAX, 0x1000)
        elif name == 'set_errno_':
            put(ERRNO, eax)
        elif name == 'get_errno_address_':
            engine.reg_write(UC_X86_REG_EAX, ERRNO)
        elif name == 'split_path_':
            assert eax == PROGRAM
            # Two output slots and the return address precede the stack buffer.
            path = PATH if heap_path else sp + 12
            assert edx == path + len(program) + 7, (hex(edx), hex(path), program)
        elif name == 'make_path_':
            assert eax == path
            assert (string(edx), string(ebx)) == ((b'', b'.\\') if relative else (b'C:', b'\\DOS\\'))
            assert (string(ecx), string(get(sp + 4))) == (b'FATE', suffix)
        elif name == 'prepare_spawn_':
            assert (eax, edx, ebx, ecx, get(sp + 4)) == (mode, path, TAIL, ENVIRONMENT, ARGV)
        elif name == 'dos_exec_':
            assert unpack('<5I', engine.mem_read(sp + 4, 20)) == (mode, path, TAIL, ENVIRONMENT, ARGV)
            tail = bytes([len(ARGUMENTS)]) + ARGUMENTS + b'\r'
            assert engine.mem_read(TAIL, len(tail)) == tail
            extension = next(pending)
            assert string(path) == stem + extension and get(ERRNO) == 0
            missing = probe is not None or extension != attempts[-1]
            put(ERRNO, int(missing))
            engine.reg_write(UC_X86_REG_EAX, 0xffffffff if missing else 31)
        elif name == 'probe_executable_':
            assert probe is not None and eax == path and string(eax) == stem + (suffix or b'.bat')
            engine.reg_write(UC_X86_REG_EAX, int(probe))
        elif name == 'build_command_tail_':
            plain = string(path).lower().endswith(b'.bat')
            assert (eax, edx, ebx, ecx) == (path, ARGV, TAIL, int(plain))
        elif name == 'select_shell_switch_':
            assert edx == 0 and STACK - 0x100 <= eax <= STACK - 3
            switch = eax
        elif name == 'getenv_':
            assert string(eax) == b'COMSPEC'
            engine.reg_write(UC_X86_REG_EAX, INTERPRETER)
        elif name == 'spawn_with_arguments_':
            command = DS + DATA_OFFSETS['_spawn_command_name']
            assert unpack('<7I', engine.mem_read(sp + 4, 28)) == (
                mode, INTERPRETER, command, switch, path, TAIL, 0)
            assert (string(command), string(switch), string(TAIL)) == (b'COMMAND', b'/c', ARGUMENTS)
        elif name == 'spawnve_':
            assert (eax, edx, ecx) == (mode, INTERPRETER, ENVP)
            assert unpack('<5I', engine.mem_read(ebx, 20)) == (
                DS + DATA_OFFSETS['_spawn_command_name'], switch, path, TAIL, 0)
            engine.reg_write(UC_X86_REG_EIP, SHELL_RETURN)
            engine.reg_write(UC_X86_REG_EAX, 42)
        elif name in ('save', 'restore'):
            snapshots.append(eax)

    for address, name in hooks.items():
        width = return_sizes.get(name)
        if name not in observe:
            cpu.mem_write(address, b'\xc2' + pack('<H', width) if width else b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, visit, begin=address, end=address)
    cpu.hook_add(UC_HOOK_INTR, dos_switch)
    for reg, val in zip(REGS, (mode, PROGRAM, ARGV, ENVP)):
        cpu.reg_write(reg, val)
    for index, reg in enumerate(SAVED):
        cpu.reg_write(reg, 0x12340000 + index)
    cpu.reg_write(UC_X86_REG_ESP, STACK)
    put(STACK, RETURN)
    cpu.emu_start(FUNCTION_ADDRESSES['spawnve_'], RETURN, count=6000)
    assert cpu.reg_read(UC_X86_REG_EIP) == RETURN
    assert cpu.reg_read(UC_X86_REG_ESP) == STACK + 4
    assert all(cpu.reg_read(reg) == 0x12340000 + i for i, reg in enumerate(SAVED))
    assert cpu.reg_read(UC_X86_REG_ES) == 0x10
    if mode >= 2:
        sequence = ['check_stack_', ('set_errno_', 9)]
    elif not environment_ok:
        sequence = ['check_stack_', 'build_child_environment_']
    else:
        sequence = ['check_stack_', 'build_child_environment_', ('malloc_', path_size)]
        if not heap_path:
            sequence.append('stackavail_')
        sequence.extend(('split_path_', 'save', ('malloc_', 144), 'make_path_', ('set_errno_', 1)))
        for _ in attempts:
            sequence.extend((('set_errno_', 0), 'prepare_spawn_', 'build_command_tail_', 'dos_exec_'))
            if not suffix:
                sequence.append('get_errno_address_')
        if probe is not None:
            if not suffix:
                sequence.append(('set_errno_', 0))
            sequence.append('probe_executable_')
        if probe:
            sequence.extend((('free_', ENVIRONMENT), 'build_command_tail_', 'select_shell_switch_',
                             'getenv_', 'spawn_with_arguments_', 'spawnve_'))
        sequence.extend((('free_', TAIL), ('free_', PATH if heap_path else 0),
                         ('free_', 0 if probe else ENVIRONMENT), 'restore'))
        assert len(snapshots) == 2 and snapshots[0] == snapshots[1]
    assert calls == sequence, (calls, sequence)
    assert cpu.reg_read(UC_X86_REG_EAX) == expected & 0xffffffff


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    memory = image(parser.parse_args().executable.read_bytes())
    exercise(memory, 2, False, True, -1)
    exercise(memory, 1, False, True, -1)
    exercise(memory, 1, True, True, 31)
    exercise(memory, 0, True, False, 31)
    trials = (b'.com', b'.exe')
    for heap in (False, True):
        exercise(memory, 1, True, heap, 31, suffix=b'', attempts=trials[:1])
        exercise(memory, 1, True, heap, 31, suffix=b'', attempts=trials)
        for found in (False, True):
            exercise(memory, 0, True, heap, 42 if found else -1, suffix=b'', attempts=trials, probe=found)
            exercise(memory, 1, True, heap, 42 if found else -1, suffix=b'.BAT', attempts=(), probe=found)
        exercise(memory, 1, True, heap, 31, relative=True)
        exercise(memory, 0, True, heap, 42, suffix=b'', attempts=trials, probe=True, relative=True)
    print('PASS: 20 DOS process dispatcher scenarios')
