# Reconstructed math2err module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__math1err_:
    push ebx
    mov ebx, edx
    call __math2err_
    pop ebx
    ret
__math2err_:
    push ebp
    mov ebp, esp
    push ecx
    push esi
    sub esp, 0x20
    mov ecx, eax
    mov eax, dword ptr [edx]
    mov dword ptr [ebp - 0x20], eax
    mov eax, dword ptr [edx + 4]
    mov dword ptr [ebp - 0x1c], eax
    mov eax, dword ptr [ebx]
    mov dword ptr [ebp - 0x18], eax
    mov eax, dword ptr [ebx + 4]
    mov dword ptr [ebp - 0x14], eax
    test cl, 0x40
    je math2err_at_0036
    {noimm8s} mov esi, 1
    jmp math2err_at_0070
math2err_at_0036:
    test cl, 0x80
    je math2err_at_0042
    {noimm8s} mov esi, 2
    jmp math2err_at_0070
math2err_at_0042:
    test ch, 1
    je math2err_at_004e
    {noimm8s} mov esi, 3
    jmp math2err_at_0070
math2err_at_004e:
    test ch, 8
    je math2err_at_005a
    {noimm8s} mov esi, 4
    jmp math2err_at_0070
math2err_at_005a:
    test ch, 2
    je math2err_at_0066
    {noimm8s} mov esi, 6
    jmp math2err_at_0070
math2err_at_0066:
    test ch, 4
    je math2err_at_0070
    {noimm8s} mov esi, 5
math2err_at_0070:
    mov eax, ecx
    and eax, 0x1f
    mov eax, dword ptr [eax*4 + _MaxPrec]
    mov dword ptr [ebp - 0x28], esi
    mov dword ptr [ebp - 0x24], eax
    test ch, 0x10
    je math2err_at_0094
    fld qword ptr [__HugeValue]
    fchs
    fstp qword ptr [ebp - 0x10]
    jmp math2err_at_00d6
math2err_at_0094:
    test ch, 0x20
    je math2err_at_00a3
    xor ecx, ecx
    mov dword ptr [ebp - 0x10], ecx
    mov dword ptr [ebp - 0xc], ecx
    jmp math2err_at_00d6
math2err_at_00a3:
    test ch, 0x40
    je math2err_at_00b7
    xor edx, edx
    {noimm8s} mov ebx, 0x3ff00000
    mov dword ptr [ebp - 0x10], edx
    mov dword ptr [ebp - 0xc], ebx
    jmp math2err_at_00d6
math2err_at_00b7:
    test ch, 0x80
    je math2err_at_00cb
    mov eax, dword ptr [__HugeValue]
    mov dword ptr [ebp - 0x10], eax
    mov eax, dword ptr [__HugeValue + 4]
    jmp math2err_at_00d3
math2err_at_00cb:
    mov eax, dword ptr [ebx]
    mov dword ptr [ebp - 0x10], eax
    mov eax, dword ptr [ebx + 4]
math2err_at_00d3:
    mov dword ptr [ebp - 0xc], eax
math2err_at_00d6:
    lea eax, [ebp - 0x28]
    call _matherr_
    lea esp, [ebp - 8]
    pop esi
    pop ecx
    pop ebp
    ret
ps_module_end:
