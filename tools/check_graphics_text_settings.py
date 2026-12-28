"""Compare five GRAPH text setters with their original code and expected word writes."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_MEM_WRITE
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
from verify_c_leaf import DATA_OFFSETS, bind_leaf_details

SETTINGS, ERROR = 0x16ca1, 0x16c66
COPY, STACK, STOP = 0x100000, 0x3ff000, 0x3fff00
KEEP = (r.UC_X86_REG_EBX, r.UC_X86_REG_ECX, r.UC_X86_REG_ESI, r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)
PAIRS = ((0, 0), (0, -9), (17, 0), (-3, 12), (-32768, 32767), (32767, -32768))
SINGLE = tuple((x,) for x in (0, 1, -1, -32768, 32767))
MODULES = (
    ('chsize', '_setcharsize_', 0x7162c, 31, 6, PAIRS),
    ('txorient', '_settextorient_', 0x7164b, 34, 0, PAIRS),
    ('txpath', '_settextpath_', 0x7166d, 7, 4, SINGLE),
    ('chspace', '_setcharspacing_', 0x71674, 7, 10, SINGLE),
    ('txalign', '_settextalign_', 0x7167b, 14, 12, PAIRS),
)


def run(code, address, args):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(address, bytes(code))
    cpu.mem_write(ERROR - 4, b'\xa5' * (SETTINGS + 24 - ERROR))
    cpu.mem_write(STACK, pack('<II', STOP, 0xfeedabcd))
    cpu.reg_write(r.UC_X86_REG_ESP, STACK)
    for reg in KEEP:
        cpu.reg_write(reg, 0x12340000 + reg)
    for reg, value in zip((r.UC_X86_REG_EAX, r.UC_X86_REG_EDX), args):
        cpu.reg_write(reg, 0xabcd0000 | (value & 0xffff))

    writes = []
    def record(uc, access, addr, size, value, data):
        if not STACK - 16 <= addr < STACK:
            writes.append((addr, size, value))

    cpu.hook_add(UC_HOOK_MEM_WRITE, record)
    cpu.emu_start(address, STOP, count=50)
    assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
    assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
    assert cpu.mem_read(STACK + 4, 4) == pack('<I', 0xfeedabcd)
    assert all(cpu.reg_read(reg) == 0x12340000 + reg for reg in KEEP)
    return writes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    for name, *_ in MODULES:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    image = args.exe.read_bytes()
    if sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Expected the reference executable')
    count = 0
    for name, symbol, address, length, offset, cases in MODULES:
        raw = address + 0x25600
        original = image[raw:raw + length]
        blob = getattr(args, name).read_bytes()
        candidate, _ = bind_leaf_details(blob, symbol, DATA_OFFSETS, address=COPY)
        for values in cases:
            words = tuple(map(abs, values)) if name == 'chsize' else values
            expected = [(SETTINGS + offset + 2*i, 2, x & 0xffff) for i, x in enumerate(words)]
            if name == 'txorient' and values == (0, 0):
                expected = [(ERROR, 2, 0xfffc)]
            for code, base in ((original, address), (candidate, COPY)):
                result = run(code, base, values)
                assert result == expected, (symbol, values, base, result, expected)
            count += 1
    print(f'PASS: {count} GRAPH text setter comparisons')


if __name__ == '__main__':
    main()
