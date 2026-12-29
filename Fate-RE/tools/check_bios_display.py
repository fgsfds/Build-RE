"""Check Watcom display probes against scripted BIOS replies and protected-mode data."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_INTR, UC_HOOK_INSN, UC_MODE_32
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
from verify_c_leaf import CODE_OFFSETS, DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES
from verify_c_suite import production_binder

SET = '_SetMode_'
DETECT = '_SysMonType_'
LEGACY = 'DCCEmulate_'
CLEAR = '_TxtClear_'
HERCULES = 'GraphicsMode_'
SUPPORT = '_ValidMode_'
SET_HERCULES = '_HercInit_'
APPLY = '_GrInit_'
RESET = '_InitVariables_'
MONO = 'CheckMONO_'
COLOR = 'CheckCGA_'
PROBE = 'probe_video_adapter_'
GDT, STACK, STOP = 0x8000, 0x1e0000, 0x1f0000
BIOS_BASE, BIOS_OFFSET = 0x100000, 0x4000
BIOS = BIOS_BASE + BIOS_OFFSET
MONO_BASE, COLOR_BASE = 0x200000, 0x300000
MONO_OFFSET, COLOR_OFFSET = 0x2000, 0x6000
MONO_SCREEN, COLOR_SCREEN = MONO_BASE + MONO_OFFSET, COLOR_BASE + COLOR_OFFSET
REGS = (r.UC_X86_REG_EAX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX, r.UC_X86_REG_EDX)


def bind_display_routines(exe, sources):
    if sha256(exe).hexdigest() != TARGET_SHA256:
        raise ValueError('Wrong reference executable')
    bind = production_binder(DATA_OFFSETS, FUNCTION_ADDRESSES, CODE_OFFSETS)
    result, cache = {}, {}
    for name, source in sources.items():
        raw, size = LEAVES[name]
        address = raw - 0x25600
        code, _ = bind(source, name, address, cache)
        if code != exe[raw:raw + size]:
            raise ValueError(f'{name} differs from the demo')
        result[name] = address, bytes(code)
    return result


def display_machine(code, *, initial_data=None):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    for address, data in code.values():
        cpu.mem_write(address, data)
    # Load the compiled defaults before installing this machine's selectors.
    for address, payload in (initial_data or {}).items():
        cpu.mem_write(address, payload)
    # Flat, BIOS, monochrome and color selectors have distinct bases.
    for index, base in enumerate((0, BIOS_BASE, MONO_BASE, COLOR_BASE), 1):
        descriptor = bytes((255, 255, 0, 0, base >> 16, 0x93, 0xcf, 0))
        cpu.mem_write(GDT + index * 8, descriptor)
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, GDT, 39, 0))
    for reg in (r.UC_X86_REG_DS, r.UC_X86_REG_ES, r.UC_X86_REG_FS, r.UC_X86_REG_SS):
        cpu.reg_write(reg, 8)
    for kind, selector, offset in (('bios_data', 16, BIOS_OFFSET), ('mono_text', 24, MONO_OFFSET),
                                   ('color_text', 32, COLOR_OFFSET)):
        cpu.mem_write(DATA_OFFSETS[f'_{kind}_selector'], struct.pack('<H', selector))
        cpu.mem_write(DATA_OFFSETS[f'_{kind}_offset'], struct.pack('<I', offset))
    cpu.mem_write(STACK, struct.pack('<I', STOP))
    cpu.reg_write(r.UC_X86_REG_ESP, STACK)
    return cpu


def run_display(cpu, start, limit):
    cpu.emu_start(start, STOP, count=limit)
    for reg, value in ((r.UC_X86_REG_EIP, STOP), (r.UC_X86_REG_ESP, STACK + 4),
                       (r.UC_X86_REG_ES, 8), (r.UC_X86_REG_FS, 8)):
        if cpu.reg_read(reg) != value:
            raise ValueError('Display routine did not return with its stack and selectors intact')


def check_text_cells(code):
    # Mode, page, columns, attribute and inclusive top, left, bottom, right.
    cases = ((3, 0, 80, 0x1e, 0, 0, 0, 0), (7, 1, 80, 0xf4, 1, 3, 4, 7),
             (3, 2, 40, 0x80, 2, 1, 3, 39), (7, 0, 80, 0, 1, 0, 0, 3),
             (3, 1, 80, 0x1f, 2, 4, 3, 2), (7, 0, 90, 0x23, 0x10001, 2, 2, 7))
    page_size = 0x1030
    for mode, page, columns, attr, top, left, bottom, right in cases:
        cpu = display_machine(code)
        cpu.mem_write(BIOS + 0x4c, struct.pack('<H', page_size))
        for field, value in (('_video_mode', mode), ('_active_text_page', page),
                             ('_text_columns', columns)):
            cpu.mem_write(DATA_OFFSETS[field], struct.pack('<H', value))
        cpu.mem_write(DATA_OFFSETS['_text_attribute'], bytes([attr]))
        buffers = {bank: bytearray(b'\xa5' * 0x4000) for bank in (MONO_SCREEN, COLOR_SCREEN)}
        for bank, data in buffers.items():
            cpu.mem_write(bank - 2, bytes(data))
        target = buffers[MONO_SCREEN if mode == 7 else COLOR_SCREEN]
        for row in range(top & 0xffff, bottom + 1):
            for column in range(left, right + 1):
                slot = 2 + page * page_size + 2 * (row * columns + column)
                target[slot:slot + 2] = bytes([0x20, attr])
        for reg, value in zip(REGS, (top, bottom, right, left)):
            cpu.reg_write(reg, value)
        run_display(cpu, code[CLEAR][0], 10000)
        for bank, expected in buffers.items():
            if cpu.mem_read(bank - 2, len(expected)) != expected:
                raise ValueError(f'Text clearing differs for mode {mode}, page {page}, bank {bank:#x}')
    return len(cases)


def check_hercules(code):
    cpu = display_machine(code)
    ports = []

    def output(uc, port, size, value, _):
        ports.append((port, size, value))

    cpu.hook_add(UC_HOOK_INSN, output, None, 1, 0, r.UC_X86_INS_OUT)
    registers = bytes((i * 29 + 3) & 255 for i in range(12))
    cpu.mem_write(DATA_OFFSETS['_hercules_crtc_registers'], registers)
    cpu.mem_write(MONO_SCREEN - 1, b'\x81' * 0x8002)
    bios = bytearray(b'\x87' * 256)
    cpu.mem_write(BIOS, bytes(bios))
    run_display(cpu, code[HERCULES][0], 20000)
    bios[0x10] |= 0x30
    bios[0x49], bios[0x4a], bios[0x84] = 11, 90, 24
    bios[0x50:0x52] = b'\0\0'
    expected = [(0x3bf, 1, 1), (0x3b8, 1, 2)]
    expected.extend((0x3b4, 2, (value << 8) + i) for i, value in enumerate(registers))
    expected.append((0x3b8, 1, 10))
    if ports != expected or cpu.mem_read(BIOS, len(bios)) != bios:
        raise ValueError('Hercules port sequence or BIOS fields differ')
    if cpu.mem_read(MONO_SCREEN - 1, 0x8002) != b'\x81' + bytes(0x8000) + b'\x81':
        raise ValueError('Hercules frame buffer clear has the wrong extent')
    return 1


def exercise(code, name, calls, expected, *, request=0, preserve=0, flags=0, equipment=0x56,
             masks=None):
    """Each scripted call specifies its service, register inputs and return values."""
    cpu = display_machine(code)
    cpu.mem_write(DATA_OFFSETS['__NoClear'], struct.pack('<H', preserve))
    cpu.mem_write(BIOS + 0x10, b'\x56')
    cpu.mem_write(BIOS + 0x88, bytes([flags]))
    cpu.reg_write(r.UC_X86_REG_EAX, request)
    if masks is not None:
        cpu.mem_write(DATA_OFFSETS['_ModeTable'], struct.pack('<3I', *masks))
    saved = {r.UC_X86_REG_EBX: 0x24681357, r.UC_X86_REG_ECX: 0x13579bdf,
             r.UC_X86_REG_EDX: 0x98badcfe, r.UC_X86_REG_EBP: 0x11223344,
             r.UC_X86_REG_ES: 8, r.UC_X86_REG_FS: 8}
    for reg, value in saved.items():
        cpu.reg_write(reg, value)
    pending = list(calls)

    def reply(service):
        if not pending:
            raise ValueError(f'{name} made an unexpected call to {service}')
        wanted, inputs, outputs = pending.pop(0)
        actual = tuple(cpu.reg_read(reg) for reg in REGS[:len(inputs)])
        if (service, actual) != (wanted, inputs):
            raise ValueError(f'{name} called {service} {actual}, expected {wanted} {inputs}')
        for reg, value in zip(REGS, outputs):
            cpu.reg_write(reg, value)

    def interrupt(uc, number, _):
        reply(number)
        uc.reg_write(r.UC_X86_REG_BP, 0xabcd)

    def helper(uc, address, size, service):
        if service == APPLY:
            args = uc.mem_read(uc.reg_read(r.UC_X86_REG_ESP) + 4, 20)
            if struct.unpack('<5I', args) != (1, 24, MONO_OFFSET, 0, 2):
                raise ValueError('Unexpected Hercules mode arguments')
        reply(service)

    cpu.hook_add(UC_HOOK_INTR, interrupt)
    helpers = (DETECT, HERCULES, APPLY) if name in (SUPPORT, SET_HERCULES) else (SUPPORT, MONO, COLOR, PROBE)
    for service in helpers:
        address = FUNCTION_ADDRESSES[service]
        cpu.mem_write(address, b'\xc2\x14\x00' if service == APPLY else b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, helper, service, begin=address, end=address)
    cpu.emu_start(code[name][0], STOP, count=250)
    saved.update({r.UC_X86_REG_ESP: STACK + 4, r.UC_X86_REG_EIP: STOP, r.UC_X86_REG_AX: expected})
    for reg, value in saved.items():
        if cpu.reg_read(reg) != value:
            raise ValueError(f'{name} register {reg} returned {cpu.reg_read(reg):#x}, expected {value:#x}')
    if pending or cpu.mem_read(BIOS + 0x10, 1)[0] != equipment:
        raise ValueError(f'{name} skipped a call or changed the wrong equipment bits')
    return 1


def check_mode_bits(code):
    """Exercise every AL with each possible source of the result."""
    cpu = display_machine(code)
    cpu.mem_write(FUNCTION_ADDRESSES[DETECT], b'\xb8\x01\x02\xa5\xa5\xc3')  # two distinct adapters
    for mode in range(256):
        bit = 1 << (mode % 32)
        for primary, secondary, expected in ((bit, 0, 1), (0, bit, 1), (~bit & 0xffffffff, 0, 0)):
            cpu.mem_write(DATA_OFFSETS['_ModeTable'], struct.pack('<3I', 0, primary, secondary))
            cpu.reg_write(r.UC_X86_REG_ESP, STACK)
            cpu.reg_write(r.UC_X86_REG_EAX, 0x5aa5ff00 | mode)
            run_display(cpu, code[SUPPORT][0], 64)
            if cpu.reg_read(r.UC_X86_REG_EAX) != expected:
                raise ValueError(f'Wrong mode bit for {mode:#x}, masks {primary:#x}/{secondary:#x}')
    return 256 * 3


def check_modes(code):
    count = 0
    # Adapters 1 and 2 support disjoint mode sets. Check high input bits,
    # the no-clear request and the five-bit shift count of the 386.
    masks = (0, 1 << 3, 1 << 31)
    for mode, expected in ((3, 1), (0x1234ff83, 1), (0x23, 1), (0x9f, 1), (0x84, 0)):
        count += exercise(code, SUPPORT, [(DETECT, (), (0xa5a50201,))], expected,
                          request=mode, masks=masks)
    for pair, supported in ((0x010d, True), (0x0f02, True), (0x100c, False), (0xff01, False)):
        calls = [(DETECT, (), (pair,))]
        if supported:
            calls += [(HERCULES, (), ()), (APPLY, (720, 2, 1, 350), ())]
        count += exercise(code, SET_HERCULES, calls, int(supported))
    for size, index in ((2, 1), (16, 15), (17, 0), (256, 15)):
        cpu = display_machine(code)
        for helper in ('set_graphics_clipping_', '_PaletteInit_'):
            cpu.mem_write(FUNCTION_ADDRESSES[helper], b'\xc3')
        cpu.mem_write(DATA_OFFSETS['_palette_size'], struct.pack('<H', size))
        cpu.mem_write(DATA_OFFSETS['_drawing_color'], b'\xff\xff')
        run_display(cpu, code[RESET][0], 250)
        if cpu.mem_read(DATA_OFFSETS['_drawing_color'], 2) != struct.pack('<H', index):
            raise ValueError(f'Wrong drawing color for palette size {size}')
        count += 1
    return count


def check(exe, obj, clear, video, monitor, modes):
    code = bind_display_routines(exe, {
        SET: modes, DETECT: monitor, LEGACY: monitor, CLEAR: clear, HERCULES: obj,
        SUPPORT: modes, SET_HERCULES: obj, RESET: video,
    })
    count = check_text_cells(code) + check_hercules(code) + check_modes(code) + check_mode_bits(code)

    def query(mode):
        return 0x10, (0xf00, 0, 0, 0), (0x5080 | mode,)

    for request, supported, preserve, equipment in (
            (0x12348007, False, 1, 0x56), (0x12340007, True, 1, 0x76),
            (15, True, 0, 0x76), (3, True, 0, 0x66), (0x13, True, 0x100, 0x66)):
        arg = (request & 0xffff) | (0xffff0000 if request & 0x8000 else 0)
        calls = [(SUPPORT, (arg,), (int(supported),))]
        if supported:
            calls.append((0x10, (request | (0x80 if preserve else 0), 0, 0, 0), (0x1234,)))
        count += exercise(code, SET, calls + [query(0x12)], 0x12, request=request,
                          preserve=preserve, equipment=equipment)

    mono = MONO, (), (6,)
    color = COLOR, (), (2,)
    probe = PROBE, (), (1,)
    combo = 0x1a00, 0, 0, 0
    present = 0x10, combo, (0x551a, 0xfedc, 0x2468, 0x1357)
    for pair, flags, helpers, result in (
            (0x0101, 0, [mono, mono], 0x0606), (0x0204, 0xa3, [], 0x0304),
            (0x0402, 0xb9, [], 0x0403), (0x0404, 0x8a, [], 0x0404),
            (0x0807, 0, [probe], 0x0810), (0x0702, 0, [probe], 0x0902),
            (0x0308, 0, [(PROBE, (), (0,))], 0x0308), (0x820c, 0, [], 0x820c),
            (0xff01, 0, [mono], 0xff06)):
        calls = [present, (0x10, combo, (0x1a, pair))] + helpers
        count += exercise(code, DETECT, calls, result, flags=flags)

    # The second probe leaves ECX's upper half from the first reply.
    # BH is compared as signed and BL as unsigned, even when bit 7 is set.
    for switches, config, flags, mode, helpers, result in (
            (11, 3, 0xb3, 3, [mono], 0x0603), (0, 0, 0xa9, 7, [mono], 0x0306),
            (4, 1, 0x87, 11, [mono], 0x0406), (5, 0x103, 0, 15, [color], 0x0205),
            (6, 0x200, 0, 3, [color, mono], 0x0602), (7, 4, 0, 7, [color, mono], 0x0206),
            (8, 0xff03, 0, 3, [color], 0x0502), (9, 0x00ff, 0, 3, [color, mono], 0x0602),
            (12, None, 0, 3, [color, mono], 0x0602)):
        calls = [(0x10, (0x1200, 0x10, 0, 0), (0, 0, 0xa5b60700 | switches, 0x42))]
        if config is not None:
            calls.append((0x10, (0x1200, 0x10, 0xa5b60000, 0), (0, config)))
        calls.extend(helpers + [query(mode)])
        count += exercise(code, LEGACY, calls, result, flags=flags)
        if config is None:
            for prefix in ([(0x10, combo, (0,))], [present, (0x10, combo, (0x1a, 13))]):
                count += exercise(code, DETECT, prefix + calls, result)
    return count


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    parser.add_argument('clear', type=Path)
    parser.add_argument('video', type=Path)
    parser.add_argument('monitor', type=Path)
    parser.add_argument('modes', type=Path)
    args = parser.parse_args()
    count = check(args.executable.read_bytes(), args.object.read_bytes(),
                  args.clear.read_bytes(), args.video.read_bytes(), args.monitor.read_bytes(),
                  args.modes.read_bytes())
    print(f'PASS: {count} display cases')
