# Reconstructed strncpy module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
strncpy_:
    push ecx
    push esi
    mov esi, eax
    jmp strncpy_at_0011
strncpy_at_0006:
    mov cl, byte ptr [edx]
    test cl, cl
    je strncpy_at_0015
    inc edx
    dec ebx
    mov byte ptr [eax], cl
    inc eax
strncpy_at_0011:
    test ebx, ebx
    jne strncpy_at_0006
strncpy_at_0015:
    test ebx, ebx
    je strncpy_at_0020
    dec ebx
    mov byte ptr [eax], 0
    inc eax
    jmp strncpy_at_0015
strncpy_at_0020:
    mov eax, esi
    pop esi
    pop ecx
    ret
ps_module_end:
