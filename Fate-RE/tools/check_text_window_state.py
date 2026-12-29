"""Exercise GRAPH text position, color, window and cursor state at two placements."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_INTR, UC_HOOK_MEM_WRITE
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
import verify_c_leaf as v

COPY, STACK, STOP = 0x100000, 0x3ff000, 0x3fff00
REGS = (r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX)
SAVED = (r.UC_X86_REG_ESI, r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)
MODULES = (
    ('text_position', 0x6ebc0, 202), ('text_color', 0x6f22c, 134),
    ('text_window', 0x6f2b2, 177), ('display_cursor', 0x6f5bd, 18),
)
INIT, OFF, END, POSITION = 0x6fd95, 0x6febd, 0x7002e, 0x6ebf2
WINDOW = ('_text_window_top', '_text_window_left', '_text_window_bottom', '_text_window_right')
CURSOR = ('_text_cursor_row', '_text_cursor_column')
OUTPUTS = tuple(0x310000 + 4*i for i in range(4))
RECT = (2, 4, 19, 70)


def cases(name):
    # Each case gives the entry, arguments, initial fields, final changes, return and trace.
    if name == 'text_position':
        initial = dict(zip(CURSOR, (7, 13)))
        previous = 6 | (10 << 16)
        yield 0, (), initial, {}, previous, [INIT]
        for row, column in ((1, 1), (18, 67), (0, 68), (20, -5), (8, 13)):
            y, x = min(19, max(2, row + 1)), min(70, max(4, column + 3))
            events = [OFF, 'getter', INIT, (0x10, 0x200, (y << 8) | x, 0x300, 0), END]
            yield 50, (row, column), initial, dict(zip(CURSOR, (y, x))), previous, events
    elif name == 'text_color':
        for graphics, colors, attr in ((0, 16, 0xd3), (0, 16, 0x65), (1, 4, 0xfa), (1, 256, 0x81)):
            initial = dict(_graphics_active=graphics, _palette_size=colors, _text_attribute=attr)
            previous = attr if graphics else (attr & 15) | ((attr & 128) >> 3)
            yield 0, (), initial, {}, previous, []
            for color in (0, 0x1a, 0xab, -1):
                if graphics:
                    value = color & ((colors - 1) | 128)
                else:
                    value = (attr & 0x70) | (color & 15) | ((color & 16) << 3)
                events = ['getter', OFF, END] if graphics else ['getter']
                yield 49, (color,), initial, {'_text_attribute': value}, previous, events
    elif name == 'text_window':
        yield 0, OUTPUTS, {}, dict(zip(OUTPUTS, (3, 5, 20, 71))), None, [INIT]
        for args in ((1, 1, 25, 80), (12, 30, 2, 3), (0, -1, 99, 100),
                     (3, 7, 3, 7), (27, 2, 31, 1), (-3, -8, -1, -2)):
            top, bottom = sorted(args[::2])
            left, right = sorted(args[1::2])
            rect = max(0, top-1), max(0, left-1), min(24, bottom-1), min(79, right-1)
            yield 53, args, {}, dict(zip(WINDOW, rect)), None, [INIT, (POSITION, 1, 1)]
    else:
        for previous, value in ((0, 1), (1, 0), (0x8001, -1), (0xffff, 0x1234)):
            yield 0, (value,), {'_cursor_enabled': previous}, {'_cursor_enabled': value}, previous, []


def run(code, base, case):
    offset, args, initial, changes, expected, trace = case
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(base, bytes(code))
    cpu.mem_write(STACK, pack('<II', STOP, 0xfeedabcd))
    cpu.reg_write(r.UC_X86_REG_ESP, STACK)
    for reg in SAVED:
        cpu.reg_write(reg, 0xaabb0000 + reg)
    for reg, value in zip(REGS, args):
        cpu.reg_write(reg, value & 0xffffffff)

    fields = dict(zip(WINDOW, RECT))
    fields.update(_text_rows=25, _text_columns=80, _active_text_page=3)
    fields.update(initial)
    fields.update(dict.fromkeys(OUTPUTS, 0xaaaa))
    locations = {}
    for name, value in fields.items():
        address = name if isinstance(name, int) else v.DATA_OFFSETS[name]
        size = 1 if name in ('_graphics_active', '_text_attribute') else 2
        locations[name] = address, size
        cpu.mem_write(address, pack('<H', value)[:size])
    allowed = {locations[key] for key in changes}
    events = []

    def write(_cpu, _access, address, size, _value, _user):
        if not STACK - 128 <= address < address + size <= STACK and (address, size) not in allowed:
            raise ValueError(f'Unexpected write at {address:#x} of {size} bytes')

    def external(uc, address, _size, _user):
        if address == base:
            events.append('getter')
            return
        if address == POSITION:
            events.append((address, uc.reg_read(REGS[0]), uc.reg_read(REGS[1])))
        else:
            events.append(address)
        sp = uc.reg_read(r.UC_X86_REG_ESP)
        uc.reg_write(r.UC_X86_REG_ESP, sp + 4)
        uc.reg_write(r.UC_X86_REG_EIP, unpack('<I', uc.mem_read(sp, 4))[0])

    def bios(uc, number, _user):
        events.append((number, *(uc.reg_read(reg) & 0xffff for reg in REGS)))

    hooks = [INIT, OFF, END]
    if offset == 53:
        hooks.append(POSITION)
    elif offset:
        hooks.append(base)
    for address in hooks:
        cpu.hook_add(UC_HOOK_CODE, external, begin=address, end=address)
    cpu.hook_add(UC_HOOK_INTR, bios)
    cpu.hook_add(UC_HOOK_MEM_WRITE, write)
    cpu.emu_start(base + offset, STOP, count=300)
    assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP and cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
    assert cpu.mem_read(STACK + 4, 4) == pack('<I', 0xfeedabcd)
    assert all(cpu.reg_read(reg) == 0xaabb0000 + reg for reg in SAVED)
    assert events == trace, (case, events)
    for key, (address, size) in locations.items():
        value = changes.get(key, fields[key])
        assert cpu.mem_read(address, size) == pack('<H', value & 0xffff)[:size], (case, key)
    if expected is not None:
        reg = r.UC_X86_REG_EAX if '_text_cursor_row' in initial else r.UC_X86_REG_AX
        assert cpu.reg_read(reg) == expected, case
    return events, cpu.reg_read(r.UC_X86_REG_EAX)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('objects', nargs=4, type=Path)
    args = parser.parse_args()
    image = args.reference.read_bytes()
    if sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unexpected reference image')
    count = 0
    for (name, address, size), path in zip(MODULES, args.objects):
        start = address + 0x25600
        original = image[start:start + size]
        candidate = getattr(v, f'bind_{name}_module')(path.read_bytes(), COPY)
        assert len(candidate) == size
        for case in cases(name):
            assert run(original, address, case) == run(candidate, COPY, case), case
            count += 1
    print(f'PASS: {count} GRAPH text state comparisons')


if __name__ == '__main__':
    main()
