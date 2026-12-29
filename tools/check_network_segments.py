"""Exercise the DPMI wrapper and serial vectors with non-interchangeable selectors."""
import argparse
from pathlib import Path
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn import x86_const as reg

from check_runtime_copy_interiors import mutate_code, mutate_external
from check_start_hook import DS, image
from le_fixups import read_le_fixups
from verify_c_leaf import (CODE_OFFSETS, DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES,
                           NETWORK_PACKET_GROUP, bind_leaf_details, parsed_leaf_object,
                           verify_leaf_relocations)

STACK, STOP, LOW = 0x3e0000, 0x3f0000, 0x1c000
RMI = DS + DATA_OFFSETS['_RMI']
ARGS = (reg.UC_X86_REG_EAX, reg.UC_X86_REG_EDX, reg.UC_X86_REG_EBX, reg.UC_X86_REG_ECX)
SAVED = (reg.UC_X86_REG_ESI, reg.UC_X86_REG_EDI, reg.UC_X86_REG_EBP)
DF = 1 << 10


def machine(entry, body, cs, ds):
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    # Two flat code descriptors, two flat data descriptors and a foreign
    # data selector with a 1 MiB base, as in the memcpy register tests.
    code, data = 0x00cf9a000000ffff, 0x00cf92000000ffff
    cpu.mem_write(0x1000, pack('<6Q', 0, code, data, 0x00cf92100000ffff, code, data))
    cpu.reg_write(reg.UC_X86_REG_GDTR, (0, 0x1000, 47, 0))
    cpu.reg_write(reg.UC_X86_REG_CS, cs)
    for segment in (reg.UC_X86_REG_DS, reg.UC_X86_REG_ES, reg.UC_X86_REG_SS):
        cpu.reg_write(segment, ds)
    cpu.mem_write(entry, body)
    cpu.reg_write(reg.UC_X86_REG_ESP, STACK)
    cpu.mem_write(STACK-256, b'\xcc'*256)
    for r in SAVED:
        cpu.reg_write(r, 0x61230000 + r)
    return cpu


def arguments(cpu):
    return tuple(cpu.reg_read(r) for r in ARGS)


def word(cpu, address, fmt='I'):
    return unpack('<'+fmt, cpu.mem_read(address, 2 if fmt == 'H' else 4))[0]


def invoke(cpu, entry, stack, services, handler):
    def record(guest, pc, size, name):
        handler(name, *arguments(guest))

    for name in services:
        address = FUNCTION_ADDRESSES[name]
        cpu.mem_write(address, b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, record, name, address, address)
    frame = pack('<I', STOP) + stack
    cpu.mem_write(STACK, frame + b'\xa5'*16)
    cpu.emu_start(entry, STOP, count=400)
    assert cpu.reg_read(reg.UC_X86_REG_EIP) == STOP
    assert cpu.reg_read(reg.UC_X86_REG_ESP) == STACK + len(frame)
    assert cpu.mem_read(STACK + len(frame), 16) == b'\xa5'*16
    assert all(cpu.reg_read(r) == 0x61230000 + r for r in SAVED)


def simulate(entry, body, cs, ds, number, dirty):
    cpu = machine(entry, body, cs, ds)
    for r, v in zip(ARGS, (0x77110000 | number, 0x11bb5221, 0x33cc4422, 0x55667788)):
        cpu.reg_write(r, v)
    stack = pack('<3I', 0xaabbccdd, LOW + 14, LOW + 0x401)
    cpu.mem_write(DS + DATA_OFFSETS['_rmsegment16'], pack('<I', LOW >> 4))
    cpu.mem_write(DS + DATA_OFFSETS['_rmoffset32'], pack('<I', LOW))
    cpu.mem_write(RMI-4, b'\xcd'*58)
    calls = []

    def service(name, eax, edx, ebx, ecx):
        calls.append(name)
        if name == 'memset_':
            assert edx == 0 and (eax, ebx) == [(RMI, 50), (STACK-24, 12)][len(calls)-1]
            cpu.mem_write(eax, bytes(ebx))
            return
        assert eax == 0x31 and edx == ebx == STACK-52 and ecx == edx+28
        assert (word(cpu, edx, 'H'), word(cpu, edx+4, 'H'), word(cpu, edx+8, 'H')) == (0x300, number, 0)
        assert word(cpu, edx+20) == RMI
        assert cpu.mem_read(ecx, 12) == pack('<H10x', ds)
        assert cpu.mem_read(RMI, 50) == pack('<8I3H12x', 0x401, 14, 0, 0, 0x33cc4422,
                                            0xaabbccdd, 0x55667788, 0x11bb5221, 0, LOW >> 4, LOW >> 4)
        cpu.mem_write(RMI+28, pack('<I', 0x87650000 | number))
        cpu.reg_write(reg.UC_X86_REG_EAX, 0xdeadbeef)
        if dirty:
            cpu.reg_write(reg.UC_X86_REG_ES, 0x18)
            cpu.reg_write(reg.UC_X86_REG_EFLAGS, cpu.reg_read(reg.UC_X86_REG_EFLAGS) | DF)

    invoke(cpu, entry, stack, ('memset_', 'int386x_'), service)
    assert calls == ['memset_', 'memset_', 'int386x_']
    assert cpu.reg_read(reg.UC_X86_REG_EAX) == 0x87650000 | number
    assert not cpu.reg_read(reg.UC_X86_REG_EFLAGS) & DF
    assert cpu.reg_read(reg.UC_X86_REG_ES) == cpu.reg_read(reg.UC_X86_REG_DS) == ds
    assert cpu.mem_read(RMI-4, 4) == cpu.mem_read(RMI+50, 4) == b'\xcd'*4


def install(entry, body, cs, ds, vector):
    cpu = machine(entry, body, cs, ds)
    calls = []
    payload = bytes(i & 0xff for i in range(384))
    cpu.mem_write(DS + DATA_OFFSETS['_comvect'], pack('<I', vector))
    cpu.mem_write(DS + DATA_OFFSETS['_rmbuffer'], payload)
    cpu.mem_write(LOW-1, b'\xa5'*386)

    def service(name, eax, edx, ebx, ecx):
        calls.append(name)
        if name == 'convalloc32_':
            assert eax == 384 + 2*16384
            cpu.reg_write(reg.UC_X86_REG_EAX, LOW)
            return
        if name == 'memcpy_':
            assert (eax, edx, ebx) == (LOW, DS + DATA_OFFSETS['_rmbuffer'], 384)
            cpu.mem_write(eax, bytes(cpu.mem_read(edx, ebx)))
            return
        assert edx == ebx == STACK-56
        if name == 'int386x_':
            assert eax == 0x21 and ecx == edx + 28 and word(cpu, ecx, 'H') == 0
            if len(calls) == 1:
                assert word(cpu, edx) == 0x3500 + vector
                cpu.mem_write(ecx, pack('<H', 0x47))
                cpu.mem_write(edx+4, pack('<I', 0x11223344))
            else:
                assert word(cpu, edx) == 0x2500 + vector
                assert word(cpu, ecx+6, 'H') == cs
                assert word(cpu, edx+12) == CODE_OFFSETS['comhandler_'] + 0x10000
        else:
            assert eax == 0x31 and word(cpu, edx+4) & 255 == vector
            if len(calls) == 2:
                assert word(cpu, edx) == 0x200
                cpu.mem_write(edx+8, pack('<II', 0x6677, 0x8899))
            else:
                assert word(cpu, edx) == 0x201
                assert (word(cpu, edx+8), word(cpu, edx+12)) == (LOW >> 4, 14)

    expected = ['int386x_', 'int386_', 'convalloc32_', 'memcpy_', 'int386x_', 'int386_']
    invoke(cpu, entry, b'', set(expected), service)
    assert calls == expected and cpu.mem_read(LOW-1, 386) == b'\xa5' + payload + b'\xa5'
    for name, size, value in (('_orig_pm_sel', 'H', 0x47), ('_orig_pm_off', 'I', 0x11223344),
                              ('_orig_rm_seg', 'H', 0x6677), ('_orig_rm_off', 'H', 0x8899)):
        assert word(cpu, DS + DATA_OFFSETS[name], size) == value


