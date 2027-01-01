"""Drive the linked keyboard configuration, reset, validation and input routines."""
from collections import Counter
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_MODE_32, UC_PROT_EXEC, UC_PROT_READ
from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP,
)

from check_group_input import INTRO
from group_engine_cases import call
from verify import require


def exercise_input(code, data, symbols, providers, column):
    """Use stored scan names, defaults and pointers at the offsets encoded in this image."""
    def entry(name):
        return symbols[name + '_'][column]

    def address(name):
        obj, base = providers['_' + name]
        require(obj == 2, f'Expected input DATA for {name}')
        return base

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(0, data)
    for start, size in ((entry('initialize_key_menu'), 791), (entry('collect_input'), 3097)):
        require(start >= len(data), 'Input code overlaps stored DATA')
        cpu.mem_write(start, code[start - 0x10000:start - 0x10000 + size])
        lo = start & ~4095
        cpu.mem_protect(lo, ((start + size + 4095) & ~4095) - lo, UC_PROT_READ | UC_PROT_EXEC)

    counts = Counter()
    reads = set()
    active, defaults = address('active_key_bindings'), address('default_key_bindings')
    keys, record = address('key_state'), address('local_input')
    original = bytes(cpu.mem_read(defaults, 25))
    require(original == cpu.mem_read(active, 25) and len(set(original)) == 25, 'Invalid keyboard defaults')

    # Simulate only the outer menu, formatting, drawing and device calls.
    # The game copies the selected scan to the row and then to the live table.
    def external(machine, at, size, name):
        counts[name] += 1
        result = 0
        if name == 'run_menu_loop':
            require(machine.reg_read(UC_X86_REG_EAX) == address('key_menu_selection'), 'Wrong selection')
            result = int(counts[name] == 1)
        elif name == 'presentation_input':
            result = scan
        elif name == 'getmousevalues':
            machine.mem_write(address('mouse_buttons'), pack('<h', mouse))
        elif name == 'play_sound':
            require(machine.reg_read(UC_X86_REG_EAX) == 0x9d, 'Wrong invalid binding sound')
        stack = machine.reg_read(UC_X86_REG_ESP)
        target, = unpack('<I', machine.mem_read(stack, 4))
        pop = 8 if name in ('run_menu_loop', 'draw_menu_frame') else 4
        machine.reg_write(UC_X86_REG_EAX, result)
        machine.reg_write(UC_X86_REG_ESP, stack + pop)
        machine.reg_write(UC_X86_REG_EIP, target)

    for name in ('run_menu_loop', 'format_string', 'draw_menu_frame', 'play_sound',
                 'presentation_input', 'getmousevalues', 'scale_mouse'):
        obj, offset = providers[name + '_']
        require(obj == 1, f'Expected input CODE for {name}')
        pc = offset + 0x10000
        cpu.hook_add(UC_HOOK_CODE, external, name, begin=pc, end=pc)

    call(cpu, entry('initialize_key_menu'))

    def choose(index, new_scan, accepted):
        nonlocal scan
        counts.clear()
        scan = new_scan
        expected = cpu.mem_read(active, 25)
        if accepted:
            expected[index] = scan
        cpu.mem_write(address('key_menu_selection'), pack('<I', index))
        require(call(cpu, entry('run_key_binding_menu')) == 0 and cpu.mem_read(active, 25) == expected,
                'Keyboard menu changed the wrong bindings')
        require(counts['run_menu_loop'] == 2 and counts['presentation_input'] == 1
                and counts['format_string'] == 27 and counts['play_sound'] == counts['draw_menu_frame']
                == int(not accepted), 'Unexpected keyboard dialog calls')

    def read_binding(machine, access, offset, size, value, user):
        if sampling:
            require(size == 1, 'Expected a single scan code')
            reads.add(offset - active)

    cpu.hook_add(UC_HOOK_MEM_READ, read_binding, begin=active, end=active + 24)
    samples = 0
    mouse = scan = 0
    sampling = False

    def sample(pressed=(), *, forward=0, strafe=0, turn=0, buttons=0, held=0):
        nonlocal mouse, sampling, samples
        mouse = held
        if pressed is not None:
            cpu.mem_write(keys, bytes(256))
            for key in (pressed,) if isinstance(pressed, int) else pressed:
                cpu.mem_write(keys + key, b'\x01')
        for name in ('keyboard_forward', 'keyboard_strafe', 'keyboard_turn'):
            cpu.mem_write(address(name), bytes(4))
        cpu.mem_write(record, b'\xa5' * 5)
        counts.clear()
        sampling = True
        call(cpu, entry('collect_input'))
        sampling = False
        samples += 1
        require(cpu.mem_read(record, 5) == pack('<bbbH', forward, strafe, turn, buttons)
                and counts == Counter(getmousevalues=1, scale_mouse=1),
                f'Unexpected input for keys {pressed} with mouse {held}')

    choose(0, original[1], False)
    choose(0, 0x3b, False)
    choose(0, 0x21, True)
    sample(original[0])
    sample(0x21, forward=6)
    sample(original[1], forward=-6)
    choose(8, 0x22, True)
    sample(original[8])
    sample(0x22, buttons=1)
    call(cpu, entry('reset_key_bindings'))
    require(cpu.mem_read(active, 25) == original == cpu.mem_read(defaults, 25), 'Incomplete keyboard reset')
    sample(original[0], forward=6)
    sample(original[8], buttons=1)
    sample(0x21)

    # The default strafe step and limit come from the control menu.
    sample(original[2], turn=-12)
    sample(original[3], turn=12)
    sample(original[13], strafe=18)
    sample(original[14], strafe=-18)
    sample((original[5], original[2]), strafe=18)
    sample((original[5], original[3]), strafe=-18)
    for slot, bit in ((4, 8), (6, 11), (7, 10), (8, 0), (9, 1), (10, 2),
                      (11, 3), (15, 12), (16, 4), (17, 5)):
        sample(original[slot], buttons=1 << bit)
    for slot, name, expected in ((19, 'toggled_mode', b'\x01'), (22, 'toggled_word', b'\xff\xff'),
                                 (12, 'view_adjustment', pack('<i', 100))):
        sample(original[slot])
        require(cpu.mem_read(keys + original[slot], 1) == b'\0'
                and cpu.mem_read(address(name), len(expected)) == expected, f'Wrong key effect for {name}')
    sample(original[24])
    require(cpu.mem_read(address('adjust_view_held'), 1) == b'\x01', 'Mouse look not held')
    sample()
    require(cpu.mem_read(address('adjust_view_held'), 1) == b'\0', 'Mouse look not released')

    # Two successive clicks alternate the primary and secondary bindings.
    for slot, latch in ((6, 'primary_button_latch'), (18, 'secondary_button_latch')):
        sample(held=1, buttons=1 << 11)
        require(cpu.mem_read(keys + original[slot], 1) == b'\x01'
                and cpu.mem_read(address(latch), 2) == pack('<h', 1), 'Wrong button press')
        # Let the release see the previous synthetic key press. Only
        # the collector itself may clear that scan and its latch.
        sample(None, buttons=1 << 11 if slot == 6 else 0)
        require(cpu.mem_read(keys + original[slot], 1) == b'\0'
                and cpu.mem_read(address(latch), 2) == bytes(2), 'Wrong button release')
    require(reads == set(range(25)) - {20, 21, 23}, 'Incomplete live binding coverage')
    return dict(accepted=2, rejected=2, records=samples, slots=len(reads), resets=1)


def exercise_intro(code, symbols, providers, column):
    """Run the intro with controlled timer, input, presentation and drawing services."""
    def data(name):
        obj, base = providers['_' + name]
        require(obj == 2, f'Wrong intro DATA for {name}')
        return base

    entry = symbols['show_intro_'][column]
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, 0x400000)
    cpu.mem_write(entry, code[entry - 0x10000:entry - 0x10000 + INTRO[0]])
    cpu.mem_protect(entry & ~4095, 4096, UC_PROT_READ | UC_PROT_EXEC)
    log = []
    clock = data('totalclock')

    def tick(machine, access, offset, size, value, _):
        nonlocal reads
        require(size == 4, 'Wrong timer access')
        machine.mem_write(clock, pack('<I', 70 + reads))
        reads += 1

    def service(machine, at, size, name):
        log.append(name)
        sp = machine.reg_read(UC_X86_REG_ESP)
        target, = unpack('<I', machine.mem_read(sp, 4))
        result = extra = 0
        if name == 'rotatesprite':
            registers = (UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ECX)
            extra = 32
            require(tuple(machine.reg_read(r) for r in registers) == (0, 0, 65536, 0)
                    and unpack('<8I', machine.mem_read(sp + 4, extra)) ==
                    (0x838, 0, 0, 0x92, 0, 0, width - 1, height - 1), 'Wrong intro tile or clipping')
        elif name == 'dispatch_ticks':
            require(machine.reg_read(UC_X86_REG_EAX) == 1 and reads == 1, 'Wrong intro delay')
            result = 3
        elif name == 'presentation_input':
            require(reads == 4, 'Incorrect intro wait')
            result = int(log.count(name) == 2)
        machine.reg_write(UC_X86_REG_EAX, result)
        machine.reg_write(UC_X86_REG_ESP, sp + 4 + extra)
        machine.reg_write(UC_X86_REG_EIP, target)

    cpu.hook_add(UC_HOOK_MEM_READ, tick, begin=clock, end=clock + 3)
    for name in ('presentation_reset', 'draw_animated_intro', 'draw_intro_screen',
                 'rotatesprite', 'nextpage', 'dispatch_ticks', 'presentation_input'):
        obj, offset = providers[name + '_']
        require(obj == 1, f'Wrong intro CODE for {name}')
        pc = offset + 0x10000
        cpu.hook_add(UC_HOOK_CODE, service, name, begin=pc, end=pc)
    for status, redraw, draw, width, height in (
            (0, 1, 'draw_animated_intro', 320, 200), (1, 1, 'draw_intro_screen', 640, 480),
            (1, 0, None, 800, 600)):
        reads = 0
        log.clear()
        cpu.mem_write(data('status_right_tenths'), pack('<i', status))
        cpu.mem_write(data('menu_redraw_pending'), bytes([redraw]))
        cpu.mem_write(data('presentation_width'), pack('<i', width))
        cpu.mem_write(data('presentation_height'), pack('<i', height))
        call(cpu, entry)
        start = ['presentation_reset', draw] if draw else []
        require(log == start + ['presentation_reset', 'rotatesprite', 'nextpage', 'dispatch_ticks',
                                'presentation_input', 'presentation_input'], 'Changed intro path')
    return 3
