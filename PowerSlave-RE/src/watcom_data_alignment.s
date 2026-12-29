# Minimal zero fill between Watcom DWORD-aligned public _DATA contributions.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    .zero ((-CODE_ORG) & 3)
ps_module_end:
