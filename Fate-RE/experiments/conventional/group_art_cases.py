"""Run the archive, cache, ART and sprite queue together, without DOS or a display."""
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX,
    UC_X86_REG_EIP, UC_X86_REG_ESP,
)

from group_engine_cases import SAVED, STACK, STOP
from verify import require


ARGS = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
CACHE, FILE = 0x400000, 0x3d0000
TILES = {47: (3, 5, 0x81), 48: (4, 6, 0), 49: (2, 3, 0)}


def pixels(tile):
    x, y, _ = TILES[tile]
    return bytes(range(tile, tile + x * y))


def archive(first, last):
    ids = range(first, last + 1)
    data = pack('<4i', 1, len(TILES), first, last)
    for i, fmt in enumerate(('<h', '<h', '<I')):
        data += b''.join(pack(fmt, TILES[tile][i]) for tile in ids)
    return data + b''.join(pixels(tile) for tile in ids)


def exercise_art(code, symbols, providers, column):
    """Trap only the outer file, heap, timer and drawing calls. Run all the intervening code."""
    def entry(name):
        return symbols[name + '_'][column]

    def address(name, obj):
        kind, offset = providers[name]
        require(kind == obj, f'Wrong ART operand class for {name}')
        return offset + (0x10000 if obj == 1 else 0)

    def data(name):
        return address('_' + name, 2)

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x510000)

    def install(start, end):
        require(0x10000 <= start < end <= 0x10000 + len(code), 'ART code range outside image')
        cpu.mem_write(start, code[start - 0x10000:end - 0x10000])

    install(entry('initcache'), entry('animateoffs') + 139)
    install(entry('rotatesprite'), entry('dorotatesprite'))
    copy_string = address('strcpy_', 1)
    install(copy_string, copy_string + 31)

    def put(name, fmt, *args):
        cpu.mem_write(data(name), pack('<' + fmt, *args))

    def get(name, size=4, index=0):
        return int.from_bytes(cpu.mem_read(data(name) + size * index, size), 'little')

    def word(addr):
        return int.from_bytes(cpu.mem_read(addr, 4), 'little')

    def invoke(name, *args):
        for i, reg in enumerate(SAVED):
            cpu.reg_write(reg, 0xabc000 + i)
        for reg, arg in zip(ARGS, args):
            cpu.reg_write(reg, arg & 0xffffffff)
        cpu.reg_write(UC_X86_REG_ESP, STACK)
        stack = pack('<I', STOP) + b''.join(pack('<i', n) for n in args[4:])
        cpu.mem_write(STACK, stack + b'\x5a' * 16)
        cpu.emu_start(entry(name), STOP, count=2000000)
        require(cpu.reg_read(UC_X86_REG_EIP) == STOP and cpu.reg_read(UC_X86_REG_ESP) == STACK + len(stack)
                and cpu.mem_read(STACK + len(stack), 16) == b'\x5a' * 16
                and all(cpu.reg_read(r) == 0xabc000 + i for i, r in enumerate(SAVED)),
                f'Wrong return from {name}')
        return cpu.reg_read(UC_X86_REG_EAX)

    resources = {b'TILES000.ART': archive(47, 48), b'TILES001.ART': archive(49, 49)}
    opens, reads, seeks = [], [], []
    sizes, draws, ticks = [], [], []
    active = None
    position = 0

    def service(emu, target, size, name):
        nonlocal active, position
        sp = emu.reg_read(UC_X86_REG_ESP)
        a, d, b, c = (emu.reg_read(reg) for reg in ARGS)
        result, pop = 0, 4
        if name == '_open':
            path = bytes(emu.mem_read(word(sp + 4), 13))
            require(active is None and word(sp + 8) == 0x200 and path[-1] == 0, 'Unexpected ART open')
            opens.append(path[:-1])
            active, position = resources.get(opens[-1]), 0
            result = 7 if active is not None else 0xffffffff
        elif name in ('close_', 'lseek_', 'read_'):
            require(active is not None and a == 7, f'Wrong ART file handle for {name}')
            if name == 'close_':
                active = None
            elif name == 'lseek_':
                require(b == 1, 'Expected relative ART seek')
                position = (position + d) & 0xffffffff
                require(position <= len(active), 'ART seek outside file')
                seeks.append(position)
                result = position
            else:
                require(position + b <= len(active), 'ART read outside file')
                reads.append((position, b))
                emu.mem_write(d, active[position:position + b])
                position += b
                result = b
        elif name == 'malloc_':
            sizes.append(a)
            # Make the first request fail to exercise the 64 KiB retry.
            result = 0 if len(sizes) == 1 else CACHE
        elif name == 'faketimerhandler_':
            ticks.append(len(reads))
        else:
            require(name == 'dorotatesprite_', 'Unexpected engine service')
            draws.append((a, d, b, c, *unpack('<8i', emu.mem_read(sp + 4, 32))))
            pop += 32
        emu.reg_write(UC_X86_REG_EAX, result)
        emu.reg_write(UC_X86_REG_ESP, sp + pop)
        emu.reg_write(UC_X86_REG_EIP, word(sp))

    for name in ('_open', 'read_', 'lseek_', 'close_', 'malloc_', 'faketimerhandler_', 'dorotatesprite_'):
        ptr = entry('dorotatesprite') if name == 'dorotatesprite_' else address(name, 1)
        cpu.hook_add(UC_HOOK_CODE, service, name, begin=ptr, end=ptr)

    put('filehandle', '64i', *([-1] * 64))
    put('groupfil', 'i', -1)
    put('pow2long', '32I', *(1 << i for i in range(32)))
    cpu.mem_write(FILE, b'TILES000.ART\0')
    cpu.mem_write(data('gotpic'), b'\xff' * 512)
    require(invoke('load_art_files', FILE) == 0 and opens == [*resources, b'TILES002.ART']
            and sizes == [1048576, 983040] and get('cachestart') == CACHE and get('cachesize') == sizes[-1]
            and get('art_file_count') == 2 and get('art_size') == 45 and get('cacnum') == 1
            and cpu.mem_read(data('gotpic'), 512) == bytes(512), 'Wrong ART scan or cache setup')
    for tile, (sx, sy, anim) in TILES.items():
        require((get('tilesizx', 2, tile), get('tilesizy', 2, tile), get('picanm', 4, tile)) == (sx, sy, anim),
                'Wrong ART tile metadata')
    for tile in (-1, 4096, 46, 47, 48, 47, 49):
        invoke('loadtile', tile)
        if tile in TILES:
            offset = get('waloff', 4, tile)
            require(CACHE <= offset < CACHE + 45 and cpu.mem_read(offset, len(pixels(tile))) == pixels(tile)
                    and get('walock', 1, tile) == 199, 'Incorrect cached tile contents')
    require(len(reads) == 18 and reads[-4:] == [(32, 15), (47, 24), (32, 15), (24, 6)]
            and opens[3:] == list(resources) and seeks == [32, 32, 24] and len(ticks) == 9
            and get('art_file_position') == 30 and get('cacnum') == 4, 'Changed ART read or seek order')
    require(invoke('allocatepermanenttile', -1, 3, 5) == 0 and
            invoke('allocatepermanenttile', 50, 8, 4) == CACHE + 45 and get('walock', 1, 50) == 255
            and get('picsiz', 1, 50) == 0x23 and get('cacnum') == 5, 'Wrong permanent tile allocation')

    put('totalclocklock', 'I', 1)
    put('numpages', 'I', 2)
    put('beforedrawrooms', 'I', 1)
    put('permhead', 'I', 511)
    put('permtail', 'I', 511)
    clip = (2, 3, 55, 74)
    args = (500, 294, 65536, 311, 47, -11, 123, 192, *clip)
    invoke('rotatesprite', *args)
    expected = (*args[:4], 48, *args[5:])
    slot = pack('<iiihhbBBBiiii', *expected[:8], 130, *clip)
    require(draws == [expected] and get('permhead') == 0 and get('permtail') == 511 and
            cpu.mem_read(data('permfifo') + 511 * 36, 36) == slot, 'Wrong animated sprite or queue wrap')
    return dict(archives=len(resources), reads=len(reads), seeks=len(seeks), ticks=len(ticks), draws=len(draws))
