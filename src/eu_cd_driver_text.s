# Restored 2026-11-24 from the EU CD driver failure path.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
no_mscdex_driver_message:
    .asciz "No MSCDEX driver installed!\n"
ps_module_end:
