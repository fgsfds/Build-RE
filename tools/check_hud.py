"""Optional CPU checks of the linked HUD and sprintf adapter on synthetic data."""
import argparse
import json
from pathlib import Path
import struct
import sys

from c_restoration import bind_payload, registrations, select_section
from link_omf import INPUTS
from omf_sections import read_object


def require(ok, label):
    if not ok:
        raise ValueError(label)


def link(cpu, rows, target, sections, objects, build):
    symbols = {}

    def symbol(name, address):
        require(symbols.setdefault(name, address) == address, 'Conflicting symbol ' + name)

    for row in rows:
        placement = row['targets'][target]
        section = select_section(placement, sections)
        data, records = bind_payload(row, placement, section, objects, build)
        require([list(r) for r in records] == section['relocations'], 'Unexpected HUD bindings')
        image = bytearray(data)
        for site, kind, _, obj, offset in records:
            require(kind == 7, 'Unexpected loader operand')
            struct.pack_into('<I', image, site, objects[obj - 1][1] + offset)
        cpu.mem_write(section['address'], bytes(image))
        for name, (obj, offset) in placement['bindings'].items():
            symbol(name, objects[obj - 1][1] + offset)
        _, publics = read_object((build / (row['name'] + '.obj')).read_bytes())
        for segment, offset, name in publics:
            if segment == placement['section']:
                symbol(name, section['address'] + offset)
    return symbols


