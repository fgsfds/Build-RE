"""Verify the complete plot action member, including its compiler switch."""
from bind_melee_group import bind_switch_groups
from verify_c_leaf import DATA_OFFSETS

BASE, SIZE = 0x71914, 141


def bind(blob):
    return bind_switch_groups(blob, base=BASE, loaded=False,
                              tables=((0, 16, 60, '_getplotaction_'), (60, 0, SIZE, '_setplotaction_')),
                              data_targets={'__PlotAct': DATA_OFFSETS['__PlotAct']}, call_targets={},
                              target_frame=True)
