"""Bind the complete GRAPH extended mode selector and its switch table."""
from bind_melee_group import bind_switch_groups
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES

BASE, SIZE, PREFIX = 0x70744, 962, 48
DATA = {'__VGAGran': DATA_OFFSETS['__VGAGran']}
CALLS = {name: FUNCTION_ADDRESSES[name] for name in ('_RMAlloc_', '_RMInterrupt_', '_RMFree_')}


def bind(blob, loaded=False, base=BASE):
    return bind_switch_groups(blob, base=base, loaded=loaded,
                              tables=((0, PREFIX, None, 'set_extended_graphics_mode_'),),
                              data_targets=DATA, call_targets=CALLS, target_frame=True)
