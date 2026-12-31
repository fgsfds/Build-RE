"""Execute complete linked inventory and movement contexts at their linked displacements."""
from struct import pack_into

from check_panel import TARGETS, UNITS
from verify import require
import check_inventory_panel as inventory
import check_sprite_path_motion as motion


BASE = 0x30000
SERVICES = {name: BASE + address for name, address in TARGETS.items()}


def check(reference, inputs, controls):
    require(__debug__ and inventory.DS == motion.DS, 'Panel executions require assertions and a common data base')
    raw, writes, entries = inputs
    body = bytearray(raw)
    for site, value in writes.items():
        pack_into('<I', body, site, value + inventory.DS)
    panel = tuple(SERVICES[k + '_'] for k in ('draw_tile', 'absolute_int', 'play_sound', 'select_item'))
    paths = dict(random=SERVICES['random_value_'], angle=SERVICES['getangle_'], clip=SERVICES['clipmove_'],
                 change=SERVICES['change_sprite_sector_'], absolute=SERVICES['absolute_long_'],
                 visibility=SERVICES['cansee_'], update=SERVICES['updatesector_'])
    inventory_cases = tuple(inventory.cases())
    for unit in UNITS[:6]:
        start, size = entries[unit]
        for case in inventory_cases:
            inventory.exercise(BASE + start, body[start:start+size], None, services=panel, **case)
    original = motion.linked_body(reference.read_bytes())
    path_cases = motion.cases()
    for case in path_cases:
        expected = motion.exercise(original, case)
        for unit in ('pathmove', 'mvlimit', 'mvprobe', 'mvturn'):
            start, size = entries[unit]
            observed = motion.exercise(bytes(body[start:start+size]), case, BASE + start, services=paths)
            difference = motion.first_difference(expected, observed)
            require(difference is None, f"{unit} {case['name']} changed {difference}")
    return dict(inventory=len(inventory_cases) * 6, motion=len(path_cases) * 4)
