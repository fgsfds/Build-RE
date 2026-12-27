"""Check the rebuilt printf driver with a recording writer."""
import argparse
from functools import partial
from pathlib import Path
from struct import pack, unpack
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EIP,
    UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP, UC_X86_REG_DS,
    UC_X86_REG_ES, UC_X86_REG_SS, UC_X86_REG_GDTR,
)
from check_start_hook import DS, image
from verify_c_leaf import CODE_OFFSETS, DATA_OFFSETS, FUNCTION_ADDRESSES, LEAVES, RADIX_ALPHABET

PATTERN, PAYLOAD, CURSOR, ARGS, COUNT = 0x390000,0x390100,0x390200,0x390300,0x390400
STACK, STOP, CALLBACK = 0x3ff000,0x3fff00,0x3fff10
COPY, FLOAT_SLOT, FLOAT_CALLBACK = 0x380000, 0x38f000, 0x3fff20
FAR_BASE = 0x20000
ORIGINAL = FUNCTION_ADDRESSES['__prtf_']


def mirror_alphabets(cpu, memory):
    # CS starts at 0x10000 in DOS. Mirror both local CODE tables for flat CS.
    for symbol in ('utoa_', 'ultoa_'):
        end = FUNCTION_ADDRESSES[symbol]
        start = end - len(RADIX_ALPHABET)
        cpu.mem_write(start - 0x10000, memory[start:end])


def format_cpu(memory):
    cpu = Uc(UC_ARCH_X86,UC_MODE_32)
    cpu.mem_map(0,len(memory))
    cpu.mem_write(0,memory)
    # A distinct base for selector 0x18 catches DS/ES mixups on far arguments.
    data = 0x00cf92000000ffff
    cpu.mem_write(0x1000, pack('<4Q', 0, 0x00cf9a000000ffff, data, data | (FAR_BASE << 16)))
    cpu.reg_write(UC_X86_REG_GDTR, (0, 0x1000, 31, 0))
    for reg in (UC_X86_REG_DS,UC_X86_REG_ES,UC_X86_REG_SS):
        cpu.reg_write(reg,0x10)
    return cpu


def check(memory, entry, slot, pattern, expected, *, converted=None, args=b'', stores=(), payload=b'',
          floating=False):
    cpu = format_cpu(memory)
    for offset,data in ((PATTERN,pattern+b'\0'),(CURSOR,pack('<I',ARGS)),(ARGS,args),
                        (COUNT,b'\xa5'*32),(STACK,pack('<I',STOP)),(CALLBACK,b'\xc3'),(PAYLOAD,payload)):
        if data:
            cpu.mem_write(offset,data)
    output = bytearray()
    convert = entry + FUNCTION_ADDRESSES['formstring_'] - ORIGINAL
    if floating:
        cpu.mem_write(slot, pack('<I', FLOAT_CALLBACK))
        cpu.mem_write(FLOAT_CALLBACK, b'\xc3')
    if converted is not None:
        cpu.mem_write(convert, b'\xc3')
    else:
        mirror_alphabets(cpu, memory)
    conversions = iter(converted or ())

    def dword(address):
        return unpack('<I',cpu.mem_read(address,4))[0]

    def visit(cpu,address,size,context):
        if address == CALLBACK:
            state = cpu.reg_read(UC_X86_REG_EAX)
            output.append(cpu.reg_read(UC_X86_REG_EDX))
            cpu.mem_write(state+16,pack('<I',dword(state+16)+1))
        if address == FLOAT_CALLBACK:
            # Model the optional formatter consuming one double and returning DX:EAX.
            cursor = cpu.reg_read(UC_X86_REG_EDX)
            state = cpu.reg_read(UC_X86_REG_EBX)
            assert cursor == CURSOR and dword(cursor) == ARGS
            assert cpu.mem_read(state + 21, 1) == b'f'
            assert cpu.mem_read(ARGS, 8) == pack('<d', 1.25)
            cpu.mem_write(cursor, pack('<I', ARGS + 8))
            cpu.mem_write(cpu.reg_read(UC_X86_REG_EAX), b'1.25\0')
            cpu.reg_write(UC_X86_REG_EDX, 0x10)
        if address == convert and converted is not None:
            state = cpu.reg_read(UC_X86_REG_EBX)
            kind = cpu.mem_read(state+21,1)
            want,text,prefix,zeros = next(conversions)
            assert kind==want
            length = len(text)//2 if want==b's' and cpu.mem_read(state+20,1)[0]&0x20 else len(text)
            spaced = max(0,dword(state+4)-length-len(prefix)-zeros)
            cpu.mem_write(state+4,pack('<III',spaced,length,zeros))
            cpu.mem_write(state+23,prefix+b'\0')
            cpu.mem_write(PAYLOAD,text+b'\0')
            cpu.reg_write(UC_X86_REG_EAX,PAYLOAD)
            cpu.reg_write(UC_X86_REG_EDX,0x10)

    cpu.hook_add(UC_HOOK_CODE,visit)
    for reg,val in ((UC_X86_REG_EAX,0x39a000),(UC_X86_REG_EDX,PATTERN),(UC_X86_REG_EBX,CURSOR),
                    (UC_X86_REG_ECX,CALLBACK),(UC_X86_REG_ESP,STACK)):
        cpu.reg_write(reg,val)
    preserved = (UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EBP)
    for reg in preserved:
        cpu.reg_write(reg,0x12300000+reg)
    cpu.emu_start(entry,STOP,count=20000)
    assert cpu.reg_read(UC_X86_REG_EIP)==STOP and cpu.reg_read(UC_X86_REG_ESP)==STACK+4
    assert cpu.reg_read(UC_X86_REG_ES)==0x10 and all(cpu.reg_read(r)==0x12300000+r for r in preserved)
    assert bytes(output)==expected and cpu.reg_read(UC_X86_REG_EAX)==len(expected),(pattern,output)
    assert next(conversions,None) is None
    assert dword(CURSOR)==ARGS+len(args)
    for offset,value in stores:
        assert cpu.mem_read(COUNT+offset,len(value))==value


def check_string(memory, name):
    """Exercise both argument conventions and the corresponding private memory writer."""
    cpu = format_cpu(memory)
    mirror_alphabets(cpu, memory)
    writer = name + 'putc_'
    offset = CODE_OFFSETS[writer]
    start = offset + 0x10000
    cpu.mem_write(offset, memory[start:start + LEAVES[writer][1]])
    cpu.mem_write(PATTERN, b'%s:%d/%x\0')
    cpu.mem_write(PAYLOAD, b'DOS\0')
    args = pack('<IiI', PAYLOAD, -42, 0xabc)
    expected = b'DOS:-42/abc'
    guard = b'\xa5' * 4
    output = guard + expected + b'\0' + guard
    cpu.mem_write(COUNT - len(guard), b'\xa5' * len(output))
    cpu.reg_write(UC_X86_REG_ESP, STACK)
    if name == 'sprintf_':
        cpu.mem_write(STACK, pack('<III', STOP, COUNT, PATTERN) + args)
    else:
        cpu.mem_write(STACK, pack('<I', STOP))
        cpu.mem_write(CURSOR, pack('<I', ARGS))
        cpu.mem_write(ARGS, args)
        cpu.reg_write(UC_X86_REG_EAX, COUNT)
        cpu.reg_write(UC_X86_REG_EDX, PATTERN)
        cpu.reg_write(UC_X86_REG_EBX, CURSOR)
    cpu.emu_start(FUNCTION_ADDRESSES[name], STOP, count=20000)
    assert cpu.reg_read(UC_X86_REG_EIP) == STOP and cpu.reg_read(UC_X86_REG_ESP) == STACK + 4
    assert cpu.reg_read(UC_X86_REG_EAX) == len(expected)
    assert cpu.mem_read(COUNT - len(guard), len(output)) == output
    if name == 'vsprintf_':
        assert cpu.mem_read(CURSOR, 4) == pack('<I', ARGS + len(args))


def check_stream(memory, flags, *, allocate=False, error=None):
    """Run the real formatter, driver and private callback. Record just the stream I/O."""
    stream = 0x39a000
    cpu = format_cpu(memory)
    cpu.mem_write(stream + 8, pack('<II', 0 if allocate else PAYLOAD, flags))
    cpu.mem_write(PATTERN, b'ab\0')
    cpu.mem_write(CURSOR, pack('<I', ARGS))
    cpu.mem_write(STACK, pack('<I', STOP))
    calls = {FUNCTION_ADDRESSES[s]: s for s in ('__ioalloc_', 'fputc_', '__flush_')}
    for address in calls:
        cpu.mem_write(address, b'\xc3')

    expected = flags & ~0x30
    temporary = bool(flags & 0x400)
    events = []

    def visit(cpu, address, size, context):
        name = calls.get(address)
        if not name:
            return
        arg = cpu.reg_read(UC_X86_REG_EAX)
        state, = unpack('<I', cpu.mem_read(stream + 12, 4))
        if name == 'fputc_':
            assert cpu.reg_read(UC_X86_REG_EDX) == stream
            events.append((arg, state))
        else:
            assert arg == stream
            events.append((name, state))
            if name == '__ioalloc_':
                cpu.mem_write(stream + 8, pack('<I', PAYLOAD))
        if name == error:
            cpu.mem_write(stream + 12, pack('<I', state | 0x20))

    cpu.hook_add(UC_HOOK_CODE, visit)
    for reg, value in ((UC_X86_REG_EAX, stream), (UC_X86_REG_EDX, PATTERN),
                       (UC_X86_REG_EBX, CURSOR), (UC_X86_REG_ESP, STACK)):
        cpu.reg_write(reg, value)
    cpu.emu_start(FUNCTION_ADDRESSES['__fprtf_'], STOP, count=20000)
    assert cpu.reg_read(UC_X86_REG_EIP) == STOP and cpu.reg_read(UC_X86_REG_ESP) == STACK + 4
    active = (expected & ~0x400) | 0x100 if temporary else expected
    write_error = 0x20 if error == 'fputc_' else 0
    trace = [('__ioalloc_', expected)] if allocate else []
    trace.extend([(ord('a'), active), (ord('b'), active | write_error)])
    if temporary:
        trace.append(('__flush_', expected | write_error))
    assert events == trace, events
    assert cpu.reg_read(UC_X86_REG_EAX) == (0xffffffff if error else 2)
    assert cpu.mem_read(stream + 12, 4) == pack('<I', flags | (0x20 if error else 0))


def check_cases(memory, entry, slot):
    run = partial(check, memory, entry, slot)
    run(b'',b'')
    run(b'Fate DOS',b'Fate DOS')
    run(b'hi%',b'hi')
    run(b'%%!',b'%!',converted=((b'%',b'%',b'',0),))
    run(b'%6d',b'    42',converted=((b'd',b'42',b'',0),))
    run(b'%+08d',b'+0000042',converted=((b'd',b'42',b'+',0),))
    run(b'%#8.4x',b'  0x002a',converted=((b'x',b'2a',b'0x',2),))
    run(b'%-7s',b'hi     ',converted=((b's',b'hi',b'',0),))
    run(b'%ws',b'ab',converted=((b's',b'a\0b\0',b'',0),))
    run(b'abc%hn|%Fn|%ln|%Nn!',b'abc|||!',
          args=pack('<IIIII',COUNT,COUNT+4,0x10,COUNT+8,COUNT+12),
          stores=((0,pack('<H',3)+b'\xa5\xa5'),(4,pack('<III',4,5,6))))
    run(b'%08d', b'-0000042', args=pack('<i', -42))
    run(b'%12.10d', b'  0000000042', args=pack('<i', 42))
    run(b'%*.*d', b'0042    ', args=pack('<iii', -8, 4, 42))
    run(b'%*.*d', b'    42', args=pack('<iii', 6, -1, 42))
    run(b'%#.5X', b'0X00ABC', args=pack('<I', 0xabc))
    run(b'%o/%u', b'77/63', args=pack('<II', 63, 63))
    run(b'%hd/%hu', b'-123/65413', args=pack('<II', 0xdeadff85, 0xdeadff85))
    run(b'[%.0u]', b'[]', args=pack('<I', 0))
    run(b'%8.3s', b'     Fat', args=pack('<I', PAYLOAD), payload=b'Fate\0')
    run(b'%Fs', b'Fate', args=pack('<II', PAYLOAD, 0x10), payload=b'Fate\0')
    run(b'%s|%Ns|%Fs|%Ns', b'|||ok', args=pack('<5I', 0, 0, 0, 0, PAYLOAD), payload=b'ok\0')
    run(b'%S', b'abc', args=pack('<I', PAYLOAD), payload=b'\3abc!')
    run(b'%wS', b'abc', args=pack('<I', PAYLOAD), payload=b'\3\0a\0b\0c\0!\0')
    run(b'%ws', b'abc', args=pack('<I', PAYLOAD), payload=b'a\0b\0c\0\0\0')
    run(b'%ld/%lu', b'-2147483647/4294967295', args=pack('<iI', -2147483647, 0xffffffff))
    run(b'%Fs%Fn', b'far', args=pack('<4I', PAYLOAD-FAR_BASE, 0x18, COUNT-FAR_BASE, 0x18),
        payload=b'far\0', stores=((0, pack('<I', 3)),))
    run(b'%FP', b'0010:000ABCDE', args=pack('<II', 0xabcde, 0x10))
    run(b'%hf', b'1.5000', args=pack('<I', 0x18000))
    run(b'%.2hf', b'2.00', args=pack('<I', 0x1ffff))
    run(b'%.3hf', b'-1.500', args=pack('<i', -0x18000))
    run(b'%c%?', b'Z?', args=pack('<I', ord('Z')))
    run(b'%.2f', b'1.25', args=pack('<d', 1.25), floating=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("object", type=Path, nargs="?")
    args = parser.parse_args()
    memory = image(args.executable.read_bytes())
    slot = DS + DATA_OFFSETS['_float_formatter']
    check_cases(memory, ORIGINAL, slot)
    if args.object:
        from verify_c_leaf import bind_printf_member
        code = bind_printf_member(args.object.read_bytes(), COPY, FLOAT_SLOT)
        relocated = bytearray(memory)
        # Old internal calls and stale callback references must not work in the copy.
        relocated[ORIGINAL:ORIGINAL + len(code)] = b'\xcc' * len(code)
        relocated[slot:slot + 4] = bytes(4)
        relocated[COPY:COPY + len(code)] = code
        check_cases(bytes(relocated), COPY, FLOAT_SLOT)
    check_string(memory, 'sprintf_')
    check_string(memory, 'vsprintf_')
    check_stream(memory, 0x132)
    check_stream(memory, 0x412, allocate=True)
    check_stream(memory, 0x102, error='fputc_')
    check_stream(memory, 0x412, error='__flush_')
    scope = 'original and relocated' if args.object else 'original'
    print(f'PASS: 32 printf scenarios ({scope}), 2 original string and 4 original stream scenarios')
