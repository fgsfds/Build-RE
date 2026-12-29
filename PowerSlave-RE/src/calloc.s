# Reconstructed calloc module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
calloc_:
    push ebx
    imul eax, edx
    mov ebx, eax
    call _nmalloc_
    test eax, eax
    je calloc_at_0016
    xor edx, edx
    call memset_
calloc_at_0016:
    pop ebx
    ret
ps_module_end:
