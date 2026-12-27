"""Run the complete GRAPH text output member against the demo in Unicorn."""
import argparse
from hashlib import sha256
from pathlib import Path
import random
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_INTR
from unicorn import x86_const as r
from compare_exe import TARGET_SHA256
import verify_c_leaf as verify
from verify_c_suite import TEXT_OUTPUT

BASE, STACK, STOP, TEXT = 0x400000, 0x500800, 0x3ff000, 0x300000
GLOBALS = ('_text_cursor_row', '_text_cursor_column', '_text_window_left',
           '_text_window_right', '_text_window_bottom', '_text_wrap_enabled',
           '_active_text_page', '_text_window_top', '_graphics_error', '_cursor_shape', '_graphics_active')
ENTRY = {name: verify.LEAVES[name][0] - verify.LEAVES['OutputString_'][0] for name in TEXT_OUTPUT}
ORIGIN = verify.FUNCTION_ADDRESSES['OutputString_']


def bind_member(blob):
    """Rebase all six routines together, including the private call target."""
    functions = dict(verify.FUNCTION_ADDRESSES, OutputString_=BASE)
    result = bytearray()
    for name in TEXT_OUTPUT:
        code, _ = verify.bind_leaf_details(blob, name, verify.DATA_OFFSETS,
                                           address=BASE + ENTRY[name], functions=functions)
        if len(result) != ENTRY[name] or len(code) != verify.LEAVES[name][1]:
            raise ValueError(f'Unexpected text output layout for {name}')
        result.extend(code)
    return bytes(result)


def execute(image, code, case):
    function, text, first, length, translate, values = case
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x600000)
    if code is None:
        cpu.mem_write(0, image[0x25600:0x25600+0x80000])
        start = ORIGIN
    else:
        # No reference code in the rebased run. A stray call cannot silently pass.
        cpu.mem_write(BASE, code)
        start = BASE
    # Inline strlen loads ES from DS and restores the caller's selector.
    data = 0x00cf92000000ffff
    cpu.mem_write(0x1000, struct.pack('<QQQQ', 0, 0x00cf9a000000ffff, data, data))
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, 0x1000, 31, 0))
    cpu.reg_write(r.UC_X86_REG_DS, 0x10)
    cpu.reg_write(r.UC_X86_REG_SS, 0x10)
    cpu.reg_write(r.UC_X86_REG_ES, 0x18)
    start += ENTRY[function]
    cpu.mem_write(TEXT, text + b'\0\0')
    cpu.mem_write(STACK, struct.pack('<I', STOP))
    for name, value in zip(GLOBALS, values, strict=True):
        fmt = '<B' if name == '_graphics_active' else '<H'
        cpu.mem_write(verify.DATA_OFFSETS[name], struct.pack(fmt, value))
    for reg, value in ((r.UC_X86_REG_EAX, first & 0xffffffff), (r.UC_X86_REG_EDX, length & 0xffffffff),
                       (r.UC_X86_REG_EBX, translate), (r.UC_X86_REG_ESP, STACK),
                       (r.UC_X86_REG_ECX, 0x12345678), (r.UC_X86_REG_ESI, 0x23456789),
                       (r.UC_X86_REG_EDI, 0x3456789a), (r.UC_X86_REG_EBP, 0x456789ab)):
        cpu.reg_write(reg, value)
    events = []
    callbacks = {verify.FUNCTION_ADDRESSES['draw_text_character_']: 'draw',
                 verify.FUNCTION_ADDRESSES['scroll_text_window_']: 'scroll',
                 verify.FUNCTION_ADDRESSES['initialize_graphics_once_']: 'init',
                 verify.FUNCTION_ADDRESSES['hide_graphics_cursor_']: 'hide',
                 verify.FUNCTION_ADDRESSES['restore_cursor_if_enabled_']: 'restore'}

    def callback(uc, address, _size, _data):
        if address not in callbacks:
            return
        kind = callbacks[address]
        regs = (r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_EBX)
        nargs = {'draw': 3, 'scroll': 2}.get(kind, 0)
        events.append((kind, *(uc.reg_read(reg) & 0xffff for reg in regs[:nargs])))
        sp = uc.reg_read(r.UC_X86_REG_ESP)
        dest, = struct.unpack('<I', uc.mem_read(sp, 4))
        uc.reg_write(r.UC_X86_REG_ESP, sp + 4)
        uc.reg_write(r.UC_X86_REG_EIP, dest)

    def interrupt(uc, number, _data):
        if number != 0x10:
            raise ValueError(f'Unexpected interrupt {number}')
        events.append(('bios', *(uc.reg_read(reg) & 0xffff for reg in
                                (r.UC_X86_REG_EAX, r.UC_X86_REG_EBX,
                                 r.UC_X86_REG_ECX, r.UC_X86_REG_EDX))))

    for address in callbacks:
        cpu.hook_add(UC_HOOK_CODE, callback, begin=address, end=address)
    cpu.hook_add(UC_HOOK_INTR, interrupt)
    cpu.emu_start(start, STOP, count=200000)
    if cpu.reg_read(r.UC_X86_REG_EIP) != STOP or cpu.reg_read(r.UC_X86_REG_ESP) != STACK + 4:
        raise ValueError('Text-window stack or return mismatch')
    for reg, expected in ((r.UC_X86_REG_ESI, 0x23456789), (r.UC_X86_REG_EDI, 0x3456789a),
                          (r.UC_X86_REG_EBP, 0x456789ab), (r.UC_X86_REG_ECX, 0x12345678),
                          (r.UC_X86_REG_ES, 0x18)):
        if cpu.reg_read(reg) != expected:
            raise ValueError('Text-window preserved register mismatch')
    state = tuple(bytes(cpu.mem_read(verify.DATA_OFFSETS[name], 1 if name == '_graphics_active' else 2))
                  for name in GLOBALS)
    result = cpu.reg_read(r.UC_X86_REG_EAX) & 0xffff if function.endswith('cursor_') else None
    return events, state, result


def strings():
    rng = random.Random(19961018)
    texts = (b'', b'Hello', b'A\nB\rC', b'1234567890', b'\n\n\r\r',
             bytes((1, 9, 10, 13, 127, 128, 255)))
    for text in texts:
        for translate in (0, 1):
            for wrap in (0, 1):
                for row, column in ((1, 1), (3, 5), (4, 2)):
                    yield text, len(text), translate, (row, column, 1, 5, 4, wrap, 2)
    for _ in range(120):
        text = bytes(rng.choice((10, 13, 32, 65, 90, 128, 255)) for _ in range(rng.randrange(1, 20)))
        yield text, rng.randrange(-1, len(text)+1), rng.randrange(2), (
            rng.randrange(1, 5), rng.randrange(1, 6), 1, 5, 4, rng.randrange(2), rng.randrange(4))


def cases():
    # The two public wrappers call the same private writer. One stops at
    # NUL and translates CR/LF, the other processes exactly the byte count.
    defaults = (1, 0, 0x0607, 0)
    for text, length, translate, state in strings():
        yield 'OutputString_', text, TEXT, length, translate, state + defaults
    state = (3, 4, 1, 5, 4, 1, 2) + defaults
    for text in (b'', b'\r\n', b'A\0B\nC', b'123456789', b'\xff\x80\rA'):
        yield '_outtext_', text, TEXT, 0x5678, 0x1234, state
        yield '_outmem_', text, TEXT, len(text), 0x1234, state
    for count in (-32768, -5, -4, -3, -1, 0, 1, 3, 4, 5, 32767):
        yield '_scrolltextwindow_', b'', count, 0, 0, state
    for mode in (0, 1):
        yield '_gettextcursor_', b'', 0, 0, 0, state[:-1] + (mode,)
        for shape in (0, 0x0102, 0x2000, 0xffff):
            yield '_settextcursor_', b'', shape, 0, 0, state[:-1] + (mode,)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    image = args.reference.read_bytes()
    if sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unknown reference executable')
    member = bind_member(args.object.read_bytes())
    count = 0
    for case in cases():
        expected = execute(image, None, case)
        actual = execute(image, member, case)
        if actual != expected:
            raise AssertionError(f'Text-window behavior differs for {case!r}\n{expected!r}\n{actual!r}')
        count += 1
    print(f'PASS: {count} text-window cases, including callbacks and BIOS cursor state')


if __name__ == '__main__':
    main()
