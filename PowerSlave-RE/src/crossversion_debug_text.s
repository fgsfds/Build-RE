# Reconstructed 2026-11-24 from the corresponding DOS DebugOut arguments.
# CROSSVERSION_DEBUG_FIELD selects one verified ASCIIZ initializer.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if CROSSVERSION_DEBUG_FIELD == 0
network_hex_dump_newline:
    .asciz "\n"
.endif

.if CROSSVERSION_DEBUG_FIELD == 1
network_hex_dump_byte_format:
    .asciz "%02x"
.endif

.if CROSSVERSION_DEBUG_FIELD == 2
serial_register_set_bit:
    .asciz "1"
.endif

.if CROSSVERSION_DEBUG_FIELD == 3
serial_register_clear_bit:
    .asciz "0"
.endif

.if CROSSVERSION_DEBUG_FIELD == 4
serial_register_dump_newline:
    .asciz "\n"
.endif

ps_module_end:
