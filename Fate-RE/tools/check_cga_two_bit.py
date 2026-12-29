"""Check the CGA driver at its original address and a second base, including its shared return."""
import argparse
import hashlib
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
from graphics_device_data import CGA_CODE, CGA_PRIVATE, bind_cga_devices
from le_fixups import read_le_fixups
import verify_c_leaf as verify

ORIGINAL, CANDIDATE = 0x70064, 0x100000
STACK, STOP = 0x500800, 0x3ff000
OUTPUTS = ('_pixel_bit_offset', '_pixel_selector', '_pixel_address', '_pixel_mask', '_pixel_color')


def bind_object(blob, image):
    pointers = read_le_fixups(image)['pointers']
    code = bytearray()
    for symbol in CGA_CODE:
        raw, length = verify.LEAVES[symbol]
        entry = ORIGINAL + len(code)
        original, fields = verify.bind_leaf_details(blob, symbol, verify.DATA_OFFSETS,
                                                    address=entry, functions=verify.FUNCTION_ADDRESSES)
        if entry != raw - 0x25600 or original != image[raw:raw + length]:
            raise ValueError(f'CGA driver mismatch for {symbol}')
        verify.verify_leaf_relocations(original, fields, pointers, entry)
        relocated, _ = verify.bind_leaf_details(blob, symbol, verify.DATA_OFFSETS,
                                                 address=CANDIDATE + len(code), functions=verify.FUNCTION_ADDRESSES)
        code.extend(relocated)
    return bytes(code)


def check_modes(image, code, blob):
    # Read actual device slots to select CGA, monochrome, text and the no-op.
    _, callbacks = bind_cga_devices(blob)
    cases = ((0, 4, True), (0, 5, True), (80, 6, True), (80, 6, False),
             (160, 3, True), (160, 7, False), (4, 0x1234, True))
    ax, bx, cx, dx = r.UC_X86_REG_EAX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX, r.UC_X86_REG_EDX
    for slot, mode, success in cases:
        for base in (ORIGINAL, CANDIDATE):
            cpu = Uc(UC_ARCH_X86, UC_MODE_32)
            cpu.mem_map(0, 0x600000)
            cpu.mem_write(ORIGINAL, image[ORIGINAL + 0x25600:ORIGINAL + 0x25600 + len(code)])
            cpu.mem_write(CANDIDATE, code)
            cpu.mem_write(verify.DATA_OFFSETS['__CgaSeg'], struct.pack('<H', 0x8210))
            cpu.mem_write(verify.DATA_OFFSETS['__CgaOff'], struct.pack('<I', 0xb8000))
            cpu.mem_write(STACK, struct.pack('<I', STOP))
            cpu.reg_write(r.UC_X86_REG_ESP, STACK)
            cpu.reg_write(ax, mode)
            for reg in (bx, cx, dx):
                cpu.reg_write(reg, 0xabc00000 + reg)
            calls = []

            def service(uc, address, size, name):
                if name == '_SetMode_':
                    calls.append((name, uc.reg_read(ax)))
                    uc.reg_write(ax, mode if success else mode + 1)
                elif name == '_GrInit_':
                    sp = uc.reg_read(r.UC_X86_REG_ESP)
                    args = struct.unpack('<5I', uc.mem_read(sp + 4, 20))
                    calls.append((name, *(uc.reg_read(reg) for reg in (ax, cx, bx, dx)), *args))
                else:
                    calls.append((name,))

            for name in ('_SetMode_', '_GrInit_', '_GetState_'):
                target = verify.FUNCTION_ADDRESSES[name]
                cpu.mem_write(target, bytes.fromhex('c2 14 00' if name == '_GrInit_' else 'c3'))
                cpu.hook_add(UC_HOOK_CODE, service, name, begin=target, end=target)
            cpu.emu_start(base + callbacks[slot] - ORIGINAL, STOP, count=100)
            expected = [] if slot == 4 else [('_SetMode_', mode)]
            if success and slot in (0, 80):
                values = (640, 1, 2) if mode == 6 else (320, 2, 4)
                expected.append(('_GrInit_', *values, 200, 1, 0xffff8210, 0xb8000, 0, 0))
            elif success and slot == 160:
                expected.append(('_GetState_',))
            if (cpu.reg_read(r.UC_X86_REG_EIP) != STOP or cpu.reg_read(r.UC_X86_REG_ESP) != STACK + 4
                    or any(cpu.reg_read(reg) != 0xabc00000 + reg for reg in (bx, cx, dx))
                    or cpu.reg_read(ax) != (mode if slot == 4 else int(success)) or calls != expected):
                raise ValueError(f'CGA device slot {slot}, mode {mode} at {base:#x}: {calls}')
    return len(cases)


def run(image, code, start, x, y, color, offset, selector):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x600000)
    cpu.mem_write(0, image[0x25600:0x25600+0x80000])
    cpu.mem_write(CANDIDATE, code)
    cpu.mem_write(STACK, struct.pack('<I', STOP))
    cpu.mem_write(verify.DATA_OFFSETS['_current_buffer_offset'], struct.pack('<I', offset))
    cpu.mem_write(verify.DATA_OFFSETS['_current_buffer_selector'], struct.pack('<H', selector))
    for name in OUTPUTS:
        cpu.mem_write(verify.DATA_OFFSETS[name], b'\xa5' * (4 if name == '_pixel_address' else 2))
    regs = ((r.UC_X86_REG_EAX, x), (r.UC_X86_REG_EDX, y), (r.UC_X86_REG_EBX, color),
            (r.UC_X86_REG_ECX, 0x12345678), (r.UC_X86_REG_ESI, 0x11223344),
            (r.UC_X86_REG_EDI, 0x55667788), (r.UC_X86_REG_EBP, 0x76543210),
            (r.UC_X86_REG_ESP, STACK))
    for reg, value in regs:
        cpu.reg_write(reg, value & 0xffffffff)
    allowed = [(verify.DATA_OFFSETS[name], 4 if name == '_pixel_address' else 2) for name in OUTPUTS]

    def check_write(_cpu, _access, address, size, _value, _user):
        if not (STACK-0x100 <= address and address+size <= STACK+4
                or any(a <= address and address+size <= a+n for a, n in allowed)):
            raise ValueError(f'Unexpected CGA write at {address:#x}')

    cpu.hook_add(UC_HOOK_MEM_WRITE, check_write)
    cpu.emu_start(start + CGA_PRIVATE['_Setup4_'], STOP, count=1000)
    assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
    assert [cpu.reg_read(reg) for reg, _ in regs[2:7]] == [v & 0xffffffff for _, v in regs[2:7]]
    assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK+4
    return tuple(bytes(cpu.mem_read(a, n)) for a, n in allowed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    image = args.reference.read_bytes()
    if hashlib.sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unknown reference executable')
    blob = args.object.read_bytes()
    code = bind_object(blob, image)
    modes = check_modes(image, code, blob)
    cases = [(x, y, color, offset, selector)
             for x in (-32768, -5, -1, 0, 1, 2, 3, 4, 159, 319, 32767)
             for y in (-3, -1, 0, 1, 2, 99, 199, 32767)
             for color, offset, selector in ((0, 0, 0x10), (3, 0xa0000, 0x20), (0xff, 0xfffffff0, 0x30))]
    for case in cases:
        assert run(image, code, ORIGINAL, *case) == run(image, code, CANDIDATE, *case), case
    print(f'PASS: {len(cases)} CGA pixel and {modes} device cases at two bases')


if __name__ == '__main__':
    main()
