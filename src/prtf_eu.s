# Reconstructed prtf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__prtf_:
    push esi
    push edi
    push es
    push ebp
    sub esp, 0x4c
    mov esi, ebx
    mov dword ptr [esp + 0x44], ecx
    xor bl, bl
    mov dword ptr [esp + 0x28], eax
    mov byte ptr [esp + 0x48], bl
    mov byte ptr [esp + 0x3c], bl
    xor ebx, ebx
    mov edi, edx
    mov dword ptr [esp + 0x38], ebx
    {noimm8s} mov ebp, 4
    {disp32} jmp prtf_at_00a6
prtf_at_002d:
    lea ebx, [esp + 0x28]
    mov edx, esi
    call getprintspecs_
    mov edi, eax
    mov al, byte ptr [eax]
    inc edi
    mov byte ptr [esp + 0x3d], al
    test al, al
    {disp32} je prtf_at_02ce
    xor eax, eax
    mov al, byte ptr [esp + 0x3d]
    cmp eax, 0x6e
    {disp32} jne prtf_at_0162
    mov al, byte ptr [esp + 0x3c]
    xor edx, edx
    and al, 0x20
    mov dl, al
    mov ah, byte ptr [esp + 0x3c]
    and ah, 0x40
    mov al, byte ptr [esp + 0x3c]
    and al, 0x80
    test edx, edx
    je prtf_at_00d7
    xor edx, edx
    mov dl, al
    test edx, edx
    je prtf_at_008e
    mov ecx, dword ptr [esi]
    add ecx, 8
    mov dword ptr [esi], ecx
    les edx, fword ptr [ecx - 8]
prtf_at_0085:
    mov eax, dword ptr [esp + 0x38]
    mov dword ptr es:[edx], eax
    jmp prtf_at_00a6
prtf_at_008e:
    mov al, ah
    {noimm8s} and eax, 0xff
    je prtf_at_00cc
    mov ebx, dword ptr [esi]
    add ebx, ebp
    mov dword ptr [esi], ebx
    mov edx, dword ptr [ebx - 4]
prtf_at_00a0:
    mov eax, dword ptr [esp + 0x38]
    mov dword ptr [edx], eax
prtf_at_00a6:
    mov cl, byte ptr [edi]
    test cl, cl
    {disp32} je prtf_at_02ce
    xor edx, edx
    mov dl, cl
    lea eax, [edi + 1]
    cmp edx, 0x25
    {disp32} je prtf_at_002d
    mov edi, eax
    lea eax, [esp + 0x28]
    call dword ptr [esp + 0x44]
    jmp prtf_at_00a6
prtf_at_00cc:
    mov edx, dword ptr [esi]
    add edx, ebp
    mov dword ptr [esi], edx
    mov edx, dword ptr [edx - 4]
    jmp prtf_at_00a0
prtf_at_00d7:
    mov dl, byte ptr [esp + 0x3c]
    and dl, 0x10
    {noimm8s} and edx, 0xff
    je prtf_at_0128
    xor edx, edx
    mov dl, al
    test edx, edx
    je prtf_at_0102
    mov eax, dword ptr [esi]
    add eax, 8
    mov dword ptr [esi], eax
    les edx, fword ptr [eax - 8]
    mov eax, dword ptr [esp + 0x38]
    # Keep operand-size prefix before segment override; CPU operation: mov word ptr es:[edx], ax
    data16
    mov dword ptr es:[edx], eax
    jmp prtf_at_00a6
prtf_at_0102:
    mov al, ah
    {noimm8s} and eax, 0xff
    je prtf_at_011d
    mov ecx, dword ptr [esi]
    add ecx, ebp
    mov dword ptr [esi], ecx
    mov edx, dword ptr [ecx - 4]
prtf_at_0114:
    mov eax, dword ptr [esp + 0x38]
    mov word ptr [edx], ax
    jmp prtf_at_00a6
prtf_at_011d:
    mov ebx, dword ptr [esi]
    add ebx, ebp
    mov dword ptr [esi], ebx
    mov edx, dword ptr [ebx - 4]
    jmp prtf_at_0114
prtf_at_0128:
    mov dl, al
    test edx, edx
    je prtf_at_013d
    mov edx, dword ptr [esi]
    add edx, 8
    mov dword ptr [esi], edx
    les edx, fword ptr [edx - 8]
    {disp32} jmp prtf_at_0085
prtf_at_013d:
    mov al, ah
    {noimm8s} and eax, 0xff
    je prtf_at_0154
    mov eax, dword ptr [esi]
    add eax, ebp
    mov dword ptr [esi], eax
    mov edx, dword ptr [eax - 4]
    {disp32} jmp prtf_at_00a0
prtf_at_0154:
    mov ecx, dword ptr [esi]
    add ecx, ebp
    mov dword ptr [esi], ecx
    mov edx, dword ptr [ecx - 4]
    {disp32} jmp prtf_at_00a0
prtf_at_0162:
    lea ecx, [esp + 0x48]
    lea ebx, [esp + 0x28]
    mov eax, esp
    mov edx, esi
    call formstring_
    mov ebx, eax
    mov al, byte ptr [esp + 0x3c]
    mov es, edx
    and al, 8
    {noimm8s} and eax, 0xff
    jne prtf_at_01aa
    mov al, byte ptr [esp + 0x3e]
    cmp eax, 0x20
    jne prtf_at_01aa
prtf_at_018d:
    mov eax, dword ptr [esp + 0x2c]
    dec eax
    mov dword ptr [esp + 0x2c], eax
    test eax, eax
    jl prtf_at_01aa
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, byte ptr [esp + 0x3e]
    call dword ptr [esp + 0x44]
    jmp prtf_at_018d
prtf_at_01aa:
    lea ecx, [esp + 0x3f]
prtf_at_01ae:
    mov al, byte ptr [ecx]
    test al, al
    je prtf_at_01c3
    xor edx, edx
    mov dl, al
    lea eax, [esp + 0x28]
    inc ecx
    call dword ptr [esp + 0x44]
    jmp prtf_at_01ae
prtf_at_01c3:
    mov eax, dword ptr [esp + 0x34]
    lea ecx, [eax - 1]
    mov dword ptr [esp + 0x34], ecx
    test eax, eax
    je prtf_at_01e1
    {noimm8s} mov edx, 0x30
    lea eax, [esp + 0x28]
    call dword ptr [esp + 0x44]
    jmp prtf_at_01c3
prtf_at_01e1:
    mov al, byte ptr [esp + 0x3c]
    and al, 8
    {noimm8s} and eax, 0xff
    jne prtf_at_0214
    mov al, byte ptr [esp + 0x3e]
    cmp eax, 0x20
    je prtf_at_0214
prtf_at_01f7:
    mov eax, dword ptr [esp + 0x2c]
    dec eax
    mov dword ptr [esp + 0x2c], eax
    test eax, eax
    jl prtf_at_0214
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, byte ptr [esp + 0x3e]
    call dword ptr [esp + 0x44]
    jmp prtf_at_01f7
prtf_at_0214:
    xor eax, eax
    mov al, byte ptr [esp + 0x3d]
    cmp eax, 0x73
    je prtf_at_0224
    cmp eax, 0x53
    jne prtf_at_0271
prtf_at_0224:
    mov al, byte ptr [esp + 0x3c]
    and al, 0x20
    {noimm8s} and eax, 0xff
    je prtf_at_0252
prtf_at_0231:
    mov eax, dword ptr [esp + 0x30]
    lea ecx, [eax - 1]
    mov dword ptr [esp + 0x30], ecx
    test eax, eax
    je prtf_at_0290
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, byte ptr es:[ebx]
    call dword ptr [esp + 0x44]
    add ebx, 2
    jmp prtf_at_0231
prtf_at_0252:
    mov eax, dword ptr [esp + 0x30]
    lea edx, [eax - 1]
    mov dword ptr [esp + 0x30], edx
    test eax, eax
    je prtf_at_0290
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, byte ptr es:[ebx]
    call dword ptr [esp + 0x44]
    inc ebx
    jmp prtf_at_0252
prtf_at_0271:
    mov eax, dword ptr [esp + 0x30]
    lea ecx, [eax - 1]
    mov dword ptr [esp + 0x30], ecx
    test eax, eax
    je prtf_at_0290
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, byte ptr es:[ebx]
    call dword ptr [esp + 0x44]
    inc ebx
    jmp prtf_at_0271
prtf_at_0290:
    mov al, byte ptr [esp + 0x3c]
    and al, 8
    {noimm8s} and eax, 0xff
    {disp32} je prtf_at_00a6
    cmp dword ptr [esp + 0x2c], 0
    {disp32} jle prtf_at_00a6
prtf_at_02ac:
    mov eax, dword ptr [esp + 0x2c]
    lea edx, [eax - 1]
    mov dword ptr [esp + 0x2c], edx
    test eax, eax
    {disp32} je prtf_at_00a6
    {noimm8s} mov edx, 0x20
    lea eax, [esp + 0x28]
    call dword ptr [esp + 0x44]
    jmp prtf_at_02ac
prtf_at_02ce:
    mov eax, dword ptr [esp + 0x38]
    add esp, 0x4c
    pop ebp
    pop es
    pop edi
    pop esi
    ret
getprintspecs_:
    push ecx
    push esi
    push edi
    mov esi, edx
    mov byte ptr [ebx + 0x17], 0
    mov edx, ebx
    mov byte ptr [ebx + 0x16], 0x20
    call evalflags_
    {noimm8s} mov dword ptr [ebx + 4], 0
    mov dl, byte ptr [eax]
    {noimm8s} and edx, 0xff
    cmp edx, 0x30
    jl prtf_at_0328
    cmp edx, 0x39
    jg prtf_at_0328
prtf_at_0307:
    imul ecx, dword ptr [ebx + 4], 0xa
    xor edx, edx
    mov dl, byte ptr [eax]
    sub edx, 0x30
    inc eax
    add ecx, edx
    xor edx, edx
    mov dword ptr [ebx + 4], ecx
    mov dl, byte ptr [eax]
    cmp edx, 0x30
    jl prtf_at_0353
    cmp edx, 0x39
    jle prtf_at_0307
    jmp prtf_at_0353
prtf_at_0328:
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x2a
    jne prtf_at_0353
    mov edx, dword ptr [esi]
    add edx, 4
    mov dword ptr [esi], edx
    mov edx, dword ptr [edx - 4]
    mov dword ptr [ebx + 4], edx
    test edx, edx
    jge prtf_at_0352
    mov edi, edx
    mov dl, byte ptr [ebx + 0x14]
    neg edi
    or dl, 8
    mov dword ptr [ebx + 4], edi
    mov byte ptr [ebx + 0x14], dl
prtf_at_0352:
    inc eax
prtf_at_0353:
    {noimm8s} mov dword ptr [ebx + 8], 0xffffffff
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x2e
    jne prtf_at_03ac
    inc eax
    {noimm8s} mov dword ptr [ebx + 8], 0
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x2a
    jne prtf_at_038f
    mov edx, dword ptr [esi]
    add edx, 4
    mov dword ptr [esi], edx
    mov edx, dword ptr [edx - 4]
    mov dword ptr [ebx + 8], edx
    test edx, edx
    jge prtf_at_038c
    {noimm8s} mov dword ptr [ebx + 8], 0xffffffff
prtf_at_038c:
    inc eax
    jmp prtf_at_03ac
prtf_at_038f:
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x30
    jl prtf_at_03ac
    cmp edx, 0x39
    jg prtf_at_03ac
    imul ecx, dword ptr [ebx + 8], 0xa
    sub edx, 0x30
    add ecx, edx
    inc eax
    mov dword ptr [ebx + 8], ecx
    jmp prtf_at_038f
prtf_at_03ac:
    mov dl, byte ptr [eax]
    lea ecx, [eax + 1]
    cmp dl, 0x4e
    jb prtf_at_03d1
    jbe prtf_at_040e
    cmp dl, 0x6c
    jb prtf_at_03c8
    jbe prtf_at_03e1
    cmp dl, 0x77
    je prtf_at_03e1
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_03c8:
    cmp dl, 0x68
    je prtf_at_03ef
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_03d1:
    cmp dl, 0x46
    jb prtf_at_0414
    jbe prtf_at_0404
    cmp dl, 0x4c
    je prtf_at_03f5
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_03e1:
    mov dh, byte ptr [ebx + 0x14]
    or dh, 0x20
    inc eax
prtf_at_03e8:
    mov byte ptr [ebx + 0x14], dh
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_03ef:
    or byte ptr [ebx + 0x14], 0x10
    jmp prtf_at_0412
prtf_at_03f5:
    mov dl, byte ptr [ebx + 0x14]
    or dl, 0x40
    mov eax, ecx
    mov byte ptr [ebx + 0x14], dl
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_0404:
    mov dh, byte ptr [ebx + 0x14]
    or dh, 0x80
    mov eax, ecx
    jmp prtf_at_03e8
prtf_at_040e:
    or byte ptr [ebx + 0x14], 0x40
prtf_at_0412:
    mov eax, ecx
prtf_at_0414:
    pop edi
    pop esi
    pop ecx
    ret
evalflags_:
    push ebx
    push ecx
    mov ebx, eax
    mov byte ptr [edx + 0x14], 0
prtf_at_0420:
    xor eax, eax
    mov al, byte ptr [ebx]
    cmp eax, 0x2d
    jne prtf_at_042f
    or byte ptr [edx + 0x14], 8
    jmp prtf_at_046f
prtf_at_042f:
    cmp eax, 0x23
    jne prtf_at_043a
    or byte ptr [edx + 0x14], 1
    jmp prtf_at_046f
prtf_at_043a:
    cmp eax, 0x2b
    jne prtf_at_044f
    mov cl, byte ptr [edx + 0x14]
    or cl, 4
    mov ch, cl
    and ch, 0xfd
    mov byte ptr [edx + 0x14], ch
    jmp prtf_at_046f
prtf_at_044f:
    cmp eax, 0x20
    jne prtf_at_0466
    mov al, byte ptr [edx + 0x14]
    and al, 4
    {noimm8s} and eax, 0xff
    jne prtf_at_046f
    or byte ptr [edx + 0x14], 2
    jmp prtf_at_046f
prtf_at_0466:
    cmp eax, 0x30
    jne prtf_at_0472
    mov byte ptr [edx + 0x16], 0x30
prtf_at_046f:
    inc ebx
    jmp prtf_at_0420
prtf_at_0472:
    mov eax, ebx
    pop ecx
    pop ebx
    ret
far_strlen_:
    push ecx
    push esi
    push edi
    push es
    mov ecx, edx
    mov edi, ebx
    mov edx, eax
    mov es, ecx
    xor eax, eax
prtf_at_0485:
    mov esi, edx
    mov bl, byte ptr es:[esi]
    inc edx
    test bl, bl
    je prtf_at_0496
    cmp eax, edi
    je prtf_at_0496
    inc eax
    jmp prtf_at_0485
prtf_at_0496:
    pop es
    pop edi
    pop esi
    pop ecx
    ret
far_other_strlen_:
    push ecx
    push esi
    push edi
    push es
    mov ecx, eax
    mov esi, ebx
    mov ebx, ecx
    mov es, edx
    xor eax, eax
prtf_at_04a9:
    mov ecx, ebx
    # Keep operand-size prefix before segment override; CPU operation: mov di, word ptr es:[ecx]
    data16
    mov edi, dword ptr es:[ecx]
    add ebx, 2
    test di, di
    je prtf_at_0496
    cmp eax, esi
    je prtf_at_0496
    inc eax
    jmp prtf_at_04a9
fmt4hex_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov ebp, edx
    mov dword ptr [esp], ebx
    {noimm8s} mov ebx, 0x10
    mov edi, ebp
    call _itoa_
    push es
    mov eax, ds
    mov es, eax
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    pop es
    mov eax, dword ptr [esp]
    mov esi, ebp
    dec eax
    lea edx, [ecx + ebp]
    lea ebx, [eax + ebp]
    jmp prtf_at_04fb
prtf_at_04f4:
    dec edx
    mov cl, byte ptr [edx]
    dec eax
    mov byte ptr [ebx], cl
    dec ebx
prtf_at_04fb:
    cmp edx, esi
    jne prtf_at_04f4
    lea edx, [eax + ebp]
prtf_at_0502:
    test eax, eax
    jl prtf_at_050d
    dec eax
    mov byte ptr [edx], 0x30
    dec edx
    jmp prtf_at_0502
prtf_at_050d:
    add ebp, dword ptr [esp]
    {disp8} mov byte ptr [ebp], 0
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
FixedPoint_Format_:
    push ecx
    push esi
    push edi
    sub esp, 4
    mov ecx, eax
    mov esi, ebx
    mov dword ptr [esp], edx
    test edx, edx
    jge prtf_at_0538
    neg edx
    lea ecx, [eax + 1]
    mov byte ptr [eax], 0x2d
    mov dword ptr [esp], edx
prtf_at_0538:
    cmp dword ptr [esi + 8], -1
    jne prtf_at_0545
    {noimm8s} mov dword ptr [esi + 8], 4
prtf_at_0545:
    {noimm8s} mov ebx, 0xa
    xor eax, eax
    mov edx, ecx
    mov ax, word ptr [esp + 2]
    call _itoa_
    mov ebx, ecx
prtf_at_055a:
    mov ah, byte ptr [ecx]
    lea edx, [ecx + 1]
    test ah, ah
    je prtf_at_0567
    mov ecx, edx
    jmp prtf_at_055a
prtf_at_0567:
    cmp dword ptr [esi + 8], 0
    je prtf_at_0599
    mov byte ptr [ecx], 0x2e
    xor eax, eax
    mov ecx, edx
    jmp prtf_at_0591
prtf_at_0576:
    xor edx, edx
    mov word ptr [esp + 2], dx
    mov edi, dword ptr [esp]
    imul edx, edi, 0xa
    mov dword ptr [esp], edx
    mov dl, byte ptr [esp + 2]
    add dl, 0x30
    inc eax
    mov byte ptr [ecx], dl
    inc ecx
prtf_at_0591:
    cmp eax, dword ptr [esi + 8]
    jl prtf_at_0576
    mov byte ptr [ecx], 0
prtf_at_0599:
    mov eax, dword ptr [esp]
    xor al, al
    and ah, 0x80
    {noimm8s} and eax, 0xffff
    {disp32} je prtf_at_060a
prtf_at_05ac:
    cmp ecx, ebx
    jne prtf_at_05e9
    lea ecx, [ebx + 1]
    mov byte ptr [ebx], 0x31
prtf_at_05b6:
    xor edx, edx
    mov dl, byte ptr [ecx]
    lea eax, [ecx + 1]
    cmp edx, 0x30
    jne prtf_at_05c6
    mov ecx, eax
    jmp prtf_at_05b6
prtf_at_05c6:
    cmp edx, 0x2e
    jne prtf_at_05e0
    mov byte ptr [ecx], 0x30
    lea ecx, [eax + 1]
    mov byte ptr [eax], 0x2e
prtf_at_05d4:
    xor eax, eax
    mov al, byte ptr [ecx]
    cmp eax, 0x30
    jne prtf_at_05e0
    inc ecx
    jmp prtf_at_05d4
prtf_at_05e0:
    mov byte ptr [ecx], 0x30
    inc ecx
    mov byte ptr [ecx], 0
    jmp prtf_at_060a
prtf_at_05e9:
    dec ecx
    xor eax, eax
    mov al, byte ptr [ecx]
    cmp eax, 0x2e
    jne prtf_at_05f4
    dec ecx
prtf_at_05f4:
    xor eax, eax
    mov al, byte ptr [ecx]
    cmp eax, 0x39
    je prtf_at_0605
    mov dl, al
    inc dl
    mov byte ptr [ecx], dl
    jmp prtf_at_060a
prtf_at_0605:
    mov byte ptr [ecx], 0x30
    jmp prtf_at_05ac
prtf_at_060a:
    add esp, 4
    pop edi
    pop esi
    pop ecx
    ret
float_format_:
    call dword ptr [___EFG_printf]
    ret
formstring_:
    push esi
    push edi
    push es
    push ebp
    sub esp, 0xc
    mov edi, eax
    mov esi, ebx
    mov dword ptr [esp + 4], ecx
    mov eax, edx
    {noimm8s} mov dword ptr [esp], 1
    mov edx, ds
    mov ecx, edi
    mov es, edx
    mov dl, byte ptr [ebx + 0x15]
    {noimm8s} mov dword ptr [ebx + 0xc], 0
    cmp dl, 0x69
    jb prtf_at_0661
    {disp32} jbe prtf_at_06b2
    cmp dl, 0x75
    jb prtf_at_065c
    jbe prtf_at_066f
    cmp dl, 0x78
prtf_at_0655:
    je prtf_at_066f
    {disp32} jmp prtf_at_06bc
prtf_at_065c:
    cmp dl, 0x6f
    jmp prtf_at_0655
prtf_at_0661:
    cmp dl, 0x58
    jb prtf_at_06bc
    jbe prtf_at_066f
    cmp dl, 0x64
    je prtf_at_06b2
    jmp prtf_at_06bc
prtf_at_066f:
    mov dl, byte ptr [esi + 0x14]
    and dl, 0x20
    {noimm8s} and edx, 0xff
    je prtf_at_0689
    mov edx, dword ptr [eax]
    add edx, 4
    mov dword ptr [eax], edx
    mov ebp, dword ptr [edx - 4]
    jmp prtf_at_06ae
prtf_at_0689:
    mov dl, byte ptr [esi + 0x14]
    and dl, 0x10
    {noimm8s} and edx, 0xff
    je prtf_at_06a4
    mov ebp, dword ptr [eax]
    add ebp, 4
    mov dword ptr [eax], ebp
    movzx ebp, word ptr [ebp - 4]
    jmp prtf_at_06ae
prtf_at_06a4:
    mov ebx, dword ptr [eax]
    add ebx, 4
    mov dword ptr [eax], ebx
    mov ebp, dword ptr [ebx - 4]
prtf_at_06ae:
    and byte ptr [esi + 0x14], 0xf9
prtf_at_06b2:
    cmp dword ptr [esi + 8], -1
    je prtf_at_06bc
    mov byte ptr [esi + 0x16], 0x20
prtf_at_06bc:
    mov dl, byte ptr [esi + 0x15]
    {noimm8s} mov ebx, 0xa
    cmp dl, 0x65
    jb prtf_at_0729
    {disp32} jbe prtf_at_07a9
    cmp dl, 0x6f
    jb prtf_at_0710
    {disp32} jbe prtf_at_07bf
    cmp dl, 0x73
    jb prtf_at_0702
    {disp32} jbe prtf_at_0854
    cmp dl, 0x75
    {disp32} jb prtf_at_0a26
    {disp32} jbe prtf_at_0940
    cmp dl, 0x78
    {disp32} je prtf_at_091d
    {disp32} jmp prtf_at_0a26
prtf_at_0702:
    cmp dl, 0x70
    {disp32} je prtf_at_0963
    {disp32} jmp prtf_at_0a26
prtf_at_0710:
    cmp dl, 0x67
    jb prtf_at_0777
    {disp32} jbe prtf_at_07a9
    cmp dl, 0x69
    {disp32} je prtf_at_0803
    {disp32} jmp prtf_at_0a26
prtf_at_0729:
    cmp dl, 0x50
    jb prtf_at_0761
    {disp32} jbe prtf_at_0963
    cmp dl, 0x58
    jb prtf_at_0753
    {disp32} jbe prtf_at_091d
    cmp dl, 0x63
    {disp32} jb prtf_at_0a26
    {disp32} jbe prtf_at_09fa
    {disp32} jmp prtf_at_0803
prtf_at_0753:
    cmp dl, 0x53
    {disp32} je prtf_at_0854
    {disp32} jmp prtf_at_0a26
prtf_at_0761:
    cmp dl, 0x46
    jb prtf_at_0772
    jbe prtf_at_0777
    cmp dl, 0x47
prtf_at_076b:
    je prtf_at_07a9
    {disp32} jmp prtf_at_0a26
prtf_at_0772:
    cmp dl, 0x45
    jmp prtf_at_076b
prtf_at_0777:
    mov dl, byte ptr [esi + 0x14]
    and dl, 0x10
    {noimm8s} and edx, 0xff
    je prtf_at_07a9
    mov ebx, dword ptr [eax]
    add ebx, 4
    mov dword ptr [eax], ebx
    mov eax, edi
    mov edx, dword ptr [ebx - 4]
    mov ebx, esi
    call FixedPoint_Format_
    {noimm8s} mov ebx, 0xffffffff
    mov eax, ds
    mov edx, ds
    mov es, eax
    mov eax, edi
    mov ecx, edi
    jmp prtf_at_07f9
prtf_at_07a9:
    mov ebx, esi
    mov edx, eax
    mov eax, edi
    call float_format_
    {noimm8s} mov ebx, 0xffffffff
    mov es, edx
    mov ecx, eax
    jmp prtf_at_07f9
prtf_at_07bf:
    mov al, byte ptr [esi + 0x14]
    {noimm8s} mov ebx, 8
    and al, 1
    {noimm8s} and eax, 0xff
    je prtf_at_07d4
    mov byte ptr [edi], 0x30
    inc edi
prtf_at_07d4:
    mov edx, edi
    mov eax, ebp
    call _ltoa_
prtf_at_07dd:
    cmp dword ptr [esi + 8], 0
    jne prtf_at_07f0
    xor eax, eax
    mov al, byte ptr [edi]
    cmp eax, 0x30
    jne prtf_at_07f0
    mov byte ptr es:[ecx], 0
prtf_at_07f0:
    {noimm8s} mov ebx, 0xffffffff
    mov edx, es
    mov eax, ecx
prtf_at_07f9:
    call far_strlen_
    {disp32} jmp prtf_at_0a4f
prtf_at_0803:
    mov dl, byte ptr [esi + 0x14]
    and dl, 0x20
    {noimm8s} and edx, 0xff
    je prtf_at_0824
    mov edx, dword ptr [eax]
    add edx, 4
    mov dword ptr [eax], edx
    mov eax, dword ptr [edx - 4]
    mov edx, edi
prtf_at_081d:
    call _ltoa_
    jmp prtf_at_07dd
prtf_at_0824:
    mov dl, byte ptr [esi + 0x14]
    and dl, 0x10
    {noimm8s} and edx, 0xff
    je prtf_at_0841
    mov ebp, dword ptr [eax]
    add ebp, 4
    mov dword ptr [eax], ebp
    mov edx, edi
    movsx eax, word ptr [ebp - 4]
    jmp prtf_at_081d
prtf_at_0841:
    mov edx, dword ptr [eax]
    add edx, 4
    mov dword ptr [eax], edx
    mov eax, dword ptr [edx - 4]
    mov edx, edi
    call _itoa_
    jmp prtf_at_07dd
prtf_at_0854:
    mov dl, byte ptr [esi + 0x14]
    and dl, 0x80
    {noimm8s} and edx, 0xff
    je prtf_at_0885
    mov edi, dword ptr [eax]
    add edi, 8
    mov dword ptr [eax], edi
    mov ecx, dword ptr [edi - 8]
    mov dx, word ptr [edi - 4]
    test ecx, ecx
    jne prtf_at_0879
    test dx, dx
    je prtf_at_087d
prtf_at_0879:
    mov es, edx
    jmp prtf_at_08bb
prtf_at_087d:
    mov eax, ds
    mov ecx, dword ptr [esp + 4]
    jmp prtf_at_08b9
prtf_at_0885:
    mov dl, byte ptr [esi + 0x14]
    and dl, 0x40
    {noimm8s} and edx, 0xff
    je prtf_at_08a5
    mov ecx, dword ptr [eax]
    add ecx, 4
    mov dword ptr [eax], ecx
    mov ecx, dword ptr [ecx - 4]
    test ecx, ecx
    je prtf_at_087d
prtf_at_08a1:
    mov eax, ds
    jmp prtf_at_08b9
prtf_at_08a5:
    mov ebx, dword ptr [eax]
    add ebx, 4
    mov dword ptr [eax], ebx
    mov ecx, dword ptr [ebx - 4]
    test ecx, ecx
    jne prtf_at_08a1
    mov eax, ds
    mov ecx, dword ptr [esp + 4]
prtf_at_08b9:
    mov es, eax
prtf_at_08bb:
    mov bl, byte ptr [esi + 0x14]
    xor ebp, ebp
    xor eax, eax
    and bl, 0xf9
    mov dword ptr [esp], ebp
    mov al, byte ptr [esi + 0x15]
    mov byte ptr [esi + 0x14], bl
    cmp eax, 0x53
    jne prtf_at_08f5
    mov al, bl
    and al, 0x20
    {noimm8s} and eax, 0xff
    je prtf_at_08ec
    xor eax, eax
    # Keep operand-size prefix before segment override; CPU operation: mov ax, word ptr es:[ecx]
    data16
    mov eax, dword ptr es:[ecx]
    add ecx, 2
    {disp32} jmp prtf_at_0a4f
prtf_at_08ec:
    mov al, byte ptr es:[ecx]
    inc ecx
    {disp32} jmp prtf_at_0a4f
prtf_at_08f5:
    mov al, bl
    and al, 0x20
    {noimm8s} and eax, 0xff
    je prtf_at_0911
    mov edx, es
    mov eax, ecx
    mov ebx, dword ptr [esi + 8]
    call far_other_strlen_
    {disp32} jmp prtf_at_0a4f
prtf_at_0911:
    mov edx, es
    mov eax, ecx
    mov ebx, dword ptr [esi + 8]
    {disp32} jmp prtf_at_07f9
prtf_at_091d:
    mov al, byte ptr [esi + 0x14]
    and al, 1
    {noimm8s} and eax, 0xff
    je prtf_at_093b
    test ebp, ebp
    je prtf_at_093b
    mov byte ptr [esi + 0x17], 0x30
    mov al, byte ptr [esi + 0x15]
    mov byte ptr [esi + 0x19], 0
    mov byte ptr [esi + 0x18], al
prtf_at_093b:
    {noimm8s} mov ebx, 0x10
prtf_at_0940:
    mov edx, edi
    mov eax, ebp
    call ultoa_
    xor eax, eax
    mov al, byte ptr [esi + 0x15]
    cmp eax, 0x58
    {disp32} jne prtf_at_07dd
    mov eax, edi
    call zupstr_
    {disp32} jmp prtf_at_07dd
prtf_at_0963:
    cmp dword ptr [esi + 4], 0
    jne prtf_at_0987
    mov dl, byte ptr [esi + 0x14]
    and dl, 0x80
    {noimm8s} and edx, 0xff
    je prtf_at_0980
    {noimm8s} mov dword ptr [esi + 4], 0xd
    jmp prtf_at_0987
prtf_at_0980:
    {noimm8s} mov dword ptr [esi + 4], 8
prtf_at_0987:
    and byte ptr [esi + 0x14], 0xf9
    mov ebx, dword ptr [eax]
    add ebx, 4
    mov dword ptr [eax], ebx
    mov dl, byte ptr [esi + 0x14]
    and dl, 0x80
    mov byte ptr [esp + 8], dl
    xor edx, edx
    mov dl, byte ptr [esp + 8]
    mov ebp, dword ptr [ebx - 4]
    test edx, edx
    je prtf_at_09d2
    add ebx, 4
    mov dword ptr [eax], ebx
    mov edx, edi
    mov eax, dword ptr [ebx - 4]
    {noimm8s} mov ebx, 4
    {noimm8s} and eax, 0xffff
    call fmt4hex_
    {noimm8s} mov ebx, 8
    lea edx, [edi + 5]
    mov eax, ebp
    mov byte ptr [edi + 4], 0x3a
    jmp prtf_at_09db
prtf_at_09d2:
    {noimm8s} mov ebx, 8
    mov edx, edi
    mov eax, ebp
prtf_at_09db:
    call fmt4hex_
    xor eax, eax
    mov al, byte ptr [esi + 0x15]
    cmp eax, 0x50
    {disp32} jne prtf_at_07f0
    mov eax, edi
    call zupstr_
    {disp32} jmp prtf_at_07f0
prtf_at_09fa:
    mov ebp, dword ptr [eax]
    add ebp, 4
    mov dword ptr [eax], ebp
    mov al, byte ptr [ebp - 4]
    mov byte ptr [edi + 1], 0
    mov byte ptr [edi], al
    {noimm8s} mov dword ptr [esi + 8], 1
    mov dh, byte ptr [esi + 0x14]
    xor eax, eax
    and dh, 0xf9
    mov dword ptr [esp], eax
    {noimm8s} mov eax, 1
    mov byte ptr [esi + 0x14], dh
    jmp prtf_at_0a4f
prtf_at_0a26:
    {noimm8s} mov dword ptr [esi + 4], 0
    mov al, byte ptr [esi + 0x15]
    mov byte ptr [edi + 1], 0
    mov byte ptr [edi], al
    {noimm8s} mov dword ptr [esi + 8], 1
    mov al, byte ptr [esi + 0x14]
    xor edi, edi
    and al, 0xf9
    mov dword ptr [esp], edi
    mov byte ptr [esi + 0x14], al
    {noimm8s} mov eax, 1
prtf_at_0a4f:
    cmp dword ptr [esp], 0
    je prtf_at_0aa4
    xor edx, edx
    mov dl, byte ptr es:[ecx]
    cmp edx, 0x2d
    jne prtf_at_0a67
    inc ecx
    mov byte ptr [esi + 0x17], 0x2d
    dec eax
    jmp prtf_at_0a8d
prtf_at_0a67:
    mov dl, byte ptr [esi + 0x14]
    and dl, 2
    {noimm8s} and edx, 0xff
    je prtf_at_0a7b
    mov byte ptr [esi + 0x17], 0x20
    jmp prtf_at_0a8d
prtf_at_0a7b:
    mov dl, byte ptr [esi + 0x14]
    and dl, 4
    {noimm8s} and edx, 0xff
    je prtf_at_0a91
    mov byte ptr [esi + 0x17], 0x2b
prtf_at_0a8d:
    mov byte ptr [esi + 0x18], 0
prtf_at_0a91:
    mov edx, dword ptr [esi + 8]
    cmp eax, edx
    jle prtf_at_0a9d
    mov dword ptr [esi + 8], eax
    jmp prtf_at_0aa4
prtf_at_0a9d:
    mov ebx, edx
    sub ebx, eax
    mov dword ptr [esi + 0xc], ebx
prtf_at_0aa4:
    xor edx, edx
    mov dl, byte ptr [esi + 0x16]
    cmp edx, 0x2a
    jne prtf_at_0abb
    mov dl, byte ptr [esi + 0x14]
    mov byte ptr [esi + 0x17], 0
    and dl, 0xf9
    mov byte ptr [esi + 0x14], dl
prtf_at_0abb:
    mov ebx, dword ptr [esi + 8]
    cmp ebx, -1
    je prtf_at_0ac7
    cmp eax, ebx
    jge prtf_at_0ad4
prtf_at_0ac7:
    xor edx, edx
    mov dl, byte ptr [esi + 0x15]
    cmp edx, 0x63
    je prtf_at_0ad4
    mov dword ptr [esi + 8], eax
prtf_at_0ad4:
    {noimm8s} mov ebx, 0xffffffff
    lea eax, [esi + 0x17]
    mov edx, ds
    call far_strlen_
    mov ebp, dword ptr [esi + 8]
    mov edx, dword ptr [esi + 0xc]
    add eax, ebp
    mov ebx, dword ptr [esi + 4]
    add eax, edx
    mov edx, es
    sub ebx, eax
    mov eax, ecx
    mov dword ptr [esi + 4], ebx
    add esp, 0xc
    pop ebp
    pop es
    pop edi
    pop esi
    ret
zupstr_:
    push edx
    mov edx, eax
prtf_at_0b04:
    cmp byte ptr [edx], 0
    je prtf_at_0b17
    xor eax, eax
    mov al, byte ptr [edx]
    call _toupper_
    mov byte ptr [edx], al
    inc edx
    jmp prtf_at_0b04
prtf_at_0b17:
    pop edx
    ret
ps_module_end:
