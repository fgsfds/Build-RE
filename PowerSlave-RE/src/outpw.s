# Reconstructed outpw module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
outpw_:
    push ebx
    mov ebx, edx
    mov edx, eax
    mov eax, ebx
    out dx, ax
    pop ebx
    ret
ps_module_end:
