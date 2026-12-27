"""Exercise complete patrol functions at their original and relocated addresses."""
import argparse
from pathlib import Path
from struct import pack, unpack

from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_MEM_WRITE, UC_MODE_32
from unicorn import x86_const as reg

from actor_movement_fixture import ACTOR, SLOT, TILE, STACK, STOP, SAVED, SCRATCH, data
from build_watcom100a import MODULES
from check_start_hook import DS
from verify_c_leaf import FUNCTION_ADDRESSES


REACTION = {(1, 3): 95, (1, 4): 95, (1, 5): 64, (1, 6): 64, (2, 3): 59, (2, 4): 45, (2, 5): 95}
SOUNDS = {2296: (31, 5), 2406: (31, 5), 2488: (56, 2), 2562: (84, 3), 2672: (70, 3)}
TARGET = (1201, -601, 405, 3)
DEST = (456, -500)
PARAMS = (0xabcdef01, 0x12345678)
ROLLS = (0, 1, 2, 3, 4, 5, 0x7fff, -7)


def cases():
    for timer in (0, 1, 2):
        for advance in (0, 1):
            for visible in (0, 1, 2):
                yield dict(engaged=True, timer=timer, advance=advance, visible=visible, action=1)
    for kind in (0, 1, 2, 3, 4, 5, 255):
        for sector, reset, after in ((-1, False, 0), (3, True, 0), (0, False, 2)):
            yield dict(kind=kind, sector=sector, reset=reset, after=after)
    for angle in (0, 681, 682, 683, 1024, 1025, 1364, 1365, 1366, 2047):
        for visible in (0, 1, 2):
            yield dict(angle=angle, visible=visible, facing=84 if angle < 1024 else 0)
    for angle in (-2047, -1365, -1024, -683, -682, -681):
        yield dict(angle=angle, facing=2047, visible=1)
    for action, limit in ((1, 3000), (2, 4000)):
        for distance in (-limit-1, -limit, 0, limit, limit+1):
            yield dict(kind=4, action=action, dx=distance)
            yield dict(kind=5, action=action, dy=distance)
    for tile in (0, 2295, 2296, 2406, 2488, 2500, 2562, 2600, 2672, 2673):
        for action in (0, 1, 2, 3):
            yield dict(tile=tile, action=action, visible=1)
    # Probe every sound selection on the sight path and each action path.
    for tile in SOUNDS:
        for action in (0, 1, 2):
            for roll in ROLLS:
                yield dict(tile=tile, visible=int(not action), action=action, roll=roll)
    for tile in {-1} | {t + delta for t in SOUNDS for delta in (-1, 1)}:
        for action in (0, 1, 2):
            yield dict(tile=tile, action=action, visible=int(not action))
    for action in (1, 2):
        yield dict(kind=4, action=action, dx=-0x80000000)
        yield dict(kind=5, action=action, dy=-0x80000000)
    yield dict(kind=255, sector=-2, after=255)
    yield dict(engaged=True, visible=0xffff, advance=-1, timer=30)


def exercise(module, entry, body):
    profile, mode = map(int, module.unit.name[-2:])
    fixed, ranged = mode in (4, 5), mode in (3, 4)
    delegate = module.symbol.rsplit('_mode_', 1)[0] + ('_mode_two_' if ranged else '_mode_one_')
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(entry, body)
    ax, dx = SCRATCH[:2]
    sp = reg.UC_X86_REG_ESP
    read, write = cpu.reg_read, cpu.reg_write
    actor = ACTOR
    sprite = data('sprite') + SLOT * 44
    route = data('startup_actor_waypoints') + 4 * actor
    sector_ptr = data('actor_sector') + 2 * actor
    kind_ptr = data('actor_kind') + actor
    calls, writes, visited = [], set(), set()

    def words(n):
        return unpack('<' + 'I' * n, cpu.mem_read(read(sp) + 4, n * 4))

    def record(machine, address, size, name):
        args = tuple(read(r) for r in SCRATCH)
        if name == 'updatesector_':
            calls.append((name, *args[:3]))
            cpu.mem_write(args[2], pack('<h', sector))
        elif name == 'move_actor_':
            calls.append((name, *args, *words(2)))
            cpu.mem_write(kind_ptr, bytes([after]))
        elif name == delegate:
            calls.append((name, *args, *words(3)) if ranged else (name, *args[:2]))
        elif name == 'cansee_':
            calls.append((name, *args, *words(4)))
            write(ax, 0xbadc0000 | visible)
        elif name == 'getangle_':
            calls.append((name, *args[:2]))
            write(ax, 0xbadc0000 | (angle + facing))
        elif name in ('abs_', 'labs_'):
            value = read(ax)
            calls.append((name, value))
            write(ax, min(value, (-value) & 0xffffffff))
        elif name == 'rand_':
            calls.append((name,))
            write(ax, u32(roll))
        else:
            assert name == 'play_sound_'
            calls.append((name, *args))

    def capture(machine, access, address, size, value, user):
        writes.update(range(address, address + size))

    def instruction(machine, address, size, user):
        visited.add(address)

    for name in module.calls:
        target = FUNCTION_ADDRESSES[name]
        cleanup = {'cansee_': 16, 'move_actor_': 8, delegate: 12 if ranged else 0}.get(name, 0)
        cpu.mem_write(target, pack('<BH', 0xc2, cleanup) if cleanup else b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, record, user_data=name, begin=target, end=target)
    cpu.hook_add(UC_HOOK_MEM_WRITE, capture, begin=DS, end=0x31ffff)
    cpu.hook_add(UC_HOOK_CODE, instruction, begin=entry, end=entry + len(body) - 1)

    def u32(n):
        return n & 0xffffffff

    allowed = set()
    for address, n in ((sprite + 14, 2), (route + 2, 2), (sector_ptr, 2), (kind_ptr, 1),
                       (data('actor_x') + actor * 4, 4), (data('actor_y') + actor * 4, 4)):
        allowed.update(range(address, address + n))
    flags = ('actor_engaged', 'actor_visibility_timer', 'actor_sequence_initial', 'actor_has_fired')
    allowed.update(data(name) + actor for name in flags)
    for count, case in enumerate(cases(), 1):
        engaged = case.get('engaged', False)
        advance, timer = case.get('advance', 1), case.get('timer', 7)
        kind, after = case.get('kind', 0), case.get('after', 2)
        sector, reset = case.get('sector', 3), case.get('reset', False)
        visible, angle, facing = case.get('visible', 0), case.get('angle', 45), case.get('facing', 0)
        action, tile = case.get('action', 0), case.get('tile', 2296)
        roll = case.get('roll', 17)
        delta_x, delta_y = case.get('dx', -44), case.get('dy', 34)
        position = (TARGET[0] - delta_x, TARGET[1] - delta_y, 550, 4)
        pos, player = tuple(map(u32, position)), tuple(map(u32, TARGET))
        cpu.mem_write(sprite, pack('<3I', *pos[:3]))
        cpu.mem_write(sprite + 14, pack('<h', -5))
        cpu.mem_write(sprite + 24, pack('<hhh', position[3], 2, facing))
        cpu.mem_write(data('actor_sprite_index') + actor * 2, pack('<h', SLOT))
        cpu.mem_write(data('actor_tiles') + actor * 18, pack('<9h', 0, 734, 785, 0, 0, tile, 0, 0, 0))
        cpu.mem_write(route, pack('<hh', 3, 7))
        cpu.mem_write(data('patrol_points') + 3 * 8, pack('<ii', *DEST))
        cpu.mem_write(data('patrol_points') + 7 * 8, pack('<ii', -1 if reset else DEST[0], DEST[1] + 1))
        cpu.mem_write(data('actor_destinations') + 16 * actor, pack('<iiII', *DEST, *PARAMS))
        cpu.mem_write(data('player_action'), pack('<h', action))
        cpu.mem_write(data('advance_clock'), pack('<h', advance))
        for field, value in zip(('player_x', 'player_y', 'player_z', 'player_sector'), TARGET):
            cpu.mem_write(data(field), pack('<h' if field == 'player_sector' else '<i', value))
        for field, value in zip(flags, (engaged, timer, 0, 9)):
            cpu.mem_write(data(field) + actor, bytes([value]))
        cpu.mem_write(kind_ptr, bytes([kind]))
        cpu.mem_write(sector_ptr, pack('<h', 19))
        for field in ('actor_x', 'actor_y'):
            cpu.mem_write(data(field) + 4 * actor, pack('<i', 101))
        cpu.mem_write(STACK, pack('<I', STOP))
        write(sp, STACK)
        write(ax, actor | 0xbeef0000)
        write(dx, TILE | 0xdead0000)
        saved = {r: 0xabcd0000 + r for r in SAVED}
        for r, value in saved.items():
            write(r, value)
        calls.clear()
        writes.clear()
        cpu.emu_start(entry, STOP, count=1500)
        assert read(reg.UC_X86_REG_EIP) == STOP and read(sp) == STACK + 4, case
        assert saved == {r: read(r) for r in saved} and not writes - allowed, (case, writes - allowed)

        expected = []
        result_kind, fired, frame, dest, index = kind, 9, -5, (101, 101, 19), 7
        initial = (16 if engaged else 6) if profile == 1 else 8

        def alert():
            if tile in SOUNDS:
                start, width = SOUNDS[tile]
                remainder = abs(roll) % width
                sound = start + (-remainder if roll < 0 else remainder)
                expected.extend([('rand_',), ('play_sound_', sound, *pos[:2], 4)])

        if engaged:
            if ranged:
                expected.append((delegate, actor, 0, *player, 785))
            else:
                expected.append((delegate, actor, tile if mode == 5 else 734))
            expected.append(('cansee_', *pos, *player))
            timer = 30 if visible == 1 else (timer - bool(advance)) & 255
            engaged = timer != 0
        elif kind != 3:
            if kind in (4, 5):
                frame = TILE + REACTION[profile, mode]
            else:
                frame = TILE if fixed and not kind else TILE + 5
                if reset and not fixed:
                    index = 3
                x, y = DEST[0], DEST[1] + int(not (fixed or reset))
                dest = (x, y, sector)
                expected.append(('updatesector_', u32(x), u32(y), sector_ptr))
                if sector != -1:
                    expected.append(('move_actor_', actor, u32(x), u32(y), u32(sector), *(PARAMS if fixed else (0, 0))))
                    result_kind = after
                    if not fixed and not after:
                        index += 1
                expected.extend([('cansee_', *pos, *player), ('getangle_', u32(delta_x), u32(delta_y)),
                                 ('abs_', u32(angle))])
                folded = 2047 - abs(angle) if abs(angle) > 1024 else abs(angle)
                if folded <= (681 if fixed else 682) and visible == 1:
                    engaged, timer = True, 30
                    alert()
                    if ranged:
                        result_kind, fired = 2, 0
                        dest = (*position[:2], position[3])
                    elif mode == 5:
                        result_kind = 0
            if action in (1, 2):
                limit = 3000 if action == 1 else 4000
                expected.append(('labs_', u32(delta_x)))
                # Watcom labs(LONG_MIN) returns the unchanged negative value.
                if delta_x == -0x80000000 or abs(delta_x) <= limit:
                    expected.append(('labs_', u32(delta_y)))
                    if delta_y == -0x80000000 or abs(delta_y) <= limit:
                        engaged, timer = True, 30
                        alert()
                        result_kind = 2 if ranged else 0
                        if ranged:
                            fired = 0
                        elif mode == 5:
                            dest = (*dest[:2], -1)
        assert calls == expected, (case, calls, expected)
        assert cpu.mem_read(sprite + 14, 2) == pack('<h', frame), case
        assert cpu.mem_read(kind_ptr, 1) == bytes([result_kind]), case
        assert cpu.mem_read(route, 4) == pack('<hh', 3, index), case
        assert cpu.mem_read(sector_ptr, 2) == pack('<h', dest[2]), case
        for field, value in zip(('actor_x', 'actor_y'), dest):
            assert cpu.mem_read(data(field) + 4 * actor, 4) == pack('<i', value), case
        for field, value in zip(flags, (engaged, timer, initial, fired)):
            assert cpu.mem_read(data(field) + actor, 1) == bytes([value]), (case, field)
    expected = {i.address for i in Cs(CS_ARCH_X86, CS_MODE_32).disasm(body, entry)}
    assert visited == expected, sorted(hex(v) for v in visited ^ expected)
    return count, len(visited)


def check_object(module, blob, executable=None, memory=None, pointers=None):
    from actor_patrol_layout import PATROLS
    from check_placed_code import flow
    from verify_c_leaf import DATA_OFFSETS, bind_leaf_details, verify_leaf_relocations

    layout = PATROLS[module.symbol]
    entry, size = layout.ENTRY, layout.LENGTH
    assert (entry, size) == (FUNCTION_ADDRESSES[module.symbol], module.instructions)
    # Both compilers must satisfy the same unbound CODE and FIXUPP pins.
    code, refs = bind_leaf_details(blob, module.symbol, DATA_OFFSETS, address=entry,
                                   functions=FUNCTION_ADDRESSES)
    raw, fields, tables, calls = module.bind(blob)
    assert code == raw and refs == fields and len(refs) == layout.data_sites
    assert not tables and len(calls) == 26
    targets = {FUNCTION_ADDRESSES[name] for name in module.calls}
    graph = flow(code, entry, targets)
    assert (graph[2], len(graph[0])) == layout.shape
    replay = 0x340000
    bases = (replay,)
    if executable is not None:
        assert executable[module.raw:module.end] == code
        verify_leaf_relocations(code, refs, pointers, entry)
        bases = (entry, replay)
    total = visited = 0
    for base in bases:
        body = module.bind(blob, base=base, loaded=True)[0]
        if base == entry:
            assert body == memory[entry:entry + size]
        assert flow(body, base, targets) == graph
        count, instructions = exercise(module, base, body)
        assert count == 294
        total += count
        visited += instructions
    return total, visited


def check_generated(module, blob):
    scenarios, instructions = check_object(module, blob)
    print(f'PASS: {module.symbol} relocated, {scenarios} scenarios, {instructions} instructions')


def check(executable, build):
    from actor_patrol_layout import PATROLS
    from check_start_hook import image
    from le_fixups import read_le_fixups

    memory = image(executable)
    pointers = read_le_fixups(executable)['pointers']
    seen = set()
    total = instructions = 0
    for module in MODULES:
        if module.fixture != 'check_actor_patrol':
            continue
        layout = PATROLS[module.symbol]
        blob = (build / (layout.main + '.obj')).read_bytes()
        count, visited = check_object(module, blob, executable, memory, pointers)
        seen.add(module.symbol)
        total += count
        instructions += visited
    assert seen == PATROLS.keys() and len(seen) == 7 and total == 14 * 294
    print(f'PASS: complete patrols at both bases, {total} scenarios, {instructions} instructions')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('build', type=Path)
    args = parser.parse_args()
    check(args.executable.read_bytes(), args.build)
