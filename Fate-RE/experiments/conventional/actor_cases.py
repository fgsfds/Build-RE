"""Compare native actor contexts at their WLINK addresses with the demo.

The trials load their own compact state at the fixture's data base. Only
observation addresses are translated back to the demo for comparison.
The existing movement and targeting fixtures model the called services.
"""
from bisect import bisect_right
from struct import pack_into

from capstone import Cs, CS_ARCH_X86, CS_MODE_32

from check_actors import BASE, BSS, ENTRY, PROFILES, UNITS
from verify import require
from check_start_hook import DS, image
from verify_c_leaf import DATA_OFFSETS
import actor_movement_fixture as movement
import actor_ranged_fixture as ranged
import check_actor_profile_one as first
import check_actor_profile_one_ranged as shot_one
import check_actor_profile_two_movement as second
import check_actor_profile_two_mode_two as shot_two


def relocated(inputs):
    body, writes, calls, symbols = inputs
    code = bytearray(body)
    for site, target in writes.items():
        pack_into('<I', code, site, DS + target)
    functions = {key: BASE + value for key, value in ENTRY.items()}
    order = sorted((DS + offset, name) for name, offset in symbols.items())
    boundaries = [offset for offset, _ in order]

    def original(address):
        require(DS <= address < DS + BSS, 'Actor data escaped linked storage')
        start, name = order[bisect_right(boundaries, address) - 1]
        return DS + DATA_OFFSETS[name] + address - start

    return bytes(code), symbols, functions, original


def move(memory, code, symbols, functions, original, *, unit, primary):
    entry, length, _, _ = UNITS[unit]
    routine = code[entry:entry+length]
    model = first if primary else second
    profile, idle = ('actor', 55) if primary else ('profile_two', 50)
    visited = set()

    def address(name):
        return DS + symbols['_' + name]

    def observation(row):
        case, events, dirty = row
        calls = tuple((op, original(args[0]), *args[1:]) if op == 'store' else (op, *args)
                      for op, *args in events)
        return case, calls, {original(p): value for p, value in dirty.items()}

    results = movement.execute(memory, routine, BASE + entry, model.cases, profile=profile, idle=idle,
                               coverage=visited, ordered_stores=True, data=address, functions=functions)
    seen = [observation(row) for row in results]
    missing = [name for pc, _, name, _ in Cs(CS_ARCH_X86, CS_MODE_32).disasm_lite(routine, BASE + entry)
               if pc not in visited]
    require(missing == ['jmp'], f'{unit} lost a movement path')
    return seen


def attacks(memory, code, symbols, functions, original, *, dual):
    model = shot_one if dual else shot_two
    entry, length = model.model.ENTRY, model.model.LENGTH
    reference = memory[entry:entry+length]
    branches = ranged.branches(reference, entry)
    cases = list(model.cases())
    expected = [ranged.observations(ranged.run(case, reference, {}, branches, entry=entry, dual=dual)[0])
                for case in cases]
    aliases = {'get_z_range_': 'getzrange_', 'random_value_': 'rand_', 'integer_square_root_': 'ksqrt_'}
    services = {name: functions[aliases.get(name, name)] for name in ranged.FUNCTIONS}
    results = {}
    for unit in model.model.PUBLICS:
        start, length, _, _ = UNITS[unit]
        routine, pc = code[start:start + length], BASE + start
        jumps = ranged.branches(routine, pc)
        reached = set()
        for case, wanted in zip(cases, expected, strict=True):
            result, edges = ranged.run(case, routine, {}, jumps, entry=pc, dual=dual,
                                       offsets=symbols, functions=services)
            for event in result['trace']:
                if event[0] in ('read', 'write'):
                    event[1] = hex(original(int(event[1], 16)))
            require(ranged.observations(result) == wanted, f'{unit} changed targeting for {case}')
            reached.update(at for at, _ in edges)
        require(reached == jumps.keys(), f'{unit} lost a targeting branch')
        results[unit] = len(cases)
    return results


def check(path, inputs):
    require(__debug__, 'Actor execution checks require assertions')
    memory = image(path.read_bytes())
    code, symbols, functions, original = relocated(inputs)
    totals = {}
    for primary, origin, size, model, count in ((True, first.BASE, first.SIZE, first, 151),
                                                (False, second.ENTRY, second.LENGTH, second, 255)):
        expected = model.trace(memory, memory[origin:origin+size])
        require(len(expected) == count, 'Changed movement fixture')
        for unit in PROFILES.values():
            if unit.startswith('act1' if primary else 'act2') and unit not in (
                    'act1sid', *shot_one.model.PUBLICS, *shot_two.model.PUBLICS):
                actual = move(bytes(len(memory)), code, symbols, functions, original, unit=unit, primary=primary)
                require(actual == expected, f'{unit} changed movement or its call order')
                totals[unit] = len(actual)
        totals.update(attacks(memory, code, symbols, functions, original, dual=primary))
    require(set(totals) == set(PROFILES.values()) - {'act1sid'}, 'Incomplete actor scenarios')
    totals['act1sid'] = sidestep(memory, code)
    totals['dispatcher'] = dispatch(memory, code, symbols, functions, original)
    return totals


def sidestep(memory, code):
    """Run both branches through the second negate. The last two bytes
    also occur in the adjacent context and earn no additional coverage.
    """
    from actor_profile_one_sidestep import ADDRESS
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn import x86_const as reg

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0x10000, 0x10000)
    entry = BASE + ENTRY['profile_one_sidestep_transform_']
    cpu.mem_write(ADDRESS, memory[ADDRESS:ADDRESS+15])
    cpu.mem_write(entry, code[entry-BASE:entry-BASE+15])
    values = (0, 1, 0x10000001, 0x7fffffff, 0x80000000, 0xffffffff)
    cases = 0
    for action in (0, 1, 2, 3):
        for dx in values:
            for dy in values:
                expected = tuple((v * (-8 if action == 2 else 8)) & 0xffffffff for v in (dx, dy))
                for start in (ADDRESS, entry):
                    cpu.reg_write(reg.UC_X86_REG_EAX, action)
                    cpu.reg_write(reg.UC_X86_REG_EDX, dx)
                    cpu.reg_write(reg.UC_X86_REG_EBX, dy)
                    cpu.emu_start(start, start+15, count=8)
                    require(cpu.reg_read(reg.UC_X86_REG_EIP) == start+15 and
                            (cpu.reg_read(reg.UC_X86_REG_EDX), cpu.reg_read(reg.UC_X86_REG_EBX)) == expected,
                            'Sidestep changed signed direction or wraparound')
                cases += 1
    return cases


def dispatch(memory, code, symbols, functions, original):
    """Run the actual dispatcher, common update, patrol and selected profiles together."""
    from check_actors import HOST
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_BLOCK, UC_HOOK_MEM_WRITE
    from unicorn import x86_const as reg
    from verify_c_leaf import FUNCTION_ADDRESSES
    from struct import pack, unpack

    stack, stop = movement.STACK, movement.STOP
    cleanup = {'cansee_': 16, 'clipmove_': 24, 'getzrange_': 24, 'activate_sprite_at_position_': 8}
    called = set()

    def run(native, profile, mode, actor, state):
        cpu = Uc(UC_ARCH_X86, UC_MODE_32)
        cpu.mem_map(0, len(memory))
        if native:
            cpu.mem_write(BASE, code)
        else:
            cpu.mem_write(0x10000, memory[0x10000:DS])
        offsets = symbols if native else DATA_OFFSETS
        addresses = functions if native else FUNCTION_ADDRESSES
        entries = {addresses[k]: k for k in functions if k in FUNCTION_ADDRESSES}
        events = []

        def put(name, offset, fmt, *values):
            cpu.mem_write(DS + offsets['_' + name] + offset, pack('<' + fmt, *values))

        def block(vm, address, size, _):
            name = entries.get(address)
            if name is None:
                return
            called.add(name)
            if name in HOST:
                sp = vm.reg_read(reg.UC_X86_REG_ESP)
                ret, = unpack('<I', vm.mem_read(sp, 4))
                args = tuple(vm.reg_read(r) for r in movement.SCRATCH)
                require(name in ('start_sequence_', 'play_sound_', 'cansee_'), f'Unexpected service {name}')
                events.append((name, args[:1] if name == 'start_sequence_' else args))
                vm.reg_write(reg.UC_X86_REG_EAX, 0)
                vm.reg_write(reg.UC_X86_REG_ESP, sp + 4 + cleanup.get(name, 0))
                vm.reg_write(reg.UC_X86_REG_EIP, ret)
            else:
                events.append(name)

        def written(vm, access, address, size, value, _):
            events.append(('store', original(address) if native else address,
                           size, value & ((1 << (size * 8)) - 1)))

        slot = 7
        changed = state in ('change', 'defer')
        for name, value in [('actor_mode', mode), ('previous_mode', 1 if changed else mode),
                            ('actor_profile', profile), ('actor_kind', 4 if state == 'hit' else 2),
                            ('actor_engaged', int(state == 'engaged')),
                            ('actor_recovery_counter', int(state == 'hit')),
                            ('actor_visibility_timer', 9), ('actor_has_fired', 1)]:
            put(name, actor, 'B', value)
        put('next', 0, 'I', 1)
        put('actor_sprite_index', actor*2, 'h', slot)
        put('actor_tiles', actor*18, '9h', *range(1200, 1209))
        put('actor_tiles', 501*18 + actor*2, 'h', 60 if state == 'hit' else 0)
        put('defer_mode_change', 0, 'h', int(state == 'defer'))
        put('advance_clock', 0, 'h', 1)
        put('sector', 40*2+8, 'i', 32000)
        put('sprite', slot*44, 'iiiHh', 1800, -701, 30000, 257, 1200)
        put('sprite', slot*44+18, 'B', 13)
        put('sprite', slot*44+24, 'h', 2)
        put('player_x', 0, 'i', 1750)
        put('player_y', 0, 'i', -400)
        cpu.hook_add(UC_HOOK_BLOCK, block)
        cpu.hook_add(UC_HOOK_MEM_WRITE, written, begin=DS, end=stack-4096)
        cpu.mem_write(stack, pack('<IIi', stop, 27000, 2) + b'\x5a'*16)
        cpu.reg_write(reg.UC_X86_REG_ESP, stack)
        for r, value in zip(movement.SCRATCH, (0xabcd0000 | actor, 0x98760000, 1400, 1600)):
            cpu.reg_write(r, value)
        for i, r in enumerate(movement.SAVED[2:]):
            cpu.reg_write(r, 0x12340000 + i)
        cpu.emu_start(addresses['dispatch_actor_update_'], stop, count=6000)
        require(cpu.reg_read(reg.UC_X86_REG_EIP) == stop and cpu.reg_read(reg.UC_X86_REG_ESP) == stack+12
                and bytes(cpu.mem_read(stack+12, 16)) == b'\x5a'*16
                and all(cpu.reg_read(r) == 0x12340000+i for i, r in enumerate(movement.SAVED[2:])),
                'Changed dispatcher stack or saved registers')
        return events

    total = 0
    for profile in (1, 2):
        for mode in range(8):
            for actor in (1, 17, 500):
                for state in ('death', 'change', 'defer', 'hit', 'engaged'):
                    args = profile, mode, actor, state
                    require(run(False, *args) == run(True, *args), f'Changed dispatch path {args}')
                    total += 1
    required = {name for name in functions if name.startswith('profile_') and name in FUNCTION_ADDRESSES}
    require(required | {'dispatch_actor_update_', 'update_actor_common_', 'start_sequence_'} <= called,
            'Missing actor dispatch path')
    return total
