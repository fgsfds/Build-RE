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
    jmp prtf_at_0083
prtf_at_002a:
    lea ebx, [esp + 0x28]
    mov edx, esi
    call getprintspecs_
    mov edi, eax
    mov al, byte ptr [eax]
    inc edi
    mov byte ptr [esp + 0x3d], al
    test al, al
    {disp32} je prtf_at_0275
    cmp al, 0x6e
    {disp32} jne prtf_at_0125
    mov bl, byte ptr [esp + 0x3c]
    test bl, 0x20
    je prtf_at_00b0
    test bl, 0x80
    je prtf_at_006f
    mov ecx, dword ptr [esi]
    add ecx, 8
    mov dword ptr [esi], ecx
    les edx, fword ptr [ecx - 8]
prtf_at_0066:
    mov eax, dword ptr [esp + 0x38]
    mov dword ptr es:[edx], eax
    jmp prtf_at_0083
prtf_at_006f:
    test bl, 0x40
    je prtf_at_00a5
    mov ebx, dword ptr [esi]
    add ebx, ebp
    mov dword ptr [esi], ebx
    mov edx, dword ptr [ebx - 4]
prtf_at_007d:
    mov eax, dword ptr [esp + 0x38]
    mov dword ptr [edx], eax
prtf_at_0083:
    mov cl, byte ptr [edi]
    test cl, cl
    {disp32} je prtf_at_0275
    lea eax, [edi + 1]
    cmp cl, 0x25
    je prtf_at_002a
    mov edi, eax
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, cl
    call dword ptr [esp + 0x44]
    jmp prtf_at_0083
prtf_at_00a5:
    mov edx, dword ptr [esi]
    add edx, ebp
    mov dword ptr [esi], edx
    mov edx, dword ptr [edx - 4]
    jmp prtf_at_007d
prtf_at_00b0:
    test bl, 0x10
    je prtf_at_00f0
    test bl, 0x80
    je prtf_at_00ce
    mov eax, dword ptr [esi]
    add eax, 8
    mov dword ptr [esi], eax
    les edx, fword ptr [eax - 8]
    mov eax, dword ptr [esp + 0x38]
    # Keep operand-size prefix before segment override; CPU operation: mov word ptr es:[edx], ax
    data16
    mov dword ptr es:[edx], eax
    jmp prtf_at_0083
prtf_at_00ce:
    test bl, 0x40
    je prtf_at_00e5
    mov ecx, dword ptr [esi]
    add ecx, ebp
    mov dword ptr [esi], ecx
    mov edx, dword ptr [ecx - 4]
prtf_at_00dc:
    mov eax, dword ptr [esp + 0x38]
    mov word ptr [edx], ax
    jmp prtf_at_0083
prtf_at_00e5:
    mov ebx, dword ptr [esi]
    add ebx, ebp
    mov dword ptr [esi], ebx
    mov edx, dword ptr [ebx - 4]
    jmp prtf_at_00dc
prtf_at_00f0:
    test bl, 0x80
    je prtf_at_0104
    mov edx, dword ptr [esi]
    add edx, 8
    mov dword ptr [esi], edx
    les edx, fword ptr [edx - 8]
    {disp32} jmp prtf_at_0066
prtf_at_0104:
    test bl, 0x40
    je prtf_at_0117
    mov eax, dword ptr [esi]
    add eax, ebp
    mov dword ptr [esi], eax
    mov edx, dword ptr [eax - 4]
    {disp32} jmp prtf_at_007d
prtf_at_0117:
    mov ecx, dword ptr [esi]
    add ecx, ebp
    mov dword ptr [esi], ecx
    mov edx, dword ptr [ecx - 4]
    {disp32} jmp prtf_at_007d
prtf_at_0125:
    mov eax, esp
    lea ebx, [esp + 0x28]
    lea ecx, [esp + 0x48]
    mov edx, esi
    call formstring_
    mov es, edx
    mov dl, byte ptr [esp + 0x3c]
    mov ebx, eax
    test dl, 8
    jne prtf_at_0167
    cmp byte ptr [esp + 0x3e], 0x20
    jne prtf_at_0167
prtf_at_014a:
    mov eax, dword ptr [esp + 0x2c]
    dec eax
    mov dword ptr [esp + 0x2c], eax
    test eax, eax
    jl prtf_at_0167
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, byte ptr [esp + 0x3e]
    call dword ptr [esp + 0x44]
    jmp prtf_at_014a
prtf_at_0167:
    lea ecx, [esp + 0x3f]
prtf_at_016b:
    mov al, byte ptr [ecx]
    test al, al
    je prtf_at_0180
    xor edx, edx
    mov dl, al
    lea eax, [esp + 0x28]
    inc ecx
    call dword ptr [esp + 0x44]
    jmp prtf_at_016b
prtf_at_0180:
    mov eax, dword ptr [esp + 0x34]
    lea ecx, [eax - 1]
    mov dword ptr [esp + 0x34], ecx
    test eax, eax
    je prtf_at_019e
    lea eax, [esp + 0x28]
    {noimm8s} mov edx, 0x30
    call dword ptr [esp + 0x44]
    jmp prtf_at_0180
prtf_at_019e:
    test byte ptr [esp + 0x3c], 8
    jne prtf_at_01c9
    cmp byte ptr [esp + 0x3e], 0x20
    je prtf_at_01c9
prtf_at_01ac:
    mov eax, dword ptr [esp + 0x2c]
    dec eax
    mov dword ptr [esp + 0x2c], eax
    test eax, eax
    jl prtf_at_01c9
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, byte ptr [esp + 0x3e]
    call dword ptr [esp + 0x44]
    jmp prtf_at_01ac
prtf_at_01c9:
    mov dh, byte ptr [esp + 0x3d]
    cmp dh, 0x73
    je prtf_at_01d7
    cmp dh, 0x53
    jne prtf_at_021e
prtf_at_01d7:
    test byte ptr [esp + 0x3c], 0x20
    je prtf_at_01ff
prtf_at_01de:
    mov eax, dword ptr [esp + 0x30]
    lea ecx, [eax - 1]
    mov dword ptr [esp + 0x30], ecx
    test eax, eax
    je prtf_at_023d
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, byte ptr es:[ebx]
    call dword ptr [esp + 0x44]
    add ebx, 2
    jmp prtf_at_01de
prtf_at_01ff:
    mov eax, dword ptr [esp + 0x30]
    lea edx, [eax - 1]
    mov dword ptr [esp + 0x30], edx
    test eax, eax
    je prtf_at_023d
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, byte ptr es:[ebx]
    call dword ptr [esp + 0x44]
    inc ebx
    jmp prtf_at_01ff
prtf_at_021e:
    mov eax, dword ptr [esp + 0x30]
    lea ecx, [eax - 1]
    mov dword ptr [esp + 0x30], ecx
    test eax, eax
    je prtf_at_023d
    xor edx, edx
    lea eax, [esp + 0x28]
    mov dl, byte ptr es:[ebx]
    call dword ptr [esp + 0x44]
    inc ebx
    jmp prtf_at_021e
prtf_at_023d:
    test byte ptr [esp + 0x3c], 8
    {disp32} je prtf_at_0083
    cmp dword ptr [esp + 0x2c], 0
    {disp32} jle prtf_at_0083
prtf_at_0253:
    mov eax, dword ptr [esp + 0x2c]
    lea edx, [eax - 1]
    mov dword ptr [esp + 0x2c], edx
    test eax, eax
    {disp32} je prtf_at_0083
    lea eax, [esp + 0x28]
    {noimm8s} mov edx, 0x20
    call dword ptr [esp + 0x44]
    jmp prtf_at_0253
prtf_at_0275:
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
    mov cl, byte ptr [eax]
    mov edx, eax
    cmp cl, 0x30
    jb prtf_at_02c9
    cmp cl, 0x39
    ja prtf_at_02c9
prtf_at_02aa:
    imul ecx, dword ptr [ebx + 4], 0xa
    xor edx, edx
    mov dl, byte ptr [eax]
    sub edx, 0x30
    add ecx, edx
    inc eax
    mov dword ptr [ebx + 4], ecx
    mov cl, byte ptr [eax]
    cmp cl, 0x30
    jb prtf_at_02f0
    cmp cl, 0x39
    jbe prtf_at_02aa
    jmp prtf_at_02f0
prtf_at_02c9:
    cmp byte ptr [eax], 0x2a
    jne prtf_at_02f0
    mov edx, dword ptr [esi]
    add edx, 4
    mov dword ptr [esi], edx
    mov edx, dword ptr [edx - 4]
    mov dword ptr [ebx + 4], edx
    test edx, edx
    jge prtf_at_02ef
    mov edi, edx
    mov dh, byte ptr [ebx + 0x14]
    neg edi
    or dh, 8
    mov dword ptr [ebx + 4], edi
    mov byte ptr [ebx + 0x14], dh
prtf_at_02ef:
    inc eax
prtf_at_02f0:
    {noimm8s} mov dword ptr [ebx + 8], 0xffffffff
    cmp byte ptr [eax], 0x2e
    jne prtf_at_0343
    inc eax
    {noimm8s} mov dword ptr [ebx + 8], 0
    cmp byte ptr [eax], 0x2a
    jne prtf_at_0324
    mov edx, dword ptr [esi]
    add edx, 4
    mov dword ptr [esi], edx
    mov edx, dword ptr [edx - 4]
    mov dword ptr [ebx + 8], edx
    test edx, edx
    jge prtf_at_0321
    {noimm8s} mov dword ptr [ebx + 8], 0xffffffff
prtf_at_0321:
    inc eax
    jmp prtf_at_0343
prtf_at_0324:
    mov cl, byte ptr [eax]
    cmp cl, 0x30
    jb prtf_at_0343
    cmp cl, 0x39
    ja prtf_at_0343
    imul ecx, dword ptr [ebx + 8], 0xa
    xor edx, edx
    mov dl, byte ptr [eax]
    sub edx, 0x30
    add ecx, edx
    inc eax
    mov dword ptr [ebx + 8], ecx
    jmp prtf_at_0324
prtf_at_0343:
    mov cl, byte ptr [eax]
    lea edx, [eax + 1]
    cmp cl, 0x4e
    jb prtf_at_0368
    jbe prtf_at_03a5
    cmp cl, 0x6c
    jb prtf_at_035f
    jbe prtf_at_0378
    cmp cl, 0x77
    je prtf_at_0378
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_035f:
    cmp cl, 0x68
    je prtf_at_0386
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_0368:
    cmp cl, 0x46
    jb prtf_at_03b0
    jbe prtf_at_039f
    cmp cl, 0x4c
    je prtf_at_0395
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_0378:
    mov dl, byte ptr [ebx + 0x14]
    or dl, 0x20
    inc eax
    mov byte ptr [ebx + 0x14], dl
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_0386:
    mov cl, byte ptr [ebx + 0x14]
    or cl, 0x10
    mov eax, edx
    mov byte ptr [ebx + 0x14], cl
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_0395:
    or byte ptr [ebx + 0x14], 0x40
prtf_at_0399:
    mov eax, edx
    pop edi
    pop esi
    pop ecx
    ret
prtf_at_039f:
    or byte ptr [ebx + 0x14], 0x80
    jmp prtf_at_0399
prtf_at_03a5:
    mov ch, byte ptr [ebx + 0x14]
    or ch, 0x40
    mov eax, edx
    mov byte ptr [ebx + 0x14], ch
prtf_at_03b0:
    pop edi
    pop esi
    pop ecx
    ret
evalflags_:
    push ebx
    push ecx
    mov byte ptr [edx + 0x14], 0
prtf_at_03ba:
    mov bl, byte ptr [eax]
    cmp bl, 0x2d
    jne prtf_at_03c7
    or byte ptr [edx + 0x14], 8
    jmp prtf_at_0409
prtf_at_03c7:
    cmp bl, 0x23
    jne prtf_at_03d2
    or byte ptr [edx + 0x14], 1
    jmp prtf_at_0409
prtf_at_03d2:
    cmp bl, 0x2b
    jne prtf_at_03ea
    mov ch, byte ptr [edx + 0x14]
    or ch, 4
    mov bl, ch
    mov byte ptr [edx + 0x14], ch
    and bl, 0xfd
    mov byte ptr [edx + 0x14], bl
    jmp prtf_at_0409
prtf_at_03ea:
    cmp bl, 0x20
    jne prtf_at_0401
    mov bh, byte ptr [edx + 0x14]
    test bh, 4
    jne prtf_at_0409
    mov cl, bh
    or cl, 2
    mov byte ptr [edx + 0x14], cl
    jmp prtf_at_0409
prtf_at_0401:
    cmp bl, 0x30
    jne prtf_at_040c
    mov byte ptr [edx + 0x16], bl
prtf_at_0409:
    inc eax
    jmp prtf_at_03ba
prtf_at_040c:
    pop ecx
    pop ebx
    ret
far_strlen_:
    push ecx
    push esi
    push edi
    push es
    mov esi, edx
    mov edi, ebx
    mov edx, eax
    xor eax, eax
prtf_at_041b:
    mov es, esi
    mov ebx, edx
    mov cl, byte ptr es:[ebx]
    inc edx
    test cl, cl
    je prtf_at_042e
    cmp eax, edi
    je prtf_at_042e
    inc eax
    jmp prtf_at_041b
prtf_at_042e:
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
    mov ecx, edx
    mov esi, ebx
    mov edx, eax
    xor eax, eax
prtf_at_043f:
    mov es, ecx
    mov ebx, edx
    # Keep operand-size prefix before segment override; CPU operation: mov di, word ptr es:[ebx]
    data16
    mov edi, dword ptr es:[ebx]
    add edx, 2
    test di, di
    je prtf_at_042e
    cmp eax, esi
    je prtf_at_042e
    inc eax
    jmp prtf_at_043f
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
    mov esi, ecx
    mov edi, ebp
    dec eax
    lea edx, [ecx + ebp]
    lea ebx, [eax + ebp]
    jmp prtf_at_0496
prtf_at_048e:
    dec edx
    dec esi
    mov cl, byte ptr [edx]
    dec eax
    mov byte ptr [ebx], cl
    dec ebx
prtf_at_0496:
    cmp edx, edi
    jne prtf_at_048e
    lea edx, [eax + ebp]
prtf_at_049d:
    test eax, eax
    jl prtf_at_04a8
    dec eax
    mov byte ptr [edx], 0x30
    dec edx
    jmp prtf_at_049d
prtf_at_04a8:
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
    jge prtf_at_04d3
    neg edx
    lea ecx, [eax + 1]
    mov byte ptr [eax], 0x2d
    mov dword ptr [esp], edx
prtf_at_04d3:
    cmp dword ptr [esi + 8], -1
    jne prtf_at_04e0
    {noimm8s} mov dword ptr [esi + 8], 4
prtf_at_04e0:
    {noimm8s} mov ebx, 0xa
    xor eax, eax
    mov edx, ecx
    mov ax, word ptr [esp + 2]
    call _itoa_
    mov ebx, ecx
prtf_at_04f5:
    mov ah, byte ptr [ecx]
    lea edx, [ecx + 1]
    test ah, ah
    je prtf_at_0502
    mov ecx, edx
    jmp prtf_at_04f5
prtf_at_0502:
    cmp dword ptr [esi + 8], 0
    je prtf_at_0534
    mov byte ptr [ecx], 0x2e
    xor eax, eax
    mov ecx, edx
    jmp prtf_at_052c
prtf_at_0511:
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
prtf_at_052c:
    cmp eax, dword ptr [esi + 8]
    jl prtf_at_0511
    mov byte ptr [ecx], 0
prtf_at_0534:
    test byte ptr [esp + 1], 0x80
    je prtf_at_058b
prtf_at_053b:
    cmp ecx, ebx
    jne prtf_at_0571
    lea ecx, [ebx + 1]
    mov byte ptr [ebx], 0x31
prtf_at_0545:
    mov dl, byte ptr [ecx]
    lea eax, [ecx + 1]
    cmp dl, 0x30
    jne prtf_at_0553
    mov ecx, eax
    jmp prtf_at_0545
prtf_at_0553:
    cmp dl, 0x2e
    jne prtf_at_0568
    mov byte ptr [ecx], 0x30
    lea ecx, [eax + 1]
    mov byte ptr [eax], dl
prtf_at_0560:
    cmp byte ptr [ecx], 0x30
    jne prtf_at_0568
    inc ecx
    jmp prtf_at_0560
prtf_at_0568:
    mov byte ptr [ecx], 0x30
    inc ecx
    mov byte ptr [ecx], 0
    jmp prtf_at_058b
prtf_at_0571:
    dec ecx
    cmp byte ptr [ecx], 0x2e
    jne prtf_at_0578
    dec ecx
prtf_at_0578:
    mov al, byte ptr [ecx]
    cmp al, 0x39
    je prtf_at_0586
    mov ah, al
    inc ah
    mov byte ptr [ecx], ah
    jmp prtf_at_058b
prtf_at_0586:
    mov byte ptr [ecx], 0x30
    jmp prtf_at_053b
prtf_at_058b:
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
    sub esp, 8
    mov edi, eax
    mov esi, ebx
    mov dword ptr [esp], ecx
    {noimm8s} mov ebx, 1
    mov eax, ds
    mov ecx, edi
    mov dword ptr [esp + 4], ebx
    mov es, eax
    mov al, byte ptr [esi + 0x15]
    {noimm8s} mov dword ptr [esi + 0xc], 0
    cmp al, 0x69
    jb prtf_at_05da
    {disp32} jbe prtf_at_061a
    cmp al, 0x75
    jb prtf_at_05d6
    jbe prtf_at_05e6
    cmp al, 0x78
prtf_at_05d2:
    je prtf_at_05e6
    jmp prtf_at_0624
prtf_at_05d6:
    cmp al, 0x6f
    jmp prtf_at_05d2
prtf_at_05da:
    cmp al, 0x58
    jb prtf_at_0624
    jbe prtf_at_05e6
    cmp al, 0x64
    je prtf_at_061a
    jmp prtf_at_0624
prtf_at_05e6:
    mov ah, byte ptr [esi + 0x14]
    test ah, 0x20
    je prtf_at_05fa
    mov ebx, dword ptr [edx]
    add ebx, 4
    mov dword ptr [edx], ebx
    mov ebp, dword ptr [ebx - 4]
    jmp prtf_at_0616
prtf_at_05fa:
    test ah, 0x10
    je prtf_at_060c
    mov eax, dword ptr [edx]
    add eax, 4
    mov dword ptr [edx], eax
    movzx ebp, word ptr [eax - 4]
    jmp prtf_at_0616
prtf_at_060c:
    mov ebp, dword ptr [edx]
    add ebp, 4
    mov dword ptr [edx], ebp
    mov ebp, dword ptr [ebp - 4]
prtf_at_0616:
    and byte ptr [esi + 0x14], 0xf9
prtf_at_061a:
    cmp dword ptr [esi + 8], -1
    je prtf_at_0624
    mov byte ptr [esi + 0x16], 0x20
prtf_at_0624:
    mov al, byte ptr [esi + 0x15]
    {noimm8s} mov ebx, 0xa
    cmp al, 0x65
    jb prtf_at_0689
    {disp32} jbe prtf_at_06fa
    cmp al, 0x6f
    jb prtf_at_0672
    {disp32} jbe prtf_at_070e
    cmp al, 0x73
    jb prtf_at_0665
    {disp32} jbe prtf_at_0789
    cmp al, 0x75
    {disp32} jb prtf_at_091d
    {disp32} jbe prtf_at_0852
    cmp al, 0x78
    {disp32} je prtf_at_0835
    {disp32} jmp prtf_at_091d
prtf_at_0665:
    cmp al, 0x70
    {disp32} je prtf_at_0871
    {disp32} jmp prtf_at_091d
prtf_at_0672:
    cmp al, 0x67
    jb prtf_at_06d0
    {disp32} jbe prtf_at_06fa
    cmp al, 0x69
    {disp32} je prtf_at_0749
    {disp32} jmp prtf_at_091d
prtf_at_0689:
    cmp al, 0x50
    jb prtf_at_06bd
    {disp32} jbe prtf_at_0871
    cmp al, 0x58
    jb prtf_at_06b0
    {disp32} jbe prtf_at_0835
    cmp al, 0x63
    {disp32} jb prtf_at_091d
    {disp32} jbe prtf_at_08f0
    {disp32} jmp prtf_at_0749
prtf_at_06b0:
    cmp al, 0x53
    {disp32} je prtf_at_0789
    {disp32} jmp prtf_at_091d
prtf_at_06bd:
    cmp al, 0x46
    jb prtf_at_06cc
    jbe prtf_at_06d0
    cmp al, 0x47
prtf_at_06c5:
    je prtf_at_06fa
    {disp32} jmp prtf_at_091d
prtf_at_06cc:
    cmp al, 0x45
    jmp prtf_at_06c5
prtf_at_06d0:
    test byte ptr [esi + 0x14], 0x10
    je prtf_at_06fa
    mov ebx, dword ptr [edx]
    add ebx, 4
    mov dword ptr [edx], ebx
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
    jmp prtf_at_073f
prtf_at_06fa:
    mov eax, edi
    mov ebx, esi
    call float_format_
    {noimm8s} mov ebx, 0xffffffff
    mov es, edx
    mov ecx, eax
    jmp prtf_at_073f
prtf_at_070e:
    mov al, byte ptr [esi + 0x14]
    {noimm8s} mov ebx, 8
    test al, 1
    je prtf_at_071e
    mov byte ptr [edi], 0x30
    inc edi
prtf_at_071e:
    mov eax, ebp
    mov edx, edi
    call _ltoa_
prtf_at_0727:
    cmp dword ptr [esi + 8], 0
    jne prtf_at_0736
    cmp byte ptr [edi], 0x30
    jne prtf_at_0736
    mov byte ptr es:[ecx], 0
prtf_at_0736:
    {noimm8s} mov ebx, 0xffffffff
    mov edx, es
    mov eax, ecx
prtf_at_073f:
    call far_strlen_
    {disp32} jmp prtf_at_0947
prtf_at_0749:
    mov al, byte ptr [esi + 0x14]
    test al, 0x20
    je prtf_at_0763
    mov ebp, dword ptr [edx]
    add ebp, 4
    mov dword ptr [edx], ebp
    mov edx, edi
    mov eax, dword ptr [ebp - 4]
prtf_at_075c:
    call _ltoa_
    jmp prtf_at_0727
prtf_at_0763:
    test al, 0x10
    je prtf_at_0776
    mov eax, dword ptr [edx]
    add eax, 4
    mov dword ptr [edx], eax
    mov edx, edi
    movsx eax, word ptr [eax - 4]
    jmp prtf_at_075c
prtf_at_0776:
    mov ebp, dword ptr [edx]
    add ebp, 4
    mov dword ptr [edx], ebp
    mov edx, edi
    mov eax, dword ptr [ebp - 4]
    call _itoa_
    jmp prtf_at_0727
prtf_at_0789:
    mov ah, byte ptr [esi + 0x14]
    test ah, 0x80
    je prtf_at_07b3
    mov ecx, dword ptr [edx]
    add ecx, 8
    mov dword ptr [edx], ecx
    mov dx, word ptr [ecx - 4]
    mov ecx, dword ptr [ecx - 8]
    test ecx, ecx
    jne prtf_at_07a8
    test dx, dx
    je prtf_at_07ac
