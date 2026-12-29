"""Optional isolated tests of the compiled animation units on synthetic LPF buffers."""
import argparse
import json
from pathlib import Path
import random
import struct
import sys

from c_restoration import bind_payload, registrations, select_section
from link_omf import INPUTS


def require(ok, label):
    if not ok:
        raise ValueError(label)


def check(target, objects, sections, rows, build):
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX,
                                   UC_X86_REG_ESP, UC_X86_REG_EIP, UC_X86_REG_EBP,
                                   UC_X86_REG_ESI, UC_X86_REG_EDI)

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    for size, base, *_ in objects:
        cpu.mem_map(base, (size + 4095) & ~4095)
    arena = (max(base + size for size, base, *_ in objects) + 4095) & ~4095
    cpu.mem_map(arena, 0xe0000)
    state, other, source = arena + 16, arena + 0x30010, arena + 0x60000
    packet, output = arena + 0x90001, arena + 0xa0010
    stack, end = arena + 0xd0000, arena + 0xd0100
    read, write, reg = cpu.mem_read, cpu.mem_write, cpu.reg_read
    symbols = {}
    for row in rows:
        placement = row['targets'][target]
        section = select_section(placement, sections)
        data, records = bind_payload(row, placement, section, objects, build)
        require([list(r) for r in records] == section['relocations'], 'Unexpected animation bindings')
        image = bytearray(data)
        for site, kind, _, obj, offset in records:
            require(kind == 7, 'Unexpected loader operand')
            struct.pack_into('<I', image, site, objects[obj - 1][1] + offset)
        write(section['address'], bytes(image))
        for name, (obj, offset) in placement['bindings'].items():
            address = objects[obj - 1][1] + offset
            require(symbols.setdefault(name, address) == address, 'Conflicting import ' + name)

    def word(p):
        return int.from_bytes(read(p, 4), 'little')

    # Only the driver is under test. Capture the external allocator, CRT
    # copy and error calls without running the game or its shutdown path.
    log = []

    def external(cpu, address, size, name):
        a = reg(UC_X86_REG_EAX)
        if name == 'memcpy_':
            write(a, bytes(read(reg(UC_X86_REG_EDX), reg(UC_X86_REG_EBX))))
        elif name == 'Error_':
            sp = reg(UC_X86_REG_ESP)
            log.append((name, word(sp + 4), word(sp + 8)))
        elif name == 'SafeMalloc_':
            log.append((name, a))
            cpu.reg_write(UC_X86_REG_EAX, other)
        else:
            log.append((name, a))

    for name in ('memcpy_', 'SafeMalloc_', 'SafeFree_', 'Error_'):
        address = symbols[name]
        write(address, b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, external, name, address, address)

    initial = cpu.context_save()
    calls = 0

    def call(name, a=0, d=0):
        nonlocal calls
        cpu.context_restore(initial)
        write(stack, struct.pack('<I', end))
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.reg_write(UC_X86_REG_EAX, a)
        cpu.reg_write(UC_X86_REG_EDX, d)
        saved = (UC_X86_REG_EBX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)
        for index, r in enumerate(saved):
            cpu.reg_write(r, 0x63103 + index)
        cpu.emu_start(symbols[name + '_'], end, count=800000)
        require(reg(UC_X86_REG_EIP) == end and reg(UC_X86_REG_ESP) == stack + 4 and
                all(reg(r) == 0x63103 + i for i, r in enumerate(saved)), 'Register contract ' + name)
        calls += 1
        return reg(UC_X86_REG_EAX)

    rng = random.Random(3107)
    stop = b'\x80\0\0'

    def extended(count):
        return b'\x80' + struct.pack('<H', count)

    for prefix in ('', 'secondary_'):
        call(prefix + 'check_anim_started', packet)
        require(log.pop() == ('Error_', symbols['_' + prefix + 'anim_error_format'], packet),
                'Incorrect diagnostic')
        for n in (1, 2, 3, 63, 126, 127, 128, 255, 256, 1023, 16383):
            literal = rng.randbytes(n)
            cases = [(extended(n | 0x8000) + literal, literal),
                     (extended(n | 0xc000) + b'\xd3', b'\xd3' * n),
                     (extended(n), b'\x55' * n)]
            if n < 128:
                cases += [(bytes([n]) + literal, literal), (bytes([128 + n]), b'\x55' * n)]
            if n < 256:
                cases.append((bytes([0, n, 81]), b'Q' * n))
            for op, wanted in cases:
                write(packet, op + b'\x01Z' + stop)
                write(output - 8, b'\x55' * (n + 17))
                call(prefix + 'play_run_skip_dump', packet, output)
                require(read(output - 8, n + 17) == b'\x55' * 8 + wanted + b'Z' + b'\x55' * 8,
                        f'Run/skip/dump {prefix} {n}')

    # Three records on two pages. An auxiliary record has an odd length,
    # an even padded extent and a deliberately odd stream position.
    write(symbols['_anim'], struct.pack('<I', state))
    write(source, struct.pack('<4sHHI', b'LPF ', 256, 2, 3))
    palette = rng.randbytes(1024)
    write(source + 256, palette)
    rgb = b''.join(palette[i:i+3][::-1] for i in range(0, 1024, 4))
    frames = [bytes(4) + b'\x03ABC' + stop,
              b'\0\x01\x03\0aux\0\x81\x01D' + stop,
              bytes(4) + b'\x82\x01E' + stop]
    for i, (base, group) in enumerate(((0, frames[:2]), (2, frames[2:]))):
        desc = struct.pack('<HHH', base, len(group), sum(map(len, group)))
        write(source + 1280 + i * 6, desc)
        lengths = b''.join(struct.pack('<H', len(f)) for f in group)
        write(source + 0xb00 + i * 65536, desc + bytes(2) + lengths + b''.join(group))
    for prefix, obj, delta in (('', state, 0), ('secondary_', other, 2)):
        call(prefix + 'anim_load', source)
        call(prefix + 'anim_load', source)
        require(call(prefix + 'anim_num_frames') == 3, 'Frame count')
        pal = call(prefix + 'anim_get_palette')
        require(pal == obj + 0x2068e + delta and read(pal, 768) == rgb, 'Palette conversion')
        for i, expected in enumerate((0, 0, 1, 2)):
            require(call(prefix + 'find_page', i) & 65535 == expected, 'Page search')
        call(prefix + 'load_page', 0, obj + 0x68a + delta)
        call(prefix + 'render_frame', 0, obj + 0x68a + delta)
        require(read(obj + 0x1068a + delta, 3) == b'ABC', 'Per-copy page decoding')
    require(log == [('SafeMalloc_', 0x20994)], 'Only the second copy owns an allocation')
    call('secondary_draw_frame', 1)
    require(read(state + 0x1068a, 3) == b'ADC' and read(other + 0x1068c, 3) == b'ABC',
            'Secondary page pointer passed to primary renderer')
    for i, pixels in [(1, b'ABC'), (2, b'ADC'), (3, b'ADE'), (3, b'ADE'), (1, b'ABC')]:
        address = call('anim_draw_frame', i)
        require(address == state + 0x1068a and read(address, 3) == pixels, 'Delta seek')
    require(call('secondary_anim_draw_frame', 3) == other + 0x1068c and
            read(other + 0x1068c, 3) == b'ABC' and read(state + 0x1068a, 3) == b'ADE',
            'The second copy calls the first draw helper')
    for prefix in ('secondary_', ''):
        call(prefix + 'anim_free')
        call(prefix + 'anim_free')
        require(not word(symbols['_' + prefix + 'anim_started']), 'Shutdown flag')
    require(log == [('SafeMalloc_', 0x20994), ('SafeFree_', other)], 'Allocation lifetime')
    return calls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path, help='directory containing Unicorn')
    parser.add_argument('--build', type=Path, default=Path('work/restoration-build'))
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies.resolve()))
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    layout = json.loads((INPUTS / 'runtime-layout.json').read_bytes())
    rows = [row for row in registrations() if row['source'] == 'mact/animlib']
    require(len(rows) == 2, 'Expected both animation units')
    for target, info in versions.items():
        print(target, check(target, info['objects'], layout[target], rows, args.build), 'calls passed')


if __name__ == '__main__':
    main()
