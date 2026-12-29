"""Compare banked graphics mode setup with the original using mocked device calls."""

import argparse
import hashlib
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX,
    UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP, UC_X86_REG_EIP,
)
from bind_extended_mode import BASE, DATA, CALLS, SIZE, PREFIX, BANK_ENTRY, bind
from compare_exe import TARGET_SHA256

ORIGINAL, COPY = BASE - 0x10000, 0x140000
STOP, STACK = 0x3ff000, 0x500800
LAYOUTS = (
    (640, 400, 256, 8, 80, 25), (640, 480, 256, 8, 80, 30),
    (800, 600, 16, 4, 100, 40), (800, 600, 256, 8, 100, 40),
    (1024, 768, 16, 4, 128, 50), (1024, 768, 256, 8, 128, 50),
)
KEEP = (UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_ESI,
        UC_X86_REG_EDI, UC_X86_REG_EBP)


def run(code, origin, adapter, mode, success, missing):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x600000)
    cpu.mem_write(origin, code)
    # The executable stores CODE and DATA offsets relative to different origins.
    adjustment = -0x10000 if origin == ORIGINAL else 0
    data_base = 0 if origin == ORIGINAL else 0x80000
    probe = CALLS['_SuperVGAType_'] + adjustment
    apply = CALLS['_GrInit_'] + adjustment
    extended = origin + PREFIX
    config = data_base + DATA['__ConfigBuffer']
    callback = data_base + DATA['__SetVGAPage']
    page = data_base + DATA['__VGAPage']
    cpu.mem_write(config, bytes([0xa5]) * 48)
    cpu.mem_write(callback, bytes([0xa5]) * 4)
    cpu.mem_write(page, bytes([0xa5]))
    for a in range(1, 13):
        cpu.mem_write(data_base + DATA['__VGAPageFunc'] + (a-1)*4, struct.pack('<I', 0x11110000+a))
    # Seed the tables by low word while preserving the full register arguments.
    vendor, request = adapter & 0xffff, mode & 0xffff
    translated = request
    if vendor > 1:
        index = (vendor-2)*6 + request - 0x100
        translated = 0 if missing else 0x120 + request - 0x100
        cpu.mem_write(data_base + DATA['__SuperVGAModes'] + index*2, struct.pack('<H', translated))
    cpu.mem_write(data_base + DATA['__EgaOff'], struct.pack('<I', 0x123456))
    cpu.mem_write(data_base + DATA['__EgaSeg'], struct.pack('<H', 0x44))
    cpu.mem_write(STACK, struct.pack('<II', STOP, 0xfeedabcd))
    for i, reg in enumerate(KEEP):
        cpu.reg_write(reg, 0x12340000+i)
    cpu.reg_write(UC_X86_REG_EAX, mode)
    cpu.reg_write(UC_X86_REG_ESP, STACK)
    events = []

    def hook(uc, address, size, _):
        if address == STOP:
            uc.emu_stop()
            return
        if address not in (probe, extended, apply):
            return
        sp = uc.reg_read(UC_X86_REG_ESP)
        ret = struct.unpack('<I', uc.mem_read(sp, 4))[0]
        if address == probe:
            events.append(('probe',))
            uc.reg_write(UC_X86_REG_EAX, adapter)
        elif address == extended:
            events.append(('extended', uc.reg_read(UC_X86_REG_EAX) & 65535,
                           uc.reg_read(UC_X86_REG_EDX) & 65535))
            uc.reg_write(UC_X86_REG_EAX, success)
        else:
            regs = tuple(uc.reg_read(r) & 65535 for r in
                         (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX))
            events.append(('apply', regs, struct.unpack('<5I', uc.mem_read(sp+4, 20))))
        uc.reg_write(UC_X86_REG_ESP, sp+(24 if address == apply else 4))
        uc.reg_write(UC_X86_REG_EIP, ret)

    cpu.hook_add(UC_HOOK_CODE, hook)
    cpu.emu_start(origin + BANK_ENTRY, STOP+1, count=10000)
    assert cpu.reg_read(UC_X86_REG_EIP) == STOP
    assert all(cpu.reg_read(reg) == 0x12340000+i for i, reg in enumerate(KEEP))
    assert cpu.reg_read(UC_X86_REG_ESP) == STACK + 4
    assert cpu.mem_read(STACK + 4, 4) == struct.pack('<I', 0xfeedabcd)
    expected = [('probe',)]
    if vendor and translated:
        expected.append(('extended', vendor, translated))
    accepted = bool(vendor and translated and success)
    expected_config = bytearray([0xa5]) * 48
    if accepted:
        struct.pack_into('<HH', expected_config, 14, request, 7)
        if 0x100 <= request <= 0x105:
            width, height, colors, bits, columns, rows = LAYOUTS[request - 0x100]
            flags = 3 if bits == 4 else 2
            expected.append(('apply', (width, height, colors, bits), (1, 0x44, 0x123456, 0, flags)))
            struct.pack_into('<HH', expected_config, 4, columns, rows)
    assert events == expected, (vendor, request, events, expected)
    assert cpu.mem_read(config, 48) == expected_config
    assert cpu.mem_read(callback, 4) == struct.pack('<I', 0x11110000 + vendor if accepted else 0xa5a5a5a5)
    assert cpu.mem_read(page, 1) == bytes([0xff if accepted else 0xa5])
    result = cpu.reg_read(UC_X86_REG_EAX) & 65535
    assert result == int(accepted)
    return events, result


def check(image, blob):
    if hashlib.sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unexpected executable')
    raw = BASE + 0x25600
    original = image[raw:raw + SIZE]
    if bind(blob)[0] != original:
        raise ValueError('Banked graphics module differs from the executable')
    relocated, *_ = bind(blob, loaded=True, base=COPY)
    cases = [(a, m, success, missing) for a in range(13)
             for m in range(0x100, 0x106) for success, missing in
             ((0, False), (1, False), (1, True))]
    cases.extend((1, m, 1, False) for m in (0, 0xff, 0x106, 0x107))
    # The interface uses the low word of adapter and mode values.
    cases.extend((0x12340000 | a, 0x56780000 | m, success, False)
                 for a in (0, 1, 2, 7) for m in (0x100, 0x105)
                 for success in (0, 1))
    for case in cases:
        expected = run(original, ORIGINAL, *case)
        actual = run(relocated, COPY, *case)
        assert expected == actual, case
    return len(cases)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    print(f'PASS: {check(args.executable.read_bytes(), args.object.read_bytes())} banked graphics mode cases')