prtf_at_07a8:
    mov es, edx
    jmp prtf_at_07df
prtf_at_07ac:
    mov eax, ds
    mov ecx, dword ptr [esp]
    jmp prtf_at_07dd
prtf_at_07b3:
    test ah, 0x40
    je prtf_at_07ca
    mov ebx, dword ptr [edx]
    add ebx, 4
    mov dword ptr [edx], ebx
    mov ecx, dword ptr [ebx - 4]
    test ecx, ecx
    je prtf_at_07ac
prtf_at_07c6:
    mov eax, ds
    jmp prtf_at_07dd
prtf_at_07ca:
    mov eax, dword ptr [edx]
    add eax, 4
    mov dword ptr [edx], eax
    mov ecx, dword ptr [eax - 4]
    test ecx, ecx
    jne prtf_at_07c6
    mov eax, ds
    mov ecx, dword ptr [esp]
prtf_at_07dd:
    mov es, eax
prtf_at_07df:
    mov bh, byte ptr [esi + 0x14]
    mov al, byte ptr [esi + 0x15]
    xor edi, edi
    and bh, 0xf9
    mov dword ptr [esp + 4], edi
    mov byte ptr [esi + 0x14], bh
    cmp al, 0x53
    jne prtf_at_0813
    test bh, 0x20
    je prtf_at_0808
    xor eax, eax
    # Keep operand-size prefix before segment override; CPU operation: mov ax, word ptr es:[ecx]
    data16
    mov eax, dword ptr es:[ecx]
    add ecx, 2
    {disp32} jmp prtf_at_0947
prtf_at_0808:
    xor eax, eax
    mov al, byte ptr es:[ecx]
    inc ecx
    {disp32} jmp prtf_at_0947
prtf_at_0813:
    test bh, 0x20
    je prtf_at_0829
    mov edx, es
    mov eax, ecx
    mov ebx, dword ptr [esi + 8]
    call far_other_strlen_
    {disp32} jmp prtf_at_0947
prtf_at_0829:
    mov edx, es
    mov eax, ecx
    mov ebx, dword ptr [esi + 8]
    {disp32} jmp prtf_at_073f
prtf_at_0835:
    test byte ptr [esi + 0x14], 1
    je prtf_at_084d
    test ebp, ebp
    je prtf_at_084d
    mov byte ptr [esi + 0x17], 0x30
    mov al, byte ptr [esi + 0x15]
    mov byte ptr [esi + 0x19], 0
    mov byte ptr [esi + 0x18], al
prtf_at_084d:
    {noimm8s} mov ebx, 0x10
prtf_at_0852:
    mov eax, ebp
    mov edx, edi
    call ultoa_
    cmp byte ptr [esi + 0x15], 0x58
    {disp32} jne prtf_at_0727
    mov eax, edi
    call zupstr_
    {disp32} jmp prtf_at_0727
prtf_at_0871:
    cmp dword ptr [esi + 4], 0
    jne prtf_at_088d
    test byte ptr [esi + 0x14], 0x80
    je prtf_at_0886
    {noimm8s} mov dword ptr [esi + 4], 0xd
    jmp prtf_at_088d
prtf_at_0886:
    {noimm8s} mov dword ptr [esi + 4], 8
prtf_at_088d:
    and byte ptr [esi + 0x14], 0xf9
    mov eax, dword ptr [edx]
    add eax, 4
    mov dword ptr [edx], eax
    mov bl, byte ptr [esi + 0x14]
    mov ebp, dword ptr [eax - 4]
    test bl, 0x80
    je prtf_at_08cc
    add eax, 4
    mov dword ptr [edx], eax
    {noimm8s} mov ebx, 4
    mov eax, dword ptr [eax - 4]
    mov edx, edi
    {noimm8s} and eax, 0xffff
    call fmt4hex_
    {noimm8s} mov ebx, 8
    lea edx, [edi + 5]
    mov eax, ebp
    mov byte ptr [edi + 4], 0x3a
    jmp prtf_at_08d5
prtf_at_08cc:
    {noimm8s} mov ebx, 8
    mov eax, ebp
    mov edx, edi
prtf_at_08d5:
    call fmt4hex_
    cmp byte ptr [esi + 0x15], 0x50
    {disp32} jne prtf_at_0736
    mov eax, edi
    call zupstr_
    {disp32} jmp prtf_at_0736
prtf_at_08f0:
    mov ebx, dword ptr [edx]
    add ebx, 4
    mov dword ptr [edx], ebx
    mov al, byte ptr [ebx - 4]
    mov byte ptr [edi + 1], 0
    mov byte ptr [edi], al
    {noimm8s} mov dword ptr [esi + 8], 1
    {noimm8s} mov eax, 1
    mov dh, byte ptr [esi + 0x14]
    xor edi, edi
    and dh, 0xf9
    mov dword ptr [esp + 4], edi
    mov byte ptr [esi + 0x14], dh
    jmp prtf_at_0947
prtf_at_091d:
    {noimm8s} mov dword ptr [esi + 4], 0
    mov al, byte ptr [esi + 0x15]
    mov byte ptr [edi + 1], 0
    mov byte ptr [edi], al
    {noimm8s} mov dword ptr [esi + 8], 1
    mov al, byte ptr [esi + 0x14]
    xor edi, edi
    and al, 0xf9
    mov dword ptr [esp + 4], edi
    mov byte ptr [esi + 0x14], al
    {noimm8s} mov eax, 1
prtf_at_0947:
    cmp dword ptr [esp + 4], 0
    je prtf_at_098d
    mov dl, byte ptr es:[ecx]
    cmp dl, 0x2d
    jne prtf_at_0961
    inc ecx
    mov byte ptr [esi + 0x18], 0
    dec eax
    mov byte ptr [esi + 0x17], dl
    jmp prtf_at_097c
prtf_at_0961:
    mov dh, byte ptr [esi + 0x14]
    test dh, 2
    je prtf_at_096f
    mov byte ptr [esi + 0x17], 0x20
    jmp prtf_at_0978
prtf_at_096f:
    test dh, 4
    je prtf_at_097c
    mov byte ptr [esi + 0x17], 0x2b
prtf_at_0978:
    mov byte ptr [esi + 0x18], 0
prtf_at_097c:
    mov edx, dword ptr [esi + 8]
    cmp eax, edx
    jle prtf_at_0988
    mov dword ptr [esi + 8], eax
    jmp prtf_at_098d
prtf_at_0988:
    sub edx, eax
    mov dword ptr [esi + 0xc], edx
prtf_at_098d:
    cmp byte ptr [esi + 0x16], 0x2a
    jne prtf_at_09a0
    mov dl, byte ptr [esi + 0x14]
    mov byte ptr [esi + 0x17], 0
    and dl, 0xf9
    mov byte ptr [esi + 0x14], dl
prtf_at_09a0:
    mov ebx, dword ptr [esi + 8]
    cmp ebx, -1
    je prtf_at_09ac
    cmp eax, ebx
    jge prtf_at_09b5
prtf_at_09ac:
    cmp byte ptr [esi + 0x15], 0x63
    je prtf_at_09b5
    mov dword ptr [esi + 8], eax
prtf_at_09b5:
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
    add esp, 8
    pop ebp
    pop es
    pop edi
    pop esi
    ret
zupstr_:
    push edx
    mov edx, eax
prtf_at_09e5:
    cmp byte ptr [edx], 0
    je prtf_at_09f8
    xor eax, eax
    mov al, byte ptr [edx]
    call _toupper_
    mov byte ptr [edx], al
    inc edx
    jmp prtf_at_09e5
prtf_at_09f8:
    pop edx
    ret
ps_module_end:
