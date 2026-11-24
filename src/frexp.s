# Reconstructed frexp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
frexp_:
    push eax
    push ebx
    push ecx
    push edx
    sub esp, 8
    mov eax, dword ptr [esp + 0x1c]
    mov ecx, dword ptr [esp + 0x1c]
    mov dword ptr [esp], eax
    mov eax, dword ptr [esp + 0x20]
    xor edx, edx
    mov dword ptr [esp + 4], eax
    {noimm8s} test eax, 0x7fffffff
    jne frexp_at_0027
    test ecx, ecx
    je frexp_at_005c
frexp_at_0027:
    mov edx, dword ptr [esp + 6]
    {noimm8s} and edx, 0x7ff0
    mov ebx, dword ptr [esp + 6]
    {noimm8s} and edx, 0xffff
    {noimm8s} and ebx, 0x800f
    sar edx, 4
    mov ecx, ebx
    mov word ptr [esp + 6], bx
    {noimm8s} or ecx, 0x3fe0
    {noimm8s} sub edx, 0x3fe
    mov word ptr [esp + 6], cx
frexp_at_005c:
    mov eax, dword ptr [esp + 0x24]
    fld qword ptr [esp]
    mov dword ptr [eax], edx
    add esp, 8
    pop edx
    pop ecx
    pop ebx
    pop eax
    {noimm8s} ret 0xc
ps_module_end:
