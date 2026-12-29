"""Exercise mode selection, device callbacks and recovery after a failed BIOS mode set."""
import argparse
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE, UC_HOOK_INSN, UC_HOOK_INTR
from unicorn import x86_const as r

from check_bios_display import bind_display_routines, display_machine, run_display
from graphics_device_data import TABLES, bind_table
from verify_c_leaf import DATA_OFFSETS as DATA, FUNCTION_ADDRESSES as CODE
from verify_runtime_tables import sections

# Width, height, color count, bits, pages, page spacing in paragraphs, flags.
LAYOUTS = {
    11: (720, 350, 2, 1, 1, 0, 2),
    13: (320, 200, 16, 4, 8, 0x200, 1),
    14: (640, 200, 16, 4, 4, 0x400, 1),
    15: (640, 350, 4, 2, 2, 0x800, 1),
    16: (640, 350, 16, 4, 2, 0x800, 1),
    17: (640, 480, 2, 1, 1, 0, 0),
    18: (640, 480, 16, 4, 1, 0, 1),
    19: (320, 200, 256, 8, 1, 0, 0),
}
CONFIG = DATA['__ConfigBuffer']
PREVIOUS = 19


def drivers(exe, directory):
    objects = {name: (directory / (name + '.obj')).read_bytes()
               for name in ('vidmode', 'grhgc', 'grega', 'grvga', 'gfxdev', 'gfxconf', 'grglobal')}
    code = bind_display_routines(exe, {
        '_setvideomode_': objects['vidmode'], 'SelectMode_': objects['vidmode'],
        '_InitDevice_': objects['gfxdev'], '_FiniDevice_': objects['gfxdev'],
        '_GrInit_': objects['gfxconf'], '_HercInit_': objects['grhgc'],
        '_EGAInit_': objects['grega'], '_VGAInit_': objects['grvga'],
    })
    _, base, modes, pointers, _ = sections('vidmode', objects['vidmode'])['_DATA']
    devices = {struct.unpack_from('<H', modes, site - 2)[0]: target for site, target in pointers.items()}
    _, state, globals_data, _, _ = sections('grglobal', objects['grglobal'])['_DATA']
    data = {base: modes, state: globals_data}
    for name in ('grhgc', 'grega', 'grvga'):
        payload, targets = bind_table(name + '.obj', objects[name])
        loaded = bytearray(payload)
        for site, target in targets.items():
            struct.pack_into('<I', loaded, site, target)
        data[TABLES[name + '.obj'][1]] = bytes(loaded)
    return code, data, devices


def exercise(code, data, devices, request, mode, *, small=False, fail=False, adapter=7):
    cpu = display_machine(code, initial_data=data)
    cpu.mem_write(DATA['__EgaSeg'], struct.pack('<H', 0x8120))
    cpu.mem_write(DATA['__EgaOff'], struct.pack('<I', 0xa0020))
    cpu.mem_write(DATA['__DefMode'], struct.pack('<H', 18))
    cpu.mem_write(CONFIG + 14, struct.pack('<H', PREVIOUS))
    cpu.mem_write(CONFIG + 22, struct.pack('<I', devices[PREVIOUS]))
    cpu.mem_write(DATA['__ErrorStatus'], b'\xff\xff')
    changes, writes, calls = [], [], []

    def service(machine, address, size, name):
        calls.append(name)
        if name == '_SysMonType_':
            machine.reg_write(r.UC_X86_REG_EAX, adapter)
        elif name == '_SetMode_':
            changes.append(machine.reg_read(r.UC_X86_REG_AX))
            if fail and len(changes) == 1:
                machine.reg_write(r.UC_X86_REG_EAX, 0xffff)
        elif name == '_GetState_':
            machine.mem_write(CONFIG + 6, struct.pack('<H', 25))

    def bios(machine, number, _):
        if (number, machine.reg_read(r.UC_X86_REG_AX), machine.reg_read(r.UC_X86_REG_BX)) != (16, 0x1200, 16):
            raise ValueError('Unexpected BIOS service')
        machine.reg_write(r.UC_X86_REG_EBX, 0 if small else 3)

    def output(machine, port, width, value, _):
        writes.append((port, width, value))

    for helper in ('_InitState_', '_GetState_', '_SysMonType_', '_SetMode_',
                   'GraphicsMode_', '_InitVariables_', '_settextrows_'):
        address = CODE[helper]
        cpu.mem_write(address, b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, service, helper, begin=address, end=address)
    cpu.hook_add(UC_HOOK_INTR, bios)
    cpu.hook_add(UC_HOOK_INSN, output, None, 1, 0, r.UC_X86_INS_OUT)
    cpu.reg_write(r.UC_X86_REG_EAX, request & 0xffff)
    run_display(cpu, CODE['_setvideomode_'], 600)

    def read(address, fmt):
        return struct.unpack(fmt, cpu.mem_read(address, struct.calcsize(fmt)))

    if (read(DATA['__CurrState'], '<I') != (CONFIG,)
            or read(DATA['__CurrFont'], '<I') != (DATA['__StdFont'],)
            or read(DATA['__DefMask'], '<8B') != (255,) * 8):
        raise ValueError('Mode selection changed a global pointer or the default fill mask')
    error = -2 if fail else -4 if mode is None else 0
    result = cpu.reg_read(r.UC_X86_REG_AX), read(DATA['__ErrorStatus'], '<h')[0]
    expected = [] if mode in (11, None) else [mode]
    if fail:
        expected.append(PREVIOUS)
    if result != (0 if error else 25, error) or changes != expected:
        raise ValueError(f'Wrong mode result or BIOS calls for {request}: {result}, {changes}')
    if ('_InitVariables_' in calls) != (not error) or ('_settextrows_' in calls) != (request == -1):
        raise ValueError('Wrong startup or reset path')
    selected = PREVIOUS if error else mode
    device = devices[selected]
    if small and selected in (15, 16):
        device = DATA['__GrEGA_EO']
    if read(CONFIG + 22, '<I') != (device,):
        raise ValueError('Incorrect device selection or rollback')
    if mode is None:
        return
    width, height, colors, bits, pages, spacing, flags = LAYOUTS[selected]
    if small:
        pages = max(1, pages // 4)
        if selected in (15, 16):
            colors, bits = 4, 2
    if (read(CONFIG, '<HH') != (width, height)
            or read(CONFIG + 8, '<HHH') != (colors, bits, pages)
            or read(CONFIG + 54, '<HH') != (spacing, flags)):
        raise ValueError('Incorrect framebuffer configuration')
    frame = (24, 0x2000) if selected == 11 else (0x8120, 0xa0020)
    if any(read(CONFIG + off, '<HI') != frame for off in (42, 48)):
        raise ValueError('Wrong selector or aperture offset')
    if writes != ([(0x3c4, 2, 0xf02)] if 13 <= selected <= 16 else []):
        raise ValueError('Wrong EGA plane enable sequence')


def check(exe, directory):
    values = drivers(exe, directory)
    tests = [(m, m, dict(adapter=13 if m == 11 else 7)) for m in LAYOUTS]
    tests += [(m, m, dict(small=True)) for m in range(13, 17)]
    tests += [(m, m, dict(fail=True)) for m in range(13, 20)]
    tests += [(-3, 18, {}), (-2, 19, {}), (-1, 18, {}), (12, None, {}),
              (-2, 16, dict(adapter=3)), (-2, 14, dict(adapter=3, small=True))]
    for request, mode, options in tests:
        exercise(*values, request, mode, **options)
    return len(tests)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    print(f'PASS: {check(args.exe.read_bytes(), args.build)} GRAPH mode changes and failure paths')
