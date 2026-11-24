# Restored 2026-11-24 from live original September input format consumers.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if SEPTEMBER_INPUT_CONSTANT_FIELD == 0
net_connection_lost:
    .asciz "Player %d has lost network communication"
.elseif SEPTEMBER_INPUT_CONSTANT_FIELD == 1
net_move_number_mismatch:
    .asciz "drastically mismatched move numbers from node %d (mine=%d  theirs=%d)\n"
.elseif SEPTEMBER_INPUT_CONSTANT_FIELD == 2
net_stale_ack:
    .asciz "UpdateInputs(): Got an ACK from node %d for old move %d\n"
.else
    .error "invalid September input constant field"
.endif
ps_module_end:
