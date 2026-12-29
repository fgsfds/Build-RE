# Reconstructed strcpy module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
strcpy_:
    push ecx
    push eax
strcpy_at_0002:
    mov cl, byte ptr [edx]
    mov byte ptr [eax], cl
    cmp cl, 0
    je strcpy_at_001c
    mov cl, byte ptr [edx + 1]
    add edx, 2
    mov byte ptr [eax + 1], cl
    add eax, 2
    cmp cl, 0
    jne strcpy_at_0002
strcpy_at_001c:
    pop eax
    pop ecx
    ret
ps_module_end:
