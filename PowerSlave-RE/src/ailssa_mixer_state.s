# Restored 2026-11-24 from the AILSSA mixer state setters and consumers.
# The field labels describe the original unnamed ailssa.asm contribution.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
mixer_dispatch_flags:
    .long 0
mixer_source_cursor:
    .long 0
mixer_source_end:
    .long 0
mixer_output_begin:
    .long 0
mixer_output_end:
    .long 0
mixer_fraction_step:
    .long 0
mixer_stride_floor:
    .long 0
mixer_stride_next:
    .long 0
ps_module_end:
