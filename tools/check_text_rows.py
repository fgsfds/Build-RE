"""Compare text-row movement in a flat protected-mode segment fixture."""
import argparse
import hashlib
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
from verify_c_leaf import DATA_OFFSETS, bind_scroll_module

STACK, STOP, BASE, GDT = 0x500800, 0x3ff000, 0x100000, 0x400000
ORIGINAL, SIZE, TEXT, EPILOGUE = 0x6f5cf, 986, 760, 753


def run(code, base, case):
    mode, page, columns, source, destination, step, count, first, last = case
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x600000)
    cpu.mem_write(base, bytes(code))
    cpu.mem_write(GDT+16, bytes.fromhex('ffff00000093cf00'))
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, GDT, 0x1f, 0))
    for reg in (r.UC_X86_REG_DS, r.UC_X86_REG_ES, r.UC_X86_REG_SS):
        cpu.reg_write(reg, 0x10)

    def put(name, fmt, value):
        cpu.mem_write(DATA_OFFSETS[name], struct.pack(fmt, value))

    for name, value in (('_video_mode', mode), ('_active_text_page', page), ('_text_columns', columns)):
        put(name, '<H', value)
    for name in ('_mono_text_selector', '_color_text_selector', '_bios_data_selector'):
        put(name, '<H', 0x10)
    for name, value in (('_mono_text_offset', 0x300000), ('_color_text_offset', 0x310000),
                        ('_bios_data_offset', 0x320000)):
        put(name, '<I', value)
    cpu.mem_write(0x300000, bytes(range(256)) * 1024)
    cpu.mem_write(0x340000, bytes(reversed(range(256))) * 1024)
    # Seed the BIOS page size after the surrounding memory pattern.
    cpu.mem_write(0x32004c, struct.pack('<H', columns * 25 * 2))
    cpu.mem_write(STACK, struct.pack('<IIII', STOP, first, last, 0xfeedabcd))
    registers = ((r.UC_X86_REG_EAX, source), (r.UC_X86_REG_EDX, destination),
                 (r.UC_X86_REG_EBX, step), (r.UC_X86_REG_ECX, count),
                 (r.UC_X86_REG_ESI, 0x12345678), (r.UC_X86_REG_EDI, 0x76543210),
                 (r.UC_X86_REG_EBP, 0x11223344), (r.UC_X86_REG_ESP, STACK))
    for reg, value in registers:
        cpu.reg_write(reg, value & 0xffffffff)

    def check_write(_cpu, _access, address, size, _value, _user):
        if not (count and 0x300000 <= address and address + size <= 0x320000
                or STACK - 0x1000 <= address and address + size <= STACK + 12):
            raise ValueError(f'Unexpected text-row write at {address:#x}')

    # TxtShift branches back into the end of GrShift for its callee-cleaned return.
    visits = []

    def observe(_cpu, address, _size, _user):
        visits.append(address)

    cpu.hook_add(UC_HOOK_CODE, observe, begin=base + EPILOGUE, end=base + EPILOGUE)
    cpu.hook_add(UC_HOOK_MEM_WRITE, check_write)
    cpu.emu_start(base + TEXT, STOP, count=100000)
    assert visits == [base + EPILOGUE]
    assert cpu.mem_read(STACK + 12, 4) == struct.pack('<I', 0xfeedabcd)
    assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
    assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 12
    assert [cpu.reg_read(reg) for reg, _ in registers[4:7]] == [value for _, value in registers[4:7]]
    assert all(cpu.reg_read(reg) == 0x10 for reg in (r.UC_X86_REG_DS, r.UC_X86_REG_ES, r.UC_X86_REG_SS))
    return bytes(cpu.mem_read(0x300000, 0x80000)), cpu.reg_read(r.UC_X86_REG_ES)


def check(image, candidate):
    if hashlib.sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unknown reference executable')
    raw = ORIGINAL + 0x25600
    original = image[raw:raw + SIZE]
    cases = [(mode, page, columns, source, destination, step, count, first, last)
             for mode, page, columns in ((7, 0, 80), (3, 1, 80), (3, 2, 40))
             for source, destination, step, count in ((2, 3, 1, 3), (6, 5, -1, 3),
                                                       (0, 1, 1, 0), (5, 2, 2, 2))
             for first, last in ((0, 0), (1, 7), (0, columns-1))]
    for case in cases:
        expected = run(original, ORIGINAL, case)
        assert expected == run(candidate, BASE, case), case
    return len(cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    cases = check(args.reference.read_bytes(), bind_scroll_module(args.object.read_bytes(), BASE))
    print(f'PASS: {cases} segmented text-row cases')


if __name__ == '__main__':
    main()
