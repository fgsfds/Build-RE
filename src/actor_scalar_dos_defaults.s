# Reconstructed 2026-11-24 from PCExhumed scalar declarations and DOS consumers.
# Copyright (C) 2010-2019 EDuke32 developers and contributors.
# Copyright (C) 2019 sirlemonhead, Nuke.YKT.
# See licenses/GPL-2.0.txt and the accompanying notice.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if ACTOR_SCALAR_DOS_GROUP == 0  # anubis.c
_AnubisCount:
    .word -1  # DOS initializer. Published initializer is 0.
.endif

.if ACTOR_SCALAR_DOS_GROUP == 1  # lion.c
_LionCount:
    .word -1  # DOS initializer. Published initializer is 0.
.endif

ps_module_end:
