"""Run the two puzzle contexts and both sector configurations against the demo."""
from collections import Counter
from struct import iter_unpack, pack, pack_into, unpack

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX,
                              UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP,
                              UC_X86_REG_EIP)

from check_sectors import BASE, DS, ENTRY, HOST, require
from check_start_hook import image, DS as DEMO_DS
from check_sector_puzzle import cases
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES

SAVED = (UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)
STACK, STOP = 0x3ff000, 0x3fff00
MASK = 0xffffffff
TRAPS = set(HOST) - {'finish_neighbor_height_'}
PUZZLE = ('update_level_sector_puzzle_', 'puzzle_activation_context_')
DOORS = ('activate_sector_', 'activate_sector_frame_')
SIZES = dict(current_board=1, door_sound=31, left_icon=6, level_sector_count=52,
             level_sector_ids=26*32*4, level_sector_x=26*32*8, randomseed=4, game_clock=4,
             player_x=64, player_y=64, last_tile_step=4, puzzle_solved=4, key_sprite_consumed=4,
             trigger_count=2, trigger_sprite=404, transition_marker=2, destination_level=1,
             destination_x=4, destination_y=4, previous_effect_active=4, effect_active=4, effect_x=12,
             animatecnt=4, animateptr=2048, animategoal=2048, animatevel=2048, animateacc=2048,
             numinterpolations=4, startofdynamicinterpolations=4, curipos=4096, oldipos=4096, bakipos=4096,
             sprite=4096*44, sector=1024*40, wall=8192*32)


def seed(case):
    """Build identical arrays in the two address spaces. Provide real neighbors for the doors."""
    data = {name: bytearray(length) for name, length in SIZES.items()}

    def put(key, fmt, *values, off=0):
        pack_into('<' + fmt, data[key], off, *values)

    board = case.get('board', 3)
    put('current_board', 'b', board)
    put('left_icon', 'hhh', *case.get('icons', (1, 1, 1)))
    put('randomseed', 'I', 0xfedcba98)
    put('player_x', 'I', case.get('x', 0) & MASK)
    put('player_y', 'I', case.get('y', 0) & MASK)
    put('game_clock', 'I', case.get('clock', 181) & MASK)
    put('last_tile_step', 'I', case.get('last', 0) & MASK)
    put('puzzle_solved', 'i', case.get('solved', 0))
    put('key_sprite_consumed', 'i', case.get('key', 0))
    put('destination_level', 'B', 255)
    put('previous_effect_active', 'i', case.get('previous', 0))
    for sector, tile in zip((107, 109, 108), case.get('tiles', (0x68e, 0x693, 0x694)), strict=True):
        put('sector', 'H', tile & 0xffff, off=sector*40 + 24)
    triggers = case.get('triggers', [])
    put('trigger_count', 'h', case.get('count', len(triggers)))
    for i, (index, target, tile) in enumerate(triggers, 1):
        put('trigger_sprite', 'hH', index, target & 0xffff, off=4*i)
        put('sprite', 'H', tile & 0xffff, off=44*index + 14)
    kind = case.get('kind', 6)
    center = (-1419, 27182)
    state = case.get('state', 'closed')
    ids = (7,) if 'kind' in case else (14, 15, 30)
    put('level_sector_count', 'h', 0 if state == 'missing' else len(ids), off=2*board)
    for i, idx in enumerate(ids, 1):
        slot = board*32 + i
        put('level_sector_ids', 'hh', idx, int(state == 'open'), off=slot*4)
        put('level_sector_x', 'ii', *center, off=slot*8)
        # Alternate neighbors on either side of the door. The closest
        # qualifying height wins for each direction in nextsectorneighborz.
        first = 320 if idx == 7 else 10*i
        ceiling, floor = (-932, 700) if state == 'open' else (7, 7)
        put('sector', 'hhii', first, 10, ceiling, floor, off=40*idx)
        put('sector', 'hh', kind, case.get('tag', 0), off=40*idx+34)
        for j in range(10):
            put('wall', 'hh', -1, (101, 102, -1)[j % 3], off=32*(first+j)+10)
    put('sector', 'ii', -2800, 6600, off=101*40+4)
    put('sector', 'ii', -4200, 5100, off=102*40+4)
    if kind in (16, 161, 162, 163):
        # Two faces with four moving corners each and a fixed endpoint.
        axis = case.get('axis', 0)
        for face, delta in ((320, -60), (325, 72)):
            for order, edge in enumerate((face, 320 + (face-321) % 10, face+1, face+2, face+3)):
                xy = list(center)
                xy[axis] += (delta if state == 'open' else 0) + (0, delta, 0, delta, 2*delta)[order]
                xy[1-axis] += -19 if order in (0, 1) else 19
                put('wall', 'iih', *xy, 320 + (edge-319) % 10, off=edge*32)
                if not order:
                    put('wall', 'h', 6 if kind == 16 else kind-100, off=edge*32+26)
    if state == 'full':
        put('animatecnt', 'I', 512)
    return data


def run(code, start, addresses, functions, data, repeat):
    """Only external effects are intercepted. All pointers to animated fields are real."""
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(BASE, code)
    for key, contents in data.items():
        cpu.mem_write(addresses[key], bytes(contents))
    services = {functions[k]: k for k in TRAPS}
    aliases = {DOORS[1]: DOORS[0], PUZZLE[1]: PUZZLE[0]}
    entries = {v: aliases.get(k, k) for k, v in functions.items() if k != 'absolute_long_'}
    events = []
    visited = []

    def reg(key):
        return cpu.reg_read(key)

    def word(at):
        return unpack('<I', cpu.mem_read(at, 4))[0]

    def field(ptr):
        for k in ('sector', 'wall'):
            delta = ptr - addresses[k]
            if 0 <= delta < len(data[k]):
                return k, delta
        raise ValueError(f'Bad animation pointer {ptr:#x}')

    def hook(machine, pc, size, user):
        if pc in entries:
            visited.append(entries[pc])
        if pc not in services:
            require(BASE <= pc < BASE + len(code), f'Unexpected service at {pc:#x}')
            return
        key = services[pc]
        a, d, b, c = (reg(r) for r in (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX))
        sp = reg(UC_X86_REG_ESP)
        pop = 0
        if key == 'play_positioned_sound_':
            require(a == addresses['door_sound'] and b == 256 and word(sp+8) == 0, 'Sound arguments')
            events.append((key, d, word(c), word(word(sp+4))))
            pop = 8
        elif key == 'spawn_level_effect_':
            require(c == addresses['effect_x'], 'Effect position')
            events.append((key, a, d, b, bytes(cpu.mem_read(c, 12)), word(sp+4)))
            pop = 4
        elif key == 'play_sound_':
            events.append((key, a, d, b, c))
        else:
            events.append((key, a))
        cpu.reg_write(UC_X86_REG_EAX, 0x87926341)
        cpu.reg_write(UC_X86_REG_ESP, sp + 4 + pop)
        cpu.reg_write(UC_X86_REG_EIP, word(sp))

    cpu.hook_add(UC_HOOK_CODE, hook)
    for _ in range(repeat):
        cpu.mem_write(STACK, pack('<I', STOP) + b'\x5a'*32)
        cpu.reg_write(UC_X86_REG_ESP, STACK)
        cpu.reg_write(UC_X86_REG_EAX, 7)
        for i, r in enumerate(SAVED):
            cpu.reg_write(r, 0xa1b20000 + i)
        cpu.emu_start(start, STOP, count=100000)
        require(reg(UC_X86_REG_EIP) == STOP and reg(UC_X86_REG_ESP) == STACK + 4
                and cpu.mem_read(STACK+4, 32) == b'\x5a'*32
                and all(reg(r) == 0xa1b20000+i for i, r in enumerate(SAVED)), 'Changed sector return state')
    result = {k: cpu.mem_read(addresses[k], len(v)) for k, v in data.items()}
    for table in ('curipos', 'animateptr'):
        result[table] = [(i, field(p)) for i, (p,) in enumerate(iter_unpack('<I', result[table])) if p]
    return events, result, visited


def scenarios():
    for case in cases():
        if all(0 <= row[0] < 4096 for row in case.get('triggers', ())):
            yield PUZZLE, case, 1
    # One update that solves the puzzle, opens three doors, consumes a key
    # and selects an exit. A second update must preserve the one-shot state.
    yield PUZZLE, dict(x=0x7e6e, y=0x6408, triggers=[(3, 0x406a, 0x20f), (4, 0x4029, 0x224)]), 2
    for kind in (6, 7, 8, 16, 61, 62, 63, 71, 72, 73, 81, 82, 83, 161, 162, 163):
        for state in ('closed', 'open', 'missing', 'full'):
            yield DOORS, dict(kind=kind, state=state, board=6), 1
        if kind >= 60:
            yield DOORS, dict(kind=kind, board=7, icons=(0, 0, 0)), 1
        else:
            yield DOORS, dict(kind=kind, board=5, tag=2), 1
        yield DOORS, dict(kind=kind, board=3, axis=1), 2


def check(reference, inputs):
    body, writes, _, symbols = inputs
    native = bytearray(body)
    for offset, target in writes.items():
        pack_into('<I', native, offset, DS + target)
    demo = image(reference.read_bytes())[BASE:BASE+414639]
    original = {k: DEMO_DS + DATA_OFFSETS['_' + k] for k in SIZES}
    linked = {k: DS + symbols['_' + k] for k in SIZES}
    targets = {k: BASE + pos for k, pos in ENTRY.items()}
    original_code = {k: FUNCTION_ADDRESSES[k] for k in targets if k in FUNCTION_ADDRESSES}
    original_code[PUZZLE[0]] = 0x1daea
    visits = Counter()
    totals = Counter()
    for i, (names, case, repeat) in enumerate(scenarios()):
        data = seed(case)
        expected, results, hits = run(demo, original_code[names[0]], original, original_code, data, repeat)
        if names == PUZZLE and repeat == 2:
            require(hits.count('activate_sector_') == 3 and hits.count('remove_sprite_') == 1
                    and unpack('<i', results['puzzle_solved'])[0] == 1
                    and unpack('<i', results['key_sprite_consumed'])[0] == 1
                    and results['destination_level'][0] == 4, 'Missing coupled puzzle transitions')
        for name in names:
            events, tables, executed = run(bytes(native), targets[name], linked, targets, data, repeat)
            require(executed == hits, f'{name} case {i} changed call order {hits} / {executed}')
            require(expected == events, f'{name} case {i} changed services {expected} / {events}')
            diff = [key for key in tables if tables[key] != results[key]]
            require(not diff, f'{name} case {i} changed {diff}')
            visits.update(executed)
            totals[name] += 1
    require(totals == {**dict.fromkeys(PUZZLE, 129), **dict.fromkeys(DOORS, 96)}
            and TRAPS <= visits.keys() and visits['activate_sector_'] == 322
            and visits['setanimation_'] == 570 and visits['setinterpolation_'] == 474
            and visits['nextsectorneighborz_'] == visits['finish_neighbor_height_'] == 202
            and visits['labs_'] == 592 and visits['krand_'] == 202, 'Incomplete sector exercise')
    return dict(cases=totals, visits=visits)
