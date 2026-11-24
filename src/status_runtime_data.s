# Reconstructed 2026-11-24 from the original status consumers and published defaults.
# Copyright (C) 2010-2019 EDuke32 developers and contributors.
# Copyright (C) 2019 sirlemonhead, Nuke.YKT.
# See licenses/GPL-2.0.txt and the accompanying notice.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if STATUS_RUNTIME_GROUP == 0
_ammodelay:
    .word 3  # ammo display update delay.
.endif

.if STATUS_RUNTIME_GROUP == 1
_nCounterBullet:
    .word -1  # bullet identity in ammo counter.
.endif

.if STATUS_RUNTIME_GROUP == 2
_message_timer:
    .word 0  # message lifetime.
.endif

.if STATUS_RUNTIME_GROUP == 3
_nAnimsFree:
    .word 0  # free status animation count.
_airpages:
    .word 0  # air display page count.
.endif

.if STATUS_RUNTIME_GROUP == 4
status_previous_score:
    .fill 8, 2, 0
status_score_deadline:
    .fill 8, 4, 0
.endif
ps_module_end:
