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
    test byte ptr [edx + __IsTable], 2
    je atoi_at_0019
    inc eax
    jmp atoi_at_0003
atoi_at_0019:
    mov cl, byte ptr [eax]
    cmp cl, 0x2b
    je atoi_at_0025
    cmp cl, 0x2d
    jne atoi_at_0026
atoi_at_0025:
    inc eax
atoi_at_0026:
    xor ebx, ebx
atoi_at_0028:
    mov dl, byte ptr [eax]
    inc dl
    {noimm8s} and edx, 0xff
    test byte ptr [edx + __IsTable], 0x20
    je atoi_at_004a
    imul ebx, ebx, 0xa
    xor edx, edx
    mov dl, byte ptr [eax]
    add ebx, edx
    inc eax
    sub ebx, 0x30
    jmp atoi_at_0028
atoi_at_004a:
    cmp cl, 0x2d
    jne atoi_at_0051
    neg ebx
atoi_at_0051:
    mov eax, ebx
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
