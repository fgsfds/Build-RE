# Restored 2026-11-24 from the September serial input completion diagnostic.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
serial_inputs_complete:
    .asciz "UpdateSerialInputs() done...\n"
ps_module_end:
