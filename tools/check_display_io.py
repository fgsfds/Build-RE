"""Replay CRT port widths, Hercules identification and the graphics cursor."""
import argparse
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE, UC_HOOK_INSN
from unicorn import x86_const as r

from check_bios_display import COLOR, MONO, bind_display_routines, display_machine, run_display
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES

CURSOR = 'toggle_graphics_cursor_line_'
PORTS = ('inp_', 'outp_', 'outpw_')
AX, BX, CX, DX = r.UC_X86_REG_EAX, r.UC_X86_REG_EBX, r.UC_X86_REG_ECX, r.UC_X86_REG_EDX
SAVED = (BX, CX, r.UC_X86_REG_ESI, r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)


def run(cpu, start, preserve, limit=160):
    saved = {reg: 0xabcdef00 + reg for reg in preserve}
    for reg, value in saved.items():
        cpu.reg_write(reg, value)
    run_display(cpu, start, limit)
    if any(cpu.reg_read(reg) != value for reg, value in saved.items()):
        raise ValueError('Caller register changed')


def stub(cpu, name, callback):
    address = FUNCTION_ADDRESSES[name]
    cpu.mem_write(address, b'\xc3')
    cpu.hook_add(UC_HOOK_CODE, callback, name, begin=address, end=address)


def check_ports(code):
    count = 0
    for port, value in ((0, 0), (0x3b8, 0x7654fedc), (0x1234ffff, 0xffffffff)):
        for name in PORTS:
            cpu = display_machine(code)
            cpu.reg_write(AX, port)
            cpu.reg_write(DX, value)
            events = []

            def read(uc, address, size, _):
                events.append((address, size, None))
                return value & 255

            def write(uc, address, size, data, _):
                events.append((address, size, data))

            cpu.hook_add(UC_HOOK_INSN, read, None, 1, 0, r.UC_X86_INS_IN)
            cpu.hook_add(UC_HOOK_INSN, write, None, 1, 0, r.UC_X86_INS_OUT)
            run(cpu, code[name][0], SAVED)
            size = 2 if name == 'outpw_' else 1
            output = None if name == 'inp_' else value & ((1 << (size * 8)) - 1)
            # OUT AL leaves the upper three bytes of the original port in EAX.
            result = {'inp_': value & 255, 'outp_': (port & ~255) | (value & 255), 'outpw_': value}
            if events != [(port & 0xffff, size, output)] or cpu.reg_read(AX) != result[name]:
                raise ValueError(f'{name} port width, value or return register differs')
            if name == 'inp_' and cpu.reg_read(DX) != value:
                raise ValueError('inp_ failed to restore EDX')
            count += 1
    return count


def check_adapters(code):
    # Exercise the real shared cursor probe on both controllers. The old
    # register value must be restored even if the test byte did not stick.
    cases = ((COLOR, False, (), 0), (COLOR, True, (), 2), (MONO, False, (), 0),
             (MONO, True, (0x80,) * 0x8001, 1), (MONO, True, (0, 1, 0x80, 0x8f), 13),
             (MONO, True, (0xff, 0x80, 0, 0x20), 14), (MONO, True, (0x7f, 0x80, 0x50), 15))
    for name, present, samples, expected in cases:
        cpu = display_machine(code)
        base = 0x3d4 if name == COLOR else 0x3b4
        old = 0x8f if present else 0xff
        events = []
        index = 0

        def write(uc, port, size, value, _):
            events.append((port, size, value))

        def read(uc, port, size, _):
            nonlocal index
            if port == base + 1:
                events.append((port, size, None))
                return 0x5a if present and len(events) == 4 else old
            if (port, size) != (0x3ba, 1) or len(events) != 5 or index >= len(samples):
                raise ValueError('Unexpected monochrome status read')
            index += 1
            return samples[index - 1]

        cpu.hook_add(UC_HOOK_INSN, write, None, 1, 0, r.UC_X86_INS_OUT)
        cpu.hook_add(UC_HOOK_INSN, read, None, 1, 0, r.UC_X86_INS_IN)
        run(cpu, code[name][0], SAVED + (DX,), 500000)
        if events != [(base, 1, 15), (base + 1, 1, None), (base + 1, 1, 0x5a),
                      (base + 1, 1, None), (base + 1, 1, old)]:
            raise ValueError(f'{name} cursor register sequence differs')
        if index != len(samples) or cpu.reg_read(AX) != expected:
            raise ValueError(f'Unexpected {name} probe result for adapter {expected}')
    return len(cases)


def check_cursor(code):
    cases = ((640, 480, 80, 30, 0, 0, 16), (320, 200, 40, 25, 39, 24, 256),
             (641, 351, 80, 25, -1, 1, 4), (640, 400, 80, 25, 4096, -1, 2))
    fields = ('_pixel_width', '_pixel_height', '_text_columns', '_text_rows',
              '_text_cursor_column', '_text_cursor_row', '_palette_size', '_drawing_color')
    for width, height, cols, rows, col, row, colors in cases:
        cpu = display_machine(code)
        for name, value in zip(fields, (width, height, cols, rows, col, row, colors, 0x57), strict=True):
            cpu.mem_write(DATA_OFFSETS[name], struct.pack('<h', value))
        calls = []

        def draw(uc, address, size, name):
            if name == '_L1SLine_':
                color, = struct.unpack('<H', uc.mem_read(DATA_OFFSETS['_drawing_color'], 2))
                coords = tuple(uc.reg_read(reg) for reg in (AX, DX, BX, CX))
                calls.append((name, color, coords))
            else:
                calls.append((name, uc.reg_read(AX)))
                uc.reg_write(AX, 3)

        for name in ('set_drawing_action_', '_L1SLine_', 'set_drawing_color_'):
            stub(cpu, name, draw)
        run(cpu, code[CURSOR][0], SAVED + (DX,))
        left = col * (width // cols)
        right = left + width // cols - 1
        y = (row + 1) * (height // rows) - 1
        coords = tuple(((n + 0x8000) % 0x10000 - 0x8000) & 0xffffffff for n in (left, y, right, y))
        if calls != [('set_drawing_action_', 4), ('_L1SLine_', (colors - 1) & 15, coords),
                     ('set_drawing_action_', 3), ('set_drawing_color_', 0x57)]:
            raise ValueError(f'Unexpected cursor span or drawing state {calls}')
    return len(cases)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('executable', 'ports', 'monitor', 'cursor'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    sources = dict.fromkeys(PORTS, args.ports.read_bytes())
    sources.update(dict.fromkeys((MONO, COLOR, 'ChkCursorReg_'), args.monitor.read_bytes()))
    sources[CURSOR] = args.cursor.read_bytes()
    routines = bind_display_routines(args.executable.read_bytes(), sources)
    print(f'PASS: {check_ports(routines)} CRT port, {check_adapters(routines)} adapter and '
          f'{check_cursor(routines)} cursor cases')
