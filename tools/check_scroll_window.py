"""Compare bounded scroll-window call effects and preserved registers."""
import argparse
import hashlib
from pathlib import Path
import struct
from compare_exe import TARGET_SHA256
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES, bind_scroll_module
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX,
    UC_X86_REG_EDX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP,
    UC_X86_REG_ESP, UC_X86_REG_EIP)

ORIGINAL, CANDIDATE, STOP, STACK = 0x6f5cf, 0x100000, 0x3ff000, 0x500800
SIZE, GRAPHICS, TEXT = 986, 455, 760
CLEAR = {FUNCTION_ADDRESSES[name]: name for name in ('clear_text_region_', 'clear_graphics_region_')}
REGS = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
KEEP = (UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)

def word(n):
    return struct.pack('<H', n & 0xffff)

def run(blob, start, graphics, direction, count, dimensions):
    calls = CLEAR | {start + GRAPHICS: 'GrShift_', start + TEXT: 'TxtShift_'}
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_map(0x500000, 0x10000)
    cpu.mem_write(start, bytes(blob))
    values = dict(_graphics_active=graphics, _pixel_height=dimensions[0],
        _pixel_width=dimensions[1], _text_rows=dimensions[2], _text_columns=dimensions[3],
        _text_window_top=2, _text_window_bottom=dimensions[2]-3,
        _text_window_left=3, _text_window_right=dimensions[3]-4)
    for name, value in values.items():
        cpu.mem_write(DATA_OFFSETS[name], bytes([value]) if name == '_graphics_active' else word(value))
    cpu.mem_write(STACK, struct.pack('<II', STOP, 0xfeedabcd))
    for i, reg in enumerate(KEEP):
        cpu.reg_write(reg, 0x12340000+i)
    cpu.reg_write(UC_X86_REG_EAX, direction)
    cpu.reg_write(UC_X86_REG_EDX, count)
    cpu.reg_write(UC_X86_REG_ESP, STACK)
    events = []
    def hook(uc, address, size, data):
        if address == STOP:
            uc.emu_stop()
        elif address in calls:
            name = calls[address]
            sp = uc.reg_read(UC_X86_REG_ESP)
            ret = struct.unpack('<I', uc.mem_read(sp, 4))[0]
            args = tuple(uc.reg_read(reg) for reg in REGS)
            extra = tuple(struct.unpack('<II', uc.mem_read(sp+4, 8))) if address not in CLEAR else ()
            events.append((name, args, extra))
            uc.reg_write(UC_X86_REG_ESP, sp + (12 if extra else 4))
            uc.reg_write(UC_X86_REG_EIP, ret)
    cpu.hook_add(UC_HOOK_CODE, hook)
    cpu.emu_start(start, STOP+1, count=5000)
    assert cpu.reg_read(UC_X86_REG_EIP) == STOP
    assert cpu.reg_read(UC_X86_REG_ESP) == STACK+4
    assert cpu.mem_read(STACK + 4, 4) == struct.pack('<I', 0xfeedabcd)
    assert all(cpu.reg_read(reg) == 0x12340000+i for i, reg in enumerate(KEEP))
    shift, clear = (('GrShift_', 'clear_graphics_region_') if graphics
                    else ('TxtShift_', 'clear_text_region_'))
    assert [event[0] for event in events] == ([shift, clear] if count else [clear])
    return events

def check(exe, candidate):
    if hashlib.sha256(exe).hexdigest() != TARGET_SHA256:
        raise ValueError('Unexpected reference image')
    raw = ORIGINAL + 0x25600
    original = exe[raw:raw + SIZE]
    cases = 0
    for dims in ((350, 640, 25, 80), (480, 640, 50, 80), (200, 320, 25, 40)):
        for graphics in (0, 1):
            for direction in (0, 1, 2):
                for count in (0, 1, 3):
                    args = graphics, direction, count, dims
                    expected = run(original, ORIGINAL, *args)
                    actual = run(candidate, CANDIDATE, *args)
                    if expected != actual:
                        raise AssertionError((args, expected, actual))
                    cases += 1
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    cases = check(args.reference.read_bytes(), bind_scroll_module(args.object.read_bytes(), CANDIDATE))
    print(f'PASS: {cases} bounded scroll cases')

if __name__ == '__main__':
    main()
