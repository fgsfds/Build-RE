# Reconstructed accss module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_access_:
    push ebx
    push ecx
    mov ebx, edx
    mov edx, eax
    xor eax, eax
    mov ah, 0x43
    int 0x21
    jb accss_at_001d
    test bl, 2
    je accss_at_001d
    test cl, 1
    je accss_at_001d
    mov al, 0
    mov ah, 6
    stc
accss_at_001d:
    sbb ecx, ecx
    mov cx, ax
    mov eax, ecx
    mov ebx, eax
    mov edx, eax
    {noimm8s} and ebx, 0xffff
    shr edx, 0x10
    mov eax, ebx
    call _dosret0_
    pop ecx
    pop ebx
    ret
ps_module_end:
