"""Run linked panning loops and runtime helpers using synthetic, isolated state."""
from itertools import product
from struct import pack, pack_into

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_INSN
from unicorn import x86_const as reg

from check_joins import UNITS
from verify import require
import check_sector_panning as pan


def panning(body, writes):
    count = 0
    for unit in ('sectpan', 'panset', 'panguard', 'panidx'):
        start, size, fields, _ = UNITS[unit]
        code = bytearray(body[start:start+size])
        bases = []
        for at, (obj, target) in writes.items():
            if start <= at < start + size:
                if obj == 1:
                    # Move the table and the complete compiler output
                    # together. Leave DATA at the fixture's original offsets.
                    pack_into('<I', code, at - start, pan.TABLE + target - start)
                bases.append(obj)
        require(len(bases) == fields == 30 and bases.count(1) == 13, f'Wrong panning fields in {unit}')
        count += pan.exercise(bytes(code))
    return count


def runtime(body):
    base, stack, stop = 0x10000, 0x20000, 0x30000
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(base, 0x30000)
    cpu.mem_write(base, body)
    ports = []

    def read_port(machine, port, width, user):
        ports.append(('read', port, width))
        return 0xa5

    def write_port(machine, port, width, value, user):
        ports.append(('write', port, width, value))

    cpu.hook_add(UC_HOOK_INSN, read_port, None, 1, 0, reg.UC_X86_INS_IN)
    cpu.hook_add(UC_HOOK_INSN, write_port, None, 1, 0, reg.UC_X86_INS_OUT)
    entries = {name: base + start + offset for unit in ('rtleaf', 'rtirq', 'portio')
               for start, _, _, publics in (UNITS[unit],) for name, offset in publics.items()}

    def run(symbol, a, d, flags=0x202):
        ports.clear()
        cpu.mem_write(stack, pack('<I', stop))
        for key, value in ((reg.UC_X86_REG_ESP, stack), (reg.UC_X86_REG_EFLAGS, flags),
                           (reg.UC_X86_REG_EAX, a), (reg.UC_X86_REG_EDX, d),
                           (reg.UC_X86_REG_EBX, 0x11997733), (reg.UC_X86_REG_ECX, 0x556633cc)):
            cpu.reg_write(key, value)
        cpu.emu_start(entries[symbol], stop, count=32)
        require(cpu.reg_read(reg.UC_X86_REG_EIP) == stop and cpu.reg_read(reg.UC_X86_REG_ESP) == stack + 4
                and cpu.reg_read(reg.UC_X86_REG_EBX) == 0x11997733 and cpu.reg_read(reg.UC_X86_REG_ECX) == 0x556633cc,
                f'Bad return from {symbol}')
        return cpu.reg_read(reg.UC_X86_REG_EAX), cpu.reg_read(reg.UC_X86_REG_EDX)

    values = (-0x80000000, -32768, -1, 0, 1, 255, 65536, 0x7fffffff)
    for a, d in product(values, repeat=2):
        require(run('min_', a, d) == (min(a, d) & 0xffffffff, d & 0xffffffff) and not ports,
                'Incorrect signed minimum')
    for symbol, enabled in (('_disable_', False), ('_enable_', True)):
        for flags in (0x2, 0x202, 0x402, 0x602):
            require(run(symbol, 13, 17, flags) == (13, 17) and not ports
                    and cpu.reg_read(reg.UC_X86_REG_EFLAGS) == (flags & ~0x200) | (int(enabled) << 9),
                    f'Incorrect interrupt or direction flag in {symbol}')
    for address, value in product((0, 0x3da, 0xffff, 0xabcd0123), (0, 255, 0x12345678, 0xffffffff)):
        port = address & 0xffff
        require(run('inp_', address, value) == (0xa5, value) and ports == [('read', port, 1)], 'Incorrect port read')
        require(run('outp_', address, value) == ((address & ~255) | (value & 255), address)
                and ports == [('write', port, 1, value & 255)], 'Incorrect byte output')
        require(run('outpw_', address, value) == (value, address)
                and ports == [('write', port, 2, value & 65535)], 'Incorrect word output')
    return dict(minimum=64, interrupts=8, ports=48)


def check(reference, inputs, controls):
    require(__debug__, 'Panning checks require assertions')
    body, writes, _, _ = inputs
    return dict(panning=panning(body, writes), **runtime(body))