def check(target, objects, sections, rows, build):
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX,
                                   UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP,
                                   UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_EDI)

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    for size, base, *_ in objects:
        cpu.mem_map(base, (size + 4095) & ~4095)
    arena = (max(base + size for size, base, *_ in objects) + 4095) & ~4095
    cpu.mem_map(arena, 0x4000)
    stack, end = arena + 0x2000, arena + 0x3000
    symbols = link(cpu, rows, target, sections, objects, build)
    regs = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
    saved = (UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)
    read, write, reg = cpu.mem_read, cpu.mem_write, cpu.reg_read
    clip = (4, 8, 308, 195)
    names = ('_window_x1', '_window_y1', '_window_x2', '_window_y2', '_xdim', '_ydim')
    for key, value in zip(names, clip + (640, 480)):
        write(symbols[key], struct.pack('<I', value))
    write(symbols['_decimal_fmt'], b'%ld\0')
    drawn = []
    formatted = []

    def word(p):
        return int.from_bytes(read(p, 4), 'little')

    # Run the restored sprintf adapter and integer_abs. Replace only the
    # underlying decimal formatter and renderer with observable callees.
    def external(cpu, address, size, name):
        args = tuple(map(reg, regs))
        if name == 'format_engine_':
            buf, fmt, cursor, writer = args
            require(fmt == symbols['_decimal_fmt'] and writer == symbols['sprintf_putc_'],
                    'Unexpected sprintf arguments')
            if not formatted:
                require(read(buf, 80) == bytes(80), 'Missing zero initializer')
            n = struct.unpack('<i', read(word(cursor), 4))[0]
            formatted.append(n)
            text = str(n).encode('ascii')
            write(buf, text)
            cpu.reg_write(UC_X86_REG_EAX, len(text))
        else:
            drawn.append(args + struct.unpack('<8I', read(reg(UC_X86_REG_ESP) + 4, 32)))
            for r in regs:
                cpu.reg_write(r, 0xbadf00d)

    for name, pop in (('format_engine_', 0), ('rotatesprite_', 32)):
        address = symbols[name]
        write(address, struct.pack('<BH', 0xc2, pop))
        cpu.hook_add(UC_HOOK_CODE, external, name, address, address)

    state = cpu.context_save()
    calls = 0

    def test(name, args, expected, numbers=()):
        nonlocal calls
        drawn.clear()
        formatted.clear()
        cpu.context_restore(state)
        write(stack - 256, b'\xcd' * 256)
        write(stack, struct.pack('<I', end) + b''.join(struct.pack('<I', n & 0xffffffff)
                                                       for n in args[4:]))
        cpu.reg_write(UC_X86_REG_ESP, stack)
        for r, v in zip(regs, args):
            cpu.reg_write(r, v & 0xffffffff)
        for i, r in enumerate(saved):
            cpu.reg_write(r, 0x57210 + i)
        cpu.emu_start(symbols[name + '_'], end, count=30000)
        require(reg(UC_X86_REG_EIP) == end and reg(UC_X86_REG_ESP) == stack + 4 * (len(args) - 3)
                and all(reg(r) == 0x57210 + i for i, r in enumerate(saved)), 'ABI ' + name)
        require(tuple(formatted) == numbers, f'{name}{args} formatted {formatted}')
        require(drawn == [tuple(v & 0xffffffff for v in d) for d in expected],
                f'{name}{args} drew {drawn}')
        calls += 1

    for flags in range(256):
        x, y = 257 * flags - 50000, 10000 - flags * 96
        tile, shade, pal = 257 * flags - 32768, flags - 128, 255 - flags
        player, sector = flags % 16, flags * 3 + 75
        write(symbols['_my_index'], struct.pack('<h', player))
        write(symbols['_player_sectors'] + player * 1014, struct.pack('<h', sector))
        write(symbols['_sectors'] + sector * 40 + 29, bytes([pal]))

        def tile_call(zoom, palette):
            return (x << 16, y << 16, zoom, 1024 if flags & 4 else 0,
                    tile, shade, palette, flags | 2, *clip)

        args = (x, y, tile, shade, flags)
        test('draw_pal_tile', args + (flags,), [tile_call(65536, flags)])
        test('draw_sprite_tile', args, [tile_call(65536, pal)])
        for scale in (-32768, -999, -3, -2, -1, 0, 1, 2, 3, 999, 32767):
            zoom = scale << 16 if scale >= 0 else 65536 // -scale
            test('draw_scaled_tile', args + (scale,), [tile_call(zoom, pal)])

    def panel(x, tile, shade, pal=0, flags=138, y=97):
        return (x << 16, y << 16, 65536, 0, tile, shade, pal, flags, 0, 0, 639, 479)

    for n in range(256):
        text = str(n)
        digits = [panel(6 - 4 * len(text) + i * 4, 3010 + int(ch), 255 - n, flags=n)
                  for i, ch in enumerate(text)]
        test('draw_inventory_count', (-2, 97, n, 255 - n, n), digits, (n,))

    def weapon_row(width, weapon, a, b, shade, x=0, y=97):
        def tile(dx, pic, tint, pal=0):
            return panel(x + dx, pic, tint, pal, y=y)

        expected = [tile(-7, 3011 + weapon, shade - 10, 7),
                    tile(-3 if width == 2 else -4, 3020, shade),
                    tile(9 if width == 2 else 13, 3021, shade)]
        numbers = (min(a, 99), min(b, 99)) if width == 2 else (a, b)
        for side, value in enumerate(numbers):
            count = min(width, 1 + (value > 9) + (value > 99))
            start = (width - count) * 4
            if side:
                start = 13 if width == 2 else (25 if count == 1 else 17)
            for i, ch in enumerate(str(value)[:count]):
                expected.append(tile(start + 4 * i, 3010 + ord(ch) - 48, shade))
        return expected, numbers

    bounds = (-2147483648, -1, 0, 9, 10, 99, 100, 999, 1000, 2147483647)
    for width, name in ((2, 'draw_weapon_pair'), (3, 'draw_weapon_triple')):
        for a in bounds:
            for b in bounds:
                for shade, weapon in ((0, -1 if width == 2 else 255), (255, 8)):
                    test(name, (weapon, 0, 97, a, b, shade), *weapon_row(width, weapon, a, b, shade))

    # Run through the real counter entries. The updated game stacks four
    # counters at the top-left and ignores five more slot masks.
    updated = target == 'update'
    slots = (6, 5, 1, 4, 3, 14, 15, 16, 17) if updated else (5, 4, 1, 3, 2, 11, 12, 13, 14)
    masks = (4, 8, 16, 32, 64, 128, 256, 512, 65536)
    player = arena + 0x100
    maxima = [100 + j for j in range(20)]
    write(symbols['_max_ammo'], struct.pack('<20i', *maxima))
    for current in range(20):
        ammo = [(j * 13 + current) % 128 for j in range(20)]
        if current % 2:
            ammo[slots[4]] = 0
        owned = bytes((j + current) % 3 != 1 for j in range(20))
        write(player + 678, struct.pack('<20h', *ammo))
        write(player + 786, struct.pack('<h', current))
        write(player + 979, owned)
        for subweapon in (32767, -32768):
            write(player + 676, struct.pack('<h', subweapon))
            for mask in (0, *masks, 0xffff, 0xffffffff):
                expected, numbers = [], []
                for i, slot in enumerate(slots):
                    if not (updated and i < 6 or mask & masks[i]):
                        continue
                    column, row = divmod(i, 3)
                    x = (0, 39, 70)[column]
                    y = 97 + 6 * row
                    if mask != 0xffffffff and not (updated and i == 0):
                        left = (96, 135, 166)[column]
                        right = left + (12 if column == 0 else 8)
                        top = 178 + row * 6
                        expected.append((0, 166 << 16, 65536, 0, 2462, 4, 0, 218,
                                         left * 2, top * 480 // 200, right * 2 - 1,
                                         (top + 6) * 480 // 200 - 1))
                    for index in ((7, 8, 2, 6) if updated and i == 0 else (slot,)):
                        j = slots[5] + 5 if i == 5 and subweapon < 0 else index
                        dim = i != 0 and (not owned[j] or (i == 4 and not ammo[j]))
                        emphasis = 20 if i == 0 else 19 if i in (3, 4) else 18
                        shade = (12 + 9 * dim - emphasis * (current == j)) & 255
                        tiles, values = weapon_row(3 if not column else 2, -1 if i == 8 else index,
                                                   ammo[j], maxima[j], shade, x, y)
                        expected.extend(tiles)
                        numbers.extend(values)
                test('draw_weapon_amounts', (player, 0, 97, mask), expected, tuple(numbers))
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
    for target, info in versions.items():
        rows = [row for row in registrations() if target in row['targets'] and
                row['source'] in ('game/drawtile', 'game/hudtiles', 'game/hudammo', 'runtime/strfmt')]
        require(len(rows) == 4, 'Missing HUD or CRT unit')
        print(target, check(target, info['objects'], layout[target], rows, args.build), 'calls passed')


if __name__ == '__main__':
    main()
