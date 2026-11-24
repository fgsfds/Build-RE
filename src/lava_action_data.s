# Reconstructed from the nine PCExhumed lavadude.c actionSeq records.
# Copyright (C) 2010-2019 EDuke32 developers and contributors.
# Copyright (C) 2019 sirlemonhead, Nuke.YKT.
# GPL version 2; see docs/LAVA-ACTION-NOTICE.txt and licenses/GPL-2.0.txt.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_ActionSeq:
    .word 0, 1    # Action 0: relative sequence, plot flags.
    .word 0, 1    # Action 1.
    .word 1, 0    # Action 2.
    .word 10, 0   # Action 3.
    .word 19, 0   # Action 4.
    .word 28, 1   # Action 5.
    .word 29, 1   # Action 6.
    .word 33, 0   # Action 7.
    .word 42, 1   # Action 8.
ps_module_end:
