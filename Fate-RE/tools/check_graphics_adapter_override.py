"""Exercise the complete GRAPH adapter probe with a modeled video BIOS and ROM."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE, UC_HOOK_INTR, UC_HOOK_INSN
from unicorn import x86_const as r

from check_bios_display import display_machine, run_display, STACK, STOP, MONO_BASE, COLOR_BASE
from compare_exe import TARGET_SHA256
from verify_c_leaf import bind_leaf_details, DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES
from verify_runtime_tables import sections


SYMBOL = '_SuperVGAType_'
ENTRY, COPY = FUNCTION_ADDRESSES[SYMBOL], 0x120000
ALLOC, BIOS, FREE = (FUNCTION_ADDRESSES[name] for name in ('_RMAlloc_', '_RMInterrupt_', '_RMFree_'))
ROM, BUFFER = 0x2800, 0x4800
SAVED = (r.UC_X86_REG_EBX, r.UC_X86_REG_ECX, r.UC_X86_REG_EDX,
         r.UC_X86_REG_ESI, r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)


def probe_machine(image, obj, state):
    if sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unexpected executable')
    raw, size = LEAVES[SYMBOL]
    code, bindings = bind_leaf_details(obj, SYMBOL, DATA_OFFSETS, address=COPY, functions=FUNCTION_ADDRESSES)
    if len(code) != size or len(bindings) != 17:
        raise ValueError('Unexpected adapter probe extent or references')
    _, base, signatures, _, _ = sections('svgainfo', obj)['CONST']
    cpu = display_machine({'demo': (ENTRY, image[raw:raw + size]), 'source': (COPY, code)})
    cpu.mem_write(base, signatures)
    # Use non-flat selectors for both the ROM and the real-mode transfer buffer.
    cpu.mem_write(DATA_OFFSETS['__RomSeg'], struct.pack('<H', 24))
    cpu.mem_write(DATA_OFFSETS['__RomOff'], struct.pack('<I', ROM))

    def video(machine, number, _):
        ax = machine.reg_read(r.UC_X86_REG_AX)
        if number != 0x10 or ax not in (0x1a00, 0x6f00, 0x5f00, 0x12ff):
            raise ValueError('Unexpected display service')
        params = tuple(machine.reg_read(reg) for reg in
                       (r.UC_X86_REG_BX, r.UC_X86_REG_CX, r.UC_X86_REG_DX))
        if params != (0x80 if ax == 0x12ff else 0, 0, 0):
            raise ValueError(f'Wrong BIOS arguments for {ax:#x}: {params}')
        # A BIOS may damage BP. Each service must protect the live frame.
        machine.reg_write(r.UC_X86_REG_BP, 0xabcd)
        state['calls'].append(ax)
        if ax == 0x6f00:
            machine.reg_write(r.UC_X86_REG_BX, state.get('video7', 0))
        else:
            key = {0x1a00: 'dcc', 0x5f00: 'chips', 0x12ff: 'cirrus'}[ax]
            machine.reg_write(r.UC_X86_REG_AX, state.get(key, 0x1a if key == 'dcc' else 0))

    def service(machine, address, size, _):
        eax = machine.reg_read(r.UC_X86_REG_EAX)
        edx = machine.reg_read(r.UC_X86_REG_EDX)
        state['calls'].append(address)
        if address == ALLOC:
            if eax != 256 or not STACK - 96 <= edx <= STACK - 8:
                raise ValueError('Invalid VESA buffer request')
            state['block'] = edx
            machine.mem_write(edx, struct.pack('<HIH', 0x5a00, BUFFER, 32))
            machine.reg_write(r.UC_X86_REG_EAX, int(state.get('allocate', False)))
        elif address == BIOS:
            args = struct.unpack('<3I', machine.mem_read(machine.reg_read(r.UC_X86_REG_ESP) + 4, 12))
            if (eax, edx, args) != (0x10, 0x4f00, (0, 0x5a00, 0)):
                raise ValueError('Wrong real-mode video request')
            machine.mem_write(COLOR_BASE + BUFFER, state.get('reply', b'VESA'))
            machine.reg_write(r.UC_X86_REG_EAX, state.get('status', 0x4f))
        elif eax != state['block']:
            raise ValueError('Released the wrong transfer buffer')

    cpu.hook_add(UC_HOOK_INTR, video)
    for address, instruction in ((ALLOC, b'\xc3'), (BIOS, b'\xc2\x0c\x00'), (FREE, b'\xc3')):
        cpu.mem_write(address, instruction)
        cpu.hook_add(UC_HOOK_CODE, service, begin=address, end=address)
    return cpu


def probe(cpu, entry, state):
    state['calls'] = []
    cpu.mem_write(DATA_OFFSETS['__SVGAType'], struct.pack('<H', state.get('override', 0)))
    cpu.mem_write(MONO_BASE + ROM, state.get('rom', b'').ljust(1024, b'\0'))
    cpu.mem_write(STACK, struct.pack('<II', STOP, 0x11223344))
    cpu.reg_write(r.UC_X86_REG_ESP, STACK)
    cpu.reg_write(r.UC_X86_REG_EAX, 0x12345678)
    for index, reg in enumerate(SAVED):
        cpu.reg_write(reg, 0x81234500 + index)
    run_display(cpu, entry, 5000)
    if (cpu.mem_read(STACK + 4, 4) != struct.pack('<I', 0x11223344)
            or any(cpu.reg_read(reg) != 0x81234500 + i for i, reg in enumerate(SAVED))):
        raise ValueError('Corrupted adapter caller frame')
    return cpu.reg_read(r.UC_X86_REG_AX), tuple(state['calls'])


def bios_machine(image, obj, state):
    cpu = probe_machine(image, obj, state)
    # Unresponsive VGA ports let the detection sequence continue to Cirrus and VESA.
    cpu.hook_add(UC_HOOK_INSN, lambda *_: 0, None, 1, 0, r.UC_X86_INS_IN)
    cpu.hook_add(UC_HOOK_INSN, lambda *_: None, None, 1, 0, r.UC_X86_INS_OUT)
    return cpu


def check(image, obj):
    state = {}
    cpu = bios_machine(image, obj, state)
    cases = [(dict(override=value), value) for value in (1, 2, 0x7fff, 0x8000, 0xffff)]
    cases.extend([
        (dict(dcc=0), 0),
        (dict(rom=bytes(0x7d) + b'VGA='), 3),
        (dict(rom=bytes(0x31) + b'761295520'), 4),
        (dict(rom=b'O--O---OAK'), 7), (dict(rom=b'T--T--TRIDENT'), 8),
        (dict(rom=bytes(0x37) + b'\x40\0' + bytes(7) + b'\x77\x11\x99\x66'), 10),
        (dict(video7=0x5637), 2), (dict(chips=0x125f), 9),
        (dict(cirrus=1), 0), (dict(cirrus=2), 12), (dict(cirrus=0x31), 12),
        (dict(cirrus=0x32), 0), (dict(override=0), 0),
        (dict(allocate=True), 1), (dict(allocate=True, reply=b'VESB'), 0),
        (dict(allocate=True, status=0x14f), 0),
    ])
    for settings, expected in cases:
        state.clear()
        state.update(settings)
        a, b = (probe(cpu, entry, state) for entry in (ENTRY, COPY))
        result, calls = b
        if a != b or result != expected or (settings.get('override') and calls):
            raise ValueError(f'Adapter probe differs for {settings}')
        if 'cirrus' in settings and calls != (0x1a00, 0x6f00, 0x5f00, 0x12ff) + (
                () if expected else (ALLOC,)):
            raise ValueError('Wrong Cirrus detection or VESA fallback sequence')
        if settings.get('allocate') and calls[-3:] != (ALLOC, BIOS, FREE):
            raise ValueError('Missing VESA buffer lifetime')
    return len(cases)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    print(f'PASS: {check(args.executable.read_bytes(), args.object.read_bytes())} adapter cases')
