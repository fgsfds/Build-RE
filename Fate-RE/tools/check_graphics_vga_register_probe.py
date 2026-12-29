"""Compare VGA register probing with modeled port responses."""
import argparse
from pathlib import Path

from unicorn import UC_HOOK_INSN
from unicorn import x86_const as r

from check_graphics_adapter_override import ENTRY, COPY, probe, probe_machine


def check(image, obj):
    events, state = [], {}
    cpu = probe_machine(image, obj, state)

    def port_in(machine, port, size, _):
        if size != 1:
            raise ValueError('Unexpected port width')
        if port == 0x3d5:
            value = state['id'] << 4 if state['index'] == 0x30 else state['crtc']
        elif port == 0x3cd:
            value = state['bank']
        else:
            raise ValueError(f'Unexpected input port {port:#x}')
        events.append(('in', port, value))
        return value
    def port_out(machine, port, size, value, _):
        if size != 1:
            raise ValueError('Unexpected port width')
        value &= 255
        events.append(('out', port, value))
        if port == 0x3d4:
            state['index'] = value
        elif port == 0x3d5:
            if state['index'] == 0x33 and (state['crtc_writable'] or value == 0x22):
                state['crtc'] = value
        elif port == 0x3cd:
            if value == 0x77 or value == 0x55 and state['bank_mode'] >= 1 or value == 0xaa and state['bank_mode'] == 2:
                state['bank'] = value
        else:
            raise ValueError(f'Unexpected output port {port:#x}')
    cpu.hook_add(UC_HOOK_INSN, port_in, None, 1, 0, r.UC_X86_INS_IN)
    cpu.hook_add(UC_HOOK_INSN, port_out, None, 1, 0, r.UC_X86_INS_OUT)
    cases = 0
    for ident in range(16):
        for bank_mode in range(3):
            for writable in (False, True):
                results = []
                for start in (ENTRY, COPY):
                    events.clear()
                    state.update(id=ident, index=0, crtc=0x22, bank=0x77,
                                 bank_mode=bank_mode, crtc_writable=writable)
                    result, calls = probe(cpu, start, state)
                    results.append((result, tuple(events), state['bank'], state['crtc'], calls))
                if results[0] != results[1]:
                    raise ValueError(f'VGA probe differs for {ident}, {bank_mode}, {writable}')
                if ident in (8, 9, 10):
                    expected = 11
                elif bank_mode != 2:
                    expected = 0
                else:
                    expected = 6 if writable else 5
                result, _, bank, crtc, _ = results[1]
                if (result, bank, crtc) != (expected, 0x77, 0x22):
                    raise ValueError(f'Unexpected result or register restore for {ident}, {bank_mode}, {writable}')
                cases += 1
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    print(f'PASS: {check(args.executable.read_bytes(), args.object.read_bytes())} VGA cases')
