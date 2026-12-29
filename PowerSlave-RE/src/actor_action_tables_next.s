# Reconstructed 2026-11-24 from the PCExhumed actionSeq initializers.
# Copyright (C) 2010-2019 EDuke32 developers and contributors.
# Copyright (C) 2019 sirlemonhead, Nuke.YKT.
# See licenses/GPL-2.0.txt and the accompanying notice.
# Each record contains a signed relative sequence offset and signed plot flags.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if ACTOR_ACTION_NEXT_GROUP == 0  # rex.c
_ActionSeq:
    .word 29, 0  # Action 0.
    .word 0, 0  # Action 1.
    .word 0, 0  # Action 2.
    .word 37, 0  # Action 3.
    .word 9, 0  # Action 4.
    .word 18, 0  # Action 5.
    .word 27, 1  # Action 6.
    .word 28, 1  # Action 7.
.endif

.if ACTOR_ACTION_NEXT_GROUP == 1  # set.c
_ActionSeq:
    .word 0, 0  # Action 0.
    .word 77, 1  # Action 1.
    .word 78, 1  # Action 2.
    .word 0, 0  # Action 3.
    .word 9, 0  # Action 4.
    .word 63, 0  # Action 5.
    .word 45, 0  # Action 6.
    .word 18, 0  # Action 7.
    .word 27, 0  # Action 8.
    .word 36, 0  # Action 9.
    .word 72, 1  # Action 10.
    .word 74, 1  # Action 11.
.endif

.if ACTOR_ACTION_NEXT_GROUP == 2  # roach.c
_ActionSeq:
    .word 24, 0  # Action 0.
    .word 0, 0  # Action 1.
    .word 0, 0  # Action 2.
    .word 16, 0  # Action 3.
    .word 8, 0  # Action 4.
    .word 32, 1  # Action 5.
    .word 42, 1  # Action 6.
.endif

.if ACTOR_ACTION_NEXT_GROUP == 3  # wasp.c
_ActionSeq:
    .word 0, 0  # Action 0.
    .word 0, 0  # Action 1.
    .word 9, 0  # Action 2.
    .word 18, 0  # Action 3.
    .word 27, 1  # Action 4.
    .word 28, 1  # Action 5.
    .word 29, 1  # Action 6.
.endif

.if ACTOR_ACTION_NEXT_GROUP == 4  # spider.c
_ActionSeq:
    .word 16, 0  # Action 0.
    .word 8, 0  # Action 1.
    .word 32, 0  # Action 2.
    .word 24, 0  # Action 3.
    .word 0, 0  # Action 4.
    .word 40, 1  # Action 5.
    .word 41, 1  # Action 6.
.endif

.if ACTOR_ACTION_NEXT_GROUP == 5  # rat.c
_ActionSeq:
    .word 0, 1  # Action 0.
    .word 1, 0  # Action 1.
    .word 1, 0  # Action 2.
    .word 9, 1  # Action 3.
    .word 0, 1  # Action 4.
.endif

.if ACTOR_ACTION_NEXT_GROUP == 6  # scorp.c
_ActionSeq:
    .word 0, 0  # Action 0.
    .word 8, 0  # Action 1.
    .word 29, 0  # Action 2.
    .word 19, 0  # Action 3.
    .word 45, 1  # Action 4.
    .word 46, 1  # Action 5.
    .word 47, 1  # Action 6.
    .word 48, 1  # Action 7.
    .word 50, 1  # Action 8.
    .word 53, 1  # Action 9.
.endif

.if ACTOR_ACTION_NEXT_GROUP == 7  # fish.c
_ActionSeq:
    .word 8, 0  # Action 0.
    .word 8, 0  # Action 1.
    .word 0, 0  # Action 2.
    .word 24, 0  # Action 3.
    .word 8, 0  # Action 4.
    .word 32, 1  # Action 5.
    .word 33, 1  # Action 6.
    .word 34, 1  # Action 7.
    .word 35, 1  # Action 8.
    .word 39, 1  # Action 9.
.endif

.if ACTOR_ACTION_NEXT_GROUP == 8  # mummy.c
_ActionSeq:
    .word 8, 0  # Action 0.
    .word 0, 0  # Action 1.
    .word 16, 0  # Action 2.
    .word 24, 0  # Action 3.
    .word 32, 1  # Action 4.
    .word 40, 1  # Action 5.
    .word 48, 1  # Action 6.
    .word 50, 0  # Action 7.
.endif

ps_module_end:
