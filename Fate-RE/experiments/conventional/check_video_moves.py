"""Run original and copied GRAPH movement fragments with separate SS and DS."""
from pathlib import Path
import sys

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn import x86_const as r

from verify import require

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
try:
    from check_bitmap_select import descriptor
finally:
    sys.path.pop(0)


def operations():
    for direction, sign in (('Up', -1), ('Down', 1)):
        yield '_HercMove' + direction + '_', 'hercules', sign
        for name, step in (('_EGAMove{}Lo_', 40), ('_EGAMove{}Hi_', 80),
                           ('_Move{}19_', 320), ('_Move{}100_', 100)):
            yield name.format(direction), 'linear', sign * step
        for step in (128, 640, 800, 1024):
            yield f'_Move{direction}{step}_', 'bank', sign * step
    for direction, sign in (('Left', -1), ('Right', 1)):
        yield '_EGAMove' + direction + '_', 'plane', sign
        yield '_Move' + direction + '19_', 'linear', sign
        yield '_Move' + direction + '256_', 'bank', sign


def expected(kind, step, cursor, mask, page):
    low = cursor & 0xffff
    if kind == 'linear':
        return (cursor + step) & 0xffffffff, mask, []
    if kind == 'plane':
        if step < 0:
            carry = mask >> 7
            mask = ((mask << 1) & 0xff) | carry
        else:
            carry = mask & 1
            mask = (mask >> 1) | (carry << 7)
        return (cursor + step * carry) & 0xffffffff, mask, []
    if kind == 'hercules':
        # Adjacent scanlines are 8 KiB apart. Crossing a group of four
        # planes advances one 90-byte row in the first or last plane.
        if step < 0:
            step = -8192 if 0x2000 <= low < 0xa000 else 3 * 8192 - 90
        else:
            step = 90 - 3 * 8192 if 0x6000 <= low < 0xe000 else 8192
    change, offset = divmod(low + step, 65536)
    pages = [(page + change) & 0xff] if kind == 'bank' and change else []
    return (cursor & 0xffff0000) | offset, mask, pages


def set_segments(cpu, ds, ss):
    gdt = 0x10000
    for index, origin, access in ((1, 0, 0x9b), (2, ds, 0x93), (3, ss, 0x93)):
        cpu.mem_write(gdt + index * 8, descriptor(origin, access))
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, gdt, 31, 0))
    cpu.reg_write(r.UC_X86_REG_CS, 8)
    cpu.reg_write(r.UC_X86_REG_DS, 16)
    cpu.reg_write(r.UC_X86_REG_SS, 24)


def exercise(code, base, symbols, page, setter):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x800000)
    cpu.mem_write(base, code)
    ds, ss = 0x200000, 0x500000
    set_segments(cpu, ds, ss)
    sp, callback, stop = 0x4000, 0x110000, 0x120000
    cpu.mem_write(ds + setter, callback.to_bytes(4, 'little'))
    cpu.mem_write(callback, b'\xc3')
    requests = []

    def select_bank(machine, address, size, context):
        requests.append(machine.reg_read(r.UC_X86_REG_AL))
        # The fragment must restore the caller's pixel value.
        machine.reg_write(r.UC_X86_REG_EAX, 0xdeadbeef)

    cpu.hook_add(UC_HOOK_CODE, select_bank, begin=callback, end=callback)
    cases = 0
    for index, (name, kind, step) in enumerate(operations()):
        entry = symbols[name]
        length = code[entry - base - 1]
        body = code[entry - base:entry - base + length]
        require(0 < length < 32 and code[entry - base + length] == 0xc3, f'Wrong {name} copy length')
        copy = 0x100000 + index * 32
        cpu.mem_write(copy, body)
        edge = abs(step)
        lows = {0, 1, 65535, edge - 1, edge, 65535 - edge, 65536 - edge}
        if kind == 'hercules':
            lows.update(n + d for n in (0x2000, 0x6000, 0xa000, 0xe000) for d in (-1, 0))
        for low in sorted(lows):
            for bank, mask in ((0, 0x80), (0xff, 1), (17, 0x5a), (128, 0xff)):
                cursor = 0xabcd0000 | low
                want, bits, calls = expected(kind, step, cursor, mask, bank)
                for start, end, pop in ((entry, stop, 4), (copy, copy + length, 0)):
                    requests.clear()
                    cpu.mem_write(ss + sp, stop.to_bytes(4, 'little'))
                    cpu.mem_write(ss + page, bytes([bank]))
                    cpu.reg_write(r.UC_X86_REG_ESP, sp)
                    cpu.reg_write(r.UC_X86_REG_EAX, 0x12345678)
                    cpu.reg_write(r.UC_X86_REG_ECX, 0xabcd00ef | (mask << 8))
                    cpu.reg_write(r.UC_X86_REG_EDI, cursor)
                    cpu.reg_write(r.UC_X86_REG_EFLAGS, 2)
                    cpu.emu_start(start, end, count=24)
                    require(cpu.reg_read(r.UC_X86_REG_EIP) == end and requests == calls
                            and cpu.reg_read(r.UC_X86_REG_ESP) == sp + pop
                            and cpu.reg_read(r.UC_X86_REG_EDI) == want
                            and cpu.reg_read(r.UC_X86_REG_EAX) == 0x12345678
                            and cpu.reg_read(r.UC_X86_REG_ECX) == (0xabcd00ef | (bits << 8)),
                            f'Wrong {name} move at {cursor:#x}, mask {mask:#x}, bank {bank}')
                    cases += 1
    return cases
