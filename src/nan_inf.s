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
    mov edx, dword ptr [esp + 0x1c]
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [esp], eax
    mov eax, dword ptr [esp + 0x18]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [esp + 6]
    {noimm8s} and eax, 0x7ff0
    {noimm8s} cmp ax, 0x7ff0
    jne nan_inf_at_007a
    mov bl, byte ptr [esp + 7]
    mov eax, edx
    test bl, 0x80
    je nan_inf_at_0038
    lea eax, [edx + 1]
    mov byte ptr [edx], 0x2d
nan_inf_at_0038:
    xor ebx, ebx
    xor edx, edx
    mov bx, word ptr [esp + 2]
    mov dx, word ptr [esp]
    or edx, ebx
    xor ebx, ebx
    mov bx, word ptr [esp + 4]
    or edx, ebx
    mov ebx, dword ptr [esp + 6]
    and bl, 0xf
    xor bh, bh
    {noimm8s} and ebx, 0xffff
    or edx, ebx
    jne nan_inf_at_006b
    mov edx, dword ptr [__nullarea + 25408]
    jmp nan_inf_at_0071
nan_inf_at_006b:
    mov edx, dword ptr [__nullarea + 25412]
nan_inf_at_0071:
    mov dword ptr [eax], edx
    {noimm8s} mov eax, 1
    jmp nan_inf_at_007c
nan_inf_at_007a:
    xor eax, eax
nan_inf_at_007c:
    add esp, 8
    pop edx
    pop ebx
    {noimm8s} ret 0xc
ps_module_end:
