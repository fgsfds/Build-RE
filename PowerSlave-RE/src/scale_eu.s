# Reconstructed scale module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_Scale_:
    push ebp
    mov ebp, esp
    push ebx
    push ecx
    push edx
    push esi
    mov ecx, dword ptr [ebp + 0x10]
    mov ebx, dword ptr [ebp + 0x14]
    cmp eax, ecx
    je scale_at_0026
    mov edx, ecx
    sub edx, eax
    push edx
    mov edx, dword ptr [ebp + 0xc]
    push edx
    mov esi, dword ptr [ebp + 8]
    push esi
    call _Scale10V_
    fstp qword ptr [ebp + 8]
scale_at_0026:
    lea eax, [ebp + 8]
    mov edx, ebx
    call __Rnd2Int
    mov edx, ebx
    mov eax, ecx
    call __CmpBigInt
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop ebp
    {noimm8s} ret 0x10
_Scale10V_:
    push eax
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 8
    mov ecx, dword ptr [esp + 0x28]
    fld qword ptr [esp + 0x20]
    fcomp qword ptr [__HugeValue + 8]
    fnstsw ax
    sahf
    jne scale_at_006c
    mov eax, dword ptr [__HugeValue + 24]
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [__HugeValue + 28]
    jmp scale_at_0089
scale_at_006c:
    fld qword ptr [esp + 0x20]
    fcomp qword ptr [__HugeValue + 16]
    fnstsw ax
    sahf
    jne scale_at_008d
    mov eax, dword ptr [__HugeValue + 32]
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [__HugeValue + 36]
scale_at_0089:
    mov dword ptr [esp + 0x24], eax
scale_at_008d:
    {noimm8s} mov eax, OFFSET FLAT:__BigPow10Table
    test ecx, ecx
    jge scale_at_00d0
    mov edx, ecx
    neg edx
    {noimm8s} cmp edx, 0x134
    jle scale_at_00ee
    fld qword ptr [esp + 0x20]
    test byte ptr [___chipbug], 1
    je scale_at_00c2
    push dword ptr [__BigPow10Table + 6]
    push dword ptr [__BigPow10Table + 2]
    call __fdiv_m64
    jmp scale_at_00c8
scale_at_00c2:
    fdiv qword ptr [__BigPow10Table + 2]
scale_at_00c8:
    {noimm8s} sub edx, 0xd8
    jmp scale_at_00ea
scale_at_00d0:
    mov edx, ecx
    {noimm8s} cmp ecx, 0x134
    jle scale_at_00ee
    fld qword ptr [esp + 0x20]
    fmul qword ptr [__BigPow10Table + 2]
    lea edx, [ecx - 0xd8]
scale_at_00ea:
    fstp qword ptr [esp + 0x20]
scale_at_00ee:
    xor ebx, ebx
    {noimm8s} mov esi, 0x3ff00000
    mov dword ptr [esp], ebx
    mov dword ptr [esp + 4], esi
scale_at_00fc:
    movsx ebx, word ptr [eax]
    cmp edx, ebx
    jl scale_at_010e
    fld qword ptr [esp]
    fmul qword ptr [eax + 2]
    sub edx, ebx
    fstp qword ptr [esp]
scale_at_010e:
    test edx, edx
    je scale_at_011f
    movsx ebx, word ptr [eax]
    cmp ebx, 1
    je scale_at_00fc
    add eax, 0xa
    jmp scale_at_00fc
scale_at_011f:
    test ecx, ecx
    jge scale_at_0144
    fld qword ptr [esp + 0x20]
    test byte ptr [___chipbug], 1
    je scale_at_013f
    push dword ptr [esp + 4]
    push dword ptr [esp + 4]
    call __fdiv_m64
    jmp scale_at_014b
scale_at_013f:
    fdiv qword ptr [esp]
    jmp scale_at_014b
scale_at_0144:
    fld qword ptr [esp + 0x20]
    fmul qword ptr [esp]
scale_at_014b:
    fstp qword ptr [esp + 0x20]
    fld qword ptr [esp + 0x20]
    add esp, 8
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop eax
    {noimm8s} ret 0xc
ps_module_end:
