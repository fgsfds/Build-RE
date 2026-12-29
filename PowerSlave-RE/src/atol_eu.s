# Reconstructed atol module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
atol_:
    push ebx
    push ecx
    push edx
atol_at_0003:
    mov dl, byte ptr [eax]
    inc dl
    {noimm8s} and edx, 0xff
    mov dl, byte ptr [edx + __IsTable]
    and dl, 2
    {noimm8s} and edx, 0xff
    je atol_at_0021
    inc eax
    jmp atol_at_0003
atol_at_0021:
    mov cl, byte ptr [eax]
    mov dl, cl
    cmp edx, 0x2b
    je atol_at_002f
    cmp edx, 0x2d
    jne atol_at_0030
atol_at_002f:
    inc eax
atol_at_0030:
    xor ebx, ebx
atol_at_0032:
    mov dl, byte ptr [eax]
    inc dl
    {noimm8s} and edx, 0xff
    mov dl, byte ptr [edx + __IsTable]
    and dl, 0x20
    {noimm8s} and edx, 0xff
    je atol_at_005c
    imul ebx, ebx, 0xa
    xor edx, edx
    mov dl, byte ptr [eax]
    add ebx, edx
    inc eax
    sub ebx, 0x30
    jmp atol_at_0032
atol_at_005c:
    xor eax, eax
    mov al, cl
    cmp eax, 0x2d
    jne atol_at_0067
    neg ebx
atol_at_0067:
    mov eax, ebx
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
