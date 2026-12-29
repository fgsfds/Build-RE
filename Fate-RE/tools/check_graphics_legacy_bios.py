"""Compare Video-7 and Chips detection, including BIOS service priority."""
import argparse
from pathlib import Path

from check_graphics_adapter_override import ENTRY, COPY, ALLOC, bios_machine, probe


def check(image, obj):
    state = {}
    cpu = bios_machine(image, obj, state)
    cases = 0
    for first in (0, 0x5637, 0x5638, 0xffff):
        for second in (0, 0x5f, 0xff5f, 0x60):
            state.update(video7=first, chips=second)
            expected = 2 if first == 0x5637 else 9 if second & 0xff == 0x5f else 0
            calls = (0x1a00, 0x6f00)
            if expected != 2:
                calls += (0x5f00,)
            if not expected:
                calls += (0x12ff, ALLOC)
            for start in (ENTRY, COPY):
                if probe(cpu, start, state) != (expected, calls):
                    raise ValueError(f'Legacy BIOS queries differ for {first:#x}, {second:#x}')
            cases += 1
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    print(f'PASS: {check(args.executable.read_bytes(), args.object.read_bytes())} legacy BIOS cases')
