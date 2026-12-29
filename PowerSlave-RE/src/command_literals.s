# Prefixes from bounded comparisons; EU pause label from a seven-byte copy.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if COMMAND_LITERAL_FIELD == 0
null_connection_prefix:
    .asciz "null"
.elseif COMMAND_LITERAL_FIELD == 1
modem_dial_prefix:
    .asciz "ATDT"
.elseif COMMAND_LITERAL_FIELD == 2
modem_command_prefix:
    .asciz "AT"
.elseif COMMAND_LITERAL_FIELD == 3
pause_label_eu:
    .asciz "PAUSED"
.else
    .error "Unknown command literal field"
.endif
ps_module_end:
