"""Exercise all twelve GRAPH adapter paths in the original and a relocated object."""
import argparse
from hashlib import sha256
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE, UC_HOOK_INSN, UC_HOOK_INTR, UC_HOOK_MEM_READ
from unicorn import x86_const as r

from bind_extended_mode import BASE, DATA, PREFIX, SERVICES, SIZE, bind
from check_bios_display import COLOR_BASE, REGS, STACK, STOP, display_machine, run_display
from compare_exe import TARGET_SHA256

# The original CS-relative entries are offsets in the CODE object. Run it
# at that origin so neither its jump table nor its operands need editing.
ORIGINAL, COPY, BUFFER = BASE - 0x10000, 0x140000, 0x4520
SHIFT = DATA['__VGAGran']
KEEP = (r.UC_X86_REG_EBX, r.UC_X86_REG_ECX, r.UC_X86_REG_ESI,
        r.UC_X86_REG_EDI, r.UC_X86_REG_EBP)
UNTOUCHED = 0xa5


def machine(image, blob, state):
    if sha256(image).hexdigest() != TARGET_SHA256:
        raise ValueError('Unexpected executable')
    raw = BASE + 0x25600
    original = image[raw:raw + SIZE]
    code, data, table, calls = bind(blob)
    if (code != original or (len(data), len(table), len(calls)) != (53, 20, 12)
            or [sum(site < 962 for site in refs) for refs in (data, table, calls)] != [6, 13, 3]
            or {entry for site, entry in calls.items() if site < 962} != set(SERVICES.values())):
        raise ValueError('Unexpected extended mode layout or bindings')
    relocated, *_ = bind(blob, loaded=True, base=COPY)
    cpu = display_machine({'original': (ORIGINAL, original), 'copy': (COPY, relocated)})

    def video(uc, number, _):
        ax, bx, cx, dx = (uc.reg_read(reg) & 0xffff for reg in REGS)
        if number != 0x10 or cx or dx:
            raise ValueError('Unexpected video interrupt')
        state['events'].append(('int', ax, bx))
        if ax in (0x0f00, 0x6f04, 0x4f02):
            if not state['answers']:
                raise ValueError('Unexpected mode query or retry')
            uc.reg_write(r.UC_X86_REG_AX, state['answers'].pop(0))

    def real_mode(uc, address, size, service):
        ax, bx, cx, dx = (uc.reg_read(reg) for reg in REGS)
        state['events'].append(service)
        if service == '_RMAlloc_':
            if ax != 256 or not STACK - 64 <= dx <= STACK - 8:
                raise ValueError('Wrong VESA buffer request')
            state['block'] = dx
            uc.mem_write(dx, struct.pack('<HIH', 0x5a00, BUFFER, 32))
            uc.reg_write(r.UC_X86_REG_EAX, int(state['allocate']))
        elif service == '_RMInterrupt_':
            args = struct.unpack('<3I', uc.mem_read(uc.reg_read(r.UC_X86_REG_ESP) + 4, 12))
            if (ax, dx, bx, cx, args) != (0x10, 0x4f01, 0, state['mode'], (0, 0x5a00, 0)):
                raise ValueError('Wrong mode-info query')
            uc.mem_write(COLOR_BASE + BUFFER + 4, struct.pack('<3H', *state['info']))
            uc.reg_write(r.UC_X86_REG_EAX, state['status'])
        elif ax != state['block']:
            raise ValueError('Wrong VESA buffer released')

    def read_window(uc, access, address, size, value, _):
        state['reads'].append((address - COLOR_BASE - BUFFER, size))

    def port_in(uc, port, size, _):
        if size != 1:
            raise ValueError('Unexpected port read width')
        state['events'].append(('in', port))
        return state['port']

    def port_out(uc, port, size, value, _):
        state['events'].append(('out', port, size, value & ((1 << (8 * size)) - 1)))

    cpu.hook_add(UC_HOOK_INTR, video)
    cpu.hook_add(UC_HOOK_INSN, port_in, None, 1, 0, r.UC_X86_INS_IN)
    cpu.hook_add(UC_HOOK_INSN, port_out, None, 1, 0, r.UC_X86_INS_OUT)
    start = COLOR_BASE + BUFFER
    cpu.hook_add(UC_HOOK_MEM_READ, read_window, begin=start, end=start + 255)
    for name, address in SERVICES.items():
        for entry in (address - 0x10000, address):
            cpu.mem_write(entry, b'\xc2\x0c\x00' if name == '_RMInterrupt_' else b'\xc3')
            cpu.hook_add(UC_HOOK_CODE, real_mode, name, begin=entry, end=entry)
    return cpu


def check(image, blob):
    state = {}
    cpu = machine(image, blob, state)
    count = 0

    def case(adapter, mode, answers=(), *, success=True, shift=UNTOUCHED, port=0x9a,
             allocate=True, status=0x4f, info=(4, 64, 0xa000), expected_ports=()):
        nonlocal count
        traces = []
        for address, granularity in ((ORIGINAL, SHIFT), (COPY, SHIFT + 0x80000)):
            state.clear()
            state.update(events=[], answers=list(answers), mode=mode, allocate=allocate,
                         status=status, info=info, reads=[], port=port)
            cpu.mem_write(STACK, struct.pack('<II', STOP, 0xfeedabcd))
            cpu.mem_write(granularity - 1, bytes((0x5a, UNTOUCHED, 0x69)))
            cpu.reg_write(r.UC_X86_REG_ESP, STACK)
            cpu.reg_write(r.UC_X86_REG_EAX, adapter)
            cpu.reg_write(r.UC_X86_REG_EDX, mode)
            for i, reg in enumerate(KEEP):
                cpu.reg_write(reg, 0x12345000 + i)
            run_display(cpu, address + PREFIX, 1000)
            events = state['events']
            services = [event for event in events if isinstance(event, str)]
            ports = tuple(event for event in events if event[0] in ('in', 'out'))
            video = [event[1:] for event in events if event[0] == 'int']
            if adapter in (1, 11):
                expected_video = [(0x4f02, mode + 0x100 * i) for i in range(len(answers))]
            elif adapter == 2:
                expected_video = [(0x6f05, mode), (0x6f04, 0)]
            else:
                expected_video = [(mode, 0), (0xf00, 0)] * len(answers)
            if video != expected_video:
                raise ValueError(f'Unexpected BIOS registers for adapter {adapter}: {video}')
            query = adapter == 1 and allocate
            expected = ['_RMAlloc_', '_RMInterrupt_', '_RMFree_'] if query else (
                ['_RMAlloc_'] if adapter == 1 else [])
            reads = [(4, 2), (6, 2), (8, 2)] if query and status == 0x4f else []
            if (state['reads'] != reads or services != expected or state['answers']
                    or cpu.reg_read(r.UC_X86_REG_AX) != int(success) or ports != expected_ports
                    or cpu.mem_read(granularity - 1, 3) != bytes((0x5a, shift, 0x69))):
                raise ValueError(f'Unexpected mode result at {address:#x} for {adapter}, {mode:#x}: {state}')
            if (any(cpu.reg_read(reg) != 0x12345000 + i for i, reg in enumerate(KEEP))
                    or cpu.mem_read(STACK + 4, 4) != struct.pack('<I', 0xfeedabcd)):
                raise ValueError('Corrupted graphics caller frame')
            traces.append(events)
        if traces[0] != traces[1]:
            raise ValueError(f'Extended mode events differ for {adapter}, {mode:#x}')
        count += 1

    for step in list(range(1, 257)) + [512, 1024, 32767, 32768, 65535]:
        case(1, 0x103, (0x4f,), info=(step, 64, 0xa000), shift=max(0, (64 // step).bit_length() - 1))
    case(1, 0x105, allocate=False, success=False)
    case(1, 0x105, status=0x14f, success=False)
    case(1, 0x105, info=(1, 32, 0xa000), success=False)
    case(1, 0x105, info=(1, 64, 0xb000), success=False)
    case(1, 0x105, (0x14f,), success=False)
    for mode in (0, 0x13, 0x101, 0x104, 0x105, 0x3fff):
        for replies in ((0x4f,), (0x14f, 0x4f), (0x14f, 0x14f)):
            accepted = replies[-1] == 0x4f
            case(11, mode, replies, success=accepted,
                 shift=(16 if mode == 0x104 else 255) if accepted else UNTOUCHED)

    # Mode 0x66 on Video 7 enables a second bank. CHIPS falls through to
    # the Cirrus check, even if it already changed the granularity.
    case(2, 0x65, (0x64,), success=False)
    for adapter in (0, 13, 0xffff):
        case(adapter, 0x101)
    for value in (0, 0x9a, 0xff):
        unlock = (('out', 0x3c4, 2, 0xea06),)
        if not value:
            case(2, 0x65, (0x8165,), shift=16, expected_ports=unlock)
        case(2, 0x66, (0x66,), port=value, shift=255, expected_ports=unlock + (
            ('out', 0x3c4, 1, 255), ('in', 0x3c5), ('out', 0x3c5, 1, value | 16)))
        cirrus = (('out', 0x3ce, 1, 11), ('in', 0x3cf), ('out', 0x3cf, 1, value & 0xfe))
        chips = (('out', 0x46e8, 1, 0x18), ('out', 0x103, 1, 0x80), ('out', 0x46e8, 1, 8),
                 ('out', 0x3d6, 1, 11), ('in', 0x3d7), ('out', 0x3d7, 1, value | 1))
        ports = {
            3: (('out', 0x3ce, 2, 0x50f),),
            4: (('out', 0x1ce, 1, 0xbe), ('in', 0x1cf), ('out', 0x1ce, 2, ((value & 0xf7) << 8) | 0xbe)),
            8: (('out', 0x3c4, 1, 11), ('in', 0x3c5), ('out', 0x3ce, 1, 6),
                ('in', 0x3cf), ('out', 0x3cf, 1, (value & 0xf3) | 4)),
            9: chips + cirrus, 12: cirrus,
        }
        for mode in (0x61, 0x72):
            case(9, mode, (mode, mode), shift=4, port=value, expected_ports=ports[9])
            case(9, mode, (mode, 0), shift=4, success=False, port=value, expected_ports=chips)
        for adapter in (3, 4, 5, 6, 7, 8, 9, 10, 12):
            for mode in (0, 3, 0x13, 0x7f, 0x80, 0x104, 0x8000, 0xffff):
                for reported in (0, 0x83, 0xff, 0xab13):
                    ok = (reported & 0x7f) == mode
                    if value and (not ok or adapter not in (4, 8, 9, 12)):
                        continue
                    twice = adapter == 9 and ok
                    case(adapter, mode, (reported,) * (2 if twice else 1), success=ok,
                         shift=2 if twice else UNTOUCHED, port=value,
                         expected_ports=ports.get(adapter, ()) if ok else ())
    return count


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    print(f'PASS: {check(args.executable.read_bytes(), args.object.read_bytes())} extended mode cases')
