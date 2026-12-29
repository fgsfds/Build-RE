# Reconstructed memcpy module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
memcpy_:
    push ecx
    push esi
    push edi
    mov edi, eax
    mov esi, edx
    mov ecx, ebx
    push es
    mov eax, ds
    mov es, eax
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    pop es
    mov eax, edi
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
