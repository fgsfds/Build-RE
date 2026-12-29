"""Optional CPU checks for the original AudioLib mixer and reverb loops.

Use synthetic sample buffers, volume tables and sentinels. Nothing is played.
"""
import argparse
from itertools import product
import json
from pathlib import Path
import random
import struct
import sys
from tempfile import TemporaryDirectory

import build_audio
from build_epb import bundled_nasm
from link_omf import INPUTS, omf_key
from omf_sections import read_object


def require(ok, label):
    if not ok:
        raise ValueError(label)


def signed(value, bits):
    sign = 1 << (bits - 1)
    return (value & (sign - 1)) - (value & sign)


def contribution(volume, sample, src, dst):
    """The signed 16-bit input uses the high and low bytes separately."""
    index = sample if src == 1 else (sample >> 8) ^ 128
    if dst == 1:
        return signed(volume[index], 8)
    result = volume[index]
    if src == 2:
        result += 128 + (volume[sample & 255] >> 8)
    return result


def exercise(modules, manifest, version, target):
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX,
                                   UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP)

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    objects = version['objects']
    names, replacements = {}, {}
    keys, _ = build_audio.bind(modules, manifest, target, objects, replacements)
    for size, base, *_ in objects:
        cpu.mem_map(base, (size + 4095) & ~4095)
    for row in manifest['targets'][target]:
        key = omf_key(row)
        if keys.get(key) not in build_audio.MIXERS:
            continue
        member = keys[key]
        base = row['address']
        code, records = replacements[key]
        # Apply the validated loader records only to the emulated address space.
        image = bytearray(code)
        for site, kind, _, owner, offset in records:
            require(kind == 7, 'Unexpected mixer relocation')
            struct.pack_into('<I', image, site, objects[owner-1][1] + offset)
        cpu.mem_write(base, bytes(image))
        for _, offset, name in read_object(modules[member][0])[1]:
            names[name] = base + offset
        for name, (owner, offset) in row['bindings'].items():
            if name.startswith('@segment:'):
                continue
            address = objects[owner-1][1] + offset
            require(names.setdefault(name, address) == address, name)

    cpu.mem_map(0x500000, 0x80000)
    dest, source, left, right, clip = 0x503000, 0x510000, 0x520100, 0x521100, 0x530000
    stack, done = 0x560000, 0x570000
    cpu.mem_write(stack, struct.pack('<I', done))
    regs = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
    rng = random.Random(3841)
    samples = rng.randbytes(4096)
    cpu.mem_write(source, samples)
    cpu.mem_write(clip, bytes(min(255, max(0, i - 128)) for i in range(520)))
    calls = 0

    def put(name, value):
        cpu.mem_write(names['_MV_' + name], struct.pack('<I', value))

    def get(name):
        return struct.unpack('<I', cpu.mem_read(names['_MV_' + name], 4))[0]

    def call(name, *args):
        nonlocal calls
        for reg, value in zip(regs, args, strict=True):
            cpu.reg_write(reg, value)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.emu_start(names[name + '_'], done, count=30000)
        require(cpu.reg_read(UC_X86_REG_EIP) == done and
                cpu.reg_read(UC_X86_REG_ESP) == stack + 4, name + ' return')
        if 'Mix' in name:
            require(tuple(map(cpu.reg_read, regs)) == args, name + ' register preservation')
        calls += 1

    def volume(address):
        values = [rng.randrange(-32768, 32768) for _ in range(256)]
        cpu.mem_write(address, struct.pack('<256h', *values))
        return values

    put('HarshClipTable', clip)
    put('LeftVolume', left)
    put('RightVolume', right)
    for src, dst, channels in product((1, 2), repeat=3):
        pairs = channels == 1 and (src == 1 or dst == 1)
        ahead = 2 if pairs else int(channels == 1)
        stride = channels * dst
        mode = 'Mono' if channels == 1 else 'Stereo'
        name = f'MV_Mix{8 * dst}Bit{mode}' + ('16' if src == 2 else '')
        put('SampleSize', stride)
        put('RightChannelOffset', dst)
        for count, step in product((0, 1, 2, 3, 4, 7, 15, 16, 31, 33, 64),
                                   (0, 1, 0x7123, 0x10000, 0x17899, 0x24000)):
            previous = rng.randbytes(290)
            cpu.mem_write(dest - 8, previous)
            tables = volume(left), volume(right)
            start = rng.randrange(0x40000)
            put('MixDestination', dest)
            put('MixPosition', 0x53535353)
            frames = count & ~1 if pairs else count
            expected = bytearray(previous)
            for frame in range(frames):
                pos = ((start + frame * step) >> 16) * src
                sample = int.from_bytes(samples[pos:pos + src], 'little')
                for channel in range(channels):
                    offset = 8 + frame * stride + channel * dst
                    gain = contribution(tables[channel], sample, src, dst)
                    if dst == 1:
                        expected[offset] = min(255, max(0, previous[offset] + gain))
                    else:
                        # Both 16-to-16 stereo additions start with the old right sample.
                        prior = offset + 2 if src == channels == 2 and channel == 0 else offset
                        value, = struct.unpack_from('<h', previous, prior)
                        value = min(32767, max(-32768, value + gain))
                        struct.pack_into('<h', expected, offset, value)
            call(name, start, step, source, count)
            label = f'{name} count={count}, step={step}'
            require(cpu.mem_read(dest - 8, len(expected)) == expected, label + ' output')
            require(get('MixDestination') == dest + stride * frames, label + ' destination')
            position = start + (frames + ahead) * step if frames else 0x53535353
            require(get('MixPosition') == position, label + ' lookahead')

    for width, fast, count, shift in product((1, 2), (False, True), (1, 2, 3, 7, 17, 73, 128),
                                              (0, 1, 2, 3, 5, 7, 9, 15, 16, 31, 32)):
        table = volume(left)
        previous = rng.randbytes(289)
        cpu.mem_write(dest - 8, previous)
        expected = bytearray(previous)
        for index in range(count):
            pos = index * width
            sample = int.from_bytes(samples[pos:pos + width], 'little')
            if fast:
                if width == 1:
                    value = (sample >> (shift & 31)) - (128 >> (shift & 31))
                else:
                    value = signed(sample, 16) >> (shift & 31)
            else:
                value = contribution(table, sample, width, width)
            if width == 1:
                expected[8 + pos] = (value + 128) & 255
            else:
                struct.pack_into('<H', expected, 8 + pos, value & 65535)
        name = f'MV_{width * 8}BitReverb' + ('Fast' if fast else '')
        call(name, source, dest, count if fast else left, shift if fast else count)
        require(cpu.mem_read(dest - 8, len(expected)) == expected, f'{name} {count} {shift}')
    return calls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dependencies', type=Path, help='directory containing Unicorn')
    args = parser.parse_args()
    if args.dependencies:
        sys.path.insert(0, str(args.dependencies.resolve()))
    manifest = json.loads((INPUTS / 'omf/layout.json').read_bytes())
    versions = json.loads((INPUTS / 'versions.json').read_bytes())
    with TemporaryDirectory() as directory:
        modules = build_audio.assemble(bundled_nasm() if sys.platform == 'win32' else 'nasm',
                                       Path(directory))
        for target, version in versions.items():
            print(target, exercise(modules, manifest, version, target), 'mixer and reverb cases passed')


if __name__ == '__main__':
    main()
