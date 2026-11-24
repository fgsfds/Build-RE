# Reconstructed atoi module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
atoi_:
    push ebx
    push ecx
    push edx
atoi_at_0003:
    mov dl, byte ptr [eax]
    inc dl
    {noimm8s} and edx, 0xff
    mov dl, byte ptr [edx + __IsTable]
    and dl, 2
    {noimm8s} and edx, 0xff
    je atoi_at_0021
    inc eax
    jmp atoi_at_0003
atoi_at_0021:
    mov cl, byte ptr [eax]
    mov dl, cl
    cmp edx, 0x2b
    je atoi_at_002f
    cmp edx, 0x2d
    jne atoi_at_0030
atoi_at_002f:
    inc eax
atoi_at_0030:
    xor ebx, ebx
atoi_at_0032:
    mov dl, byte ptr [eax]
    inc dl
    {noimm8s} and edx, 0xff
    mov dl, byte ptr [edx + __IsTable]
    and dl, 0x20
    {noimm8s} and edx, 0xff
    je atoi_at_005c
    imul ebx, ebx, 0xa
    xor edx, edx
    mov dl, byte ptr [eax]
    add ebx, edx
    inc eax
    sub ebx, 0x30
    jmp atoi_at_0032
atoi_at_005c:
    xor eax, eax
    mov al, cl
    cmp eax, 0x2d
    jne atoi_at_0067
    neg ebx
atoi_at_0067:
    mov eax, ebx
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
