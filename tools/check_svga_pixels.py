"""Compare private Super VGA pixel addresses, page callbacks and reset paths."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn import x86_const as r

from bind_extended_mode import BASE, CALLS, DATA, SIZE, bind
from compare_exe import TARGET_SHA256
from graphics_svga import PARTS

ENTRY = {name: start for start, _, name, _, _ in PARTS if name}
ORIGINAL, COPY = BASE - 0x10000, 0x140000
PAGE, STOP, STACK = 0x380000, 0x390000, 0x3f0800
SELECTOR, OFFSET, COLOR = 0x8044, 0x123456, 0xbe73
EMPTY = b'\xa5' * 12


def cases():
    yield '_NoOp_', 7, 0, (), EMPTY
    yield '_SVGAReset_', 7, 0, (0,), EMPTY
    yield '_SVGAReset16_', 7, 0, ('reset', 0), EMPTY
    for bank in (0, 1, 0x123, 0x8000, 0xffff):
        yield '_SetPage_', bank, 0, (bank,), EMPTY

    for stride, height in ((100, 600), (128, 768), (640, 480), (800, 600), (1024, 768)):
        planar = stride in (100, 128)
        width = stride * 8 if planar else stride
        points = {(x, 0) for x in (0, 1, 7, 8, width - 1)}
        points.update(((0, 1), (width - 1, height - 1)))
        # Visit the last pixel of each bank and the first pixel of the next.
        for boundary in range(65536, stride * height, 65536):
            y, column = divmod(boundary, stride)
            x = column * 8 if planar else column
            points.update(((x, y), (x - 1, y) if x else (width - 1, y - 1)))
        for x, y in sorted(points):
            address = y * stride + (x // 8 if planar else x)
            bank, low = divmod(address, 65536)
            bit = x % 8 if planar else 0
            mask = 0x8000 >> bit if planar else 0xa5a5
            pixel = pack('<I4H', OFFSET + low, SELECTOR, COLOR, mask, bit)
            yield f'_Setup{stride}_', x, y, () if stride == 100 else (bank,), pixel


def run(code, origin):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(origin, code)
    data = 0 if origin == ORIGINAL else 0x80000
    reset = CALLS['_EGAReset_'] - (0x10000 if origin == ORIGINAL else 0)
    screen = data + DATA['__Screen']
    cpu.mem_write(data + DATA['__ConfigBuffer'] + 42, pack('<HI', SELECTOR, OFFSET))
    cpu.mem_write(data + DATA['__SetVGAPage'], pack('<I', PAGE))
    events = []

    def service(uc, address, size, _):
        events.append('reset' if address == reset else uc.reg_read(r.UC_X86_REG_AX))
        sp = uc.reg_read(r.UC_X86_REG_ESP)
        uc.reg_write(r.UC_X86_REG_EAX, 0xdeadbeef)
        uc.reg_write(r.UC_X86_REG_ESP, sp + 4)
        uc.reg_write(r.UC_X86_REG_EIP, unpack('<I', uc.mem_read(sp, 4))[0])

    for address in (PAGE, reset):
        cpu.hook_add(UC_HOOK_CODE, service, begin=address, end=address)
    results = []
    for name, x, y, expected, pixel in cases():
        events.clear()
        cpu.mem_write(screen, EMPTY)
        cpu.mem_write(STACK, pack('<II', STOP, 0xfeedabcd))
        cpu.reg_write(r.UC_X86_REG_ESP, STACK)
        cpu.reg_write(r.UC_X86_REG_EAX, 0xaaaa0000 | x)
        cpu.reg_write(r.UC_X86_REG_EDX, 0xbbbb0000 | y)
        cpu.reg_write(r.UC_X86_REG_EBX, 0xcccc0000 | COLOR)
        cpu.emu_start(origin + ENTRY[name], STOP, count=200)
        assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP, name
        assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4, name
        assert cpu.mem_read(STACK + 4, 4) == pack('<I', 0xfeedabcd), name
        result = tuple(events), bytes(cpu.mem_read(screen, 12))
        assert result == (expected, pixel), (name, x, y, result, expected, pixel)
        results.append(result)
    return results


def check(image, blob):
    if sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unexpected executable')
    raw = BASE + 0x25600
    original = image[raw:raw + SIZE]
    if bind(blob)[0] != original:
        raise ValueError('Super VGA module differs from the executable')
    relocated, *_ = bind(blob, loaded=True, base=COPY)
    expected = run(original, ORIGINAL)
    actual = run(relocated, COPY)
    assert actual == expected
    return len(expected)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    print(f'PASS: {check(args.executable.read_bytes(), args.object.read_bytes())} Super VGA pixel and reset cases')
