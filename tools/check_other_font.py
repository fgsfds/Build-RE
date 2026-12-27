"""Compare GRAPH text rows, video BIOS calls and font memory at two placements."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_INTR, UC_HOOK_INSN
from unicorn import x86_const as r
from compare_exe import TARGET_SHA256
import verify_c_leaf as verify
from verify_c_suite import TEXT_MODES


BASE, VIDEO, BIOS, STOP = 0x100000, 0x300000, 0x310000, 0x5ff000
STACK, GDT = 0x580800, 0x700000
DATA = verify.DATA_OFFSETS
ORIGIN = verify.FUNCTION_ADDRESSES['_settextrows_']
ENTRIES = {name: verify.LEAVES[name][0] - 0x25600 - ORIGIN for name in TEXT_MODES}
CALLBACKS = {verify.FUNCTION_ADDRESSES[name]: name for name in
             ('_InitState_', '_CalcNumPages_', '_PaletteInit_', '_setvideomode_')}
WORDS = ('__ErrorStatus', '__CurrActivePage', '__CurrVisualPage', '__GrCursor',
         '__Tx_Row_Min', '__Tx_Col_Min', '__Tx_Row_Max', '__Tx_Col_Max')


def bind_member(blob):
    functions = dict(verify.FUNCTION_ADDRESSES)
    functions.update({name: BASE + offset for name, offset in ENTRIES.items()})
    code = bytearray()
    for name in TEXT_MODES:
        block, _ = verify.bind_leaf_details(blob, name, DATA, address=functions[name], functions=functions)
        if len(code) != ENTRIES[name] or len(block) != verify.LEAVES[name][1]:
            raise ValueError(f'Unexpected layout for {name}')
        code.extend(block)
    return bytes(code)


def descriptor(base, code=False):
    return struct.pack('<HHBBBB', 0xffff, base & 0xffff, (base >> 16) & 255,
                       0x9a if code else 0x92, 0xcf, (base >> 24) & 255)


def run(image, member, case):
    symbol, ax, dx, bx, graphics, adapter, monitor, mode, last, bios_mode, video_ok = case
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x800000)
    if member is None:
        cpu.mem_write(0, image[0x25600:0x25600 + 0x80000])
        start = ORIGIN
    else:
        # The rebased trial has no copy of the demo to fall back to.
        cpu.mem_write(BASE, member)
        start = BASE
    for selector, base in ((8, 0), (16, 0), (24, 0), (0x28, BIOS), (0xa000, VIDEO)):
        cpu.mem_write(GDT + selector, descriptor(base, selector == 8))
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, GDT, 0xa007, 0))
    for reg, selector in ((r.UC_X86_REG_CS, 8), (r.UC_X86_REG_DS, 16), (r.UC_X86_REG_SS, 16),
                          (r.UC_X86_REG_ES, 24), (r.UC_X86_REG_FS, 16)):
        cpu.reg_write(reg, selector)
    cpu.mem_write(DATA['__BiosSeg'], struct.pack('<H', 0x28))
    cpu.mem_write(DATA['__BiosOff'], struct.pack('<I', 0x1000))
    cpu.mem_write(BIOS + 0x1000, b'\xa5' * 256)
    cpu.mem_write(BIOS + 0x1084, bytes([last]))
    cpu.mem_write(BIOS + 0x1087, bytes([last & 1]))
    cpu.mem_write(VIDEO - 4, b'\xcc' * 8200)
    for index, name in enumerate(WORDS):
        cpu.mem_write(DATA[name], struct.pack('<H', 0x1230 + index))
    cpu.mem_write(DATA['__TextPos'], struct.pack('<HH', 7, 12))
    cpu.mem_write(DATA['__GrMode'], bytes([graphics]))
    cpu.mem_write(DATA['__ConfigBuffer'], struct.pack('<10H', 640, 480, 80, 22, 16, 4, 3,
                                                    mode, adapter, monitor))
    cpu.mem_write(STACK, struct.pack('<I', STOP))
    saved = {r.UC_X86_REG_ECX: 0x12345678, r.UC_X86_REG_ESI: 0x23456789,
             r.UC_X86_REG_EDI: 0x3456789a, r.UC_X86_REG_EBP: 0x456789ab}
    for reg, value in saved.items():
        cpu.reg_write(reg, value)
    cpu.reg_write(r.UC_X86_REG_EAX, ax & 0xffffffff)
    cpu.reg_write(r.UC_X86_REG_EDX, dx & 0xffffffff)
    cpu.reg_write(r.UC_X86_REG_EBX, bx)
    cpu.reg_write(r.UC_X86_REG_ESP, STACK)
    events = []

    def callback(uc, address, _size, _data):
        name = CALLBACKS[address]
        if name == '_setvideomode_':
            events.append((name, uc.reg_read(r.UC_X86_REG_AX)))
            uc.reg_write(r.UC_X86_REG_EAX, int(video_ok))
        else:
            events.append((name,))
        sp = uc.reg_read(r.UC_X86_REG_ESP)
        target, = struct.unpack('<I', uc.mem_read(sp, 4))
        uc.reg_write(r.UC_X86_REG_ESP, sp + 4)
        uc.reg_write(r.UC_X86_REG_EIP, target)

    def interrupt(uc, number, _data):
        assert number == 0x10
        regs = tuple(uc.reg_read(reg) for reg in
                     (r.UC_X86_REG_AX, r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_DX))
        events.append(('bios', *regs))
        if regs[0] == 0xf00:
            uc.reg_write(r.UC_X86_REG_AX, 0x5000 | bios_mode)

    def port_out(uc, port, size, value, _data):
        events.append(('out', port, size, value))

    for address in CALLBACKS:
        cpu.hook_add(UC_HOOK_CODE, callback, begin=address, end=address)
    cpu.hook_add(UC_HOOK_INTR, interrupt)
    cpu.hook_add(UC_HOOK_INSN, port_out, None, 1, 0, r.UC_X86_INS_OUT)
    cpu.emu_start(start + ENTRIES[symbol], STOP, count=50000)
    saved.update({r.UC_X86_REG_ES: 24, r.UC_X86_REG_FS: 16, r.UC_X86_REG_ESP: STACK + 4,
                  r.UC_X86_REG_EIP: STOP})
    assert all(cpu.reg_read(reg) == value for reg, value in saved.items()), case
    words = tuple(struct.unpack('<h', cpu.mem_read(DATA[name], 2))[0] for name in WORDS)
    return (events, cpu.reg_read(r.UC_X86_REG_AX), words, bytes(cpu.mem_read(DATA['__ConfigBuffer'], 20)),
            bytes(cpu.mem_read(DATA['__TextPos'], 4)), bytes(cpu.mem_read(BIOS + 0x1000, 256)),
            bytes(cpu.mem_read(VIDEO - 4, 8200)))


def cases():
    """Yield symbol, AX, DX, BX, graphics, adapter, monitor, mode, last row, BIOS mode, video success."""
    # Exercise cursor shapes independently of the row count.
    for rows in (40, 50):
        for cursor in (0x404, 0x303):
            for bios in (3, 0x83):
                yield 'Load_MCGA_', rows, 0x1112, cursor, 0, 4, 1, 15, 24, bios, True

    # Include both sides of the adapter range, monitor-dependent EGA choices,
    # and BIOS row counts that differ from the requested size.
    for adapter, monitor, rows, last in (
        (3, 1, -1, 0), (3, 1, 25, 24), (3, 1, 28, 24),
        (4, 1, -1, 24), (4, 1, 40, 24), (4, 1, 50, 24), (4, 1, 43, 24),
        (5, 2, -1, 24), (5, 2, 14, 13), (5, 2, 43, 24),
        (5, 1, -1, 42), (5, 1, 43, 42), (5, 1, 14, 24),
        (6, 1, -1, 49), (6, 1, 28, 0), (6, 1, 43, 42), (6, 1, 0, 24),
        (7, 1, -1, 49), (7, 1, 50, 49), (7, 1, 25, 255), (7, 1, 40, 24),
        (8, 1, -1, 39), (8, 1, 50, 24),
    ):
        yield '_settextrows_', rows, 0, 0, 0, adapter, monitor, 15, last, 0x83, True

    # Compare EGA's decremented DX with normal DX for the same request.
    for mode, adapter, rows, last in (
        (14, 5, 25, 24),
        (15, 5, -1, 42), (15, 5, 25, 24), (15, 6, 25, 24), (15, 5, 30, 24),
        (16, 6, -1, 42), (16, 5, 43, 42), (16, 6, 60, 24),
        (17, 6, -1, 59), (17, 6, 30, 29), (17, 6, 34, 33), (17, 6, 43, 24),
        (18, 5, -1, 59), (18, 7, 60, 59), (18, 7, 34, 0), (18, 7, 25, 24),
        (19, 7, 60, 24),
    ):
        yield '_settextrows_', rows, 0, 0, 1, adapter, 1, mode, last, 0x83, True

    # A failed mode change must skip row selection. A successful one can
    # still fail on an invalid row count.
    for mode, rows, graphics, last, ok in (
        (18, 30, 1, 29, False), (18, 30, 1, 29, True),
        (16, -1, 1, 42, True), (17, 25, 1, 24, True),
        (3, 28, 0, 27, True),
    ):
        yield '_setvideomoderows_', mode, rows, 0, graphics, 6, 1, mode if graphics else 15, last, 3, ok


def check_effects(case, result):
    symbol, ax, dx, bx, graphics, adapter, _, _, _, bios_mode, video_ok = case
    events, value, words, config, pos, bios, video = result
    if ('bios', 0xf00, 0, 0, 0) in events:
        assert ('bios', bios_mode & 0x7f, 0, 0, 0) in events
    if symbol == 'Load_MCGA_':
        assert ('out', 0x3d4, 2, (bx & 0xff00) + 9) in events
        assert video == b'\xcc' * 4 + b''.join(struct.pack('<H', n & 255) for n in range(4096)) + b'\xcc' * 4
        assert bios[0x84] == ax - 1 and words[3] == 1
    elif not video_ok:
        assert events == [('_setvideomode_', ax)] and value == 0
    elif words[0]:
        assert words[0] in (-4, -1) and value == 0
        assert ('_PaletteInit_',) not in events
        assert words[1:] == tuple(range(0x1231, 0x1238)) and pos == struct.pack('<HH', 7, 12)
    else:
        assert value == (bios[0x84] + 1 if bios[0x84] else 25)
        assert struct.unpack_from('<H', config, 6)[0] == value
        assert words[1:3] == (0, 0) and words[4:] == (0, 0, value - 1, 79) and pos == bytes(4)
        assert (('_CalcNumPages_',) in events) == (not graphics)
        assert events[-2:] == [('_PaletteInit_',), ('bios', 0x500, 0, 0, 0)]
        if graphics:
            font, = [event for event in events if event[0] == 'bios' and 0x1122 <= event[1] <= 0x1124]
            requested = dx if symbol == '_setvideomoderows_' else ax
            rows = requested if requested != -1 else (43 if case[7] < 17 else 60)
            assert font[4] == rows - int(adapter == 5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    image = args.reference.read_bytes()
    assert sha256(image).hexdigest() == TARGET_SHA256
    member = bind_member(args.object.read_bytes())
    count = 0
    for case in cases():
        expected = run(image, None, case)
        actual = run(image, member, case)
        assert expected == actual, case
        try:
            check_effects(case, actual)
        except (ValueError, AssertionError) as err:
            raise AssertionError((case, actual[:3])) from err
        count += 1
    print(f'PASS: {count} text row and font cases at both placements')


if __name__ == '__main__':
    main()
