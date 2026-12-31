"""Execute the three linked player entries and their original fall-through path in isolation."""
from hashlib import sha256
from struct import pack, pack_into, unpack_from

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn.x86_const import UC_X86_REG_EIP

from check_players import BASE, DS, ENTRY, HELPERS, NATIVE_DS, PHASES, RANGES, START, require
from check_player_interaction import ADDR, FRAME, REG, state
from le_fixups import read_le_fixups

STOP = FRAME + 0x500
ORIGINAL = {name: DS + pos for phase in PHASES.values() for name, pos in phase.DATA.items()}
ORIGINAL['_randomseed'] = 0x307e78
SERVICES = {name: pos for phase in PHASES.values() for name, pos in phase.FUNCTIONS.items()}
REAL = {'krand_', 'absolute_long_'}
STACK = {'neartag_': 7, 'horizontal_clip_': 6, 'play_positioned_sound_': 2}


def scenarios():
    for player in range(16):
        for index, buttons in enumerate((0, 0x1000, 0x400, 0x1430)):
            yield dict(player=player, buttons=buttons, event=(0x567 if player & 1 else 0x568),
                       query_sector=1, query_wall=1, query_sprite=2, tile=(0x3aa if player & 2 else 0x567),
                       vertical=({'tag': 4, 'floor_hit': 0x4000, 'water_timer': -3} if index == 1 else {}))


def initialize(case, index):
    regs, initial, frame, *_ = state(case)
    # The demo packs the floor and ceiling fields into one five-dword
    # group. Only three fields in the group occur in these phases.
    lookup = {v: k for k, v in ORIGINAL.items()}
    values = {lookup[ADDR[k]]: bytes(v) for k, v in initial.items() if k != 'range'}
    for offset in (0, 12, 16):
        values[lookup[ADDR['range']+offset]] = bytes(initial['range'][offset:offset+4])
    keys = bytearray(256)
    keys[1:4] = bytes(((index >> 1) & 1, (index >> 2) & 1, index & 1))
    stock = (0, index % 3, 0, 0, 0, 0, 0, 0)
    values.update(_weapon_key_state=bytes(keys), _weapon_primary_key=b'\1',
                  _weapon_secondary_key=b'\2', _weapon_charge_key=b'\3',
                  _weapon_primary_stock=pack('<8h', *stock), _weapon_alternate_stock=bytes(16))
    for key, value in (('selected', 1), ('action', 0x357), ('motion_disabled', 0),
                       ('status_flag', 1), ('charge', 0x300), ('effect_speed', 9)):
        values['_weapon_' + key] = pack('<H', value)
    return regs, values, bytes(frame)


def install(machine, reference, pointers, trial):
    if trial is None:
        for address, size, _ in RANGES + list(HELPERS.values()):
            body = bytearray(reference[address+0x25600:address+0x25600+size])
            for at, value in pointers.between(address, address+size):
                pack_into('<I', body, at-address, value)
            machine.mem_write(address, bytes(body))
        return ORIGINAL, SERVICES, [address for address, _, _ in RANGES]
    image, writes, symbols, functions = trial
    body = bytearray(image)
    for at, target in writes.items():
        pack_into('<I', body, at, NATIVE_DS + target)
    machine.mem_write(BASE, bytes(body))
    return ({name: NATIVE_DS + pos for name, pos in symbols.items()},
            {name: BASE + functions[name] for name in SERVICES},
            [BASE + START[name] + phase.SECTIONS[0][1] for name, phase in PHASES.items()])


def replay(reference, pointers, trial, case, initial):
    m = Uc(UC_ARCH_X86, UC_MODE_32)
    m.mem_map(BASE, 0x400000 - BASE)
    data, services, bodies = install(m, reference, pointers, trial)
    regs, values, frame = initial
    player = case['player']
    for name, value in values.items():
        m.mem_write(data[name], value)
    for name, value in regs.items():
        m.reg_write(REG[name], value)
    m.mem_write(FRAME, frame + b'\x93' * 48)
    if trial is not None:
        m.reg_write(REG['ebx'], unpack_from('<I', frame, 20)[0])
        m.reg_write(REG['edx'], unpack_from('<I', frame, 24)[0])
        m.reg_write(REG['esp'], FRAME + 44)
        m.mem_write(FRAME + 44, pack('<I', STOP))
    before = {key: m.reg_read(REG[key]) for key in ('ebx', 'esi', 'edi', 'ebp')}
    callbacks = {pc: name for name, pc in services.items()}
    calls, steps, starts = [], [], []
    phase = -1

    def read(at):
        return unpack_from('<I', m.mem_read(at, 4))[0]

    def hook(cpu, pc, size, unused):
        nonlocal phase
        sp = cpu.reg_read(REG['esp'])
        if pc in bodies:
            phase = bodies.index(pc)
            starts.append(phase)
            require(sp == FRAME and cpu.reg_read(REG['esi']) == regs['esi'] and
                    cpu.mem_read(FRAME + 24, 4) == frame[24:28], 'Changed player, stack or input')
            if phase == 1:
                require(cpu.mem_read(FRAME + 20, 4) == frame[20:24], 'Lost event at wall use')
        if phase >= 0 and 0 <= pc - bodies[phase] < RANGES[phase][1]:
            steps.append(RANGES[phase][0] + pc - bodies[phase])
        if pc not in callbacks:
            return
        name = callbacks[pc]
        calls.append(name)
        if name in REAL:
            return
        # Observe the actual pointer arguments and write through them. A
        # different sector, player or wall address must fail this check.
        if name == 'setsprite_' and player in (0, 15):
            # Moving the sprite can change the following ceiling check.
            cpu.mem_write(data['_horizontal_ceiling_z'], pack('<i', 40000))
        elif name == 'neartag_':
            for i, field in enumerate(('sector', 'wall', 'sprite')):
                target = read(sp + 8 + i*4)
                require(target == data['_activation_near_' + field], 'Changed query output')
                cpu.mem_write(target, pack('<h', case['query_' + field]))
            require(read(sp + 20) == data['_use_near_distance'], 'Changed distance output')
            cpu.mem_write(read(sp + 20), pack('<i', 32))
        elif name == 'horizontal_clip_':
            for reg, field, width in (('eax', 'x', 4), ('edx', 'y', 4), ('ebx', 'z', 4), ('ecx', 'sector', 2)):
                require(cpu.reg_read(REG[reg]) == data['_horizontal_' + field] + width*player,
                        'Changed clip argument')
            cpu.mem_write(data['_horizontal_z'] + 4*player, pack('<i', 46000))
        elif name == 'play_positioned_sound_':
            # Activation passes the wall or sprite point in the frame.
            # Damage, water and healing pass this player's coordinates.
            if cpu.reg_read(REG['eax']) == data['_activation_sound']:
                xy = FRAME + 4, FRAME
            else:
                xy = data['_horizontal_x'] + 4*player, data['_horizontal_y'] + 4*player
            require((cpu.reg_read(REG['ecx']), read(sp + 4)) == xy, 'Changed sound coordinates')
        elif name == 'adjust_player_status_':
            cpu.reg_write(REG['eax'], 73)
        cpu.reg_write(REG['esp'], sp + 4 + 4 * STACK.get(name, 0))
        cpu.reg_write(UC_X86_REG_EIP, read(sp))

    m.hook_add(UC_HOOK_CODE, hook)
    end = STOP if trial is not None else bodies[2] + RANGES[2][1]
    m.emu_start(BASE + ENTRY if trial is not None else bodies[0], end, count=20000)
    require(m.reg_read(UC_X86_REG_EIP) == end and starts == [0, 1, 2], 'Incomplete player frame')
    require(m.reg_read(REG['esp']) == FRAME + (48 if trial is not None else 0), 'Wrong stack at exit')
    if trial is not None:
        require(all(m.reg_read(REG[r]) == value for r, value in before.items()), 'Changed saved register')
    require(m.mem_read(FRAME + 48, 28) == b'\x93' * 28 and
            m.mem_read(data['_weapon_previous_buttons']+2*player, 2) == frame[24:26],
            'Damaged stack guard or wrong final buttons')
    state_hash = sha256()
    for name, value in values.items():
        state_hash.update(m.mem_read(data[name], len(value)))
    return steps, calls, state_hash.hexdigest()


def check(reference, trial):
    demo = reference.read_bytes()
    pointers = read_le_fixups(demo)['pointers']
    sites, seen, total = set(), set(), 0
    for index, case in enumerate(scenarios()):
        initial = initialize(case, index)
        expected = replay(demo, pointers, None, case, initial)
        require(replay(demo, pointers, trial, case, initial) == expected, f'Player case {index}')
        sites.update(expected[0])
        seen.update(expected[1])
        total += 1
    require(total == 64 and len(sites) == 456 and seen == set(SERVICES), 'Changed player case coverage')
    return dict(frames=total, instructions=len(sites), services=sorted(seen))
