"""Replay Build cache scoring and block replacement with the linked allocator."""
import argparse
from pathlib import Path
from struct import pack, unpack

from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn import x86_const as r

from check_start_hook import DS, image
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, bind_leaf_details

CACHE, HANDLES, LOCKS = 0x300000, 0x350000, 0x360000
REBASED, STACK, STOP = 0x380000, 0x3ff000, 0x3fff00
ENTRY = FUNCTION_ADDRESSES['allocache_']


def cases():
    # Sweep all eligible lock values across the KiB rounding boundary.
    for lock in range(1, 200):
        yield 512, [(1023, lock), (1024, 100), (1025, 199)]
    # Free blocks, equal scores, ineligible locks, and multi-block requests.
    yield 1024, [(1024, 1), (1024, 1)]
    yield 1024, [(1024, 199), (1024, 0)]
    yield 1024, [(1024, 200), (1024, 255), (1024, 199)]
    yield 1536, [(1024, 1), (1024, 1), (1024, 0), (2048, 200)]
    yield 2048, [(1024, 1), (1024, 255), (1024, 0), (1024, 6)]
    yield 3072, [(1024, 0), (1024, 1), (2048, 199)]


def expected(request, blocks):
    """Choose the first cheapest covering interval. Zero-lock space costs nothing."""
    choices, divisions = [], []
    for start in range(len(blocks)):
        if sum(size for size, _ in blocks[start:]) < request:
            break
        extent = score = 0
        for end in range(start, len(blocks)):
            size, lock = blocks[end]
            if lock >= 200:
                break
            if lock:
                dividend, divisor = 16 * (size // 1024 + 64), 200 - lock
                divisions.append((dividend, divisor))
                score += dividend // divisor
            extent += size
            if extent >= request:
                choices.append((score, start, end + 1, extent - request))
                break
    _, start, stop, extra = min(choices)
    tail = blocks[stop:]
    if extra:
        if tail and not tail[0][1]:
            extra += tail[0][0]
            tail = tail[1:]
        tail = [(extra, 0)] + tail
    return divisions, start, stop, blocks[:start] + [(request, 201)] + tail


def exercise(memory, entry, code):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, len(memory))
    cpu.mem_write(0, memory)
    cpu.mem_write(entry, bytes(code))
    decoder = Cs(CS_ARCH_X86, CS_MODE_32)
    divide, = (ins.address for ins in decoder.disasm(code, entry) if ins.mnemonic == 'idiv')
    observed = []

    def record(machine, *_):
        dividend = machine.reg_read(r.UC_X86_REG_EDX) << 32 | machine.reg_read(r.UC_X86_REG_EAX)
        observed.append((dividend, machine.reg_read(r.UC_X86_REG_EBX)))

    cpu.hook_add(UC_HOOK_CODE, record, begin=divide, end=divide)

    def put(address, number):
        cpu.mem_write(address, pack('<I', number))

    def get(address):
        return unpack('<I', cpu.mem_read(address, 4))[0]

    addr = {name: DS + offset for name, offset in DATA_OFFSETS.items()}
    for request, blocks in cases():
        divisions, first, stop, result = expected(request, blocks)
        put(addr['_cachestart'], CACHE)
        put(addr['_cachesize'], sum(size for size, _ in blocks))
        put(addr['_cacnum'], len(blocks))
        put(addr['_cachecount'], 17)
        cpu.mem_write(LOCKS, bytes([201] + [lock for _, lock in blocks]))
        put(HANDLES, 0)
        old = []
        for i, (size, lock) in enumerate(blocks):
            old.append(CACHE + sum(n for n, _ in blocks[:i]))
            handle = HANDLES + 4 * (i + 1)
            put(handle, old[i])
            put(addr['_handptr'] + 4 * i, handle)
            put(addr['_cacleng'] + 4 * i, size)
            put(addr['_lockptr'] + 4 * i, LOCKS + i + 1)
        observed.clear()
        put(STACK, STOP)
        cpu.reg_write(r.UC_X86_REG_ESP, STACK)
        cpu.reg_write(r.UC_X86_REG_EAX, HANDLES)
        cpu.reg_write(r.UC_X86_REG_EDX, request)
        cpu.reg_write(r.UC_X86_REG_EBX, LOCKS)
        cpu.emu_start(entry, STOP, count=5000)
        assert cpu.reg_read(r.UC_X86_REG_EIP) == STOP
        assert cpu.reg_read(r.UC_X86_REG_ESP) == STACK + 4
        assert observed == divisions, (blocks, observed, divisions)
        assert get(HANDLES) == old[first] and get(addr['_cachecount']) == 18
        assert get(addr['_handptr'] + 4 * first) == HANDLES
        assert get(addr['_lockptr'] + 4 * first) == LOCKS
        for i, (_, lock) in enumerate(blocks):
            removed = first <= i < stop and lock != 0
            assert get(HANDLES + 4 * (i + 1)) == (0 if removed else old[i])
        assert get(addr['_cacnum']) == len(result)
        for i, (size, lock) in enumerate(result):
            assert get(addr['_cacleng'] + 4 * i) == size
            assert cpu.mem_read(get(addr['_lockptr'] + 4 * i), 1)[0] == lock


def check(exe, obj):
    memory = image(exe)
    _, size = LEAVES['allocache_']
    values = {name: DS + offset for name, offset in DATA_OFFSETS.items()}
    original = memory[ENTRY:ENTRY + size]
    for address in (ENTRY, REBASED):
        code, refs = bind_leaf_details(obj, 'allocache_', values, address=address,
                                       functions=FUNCTION_ADDRESSES)
        assert len(code) == size and len(refs) == 47
        if address == ENTRY:
            assert code == original
        exercise(memory, address, code)
    print(f'PASS: {size} cache allocator bytes, {len(list(cases()))} cases at both addresses')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must remain enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    check(args.exe.read_bytes(), args.object.read_bytes())
