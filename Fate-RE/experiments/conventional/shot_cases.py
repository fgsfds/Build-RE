"""Run full linked compiler outputs against the standalone sprite fixtures."""
from struct import pack, pack_into, unpack

from itertools import product
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX,
                               UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP,
                               UC_X86_REG_ESP)

from check_missiles import ENTRY, FUNCTION_ADDRESSES, UNITS
from verify import require
from check_compiled_runs import instructions
from check_start_hook import image
import check_actor_projectile as actor
import check_mouse_held_sprite as held
import check_moving_sprite_physics as physics
import check_player_projectile as player
import check_sprite_path_target as path
import check_start_sequence as sequence
import check_start_sequence as sequence


class Context:
    """Rebase CODE to keep the selected entry at its demo address.

    Data offsets in the trial equal their demo offsets. Only LE words
    receive base additions. Near calls keep their WLINK displacements.
    """
    def __init__(self, inputs, unit, entry):
        body, writes, calls, _ = inputs
        start, size, count, public = UNITS[unit]
        base = entry - start - min(public.values())
        self.first = base + start
        self.body = bytearray(body[start:start + size])
        fields = 0
        for site, (obj, target) in writes.items():
            if start <= site < start + size:
                pack_into('<I', self.body, site-start, target + {1: base, 2: 0x80000}[obj])
                fields += 1
        require(fields == count, f'Missing LE operands in {unit}')
        self.body = bytes(self.body)
        self.returns = {base + site + 4: base + ENTRY[key] for site, key in calls.items()
                        if start <= site < start + size}
        self.targets = {FUNCTION_ADDRESSES[key]: base + ENTRY[key] for site, key in calls.items()
                        if start <= site < start + size}
        require(set(self.targets.values()) == set(self.returns.values()), f'Unmapped callback in {unit}')

    def install(self, cpu):
        # The existing fixtures model engine calls at their original
        # addresses. Forward from each link address without changing the
        # stack, arguments, flags or the return address written by CALL.
        def forward(machine, pc, _size, original):
            ret, = unpack('<I', machine.mem_read(machine.reg_read(UC_X86_REG_ESP), 4))
            require(self.returns.get(ret) == pc, 'Unexpected linked call site')
            machine.reg_write(UC_X86_REG_EIP, original)

        for original, address in self.targets.items():
            require(address not in self.targets and not self.first <= address < self.first + len(self.body),
                    'Service overlaps an existing hook or caller')
            cpu.mem_write(address, b'\xcc')
            cpu.hook_add(UC_HOOK_CODE, forward, begin=address, end=address, user_data=original)


def shots(inputs, memory, fixture, units):
    trials = tuple(fixture.cases())
    for unit in units:
        link = Context(inputs, unit, fixture.ENTRY)
        code, visited = link.body, set()
        offset = fixture.ENTRY - link.first
        decoded = instructions(code[offset:], fixture.ENTRY)
        boundaries = {pc for pc, *_ in decoded}
        if fixture is actor:
            targets = set(unpack('<6I', code[:offset]))
            require(len(targets) == 6 and targets <= boundaries, f'{unit} switch table')
            for case in trials:
                actor.scenario(memory, code, case, visited, link=link)
        else:
            for case in trials:
                player.scenario(code, case, visited, link=link)
            copy = max(i for i, row in enumerate(decoded) if row[2] == 'rep movsd')
            join = next(pc for pc, _, op, _ in decoded[copy:] if op == 'movsx')
            for value in (4, 65535):
                player.scenario(code, player.Case(value), visited, join, link=link)
        require(visited == boundaries, f'Untested instructions in {unit}')
    return (len(trials) + (2 if fixture is player else 0)) * len(units)


def movement(inputs, memory):
    cases = physics.physics_cases()
    units = ('movphys', 'mpkick', 'mpfall', 'mpwall', 'mploop', 'mpfloor')
    for unit in units:
        link = Context(inputs, unit, physics.ENTRY)
        visited = set()
        for case in cases:
            observed = physics.exercise(memory, link.body, case, visited=visited, link=link)
            require(observed == physics.oracle(case), f'Physics case {case.name} in {unit}')
        require(visited == {pc for pc, *_ in instructions(link.body, physics.ENTRY)},
                f'Untested physics instructions in {unit}')
    return len(cases) * len(units)


def held_sprite(inputs, memory):
    bodies = {u: Context(inputs, u, held.ENTRY) for u in ('heldspr', 'heldproj', 'helddx')}
    for case in held.CASES:
        original = memory[held.ENTRY:held.ENTRY + held.SIZE]
        expected, writes = held.replay(memory, original, {}, case)
        require(expected == held.oracle(case), 'Unexpected held sprite reference')
        for name, link in bodies.items():
            state, actual = held.replay(memory, link.body, {}, case, link=link)
            require(state == expected and actual == held.expected_writes(name, case, writes),
                    f'Held sprite in {name} for {case["name"]}')
    return len(held.CASES) * len(bodies)


def targets(inputs, memory):
    cases = tuple(path.cases())
    units = ('pathtarg', 'ptrace', 'preload', 'pcache')
    reference = memory[path.ENTRY:path.ENTRY + path.SIZE]
    for case in cases:
        expected = path.exercise(reference, case)
        path.check_oracle(case, expected)
        for unit in units:
            link = Context(inputs, unit, path.ENTRY)
            hooks = {key: link.targets[value] for key, value in path.A.items() if value in link.targets}
            result = path.exercise(link.body, case, services=hooks)
            path.check_oracle(case, result)
            require(path.first_difference(expected, result) is None, f'Waypoint case in {unit}')
    return len(cases) * len(units)


def sequences(inputs, reference, controls):
    demo = reference.read_bytes()
    advance, append, initializer = ((controls / (u + '.obj')).read_bytes() for u in ('advance', 'add', 'initseq'))
    sequence.verify_initializer(demo, initializer)
    rows = sequence.compiled_descriptors(initializer)
    results = []
    for unit in ('startseq', 'seqmove'):
        link = Context(inputs, unit, 0x380000)
        result = sequence.fixtures(demo, None, advance, append, rows, link.body, address=link.first, link=link)
        results.append(result)
    require(results[0] == results[1] and results[0], 'Different sequence start results')
    return sum(map(len, results))


def encounter_run(memory, symbols, case, link):
    # Clock ten bypasses spawning. Run through the latch, proximity test
    # and exit search, then return through the original calling convention.
    latch, kind, tile, proximity, index = case
    entry, stop, stack = 0x1df2e, 0x3fff00, 0x3fe000
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    if link is None:
        cpu.mem_write(0x1de8e, memory[0x1de8e:0x1e41d])
    else:
        require(link.first == 0x1de8e and link.body[:160] == memory[0x1de8e:entry],
                'Encounter frame constants changed')
        cpu.mem_write(link.first, link.body)
        link.install(cpu)

    def address(key):
        return 0x80000 + symbols['_' + key]

    def store(name, value, fmt='h'):
        cpu.mem_write(address(name), pack('<' + fmt, value))

    store('encounter_clock', 10)
    store('first_trigger_sprite', 7)
    store('second_trigger_state', latch)
    store('second_actor_kind', kind, 'B')
    store('first_actor_kind', 3, 'B')
    slot = address('sprite') + 7*44
    cpu.mem_write(slot + 14, pack('<H', tile))
    cpu.mem_write(slot + 38, pack('<H', 173))
    if index < 32:
        cpu.mem_write(address('board4_sector_events') + 4*index, pack('<H', 11))
    cpu.mem_write(stack, pack('<I', stop) + b'\xad'*32)
    saved = (UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX,
             UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)
    values = tuple(0x11223340 + i for i in range(6))
    for reg, value in zip(saved, values):
        cpu.reg_write(reg, value)
    cpu.reg_write(UC_X86_REG_ESP, stack)
    calls, writes = [], []

    def call(machine, pc, _size, name):
        args = [machine.reg_read(r) for r in (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)]
        if name == 'near_encounter_position_':
            calls.append((name, *args[:2]))
            machine.reg_write(UC_X86_REG_EAX, proximity if args[1] == 0x2000 else 0)
        elif name == 'play_sound_':
            calls.append((name, *args))
        else:
            calls.append((name, args[0]))

    for name in ('activate_sector_', 'play_sound_', 'near_encounter_position_'):
        addr = FUNCTION_ADDRESSES[name]
        cpu.mem_write(addr, b'\xc3')
        cpu.hook_add(UC_HOOK_CODE, call, begin=addr, end=addr, user_data=name)

    def write(_cpu, _access, at, length, value, _user):
        if not stack - 256 <= at < stack:
            writes.append((at, length, value & ((1 << (8*length)) - 1)))

    cpu.hook_add(UC_HOOK_MEM_WRITE, write)
    cpu.emu_start(entry, stop, count=2000)
    require(cpu.reg_read(UC_X86_REG_EIP) == stop and cpu.reg_read(UC_X86_REG_ESP) == stack + 4
            and tuple(cpu.reg_read(reg) for reg in saved) == values
            and cpu.mem_read(stack + 4, 32) == b'\xad'*32, 'Bad encounter return')
    require(unpack('<h', cpu.mem_read(address('exit_scan_index'), 2))[0] == index,
            'Unexpected sector match')
    triggered = tile == 0x568 and latch != 3
    reset = latch == 0 and (kind in (4, 5) or proximity != 0)
    expected = 3 if triggered else (1 if reset else latch)
    require(unpack('<h', cpu.mem_read(address('second_trigger_state'), 2))[0] == expected,
            'Unexpected encounter latch')
    return calls, sorted(writes)


def encounters(inputs, memory):
    variants = [Context(inputs, u, 0x1df2e) for u in ('encexit', 'enclatch', 'encspawn')]
    checked = 0
    for case in product((0, 2, 3), (1, 3, 4, 5), (0x567, 0x568), (0, 1), (1, 31, 32)):
        expected = encounter_run(memory, inputs[3], case, None)
        for link in variants:
            require(encounter_run(memory, inputs[3], case, link) == expected, f'Changed encounter {case}')
            checked += 1
    return checked


def check(reference, inputs, controls):
    require(__debug__, 'Sprite checks require assertions')
    memory = image(reference.read_bytes())
    return dict(player=shots(inputs, memory, player, ('playproj', 'ppstore', 'pporig', 'pptrace', 'ppsector', 'ppaim')),
                actor=shots(inputs, memory, actor, ('actshot', 'apaim', 'apfloor', 'apcall')),
                physics=movement(inputs, memory), held=held_sprite(inputs, memory), paths=targets(inputs, memory),
                sequences=sequences(inputs, reference, controls), encounters=encounters(inputs, memory))
