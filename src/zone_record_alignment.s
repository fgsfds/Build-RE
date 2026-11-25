# Minimal DWORD fill omitted between archived zone.c CONST records.
# Relative record extent737 followed by record origin740; no copied payload.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    .zero ((-CODE_ORG) & 3)
ps_module_end:
