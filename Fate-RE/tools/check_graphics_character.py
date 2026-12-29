"""Check GRAPH character output through text page selectors and bitmap device calls."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import x86_const as r

from check_bios_display import BIOS, COLOR_SCREEN, MONO_SCREEN, STACK, display_machine, run_display
from compare_exe import TARGET_SHA256
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES, bind_leaf_details

ENTRY, RAW, SIZE = 0x6f9a9, 0x94fa9, 559
SAVED = (r.UC_X86_REG_ECX, r.UC_X86_REG_ESI, r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)


def run_character(cpu, row, column, char, limit):
    for reg, value in zip((r.UC_X86_REG_EAX, r.UC_X86_REG_EDX, r.UC_X86_REG_EBX), (row, column, char)):
        cpu.reg_write(reg, 0xaaaa0000 | value)
    for reg in SAVED:
        cpu.reg_write(reg, 0x12340000 + reg)
    run_display(cpu, ENTRY, limit)
    if any(cpu.reg_read(reg) != 0x12340000 + reg for reg in SAVED):
        raise ValueError('Character output changed a preserved register')


def check_text(code):
    # Mode, page, BIOS page bytes, columns, row, column, character, attribute.
    cases = (
        (3, 0, 0x1000, 80, 0, 0, 0x41, 0x1e),
        (7, 0, 0x1000, 80, 0, 0, 0x20, 0x07),
        (7, 1, 0x1030, 80, 24, 79, 0xdb, 0xf4),
        (3, 2, 0x0840, 40, 9, 37, 0xff, 0x80),
        (1, 3, 0x0800, 40, 24, 39, 0, 0),
        (7, 2, 0x1200, 90, 13, 6, 0x81, 0xff),
    )
    for mode, page, size, columns, row, column, char, attr in cases:
        cpu = display_machine({'_PutChar_': (ENTRY, code)})
        cpu.mem_write(BIOS + 0x4c, pack('<H', size))
        cpu.mem_write(DATA_OFFSETS['_graphics_active'], b'\0')
        cpu.mem_write(DATA_OFFSETS['_text_attribute'], bytes([attr]))
        for name, value in (('_video_mode', mode), ('_active_text_page', page), ('_text_columns', columns)):
            cpu.mem_write(DATA_OFFSETS[name], pack('<H', value))
        bank = MONO_SCREEN if mode == 7 else COLOR_SCREEN
        cell = bank + page * size + 2 * (row * columns + column)
        cpu.mem_write(cell - 2, b'\xa5' * 6)
        writes = []

        def record(_cpu, _access, address, width, value, _user):
            if not STACK - 0x100 <= address < address + width <= STACK:
                writes.append((address, width, value))

        cpu.hook_add(UC_HOOK_MEM_WRITE, record)
        run_character(cpu, row, column, char, 200)
        if (writes != [(cell, 2, attr << 8 | char)] or
                cpu.mem_read(cell - 2, 6) != b'\xa5\xa5' + bytes([char, attr]) + b'\xa5\xa5'):
            raise ValueError(f'Wrong text cell for mode {mode}, page {page}')
    return len(cases)


def check_graphics(code):
    # Cell height, palette size, attribute, glyph index.
    cases = (
        (8, 16, 0x0c, 0),
        (10, 16, 0x83, 0x41),
        (12, 4, 0xff, 0xff),
        (13, 256, 0x81, 0x80),
        (14, 2, 0x0a, 0x7f),
        (16, 256, 0xfe, 0x20),
        (17, 16, 0x86, 0xfe),
    )
    row, column, prior = 3, 7, 2
    device, setup, paint = 0x110000, 0x111000, 0x111010
    callbacks = {FUNCTION_ADDRESSES[name]: action for name, action in (
        ('_setplotaction_', 'action'), ('_GrClear_', 'clear'),
        ('_StartDevice_', 'start'), ('_ResetDevice_', 'reset'),
    )}
    callbacks.update({setup: 'setup', paint: 'paint'})
    for height, colors, attr, char in cases:
        cpu = display_machine({'_PutChar_': (ENTRY, code)})
        for address in callbacks:
            cpu.mem_write(address, b'\xc3')
        cpu.mem_write(DATA_OFFSETS['_graphics_active'], b'\x01')
        cpu.mem_write(DATA_OFFSETS['_text_attribute'], bytes([attr]))
        cpu.mem_write(DATA_OFFSETS['_pixel_height'], pack('<H', height * 25))
        cpu.mem_write(DATA_OFFSETS['_text_rows'], pack('<H', 25))
        cpu.mem_write(DATA_OFFSETS['_palette_size'], pack('<H', colors))
        cpu.mem_write(DATA_OFFSETS['_video_device'], pack('<I', device))
        cpu.mem_write(device + 16, pack('<I', setup))
        cpu.mem_write(device + 60, pack('<I', paint))
        rows = 8 if height < 14 else 14
        pattern = bytes((i * 31 + char + 1) & 255 for i in range(rows))
        cpu.mem_write(DATA_OFFSETS[f'_font_{rows}_rows'] + char * rows, pattern)
        observed = []

        def callback(uc, address, _size, _user):
            if address not in callbacks:
                return
            event = callbacks[address]
            a, b, c, d = (uc.reg_read(reg) for reg in
                          (r.UC_X86_REG_EAX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX, r.UC_X86_REG_EDX))
            if event == 'setup':
                observed.append((event, a, d, b))
                # A fresh far pointer must be consumed after every setup.
                uc.mem_write(DATA_OFFSETS['_pixel_address'], pack('<IH', d * 80 + a // 8, 32))
            elif event == 'paint':
                observed.append((event, a, d, c, b, uc.reg_read(r.UC_X86_REG_ES), uc.reg_read(r.UC_X86_REG_EDI)))
            elif event == 'action':
                observed.append((event, a))
                uc.reg_write(r.UC_X86_REG_EAX, prior)
            elif event == 'clear':
                observed.append((event, a, d, b, c))
            else:
                observed.append((event,))

        cpu.hook_add(UC_HOOK_CODE, callback)
        run_character(cpu, row, column, char, 1200)
        x = column * 8
        y = row * height + (height - rows) // 2
        color = attr & (colors - 1)
        transparent = attr & 0x80 and colors != 256
        expected = [('action', 4) if transparent else ('clear', x, y, x + 7, y + height - 1), ('start',)]
        if height == rows + 2:
            y -= 1
            pattern = pattern[:1] + pattern + pattern[-1:]
        for line, bits in enumerate(pattern, y):
            expected.append(('setup', x, line, color))
            expected.append(('paint', color, 0, 8, bits, 32, line * 80 + column))
        expected.append(('reset',))
        if transparent:
            expected.append(('action', prior))
        if observed != expected:
            raise ValueError(f'Wrong bitmap character callbacks for height {height} and {colors} colors')
    return len(cases)


def check(image, blob):
    if sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unknown reference executable')
    code, _ = bind_leaf_details(blob, '_PutChar_', DATA_OFFSETS, address=ENTRY,
                                functions=FUNCTION_ADDRESSES)
    if code != image[RAW:RAW + SIZE]:
        raise ValueError('Character output differs from the executable')
    return check_text(bytes(code)), check_graphics(bytes(code))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    text, graphics = check(args.executable.read_bytes(), args.object.read_bytes())
    print(f'PASS: {text} text and {graphics} bitmap character cases')
