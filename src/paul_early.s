# Reconstructed paul.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    .include "map_menu.generated.inc"
ClearCinemaSeen_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x3c
    {noimm8s} mov eax, OFFSET FLAT:_nCinemaSeen
    xor edx, edx
paul_at_000e:
    call memset_
    pop edx
    pop ebx
    ret
RandomBit2_:
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_nRandom + 4]
    mov eax, dword ptr [_nRandom]
    dec edx
    and eax, 1
    mov dword ptr [_nRandom + 4], edx
    test edx, edx
    jg paul_at_0058
    mov edx, dword ptr [_nRandom]
    mov edi, dword ptr [_nRandom]
    shr edx, 4
    {noimm8s} mov ebp, 0x1f
    xor edi, edx
    mov dword ptr [_nRandom + 4], ebp
    mov dword ptr [_nRandom], edi
    jmp paul_at_0075
paul_at_0058:
    mov ecx, dword ptr [_nRandom]
    mov edx, eax
    shr ecx, 1
    shl edx, 0x1f
    mov esi, ecx
    mov dword ptr [_nRandom], ecx
    or esi, edx
    mov dword ptr [_nRandom], esi
paul_at_0075:
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    ret
RandomLong2_:
    push ebx
    push edx
    xor edx, edx
    xor ebx, ebx
paul_at_0081:
    call RandomBit2_
    add edx, edx
    inc ebx
    or edx, eax
    cmp ebx, 0x20
    jl paul_at_0081
    mov eax, edx
    pop edx
    pop ebx
    ret
InitEnergyTile_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x1104
    {noimm8s} mov edx, 0x60
    {noimm8s} mov eax, OFFSET FLAT:_energytile
    {disp32} jmp paul_at_000e
DoEnergyTile_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} mov eax, 0xe14
    {noimm8s} mov edx, OFFSET FLAT:_energytile + 67
    call loadtile_
    xor ebp, ebp
    mov ebx, dword ptr [_waloff + 14416]
    {noimm8s} mov edi, 0x60
paul_at_00cd:
    xor esi, esi
paul_at_00cf:
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x60
    {disp32} jne paul_at_015b
    call RandomBit2_
    test eax, eax
    je paul_at_00ee
    mov al, byte ptr [edx]
    mov byte ptr [ebx], al
    {disp32} jmp paul_at_0168
paul_at_00ee:
    mov al, byte ptr [edx + 1]
    mov ah, byte ptr [edx - 1]
    cmp al, ah
    ja paul_at_00fa
    mov al, ah
paul_at_00fa:
    xor ecx, ecx
    mov cl, al
    xor eax, eax
    mov al, byte ptr [edx - 0x42]
    cmp ecx, eax
    ja paul_at_0109
    mov ecx, eax
paul_at_0109:
    xor eax, eax
    mov al, byte ptr [edx + 0x42]
    cmp ecx, eax
    ja paul_at_0114
    mov ecx, eax
paul_at_0114:
    xor eax, eax
    mov al, byte ptr [edx + 0x42]
    cmp ecx, eax
    ja paul_at_011f
    mov ecx, eax
paul_at_011f:
    xor eax, eax
    mov al, byte ptr [edx + 0x42]
    cmp ecx, eax
    ja paul_at_012a
    mov ecx, eax
paul_at_012a:
    xor eax, eax
    mov al, byte ptr [edx - 0x41]
    cmp ecx, eax
    ja paul_at_0135
    mov ecx, eax
paul_at_0135:
    xor eax, eax
    mov al, byte ptr [edx - 0x43]
    cmp ecx, eax
    jbe paul_at_0140
    mov eax, ecx
paul_at_0140:
    mov ecx, eax
    {noimm8s} cmp eax, 0x9f
    jbe paul_at_0156
    call RandomBit2_
    test eax, eax
    jne paul_at_0166
    dec cl
    jmp paul_at_0166
paul_at_0156:
    mov byte ptr [ebx], 0x60
    jmp paul_at_0168
paul_at_015b:
    {noimm8s} cmp eax, 0x9e
    jle paul_at_0156
    mov cl, al
    dec cl
paul_at_0166:
    mov byte ptr [ebx], cl
paul_at_0168:
    inc esi
    inc edx
    inc ebx
    cmp esi, 0x40
    {disp32} jl paul_at_00cf
    inc ebp
    add edx, 2
    cmp ebp, 0x40
    {disp32} jl paul_at_00cd
    {noimm8s} mov edx, OFFSET FLAT:_energytile + 67
    mov ebx, dword ptr [_waloff + 14416]
    xor ebp, ebp
paul_at_018e:
    {noimm8s} mov ecx, 0x40
    mov esi, ebx
    mov edi, edx
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    inc ebp
    add edx, 0x42
    add ebx, 0x40
    cmp ebp, 0x40
    jl paul_at_018e
    mov dx, word ptr [_nRandom + 8]
    dec edx
    mov word ptr [_nRandom + 8], dx
    test dx, dx
    jg paul_at_0206
    {noimm8s} mov eax, 6
    call RandomSize_
    and eax, 0x2f
    lea edx, [eax + 8]
    {noimm8s} mov eax, 6
    call RandomSize_
    and eax, 0x2f
    lea ebx, [eax + 8]
    mov eax, edx
    shl eax, 5
    add eax, edx
    add eax, eax
    add eax, ebx
    {noimm8s} add eax, OFFSET FLAT:_energytile
    {noimm8s} mov ecx, 1
    mov byte ptr [eax], 0xaf
    mov word ptr [_nRandom + 8], cx
paul_at_0206:
    pop ebp
paul_at_0207:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
DoPlasma_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    cmp byte ptr [_lockbyte4092], 0
    {disp32} jne paul_at_0371
    mov dl, 1
    {noimm8s} mov ebx, OFFSET FLAT:_lockbyte4092
    {noimm8s} mov eax, OFFSET FLAT:_waloff + 16368
    mov byte ptr [_lockbyte4092], dl
    {noimm8s} mov edx, 0x6400
    call allocache_
    {noimm8s} mov ebx, 0x6400
    {noimm8s} mov edx, 0x60
    mov eax, dword ptr [_waloff + 16368]
    call memset_
    {noimm8s} mov edx, 0x140
    {noimm8s} mov ebx, 0x50
    {noimm8s} mov eax, OFFSET FLAT:_GameStats + 135
    mov word ptr [_tilesizx + 8184], dx
    mov word ptr [_tilesizy + 8184], bx
    {noimm8s} mov edx, OFFSET FLAT:_GameStats + 135
    {noimm8s} mov ebx, 0x6400
    mov dword ptr [_waloff + 16372], edx
    {noimm8s} mov edx, 0x60
    call memset_
    movsx ebx, word ptr [_tilesizx + 6884]
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov edx, 0xa0
    sub edx, eax
    mov dword ptr [_nSmokeLeft], edx
    lea eax, [edx + ebx]
    movsx ebx, word ptr [_tilesizy + 6884]
    mov dword ptr [_nSmokeRight], eax
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov ecx, 0x140
    {noimm8s} mov esi, 0x50
    {noimm8s} mov edx, 0x28
    mov word ptr [_tilesizx + 8186], cx
    sub edx, eax
    mov word ptr [_tilesizy + 8186], si
    add ebx, edx
    mov dword ptr [_nSmokeTop], edx
    dec ebx
    xor eax, eax
    mov dword ptr [_nSmokeBottom], ebx
    call time_
    mov edx, eax
    xor eax, eax
    shl edx, 0x10
    call time_
    or edx, eax
    xor ebx, ebx
    mov dword ptr [_nRandom], edx
paul_at_030b:
    movsx ecx, word ptr [_tilesizx + 6884]
    call rand_
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    add edx, dword ptr [_nSmokeLeft]
    shl edx, 0x10
    {noimm8s} mov ecx, 0x50000
    mov dword ptr [ebx + _GameStats + 115], edx
    xor edx, edx
    call RandomLong2_
    div ecx
    {noimm8s} add edx, 0x10000
    mov dword ptr [ebx + _GameStats + 95], edx
    call RandomBit2_
    test eax, eax
    je paul_at_035e
    mov eax, dword ptr [ebx + _GameStats + 95]
    neg eax
    mov dword ptr [ebx + _GameStats + 95], eax
paul_at_035e:
    add ebx, 4
    call RandomBit2_
    mov dword ptr [ebx + _GameStats + 71], eax
    cmp ebx, 0x14
    jne paul_at_030b
paul_at_0371:
    movsx eax, word ptr [_nRandom + 10]
    mov ebx, dword ptr [eax*4 + _waloff]
    mov ax, word ptr [_nRandom + 10]
    xor al, 1
    cwde
    {noimm8s} mov edi, 1
    add ebx, 0x51
    mov edx, dword ptr [eax*4 + _waloff]
    movsx eax, word ptr [_overscanindex]
    add edx, 0x51
    call clearview_
    {noimm8s} mov ebp, 0x60
paul_at_03ab:
    {noimm8s} mov esi, 1
paul_at_03b0:
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x60
    {disp32} jne paul_at_043e
    call RandomBit2_
    test eax, eax
    je paul_at_03cd
    mov al, byte ptr [edx]
    {disp32} jmp paul_at_0447
paul_at_03cd:
    mov al, byte ptr [edx + 1]
    mov cl, byte ptr [edx - 1]
    cmp al, cl
    ja paul_at_03d9
    mov al, cl
paul_at_03d9:
    xor ecx, ecx
    mov cl, al
    xor eax, eax
    mov al, byte ptr [edx - 0x50]
    cmp ecx, eax
    ja paul_at_03e8
    mov ecx, eax
paul_at_03e8:
    xor eax, eax
    mov al, byte ptr [edx + 0x50]
    cmp ecx, eax
    ja paul_at_03f3
    mov ecx, eax
paul_at_03f3:
    xor eax, eax
    mov al, byte ptr [edx + 0x50]
    cmp ecx, eax
    ja paul_at_03fe
    mov ecx, eax
paul_at_03fe:
    xor eax, eax
    mov al, byte ptr [edx + 0x50]
    cmp ecx, eax
    ja paul_at_0409
    mov ecx, eax
paul_at_0409:
    xor eax, eax
    mov al, byte ptr [edx - 0x4f]
    cmp ecx, eax
    jbe paul_at_0414
    mov eax, ecx
paul_at_0414:
    xor ecx, ecx
    mov cl, byte ptr [edx - 0x51]
    cmp eax, ecx
    ja paul_at_041f
    mov eax, ecx
paul_at_041f:
    mov ecx, eax
    {noimm8s} cmp eax, 0x9f
    jbe paul_at_0439
    call RandomBit2_
    test eax, eax
    je paul_at_0435
paul_at_0431:
    mov byte ptr [ebx], cl
    jmp paul_at_0449
paul_at_0435:
    dec cl
    jmp paul_at_0431
paul_at_0439:
    mov byte ptr [ebx], 0x60
    jmp paul_at_0449
paul_at_043e:
    {noimm8s} cmp eax, 0x9e
    jle paul_at_0439
    dec al
paul_at_0447:
    mov byte ptr [ebx], al
paul_at_0449:
    inc esi
    inc edx
    inc ebx
    cmp esi, 0x4f
    {disp32} jl paul_at_03b0
    add edx, 2
    inc edi
    add ebx, 2
    {noimm8s} cmp edi, 0x13e
    {disp32} jl paul_at_03ab
    {noimm8s} mov eax, 0xd72
    call loadtile_
    xor ecx, ecx
paul_at_0474:
    mov eax, dword ptr [ecx + _GameStats + 115]
    mov edi, dword ptr [_nSmokeLeft]
    sar eax, 0x10
    movsx edx, word ptr [_tilesizy + 6884]
    sub eax, edi
    imul edx, eax
    mov ebx, dword ptr [ecx + _GameStats + 115]
    mov eax, dword ptr [ecx + _GameStats + 95]
    mov ebp, dword ptr [_waloff + 13768]
    add ebx, eax
    add edx, ebp
    mov dword ptr [ecx + _GameStats + 115], ebx
    test eax, eax
    jle paul_at_04be
    mov eax, ebx
    mov edi, dword ptr [_nSmokeRight]
    sar eax, 0x10
    cmp eax, edi
    jge paul_at_04da
paul_at_04be:
    cmp dword ptr [ecx + _GameStats + 95], 0
    jge paul_at_04fe
    mov eax, dword ptr [ecx + _GameStats + 115]
    mov ebx, dword ptr [_nSmokeLeft]
    sar eax, 0x10
    cmp eax, ebx
    jg paul_at_04fe
paul_at_04da:
    mov eax, dword ptr [ecx + _GameStats + 95]
    neg eax
    mov esi, dword ptr [ecx + _GameStats + 75]
    mov dword ptr [ecx + _GameStats + 95], eax
    test esi, esi
    sete al
    {noimm8s} and eax, 0xff
    mov dword ptr [ecx + _GameStats + 75], eax
paul_at_04fe:
    cmp dword ptr [ecx + _GameStats + 75], 0
    jne paul_at_0535
    movsx eax, word ptr [_tilesizy + 6884]
    mov ebx, dword ptr [_nSmokeBottom]
    dec eax
    mov ebp, dword ptr [_nSmokeTop]
    add edx, eax
paul_at_051d:
    cmp ebx, ebp
    jle paul_at_054f
    xor eax, eax
    mov al, byte ptr [edx]
    {noimm8s} cmp eax, 0xff
    je paul_at_0531
    cmp eax, 0x60
    jne paul_at_054f
paul_at_0531:
    dec ebx
    dec edx
    jmp paul_at_051d
paul_at_0535:
    mov ebx, dword ptr [_nSmokeTop]
paul_at_053b:
    xor eax, eax
    mov al, byte ptr [edx]
    {noimm8s} cmp eax, 0xff
    je paul_at_054b
    cmp eax, 0x60
    jne paul_at_054f
paul_at_054b:
    inc ebx
    inc edx
    jmp paul_at_053b
paul_at_054f:
    mov eax, dword ptr [ecx + _GameStats + 115]
    sar eax, 0x10
    imul edx, eax, 0x50
    movsx eax, word ptr [_nRandom + 10]
    mov eax, dword ptr [eax*4 + _waloff]
    add eax, edx
    add ecx, 4
    mov byte ptr [ebx + eax], 0xaf
    cmp ecx, 0x14
    {disp32} jne paul_at_0474
    push 0
    movsx ebx, word ptr [_nRandom + 10]
    xor ecx, ecx
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd72
    {noimm8s} mov edx, 0x28
    push 3
    {noimm8s} mov eax, 0xa0
    xor ecx, ecx
    call overwritesprite_
    xor byte ptr [_nRandom + 10], 1
    mov eax, dword ptr [_totalclock]
    mov edx, dword ptr [_totalclock]
    sar edx, 0x1f
    shl edx, 4
    {load} sbb eax, edx
    sar eax, 4
    and eax, 3
    push 0
    mov dword ptr [_nRandom + 12], eax
    push 3
    mov ax, word ptr [_nRandom + 12]
    xor ecx, ecx
    {noimm8s} add eax, 0xdb8
    {noimm8s} mov edx, 0x96
    movsx ebx, ax
    {noimm8s} mov eax, 0x32
    call overwritesprite_
    mov ax, word ptr [_nRandom + 12]
    {noimm8s} add eax, 2
    push 0
    xor ah, ah
    {noimm8s} mov edx, 0x96
    and al, 3
    xor ecx, ecx
    {noimm8s} add eax, 0xdb8
    push 3
    movsx ebx, ax
    {noimm8s} mov eax, 0x10e
    call overwritesprite_
    {disp32} jmp paul_at_0206
DrawTheMap_:
    push ecx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x3dc
    push eax
    push edx
    push ebx
    xor edx, edx
    {noimm8s} mov ecx, 0xd19
    mov dword ptr [esp + 0x3c8], edx
    mov dword ptr [esp + 0x3cc], edx
    mov dword ptr [esp + 0x3b4], ecx
    mov dword ptr [esp + 0x3c0], edx
    mov eax, dword ptr [_totalclock]
    {noimm8s} mov ecx, 5
    lea edi, [esp + 0x39c]
    {noimm8s} mov esi, OFFSET FLAT:MapLevelOffsets
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} mov ecx, 0x6e
    lea edi, [esp + 0xc]
    {noimm8s} mov esi, OFFSET FLAT:mapNamePlaques
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} mov ecx, 0x12
    lea edi, [esp + 0x354]
    {noimm8s} mov esi, OFFSET FLAT:FireTiles
    mov dword ptr [esp + 0x3b8], eax
    rep movsd dword ptr es:[edi], dword ptr [esi]
    xor edx, edx
    {noimm8s} mov ecx, 0x64
    lea edi, [esp + 0x1c4]
    {noimm8s} mov esi, OFFSET FLAT:MapLevelFires
    mov dword ptr [esp + 0x3e4], edx
    xor edx, edx
    rep movsd dword ptr es:[edi], dword ptr [esi]
    call ClearAllKeys_
    call UnmaskStatus_
    movsx ecx, word ptr [_nScreenHeight]
    movsx ebx, word ptr [_nScreenWidth]
    xor eax, eax
    dec ecx
    dec ebx
    mov esi, dword ptr [esp]
    call setview_
    dec esi
    mov ebx, dword ptr [esp + 4]
    mov ecx, dword ptr [esp + 8]
    mov dword ptr [esp], esi
    dec ebx
    dec ecx
    mov dword ptr [esp + 4], ebx
    movsx eax, cx
    mov dword ptr [esp + 8], ecx
    cmp eax, 0x14
    jg paul_at_06fe
    movsx eax, bx
    cmp eax, 0x14
    jle paul_at_0708
paul_at_06fe:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp paul_at_0d07
paul_at_0708:
    test cx, cx
    jge paul_at_0713
    xor eax, eax
    mov dword ptr [esp + 8], eax
paul_at_0713:
    cmp word ptr [esp + 4], 0
    jge paul_at_0723
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esp + 4], eax
paul_at_0723:
    movsx ebx, word ptr [esp + 8]
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov edx, eax
    shl eax, 2
    sub eax, edx
    shl eax, 3
    add edx, eax
    shl edx, 3
    movsx eax, byte ptr [esp + ebx + 0x39c]
    add edx, eax
    movsx ebx, word ptr [esp + 4]
    mov dword ptr [esp + 0x3dc], edx
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov edx, eax
    shl eax, 2
    sub eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 3
    movsx edx, byte ptr [esp + ebx + 0x39c]
    add eax, edx
    mov dword ptr [esp + 0x3c4], eax
    mov eax, dword ptr [esp + 0x3dc]
    cmp eax, dword ptr [esp + 0x3c4]
    jge paul_at_079e
    {noimm8s} mov dword ptr [esp + 0x3cc], 2
paul_at_079e:
    mov eax, dword ptr [esp + 0x3dc]
    cmp eax, dword ptr [esp + 0x3c4]
    jle paul_at_07b9
    {noimm8s} mov dword ptr [esp + 0x3cc], 0xfffffffe
paul_at_07b9:
    mov ecx, dword ptr [esp + 0x3c0]
    cmp ecx, 0xc
    {disp32} jge paul_at_0cdb
    mov edx, dword ptr [_totalclock]
    sub edx, dword ptr [esp + 0x3b8]
    {noimm8s} mov ebx, 0x78
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    test eax, eax
    je paul_at_07fc
    lea edi, [ecx + 1]
    mov dword ptr [esp + 0x3c0], edi
    mov eax, dword ptr [_totalclock]
    mov dword ptr [esp + 0x3b8], eax
paul_at_07fc:
    mov eax, dword ptr [_totalclock]
    xor ebp, ebp
    mov dword ptr [esp + 0x3bc], eax
    mov dword ptr [esp + 0x3d8], ebp
    mov eax, dword ptr [esp + 0x3b4]
    mov edi, dword ptr [esp + 0x3d8]
    mov esi, dword ptr [esp + 0x3dc]
    add edi, eax
paul_at_0828:
    push 0
    mov eax, dword ptr [esp + 0x3cc]
    movsx ebx, di
    push 2
    mov edx, esi
    xor ecx, ecx
    call overwritesprite_
    mov edx, dword ptr [esp + 0x3d8]
    {noimm8s} sub esi, 0xc8
    inc edx
    inc edi
    mov dword ptr [esp + 0x3d8], edx
    cmp edx, 0xa
    jl paul_at_0828
    xor ecx, ecx
    mov dword ptr [esp + 0x3d8], ecx
    mov dword ptr [esp + 0x3d4], ecx
    mov dword ptr [esp + 0x3d0], ecx
paul_at_0871:
    mov eax, dword ptr [esp + 0x3d8]
    sar eax, 1
    {noimm8s} imul eax, eax, 0xffffff38
    mov ebp, dword ptr [esp + 0x3d8]
    mov dword ptr [esp + 0x3e0], eax
    movsx eax, word ptr [esp]
    cmp eax, ebp
    {disp32} jl paul_at_0960
    mov ebp, dword ptr [esp + 0x3d4]
    xor edi, edi
    mov esi, ebp
    {disp32} jmp paul_at_0950
paul_at_08aa:
    movsx eax, word ptr [esp + esi + 0x1c6]
    imul eax, eax, 0x18
    mov edx, dword ptr [_totalclock]
    sar edx, 4
    and edx, 3
    imul ebx, edx, 6
    add ebx, eax
    movsx ebx, word ptr [esp + ebx + 0x354]
    mov edx, dword ptr [_totalclock]
    sar edx, 4
    and edx, 3
    imul edx, edx, 6
    movsx ecx, word ptr [esp + esi + 0x1ca]
    mov dword ptr [esp + 0x3b0], ecx
    mov ecx, dword ptr [esp + 0x3dc]
    add edx, eax
    add ecx, dword ptr [esp + 0x3b0]
    movsx edx, word ptr [esp + edx + 0x358]
    add edx, ecx
    movsx ecx, word ptr [esp + 0x3e0]
    add edx, ecx
    mov ecx, dword ptr [_totalclock]
    sar ecx, 4
    and ecx, 3
    imul ecx, ecx, 6
    add eax, ecx
    push 0
    movsx eax, word ptr [esp + eax + 0x35a]
    push 2
    mov dword ptr [esp + 0x3b8], eax
    mov ecx, dword ptr [esp + 0x3b8]
    movsx eax, word ptr [esp + esi + 0x1d0]
    add esi, 6
    add eax, ecx
    xor ecx, ecx
    inc edi
    call overwritesprite_
paul_at_0950:
    movsx eax, word ptr [esp + ebp + 0x1c4]
    cmp edi, eax
    {disp32} jl paul_at_08aa
paul_at_0960:
    mov eax, dword ptr [_totalclock]
    and eax, 0x10
    sar eax, 4
    imul eax, eax, 6
    mov ebx, dword ptr [esp + 0x3d0]
    add ebx, eax
    movsx ebx, word ptr [esp + ebx + 0x10]
    mov eax, dword ptr [_totalclock]
    and eax, 0x10
    sar eax, 4
    imul eax, eax, 6
    mov esi, dword ptr [esp + 0x3d0]
    add eax, esi
    mov edi, dword ptr [esp + 0x3dc]
    movsx edx, word ptr [esp + eax + 0x14]
    movsx eax, word ptr [esp + esi + 0xe]
    add eax, edi
    add edx, eax
    movsx eax, word ptr [esp + 0x3e0]
    add edx, eax
    mov eax, dword ptr [_totalclock]
    and eax, 0x10
    sar eax, 4
    imul eax, eax, 6
    add eax, esi
    push 0
    movsx ecx, word ptr [esp + eax + 0x16]
    movsx eax, word ptr [esp + esi + 0x10]
    push 2
    add eax, ecx
    xor ecx, ecx
    call overwritesprite_
    movsx eax, word ptr [esp + 4]
    mov edx, dword ptr [esp + 0x3d8]
    cmp eax, edx
    jne paul_at_0a03
    mov eax, dword ptr [_totalclock]
    and eax, 0x7f
    shl eax, 5
    movsx eax, word ptr [eax + _sintable]
    add eax, 0x1f
    sar eax, 8
    jmp paul_at_0a17
paul_at_0a03:
    movsx eax, word ptr [esp]
    cmp eax, edx
    jge paul_at_0a12
    {noimm8s} mov eax, 0x60
    jmp paul_at_0a17
paul_at_0a12:
    {noimm8s} mov eax, 0x1f
paul_at_0a17:
    movsx ecx, al
    mov eax, dword ptr [esp + 0x3d0]
    push 0
    mov edx, dword ptr [esp + 0x3e0]
    movsx eax, word ptr [esp + eax + 0x12]
    mov ebx, dword ptr [esp + 0x3d4]
    add edx, eax
    mov eax, dword ptr [esp + 0x3d4]
    mov esi, dword ptr [esp + 0x3d4]
    mov edi, dword ptr [esp + 0x3dc]
    movsx eax, word ptr [esp + eax + 0x24]
    push 2
    add eax, edx
    movsx edx, word ptr [esp + 0x3e8]
    inc edi
    add edx, eax
    mov eax, dword ptr [esp + 0x3d8]
    movsx esi, word ptr [esp + esi + 0x14]
    movsx eax, word ptr [esp + eax + 0x26]
    movsx ebx, word ptr [esp + ebx + 0x24]
    add eax, esi
    mov dword ptr [esp + 0x3e0], edi
    call overwritesprite_
    mov ecx, dword ptr [esp + 0x3d4]
    mov esi, dword ptr [esp + 0x3d0]
    add ecx, 0x14
    add esi, 0x16
    mov dword ptr [esp + 0x3d4], ecx
    mov dword ptr [esp + 0x3d0], esi
    cmp edi, 0x14
    {disp32} jl paul_at_0871
    mov edx, dword ptr [esp + 0x3e4]
    call nextpage_
    test dx, dx
    jne paul_at_0add
    {noimm8s} mov dword ptr [esp + 0x3e4], 1
    call FadeIn_
    mov eax, dword ptr [_totalclock]
    mov dword ptr [esp + 0x3bc], eax
paul_at_0add:
    mov eax, dword ptr [esp + 0x3dc]
    cmp eax, dword ptr [esp + 0x3c4]
    {disp32} je paul_at_0bb2
    mov edx, dword ptr [_totalclock]
    mov ecx, dword ptr [esp + 0x3bc]
    sub edx, ecx
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    imul eax, dword ptr [esp + 0x3cc]
    add dword ptr [esp + 0x3dc], eax
    cmp byte ptr [_KB_KeyDown + 1], 0
    jne paul_at_0b33
    cmp byte ptr [_KB_KeyDown + 57], 0
    jne paul_at_0b33
    cmp byte ptr [_KB_KeyDown + 28], 0
    je paul_at_0b5e
paul_at_0b33:
    mov ebp, dword ptr [esp + 0x3cc]
    cmp ebp, 8
    jge paul_at_0b4a
    {disp8} lea eax, [ebp + ebp]
    mov dword ptr [esp + 0x3cc], eax
paul_at_0b4a:
    xor cl, cl
    mov byte ptr [_KB_KeyDown + 1], cl
    mov byte ptr [_KB_KeyDown + 28], cl
    mov byte ptr [_KB_KeyDown + 57], cl
paul_at_0b5e:
    mov eax, dword ptr [esp + 0x3dc]
    mov edx, dword ptr [esp + 0x3c4]
    cmp eax, edx
    jle paul_at_0b81
    cmp dword ptr [esp + 0x3cc], 0
    jle paul_at_0b81
    mov dword ptr [esp + 0x3dc], edx
paul_at_0b81:
    mov eax, dword ptr [esp + 0x3dc]
    mov ecx, dword ptr [esp + 0x3c4]
    cmp eax, ecx
    jge paul_at_0ba4
    cmp dword ptr [esp + 0x3cc], 0
    jge paul_at_0ba4
    mov dword ptr [esp + 0x3dc], ecx
paul_at_0ba4:
    xor edi, edi
    mov dword ptr [esp + 0x3c0], edi
    {disp32} jmp paul_at_07b9
paul_at_0bb2:
    cmp byte ptr [_KB_KeyDown + 90], 0
    je paul_at_0c2c
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 90], dl
    mov eax, dword ptr [esp + 4]
    cmp ax, word ptr [esp]
    jg paul_at_0c2c
    mov esi, eax
    inc esi
    movsx ebx, si
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} imul eax, eax, 0xc8
    movsx edx, byte ptr [esp + ebx + 0x39c]
    add eax, edx
    mov dword ptr [esp + 0x3c4], eax
    mov eax, dword ptr [esp + 0x3dc]
    mov ebx, dword ptr [esp + 0x3c4]
    mov dword ptr [esp + 4], esi
    cmp eax, ebx
    jle paul_at_0c18
    {noimm8s} mov dword ptr [esp + 0x3cc], 0xfffffffe
    jmp paul_at_0c23
paul_at_0c18:
    {noimm8s} mov dword ptr [esp + 0x3cc], 2
paul_at_0c23:
    xor edi, edi
    mov dword ptr [esp + 0x3c0], edi
paul_at_0c2c:
    cmp byte ptr [_KB_KeyDown + 91], 0
    je paul_at_0c9e
    xor bl, bl
    mov byte ptr [_KB_KeyDown + 91], bl
    mov edi, dword ptr [esp + 4]
    test di, di
    jle paul_at_0c9e
    mov eax, edi
    dec eax
    movsx ebx, ax
    mov dword ptr [esp + 4], eax
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} imul edx, eax, 0xc8
    movsx eax, byte ptr [esp + ebx + 0x39c]
    add edx, eax
    mov eax, dword ptr [esp + 0x3dc]
    mov dword ptr [esp + 0x3c4], edx
    cmp eax, edx
    jle paul_at_0c8a
    {noimm8s} mov dword ptr [esp + 0x3cc], 0xfffffffe
    jmp paul_at_0c95
paul_at_0c8a:
    {noimm8s} mov dword ptr [esp + 0x3cc], 2
paul_at_0c95:
    xor ebx, ebx
    mov dword ptr [esp + 0x3c0], ebx
paul_at_0c9e:
    cmp byte ptr [_KB_KeyDown + 1], 0
    jne paul_at_0cbd
    cmp byte ptr [_KB_KeyDown + 57], 0
    jne paul_at_0cbd
    cmp byte ptr [_KB_KeyDown + 28], 0
    {disp32} je paul_at_07b9
paul_at_0cbd:
    xor al, al
    mov byte ptr [_KB_KeyDown + 1], al
    mov byte ptr [_KB_KeyDown + 28], al
    mov byte ptr [_KB_KeyDown + 57], al
    mov edx, dword ptr [esp + 4]
    inc edx
    mov dword ptr [esp + 4], edx
    mov eax, edx
    jmp paul_at_0d07
paul_at_0cdb:
    mov esi, dword ptr [esp + 4]
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    inc esi
    call MySetView_
    mov dword ptr [esp + 4], esi
    mov eax, esi
paul_at_0d07:
    {noimm8s} add esp, 0x3e8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
AdjustVolume_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, esp
    sub esp, 0xc
    {noimm8s} mov ebx, 0xce
    xor edx, edx
    xor esi, esi
    mov dword ptr [ebp - 8], edx
    mov dword ptr [ebp - 0xc], ebx
    jmp paul_at_0d6a
paul_at_0d2e:
    movsx eax, si
    cmp eax, 1
    jne paul_at_0d6a
    movsx eax, word ptr [_gFXVolume]
    cmp eax, 3
    jle paul_at_0d4a
    sub word ptr [_gFXVolume], 4
paul_at_0d4a:
    call LocalSoundPlaying_
    test ax, ax
    jne paul_at_0d65
paul_at_0d54:
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 46]
    call PlayLocalSound_
    jmp paul_at_0d6a
paul_at_0d65:
    call UpdateLocalSound_
paul_at_0d6a:
    call DoPlasma_
    mov edx, dword ptr [_totalclock]
    shl edx, 4
    {noimm8s} and edx, 0x7ff
    push 0
    movsx edx, word ptr [edx*2 + _sintable]
    push 2
    sar edx, 9
    test si, si
    sete al
    {noimm8s} and eax, 0xff
    imul eax, edx
    {noimm8s} mov ebx, 0xd89
    {noimm8s} mov edx, 0x32
    movsx ecx, al
    {noimm8s} mov eax, 0x50
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd8d
    {noimm8s} mov edx, 0x4b
    push 2
    {noimm8s} mov eax, 0x37
    xor ecx, ecx
    call overwritesprite_
    movsx ebx, word ptr [_gMusicVolume]
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    sub eax, 0x5d
    mov edx, ebx
    movsx edi, ax
    sar edx, 0x1f
    mov eax, ebx
    {noimm8s} mov ebx, 3
    idiv ebx
    push 0
    {noimm8s} mov ecx, 0xffffffea
    push 0
    movsx eax, word ptr [_SeqOffsets + 132]
    movsx edx, dx
    mov ebx, edi
    call DrawGunSequence_
    mov edx, dword ptr [_totalclock]
    push 0
    shl edx, 4
    push 2
    {noimm8s} and edx, 0x7ff
    movsx eax, si
    movsx edx, word ptr [edx*2 + _sintable]
    mov dword ptr [ebp - 4], eax
    sar edx, 9
    cmp eax, 1
    sete al
    {noimm8s} and eax, 0xff
    imul eax, edx
    {noimm8s} mov ebx, 0xd8a
    {noimm8s} mov edx, 0x6e
    movsx ecx, al
    {noimm8s} mov eax, 0x50
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd8d
    {noimm8s} mov edx, 0x87
    push 2
    {noimm8s} mov eax, 0x37
    xor ecx, ecx
    call overwritesprite_
    movsx ebx, word ptr [_gFXVolume]
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    sub eax, 0x5d
    mov edx, ebx
    movsx edi, ax
    sar edx, 0x1f
    mov eax, ebx
    {noimm8s} mov ebx, 3
    idiv ebx
    push 0
    {noimm8s} mov ecx, 0x26
    push 0
    movsx eax, word ptr [_SeqOffsets + 132]
    movsx edx, dx
    mov ebx, edi
    call DrawGunSequence_
    imul edi, dword ptr [ebp - 4], 0x3c
    push 0
    {noimm8s} mov ebx, 0xd8c
    xor ecx, ecx
    push 2
    add edi, 0x26
    {noimm8s} mov eax, 0x3c
    mov edx, edi
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd8c
    mov eax, dword ptr [ebp - 0xc]
    push 0xa
    mov edx, edi
    xor ecx, ecx
    call overwritesprite_
    call nextpage_
    cmp byte ptr [_KB_KeyDown + 1], 0
    {disp32} jne paul_at_1026
    cmp byte ptr [_KB_KeyDown + 57], 0
    {disp32} jne paul_at_1026
    cmp byte ptr [_KB_KeyDown + 28], 0
    {disp32} jne paul_at_1026
    cmp byte ptr [_KB_KeyDown + 90], 0
    je paul_at_0f34
    test si, si
    jle paul_at_0f2c
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    dec esi
    call PlayLocalSound_
paul_at_0f2c:
    xor bh, bh
    mov byte ptr [_KB_KeyDown + 90], bh
paul_at_0f34:
    cmp byte ptr [_KB_KeyDown + 91], 0
    je paul_at_0f5d
    movsx eax, si
    cmp eax, 1
    jge paul_at_0f55
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    inc esi
    call PlayLocalSound_
paul_at_0f55:
    xor ch, ch
    mov byte ptr [_KB_KeyDown + 91], ch
paul_at_0f5d:
    mov eax, dword ptr [_totalclock]
    cmp eax, dword ptr [ebp - 8]
    {disp32} jle paul_at_0d6a
    mov eax, dword ptr [_totalclock]
    add eax, 5
    mov dword ptr [ebp - 8], eax
    cmp byte ptr [_KB_KeyDown + 92], 0
    je paul_at_0fb2
    test si, si
    {disp32} jne paul_at_0d2e
    movsx eax, word ptr [_gMusicVolume]
    cmp eax, 3
    jle paul_at_0f9c
    sub word ptr [_gMusicVolume], 4
paul_at_0f9c:
    call SetMusicVolume_
    movsx eax, word ptr [_gMusicVolume]
    call setCDaudiovolume_
    {disp32} jmp paul_at_0d6a
paul_at_0fb2:
    cmp byte ptr [_KB_KeyDown + 93], 0
    je paul_at_100d
    test si, si
    jne paul_at_0fd8
    movsx eax, word ptr [_gMusicVolume]
    {noimm8s} cmp eax, 0xfc
    jge paul_at_0f9c
    add word ptr [_gMusicVolume], 4
    jmp paul_at_0f9c
paul_at_0fd8:
    movsx eax, si
    cmp eax, 1
    {disp32} jne paul_at_0d6a
    movsx eax, word ptr [_gFXVolume]
    {noimm8s} cmp eax, 0xfc
    jge paul_at_0ffa
    add word ptr [_gFXVolume], 4
paul_at_0ffa:
    call LocalSoundPlaying_
    test ax, ax
    {disp32} je paul_at_0d54
    {disp32} jmp paul_at_0d65
paul_at_100d:
    call GetLocalSound_
    cwde
    cmp eax, 0x17
    {disp32} jne paul_at_0d6a
    call StopLocalSound_
    {disp32} jmp paul_at_0d6a
paul_at_1026:
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 1], dl
    mov byte ptr [_KB_KeyDown + 57], dl
    mov byte ptr [_KB_KeyDown + 28], dl
    mov esp, ebp
    {disp32} jmp paul_at_0206
NewGameMenu_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0xcc
    {noimm8s} sub ebp, 0x82
    mov byte ptr [ebp + 0x7e], 0xf
    mov ax, word ptr [_numpages]
    xor edx, edx
    mov dword ptr [ebp + 0x5a], eax
    mov ax, word ptr [_tilesizx + 6938]
    mov dword ptr [ebp + 0x72], edx
    sub eax, 0xa
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13321
    mov dword ptr [ebp + 0x56], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13324
    xor esi, esi
    call fopen_
    mov ebx, eax
    mov edi, eax
    test eax, eax
    je paul_at_10ca
    {noimm8s} mov ebx, 0x7d
    {noimm8s} mov edx, 1
    mov ecx, eax
    lea eax, [ebp - 0x4a]
    call fread_
    cwde
    cmp eax, 0x7d
    {disp32} je paul_at_113a
    {noimm8s} mov ebx, 0x7d
    lea eax, [ebp - 0x4a]
    xor edx, edx
    call memset_
    jmp paul_at_113a
paul_at_10ca:
    {noimm8s} mov ebx, 0x7d
    lea eax, [ebp - 0x4a]
    xor edx, edx
    call memset_
    {noimm8s} mov ebx, 0x4b
    {noimm8s} mov eax, OFFSET FLAT:_GameStats
    xor edx, edx
    call memset_
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13337
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13324
    call fopen_
    mov edi, eax
    test eax, eax
    je paul_at_1141
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 0x7d
    mov ecx, eax
    lea eax, [ebp - 0x4a]
    call fwrite_
    {noimm8s} mov ebx, 5
    {noimm8s} mov edx, 0x4b
    {noimm8s} mov eax, OFFSET FLAT:_GameStats
    mov ecx, edi
    call fwrite_
    {noimm8s} mov ebx, 1
    lea eax, [ebp + 0x7e]
    mov ecx, edi
    mov edx, ebx
    call fwrite_
paul_at_113a:
    mov eax, edi
    call fclose_
paul_at_1141:
    call ClearAllKeys_
paul_at_1146:
    call DoPlasma_
    movsx eax, word ptr [_nScreenHeight]
    push eax
    movsx eax, word ptr [_nScreenWidth]
    movsx edx, word ptr [_tilesizy + 6920]
    push eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    push 0
    push 0
    push 2
    push 0
    {noimm8s} mov ebx, 0x10000
    push 0
    xor ecx, ecx
    lea edx, [eax + 0x3b]
    {noimm8s} push 0xd84
    {noimm8s} mov eax, 0xa00000
    shl edx, 0x10
    xor edi, edi
    call rotatesprite_
    {noimm8s} mov ebx, 0x54
    {noimm8s} mov ecx, 0x5c
    mov dword ptr [ebp + 0x66], ebx
    mov dword ptr [ebp + 0x6a], ecx
    {disp32} jmp paul_at_1227
paul_at_11a8:
    mov eax, dword ptr [_totalclock]
    shl eax, 4
    {noimm8s} and eax, 0x7ff
    push 0
    movsx eax, word ptr [eax*2 + _sintable]
    push 2
    sar eax, 9
    cmp di, si
    sete dl
    {noimm8s} and edx, 0xff
    imul edx, eax
    cmp di, si
    setne al
    {noimm8s} and eax, 0xff
    imul eax, eax, 0x1f
    {noimm8s} mov ebx, 0xd8d
    add eax, edx
    movsx edx, word ptr [ebp + 0x66]
    movsx ecx, al
    {noimm8s} mov eax, 0x37
    call overwritesprite_
    imul ebx, dword ptr [ebp + 0x4a], 0x19
    movsx edx, word ptr [ebp + 0x6a]
    lea eax, [ebp - 0x4a]
    xor ecx, ecx
    add ebx, eax
    {noimm8s} mov eax, 0x3f
    inc edi
    call myprintext_
    mov ecx, dword ptr [ebp + 0x6a]
    mov eax, dword ptr [ebp + 0x66]
    add ecx, 0x16
    {noimm8s} add eax, 0x16
    mov dword ptr [ebp + 0x6a], ecx
    mov dword ptr [ebp + 0x66], eax
paul_at_1227:
    movsx eax, di
    mov dword ptr [ebp + 0x4a], eax
    cmp eax, 5
    {disp32} jl paul_at_11a8
    movsx eax, si
    mov dword ptr [ebp + 0x46], eax
    imul edi, eax, 0x16
    push 0
    {noimm8s} mov ebx, 0xd8c
    xor ecx, ecx
    push 2
    add edi, 0x48
    {noimm8s} mov eax, 0x23
    mov edx, edi
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd8c
    {noimm8s} mov eax, 0xe9
    mov edx, edi
    push 0xa
    xor ecx, ecx
    mov edi, dword ptr [ebp + 0x5a]
    call overwritesprite_
    dec edi
    call nextpage_
    mov dword ptr [ebp + 0x5a], edi
    test di, di
    {disp32} jg paul_at_1146
    cmp byte ptr [_KB_KeyDown + 1], 0
    je paul_at_12aa
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    xor ah, ah
    mov byte ptr [_KB_KeyDown + 1], ah
    {disp32} jmp paul_at_172c
paul_at_12aa:
    cmp byte ptr [_KB_KeyDown + 90], 0
    je paul_at_12db
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    call PlayLocalSound_
    test si, si
    jle paul_at_12ca
    dec esi
    jmp paul_at_12cf
paul_at_12ca:
    {noimm8s} mov esi, 4
paul_at_12cf:
    xor al, al
    mov byte ptr [_KB_KeyDown + 90], al
    {disp32} jmp paul_at_1141
paul_at_12db:
    cmp byte ptr [_KB_KeyDown + 91], 0
    je paul_at_130d
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    mov edi, dword ptr [ebp + 0x46]
    call PlayLocalSound_
    cmp edi, 4
    jge paul_at_12fe
    inc esi
    jmp paul_at_1300
paul_at_12fe:
    xor esi, esi
paul_at_1300:
    xor ch, ch
    mov byte ptr [_KB_KeyDown + 91], ch
    {disp32} jmp paul_at_1141
paul_at_130d:
    cmp byte ptr [_KB_KeyDown + 28], 0
    jne paul_at_1323
    call KB_KeyWaiting_
    test eax, eax
    {disp32} je paul_at_1146
paul_at_1323:
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    cmp byte ptr [_KB_KeyDown + 28], 0
    je paul_at_1340
    call ClearAllKeys_
paul_at_1340:
    movsx eax, si
    mov dword ptr [ebp + 0x36], eax
    mov edx, eax
    shl eax, 2
    sub eax, edx
    shl eax, 3
    add eax, edx
    lea edx, [ebp - 0x4a]
    add edx, eax
    {noimm8s} mov ebx, 0x19
    mov edi, edx
    mov dword ptr [ebp + 0x3a], edx
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov eax, dword ptr [ebp + 0x3a]
    mov dword ptr [ebp + 0x52], ecx
    xor edx, edx
    mov ecx, dword ptr [ebp + 0x36]
    call memset_
    imul edx, ecx, 0x16
    call DoPlasma_
    push 0
    {noimm8s} mov ebx, 0xd8d
    {noimm8s} mov eax, 0x37
    push 2
    add edx, 0x54
    xor ecx, ecx
    xor edi, edi
    call overwritesprite_
    {noimm8s} mov edx, 0x54
    {noimm8s} mov ebx, 0x5c
    mov dword ptr [ebp + 0x76], edx
    mov dword ptr [ebp + 0x6e], ebx
    jmp paul_at_13ff
paul_at_13af:
    push 0
    push 2
    cmp di, si
    setne al
    mov ah, 0x1f
    imul ah
    movsx edx, word ptr [ebp + 0x76]
    {noimm8s} mov ebx, 0xd8d
    movsx ecx, al
    {noimm8s} mov eax, 0x37
    call overwritesprite_
    imul ebx, dword ptr [ebp + 0x3e], 0x19
    lea eax, [ebp - 0x4a]
    movsx edx, word ptr [ebp + 0x6e]
    add ebx, eax
    xor ecx, ecx
    {noimm8s} mov eax, 0x3f
    inc edi
    call myprintext_
    mov edx, dword ptr [ebp + 0x6e]
    mov ebx, dword ptr [ebp + 0x76]
    add edx, 0x16
    add ebx, 0x16
    mov dword ptr [ebp + 0x6e], edx
    mov dword ptr [ebp + 0x76], ebx
paul_at_13ff:
    movsx eax, di
    mov dword ptr [ebp + 0x3e], eax
    cmp eax, 5
    jl paul_at_13af
paul_at_140a:
    movsx eax, si
    imul eax, eax, 0x16
    push 0
    {noimm8s} mov ebx, 0xd8c
    xor ecx, ecx
    lea edi, [eax + 0x48]
    push 2
    {noimm8s} mov eax, 0x23
    mov edx, edi
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd8c
    {noimm8s} mov eax, 0xe9
    push 0xa
    mov edx, edi
    xor ecx, ecx
    call overwritesprite_
    call nextpage_
paul_at_1446:
    call KB_KeyWaiting_
    test eax, eax
    {disp32} je paul_at_1567
    call KB_Getch_
    movsx bx, al
    test bx, bx
    jne paul_at_1468
    call KB_Getch_
    jmp paul_at_1446
paul_at_1468:
    movsx ecx, bx
    cmp ecx, 0xd
    {disp32} je paul_at_161b
    {noimm8s} mov eax, 4
    xor edx, edx
    call PlayLocalSound_
    cmp ecx, 8
    jne paul_at_14bc
    movsx eax, si
    imul eax, eax, 0x19
    movsx edx, word ptr [ebp + 0x72]
    add eax, edx
    xor ch, ch
    mov byte ptr [eax + ebp - 0x4a], ch
    mov eax, dword ptr [ebp + 0x72]
    test ax, ax
    jle paul_at_14a5
    mov edx, eax
    dec edx
    mov dword ptr [ebp + 0x72], edx
paul_at_14a5:
    movsx eax, si
    imul edx, eax, 0x19
    movsx eax, word ptr [ebp + 0x72]
    add eax, edx
    xor dl, dl
    mov byte ptr [eax + ebp - 0x4a], dl
    {disp32} jmp paul_at_1567
paul_at_14bc:
    cmp ecx, 0x1b
    jne paul_at_14e7
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    xor cl, cl
    call PlayLocalSound_
    call KB_ClearKeysDown_
    call KB_FlushKeyboardQueue_
    mov byte ptr [_KB_KeyDown + 1], cl
    {disp32} jmp paul_at_172c
paul_at_14e7:
    cmp ecx, 0x30
    jl paul_at_14f1
    cmp ecx, 0x39
    jle paul_at_1513
paul_at_14f1:
    movsx eax, bx
    cmp eax, 0x41
    jl paul_at_14fe
    cmp eax, 0x5a
    jle paul_at_1513
paul_at_14fe:
    movsx eax, bx
    cmp eax, 0x61
    jl paul_at_150b
    cmp eax, 0x7a
    jle paul_at_1513
paul_at_150b:
    movsx eax, bx
    cmp eax, 0x20
    jne paul_at_1567
paul_at_1513:
    movsx eax, bx
    call _toupper_
    mov ebx, eax
    movsx eax, word ptr [ebp + 0x72]
    cmp eax, 0x18
    jge paul_at_1567
    movsx edx, si
    imul edx, edx, 0x19
    mov ecx, dword ptr [ebp + 0x72]
    add eax, edx
    inc ecx
    mov byte ptr [eax + ebp - 0x4a], bl
    movsx eax, cx
    add eax, edx
    xor bl, bl
    mov byte ptr [eax + ebp - 0x4a], bl
    lea eax, [ebp - 0x4a]
    mov dword ptr [ebp + 0x72], ecx
    add eax, edx
    movsx ebx, word ptr [ebp + 0x56]
    call MyGetStringWidth_
    cmp eax, ebx
    jle paul_at_1567
    mov edi, ecx
    dec edi
    movsx eax, di
    add edx, eax
    xor bh, bh
    mov dword ptr [ebp + 0x72], edi
    mov byte ptr [edx + ebp - 0x4a], bh
paul_at_1567:
    call DoPlasma_
    mov eax, dword ptr [_totalclock]
    mov edx, dword ptr [_totalclock]
    {noimm8s} mov ebx, 0x1e
    sar edx, 0x1f
    idiv ebx
    xor edi, edi
    and eax, 1
    {noimm8s} mov edx, 0x5c
    mov dword ptr [ebp + 0x7a], eax
    {noimm8s} mov eax, 0x54
    mov dword ptr [ebp + 0x5e], edx
    jmp paul_at_1608
paul_at_1598:
    push 0
    push 2
    cmp di, si
    setne al
    mov ah, 0x1f
    imul ah
    movsx edx, word ptr [ebp + 0x62]
    {noimm8s} mov ebx, 0xd8d
    movsx ecx, al
    {noimm8s} mov eax, 0x37
    call overwritesprite_
    imul ebx, dword ptr [ebp + 0x42], 0x19
    lea eax, [ebp - 0x4a]
    add ebx, eax
    movsx eax, word ptr [ebp + 0x5e]
    xor ecx, ecx
    mov dword ptr [ebp + 0x4e], eax
    mov edx, eax
    {noimm8s} mov eax, 0x3f
    call myprintext_
    cmp word ptr [ebp + 0x7a], 0
    je paul_at_15f6
    cmp di, si
    jne paul_at_15f6
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 13341
    mov edx, dword ptr [ebp + 0x4e]
    cwde
    xor ecx, ecx
    call myprintext_
paul_at_15f6:
    mov ecx, dword ptr [ebp + 0x5e]
    mov eax, dword ptr [ebp + 0x62]
    inc edi
    add ecx, 0x16
    {noimm8s} add eax, 0x16
    mov dword ptr [ebp + 0x5e], ecx
paul_at_1608:
    mov dword ptr [ebp + 0x62], eax
    movsx eax, di
    mov dword ptr [ebp + 0x42], eax
    cmp eax, 5
    jl paul_at_1598
    {disp32} jmp paul_at_140a
paul_at_161b:
    movsx edx, si
    mov ebx, edx
    shl ebx, 2
    sub ebx, edx
    shl ebx, 3
    movsx eax, word ptr [ebp + 0x72]
    add ebx, edx
    add eax, ebx
    xor dh, dh
    mov byte ptr [eax + ebp - 0x4a], dh
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    xor cl, cl
    call PlayLocalSound_
    mov byte ptr [_KB_KeyDown + 28], cl
    cmp byte ptr [ebx + ebp - 0x4a], 0
    {disp32} je paul_at_172c
    cmp word ptr [ebp + 0x52], 0
    je paul_at_168c
    call DoPlasma_
    push 0x1b
    push 0x4e
    push 0xd
    push 0x59
    {noimm8s} push OFFSET FLAT:__nullarea + 13343
    {noimm8s} push OFFSET FLAT:__nullarea + 13347
    push 4
    push 2
    call Query_
    cwde
    add esp, 0x20
    cmp eax, 2
    {disp32} jge paul_at_172c
paul_at_168c:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13372
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13324
    call fopen_
    mov edi, eax
    test eax, eax
    {disp32} je paul_at_172c
    {noimm8s} mov ebx, 0x4b
    {noimm8s} mov eax, OFFSET FLAT:_GameStats
    xor edx, edx
    {noimm8s} mov ecx, 1
    call memset_
    mov al, 1
    {noimm8s} mov ebx, 0x7d
    {noimm8s} mov edx, 1
    mov word ptr [_GameStats + 1], cx
    mov byte ptr [_GameStats], al
    mov ecx, edi
    lea eax, [ebp - 0x4a]
    call fwrite_
    {noimm8s} mov edx, 0x7d
    mov eax, edi
    xor ebx, ebx
    call fseek_
    movsx edx, si
    mov eax, edx
    shl eax, 2
    add eax, edx
    mov edx, eax
    shl eax, 4
    sub eax, edx
    {noimm8s} mov ebx, 1
    mov edx, eax
    mov eax, edi
    mov ecx, edi
    call fseek_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 0x4b
    {noimm8s} mov eax, OFFSET FLAT:_GameStats
    call fwrite_
    mov eax, edi
    call fclose_
    movsx edx, si
    jmp paul_at_1731
paul_at_172c:
    {noimm8s} mov edx, 0xffffffff
paul_at_1731:
    mov eax, edx
paul_at_1733:
    lea esp, [ebp + 0x82]
    {disp32} jmp paul_at_0206
LoadGameMenu_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x8c
    {noimm8s} sub ebp, 0x82
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13324
    mov dword ptr [ebp + 0x7a], edx
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13321
    call fopen_
    mov esi, eax
    test eax, eax
    je paul_at_1789
    {noimm8s} mov ebx, 0x7d
    {noimm8s} mov edx, 1
    mov ecx, eax
    lea eax, [ebp - 0xa]
    call fread_
    mov eax, esi
    call fclose_
    jmp paul_at_1798
paul_at_1789:
    {noimm8s} mov ebx, 0x7d
    lea eax, [ebp - 0xa]
    xor edx, edx
    call memset_
paul_at_1798:
    call DoPlasma_
    push 0
    {noimm8s} mov ebx, 0xd85
    {noimm8s} mov edx, 0x3b
    {noimm8s} mov eax, 0x50
    push 2
    xor ecx, ecx
    {noimm8s} mov edi, 0x54
    call overwritesprite_
    {noimm8s} mov ebx, 0x5c
    xor esi, esi
    mov dword ptr [ebp + 0x7e], ebx
    jmp paul_at_1844
paul_at_17c8:
    mov ebx, dword ptr [_totalclock]
    shl ebx, 4
    push 0
    {noimm8s} and ebx, 0x7ff
    push 2
    movsx ebx, word ptr [ebx*2 + _sintable]
    mov ecx, dword ptr [ebp + 0x7a]
    sar ebx, 9
    cmp si, cx
    sete dl
    {noimm8s} and edx, 0xff
    imul ebx, edx
    cmp si, cx
    setne dl
    {noimm8s} and edx, 0xff
    imul edx, edx, 0x1f
    {noimm8s} mov eax, 0x37
    add edx, ebx
    {noimm8s} mov ebx, 0xd8d
    movsx ecx, dl
    movsx edx, di
    call overwritesprite_
    imul edx, dword ptr [ebp + 0x76], 0x19
    {noimm8s} mov eax, 0x3f
    lea ebx, [ebp - 0xa]
    xor ecx, ecx
    add ebx, edx
    movsx edx, word ptr [ebp + 0x7e]
    call myprintext_
    mov edx, dword ptr [ebp + 0x7e]
    inc esi
    add edx, 0x16
    add edi, 0x16
    mov dword ptr [ebp + 0x7e], edx
paul_at_1844:
    movsx eax, si
    mov dword ptr [ebp + 0x76], eax
    cmp eax, 5
    {disp32} jl paul_at_17c8
    movsx esi, word ptr [ebp + 0x7a]
    imul esi, esi, 0x16
    push 0
    {noimm8s} mov ebx, 0xd8c
    {noimm8s} mov eax, 0x23
    push 2
    add esi, 0x48
    xor ecx, ecx
    mov edx, esi
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd8c
    {noimm8s} mov eax, 0xe9
    push 0xa
    mov edx, esi
    xor ecx, ecx
    call overwritesprite_
    call nextpage_
    cmp byte ptr [_KB_KeyDown + 1], 0
    je paul_at_18ba
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    xor dh, dh
    mov byte ptr [_KB_KeyDown + 1], dh
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp paul_at_1733
paul_at_18ba:
    cmp byte ptr [_KB_KeyDown + 90], 0
    je paul_at_18f1
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    mov ecx, dword ptr [ebp + 0x7a]
    call PlayLocalSound_
    test cx, cx
    jle paul_at_18e2
    mov edi, ecx
    dec edi
    mov dword ptr [ebp + 0x7a], edi
    jmp paul_at_18e9
paul_at_18e2:
    {noimm8s} mov dword ptr [ebp + 0x7a], 4
paul_at_18e9:
    xor dh, dh
    mov byte ptr [_KB_KeyDown + 90], dh
paul_at_18f1:
    cmp byte ptr [_KB_KeyDown + 91], 0
    je paul_at_1924
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    call PlayLocalSound_
    movsx eax, word ptr [ebp + 0x7a]
    cmp eax, 4
    jge paul_at_1917
    inc dword ptr [ebp + 0x7a]
    jmp paul_at_191c
paul_at_1917:
    xor eax, eax
    mov dword ptr [ebp + 0x7a], eax
paul_at_191c:
    xor bh, bh
    mov byte ptr [_KB_KeyDown + 91], bh
paul_at_1924:
    cmp byte ptr [_KB_KeyDown + 28], 0
    {disp32} je paul_at_1798
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    xor ch, ch
    call PlayLocalSound_
    mov byte ptr [_KB_KeyDown + 28], ch
    call KB_ClearKeysDown_
    call KB_FlushKeyboardQueue_
    movsx eax, word ptr [ebp + 0x7a]
    imul eax, eax, 0x19
    cmp byte ptr [eax + ebp - 0xa], 0
    je paul_at_1977
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    mov eax, dword ptr [ebp + 0x7a]
    {disp32} jmp paul_at_1733
paul_at_1977:
    {noimm8s} mov eax, 4
    xor edx, edx
    call PlayLocalSound_
    {disp32} jmp paul_at_1798
ResetKeyTimer_:
    mov eax, dword ptr [_totalclock]
    {noimm8s} add eax, 0x960
    mov dword ptr [_keytimer], eax
    ret
ResetZoom_:
    push edx
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 62]
    mov dword ptr [_zoomsize], edx
    call PlayLocalSound_
    pop edx
    ret
paul_dispatch_19b0:
    .long paul_at_1c87
paul_dispatch_19b4:
    .long paul_at_1cc1
paul_dispatch_19b8:
    .long paul_at_1ced
paul_dispatch_19bc:
    .long paul_at_1d03
paul_dispatch_19c0:
    .long paul_at_1d32
