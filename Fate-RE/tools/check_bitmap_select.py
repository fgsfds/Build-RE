"""Check bitmap dispatch and pixel writes with independent DS, SS and ES bases."""
import argparse
import hashlib
import operator
from pathlib import Path
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_MEM_WRITE
from unicorn import x86_const as r
from compare_exe import TARGET_SHA256

# Entry, masked callback and run callback relative to the first mask.
SELECTORS = ((137, 24, 39), (160, 65, 77), (183, 93, 99), (206, 115, 121))
BIT_COPY = 229
MEMBER_SIZE = 386


def descriptor(base, access):
    limit = 0xfffff
    value = ((limit & 0xffff) | ((base & 0xffff) << 16)
             | (((base >> 16) & 0xff) << 32) | (access << 40)
             | (((limit >> 16) & 15) << 48) | (0xcf << 48)
             | (((base >> 24) & 0xff) << 56))
    return value.to_bytes(8, 'little')


def expected_pixels(op, source, dest, src_bit, dst_bit, count):
    """The device numbers pixels from the most significant bit."""
    out = bytearray(dest)
    for index in range(count):
        s, bit = divmod(src_bit + index, 8)
        pixel = (source[s] >> (7 - bit)) & 1
        d, bit = divmod(dst_bit + index, 8)
        mask = 0x80 >> bit
        current = int(bool(out[d] & mask))
        if op(current, pixel) != current:
            out[d] ^= mask
    return out


def check_pixels(u, entry, operation, data_base, stack_base, video_base):
    source = bytes.fromhex('d6 28 6b a1 74 ce 19 f0')
    initial = bytes.fromhex('3c 91 5b e2 0d a5 70 48')
    src, dst, sp, stop = 0x4000, 0x8000, 0xff00, 0x10000
    u.mem_write(data_base + src, source)
    cases = 0
    for src_bit in range(8):
        for dst_bit in range(8):
            first = 8 - dst_bit
            for count in sorted({1, max(1, first - 1), first, first + 1, first + 8, first + 9, 32, 39}):
                u.mem_write(video_base + dst - 1, b'\x5a' + initial + b'\xa5')
                u.mem_write(stack_base + sp, stop.to_bytes(4, 'little'))
                u.reg_write(r.UC_X86_REG_ESI, src)
                u.reg_write(r.UC_X86_REG_EDI, dst)
                u.reg_write(r.UC_X86_REG_EDX, src_bit | (dst_bit << 8))
                u.reg_write(r.UC_X86_REG_ECX, count)
                u.reg_write(r.UC_X86_REG_ESP, sp)
                u.emu_start(entry, stop, count=300)
                expected = expected_pixels(operation, source, initial, src_bit, dst_bit, count)
                if (u.reg_read(r.UC_X86_REG_EIP) != stop or u.reg_read(r.UC_X86_REG_ESP) != sp + 4
                        or u.reg_read(r.UC_X86_REG_ESI) != src + (src_bit + count) // 8
                        or u.mem_read(data_base + src, len(source)) != source
                        or u.mem_read(video_base + dst - 1, len(initial) + 2) != b'\x5a' + expected + b'\xa5'):
                    raise AssertionError((operation.__name__, src_bit, dst_bit, count,
                                          expected.hex(), u.mem_read(video_base + dst, len(initial)).hex(),
                                          hex(u.reg_read(r.UC_X86_REG_ESI))))
                cases += 1
    return cases


def check_block(code, base, callbacks):
    if len(code) != MEMBER_SIZE:
        raise ValueError('Wrong bitmap member size')

    def replace(old, new):
        return new

    operations = (replace, operator.and_, operator.or_, operator.xor)
    cases = 0
    for (offset, masked, run), operation in zip(SELECTORS, operations, strict=True):
        u = Uc(UC_ARCH_X86, UC_MODE_32)
        u.mem_map(0, 0x500000)
        u.mem_write(base, code)
        video_base = 0x400000
        gdt, data_base, stack_base = 0x300000, 0x100000, 0x200000
        for index, segment_base, access in ((1, 0, 0x9b), (2, data_base, 0x93),
                                    (3, stack_base, 0x93), (4, video_base, 0x93)):
            u.mem_write(gdt+index*8, descriptor(segment_base, access))
        u.reg_write(r.UC_X86_REG_GDTR, (0, gdt, 0x27, 0))
        u.reg_write(r.UC_X86_REG_CS, 0x08)
        u.reg_write(r.UC_X86_REG_DS, 0x10)
        u.reg_write(r.UC_X86_REG_SS, 0x18)
        u.reg_write(r.UC_X86_REG_ES, 0x20)
        writes = []

        def record(cpu, access, address, size, value, user):
            writes.append((address, size, value))

        hook = u.hook_add(UC_HOOK_MEM_WRITE, record)
        # Stop immediately before RET, which would require a caller stack.
        entry = base + offset
        u.emu_start(entry, entry + 22, count=10)
        u.hook_del(hook)
        expected = [(stack_base + callbacks, 4, base + masked),
                    (stack_base + callbacks + 4, 4, base + run)]
        if writes != expected:
            raise AssertionError((hex(offset), writes, expected))
        if bytes(u.mem_read(data_base + callbacks, 8)) != bytes(8):
            raise AssertionError('Selector wrote through DS')
        cases += check_pixels(u, base + BIT_COPY, operation, data_base, stack_base, video_base)
    return cases


def check(image):
    if hashlib.sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unexpected executable')
    cases = check_block(image[0x99148:0x992ca], 0x63b48, 0x199ac)
    print(f'PASS: four SS-relative bitmap selectors and {cases} pixel spans')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    check(parser.parse_args().executable.read_bytes())
