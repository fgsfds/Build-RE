# Reconstructed cvt module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__cvt_:
    push ebp
    mov ebp, esp
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0x2c
    mov ebx, dword ptr [ebp + 0x10]
    mov ecx, dword ptr [ebp + 0x14]
    mov esi, dword ptr [ebp + 0x18]
    mov edx, dword ptr [ebp + 0x20]
    push edx
    mov edi, dword ptr [ebp + 0xc]
    push edi
    mov eax, dword ptr [ebp + 8]
    {noimm8s} mov dword ptr [esi], 0
    push eax
    {noimm8s} mov dword ptr [ecx], 0
    call __Nan_Inf_
    test eax, eax
    je cvt_at_003c
    mov eax, edx
    {disp32} jmp cvt_at_01d1
cvt_at_003c:
    xor edx, edx
    xor edi, edi
    mov word ptr [ebp - 0x2c], dx
    mov word ptr [ebp - 0x2a], di
    mov word ptr [ebp - 0x28], dx
    mov word ptr [ebp - 0x26], dx
    mov edx, dword ptr [ebp + 0xc]
    mov edi, dword ptr [ebp + 8]
    {noimm8s} test edx, 0x7fffffff
    jne cvt_at_0066
    test edi, edi
    {disp32} je cvt_at_018e
cvt_at_0066:
    fldz
    fcomp qword ptr [ebp + 8]
    fnstsw ax
    sahf
    jbe cvt_at_007e
    fld qword ptr [ebp + 8]
    fchs
    {noimm8s} mov dword ptr [esi], 0xffffffff
    fstp qword ptr [ebp + 8]
cvt_at_007e:
    push ecx
    mov eax, dword ptr [ebp + 0xc]
    push eax
    mov edx, dword ptr [ebp + 8]
    push edx
    call frexp_
    mov edx, dword ptr [ecx]
    fstp st(0)
    test edx, edx
    jge cvt_at_0096
    neg edx
cvt_at_0096:
    mov eax, edx
    shl edx, 2
    sub edx, eax
    add edx, 5
    {noimm8s} mov edi, 0xa
    mov eax, edx
    sar edx, 0x1f
    idiv edi
    mov edi, dword ptr [ecx]
    mov edx, eax
    test edi, edi
    jge cvt_at_00b6
    neg edx
cvt_at_00b6:
    mov eax, dword ptr [ebp + 0x1c]
    mov dword ptr [ecx], edx
    cmp eax, 0x46
    jne cvt_at_00c2
    add ebx, edx
cvt_at_00c2:
    test ebx, ebx
    {disp32} jl cvt_at_015c
    cmp ebx, 0x10
    jle cvt_at_00d4
    {noimm8s} mov ebx, 0x10
cvt_at_00d4:
    xor ah, ah
    mov byte ptr [ebp - 0x18], ah
    lea eax, [ebp - 0x24]
    push eax
    mov edi, dword ptr [ebp + 0xc]
    push edi
    mov eax, dword ptr [ebp + 8]
    push eax
    call modf_
    fldz
    fcompp
    fnstsw ax
    sahf
    jne cvt_at_00fe
    cmp ebx, edx
    jle cvt_at_00fe
    mov al, 1
    mov ebx, edx
    mov byte ptr [ebp - 0x18], al
cvt_at_00fe:
    lea eax, [ebp - 0x2c]
    push eax
    push ebx
    mov edi, dword ptr [ebp + 0xc]
    push edi
    mov eax, dword ptr [ebp + 8]
    push eax
    mov eax, dword ptr [ecx]
    call _Scale_
    mov edi, eax
    test eax, eax
    je cvt_at_015c
    add dword ptr [ecx], eax
    cmp dword ptr [ebp + 0x1c], 0x46
    je cvt_at_0126
    cmp byte ptr [ebp - 0x18], 0
    je cvt_at_0128
cvt_at_0126:
    add ebx, edi
cvt_at_0128:
    cmp ebx, 1
    jge cvt_at_0134
    {noimm8s} mov ebx, 1
    jmp cvt_at_013e
cvt_at_0134:
    cmp ebx, 0x10
    jle cvt_at_013e
    {noimm8s} mov ebx, 0x10
cvt_at_013e:
    lea eax, [ebp - 0x2c]
    push eax
    push ebx
    mov edi, dword ptr [ebp + 0xc]
    push edi
    mov eax, dword ptr [ebp + 8]
    push eax
    mov eax, dword ptr [ecx]
    call _Scale_
    test eax, eax
    jle cvt_at_015c
    mov edi, dword ptr [ecx]
    inc edi
    inc ebx
    mov dword ptr [ecx], edi
cvt_at_015c:
    mov eax, dword ptr [ebp - 0x2c]
    sar eax, 0x10
    mov dword ptr [ebp - 0x1c], eax
    mov eax, dword ptr [ebp - 0x2e]
    mov edi, dword ptr [ebp - 0x1c]
    sar eax, 0x10
    or eax, edi
    mov edi, dword ptr [ebp - 0x2a]
    sar edi, 0x10
    or eax, edi
    mov edi, dword ptr [ebp - 0x28]
    sar edi, 0x10
    or eax, edi
    jne cvt_at_018e
    mov dword ptr [esi], eax
    mov dword ptr [ecx], eax
    cmp dword ptr [ebp + 0x1c], 0x46
    jne cvt_at_018e
    sub ebx, edx
cvt_at_018e:
    cmp ebx, 1
    jge cvt_at_019a
    {noimm8s} mov ebx, 1
    jmp cvt_at_01a4
cvt_at_019a:
    cmp ebx, 0x11
    jle cvt_at_01a4
    {noimm8s} mov ebx, 0x11
cvt_at_01a4:
    lea edx, [ebp - 0x40]
    lea eax, [ebp - 0x2c]
    lea esi, [ebp - 0x40]
    mov edi, dword ptr [ebp + 0x20]
    call __Bin2String
    push edi
cvt_at_01b6:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je cvt_at_01ce
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne cvt_at_01b6
cvt_at_01ce:
    pop edi
    mov eax, edi
cvt_at_01d1:
    lea esp, [ebp - 0x14]
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop ebp
    {noimm8s} ret 0x1c
ps_module_end:
