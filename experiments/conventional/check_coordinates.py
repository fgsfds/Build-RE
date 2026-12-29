"""Exercise the linked GRAPH coordinate entries and their actual software math."""
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn import x86_const as r

from check_video_moves import set_segments
from verify import require


def exercise(code, symbols, scales):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    base, stack, source, result = 0x300000, 0x200000, 0x180000, 0x180100
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(base, code)
    # Structure returns copy a stack temporary via DS and ES. Use the
    # original flat bases with distinct selectors and a 32-bit stack.
    set_segments(cpu, 0, 0)
    cpu.reg_write(r.UC_X86_REG_ES, 24)
    stop = base + 0x20000
    guard = b'\xa5' * 4

    def call(name, words=(), args=b''):
        regs = (r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX)
        for reg, value in zip(regs, words):
            cpu.reg_write(reg, value & 0xffffffff)
        cpu.mem_write(result - 4, guard + bytes([0x5a]) * 16 + guard)
        cpu.mem_write(stack, pack('<I', stop) + args)
        cpu.reg_write(r.UC_X86_REG_ESP, stack)
        cpu.reg_write(r.UC_X86_REG_ESI, result)
        cpu.emu_start(base + symbols[name], stop, count=5000)
        require(cpu.reg_read(r.UC_X86_REG_EIP) == stop and
                cpu.reg_read(r.UC_X86_REG_ESP) == stack + 4 + len(args),
                f'{name} failed to return or clean its arguments')
        return cpu.reg_read(r.UC_X86_REG_EAX)

    def pair(name, expected, words=()):
        require(call(name, words) == result and cpu.reg_read(r.UC_X86_REG_ES) == 24
                and cpu.mem_read(result - 4, 24) == guard + expected + guard,
                f'{name} changed the returned point or its bounds')

    def words(x):
        return unpack('<II', pack('<d', x))

    cases = 0
    for active in (0, 1):
        cpu.mem_write(symbols['__GrMode'], bytes([active]))
        for invert in (0, 1):
            for left, top, ox, oy in ((0, 0, 0, 0), (-47, 19, 27, -13)):
                # Dyadic deltas keep the expected results exactly representable.
                # The device dimensions deliberately differ from the clip bounds.
                cpu.mem_write(symbols['__ConfigBuffer'], pack('<hh', 320, 200))
                cpu.mem_write(symbols['__ConfigBuffer'] + 26, pack('<4h', left, left+128, top, top+64))
                cpu.mem_write(symbols['__LogOrg'], pack('<hh', ox, oy))
                cpu.mem_write(symbols['__Window'], pack('<h4f', invert, -4, -6, 12, 2))
                cpu.mem_write(scales, bytes([0xcc]) * 16)
                call('_resetscalefactor_')
                sign = 1 if invert else -1
                require(cpu.mem_read(scales, 16) == pack('<4f', sign*8, 8, sign/8, 1/16),
                        'Wrong window scale factors')
                for x, y in ((-4, 2), (12, -6), (0, 0), (1.125, -1.25), (-8.5, 4.25), (-3.9375, 1.9375)):
                    data = pack('<dd', x, y)
                    cpu.mem_write(symbols['__CurrPos_w'], data)
                    pair('_getcurrentposition_w_', data)
                    px, py = left + int((x+4)*8), top + int((2-y)*8)
                    require(call('_WtoPhysX_', words(x)) == px & 0xffffffff and
                            call('_WtoPhysY_', words(y)) & 0xffff == py & 0xffff and
                            call('_WtoScaleX_', words(x)) == int(20*x) & 0xffffffff and
                            call('_WtoScaleY_', words(y)) == int(25*sign*y) & 0xffffffff,
                            'Wrong physical coordinate or scaled extent')
                    sx, sy = px - ox, py - oy
                    window = (-4 + (px-left)/8, 2 - (py-top)/8) if active else (0, 0)
                    pair('_getwindowcoord_', pack('<dd', *window), (sx, sy))
                    expected = int.from_bytes(pack('<hh', sx, sy), 'little') if active else 0
                    cpu.mem_write(source, data)
                    require(call('_getviewcoord_w_', words(x) + words(y)) == expected and
                            call('_getviewcoord_w_87_', args=data) == expected and
                            call('_getviewcoord_wxy_', (source,)) == expected and cpu.mem_read(source, 16) == data,
                            'Register, stack or pointer view conversion differs')
                    require(cpu.mem_read(symbols['__ErrorStatus'], 2) == pack('<h', 0 if active else -3),
                            'GRAPH mode status differs')
                    cases += 1
    return cases
