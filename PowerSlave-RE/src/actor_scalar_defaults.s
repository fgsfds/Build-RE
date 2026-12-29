# Reconstructed 2026-11-24 from PCExhumed scalar declarations and DOS consumers.
# Copyright (C) 2010-2019 EDuke32 developers and contributors.
# Copyright (C) 2019 sirlemonhead, Nuke.YKT.
# See licenses/GPL-2.0.txt and the accompanying notice.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if ACTOR_SCALAR_GROUP == 0  # anubis.c
_nAnubisDrum:
    .word 0
.endif

.if ACTOR_SCALAR_GROUP == 1  # queen.c
_QueenCount:
    .word 0
.endif

.if ACTOR_SCALAR_GROUP == 2  # queen.c
_nQHead:
    .long 0
.endif

.if ACTOR_SCALAR_GROUP == 3  # rex.c
_RexCount:
    .word 0
.endif

.if ACTOR_SCALAR_GROUP == 4  # set.c
_SetCount:
    .word 0
.endif

.if ACTOR_SCALAR_GROUP == 5  # roach.c
_RoachCount:
    .word -1
.endif

.if ACTOR_SCALAR_GROUP == 6  # spider.c
_SpiderCount:
    .word 0
.endif

.if ACTOR_SCALAR_GROUP == 7  # scorp.c
_ScorpCount:
    .word -1
.endif

.if ACTOR_SCALAR_GROUP == 8  # fish.c
_FishCount:
    .word 0
.endif

.if ACTOR_SCALAR_GROUP == 9  # mummy.c
_MummyCount:
    .word -1
.endif

ps_module_end:
