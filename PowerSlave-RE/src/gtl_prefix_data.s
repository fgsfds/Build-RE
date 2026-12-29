# Reconstructed 2026-11-24 from the DOS XMIDI prefix storage and consumers.
.code32
.text
.globl ps_module_start, ps_module_end

.equ gtl_prefix_capacity, 128

ps_module_start:
_GTL_prefix:
    .asciz "SAMPLE"
    .zero gtl_prefix_capacity - (. - _GTL_prefix)
ps_module_end:
