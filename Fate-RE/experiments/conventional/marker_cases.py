"""Exercise the isolated audio helpers with synthetic selectors and intercepted services."""
from itertools import product
from struct import pack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_INTR
from unicorn import x86_const as r

from check_bitmap_select import descriptor
from verify import require

BASE, RETURN, DRIVER = 0x10000, 0x20000, 0x30000
DATA, STACK, BUFFER = 0x40000, 0x50000, 0x60000
SP = 0x8000
PRESERVED = {
    r.UC_X86_REG_EBP: 0xfafeface, r.UC_X86_REG_ESI: 0x12345678,
    r.UC_X86_REG_EDI: 0x87654321, r.UC_X86_REG_EBX: 0xa55a0102, r.UC_X86_REG_ECX: 0xfeda1234,
    r.UC_X86_REG_CS: 8, r.UC_X86_REG_DS: 16, r.UC_X86_REG_SS: 24,
    r.UC_X86_REG_ES: 32, r.UC_X86_REG_FS: 40, r.UC_X86_REG_GS: 48,
}


def machine(body):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x80000)
    for index, base in enumerate((0, DATA, STACK, 0, 0, 0, BUFFER), 1):
        cpu.mem_write(0x1000 + index * 8, descriptor(base, 0x9b if index == 1 else 0x93))
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, 0x1000, 63, 0))
    cpu.mem_write(BASE, body)
    cpu.mem_write(DRIVER, b'\xcb')  # Far return from a synthetic driver.
    return cpu


def exercise(body, entries):
    cpu = machine(body)
    read, write = cpu.reg_read, cpu.reg_write
    events = []

    def visit(uc, at, size, user):
        if at == DRIVER:
            events.append((read(r.UC_X86_REG_EAX), read(r.UC_X86_REG_DX),
                           read(r.UC_X86_REG_FS), read(r.UC_X86_REG_EDI)))
            write(r.UC_X86_REG_EDX, source)
        elif BASE + 85 <= at < BASE + 89:
            events.append(at)

    def interrupt(uc, vector, user):
        if vector == 0x2f:
            events.append((vector, read(r.UC_X86_REG_AX)))
            write(r.UC_X86_REG_AX, version)
        elif vector == 0x31:
            events.append((vector, read(r.UC_X86_REG_AX), read(r.UC_X86_REG_BX)))
            write(r.UC_X86_REG_AX, result)
            write(r.UC_X86_REG_EFLAGS, (read(r.UC_X86_REG_EFLAGS) & ~1) | carry)
        else:
            raise ValueError(f'Unexpected interrupt {vector:#x}')

    cpu.hook_add(UC_HOOK_CODE, visit)
    cpu.hook_add(UC_HOOK_INTR, interrupt)

    def run(offset, flags, *words):
        events.clear()
        for key, value in PRESERVED.items():
            write(key, value)
        write(r.UC_X86_REG_EAX, 0xdeadbeef)
        write(r.UC_X86_REG_EDX, 0x99887766)
        write(r.UC_X86_REG_ESP, SP)
        write(r.UC_X86_REG_EFLAGS, flags)
        frame = pack('<' + 'I' * (len(words) + 2), RETURN, *words, 0xa5a55a5a)
        cpu.mem_write(STACK + SP, frame)
        cpu.emu_start(BASE + offset, RETURN, count=256)
        expected = PRESERVED.copy()
        if offset == 100:  # The selector service intentionally resets ES, FS and GS to DS.
            expected.update({key: 16 for key in (r.UC_X86_REG_ES, r.UC_X86_REG_FS, r.UC_X86_REG_GS)})
        require(all(read(key) == value for key, value in expected.items())
                and read(r.UC_X86_REG_EIP) == RETURN and read(r.UC_X86_REG_ESP) == SP + 4
                and cpu.mem_read(STACK + SP, len(frame)) == frame,
                f'Changed return or register at {offset:#x}')
        return read(r.UC_X86_REG_EAX), read(r.UC_X86_REG_EFLAGS)

    tests = dict(copy=0, probe=0, release=0, markers=0)
    for source, dest, flags in product((1, 0xfff, 0x3103), (1, 0x1fc1, 0x6000), (0x202, 0x602)):
        pattern = bytes((j * 31 + source + dest) & 255 for j in range(106))
        cpu.mem_write(BUFFER + source, pattern)
        cpu.mem_write(DATA + dest - 1, b'\xcc' * 108)
        eax, after = run(0, flags, DRIVER, 8, 0xabc, 56, dest)
        require(events == [(8, 16, 56, 0xabc)] and eax == 8 and read(r.UC_X86_REG_EDX) == source
                and not after & 0x400 and cpu.mem_read(DATA + dest - 1, 108) == b'\xcc' + pattern + b'\xcc'
                and cpu.mem_read(BUFFER + source, 106) == pattern, 'Wrong far driver copy')
        tests['copy'] += 1
    for version, value in product((0, 0xa02, 0xa03, 0xa04, 0xffff), (0, 0x80000000, 0xffffffff)):
        eax, flags = run(58, 0x202, 0, 0, 0, value)
        path = list(range(BASE + 85, BASE + 89)) if version == 0xa03 else []
        require(events == [(0x2f, 0x1600), *path] and eax == value
                and bool(flags & 64) == bool(path), 'Wrong Windows driver probe')
        tests['probe'] += 1
    for selector, (carry, result) in product((0, 8, 0x5f, 0xffff), ((0, 1), (1, 0x8022))):
        eax, flags = run(100, 0x202, 0xf00d0000 | selector)
        require(events == [(0x31, 1, selector)] and eax == 0xdead0000 | result
                and flags & 1 == carry, 'Wrong selector release')
        tests['release'] += 1
    for entry, flags in product(entries, (0x202, 0x647)):
        eax, after = run(entry, flags)
        require(not events and eax == 0xdeadbeef and read(r.UC_X86_REG_EDX) == 0x99887766
                and after == flags, 'Changed empty audio routine')
        tests['markers'] += 1
    return tests
