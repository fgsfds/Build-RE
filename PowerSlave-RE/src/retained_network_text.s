# Reconstructed from net.c DumpHexData_ and LocateNodes_ format/separator literals.
# RETAINED_NETWORK_TEXT_FIELD selects one verified ASCIIZ initializer.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if RETAINED_NETWORK_TEXT_FIELD == 0
network_hex_dump_dot:
    .asciz "."
.elseif RETAINED_NETWORK_TEXT_FIELD == 1
network_hex_dump_char_format:
    .asciz "%c"
.elseif RETAINED_NETWORK_TEXT_FIELD == 2
network_locate_double_newline:
    .asciz "\n\n"
.else
    .error "Unknown retained network text field"
.endif
ps_module_end:
