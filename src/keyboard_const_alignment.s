# Reconstructed 2026-11-24 from the MACT386 keyboard CONST boundary.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
keyboard_const_tail_alignment:
    .zero ((-CODE_ORG) & 3)
ps_module_end:
