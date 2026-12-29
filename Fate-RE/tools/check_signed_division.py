"""Exercise Watcom's register arguments and hidden div_t result buffer."""
import argparse
from pathlib import Path
from struct import pack

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EIP,
    UC_X86_REG_ES, UC_X86_REG_ESI, UC_X86_REG_ESP,
)

from check_start_hook import image
from check_string_search import HAYSTACK, PRESERVED, STACK, STOP, machine
from verify_c_leaf import LEAVES, bind_leaf_details


def verify(memory, obj):
    raw, size = LEAVES['div_']
    original, relocated = raw - 0x25600, 0x280000
    body, refs = bind_leaf_details(obj, 'div_', {}, address=relocated)
    assert not refs and len(body) == size and body == memory[original:original + size]
    cpu = machine(memory)
    cpu.mem_write(relocated, body)
    # The eight-byte result is returned through the caller's ESI pointer.
    # Exclude zero divisors and the one quotient outside signed 32-bit range.
    values = (-2**31, -2**31 + 1, -65537, -7, -3, -1, 0, 1, 2, 3, 7, 65537, 2**31 - 1)
    cases = 0
    for numerator in values:
        for denominator in values:
            if not denominator or (numerator == -2**31 and denominator == -1):
                continue
            quotient = abs(numerator) // abs(denominator)
            if (numerator < 0) != (denominator < 0):
                quotient = -quotient
            remainder = numerator - quotient * denominator
            expected = b'\xa5' + pack('<ii', quotient, remainder) + b'\xa5'
            for entry in (original, relocated):
                cpu.mem_write(STACK, pack('<I', STOP))
                cpu.mem_write(HAYSTACK - 1, b'\xa5' * 10)
                cpu.reg_write(UC_X86_REG_ESP, STACK)
                cpu.reg_write(UC_X86_REG_EAX, numerator & 0xffffffff)
                cpu.reg_write(UC_X86_REG_EDX, denominator & 0xffffffff)
                for reg in PRESERVED:
                    cpu.reg_write(reg, HAYSTACK if reg == UC_X86_REG_ESI else 0x12340000 + reg)
                cpu.emu_start(entry, STOP, count=64)
                assert cpu.reg_read(UC_X86_REG_EIP) == STOP
                assert cpu.reg_read(UC_X86_REG_ESP) == STACK + 4
                assert cpu.reg_read(UC_X86_REG_ES) == 0x18
                assert cpu.reg_read(UC_X86_REG_EAX) == HAYSTACK
                assert cpu.mem_read(HAYSTACK - 1, 10) == expected, (entry, numerator, denominator)
                for reg in PRESERVED:
                    if reg == UC_X86_REG_ESI:
                        continue
                    assert cpu.reg_read(reg) == 0x12340000 + reg
            cases += 1
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('obj', type=Path)
    args = parser.parse_args()
    count = verify(image(args.executable.read_bytes()), args.obj.read_bytes())
    print(f'PASS: {count} signed division cases at original and relocated addresses')
