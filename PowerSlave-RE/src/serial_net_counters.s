# Restored 2026-11-24 from the original 16-bit game counter operands.
# Each assembly instance emits one field.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if SERIAL_NET_COUNTER_FIELD == 0
serial_no_response_count:
    .short 0
.elseif SERIAL_NET_COUNTER_FIELD == 1
network_receive_retry_count:
    .short 0
.else
    .error "invalid serial/net counter field"
.endif
ps_module_end:
