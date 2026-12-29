# Reconstructed strtok module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
strtok_:
    push ebx
    push ecx
    sub esp, 0x20
    mov ebx, eax
    test eax, eax
    jne strtok_at_0019
    mov ebx, dword ptr [_nexttok]
    test ebx, ebx
    {disp32} je strtok_at_008f
strtok_at_0019:
    mov eax, esp
    call __setbits_
    jmp strtok_at_0042
strtok_at_0022:
    mov edx, eax
    shr edx, 3
    xor ecx, ecx
    mov cl, byte ptr [esp + edx]
    mov edx, eax
    and edx, 7
    mov dl, byte ptr [edx + __Bits]
    {noimm8s} and edx, 0xff
    test ecx, edx
    je strtok_at_004a
    inc ebx
strtok_at_0042:
    xor eax, eax
    mov al, byte ptr [ebx]
    test eax, eax
    jne strtok_at_0022
strtok_at_004a:
    test eax, eax
    je strtok_at_008f
    mov eax, ebx
    jmp strtok_at_007f
strtok_at_0052:
    mov ecx, edx
    shr ecx, 3
    mov cl, byte ptr [esp + ecx]
    and edx, 7
    {noimm8s} and ecx, 0xff
    mov dl, byte ptr [edx + __Bits]
    {noimm8s} and edx, 0xff
    test ecx, edx
    je strtok_at_007e
    mov byte ptr [eax], 0
    inc eax
    mov dword ptr [_nexttok], eax
    jmp strtok_at_008d
strtok_at_007e:
    inc eax
strtok_at_007f:
    xor edx, edx
    mov dl, byte ptr [eax]
    test edx, edx
    jne strtok_at_0052
    mov dword ptr [_nexttok], edx
strtok_at_008d:
    mov eax, ebx
strtok_at_008f:
    add esp, 0x20
    pop ecx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
