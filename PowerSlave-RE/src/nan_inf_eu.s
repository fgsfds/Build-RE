# Reconstructed nan_inf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__Nan_Inf_:
    push ebx
    push edx
    sub esp, 8
    mov ebx, dword ptr [esp + 0x1c]
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [esp], eax
    mov eax, dword ptr [esp + 0x18]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [esp + 6]
    {noimm8s} and eax, 0x7ff0
    {noimm8s} and eax, 0xffff
    {noimm8s} cmp eax, 0x7ff0
    jne nan_inf_at_0088
    mov edx, dword ptr [esp + 6]
    xor dl, dl
    mov eax, ebx
    and dh, 0x80
    {noimm8s} and edx, 0xffff
    je nan_inf_at_0046
    lea eax, [ebx + 1]
    mov byte ptr [ebx], 0x2d
nan_inf_at_0046:
    xor ebx, ebx
    xor edx, edx
    mov bx, word ptr [esp + 2]
    mov dx, word ptr [esp]
    or ebx, edx
    xor edx, edx
    mov dx, word ptr [esp + 4]
    or edx, ebx
    mov ebx, dword ptr [esp + 6]
    xor bh, bh
    and bl, 0xf
    {noimm8s} and ebx, 0xffff
    or edx, ebx
    jne nan_inf_at_0079
    mov edx, dword ptr [__nullarea + 24932]
    jmp nan_inf_at_007f
nan_inf_at_0079:
    mov edx, dword ptr [__nullarea + 24936]
nan_inf_at_007f:
    mov dword ptr [eax], edx
    {noimm8s} mov eax, 1
    jmp nan_inf_at_008a
nan_inf_at_0088:
    xor eax, eax
nan_inf_at_008a:
    add esp, 8
    pop edx
    pop ebx
    {noimm8s} ret 0xc
    # Regenerate zero-filled link alignment to the next 2-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 1
ps_module_end:
