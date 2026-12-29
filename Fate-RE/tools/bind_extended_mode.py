"""Bind both switch tables and the private GRAPH Super VGA routines."""
from bind_melee_group import bind_switch_groups
from graphics_svga import BASE, SIZE, PREFIX, BANK_ENTRY, DATA_BASE, PARTS, code_view
from verify_c_leaf import DATA_OFFSETS, FUNCTION_ADDRESSES

DATA = {
    '__VGAGran': DATA_OFFSETS['__VGAGran'],
    '__ConfigBuffer': DATA_OFFSETS['__ConfigBuffer'],
    '__SuperVGAModes': DATA_BASE,
    '__VGAPageFunc': DATA_BASE + 132,
    '__SetVGAPage': DATA_OFFSETS['_bank_selector_callback'],
    '__VGAPage': DATA_OFFSETS['_current_graphics_bank'],
    '__EgaOff': DATA_OFFSETS['_graphics_offset'],
    '__EgaSeg': DATA_OFFSETS['_graphics_selector'],
    '__Screen': DATA_OFFSETS['_pixel_address'],
}
SERVICES = {name: FUNCTION_ADDRESSES[name] for name in ('_RMAlloc_', '_RMInterrupt_', '_RMFree_')}
CALLS = SERVICES | {
    '_SuperVGAType_': FUNCTION_ADDRESSES['_SuperVGAType_'],
    '_GrInit_': FUNCTION_ADDRESSES['apply_graphics_mode_state_'],
    '_EGAReset_': FUNCTION_ADDRESSES['end_planar_drawing_'],
}


def bind(blob, loaded=False, base=BASE):
    tables = [(0, PREFIX, 962, 'SuperVGASetMode_'), (962, BANK_ENTRY - 962, 1482, '_SuperVGAInit_')]
    tables.extend((start, 0, end, name) for start, end, name, _, _ in PARTS[4:])
    return bind_switch_groups(blob, base=base, loaded=loaded, tables=tables,
                              data_targets=DATA, call_targets=CALLS,
                              target_frame=True, code_view=code_view)