def check_packet(blob, exe):
    segments, pubs, externals, groups, fields = parsed_leaf_object(blob)
    assert len(segments[1]['data']) == 4727
    assert pubs == tuple((1, offset, symbol) for symbol, offset in NETWORK_PACKET_GROUP)
    assert not groups and len(fields) == 278 and sum(f.relative for f in fields) == 32
    assert all(f.segment == 1 and f.width == 4 and f.location == 9 and not f.displacement
               and f.frame == (5, None) and f.target[0] == 2 for f in fields)
    assert [(f.offset, f.relative) for f in fields if externals[f.target[1]] == 'comhandler_'] == [
        (3507 + 0x105, False)]
    pointers = read_le_fixups(exe)['pointers']
    for symbol, offset in NETWORK_PACKET_GROUP:
        raw, length = LEAVES[symbol]
        entry = raw - 0x25600
        assert entry == 0x42319 + offset
        code_refs = {}
        code, refs = bind_leaf_details(blob, symbol, DATA_OFFSETS, address=entry,
                                       functions=FUNCTION_ADDRESSES, absolute_code=CODE_OFFSETS,
                                       code_bindings=code_refs)
        assert code == exe[raw:raw + length]
        expected = {0x105: CODE_OFFSETS['comhandler_']} if symbol == 'installbicomhandlers_' else {}
        assert code_refs == expected
        verify_leaf_relocations(code, refs, pointers, entry, code_bindings=code_refs)


def check_calls(blob, exe):
    linked = image(exe)
    data = {k: DS + v for k, v in DATA_OFFSETS.items()}
    pointers = {k: 0x10000 + v for k, v in CODE_OFFSETS.items()}
    for symbol in ('simulateint_', 'installbicomhandlers_'):
        raw, length = LEAVES[symbol]
        start = raw - 0x25600
        for entry in (start, start + 0x1a000):
            code, _ = bind_leaf_details(blob, symbol, data, address=entry, functions=FUNCTION_ADDRESSES,
                                        absolute_code=pointers, code_bindings={})
            if entry == start:
                assert code == linked[entry:entry + length]
            for cs, ds in ((8, 16), (32, 40)):
                if symbol == 'simulateint_':
                    simulate(entry, code, cs, ds, 0x7a, True)
                    simulate(entry, code, cs, ds, 0x2f, False)
                else:
                    for vector in (0xc, 0xb):
                        install(entry, code, cs, ds, vector)

    # Make failures observable even if the reference and the candidate
    # happen to agree in one flat selector layout.
    for function, symbol, offset, original, changed, args in (
        (simulate, 'simulateint_', 0xbd, b'\xfc', b'\x90', (0x7a, True)),
        (simulate, 'simulateint_', 0xbe, b'\x66\x8c\xd8', b'\x66\x8c\xc0', (0x7a, True)),
        (simulate, 'simulateint_', 0xc1, b'\x8e\xc0', b'\x90\x90', (0x7a, True)),
        (install, 'installbicomhandlers_', 0x10e, b'\x8c\xca', b'\x8c\xda', (0xc,)),
    ):
        raw, length = LEAVES[symbol]
        start = raw - 0x25600
        code = bytearray(linked[start:start + length])
        assert code[offset:offset + len(original)] == original
        code[offset:offset + len(original)] = changed
        try:
            function(start, bytes(code), 8, 16, *args)
        except AssertionError:
            continue
        raise AssertionError(f'{symbol} accepted damaged segment repair at {offset:#x}')


def check(exe, blob):
    check_packet(blob, exe)
    check_calls(blob, exe)
    for corrupt in (mutate_code(blob, 3299 + 0xc1, 0x90),
                    mutate_external(blob, b'comhandler_', b'comhandleX_')):
        try:
            bind_leaf_details(corrupt, 'netinitconnection_', DATA_OFFSETS,
                              address=0x42319, functions=FUNCTION_ADDRESSES)
        except ValueError as exc:
            if 'Unexpected small-model packet object' not in str(exc):
                raise
            continue
        raise AssertionError('Packet check ignored damage outside the first function')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    check(args.exe.read_bytes(), args.object.read_bytes())
    print('Verified 11 packet functions, 278 fields, two placements and two CS/DS pairs')
