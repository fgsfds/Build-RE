"""Optional CPU regressions for an already qualified Build engine object.

Use flat synthetic sectors only. No game assets, I/O or DOS services.
"""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import struct
import sys

from link_omf import INPUTS, link_section, load_module
from probe_visibility_capacity import make_corridor
from qualify_shared_engine import ORIGINAL, compare


def require(ok, label):
    if not ok:
        raise ValueError(label)


def geometry_cases(obj, target, manifest, version):
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_MEM_WRITE
    from unicorn.x86_const import (
        UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX,
        UC_X86_REG_ESP, UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP,
    )

    objects = version['objects']
    rows = [r for r in manifest['targets'][target] if r['sha256'] == ORIGINAL]
    code, = [r for r in rows if r['section'] == 1]
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    for size, origin, *_ in objects:
        cpu.mem_map(origin, (size + 4095) & ~4095)
    names = {}
    for index, offset, name in obj[1]:
        if name in code['bindings']:
            owner, linked = code['bindings'][name]
            names[name] = objects[owner - 1][1] + linked
        if index == 1:
            names[name] = code['address'] + offset
    for row in rows:
        payload, sites = link_section(row, obj, objects)
        for site, (kind, _, owner, offset) in sites.items():
            require(kind in (7, 8), 'Unexpected LE record')
            value = objects[owner - 1][1] + offset
            if kind == 8:
                value -= site + 4
            struct.pack_into('<I', payload, site - row['address'], value & 0xffffffff)
        cpu.mem_write(row['address'], bytes(payload))
    bss = [(off, s) for index, off, s in obj[1] if index == 5]
    bases = {names[s] - off for off, s in bss if s in names}
    require(len(bases) == 1, 'Displaced BSS')
    base = bases.pop()
    names.update({s: base + off for off, s in bss})
    pending = names['_clipsectorlist']
    palette = names['_colnext']
    require(palette == pending + 1024 and names['_clipobjectval'] == palette + 1024,
            'Unverified worklist adjacency')
    # Use isolated input/output buffers and a return sentinel outside the LE.
    scratch, stop, sp = 0x500000, 0x501000, 0x6fff00
    cpu.mem_map(scratch, 8192)
    cpu.mem_map(0x600000, 0x100000)
    registers = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
    saved = (UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)
    initial = cpu.context_save()
    writes = []

    def record(machine, access, address, size, value, user):
        writes.append((address - pending, size, value))

    cpu.hook_add(UC_HOOK_MEM_WRITE, record, None, pending, palette + 1023)

    def call(name, *args):
        cpu.context_restore(initial)
        writes.clear()
        for reg, value in zip(registers, args):
            cpu.reg_write(reg, value & 0xffffffff)
        for i, reg in enumerate(saved):
            cpu.reg_write(reg, 0x345678 + i)
        cpu.mem_write(sp, struct.pack('<I', stop) +
                      b''.join(struct.pack('<I', x & 0xffffffff) for x in args[4:]))
        cpu.reg_write(UC_X86_REG_ESP, sp)
        cpu.emu_start(names[name + '_'], stop, count=10000000)
        require(cpu.reg_read(UC_X86_REG_EIP) == stop, name + ' did not return')
        require(cpu.reg_read(UC_X86_REG_ESP) == sp + 4 + 4 * len(args[4:]), name + ' stack')
        require(all(cpu.reg_read(reg) == 0x345678 + i for i, reg in enumerate(saved)),
                name + ' saved registers')
        return cpu.reg_read(UC_X86_REG_EAX)

    def set_map(n, unit=1, shift=0):
        sectors, walls = map(bytearray, make_corridor(n))
        if unit != 1 or shift:
            for i in range(n):
                struct.pack_into('<ii', sectors, 40*i + 4, -4096, 4096)
            for i in range(4*n):
                x, y = struct.unpack_from('<ii', walls, 32*i)
                struct.pack_into('<II', walls, 32*i, (x*unit + shift) & 0xffffffff, y*unit)
        cpu.mem_write(names['_numsectors'], struct.pack('<h', n))
        cpu.mem_write(names['_numwalls'], struct.pack('<h', 4*n))
        cpu.mem_write(names['_sector'], bytes(sectors))
        cpu.mem_write(names['_wall'], bytes(walls))
        cpu.mem_write(names['_headspritesect'], b'\xff\xff'*n)
        cpu.mem_write(pending, bytes(2048))

    for n in (2, 511, 512, 513, 514, 768, 1024):
        set_map(n)
        result = call('cansee', 1, 1, 0, 0, 2*n-1, 1, 0, n-1)
        require(result == 1 and writes == [(2*i, 2, i) for i in range(n)], 'Sector walk')
        expected = b''.join(struct.pack('<H', i) for i in range(512, n))
        require(cpu.mem_read(palette, 1024) == expected.ljust(1024, b'\0'), 'Palette overlay')

    # Translating the entire corridor across the signed boundary leaves
    # the 32-bit coordinate differences and traversed sectors unchanged.
    for shift in (0x7fffffff, 0x7ffffff9, 0xfffffffe, 0x80000000):
        set_map(6, shift=shift)
        result = call('cansee', 1+shift, 1, 0, 0, 11+shift, 1, 0, 5)
        require(result == 1 and writes == [(2*i, 2, i) for i in range(6)], 'Wrapped coordinates')

    cells = [scratch + i*4 for i in range(6)]
    for n in (2, 3, 6, 31):
        set_map(n, 512)
        cpu.mem_write(names['_sintable'] + 2*512, struct.pack('<h', 16384))
        cpu.mem_write(names['_sector'] + (n-1)*40 + 34, b'\1\0')
        coords = (512, 512, 0, 0)
        cpu.mem_write(scratch, bytes(24))
        r = call('neartag', *coords, 0, *cells[:4], n*1024, 1)
        # lintersect truncates its 24-bit fraction before rescaling.
        reach = n * 1024
        fraction = ((reach - 1536) << 24) // reach
        expected = (n - 1, -1, -1, (reach * fraction) >> 24)
        got = struct.unpack('<h2xh2xh2xi', cpu.mem_read(scratch, 16))
        require(not r and got == expected and len(writes) == n, 'Tagged portal')

        cpu.mem_write(scratch, bytes(24))
        r = call('hitscan', *coords, 1024, 0, 0, *cells, 0x10001)
        expected = (n - 1, 4*n - 3, -1, reach, 512, 0)
        got = struct.unpack('<h2xh2xh2xiii', cpu.mem_read(scratch, 24))
        require(not r and got == expected and len(writes) == n, 'End wall')

        cpu.mem_write(scratch, bytes(24))
        call('getzrange', *coords, *cells[:4], 32, 0x10001)
        got = struct.unpack('<4i', cpu.mem_read(scratch, 16))
        require(got == (-4096, 16384, 4096, 16384) and len(writes) == 2, 'Flat Z range')

        cpu.mem_write(scratch, struct.pack('<4i', *coords))
        r = call('pushmove', *cells[:4], 32, 64, 64, 0x10001)
        got = struct.unpack('<4i', cpu.mem_read(scratch, 16))
        require(not r and got == coords and len(writes) == 1, 'Clear push')

        r = call('clipmove', *cells[:4], 600<<14, 0, 32, 64, 64, 0x10001)
        got = struct.unpack('<4i', cpu.mem_read(scratch, 16))
        require(not r and got == (1112, 512, 0, 1) and len(writes) == n, 'Crossing portal')
    print(target, 'verified 31 calls across six engine geometry functions')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('object', type=Path)
    parser.add_argument('--dependencies', type=Path)
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies.resolve()))
    import unicorn
    require(unicorn.__version__ == '2.1.4', 'Use Unicorn 2.1.4')
    digest = sha256(args.object.read_bytes()).hexdigest()
    compare(args.object)
    obj = load_module(args.object, digest, include_locals=True)
    manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    for target, version in versions.items():
        geometry_cases(obj, target, manifest, version)


if __name__ == '__main__':
    main()
