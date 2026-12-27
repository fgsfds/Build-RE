"""Check GRAPH clear dispatch, rectangle bounds and drawing state restoration."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn import x86_const as r

from compare_exe import TARGET_SHA256
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES, bind_graphics_clear_module

ORIGINAL, COPY, STACK, STOP = 0x6f363, 0x100000, 0x3ff000, 0x3fff00
ARGS = (r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX)
KEEP = ARGS[1:] + (r.UC_X86_REG_ESI, r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)
HELPERS = {FUNCTION_ADDRESSES[name + '_']: name for name in (
    'initialize_graphics_once', 'hide_graphics_cursor', 'restore_cursor_if_enabled',
    'set_text_position', 'set_drawing_action', 'get_fill_pattern', 'set_fill_pattern',
    'get_drawing_color', 'set_drawing_color', 'fill_graphics_rectangle')}
PATTERN = bytes(range(1, 9))


def expected(graphics, mode, window):
    events = ['initialize_graphics_once', 'hide_graphics_cursor']
    if graphics:
        top, left, bottom, right = window
        rect = (0, 0, 642, 406)
        if mode == 1:
            rect = (13, 21, 528, 389)
        elif mode == 2:
            rect = (left * 8, top * 16, right * 8 + 7, bottom * 16 + 15)
        events += [('set_drawing_action', 3), 'get_fill_pattern', ('set_fill_pattern', None),
                   'get_drawing_color', ('set_drawing_color', 0), ('fill_graphics_rectangle', rect),
                   ('set_drawing_color', 14), ('set_fill_pattern', PATTERN), ('set_drawing_action', 2)]
    elif mode != 1:
        events.append(('text', window if mode == 2 else (0, 0, 24, 79)))
    if mode != 1:
        events.append(('set_text_position', 1, 1))
    return events + ['restore_cursor_if_enabled']


def run(code, base, graphics, mode, window):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(base, bytes(code))
    # Uneven dimensions distinguish the full screen from the last whole cell.
    config = DATA_OFFSETS['__ConfigBuffer']
    cpu.mem_write(config, pack('<4h', 643, 407, 80, 25))
    cpu.mem_write(config + 26, pack('<4h', 13, 528, 21, 389))
    cpu.mem_write(DATA_OFFSETS['_graphics_active'], bytes([graphics]))
    for side, value in zip(('top', 'left', 'bottom', 'right'), window):
        cpu.mem_write(DATA_OFFSETS['_text_window_' + side], pack('<h', value))
    cpu.mem_write(STACK, pack('<II', STOP, 0xfeedabcd))
    cpu.reg_write(r.UC_X86_REG_ESP, STACK)
    cpu.reg_write(r.UC_X86_REG_EAX, mode & 0xffffffff)
    for reg in KEEP:
        cpu.reg_write(reg, 0x12340000 + reg)

    events = []
    drawing = {'set_drawing_action': 2, 'set_drawing_color': 14}
    calls = HELPERS | {base + 423: 'text'}
    for address in calls:
        cpu.mem_write(address, b'\xc3')

    def hook(uc, address, size, data):
        name = calls.get(address)
        if not name:
            return
        args = tuple(uc.reg_read(reg) for reg in ARGS)
        value = args[0]
        if name in ('text', 'fill_graphics_rectangle'):
            events.append((name, args))
            for reg in ARGS:
                uc.reg_write(reg, 0xabc00000 + reg)
        elif name == 'set_text_position':
            events.append((name, *args[:2]))
        elif name in drawing:
            events.append((name, value))
            uc.reg_write(ARGS[0], drawing[name])
            drawing[name] = value
        elif name == 'set_fill_pattern':
            events.append((name, bytes(uc.mem_read(value, 8)) if value else None))
        else:
            events.append(name)
            if name == 'get_fill_pattern':
                assert uc.reg_read(r.UC_X86_REG_ESP) < value <= STACK - 8
                uc.mem_write(value, PATTERN)
            elif name == 'get_drawing_color':
                uc.reg_write(ARGS[0], drawing['set_drawing_color'])

    cpu.hook_add(UC_HOOK_CODE, hook)
    cpu.emu_start(base + 201, STOP, count=500)
    assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
    assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
    assert cpu.mem_read(STACK + 4, 4) == pack('<I', 0xfeedabcd)
    assert all(cpu.reg_read(reg) == 0x12340000 + reg for reg in KEEP)
    return events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    image = args.exe.read_bytes()
    if sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Expected the reference executable')
    original = image[0x94963:0x94963 + 602]
    candidate = bind_graphics_clear_module(args.object.read_bytes(), COPY)
    count = 0
    for graphics in (0, 1):
        for mode in (0, 1, 2, -1):
            windows = [(2, 5, 17, 68)]
            if mode == 2:
                windows.append((24, 79, 24, 79))
            for window in windows:
                case = graphics, mode, window
                reference = run(original, ORIGINAL, *case)
                assert reference == expected(*case), (case, reference)
                assert run(candidate, COPY, *case) == reference, case
                count += 1
    print(f'PASS: {count} GRAPH clear comparisons')


if __name__ == '__main__':
    main()