Menu_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    push eax
    call GrabPalette_
    {noimm8s} mov ebp, 0x3e
    movsx ecx, word ptr [_nScreenHeight]
    movsx ebx, word ptr [_nScreenWidth]
    xor esi, esi
    xor edx, edx
    xor eax, eax
    dec ecx
    dec ebx
    mov dword ptr [esp + 0x14], esi
    call setview_
    xor ah, ah
    mov byte ptr [_KB_KeyDown + 1], ah
    call MuteSounds_
    call StopLocalSound_
    call ResetKeyTimer_
    call KB_FlushKeyboardQueue_
    call KB_ClearKeysDown_
    call ResetZoom_
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov edx, 1
    lea eax, [esp + 4]
    call memset_
    cmp dword ptr [_nNetPlayerCount], 0
    je paul_at_1a43
    mov word ptr [esp + 6], si
    mov word ptr [esp + 4], si
paul_at_1a43:
    movsx eax, si
    cmp word ptr [esp + eax*2 + 4], 0
    jne paul_at_1a5b
    inc esi
    movsx eax, si
    cmp eax, 5
    jne paul_at_1a43
    xor esi, esi
    jmp paul_at_1a43
paul_at_1a5b:
    mov ebx, dword ptr [_zoomsize]
    {noimm8s} cmp ebx, 0x10000
    jge paul_at_1a87
    lea ecx, [ebx + 0x1000]
    mov dword ptr [_zoomsize], ecx
    {noimm8s} cmp ecx, 0x10000
    jl paul_at_1a87
    {noimm8s} mov dword ptr [_zoomsize], 0x10000
paul_at_1a87:
    cmp word ptr [esp], 0
    jne paul_at_1aa5
    mov eax, dword ptr [_totalclock]
    cmp eax, dword ptr [_keytimer]
    jle paul_at_1aa5
    {noimm8s} mov eax, 9
    {disp32} jmp paul_at_1ddc
paul_at_1aa5:
    call DoPlasma_
    movsx edx, word ptr [_tilesizy + 6920]
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov edx, 0x3b
    sub edx, eax
    xor edi, edi
    mov dword ptr [esp + 0x10], edx
    {disp32} jmp paul_at_1b66
paul_at_1acc:
    movsx eax, si
    cmp edi, eax
    jne paul_at_1aed
    mov eax, dword ptr [_totalclock]
    shl eax, 4
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 9
    jmp paul_at_1afe
paul_at_1aed:
    cmp word ptr [esp + edi*2 + 4], 0
    jne paul_at_1afc
    {noimm8s} mov eax, 0x19
    jmp paul_at_1afe
paul_at_1afc:
    xor eax, eax
paul_at_1afe:
    movsx edx, word ptr [_nScreenHeight]
    push edx
    movsx edx, word ptr [_nScreenWidth]
    push edx
    push 0
    push 0
    mov ecx, dword ptr [esp + 0x20]
    mov ebx, dword ptr [edi*4 + _picanm + 13840]
    push 2
    movsx eax, al
    {noimm8s} and ebx, 0xff0000ff
    push 0
    mov dword ptr [edi*4 + _picanm + 13840], ebx
    mov ebx, dword ptr [_zoomsize]
    push eax
    mov eax, edi
    movsx edx, word ptr [edi*2 + _tilesizy + 6920]
    {noimm8s} add eax, 0xd84
    add edx, ecx
    cwde
    shl edx, 0x10
    push eax
    xor ecx, ecx
    {noimm8s} mov eax, 0xa00000
    call rotatesprite_
    mov eax, dword ptr [esp + 0x10]
    add eax, 0x16
    inc edi
    mov dword ptr [esp + 0x10], eax
paul_at_1b66:
    cmp edi, 5
    {disp32} jl paul_at_1acc
    movsx eax, si
    imul eax, eax, 0x16
    push 0
    {noimm8s} mov ebx, 0xd8c
    xor ecx, ecx
    lea edi, [eax + 0x2f]
    push 2
    mov edx, edi
    mov eax, ebp
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd8c
    lea eax, [ebp + 0x92]
    push 0xa
    mov edx, edi
    xor ecx, ecx
    call overwritesprite_
    call nextpage_
    xor edi, edi
    jmp paul_at_1be9
paul_at_1bad:
    movsx eax, bx
    cmp byte ptr [eax + _KB_KeyDown], 0
    je paul_at_1be8
paul_at_1bb9:
    call ResetKeyTimer_
    movsx eax, si
    cmp eax, edi
    je paul_at_1bf8
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    call PlayLocalSound_
    movsx eax, word ptr [edi*2 + _nMenuKeys]
    xor dh, dh
    mov byte ptr [eax + _KB_KeyDown], dh
    mov esi, edi
    jmp paul_at_1bf8
paul_at_1be8:
    inc edi
paul_at_1be9:
    lea edx, [edi + edi]
    mov bx, word ptr [edx + _nMenuKeys]
    test bx, bx
    jne paul_at_1bad
paul_at_1bf8:
    cmp byte ptr [_KB_KeyDown + 1], 0
    je paul_at_1c30
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    xor ch, ch
    call PlayLocalSound_
    mov byte ptr [_KB_KeyDown + 1], ch
    cmp word ptr [esp], 0
    jne paul_at_1c26
    {noimm8s} mov edi, 4
    jmp paul_at_1bb9
paul_at_1c26:
    {noimm8s} mov esi, 0xffffffff
    {disp32} jmp paul_at_1da9
paul_at_1c30:
    cmp byte ptr [_KB_KeyDown + 57], 0
    jne paul_at_1c42
    cmp byte ptr [_KB_KeyDown + 28], 0
    je paul_at_1c4f
paul_at_1c42:
    {noimm8s} mov dword ptr [esp + 0x14], 1
    {disp32} jmp paul_at_1d12
paul_at_1c4f:
    cmp word ptr [esp + 0x14], 0
    {disp32} je paul_at_1d12
    xor edi, edi
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    mov dword ptr [esp + 0x14], edi
    call PlayLocalSound_
    cmp si, 4
    {disp32} ja paul_at_1d08
    xor eax, eax
    mov ax, si
    jmp dword ptr cs:[eax*4 + paul_dispatch_19b0]
paul_at_1c87:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    {disp32} jg paul_at_1d08
    call NewGameMenu_
    mov word ptr [_SavePosition], ax
    cwde
    cmp eax, -1
    je paul_at_1d08
    {noimm8s} mov eax, 1
    {noimm8s} mov esi, 1
    call FadeOut_
    call StopAllSounds_
    {disp32} jmp paul_at_1da9
paul_at_1cc1:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jg paul_at_1d08
    call LoadGameMenu_
    mov word ptr [_SavePosition], ax
    cwde
    cmp eax, -1
    je paul_at_1d08
    call StopAllSounds_
    {noimm8s} mov esi, 2
    {disp32} jmp paul_at_1da9
paul_at_1ced:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jg paul_at_1d08
    {noimm8s} mov esi, 3
    {disp32} jmp paul_at_1da9
paul_at_1d03:
    call AdjustVolume_
paul_at_1d08:
    call ResetZoom_
    call ResetKeyTimer_
paul_at_1d12:
    cmp byte ptr [_KB_KeyDown + 90], 0
    je paul_at_1d4c
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    call PlayLocalSound_
    test si, si
    jle paul_at_1d3b
    dec esi
    jmp paul_at_1d40
paul_at_1d32:
    call StopAllSounds_
    xor esi, esi
    jmp paul_at_1da9
paul_at_1d3b:
    {noimm8s} mov esi, 4
paul_at_1d40:
    xor al, al
    mov byte ptr [_KB_KeyDown + 90], al
    call ResetKeyTimer_
paul_at_1d4c:
    cmp byte ptr [_KB_KeyDown + 91], 0
    je paul_at_1d7e
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    call PlayLocalSound_
    movsx eax, si
    cmp eax, 4
    jge paul_at_1d6f
    inc esi
    jmp paul_at_1d71
paul_at_1d6f:
    xor esi, esi
paul_at_1d71:
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 91], dl
    call ResetKeyTimer_
paul_at_1d7e:
    cmp byte ptr [_KB_KeyDown + 92], 0
    je paul_at_1d8f
    xor bl, bl
    mov byte ptr [_KB_KeyDown + 92], bl
paul_at_1d8f:
    cmp byte ptr [_KB_KeyDown + 93], 0
    {disp32} je paul_at_1a43
    xor cl, cl
    mov byte ptr [_KB_KeyDown + 93], cl
    {disp32} jmp paul_at_1a43
paul_at_1da9:
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call MySetView_
    movsx eax, si
paul_at_1ddc:
    add esp, 0x18
    {disp32} jmp paul_at_0206
GameLoad2_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 0x4b
    mov ecx, eax
    {noimm8s} mov eax, OFFSET FLAT:_GameStats
    call fread_
    mov edx, dword ptr [_nLocalPlayer]
    mov ax, word ptr [_GameStats + 1]
    mov word ptr [edx*2 + _nPlayerWeapons], ax
    mov eax, edx
    shl eax, 6
    mov di, word ptr [_GameStats + 3]
    mov word ptr [eax + _PlayerList + 50], di
    mov di, word ptr [_GameStats + 5]
    movsx eax, word ptr [eax + _PlayerList + 34]
    mov word ptr [edx*2 + _nPlayerClip], di
    cmp eax, 6
    jl paul_at_1e46
    {noimm8s} mov eax, 6
paul_at_1e46:
    mov edx, eax
    mov eax, dword ptr [_nLocalPlayer]
    mov edi, eax
    {noimm8s} mov ecx, 0x40
    shl edi, 6
    {noimm8s} mov esi, OFFSET FLAT:_GameStats + 9
    {noimm8s} add edi, OFFSET FLAT:_PlayerList
    mov word ptr [eax*2 + _nPistolClip], dx
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    mov eax, dword ptr [_nLocalPlayer]
    mov dx, word ptr [_GameStats + 7]
    mov word ptr [eax*2 + _nPlayerItem], dx
    mov dx, word ptr [_GameStats + 73]
    mov word ptr [eax*2 + _nPlayerLives], dx
    movsx edx, word ptr [eax*2 + _nPlayerItem]
    call SetPlayerItem_
    movsx eax, word ptr [_nLocalPlayer]
    call CheckClip_
    {disp32} jmp paul_at_0207
GameLoad_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    {noimm8s} mov ebx, 0x4b
    {noimm8s} mov eax, OFFSET FLAT:_GameStats
    xor edx, edx
    call memset_
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13321
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13324
    call fopen_
    mov ecx, eax
    test eax, eax
    jne paul_at_1eee
    xor eax, eax
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
paul_at_1eee:
    {noimm8s} mov edx, 0x7d
    xor ebx, ebx
    call fseek_
    movsx edx, si
    mov eax, edx
    shl eax, 2
    add eax, edx
    mov edx, eax
    shl eax, 4
    sub eax, edx
    {noimm8s} mov ebx, 1
    mov edx, eax
    mov eax, ecx
    call fseek_
    mov eax, ecx
    call GameLoad2_
    mov eax, ecx
    call fclose_
    movsx ax, byte ptr [_GameStats]
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
GameSave2_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, eax
    {noimm8s} mov ebx, 0x4b
    {noimm8s} mov eax, OFFSET FLAT:_GameStats
    xor edx, edx
    call memset_
    mov al, byte ptr [_levelnew]
    mov byte ptr [_GameStats], al
    mov eax, dword ptr [_nLocalPlayer]
    mov dx, word ptr [eax*2 + _nPlayerWeapons]
    mov word ptr [_GameStats + 1], dx
    mov edx, eax
    shl edx, 6
    mov si, word ptr [edx + _PlayerList + 50]
    {noimm8s} mov ecx, 0x40
    mov word ptr [_GameStats + 3], si
    mov si, word ptr [eax*2 + _nPlayerClip]
    {noimm8s} mov edi, OFFSET FLAT:_GameStats + 9
    mov word ptr [_GameStats + 5], si
    mov si, word ptr [eax*2 + _nPlayerItem]
    {noimm8s} mov ebx, 1
    mov word ptr [_GameStats + 7], si
    {noimm8s} mov esi, OFFSET FLAT:_PlayerList
    mov ax, word ptr [eax*2 + _nPlayerLives]
    add esi, edx
    mov word ptr [_GameStats + 73], ax
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    {noimm8s} mov edx, 0x4b
    {noimm8s} mov eax, OFFSET FLAT:_GameStats
    mov ecx, ebp
    call fwrite_
    {disp32} jmp paul_at_0206
GameSave_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    test ax, ax
    jl paul_at_203f
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13372
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13324
    call fopen_
    mov ecx, eax
    test eax, eax
    je paul_at_203f
    {noimm8s} mov edx, 0x7d
    xor ebx, ebx
    call fseek_
    movsx edx, si
    mov eax, edx
    shl eax, 2
    add eax, edx
    mov edx, eax
    shl eax, 4
    sub eax, edx
    {noimm8s} mov ebx, 1
    mov edx, eax
    mov eax, ecx
    call fseek_
    mov eax, ecx
    call GameSave2_
    mov eax, ecx
    call fclose_
paul_at_203f:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
LoadCinemaPalette_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0x10
    mov ecx, eax
    lea ecx, [eax - 1]
    test ecx, ecx
    jl paul_at_20a9
    cmp ecx, 0x10
    jge paul_at_20a9
    mov edi, esp
    mov esi, dword ptr [ecx*4 + _cinpalfname]
    {noimm8s} mov edx, 1
    push edi
paul_at_2069:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je paul_at_2081
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne paul_at_2069
paul_at_2081:
    pop edi
    mov eax, esp
    call kopen4load_
    mov esi, eax
    test eax, eax
    jl paul_at_20a9
    {noimm8s} mov ebx, 0x300
    {noimm8s} mov edx, OFFSET FLAT:_cinemapal
    call kread_
    mov eax, esi
    call kclose_
    mov eax, ecx
    jmp paul_at_20ae
paul_at_20a9:
    {noimm8s} mov eax, 0xfffffffe
paul_at_20ae:
    add esp, 0x10
    {disp32} jmp paul_at_0207
StartCinemaFadeIn_:
    {disp32} jmp BlackOut_
IncrementCinemaFadeIn_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} mov edx, OFFSET FLAT:_cinemapal
    {noimm8s} mov ebx, OFFSET FLAT:_curpal
    xor esi, esi
    mov dword ptr [_dest], edx
    mov dword ptr [_cur], ebx
    xor ebx, ebx
paul_at_20da:
    mov eax, dword ptr [_cur]
    mov edx, dword ptr [_dest]
    mov cl, byte ptr [eax]
    mov ch, byte ptr [edx]
    inc ebx
    cmp cl, ch
    jae paul_at_20f6
    mov dh, cl
    inc dh
    mov byte ptr [eax], dh
    jmp paul_at_2101
paul_at_20f6:
    jbe paul_at_2100
    mov dl, cl
    dec dl
    mov byte ptr [eax], dl
    jmp paul_at_2101
paul_at_2100:
    dec ebx
paul_at_2101:
    mov ecx, dword ptr [_cur]
    mov edi, dword ptr [_dest]
    inc esi
    inc ecx
    inc edi
    mov dword ptr [_cur], ecx
    mov dword ptr [_dest], edi
    {noimm8s} cmp esi, 0x300
    jl paul_at_20da
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    call MySetPalette_
    mov eax, ebx
    {disp32} jmp paul_at_0207
CinemaFadeIn_:
    push edx
    call BlackOut_
paul_at_213b:
    call IncrementCinemaFadeIn_
    mov edx, eax
    {noimm8s} mov eax, 2
    call WaitTicks_
    test dx, dx
    jne paul_at_213b
    pop edx
    ret
ComputeCinemaText_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    xor edx, edx
    mov dword ptr [_linecount], edx
paul_at_2160:
    mov edx, dword ptr [_linecount]
    movsx ebx, cx
    add edx, ebx
    mov eax, dword ptr [edx*4 + _gString]
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13376
    call strcmp_
    test eax, eax
    je paul_at_21bb
    mov eax, dword ptr [_linecount]
    add eax, ebx
    mov eax, dword ptr [eax*4 + _gString]
    call MyGetStringWidth_
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov edx, 0xa0
    sub edx, eax
    mov eax, dword ptr [_linecount]
    lea ebx, [eax + 1]
    mov word ptr [eax*2 + _nLeft], dx
    mov dword ptr [_linecount], ebx
    jmp paul_at_2160
paul_at_21bb:
    mov ax, word ptr [_linecount]
    imul eax, eax, 0xa
    {noimm8s} mov word ptr [_nCrawlY], 0xc7
    mov word ptr [_nHeight], ax
    call ClearAllKeys_
    pop edx
    pop ecx
    pop ebx
    ret
ReadyCinemaText_:
    push ebx
    push ecx
    push edx
    mov ebx, eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13380
    call FindGString_
    cwde
    mov dword ptr [_line], eax
    test eax, eax
    jl paul_at_223a
    {noimm8s} mov ecx, OFFSET FLAT:__nullarea + 13376
paul_at_21fa:
    test bx, bx
    je paul_at_222e
paul_at_21ff:
    mov eax, dword ptr [_line]
    mov edx, ecx
    mov eax, dword ptr [eax*4 + _gString]
    call strcmp_
    mov edx, dword ptr [_line]
    inc edx
    test eax, eax
    je paul_at_2225
    mov dword ptr [_line], edx
    jmp paul_at_21ff
paul_at_2225:
    mov dword ptr [_line], edx
    dec ebx
    jmp paul_at_21fa
paul_at_222e:
    movsx eax, word ptr [_line]
    call ComputeCinemaText_
paul_at_223a:
    pop edx
    pop ecx
    pop ebx
    ret
AdvanceCinemaText_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov ax, word ptr [_nCDTrackLength]
    movsx edx, word ptr [_nHeight]
    mov dword ptr [esp], eax
    movsx eax, word ptr [_nCrawlY]
    add eax, edx
    test eax, eax
    setg al
    {noimm8s} and eax, 0xff
    mov esi, eax
    jne paul_at_2280
    mov edx, dword ptr [esp]
    test dx, dx
    {disp32} je paul_at_2326
    {disp32} jle paul_at_2326
paul_at_2280:
    mov eax, dword ptr [_totalclock]
    add eax, 0xe
    mov dword ptr [_nextclock], eax
    test esi, esi
    jle paul_at_22e1
    movsx esi, word ptr [_nCrawlY]
    xor edi, edi
    xor ebp, ebp
    jmp paul_at_22ca
paul_at_229e:
    cmp esi, -0xa
    jl paul_at_22c3
    mov ebx, dword ptr [_line]
    movsx edx, si
    add ebx, edi
    movsx eax, word ptr [ebp + _nLeft]
    xor ecx, ecx
    mov ebx, dword ptr [ebx*4 + _gString]
    call myprintext_
paul_at_22c3:
    add ebp, 2
    inc edi
    add esi, 0xa
paul_at_22ca:
    cmp edi, dword ptr [_linecount]
    jge paul_at_22da
    {noimm8s} cmp esi, 0xc7
    jle paul_at_229e
paul_at_22da:
    dec word ptr [_nCrawlY]
paul_at_22e1:
    mov esi, dword ptr [esp]
    mov di, word ptr [_nCDTrackLength]
paul_at_22eb:
    cmp byte ptr [_KB_KeyDown + 1], 0
    jne paul_at_2326
    cmp byte ptr [_KB_KeyDown + 28], 0
    jne paul_at_2326
    cmp byte ptr [_KB_KeyDown + 57], 0
    jne paul_at_2326
    test si, si
    je paul_at_2317
    test di, di
    jne paul_at_2317
paul_at_2310:
    {noimm8s} mov eax, 1
    jmp paul_at_2328
paul_at_2317:
    mov eax, dword ptr [_nextclock]
    cmp eax, dword ptr [_totalclock]
    jg paul_at_22eb
    jmp paul_at_2310
paul_at_2326:
    xor eax, eax
paul_at_2328:
    add esp, 4
    {disp32} jmp paul_at_0206
DoCinemaText_:
    push ebx
    push ecx
    push edx
    cwde
    call ReadyCinemaText_
paul_at_2339:
    push 0
    movsx ebx, word ptr [_cinematile]
    xor ecx, ecx
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    call AdvanceCinemaText_
    movsx ebx, ax
    call WaitVBL_
    call nextpage_
    test ebx, ebx
    jne paul_at_2339
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
paul_dispatch_236c:
    .long paul_at_23c7
paul_dispatch_2370:
    .long paul_at_2469
paul_dispatch_2374:
    .long paul_at_2484
paul_dispatch_2378:
    .long paul_at_249c
paul_dispatch_237c:
    .long paul_at_24b7
paul_dispatch_2380:
    .long paul_at_24d2
paul_dispatch_2384:
    .long paul_at_24e1
paul_dispatch_2388:
    .long paul_at_24ed
paul_dispatch_238c:
    .long paul_at_24f6
paul_dispatch_2390:
    .long paul_at_24fa
paul_dispatch_2394:
    .long paul_at_2501
paul_dispatch_2398:
    .long paul_at_2508
paul_dispatch_239c:
    .long paul_at_250f
paul_dispatch_23a0:
    .long paul_at_2516
GoToTheCinema_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0x1c
    mov esi, eax
    call UnmaskStatus_
    lea eax, [esi - 1]
    cmp eax, 6
    {disp32} ja paul_at_25b6
    jmp dword ptr cs:[eax*4 + paul_dispatch_236c]
paul_at_23c7:
    {noimm8s} mov eax, 1
    {noimm8s} mov ebx, 0xd7e
paul_at_23d1:
    call LoadCinemaPalette_
    mov word ptr [_cinematile], bx
paul_at_23dd:
    xor eax, eax
    call FadeOut_
    call StopAllSounds_
    call NoClip_
    push 0
    {noimm8s} mov ecx, 0x64
    {noimm8s} mov ebx, 0x2fc
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    call nextpage_
    mov ah, 1
    mov dl, 0x10
    mov ebx, esp
    mov byte ptr [esp], ah
    mov byte ptr [esp + 1], dl
    xor dh, dh
    {noimm8s} mov eax, 0x10
    mov byte ptr [esp + 5], dh
    mov edx, esp
    xor ecx, ecx
    call int386_
    push 0
    movsx ebx, word ptr [_cinematile]
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    call nextpage_
    call CinemaFadeIn_
    call ClearAllKeys_
    {noimm8s} mov edx, 0xffffffff
    lea eax, [esi - 1]
    mov ebx, edx
    cmp eax, 6
    {disp32} ja paul_at_251d
    jmp dword ptr cs:[eax*4 + paul_dispatch_2388]
paul_at_2469:
    {noimm8s} mov eax, 2
    {noimm8s} mov edx, 0xd7c
paul_at_2473:
    call LoadCinemaPalette_
    mov word ptr [_cinematile], dx
    {disp32} jmp paul_at_23dd
paul_at_2484:
    {noimm8s} mov eax, 3
    call LoadCinemaPalette_
    {noimm8s} mov word ptr [_cinematile], 0xd79
    {disp32} jmp paul_at_23dd
paul_at_249c:
    {noimm8s} mov eax, 4
    {noimm8s} mov edi, 0xd75
    call LoadCinemaPalette_
    mov word ptr [_cinematile], di
    {disp32} jmp paul_at_23dd
paul_at_24b7:
    {noimm8s} mov eax, 5
    {noimm8s} mov ecx, 0xd7b
    call LoadCinemaPalette_
    mov word ptr [_cinematile], cx
    {disp32} jmp paul_at_23dd
paul_at_24d2:
    {noimm8s} mov eax, 6
    {noimm8s} mov ebx, 0xd78
    {disp32} jmp paul_at_23d1
paul_at_24e1:
    {noimm8s} mov eax, 7
    {noimm8s} mov edx, 0xd76
    jmp paul_at_2473
paul_at_24ed:
    {noimm8s} mov ebx, 4
paul_at_24f2:
    mov edx, ebx
    jmp paul_at_2527
paul_at_24f6:
    xor ebx, edx
    jmp paul_at_2527
paul_at_24fa:
    {noimm8s} mov ebx, 2
    jmp paul_at_24f2
paul_at_2501:
    {noimm8s} mov ebx, 7
    jmp paul_at_2527
paul_at_2508:
    {noimm8s} mov ebx, 3
    jmp paul_at_24f2
paul_at_250f:
    {noimm8s} mov ebx, 8
    jmp paul_at_24f2
paul_at_2516:
    {noimm8s} mov ebx, 6
    jmp paul_at_24f2
paul_at_251d:
    {noimm8s} mov eax, 0xa
    call WaitAnyKey_
paul_at_2527:
    movsx eax, bx
    cmp eax, -1
    je paul_at_255d
    movsx eax, dx
    cmp eax, -1
    je paul_at_2555
    call CDplaying_
    test eax, eax
    je paul_at_2545
    call fadecdaudio_
paul_at_2545:
    movsx eax, dx
    {noimm8s} mov edx, 1
    add eax, 2
    call playcdtrack_
paul_at_2555:
    movsx eax, bx
    call DoCinemaText_
paul_at_255d:
    {noimm8s} mov eax, 1
    call FadeOut_
    push 0
    {noimm8s} mov ecx, 0x64
    {noimm8s} mov ebx, 0x2fc
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    call nextpage_
    mov bl, 1
    mov cl, 0x60
    mov edx, esp
    mov byte ptr [esp], bl
    mov bh, 0x10
    {noimm8s} mov eax, 0x10
    mov byte ptr [esp + 1], bh
    mov ebx, esp
    mov byte ptr [esp + 5], cl
    call int386_
    {noimm8s} mov eax, OFFSET FLAT:_kenpal
    call MySetPalette_
    call GrabPalette_
    call Clip_
paul_at_25b6:
    add esp, 0x1c
    {disp32} jmp paul_at_0207
CheckBeforeScene_:
    push ecx
    push edx
    cwde
    cmp eax, 0x14
    jne paul_at_25ce
    call DoLastLevelCinema_
    pop edx
    pop ecx
    ret
paul_at_25ce:
    movsx eax, word ptr [eax*2 + _cinpalfname + 62]
    test eax, eax
    je paul_at_25f8
    lea edx, [eax + eax]
    cmp word ptr [edx + _nCinemaSeen], 0
    jne paul_at_25f8
    {noimm8s} mov ecx, 1
    call GoToTheCinema_
    mov word ptr [edx + _nCinemaSeen], cx
paul_at_25f8:
    pop edx
    pop ecx
    ret
showmap_:
    push ecx
    mov ecx, eax
    xor eax, eax
    call FadeOut_
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    call GrabPalette_
    call BlackOut_
    movsx eax, dx
    cmp eax, 0xb
    je paul_at_2628
    call CheckBeforeScene_
paul_at_2628:
    movsx ebx, bx
    movsx edx, dx
    movsx eax, cx
    call DrawTheMap_
    mov edx, eax
    cwde
    cmp eax, 0xb
    jne paul_at_2643
    call CheckBeforeScene_
paul_at_2643:
    mov eax, edx
    pop ecx
paul_at_2646:
    ret
DoAfterCinemaScene_:
    cwde
    mov ax, word ptr [eax*2 + _nBeforeScene + 38]
    test ax, ax
    je paul_at_2646
    cwde
    {disp32} jmp GoToTheCinema_
DoFailedFinalScene_:
    push ebx
    push ecx
    push edx
    movsx ecx, word ptr [_nScreenHeight]
    movsx ebx, word ptr [_nScreenWidth]
    xor edx, edx
    xor eax, eax
    dec ecx
    dec ebx
    call setview_
    call CDplaying_
    test eax, eax
    je paul_at_2685
    call fadecdaudio_
paul_at_2685:
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, 9
    call playcdtrack_
    call FadeToWhite_
    movsx eax, word ptr [_nAfterScene + 40]
    call GoToTheCinema_
    pop edx
    pop ecx
    pop ebx
    ret
FindGString_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    xor ecx, ecx
    xor ebx, ebx
paul_at_26b3:
    mov edx, esi
    mov eax, dword ptr [ebx + _gString]
    call strcmp_
    test eax, eax
    jne paul_at_26cc
    mov eax, ecx
    inc eax
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
paul_at_26cc:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13388
    mov eax, dword ptr [ebx + _gString]
    call strcmp_
    test eax, eax
    jne paul_at_26ea
    {noimm8s} mov eax, 0xffffffff
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
paul_at_26ea:
    add ebx, 4
    inc ecx
    jmp paul_at_26b3
CheckForEscape_:
    call KB_KeyWaiting_
    test eax, eax
    je paul_at_270c
    call KB_Getch_
    movsx eax, al
    cmp eax, 0x1b
    jne paul_at_270c
    {noimm8s} mov eax, 1
    ret
paul_at_270c:
    xor eax, eax
    ret
DoStatic_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov ebx, eax
    mov ecx, edx
    call RandomLong_
    {noimm8s} mov edx, 0x140
    {noimm8s} mov eax, 0x2fc
    sub edx, ebx
    call loadtile_
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov edx, 0xc8
    sub edx, ecx
    mov esi, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov ebp, eax
    mov eax, esi
    add eax, ebx
    mov edx, esi
    mov dword ptr [esp], eax
    mov eax, edx
    shl eax, 2
    sub eax, edx
    shl eax, 3
    add eax, edx
    mov edx, dword ptr [_waloff + 3056]
    shl eax, 3
    add eax, edx
    add ecx, ebp
    lea edi, [eax + ebp]
    jmp paul_at_2792
paul_at_2775:
    mov edx, edi
    mov ebx, ebp
    {noimm8s} add edi, 0xc8
    jmp paul_at_278d
paul_at_2781:
    call RandomBit_
    shl al, 4
    inc ebx
    mov byte ptr [edx], al
    inc edx
paul_at_278d:
    cmp ebx, ecx
    jl paul_at_2781
    inc esi
paul_at_2792:
    cmp esi, dword ptr [esp]
    jl paul_at_2775
    push 0
    {noimm8s} mov ebx, 0x2fc
    xor ecx, ecx
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    call nextpage_
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
DoLastLevelCinema_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    xor eax, eax
    call FadeOut_
    call UnmaskStatus_
    mov ebx, dword ptr [_totalclock]
    {noimm8s} mov ecx, 0x14
    {noimm8s} mov eax, 0xffffffff
    {noimm8s} add ebx, 0xf0
    call EraseScreen_
    call RestorePalette_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13392
    xor edx, edx
    call FindGString_
    mov dword ptr [esp + 8], eax
    xor eax, eax
    mov dword ptr [esp], edx
    mov ax, word ptr [_StaticSound + 150]
    mov dword ptr [esp + 4], ecx
    call PlayLocalSound_
paul_at_2812:
    call KB_KeyWaiting_
    test eax, eax
    je paul_at_2822
    call KB_Getch_
    jmp paul_at_2812
paul_at_2822:
    cmp ebx, dword ptr [_totalclock]
    jle paul_at_285e
    mov edi, dword ptr [esp]
    {noimm8s} cmp edi, 0xc8
    jge paul_at_283d
    lea edx, [edi + 0x14]
    mov dword ptr [esp], edx
    jmp paul_at_2850
paul_at_283d:
    mov ebp, dword ptr [esp + 4]
    {noimm8s} cmp ebp, 0x140
    jge paul_at_2850
    lea eax, [ebp + 0x14]
    mov dword ptr [esp + 4], eax
paul_at_2850:
    mov edx, dword ptr [esp]
    mov eax, dword ptr [esp + 4]
    call DoStatic_
    jmp paul_at_2822
paul_at_285e:
    mov byte ptr [_loadtilelockmode], 1
    {noimm8s} mov eax, 0x2fc
    xor dl, dl
    call loadtile_
    mov byte ptr [_loadtilelockmode], dl
    call SetGreenPal_
paul_at_287c:
    movsx edi, word ptr [esp + 8]
    mov edi, dword ptr [edi*4 + _gString]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    {disp32} je paul_at_29d4
    movsx eax, word ptr [_tilesizx + 1528]
    movsx ebx, word ptr [_tilesizy + 1528]
    imul ebx, eax
    movsx edx, word ptr [_overscanindex]
    mov eax, dword ptr [_waloff + 3056]
    mov esi, dword ptr [esp + 8]
    call memset_
paul_at_28c0:
    movsx ebp, si
    mov edi, dword ptr [ebp*4 + _gString]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    je paul_at_28db
    inc esi
    jmp paul_at_28c0
paul_at_28db:
    mov edx, dword ptr [esp + 8]
    movsx eax, dx
    sub ebp, eax
    {noimm8s} mov eax, 0x64
    {disp8} lea ebp, [ebp + ebp*4]
    sub esi, edx
    sub eax, ebp
    mov dword ptr [esp + 0xc], esi
    mov ebp, eax
paul_at_28f7:
    movsx esi, word ptr [esp + 8]
    shl esi, 2
    mov edi, dword ptr [esi + _gString]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov eax, dword ptr [esp + 8]
    inc eax
    test ecx, ecx
    {disp32} je paul_at_298d
    {noimm8s} mov edi, 0x23
    mov dword ptr [esp + 8], eax
    mov esi, dword ptr [esi + _gString]
paul_at_292b:
    mov dh, byte ptr [esi]
    test dh, dh
    je paul_at_2985
    movsx eax, dh
    cmp eax, 0x20
    je paul_at_2948
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 142]
    call PlayLocalSound_
paul_at_2948:
    {noimm8s} mov edx, 0x2fc
    mov ecx, ebp
    mov ebx, edi
    movsx eax, byte ptr [esi]
    call CopyCharToBitmap_
    push 0
    {noimm8s} mov ebx, 0x2fc
    add edi, eax
    xor ecx, ecx
    xor edx, edx
    push 2
    xor eax, eax
    inc esi
    call overwritesprite_
    call nextpage_
    call WaitVBL_
    call CheckForEscape_
    test eax, eax
    jne paul_at_29d4
    jmp paul_at_292b
paul_at_2985:
    add ebp, 0xa
    {disp32} jmp paul_at_28f7
paul_at_298d:
    mov dword ptr [esp + 8], eax
    call KB_FlushKeyboardQueue_
    call KB_ClearKeysDown_
    movsx eax, word ptr [esp + 0xc]
    add eax, 2
    imul eax, eax, 0x78
    mov esi, dword ptr [_totalclock]
    add esi, eax
paul_at_29ae:
    cmp esi, dword ptr [_totalclock]
    {disp32} jle paul_at_287c
    call KB_KeyWaiting_
    test eax, eax
    je paul_at_29ae
    call KB_Getch_
    movsx eax, al
    cmp eax, 0x1b
    {disp32} jne paul_at_287c
paul_at_29d4:
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 150]
    call PlayLocalSound_
paul_at_29e3:
    mov edx, dword ptr [esp]
    mov eax, dword ptr [esp + 4]
    mov ecx, dword ptr [esp + 4]
    call DoStatic_
    cmp ecx, 0x14
    jle paul_at_2a01
    lea ebp, [ecx - 0x14]
    mov dword ptr [esp + 4], ebp
    jmp paul_at_29e3
paul_at_2a01:
    mov esi, dword ptr [esp]
    cmp esi, 0x14
    jle paul_at_2a11
    lea edi, [esi - 0x14]
    mov dword ptr [esp], edi
    jmp paul_at_29e3
paul_at_2a11:
    {noimm8s} mov eax, 0xffffffff
    call EraseScreen_
    {noimm8s} mov eax, 0x2fc
    call loadtile_
    xor eax, eax
    call FadeOut_
    call RestoreGreenPal_
    call MaskStatus_
    add esp, 0x10
    {disp32} jmp paul_at_0206
ps_module_end:
