# Reconstructed min module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
min_:
    cmp eax, edx
    jl min_at_0006
    mov eax, edx
min_at_0006:
    ret
ps_module_end:
