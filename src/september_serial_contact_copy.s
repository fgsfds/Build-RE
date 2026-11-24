# Restored 2026-11-24 as a second placement of the proved serial contact format.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
serial_contact_format_copy:
    .asciz "InitSerial(): Contact made, I'm player %d\n"
ps_module_end:
