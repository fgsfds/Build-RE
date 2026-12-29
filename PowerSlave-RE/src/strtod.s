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
    sub esp, 0x24
    push edx
    mov dword ptr [ebp - 0x14], eax
strtod_at_000e:
    mov dl, byte ptr [eax]
    cmp dl, 0x20
    je strtod_at_001f
    cmp dl, 9
    jb strtod_at_0022
    cmp dl, 0xd
    ja strtod_at_0022
strtod_at_001f:
    inc eax
    jmp strtod_at_000e
strtod_at_0022:
    lea ebx, [eax + 1]
    xor cl, cl
    cmp dl, 0x2b
    je strtod_at_0033
    cmp dl, 0x2d
    jne strtod_at_0035
    mov cl, 1
strtod_at_0033:
    mov eax, ebx
strtod_at_0035:
    mov bl, 0x30
    xor edx, edx
    xor esi, esi
strtod_at_003b:
    mov ch, byte ptr [eax]
    inc eax
    cmp ch, 0x2e
    jne strtod_at_004d
    test cl, 8
    jne strtod_at_0073
    or cl, 8
    jmp strtod_at_003b
strtod_at_004d:
    cmp ch, 0x30
    jb strtod_at_0073
    cmp ch, 0x39
    ja strtod_at_0073
    test cl, 8
    je strtod_at_005d
    inc esi
strtod_at_005d:
    or bl, ch
    cmp bl, 0x30
    je strtod_at_006e
    cmp edx, 0x11
    jge strtod_at_006d
    mov byte ptr [edx + ebp - 0x34], ch
strtod_at_006d:
    inc edx
strtod_at_006e:
    or cl, 4
    jmp strtod_at_003b
strtod_at_0073:
    xor ebx, ebx
    test cl, 4
    {disp32} je strtod_at_00e9
    cmp ch, 0x65
    je strtod_at_0092
    cmp ch, 0x45
    je strtod_at_0092
    cmp ch, 0x64
    je strtod_at_0092
    cmp ch, 0x44
    jne strtod_at_00e5
strtod_at_0092:
    lea edi, [eax - 1]
    mov dword ptr [ebp - 0x18], edi
    lea edi, [eax + 1]
    mov ch, byte ptr [eax]
    cmp ch, 0x2b
    je strtod_at_00aa
    cmp ch, 0x2d
    jne strtod_at_00ac
    or cl, 2
strtod_at_00aa:
    mov eax, edi
strtod_at_00ac:
    and cl, 0xfb
strtod_at_00af:
    mov ch, byte ptr [eax]
    cmp ch, 0x30
    jb strtod_at_00d4
    cmp ch, 0x39
    ja strtod_at_00d4
    {noimm8s} cmp ebx, 0x3e8
    jge strtod_at_00ce
    imul ebx, ebx, 0xa
    movzx edi, ch
    add ebx, edi
    sub ebx, 0x30
strtod_at_00ce:
    or cl, 4
    inc eax
    jmp strtod_at_00af
strtod_at_00d4:
    test cl, 2
    je strtod_at_00db
    neg ebx
strtod_at_00db:
    test cl, 4
    jne strtod_at_00e6
    mov eax, dword ptr [ebp - 0x18]
    jmp strtod_at_00e6
strtod_at_00e5:
    dec eax
strtod_at_00e6:
    mov dword ptr [ebp - 0x14], eax
strtod_at_00e9:
    sub ebx, esi
    cmp edx, 0x11
    jle strtod_at_00fa
    sub edx, 0x11
    add ebx, edx
    {noimm8s} mov edx, 0x11
strtod_at_00fa:
    test edx, edx
    jle strtod_at_0109
    cmp byte ptr [edx + ebp - 0x35], 0x30
    jne strtod_at_0109
    inc ebx
    dec edx
    jmp strtod_at_00fa
strtod_at_0109:
    test edx, edx
    jne strtod_at_0118
    mov dword ptr [ebp - 0x20], edx
    mov dword ptr [ebp - 0x1c], edx
    {disp32} jmp strtod_at_018f
strtod_at_0118:
    xor ah, ah
    mov byte ptr [edx + ebp - 0x34], ah
    lea eax, [ebp - 0x34]
    lea edx, [ebp - 0x20]
    call __ZBuf2F
    {noimm8s} cmp ebx, 0x134
    jle strtod_at_015a
    call __set_ERANGE_
    test cl, 1
    je strtod_at_0148
    fld qword ptr [__HugeValue]
    fchs
    fstp qword ptr [ebp - 0x20]
    jmp strtod_at_018f
strtod_at_0148:
    mov eax, dword ptr [__HugeValue]
    mov dword ptr [ebp - 0x20], eax
    mov eax, dword ptr [__HugeValue + 4]
    mov dword ptr [ebp - 0x1c], eax
    jmp strtod_at_018f
strtod_at_015a:
    {noimm8s} cmp ebx, 0xfffffebb
    jge strtod_at_0171
    xor ebx, ebx
    call __set_ERANGE_
    mov dword ptr [ebp - 0x20], ebx
    mov dword ptr [ebp - 0x1c], ebx
    jmp strtod_at_018f
strtod_at_0171:
    test ebx, ebx
    je strtod_at_0186
    push ebx
    mov eax, dword ptr [ebp - 0x1c]
    push eax
    mov edx, dword ptr [ebp - 0x20]
    push edx
    call _Scale10V_
    fstp qword ptr [ebp - 0x20]
strtod_at_0186:
    test cl, 1
    je strtod_at_018f
    xor byte ptr [ebp - 0x19], 0x80
strtod_at_018f:
    cmp dword ptr [ebp - 0x38], 0
    je strtod_at_019d
    mov edx, dword ptr [ebp - 0x38]
    mov eax, dword ptr [ebp - 0x14]
    mov dword ptr [edx], eax
strtod_at_019d:
    fld qword ptr [ebp - 0x20]
    lea esp, [ebp - 0x10]
    pop edi
    pop esi
    pop ecx
    pop ebx
    pop ebp
    ret
ps_module_end:
