# Trailing zero-initialized MACT random.c DATA contribution padding (US 12B, EU 4B).
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    .zero MACT_RANDOM_TAIL_SIZE
ps_module_end:
