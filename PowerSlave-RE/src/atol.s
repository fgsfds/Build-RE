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
    test byte ptr [edx + __IsTable], 2
    je atol_at_0019
    inc eax
    jmp atol_at_0003
atol_at_0019:
    mov cl, byte ptr [eax]
    cmp cl, 0x2b
    je atol_at_0025
    cmp cl, 0x2d
    jne atol_at_0026
atol_at_0025:
    inc eax
atol_at_0026:
    xor ebx, ebx
atol_at_0028:
    mov dl, byte ptr [eax]
    inc dl
    {noimm8s} and edx, 0xff
    test byte ptr [edx + __IsTable], 0x20
    je atol_at_004a
    imul ebx, ebx, 0xa
    xor edx, edx
    mov dl, byte ptr [eax]
    add ebx, edx
    inc eax
    sub ebx, 0x30
    jmp atol_at_0028
atol_at_004a:
    cmp cl, 0x2d
    jne atol_at_0051
    neg ebx
atol_at_0051:
    mov eax, ebx
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
