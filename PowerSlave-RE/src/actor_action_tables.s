# Reconstructed 2026-11-24 from the PCExhumed actionSeq initializers.
# Copyright (C) 2010-2019 EDuke32 developers and contributors.
# Copyright (C) 2019 sirlemonhead, Nuke.YKT.
# See licenses/GPL-2.0.txt and the accompanying notice.
# Each record contains a signed relative sequence offset and signed plot flags.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if ACTOR_ACTION_GROUP == 0
_ActionSeq:
    .word 0, 0  # Action 0.
    .word 8, 0  # Action 1.
    .word 16, 0  # Action 2.
    .word 24, 0  # Action 3.
    .word 32, 0  # Action 4.
    .word -1, 0  # Action 5.
    .word 46, 1  # Action 6.
    .word 46, 1  # Action 7.
    .word 47, 1  # Action 8.
    .word 49, 1  # Action 9.
    .word 49, 1  # Action 10.
    .word 40, 1  # Action 11.
    .word 42, 1  # Action 12.
    .word 41, 1  # Action 13.
    .word 43, 1  # Action 14.
.endif

.if ACTOR_ACTION_GROUP == 1
_ActionSeq:
    .word 0, 0  # Action 0.
    .word 0, 0  # Action 1.
    .word 9, 0  # Action 2.
    .word 36, 0  # Action 3.
    .word 18, 0  # Action 4.
    .word 27, 0  # Action 5.
    .word 45, 0  # Action 6.
    .word 45, 0  # Action 7.
    .word 54, 1  # Action 8.
    .word 53, 1  # Action 9.
    .word 55, 1  # Action 10.
_HeadSeq:
    .word 56, 1  # Action 0.
    .word 65, 0  # Action 1.
    .word 65, 0  # Action 2.
    .word 65, 0  # Action 3.
    .word 65, 0  # Action 4.
    .word 65, 0  # Action 5.
    .word 74, 0  # Action 6.
    .word 82, 0  # Action 7.
    .word 90, 0  # Action 8.
_EggSeq:
    .word 19, 1  # Action 0.
    .word 18, 1  # Action 1.
    .word 0, 0  # Action 2.
    .word 9, 0  # Action 3.
    .word 23, 1  # Action 4.
.endif

.if ACTOR_ACTION_GROUP == 2
_ActionSeq:
    .word 54, 1  # Action 0.
    .word 18, 0  # Action 1.
    .word 0, 0  # Action 2.
    .word 10, 0  # Action 3.
    .word 44, 0  # Action 4.
    .word 18, 0  # Action 5.
    .word 26, 0  # Action 6.
    .word 34, 0  # Action 7.
    .word 8, 1  # Action 8.
    .word 9, 1  # Action 9.
    .word 52, 1  # Action 10.
    .word 53, 1  # Action 11.
.endif

ps_module_end:
