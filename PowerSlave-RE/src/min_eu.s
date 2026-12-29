# Reconstructed min module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
min_:
    cmp eax, edx
    jge min_at_0005
    ret
min_at_0005:
    mov eax, edx
    ret
ps_module_end:
