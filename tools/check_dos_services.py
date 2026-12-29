"""Exercise compiled DOS service requests using synthetic interrupt replies."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE, UC_HOOK_INTR
from unicorn import x86_const as r

from check_bios_display import GDT, MONO_BASE, STACK, STOP, display_machine
from compare_exe import TARGET_SHA256
from le_fixups import read_le_fixups
from verify_c_leaf import CODE_OFFSETS, DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, verify_leaf_relocations
from verify_c_suite import production_binder

OBJECTS = {
    'cldesc': ('close_descriptor_',),
    'dosunlnk': ('remove_file_dos_',),
    'isatty': ('isatty_',),
    'rtlseek': ('lseek_',),
    'd_getvec': ('_dos_getvect_',),
    'd_setvec': ('_dos_setvect_',),
    'upal': ('allocate_graphics_dos_buffer_', 'free_graphics_dos_buffer_'),
    'gfxdos': ('initialize_graphics_memory_windows_',),
    'gfxconf': ('get_video_configuration_',),
    'hook387': ('__hook387', '__unhook387'),
}
A, B, C, D = r.UC_X86_REG_EAX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX, r.UC_X86_REG_EDX
DS, ES = r.UC_X86_REG_DS, r.UC_X86_REG_ES
ADDRESS = 0x123456
ERROR = 0xffffffff


def bind_requests(exe, build):
    if sha256(exe).hexdigest() != TARGET_SHA256:
        raise ValueError('Wrong reference executable')
    bind = production_binder(DATA_OFFSETS, FUNCTION_ADDRESSES, CODE_OFFSETS)
    pointers = read_le_fixups(exe)['pointers']
    code = {}
    for obj, names in OBJECTS.items():
        blob = (build / (obj + '.obj')).read_bytes()
        for name in names:
            raw, size = LEAVES[name]
            entry, fields = raw - 0x25600, {}
            payload, refs = bind(blob, name, entry, fields)
            if payload != exe[raw:raw + size]:
                raise ValueError(f'{name} differs from the demo')
            verify_leaf_relocations(payload, refs, pointers, entry, code_bindings=fields)
            code[name] = entry, bytes(payload)
    return code


def machine(code, extender, reply):
    cpu = display_machine(code)
    cpu.mem_write(DATA_OFFSETS['__Extender'], bytes([extender]))
    cpu.hook_add(UC_HOOK_INTR, reply)
    return cpu


def invoke(cpu, code, name, eax, ebx=0xbadbeef, ecx=0xabcdef, edx=0xcafeff):
    for reg, value in ((A, eax), (B, ebx), (C, ecx), (D, edx), (r.UC_X86_REG_ESP, STACK)):
        cpu.reg_write(reg, value)
    cpu.emu_start(code[name][0], STOP, count=200)
    assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
    assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
    assert cpu.reg_read(DS) == cpu.reg_read(ES) == 8
    return cpu.reg_read(A)


def carry(cpu, failure):
    flags = r.UC_X86_REG_EFLAGS
    cpu.reg_write(flags, (cpu.reg_read(flags) & ~1) | int(failure))


def descriptors(code, failure):
    events = []

    def interrupt(cpu, number, _):
        reg = cpu.reg_read
        service = reg(r.UC_X86_REG_AH)
        events.append(service)
        assert number == 0x21
        if service == 0x41:
            assert reg(D) == ADDRESS
        else:
            assert reg(B) == 7
        if service == 0x42:
            assert reg(r.UC_X86_REG_AL) == 2
            assert reg(C) == 0xfedc and reg(D) & 0xffff == 0xba98
            cpu.reg_write(D, 0x1234abcd)
        if service == 0x44:
            assert reg(r.UC_X86_REG_AL) == 0
            cpu.reg_write(D, 0x80 if failure else 0x7f)
        cpu.reg_write(A, 0xcafe0005 if failure else 0x80003456)
        carry(cpu, failure)

    def record(cpu, address, size, name):
        events.append((name, cpu.reg_read(A)))
        if name == 'set_io_mode_':
            assert cpu.reg_read(D) == 0
        cpu.reg_write(A, ERROR)

    cpu = machine(code, 2, interrupt)
    for name in ('set_errno_', 'set_dos_errno_', 'set_io_mode_'):
        addr = FUNCTION_ADDRESSES[name]
        cpu.mem_write(addr, b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, record, name, begin=addr, end=addr)
    assert invoke(cpu, code, 'close_descriptor_', 7) == (ERROR if failure else 0)
    assert invoke(cpu, code, 'remove_file_dos_', ADDRESS) == (ERROR if failure else 0)
    assert invoke(cpu, code, 'lseek_', 7, ebx=2, edx=0xfedcba98) == (ERROR if failure else 0xabcd3456)
    # isatty uses bit 7 in DL regardless of carry.
    assert invoke(cpu, code, 'isatty_', 7) == int(failure)
    if failure:
        assert events == [0x3e, ('set_errno_', 4), 0x41, ('set_dos_errno_', 5),
                          0x42, ('set_dos_errno_', 5), 0x44]
    else:
        assert events == [0x3e, ('set_io_mode_', 7), 0x41, 0x42, 0x44]


def vectors(code, extender):
    calls = []
    extended = 2 <= extender <= 8

    def interrupt(cpu, number, _):
        reg = cpu.reg_read
        assert number == 0x21
        calls.append(reg(r.UC_X86_REG_AX))
        if len(calls) == 1:
            assert reg(r.UC_X86_REG_CL) == (0x81 if extended else 0)
            cpu.reg_write(ES, 24)
            cpu.reg_write(B, ADDRESS)
        else:
            assert reg(DS) == 24 and reg(D) == ADDRESS
            if extended:
                assert reg(r.UC_X86_REG_CL) == 0x81

    cpu = machine(code, extender, interrupt)
    assert invoke(cpu, code, '_dos_getvect_', 0x123481) == ADDRESS
    assert cpu.reg_read(r.UC_X86_REG_DX) == 24
    invoke(cpu, code, '_dos_setvect_', 0x123481, ebx=ADDRESS, ecx=24)
    assert cpu.reg_read(D) == 0xcafeff
    assert calls == ([0x2502, 0x2504] if extended else [0x3581, 0x2581])


def buffers(code, extender, failure):
    calls = []
    dpmi = extender == 1

    def interrupt(cpu, number, _):
        reg = cpu.reg_read
        assert number == (0x31 if dpmi else 0x21)
        calls.append(reg(r.UC_X86_REG_AX))
        if len(calls) == 1:
            assert reg(B) == 17
            cpu.reg_write(A, 0x1234)
            cpu.reg_write(D, 0x4567)
            carry(cpu, failure)
        elif dpmi:
            assert reg(r.UC_X86_REG_DX) == reg(r.UC_X86_REG_BX) == 0x4567
        else:
            assert reg(r.UC_X86_REG_CX) == 0x1234

    cpu = machine(code, extender, interrupt)
    sentinel = b'\xa5' * 8
    cpu.mem_write(ADDRESS, sentinel)
    result = invoke(cpu, code, 'allocate_graphics_dos_buffer_', 257, edx=ADDRESS)
    if extender == 9 or failure:
        assert result == 0 and cpu.mem_read(ADDRESS, 8) == sentinel
        assert calls == ([] if extender == 9 else [0x100 if dpmi else 0x25c0])
        return
    fields = (0x1234, 0, 0x4567) if dpmi else (0x1234, 0x12340, 0x34)
    assert result == 1 and cpu.mem_read(ADDRESS, 8) == struct.pack('<HIH', *fields)
    invoke(cpu, code, 'free_graphics_dos_buffer_', ADDRESS)
    assert calls == ([0x100, 0x101] if dpmi else [0x25c0, 0x25c1])


def graphics_windows(code):
    windows = {'bios_data': 0x400, 'mono_text': 0xb0000, 'color_text': 0xb8000,
               'graphics': 0xa0000, 'video_rom': 0xc0000}
    for extender in (1, 2, 8, 9):
        for flags in (0, 1):
            cpu = display_machine(code)
            cpu.mem_write(DATA_OFFSETS['_dos_extender_type'], bytes([extender]))
            cpu.mem_write(DATA_OFFSETS['_extender_flags'], bytes([flags]))
            cpu.mem_write(DATA_OFFSETS['_low_memory_selector'], struct.pack('<H', 32))
            cpu.mem_write(DATA_OFFSETS['_saved_data_selector'], b'\xff\xff')
            for name in windows:
                cpu.mem_write(DATA_OFFSETS[f'_{name}_offset'], b'\xcc' * 4)
                cpu.mem_write(DATA_OFFSETS[f'_{name}_selector'], b'\xdd' * 2)
            invoke(cpu, code, 'initialize_graphics_memory_windows_', 0x12345678)
            assert cpu.mem_read(DATA_OFFSETS['_saved_data_selector'], 2) == struct.pack('<H', 8)
            # Extenders 1 and 9 use DS even when the low memory flag is set.
            selector = 8 if extender in (1, 9) else 32 if flags else None
            for name, offset in windows.items():
                base = cpu.mem_read(DATA_OFFSETS[f'_{name}_offset'], 4)
                segment = cpu.mem_read(DATA_OFFSETS[f'_{name}_selector'], 2)
                if selector is None:
                    assert base == b'\xcc' * 4 and segment == b'\xdd' * 2
                else:
                    assert base == struct.pack('<I', offset) and segment == struct.pack('<H', selector)


def video_configuration(code):
    cpu = display_machine(code)
    initialize = FUNCTION_ADDRESSES['initialize_graphics_once_']
    fields = struct.pack('<11H', 640, 480, 80, 30, 16, 4, 2, 0x12, 5, 7, 256)
    calls = []

    def initialize_graphics(uc, *_):
        calls.append(uc.reg_read(ES))
        uc.mem_write(DATA_OFFSETS['_pixel_width'], fields)
        uc.reg_write(A, 0xdeadbeef)

    cpu.mem_write(initialize, b'\xc3')
    cpu.hook_add(UC_HOOK_CODE, initialize_graphics, begin=initialize, end=initialize)
    guard = b'\xcc' * (len(fields) + 2)
    cpu.mem_write(ADDRESS - 1, guard)
    cpu.mem_write(MONO_BASE + ADDRESS - 1, guard)
    cpu.reg_write(ES, 24)
    saved = {D: 0x10203040, r.UC_X86_REG_ESI: 0x2468, r.UC_X86_REG_EDI: 0x1357}
    for reg, value in saved.items():
        cpu.reg_write(reg, value)
    cpu.reg_write(A, ADDRESS)
    cpu.emu_start(code['get_video_configuration_'][0], STOP, count=80)
    assert calls == [24] and cpu.reg_read(A) == ADDRESS
    assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP and cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
    assert cpu.reg_read(ES) == 24 and cpu.reg_read(DS) == 8
    assert all(cpu.reg_read(reg) == value for reg, value in saved.items())
    assert cpu.mem_read(ADDRESS - 1, len(guard)) == b'\xcc' + fields + b'\xcc'
    assert cpu.mem_read(MONO_BASE + ADDRESS - 1, len(guard)) == guard


def emulator(code, windows, unavailable=False):
    calls = []
    state = DATA_OFFSETS['_FPArea']
    selector = 40

    def interrupt(cpu, number, _):
        reg = cpu.reg_read
        ax = reg(r.UC_X86_REG_AX)
        if number == 0x2f:
            calls.append(ax)
            if ax == 0x1600:
                assert reg(A) >> 16 == ADDRESS >> 16
                cpu.reg_write(A, 3 if windows else 0x80)
                return
            args = reg(B), reg(C), reg(D)
            if ax == 0xfa20:
                assert args == (state, state >> 16, selector)
            elif ax == 0xfa21:
                assert args == (0, 0, selector)
            else:
                assert args == (0, 0, 0)
            cpu.reg_write(A, 0x666 if ax == 0xfa00 else 0)
        elif number == 0x31:
            assert reg(r.UC_X86_REG_ESI) == DATA_OFFSETS['_dpmi_vendor']
            calls.append(ax)
            carry(cpu, unavailable)
        elif number == 0x21 and ax == 0x2504:
            # Run the actual compiled vector setter for the DOS/4G path.
            assert reg(DS) == selector and reg(r.UC_X86_REG_CL) == 7
            assert reg(D) == CODE_OFFSETS['__int7']
            calls.append(ax)
        else:
            assert number == 0x21 and ax >> 8 == 0x30
            calls.append(0x30)

    cpu = machine(code, 2, interrupt)
    cpu.mem_write(GDT + selector, struct.pack('<Q', 0x00cf9a000000ffff))
    cpu.reg_write(r.UC_X86_REG_GDTR, (0, GDT, selector + 7, 0))
    cpu.reg_write(r.UC_X86_REG_CS, selector)
    cpu.mem_write(ADDRESS + 62, b'\0\x5a\x91')
    cr0 = cpu.reg_read(r.UC_X86_REG_CR0)
    assert not cr0 & 4
    result = invoke(cpu, code, '__hook387', ADDRESS, edx=8)
    assert result & 255 == int(windows)
    active = not windows and not unavailable
    assert cpu.mem_read(DATA_OFFSETS['_hooked'], 1)[0] == int(active)
    assert cpu.mem_read(DATA_OFFSETS['_has_wgod_emu'], 1)[0] == int(windows)
    assert cpu.mem_read(ADDRESS + 62, 3) == (b'\1\x5a\x95' if active else b'\0\x5a\x91')
    assert cpu.reg_read(r.UC_X86_REG_CR0) == cr0 | (4 if active else 0)
    result = invoke(cpu, code, '__unhook387', ADDRESS, edx=8)
    assert result & 255 == int(windows)
    assert cpu.mem_read(ADDRESS + 62, 3) == b'\0\x5a\x91'
    assert cpu.reg_read(r.UC_X86_REG_CR0) == cr0
    if windows:
        assert calls == [0x1600, 0xfa00, 0xfa22, 0xfa1e, 0xfa20, 0xfa21, 0xfa1f]
    elif unavailable:
        assert calls == [0x1600, 0xa00]
    else:
        assert calls == [0x1600, 0xa00, 0x2504, 0x30, 0x30]


def check(exe, build):
    if not __debug__:
        raise RuntimeError('This check requires Python assertions')
    code = bind_requests(exe, build)
    for failure in (False, True):
        descriptors(code, failure)
        for extender in (1, 2, 8):
            buffers(code, extender, failure)
    buffers(code, 9, False)
    for extender in (1, 2, 8, 9):
        vectors(code, extender)
    graphics_windows(code)
    video_configuration(code)
    emulator(code, windows=True)
    emulator(code, windows=False)
    emulator(code, windows=False, unavailable=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    check(args.executable.read_bytes(), args.build)
    print('PASS: descriptor, vector, graphics buffer, selector, video configuration and x87 interrupt contracts')
