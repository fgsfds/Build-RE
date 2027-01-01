"""Relocate verified game units for isolated x86 checks on synthetic inputs."""
from collections import deque
import struct

from c_restoration import bind_payload, select_section
from link_omf import link_section
from omf_sections import read_object
from restore import omf_original


def require(ok, label):
    if not ok:
        raise ValueError(label)


def link(cpu, rows, target, sections, objects, build, manifest):
    symbols = {}

    def symbol(name, address):
        require(symbols.setdefault(name, address) == address, 'Conflicting symbol ' + name)

    for row in rows:
        placement = row['targets'][target]
        original = None
        if 'omf' in placement:
            section, original = omf_original(placement, manifest, target)
            code, sites = link_section(section, original, objects)
            expected = [[addr - section['address'], *site] for addr, site in sorted(sites.items())]
        else:
            section = select_section(placement, sections)
            expected = section['relocations']
        data, records = bind_payload(row, placement, section, objects, build, original)
        if original is not None:
            require(data == code, 'Unexpected historical helper ' + row['name'])
        require([list(r) for r in records] == expected, 'Unexpected ordered bindings for ' + row['name'])
        image = bytearray(data)
        for site, kind, _, obj, offset in records:
            require(kind in (7, 8), 'Unexpected loader operand')
            value = objects[obj - 1][1] + offset
            if kind == 8:  # Cross-object relative call in the MACT unit.
                value -= section['address'] + site + 4
            struct.pack_into('<I', image, site, value & 0xffffffff)
        cpu.mem_write(section['address'], bytes(image))
        for name, (obj, offset) in placement['bindings'].items():
            # A segment base belongs to its own object. Distinct switch
            # tables can both refer to a local _TEXT without sharing it.
            if name.startswith('@segment:'):
                name = row['name'] + '/' + name
            symbol(name, objects[obj - 1][1] + offset)
        _, publics = read_object((build / (row['name'] + '.obj')).read_bytes())
        for segment, offset, name in publics:
            if segment == placement['section']:
                symbol(name, section['address'] + offset)
    return symbols


def scripted_game(target, objects, sections, rows, build, stubs, *, manifest=None, cdecl=(),
                  read_port=None, flat_segments=False):
    """Run real Watcom calls with checked external calls and synthetic game state."""
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX,
                                   UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP,
                                   UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_EDI)

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0x10000, 0x600000)
    if flat_segments:
        # An explicit 32-bit stack is needed when /zu changes ES to SS
        # for a structure copy. Give SS a separate selector and check
        # that the caller sees ES restored to its original DS selector.
        from unicorn import x86_const as x86
        arena, flat = 0x600000, 0x00cf92000000ffff
        cpu.mem_write(arena, struct.pack('<4Q', 0, 0x00cf9a000000ffff, flat, flat))
        cpu.reg_write(x86.UC_X86_REG_GDTR, (0, arena, 31, 0))
        cpu.reg_write(x86.UC_X86_REG_DS, 0x10)
        cpu.reg_write(x86.UC_X86_REG_ES, 0x10)
        cpu.reg_write(x86.UC_X86_REG_SS, 0x18)
    if read_port is not None:
        from unicorn import UC_HOOK_INSN
        from unicorn.x86_const import UC_X86_INS_IN
        cpu.hook_add(UC_HOOK_INSN, read_port, None, 1, 0, UC_X86_INS_IN)
    stack, end = 0x580000, 0x5f0000
    sym = link(cpu, rows, target, sections, objects, build, manifest)
    require(set(cdecl) <= stubs.keys(), 'Unknown stack-call stub')
    regs = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
    saved = (UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)
    reg = cpu.reg_read
    expected = deque()
    calls = []

    def put(addr, fmt, *values):
        cpu.mem_write(addr, struct.pack('<' + fmt, *values))

    def get(addr, fmt):
        return struct.unpack('<' + fmt, cpu.mem_read(addr, struct.calcsize('<' + fmt)))

    def expect(name, *args, result=0, effect=None):
        expected.append((name, args, result, effect))

    def external(cpu, address, size, stub):
        name, argc = stub
        require(expected, 'Unexpected call to ' + name)
        wanted, args, result, effect = expected.popleft()
        # Variadic C library calls pass all arguments on the stack.
        # Their caller also removes the arguments.
        if name in cdecl:
            actual = get(reg(UC_X86_REG_ESP) + 4, 'I' * argc)
        else:
            actual = tuple(reg(r) for r in regs[:argc])
            if argc > 4:
                actual += get(reg(UC_X86_REG_ESP) + 4, 'I' * (argc - 4))
        require(name == wanted and len(args) == argc and
                all(a is None or (a & 0xffffffff) == v for a, v in zip(args, actual)),
                f'Expected {wanted}{args}, got {name}{actual}')
        if effect:
            effect(*actual)
        cpu.reg_write(UC_X86_REG_EAX, result & 0xffffffff)

    # Watcom passes the first four arguments in registers and the callee
    # removes any remaining arguments from the stack.
    for name, argc in stubs.items():
        # Watcom's compiler helpers, such as __STOSB, use the bare name.
        addr = sym[name if name.startswith('__') and name in sym else name + '_']
        cleanup = 0 if name in cdecl else 4 * max(0, argc - 4)
        cpu.mem_write(addr, struct.pack('<BH', 0xc2, cleanup) if cleanup else b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, external, (name, argc), addr, addr)

    def call(name, *args, edi=0xc771da3e, ebp=0x1918f55d, full=False,
             far_result=False, instruction_limit=50000):
        for i, r in enumerate(regs):
            cpu.reg_write(r, (args[i] if i < len(args) else 0xbad00000 + i) & 0xffffffff)
        markers = (0xa1147521, edi, ebp)
        for r, marker in zip(saved, markers):
            cpu.reg_write(r, marker)
        # Stack arguments follow the return address. RET n must pop
        # precisely these words and leave the caller's marker untouched.
        extra = tuple(a & 0xffffffff for a in args[4:])
        top = stack + (1 + len(extra)) * 4
        put(stack, 'I' * (2 + len(extra)), end, *extra, 0x13572468)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.emu_start(sym[name + '_'], end, count=instruction_limit)
        require(reg(UC_X86_REG_EIP) == end and reg(UC_X86_REG_ESP) == top and
                get(top, 'I') == (0x13572468,) and tuple(map(reg, saved)) == markers,
                'Bad return from ' + name)
        require(not expected, f'Missing calls in {name}: {expected}')
        if flat_segments:
            require(reg(x86.UC_X86_REG_DS) == reg(x86.UC_X86_REG_ES) == 0x10
                    and reg(x86.UC_X86_REG_SS) == 0x18, 'Bad segments after ' + name)
        calls.append(name)
        if far_result:
            return reg(UC_X86_REG_EDX) & 0xffff, reg(UC_X86_REG_EAX)
        return reg(UC_X86_REG_EAX) & (0xffffffff if full else 0xffff)

    return sym, put, get, expect, call, stack, calls
