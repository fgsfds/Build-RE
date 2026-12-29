# Reconstructed bits module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__setbits_:
    push ebx
    push ecx
    push esi
    mov esi, eax
    mov ecx, edx
    {noimm8s} mov ebx, 0x20
    xor edx, edx
    call memset_
    jmp bits_at_0034
bits_at_0015:
    xor eax, eax
    mov al, dl
    sar eax, 3
    and dl, 7
    {noimm8s} and edx, 0xff
    mov dl, byte ptr [edx + __Bits]
    mov dh, byte ptr [esi + eax]
    or dh, dl
    inc ecx
    mov byte ptr [esi + eax], dh
bits_at_0034:
    mov dl, byte ptr [ecx]
    test dl, dl
    jne bits_at_0015
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
