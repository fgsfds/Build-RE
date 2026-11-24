# Reconstructed strtod module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
strtod_:
    push ebp
    mov ebp, esp
    push ebx
    push ecx
    push esi
    push edi
    sub esp, 0x28
    push edx
    mov dword ptr [ebp - 0x14], eax
strtod_at_000e:
    mov bl, byte ptr [eax]
    xor edx, edx
    mov dl, bl
    cmp edx, 0x20
    je strtod_at_0023
    cmp edx, 9
    jl strtod_at_0026
    cmp edx, 0xd
    jg strtod_at_0026
strtod_at_0023:
    inc eax
    jmp strtod_at_000e
strtod_at_0026:
    xor edx, edx
    xor cl, cl
    mov dl, bl
    lea ebx, [eax + 1]
    cmp edx, 0x2b
    je strtod_at_003b
    cmp edx, 0x2d
    jne strtod_at_003d
    mov cl, 1
strtod_at_003b:
    mov eax, ebx
strtod_at_003d:
    xor ebx, ebx
    mov dh, 0x30
    mov dword ptr [ebp - 0x1c], ebx
strtod_at_0044:
    mov dl, byte ptr [eax]
    mov ch, cl
    movzx esi, dl
    and ch, 8
    inc eax
    cmp esi, 0x2e
    jne strtod_at_0060
    movzx esi, ch
    test esi, esi
    jne strtod_at_008d
    or cl, 8
    jmp strtod_at_0044
strtod_at_0060:
    cmp esi, 0x30
    jl strtod_at_008d
    cmp esi, 0x39
    jg strtod_at_008d
    movzx esi, ch
    test esi, esi
    je strtod_at_0074
    inc dword ptr [ebp - 0x1c]
strtod_at_0074:
    or dh, dl
    movzx esi, dh
    cmp esi, 0x30
    je strtod_at_0088
    cmp ebx, 0x11
    jge strtod_at_0087
    mov byte ptr [ebx + ebp - 0x38], dl
strtod_at_0087:
    inc ebx
strtod_at_0088:
    or cl, 4
    jmp strtod_at_0044
strtod_at_008d:
    mov dh, cl
    and dh, 4
    movzx edi, dh
    xor esi, esi
    test edi, edi
    {disp32} je strtod_at_0123
    {noimm8s} and edx, 0xff
    cmp edx, 0x65
    je strtod_at_00b3
    cmp edx, 0x45
    {disp32} jne strtod_at_011f
strtod_at_00b3:
    lea edx, [eax - 1]
    mov dword ptr [ebp - 0x18], edx
    mov dl, byte ptr [eax]
    lea edi, [eax + 1]
    {noimm8s} and edx, 0xff
    cmp edx, 0x2b
    je strtod_at_00d1
    cmp edx, 0x2d
    jne strtod_at_00d3
    or cl, 2
strtod_at_00d1:
    mov eax, edi
strtod_at_00d3:
    and cl, 0xfb
strtod_at_00d6:
    mov dl, byte ptr [eax]
    {noimm8s} and edx, 0xff
    cmp edx, 0x30
    jl strtod_at_00fe
    cmp edx, 0x39
    jg strtod_at_00fe
    {noimm8s} cmp esi, 0x3e8
    jge strtod_at_00f8
    imul esi, esi, 0xa
    add edx, esi
    lea esi, [edx - 0x30]
strtod_at_00f8:
    or cl, 4
    inc eax
    jmp strtod_at_00d6
strtod_at_00fe:
    mov dl, cl
    and dl, 2
    {noimm8s} and edx, 0xff
    je strtod_at_010d
    neg esi
strtod_at_010d:
    mov dl, cl
    and dl, 4
    {noimm8s} and edx, 0xff
    jne strtod_at_0120
    mov eax, dword ptr [ebp - 0x18]
    jmp strtod_at_0120
strtod_at_011f:
    dec eax
strtod_at_0120:
    mov dword ptr [ebp - 0x14], eax
strtod_at_0123:
    sub esi, dword ptr [ebp - 0x1c]
    cmp ebx, 0x11
    jle strtod_at_0135
    sub ebx, 0x11
    add esi, ebx
    {noimm8s} mov ebx, 0x11
strtod_at_0135:
    test ebx, ebx
    jle strtod_at_0148
    xor eax, eax
    mov al, byte ptr [ebx + ebp - 0x39]
    cmp eax, 0x30
    jne strtod_at_0148
    inc esi
    dec ebx
    jmp strtod_at_0135
strtod_at_0148:
    test ebx, ebx
    jne strtod_at_0157
    mov dword ptr [ebp - 0x24], ebx
    mov dword ptr [ebp - 0x20], ebx
    {disp32} jmp strtod_at_01db
strtod_at_0157:
    xor ah, ah
    lea edx, [ebp - 0x24]
    mov byte ptr [ebx + ebp - 0x38], ah
    lea eax, [ebp - 0x38]
    call __ZBuf2F
    lea eax, [esi + ebx - 1]
    {noimm8s} cmp eax, 0x134
    jle strtod_at_019d
    call __set_ERANGE_
    mov al, cl
    and al, 1
    {noimm8s} and eax, 0xff
    je strtod_at_018b
    fld qword ptr [__HugeValue]
    jmp strtod_at_01d6
strtod_at_018b:
    mov eax, dword ptr [__HugeValue]
    mov dword ptr [ebp - 0x24], eax
    mov eax, dword ptr [__HugeValue + 4]
    mov dword ptr [ebp - 0x20], eax
    jmp strtod_at_01db
strtod_at_019d:
    {noimm8s} cmp eax, 0xfffffecc
    jge strtod_at_01b3
    xor ecx, ecx
    call __set_ERANGE_
    mov dword ptr [ebp - 0x24], ecx
    mov dword ptr [ebp - 0x20], ecx
    jmp strtod_at_01db
strtod_at_01b3:
    test esi, esi
    je strtod_at_01c8
    push esi
    mov edx, dword ptr [ebp - 0x20]
    push edx
    mov ebx, dword ptr [ebp - 0x24]
    push ebx
    call _Scale10V_
    fstp qword ptr [ebp - 0x24]
strtod_at_01c8:
    mov al, cl
    and al, 1
    {noimm8s} and eax, 0xff
    je strtod_at_01db
    fld qword ptr [ebp - 0x24]
strtod_at_01d6:
    fchs
    fstp qword ptr [ebp - 0x24]
strtod_at_01db:
    mov edx, dword ptr [ebp - 0x3c]
    test edx, edx
    je strtod_at_01e7
    mov eax, dword ptr [ebp - 0x14]
    mov dword ptr [edx], eax
strtod_at_01e7:
    fld qword ptr [ebp - 0x24]
    lea esp, [ebp - 0x10]
    pop edi
    pop esi
    pop ecx
    pop ebx
    pop ebp
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
