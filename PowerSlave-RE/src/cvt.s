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
    mov edi, dword ptr [ebp + 0x18]
    mov edx, dword ptr [ebp + 0x20]
    push edx
    mov esi, dword ptr [ebp + 0xc]
    push esi
    mov eax, dword ptr [ebp + 8]
    {noimm8s} mov dword ptr [edi], 0
    push eax
    {noimm8s} mov dword ptr [ecx], 0
    call __Nan_Inf_
    test eax, eax
    je cvt_at_003c
    mov eax, edx
    {disp32} jmp cvt_at_01da
cvt_at_003c:
    xor edx, edx
    xor esi, esi
    mov word ptr [ebp - 0x2c], dx
    mov word ptr [ebp - 0x2a], si
    mov word ptr [ebp - 0x28], dx
    mov word ptr [ebp - 0x26], dx
    mov edx, dword ptr [ebp + 0xc]
    mov esi, dword ptr [ebp + 8]
    {noimm8s} test edx, 0x7fffffff
    jne cvt_at_0066
    test esi, esi
    {disp32} je cvt_at_0193
cvt_at_0066:
    fldz
    fcomp qword ptr [ebp + 8]
    fnstsw ax
    sahf
    jbe cvt_at_007f
    mov ah, byte ptr [ebp + 0xf]
    xor ah, 0x80
    {noimm8s} mov dword ptr [edi], 0xffffffff
    mov byte ptr [ebp + 0xf], ah
cvt_at_007f:
    push ecx
    mov eax, dword ptr [ebp + 0xc]
    push eax
    mov edx, dword ptr [ebp + 8]
    push edx
    call frexp_
    mov edx, dword ptr [ecx]
    fstp st(0)
    test edx, edx
    jge cvt_at_0097
    neg edx
cvt_at_0097:
    mov eax, edx
    shl edx, 2
    sub edx, eax
    add edx, 5
    {noimm8s} mov esi, 0xa
    mov eax, edx
    sar edx, 0x1f
    idiv esi
    mov esi, dword ptr [ecx]
    mov edx, eax
    test esi, esi
    jge cvt_at_00b7
    neg edx
cvt_at_00b7:
    mov eax, dword ptr [ebp + 0x1c]
    mov dword ptr [ecx], edx
    cmp eax, 0x46
    jne cvt_at_00c3
    add ebx, edx
cvt_at_00c3:
    test ebx, ebx
    {disp32} jl cvt_at_015f
    cmp ebx, 0x10
    jle cvt_at_00d5
    {noimm8s} mov ebx, 0x10
cvt_at_00d5:
    xor al, al
    mov byte ptr [ebp - 0x18], al
    lea eax, [ebp - 0x24]
    push eax
    mov esi, dword ptr [ebp + 0xc]
    push esi
    mov eax, dword ptr [ebp + 8]
    push eax
    call modf_
    fldz
    fcompp
    fnstsw ax
    sahf
    jne cvt_at_00ff
    cmp ebx, edx
    jle cvt_at_00ff
    mov ah, 1
    mov ebx, edx
    mov byte ptr [ebp - 0x18], ah
cvt_at_00ff:
    lea eax, [ebp - 0x2c]
    push eax
    push ebx
    mov esi, dword ptr [ebp + 0xc]
    push esi
    mov eax, dword ptr [ebp + 8]
    push eax
    mov eax, dword ptr [ecx]
    call _Scale_
    mov esi, eax
    test eax, eax
    je cvt_at_015f
    mov esi, dword ptr [ebp + 0x1c]
    add dword ptr [ecx], eax
    cmp esi, 0x46
    je cvt_at_0129
    cmp byte ptr [ebp - 0x18], 0
    je cvt_at_012b
cvt_at_0129:
    add ebx, eax
cvt_at_012b:
    cmp ebx, 1
    jge cvt_at_0137
    {noimm8s} mov ebx, 1
    jmp cvt_at_0141
cvt_at_0137:
    cmp ebx, 0x10
    jle cvt_at_0141
    {noimm8s} mov ebx, 0x10
cvt_at_0141:
    lea eax, [ebp - 0x2c]
    push eax
    push ebx
    mov eax, dword ptr [ebp + 0xc]
    push eax
    mov esi, dword ptr [ebp + 8]
    push esi
    mov eax, dword ptr [ecx]
    call _Scale_
    test eax, eax
    jle cvt_at_015f
    mov eax, dword ptr [ecx]
    inc eax
    inc ebx
    mov dword ptr [ecx], eax
cvt_at_015f:
    mov eax, dword ptr [ebp - 0x2c]
    sar eax, 0x10
    mov dword ptr [ebp - 0x1c], eax
    mov eax, dword ptr [ebp - 0x2e]
    mov esi, dword ptr [ebp - 0x1c]
    sar eax, 0x10
    or eax, esi
    mov esi, dword ptr [ebp - 0x2a]
    sar esi, 0x10
    or eax, esi
    mov esi, dword ptr [ebp - 0x28]
    sar esi, 0x10
    or eax, esi
    jne cvt_at_0193
    mov dword ptr [edi], eax
    mov edi, dword ptr [ebp + 0x1c]
    mov dword ptr [ecx], eax
    cmp edi, 0x46
    jne cvt_at_0193
    sub ebx, edx
cvt_at_0193:
    cmp ebx, 1
    jge cvt_at_019f
    {noimm8s} mov ebx, 1
    jmp cvt_at_01a9
cvt_at_019f:
    cmp ebx, 0x11
    jle cvt_at_01a9
    {noimm8s} mov ebx, 0x11
cvt_at_01a9:
    lea eax, [ebp - 0x2c]
    lea edx, [ebp - 0x40]
    mov edi, dword ptr [ebp + 0x20]
    lea esi, [ebp - 0x40]
    call __Bin2String
    push edi
cvt_at_01bb:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    {disp32} je cvt_at_01d7
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne cvt_at_01bb
cvt_at_01d7:
    pop edi
    mov eax, edi
cvt_at_01da:
    lea esp, [ebp - 0x14]
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop ebp
    {noimm8s} ret 0x1c
    # Regenerate zero-filled link alignment to the next 2-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 1
ps_module_end:
