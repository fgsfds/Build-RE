"""Exercise linked gameplay frames and menu passes using synthetic view state."""
from struct import pack_into
from verify import require
from check_display import ENTRY, UNITS
import check_menu_entries as menu
import check_render_gameplay_frame as frame
import menu_renderer
import frame_layout


def loaded(inputs, unit, table, prefix=0):
    # Slide the entire link so that the table under test has its original
    # address. Internal branches and service displacements stay unchanged.
    # A preceding group of text helpers supplies the shared return in one
    # menu pass. Its table starts 1200 bytes into that module.
    body, writes, calls, _ = inputs
    start, size, fields, _ = UNITS[unit]
    base = table - start - prefix
    code = bytearray(body[start:start + size])
    pointers = {}
    seen = 0
    for at, (obj, target) in writes.items():
        if start <= at < start + size:
            value = target + {1: base, 2: 0x80000}[obj]
            pack_into('<I', code, at - start, value)
            if obj == 1 and at >= start + prefix:
                pointers[at - start - prefix] = value
            seen += 1
    require(seen == fields, f'Missing {unit} relocation')
    services = {name: base + ENTRY[name] for at, name in calls.items() if start + prefix <= at < start + size}
    return bytes(code[prefix:]), pointers, services


def gameplay(inputs):
    total = 0
    for name in frame_layout.PUBLICS:
        code, pointers, services = loaded(inputs, name, frame_layout.BASE)
        boundaries = frame.exercise(frame_layout.BASE, code, name, linked=services)
        frame.check_switches(frame_layout.BASE, code, pointers, boundaries, name)
        total += 65
    return total


def menus(inputs):
    trials = tuple(menu.cases())
    total = 0
    for unit, (_, size, _) in menu_renderer.PUBLICS.items():
        start = menu_renderer.TABLE_OFFSETS.get(unit, 0)
        code, pointers, services = loaded(inputs, unit, menu.TABLE, start)
        require(len(code) == size + menu_renderer.SIZE and len(pointers) == 8, f'Changed menu table {unit}')
        visited = set()
        for case in trials:
            menu.exercise(code, case, unit=unit, visited=visited, linked=services)
        required = {i for _, key, _, offset, count in menu_renderer.placements() if key == unit
                    for i in range(offset, offset + count)}
        require(required and required <= visited, f'Unvisited menu instructions in {unit}')
        total += len(trials)
    return total


def check(reference, inputs, controls):
    require(__debug__, 'Display checks require assertions')
    return dict(frames=gameplay(inputs), menus=menus(inputs))
