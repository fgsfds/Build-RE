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
    call loadtile_
    {noimm8s} mov eax, 0xe15
    call loadtile_
    mov dx, word ptr [_nButtonColor]
    test dx, dx
    jge paul_at_00dd
    mov ebx, edx
    add ebx, 8
    mov word ptr [_nButtonColor], bx
paul_at_00dd:
    mov esi, dword ptr [_waloff + 14416]
    mov edi, dword ptr [_waloff + 14416]
    movsx ecx, word ptr [_nButtonColor]
    xor ebp, ebp
    {noimm8s} add esi, 0x7c0
    {noimm8s} add edi, 0x800
    {noimm8s} add ecx, 0xa1
paul_at_0104:
    {noimm8s} mov ebx, 0x40
    mov edx, ecx
    mov eax, esi
    call memset_
    {noimm8s} mov ebx, 0x40
    mov edx, ecx
    mov eax, edi
    call memset_
    sub esi, 0x40
    inc ecx
    add edi, 0x40
    {noimm8s} cmp ecx, 0xa8
    jl paul_at_0134
    {noimm8s} mov ecx, 0xa0
paul_at_0134:
    inc ebp
    cmp ebp, 0x20
    jl paul_at_0104
    cmp word ptr [_nSmokeSparks], 0
    {disp32} je paul_at_02ad
    {noimm8s} mov edx, OFFSET FLAT:_energytile + 67
    mov ebx, dword ptr [_waloff + 14420]
    xor edi, edi
    {noimm8s} mov ebp, 0x60
paul_at_015a:
    xor esi, esi
paul_at_015c:
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x60
    {disp32} jne paul_at_01e8
    call RandomBit2_
    test eax, eax
    je paul_at_017b
    mov al, byte ptr [edx]
    mov byte ptr [ebx], al
    {disp32} jmp paul_at_01f5
paul_at_017b:
    mov al, byte ptr [edx + 1]
    mov ah, byte ptr [edx - 1]
    cmp al, ah
    ja paul_at_0187
    mov al, ah
paul_at_0187:
    xor ecx, ecx
    mov cl, al
    xor eax, eax
    mov al, byte ptr [edx - 0x42]
    cmp ecx, eax
    ja paul_at_0196
    mov ecx, eax
paul_at_0196:
    xor eax, eax
    mov al, byte ptr [edx + 0x42]
    cmp ecx, eax
    ja paul_at_01a1
    mov ecx, eax
paul_at_01a1:
    xor eax, eax
    mov al, byte ptr [edx + 0x42]
    cmp ecx, eax
    ja paul_at_01ac
    mov ecx, eax
paul_at_01ac:
    xor eax, eax
    mov al, byte ptr [edx + 0x42]
    cmp ecx, eax
    ja paul_at_01b7
    mov ecx, eax
paul_at_01b7:
    xor eax, eax
    mov al, byte ptr [edx - 0x41]
    cmp ecx, eax
    ja paul_at_01c2
    mov ecx, eax
paul_at_01c2:
    xor eax, eax
    mov al, byte ptr [edx - 0x43]
    cmp ecx, eax
    jbe paul_at_01cd
    mov eax, ecx
paul_at_01cd:
    mov ecx, eax
    {noimm8s} cmp eax, 0x9f
    jbe paul_at_01e3
    call RandomBit2_
    test eax, eax
    jne paul_at_01f3
    dec cl
    jmp paul_at_01f3
paul_at_01e3:
    mov byte ptr [ebx], 0x60
    jmp paul_at_01f5
paul_at_01e8:
    {noimm8s} cmp eax, 0x9e
    jle paul_at_01e3
    mov cl, al
    dec cl
paul_at_01f3:
    mov byte ptr [ebx], cl
paul_at_01f5:
    inc esi
    inc edx
    inc ebx
    cmp esi, 0x40
    {disp32} jl paul_at_015c
    inc edi
    add edx, 2
    cmp edi, 0x40
    {disp32} jl paul_at_015a
    {noimm8s} mov edx, OFFSET FLAT:_energytile + 67
    mov ebx, dword ptr [_waloff + 14420]
    xor ebp, ebp
paul_at_021b:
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
    jl paul_at_021b
    mov eax, dword ptr [_waloff + 14420]
    xor edx, edx
paul_at_0247:
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0x60
    jne paul_at_0253
    mov byte ptr [eax], 0xff
paul_at_0253:
    inc edx
    inc eax
    {noimm8s} cmp edx, 0x1000
    jl paul_at_0247
    mov si, word ptr [_nRandom + 8]
    dec esi
    mov word ptr [_nRandom + 8], si
    test si, si
    jg paul_at_02ad
    {noimm8s} mov eax, 5
    call RandomSize_
    and eax, 0x1f
    lea edx, [eax + 0x10]
    {noimm8s} mov eax, 5
    call RandomSize_
    and eax, 0x1f
    lea ebx, [eax + 0x10]
    mov eax, edx
    shl eax, 5
    add eax, edx
    add eax, eax
    add eax, ebx
    {noimm8s} add eax, OFFSET FLAT:_energytile
    mov byte ptr [eax], 0xaf
    {noimm8s} mov word ptr [_nRandom + 8], 1
paul_at_02ad:
    pop ebp
paul_at_02ae:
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
    {disp32} jne paul_at_0418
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
    movsx ebx, word ptr [_tilesizx + 7184]
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov edx, 0xa0
    sub edx, eax
    mov dword ptr [_nSmokeLeft], edx
    lea eax, [edx + ebx]
    movsx ebx, word ptr [_tilesizy + 7184]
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
paul_at_03b2:
    movsx ecx, word ptr [_tilesizx + 7184]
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
    je paul_at_0405
    mov eax, dword ptr [ebx + _GameStats + 95]
    neg eax
    mov dword ptr [ebx + _GameStats + 95], eax
paul_at_0405:
    add ebx, 4
    call RandomBit2_
    mov dword ptr [ebx + _GameStats + 71], eax
    cmp ebx, 0x14
    jne paul_at_03b2
paul_at_0418:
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
paul_at_0452:
    {noimm8s} mov esi, 1
paul_at_0457:
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x60
    {disp32} jne paul_at_04e5
    call RandomBit2_
    test eax, eax
    je paul_at_0474
    mov al, byte ptr [edx]
    {disp32} jmp paul_at_04ee
paul_at_0474:
    mov al, byte ptr [edx + 1]
    mov cl, byte ptr [edx - 1]
    cmp al, cl
    ja paul_at_0480
    mov al, cl
paul_at_0480:
    xor ecx, ecx
    mov cl, al
    xor eax, eax
    mov al, byte ptr [edx - 0x50]
    cmp ecx, eax
    ja paul_at_048f
    mov ecx, eax
paul_at_048f:
    xor eax, eax
    mov al, byte ptr [edx + 0x50]
    cmp ecx, eax
    ja paul_at_049a
    mov ecx, eax
paul_at_049a:
    xor eax, eax
    mov al, byte ptr [edx + 0x50]
    cmp ecx, eax
    ja paul_at_04a5
    mov ecx, eax
paul_at_04a5:
    xor eax, eax
    mov al, byte ptr [edx + 0x50]
    cmp ecx, eax
    ja paul_at_04b0
    mov ecx, eax
paul_at_04b0:
    xor eax, eax
    mov al, byte ptr [edx - 0x4f]
    cmp ecx, eax
    jbe paul_at_04bb
    mov eax, ecx
paul_at_04bb:
    xor ecx, ecx
    mov cl, byte ptr [edx - 0x51]
    cmp eax, ecx
    ja paul_at_04c6
    mov eax, ecx
paul_at_04c6:
    mov ecx, eax
    {noimm8s} cmp eax, 0x9f
    jbe paul_at_04e0
    call RandomBit2_
    test eax, eax
    je paul_at_04dc
paul_at_04d8:
    mov byte ptr [ebx], cl
    jmp paul_at_04f0
paul_at_04dc:
    dec cl
    jmp paul_at_04d8
paul_at_04e0:
    mov byte ptr [ebx], 0x60
    jmp paul_at_04f0
paul_at_04e5:
    {noimm8s} cmp eax, 0x9e
    jle paul_at_04e0
    dec al
paul_at_04ee:
    mov byte ptr [ebx], al
paul_at_04f0:
    inc esi
    inc edx
    inc ebx
    cmp esi, 0x4f
    {disp32} jl paul_at_0457
    add edx, 2
    inc edi
    add ebx, 2
    {noimm8s} cmp edi, 0x13e
    {disp32} jl paul_at_0452
    {noimm8s} mov eax, 0xe08
    call loadtile_
    xor ecx, ecx
paul_at_051b:
    mov eax, dword ptr [ecx + _GameStats + 115]
    mov edi, dword ptr [_nSmokeLeft]
    sar eax, 0x10
    movsx edx, word ptr [_tilesizy + 7184]
    sub eax, edi
    imul edx, eax
    mov ebx, dword ptr [ecx + _GameStats + 115]
    mov eax, dword ptr [ecx + _GameStats + 95]
    mov ebp, dword ptr [_waloff + 14368]
    add ebx, eax
    add edx, ebp
    mov dword ptr [ecx + _GameStats + 115], ebx
    test eax, eax
    jle paul_at_0565
    mov eax, ebx
    mov edi, dword ptr [_nSmokeRight]
    sar eax, 0x10
    cmp eax, edi
    jge paul_at_0581
paul_at_0565:
    cmp dword ptr [ecx + _GameStats + 95], 0
    jge paul_at_05a5
    mov eax, dword ptr [ecx + _GameStats + 115]
    mov ebx, dword ptr [_nSmokeLeft]
    sar eax, 0x10
    cmp eax, ebx
    jg paul_at_05a5
paul_at_0581:
    mov eax, dword ptr [ecx + _GameStats + 95]
    neg eax
    mov esi, dword ptr [ecx + _GameStats + 75]
    mov dword ptr [ecx + _GameStats + 95], eax
    test esi, esi
    sete al
    {noimm8s} and eax, 0xff
    mov dword ptr [ecx + _GameStats + 75], eax
paul_at_05a5:
    cmp dword ptr [ecx + _GameStats + 75], 0
    jne paul_at_05dc
    movsx eax, word ptr [_tilesizy + 7184]
    mov ebx, dword ptr [_nSmokeBottom]
    dec eax
    mov ebp, dword ptr [_nSmokeTop]
    add edx, eax
paul_at_05c4:
    cmp ebx, ebp
    jle paul_at_05f6
    xor eax, eax
    mov al, byte ptr [edx]
    {noimm8s} cmp eax, 0xff
    je paul_at_05d8
    cmp eax, 0x60
    jne paul_at_05f6
paul_at_05d8:
    dec ebx
    dec edx
    jmp paul_at_05c4
paul_at_05dc:
    mov ebx, dword ptr [_nSmokeTop]
paul_at_05e2:
    xor eax, eax
    mov al, byte ptr [edx]
    {noimm8s} cmp eax, 0xff
    je paul_at_05f2
    cmp eax, 0x60
    jne paul_at_05f6
paul_at_05f2:
    inc ebx
    inc edx
    jmp paul_at_05e2
paul_at_05f6:
    mov eax, dword ptr [ecx + _GameStats + 115]
    sar eax, 0x10
    imul edx, eax, 0x50
    movsx eax, word ptr [_nRandom + 10]
    mov eax, dword ptr [eax*4 + _waloff]
    add eax, edx
    add ecx, 4
    mov byte ptr [ebx + eax], 0xaf
    cmp ecx, 0x14
    {disp32} jne paul_at_051b
    push 0
    movsx ebx, word ptr [_nRandom + 10]
    xor ecx, ecx
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xe08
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
    {disp32} jmp paul_at_02ad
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
    call UnMaskStatus_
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
    jg paul_at_07a5
    movsx eax, bx
    cmp eax, 0x14
    jle paul_at_07af
paul_at_07a5:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp paul_at_0dae
paul_at_07af:
    test cx, cx
    jge paul_at_07ba
    xor eax, eax
    mov dword ptr [esp + 8], eax
paul_at_07ba:
    cmp word ptr [esp + 4], 0
    jge paul_at_07ca
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esp + 4], eax
paul_at_07ca:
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
    jge paul_at_0845
    {noimm8s} mov dword ptr [esp + 0x3cc], 2
paul_at_0845:
    mov eax, dword ptr [esp + 0x3dc]
    cmp eax, dword ptr [esp + 0x3c4]
    jle paul_at_0860
    {noimm8s} mov dword ptr [esp + 0x3cc], 0xfffffffe
paul_at_0860:
    mov ecx, dword ptr [esp + 0x3c0]
    cmp ecx, 0xc
    {disp32} jge paul_at_0d82
    mov edx, dword ptr [_totalclock]
    sub edx, dword ptr [esp + 0x3b8]
    {noimm8s} mov ebx, 0x78
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    test eax, eax
    je paul_at_08a3
    lea edi, [ecx + 1]
    mov dword ptr [esp + 0x3c0], edi
    mov eax, dword ptr [_totalclock]
    mov dword ptr [esp + 0x3b8], eax
paul_at_08a3:
    mov eax, dword ptr [_totalclock]
    xor ebp, ebp
    mov dword ptr [esp + 0x3bc], eax
    mov dword ptr [esp + 0x3d8], ebp
    mov eax, dword ptr [esp + 0x3b4]
    mov edi, dword ptr [esp + 0x3d8]
    mov esi, dword ptr [esp + 0x3dc]
    add edi, eax
paul_at_08cf:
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
    jl paul_at_08cf
    xor ecx, ecx
    mov dword ptr [esp + 0x3d8], ecx
    mov dword ptr [esp + 0x3d4], ecx
    mov dword ptr [esp + 0x3d0], ecx
paul_at_0918:
    mov eax, dword ptr [esp + 0x3d8]
    sar eax, 1
    {noimm8s} imul eax, eax, 0xffffff38
    mov ebp, dword ptr [esp + 0x3d8]
    mov dword ptr [esp + 0x3e0], eax
    movsx eax, word ptr [esp]
    cmp eax, ebp
    {disp32} jl paul_at_0a07
    mov ebp, dword ptr [esp + 0x3d4]
    xor edi, edi
    mov esi, ebp
    {disp32} jmp paul_at_09f7
paul_at_0951:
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
paul_at_09f7:
    movsx eax, word ptr [esp + ebp + 0x1c4]
    cmp edi, eax
    {disp32} jl paul_at_0951
paul_at_0a07:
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
    jne paul_at_0aaa
    mov eax, dword ptr [_totalclock]
    and eax, 0x7f
    shl eax, 5
    movsx eax, word ptr [eax + _sintable]
    add eax, 0x1f
    sar eax, 8
    jmp paul_at_0abe
paul_at_0aaa:
    movsx eax, word ptr [esp]
    cmp eax, edx
    jge paul_at_0ab9
    {noimm8s} mov eax, 0x60
    jmp paul_at_0abe
paul_at_0ab9:
    {noimm8s} mov eax, 0x1f
paul_at_0abe:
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
    {disp32} jl paul_at_0918
    mov edx, dword ptr [esp + 0x3e4]
    call nextpage_
    test dx, dx
    jne paul_at_0b84
    {noimm8s} mov dword ptr [esp + 0x3e4], 1
    call FadeIn_
    mov eax, dword ptr [_totalclock]
    mov dword ptr [esp + 0x3bc], eax
paul_at_0b84:
    mov eax, dword ptr [esp + 0x3dc]
    cmp eax, dword ptr [esp + 0x3c4]
    {disp32} je paul_at_0c59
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
    jne paul_at_0bda
    cmp byte ptr [_KB_KeyDown + 57], 0
    jne paul_at_0bda
    cmp byte ptr [_KB_KeyDown + 28], 0
    je paul_at_0c05
paul_at_0bda:
    mov ebp, dword ptr [esp + 0x3cc]
    cmp ebp, 8
    jge paul_at_0bf1
    {disp8} lea eax, [ebp + ebp]
    mov dword ptr [esp + 0x3cc], eax
paul_at_0bf1:
    xor cl, cl
    mov byte ptr [_KB_KeyDown + 1], cl
    mov byte ptr [_KB_KeyDown + 28], cl
    mov byte ptr [_KB_KeyDown + 57], cl
paul_at_0c05:
    mov eax, dword ptr [esp + 0x3dc]
    mov edx, dword ptr [esp + 0x3c4]
    cmp eax, edx
    jle paul_at_0c28
    cmp dword ptr [esp + 0x3cc], 0
    jle paul_at_0c28
    mov dword ptr [esp + 0x3dc], edx
paul_at_0c28:
    mov eax, dword ptr [esp + 0x3dc]
    mov ecx, dword ptr [esp + 0x3c4]
    cmp eax, ecx
    jge paul_at_0c4b
    cmp dword ptr [esp + 0x3cc], 0
    jge paul_at_0c4b
    mov dword ptr [esp + 0x3dc], ecx
paul_at_0c4b:
    xor edi, edi
    mov dword ptr [esp + 0x3c0], edi
    {disp32} jmp paul_at_0860
paul_at_0c59:
    cmp byte ptr [_KB_KeyDown + 90], 0
    je paul_at_0cd3
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 90], dl
    mov eax, dword ptr [esp + 4]
    cmp ax, word ptr [esp]
    jg paul_at_0cd3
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
    jle paul_at_0cbf
    {noimm8s} mov dword ptr [esp + 0x3cc], 0xfffffffe
    jmp paul_at_0cca
paul_at_0cbf:
    {noimm8s} mov dword ptr [esp + 0x3cc], 2
paul_at_0cca:
    xor edi, edi
    mov dword ptr [esp + 0x3c0], edi
paul_at_0cd3:
    cmp byte ptr [_KB_KeyDown + 91], 0
    je paul_at_0d45
    xor bl, bl
    mov byte ptr [_KB_KeyDown + 91], bl
    mov edi, dword ptr [esp + 4]
    test di, di
    jle paul_at_0d45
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
    jle paul_at_0d31
    {noimm8s} mov dword ptr [esp + 0x3cc], 0xfffffffe
    jmp paul_at_0d3c
paul_at_0d31:
    {noimm8s} mov dword ptr [esp + 0x3cc], 2
paul_at_0d3c:
    xor ebx, ebx
    mov dword ptr [esp + 0x3c0], ebx
paul_at_0d45:
    cmp byte ptr [_KB_KeyDown + 1], 0
    jne paul_at_0d64
    cmp byte ptr [_KB_KeyDown + 57], 0
    jne paul_at_0d64
    cmp byte ptr [_KB_KeyDown + 28], 0
    {disp32} je paul_at_0860
paul_at_0d64:
    xor al, al
    mov byte ptr [_KB_KeyDown + 1], al
    mov byte ptr [_KB_KeyDown + 28], al
    mov byte ptr [_KB_KeyDown + 57], al
    mov edx, dword ptr [esp + 4]
    inc edx
    mov dword ptr [esp + 4], edx
    mov eax, edx
    jmp paul_at_0dae
paul_at_0d82:
    mov esi, dword ptr [esp + 4]
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    inc esi
    call MySetView_
    mov dword ptr [esp + 4], esi
    mov eax, esi
paul_at_0dae:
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
    jmp paul_at_0e11
paul_at_0dd5:
    movsx eax, si
    cmp eax, 1
    jne paul_at_0e11
    movsx eax, word ptr [_gFXVolume]
    cmp eax, 3
    jle paul_at_0df1
    sub word ptr [_gFXVolume], 4
paul_at_0df1:
    call LocalSoundPlaying_
    test ax, ax
    jne paul_at_0e0c
paul_at_0dfb:
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 46]
    call PlayLocalSound_
    jmp paul_at_0e11
paul_at_0e0c:
    call UpdateLocalSound_
paul_at_0e11:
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
    {disp32} jne paul_at_10cd
    cmp byte ptr [_KB_KeyDown + 57], 0
    {disp32} jne paul_at_10cd
    cmp byte ptr [_KB_KeyDown + 28], 0
    {disp32} jne paul_at_10cd
    cmp byte ptr [_KB_KeyDown + 90], 0
    je paul_at_0fdb
    test si, si
    jle paul_at_0fd3
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    dec esi
    call PlayLocalSound_
paul_at_0fd3:
    xor bh, bh
    mov byte ptr [_KB_KeyDown + 90], bh
paul_at_0fdb:
    cmp byte ptr [_KB_KeyDown + 91], 0
    je paul_at_1004
    movsx eax, si
    cmp eax, 1
    jge paul_at_0ffc
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    inc esi
    call PlayLocalSound_
paul_at_0ffc:
    xor ch, ch
    mov byte ptr [_KB_KeyDown + 91], ch
paul_at_1004:
    mov eax, dword ptr [_totalclock]
    cmp eax, dword ptr [ebp - 8]
    {disp32} jle paul_at_0e11
    mov eax, dword ptr [_totalclock]
    add eax, 5
    mov dword ptr [ebp - 8], eax
    cmp byte ptr [_KB_KeyDown + 92], 0
    je paul_at_1059
    test si, si
    {disp32} jne paul_at_0dd5
    movsx eax, word ptr [_gMusicVolume]
    cmp eax, 3
    jle paul_at_1043
    sub word ptr [_gMusicVolume], 4
paul_at_1043:
    call SetMusicVolume_
    movsx eax, word ptr [_gMusicVolume]
    call setCDaudiovolume_
    {disp32} jmp paul_at_0e11
paul_at_1059:
    cmp byte ptr [_KB_KeyDown + 93], 0
    je paul_at_10b4
    test si, si
    jne paul_at_107f
    movsx eax, word ptr [_gMusicVolume]
    {noimm8s} cmp eax, 0xfc
    jge paul_at_1043
    add word ptr [_gMusicVolume], 4
    jmp paul_at_1043
paul_at_107f:
    movsx eax, si
    cmp eax, 1
    {disp32} jne paul_at_0e11
    movsx eax, word ptr [_gFXVolume]
    {noimm8s} cmp eax, 0xfc
    jge paul_at_10a1
    add word ptr [_gFXVolume], 4
paul_at_10a1:
    call LocalSoundPlaying_
    test ax, ax
    {disp32} je paul_at_0dfb
    {disp32} jmp paul_at_0e0c
paul_at_10b4:
    call GetLocalSound_
    cwde
    cmp eax, 0x17
    {disp32} jne paul_at_0e11
    call StopLocalSound_
    {disp32} jmp paul_at_0e11
paul_at_10cd:
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 1], dl
    mov byte ptr [_KB_KeyDown + 57], dl
    mov byte ptr [_KB_KeyDown + 28], dl
    mov esp, ebp
    {disp32} jmp paul_at_02ad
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
    mov dword ptr [ebp + 0x56], eax
    mov ax, word ptr [_tilesizx + 6938]
    mov dword ptr [ebp + 0x72], edx
    sub eax, 0xa
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12713
    mov dword ptr [ebp + 0x5a], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 12716
    xor esi, esi
    call fopen_
    mov ebx, eax
    mov edi, eax
    test eax, eax
    je paul_at_1171
    {noimm8s} mov ebx, 0x7d
    {noimm8s} mov edx, 1
    mov ecx, eax
    lea eax, [ebp - 0x4a]
    call fread_
    cwde
    cmp eax, 0x7d
    {disp32} je paul_at_11e1
    {noimm8s} mov ebx, 0x7d
    lea eax, [ebp - 0x4a]
    xor edx, edx
    call memset_
    jmp paul_at_11e1
paul_at_1171:
    {noimm8s} mov ebx, 0x7d
    lea eax, [ebp - 0x4a]
    xor edx, edx
    call memset_
    {noimm8s} mov ebx, 0x4b
    {noimm8s} mov eax, OFFSET FLAT:_GameStats
    xor edx, edx
    call memset_
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12729
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 12716
    call fopen_
    mov edi, eax
    test eax, eax
    je paul_at_11e8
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
paul_at_11e1:
    mov eax, edi
    call fclose_
paul_at_11e8:
    call ClearAllKeys_
paul_at_11ed:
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
    lea edx, [eax + 0x41]
    {noimm8s} push 0xd84
    {noimm8s} mov eax, 0xa00000
    shl edx, 0x10
    xor edi, edi
    call rotatesprite_
    {noimm8s} mov ebx, 0x5a
    {noimm8s} mov ecx, 0x62
    mov dword ptr [ebp + 0x66], ebx
    mov dword ptr [ebp + 0x6a], ecx
    {disp32} jmp paul_at_12ce
paul_at_124f:
    mov eax, dword ptr [_totalclock]
    shl eax, 4
    {noimm8s} and eax, 0x7ff
    push 0
    movsx edx, word ptr [eax*2 + _sintable]
    push 2
    sar edx, 9
    cmp di, si
    sete al
    {noimm8s} and eax, 0xff
    imul eax, edx
    cmp di, si
    setne dl
    {noimm8s} and edx, 0xff
    imul edx, edx, 0x1f
    {noimm8s} mov ebx, 0xd8d
    add eax, edx
    movsx edx, word ptr [ebp + 0x66]
    movsx ecx, al
    {noimm8s} mov eax, 0x37
    call overwritesprite_
    imul eax, dword ptr [ebp + 0x4a], 0x19
    lea ebx, [ebp - 0x4a]
    xor ecx, ecx
    movsx edx, word ptr [ebp + 0x6a]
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
paul_at_12ce:
    movsx eax, di
    mov dword ptr [ebp + 0x4a], eax
    cmp eax, 5
    {disp32} jl paul_at_124f
    movsx eax, si
    mov dword ptr [ebp + 0x46], eax
    imul edi, eax, 0x16
    push 0
    {noimm8s} mov ebx, 0xd8c
    xor ecx, ecx
    push 2
    add edi, 0x4e
    {noimm8s} mov eax, 0x23
    mov edx, edi
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd8c
    {noimm8s} mov eax, 0xe9
    mov edx, edi
    push 0xa
    xor ecx, ecx
    mov edi, dword ptr [ebp + 0x56]
    call overwritesprite_
    dec edi
    call nextpage_
    mov dword ptr [ebp + 0x56], edi
    test di, di
    {disp32} jg paul_at_11ed
    cmp byte ptr [_KB_KeyDown + 1], 0
    je paul_at_1351
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    xor ah, ah
    mov byte ptr [_KB_KeyDown + 1], ah
    {disp32} jmp paul_at_17ec
paul_at_1351:
    cmp byte ptr [_KB_KeyDown + 90], 0
    je paul_at_1382
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    call PlayLocalSound_
    test si, si
    jle paul_at_1371
    dec esi
    jmp paul_at_1376
paul_at_1371:
    {noimm8s} mov esi, 4
paul_at_1376:
    xor al, al
    mov byte ptr [_KB_KeyDown + 90], al
    {disp32} jmp paul_at_11e8
paul_at_1382:
    cmp byte ptr [_KB_KeyDown + 91], 0
    je paul_at_13b4
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    mov edi, dword ptr [ebp + 0x46]
    call PlayLocalSound_
    cmp edi, 4
    jge paul_at_13a5
    inc esi
    jmp paul_at_13a7
paul_at_13a5:
    xor esi, esi
paul_at_13a7:
    xor ch, ch
    mov byte ptr [_KB_KeyDown + 91], ch
    {disp32} jmp paul_at_11e8
paul_at_13b4:
    cmp byte ptr [_KB_KeyDown + 28], 0
    jne paul_at_13ca
    call KB_KeyWaiting_
    test eax, eax
    {disp32} je paul_at_11ed
paul_at_13ca:
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    cmp byte ptr [_KB_KeyDown + 28], 0
    je paul_at_13e7
    call ClearAllKeys_
paul_at_13e7:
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
    add edx, 0x5a
    xor ecx, ecx
    xor edi, edi
    call overwritesprite_
    {noimm8s} mov edx, 0x5a
    {noimm8s} mov ebx, 0x62
    mov dword ptr [ebp + 0x76], edx
    mov dword ptr [ebp + 0x6e], ebx
    jmp paul_at_14a6
paul_at_1456:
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
paul_at_14a6:
    movsx eax, di
    mov dword ptr [ebp + 0x3e], eax
    cmp eax, 5
    jl paul_at_1456
    movsx eax, si
    imul eax, eax, 0x16
    push 0
    {noimm8s} mov ebx, 0xd8c
    xor ecx, ecx
    lea edi, [eax + 0x4e]
    push 2
    {noimm8s} mov eax, 0x23
paul_at_14ca:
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
paul_at_14ed:
    call KB_KeyWaiting_
    test eax, eax
    {disp32} je paul_at_160e
    call KB_Getch_
    movsx bx, al
    test bx, bx
    jne paul_at_150f
    call KB_Getch_
    jmp paul_at_14ed
paul_at_150f:
    movsx ecx, bx
    cmp ecx, 0xd
    {disp32} je paul_at_16db
    {noimm8s} mov eax, 4
    xor edx, edx
    call PlayLocalSound_
    cmp ecx, 8
    jne paul_at_1563
    movsx eax, si
    imul eax, eax, 0x19
    movsx edx, word ptr [ebp + 0x72]
    add eax, edx
    xor ch, ch
    mov byte ptr [eax + ebp - 0x4a], ch
    mov eax, dword ptr [ebp + 0x72]
    test ax, ax
    jle paul_at_154c
    mov edx, eax
    dec edx
    mov dword ptr [ebp + 0x72], edx
paul_at_154c:
    movsx eax, si
    imul eax, eax, 0x19
    movsx edx, word ptr [ebp + 0x72]
    add eax, edx
    xor dl, dl
    mov byte ptr [eax + ebp - 0x4a], dl
    {disp32} jmp paul_at_160e
paul_at_1563:
    cmp ecx, 0x1b
    jne paul_at_158e
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    xor cl, cl
    call PlayLocalSound_
    call KB_ClearKeysDown_
    call KB_FlushKeyboardQueue_
    mov byte ptr [_KB_KeyDown + 1], cl
    {disp32} jmp paul_at_17ec
paul_at_158e:
    cmp ecx, 0x30
    jl paul_at_1598
    cmp ecx, 0x39
    jle paul_at_15ba
paul_at_1598:
    movsx eax, bx
    cmp eax, 0x41
    jl paul_at_15a5
    cmp eax, 0x5a
    jle paul_at_15ba
paul_at_15a5:
    movsx eax, bx
    cmp eax, 0x61
    jl paul_at_15b2
    cmp eax, 0x7a
    jle paul_at_15ba
paul_at_15b2:
    movsx eax, bx
    cmp eax, 0x20
    jne paul_at_160e
paul_at_15ba:
    movsx eax, bx
    call _toupper_
    mov ebx, eax
    movsx eax, word ptr [ebp + 0x72]
    cmp eax, 0x18
    jge paul_at_160e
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
    movsx ebx, word ptr [ebp + 0x5a]
    call MyGetStringWidth_
    cmp eax, ebx
    jle paul_at_160e
    mov edi, ecx
    dec edi
    movsx eax, di
    add edx, eax
    xor bh, bh
    mov dword ptr [ebp + 0x72], edi
    mov byte ptr [edx + ebp - 0x4a], bh
paul_at_160e:
    call DoPlasma_
    mov eax, dword ptr [_totalclock]
    mov edx, dword ptr [_totalclock]
    {noimm8s} mov ebx, 0x1e
    sar edx, 0x1f
    idiv ebx
    xor edi, edi
    and eax, 1
    {noimm8s} mov edx, 0x62
    mov dword ptr [ebp + 0x7a], eax
    {noimm8s} mov eax, 0x5a
    mov dword ptr [ebp + 0x5e], edx
    jmp paul_at_16af
paul_at_163f:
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
    je paul_at_169d
    cmp di, si
    jne paul_at_169d
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12733
    mov edx, dword ptr [ebp + 0x4e]
    cwde
    xor ecx, ecx
    call myprintext_
paul_at_169d:
    mov ecx, dword ptr [ebp + 0x5e]
    mov eax, dword ptr [ebp + 0x62]
    inc edi
    add ecx, 0x16
    {noimm8s} add eax, 0x16
    mov dword ptr [ebp + 0x5e], ecx
paul_at_16af:
    mov dword ptr [ebp + 0x62], eax
    movsx eax, di
    mov dword ptr [ebp + 0x42], eax
    cmp eax, 5
    jl paul_at_163f
    movsx edi, si
    imul edi, edi, 0x16
    push 0
    {noimm8s} mov ebx, 0xd8c
    {noimm8s} mov eax, 0x23
    push 2
    add edi, 0x4e
    xor ecx, ecx
    {disp32} jmp paul_at_14ca
paul_at_16db:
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
    {disp32} je paul_at_17ec
    cmp word ptr [ebp + 0x52], 0
    je paul_at_174c
    call DoPlasma_
    push 0x1b
    push 0x4e
    push 0xd
    push 0x59
    {noimm8s} push OFFSET FLAT:__nullarea + 12735
    {noimm8s} push OFFSET FLAT:__nullarea + 12739
    push 4
    push 2
    call Query_
    cwde
    add esp, 0x20
    cmp eax, 2
    {disp32} jge paul_at_17ec
paul_at_174c:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12764
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 12716
    call fopen_
    mov edi, eax
    test eax, eax
    {disp32} je paul_at_17ec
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
    jmp paul_at_17f1
paul_at_17ec:
    {noimm8s} mov edx, 0xffffffff
paul_at_17f1:
    mov eax, edx
paul_at_17f3:
    lea esp, [ebp + 0x82]
    {disp32} jmp paul_at_02ad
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
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 12716
    mov dword ptr [ebp + 0x7a], edx
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12713
    call fopen_
    mov esi, eax
    test eax, eax
    je paul_at_1849
    {noimm8s} mov ebx, 0x7d
    {noimm8s} mov edx, 1
    mov ecx, eax
    lea eax, [ebp - 0xa]
    call fread_
    mov eax, esi
    call fclose_
    jmp paul_at_1858
paul_at_1849:
    {noimm8s} mov ebx, 0x7d
    lea eax, [ebp - 0xa]
    xor edx, edx
    call memset_
paul_at_1858:
    call DoPlasma_
    push 0
    {noimm8s} mov ebx, 0xd85
    {noimm8s} mov edx, 0x41
    {noimm8s} mov eax, 0x50
    push 2
    xor ecx, ecx
    {noimm8s} mov edi, 0x5a
    call overwritesprite_
    {noimm8s} mov ebx, 0x62
    xor esi, esi
    mov dword ptr [ebp + 0x7e], ebx
    jmp paul_at_1904
paul_at_1888:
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
paul_at_1904:
    movsx eax, si
    mov dword ptr [ebp + 0x76], eax
    cmp eax, 5
    {disp32} jl paul_at_1888
    movsx esi, word ptr [ebp + 0x7a]
    imul esi, esi, 0x16
    push 0
    {noimm8s} mov ebx, 0xd8c
    {noimm8s} mov eax, 0x23
    push 2
    add esi, 0x4e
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
    je paul_at_197a
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    xor dh, dh
    mov byte ptr [_KB_KeyDown + 1], dh
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp paul_at_17f3
paul_at_197a:
    cmp byte ptr [_KB_KeyDown + 90], 0
    je paul_at_19b1
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    mov ecx, dword ptr [ebp + 0x7a]
    call PlayLocalSound_
    test cx, cx
    jle paul_at_19a2
    mov edi, ecx
    dec edi
    mov dword ptr [ebp + 0x7a], edi
    jmp paul_at_19a9
paul_at_19a2:
    {noimm8s} mov dword ptr [ebp + 0x7a], 4
paul_at_19a9:
    xor dh, dh
    mov byte ptr [_KB_KeyDown + 90], dh
paul_at_19b1:
    cmp byte ptr [_KB_KeyDown + 91], 0
    je paul_at_19e4
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    call PlayLocalSound_
    movsx eax, word ptr [ebp + 0x7a]
    cmp eax, 4
    jge paul_at_19d7
    inc dword ptr [ebp + 0x7a]
    jmp paul_at_19dc
paul_at_19d7:
    xor eax, eax
    mov dword ptr [ebp + 0x7a], eax
paul_at_19dc:
    xor bh, bh
    mov byte ptr [_KB_KeyDown + 91], bh
paul_at_19e4:
    cmp byte ptr [_KB_KeyDown + 28], 0
    {disp32} je paul_at_1858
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
    je paul_at_1a37
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    call PlayLocalSound_
    mov eax, dword ptr [ebp + 0x7a]
    {disp32} jmp paul_at_17f3
paul_at_1a37:
    {noimm8s} mov eax, 4
    xor edx, edx
    call PlayLocalSound_
    {disp32} jmp paul_at_1858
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
paul_dispatch_1a70:
    .long paul_at_1d47
paul_dispatch_1a74:
    .long paul_at_1d81
paul_dispatch_1a78:
    .long paul_at_1dad
paul_dispatch_1a7c:
    .long paul_at_1dc3
paul_dispatch_1a80:
    .long paul_at_1df2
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
    call StopAllSounds_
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
    je paul_at_1b03
    mov word ptr [esp + 6], si
    mov word ptr [esp + 4], si
paul_at_1b03:
    movsx eax, si
    cmp word ptr [esp + eax*2 + 4], 0
    jne paul_at_1b1b
    inc esi
    movsx eax, si
    cmp eax, 5
    jne paul_at_1b03
    xor esi, esi
    jmp paul_at_1b03
paul_at_1b1b:
    mov ebx, dword ptr [_zoomsize]
    {noimm8s} cmp ebx, 0x10000
    jge paul_at_1b47
    lea ecx, [ebx + 0x1000]
    mov dword ptr [_zoomsize], ecx
    {noimm8s} cmp ecx, 0x10000
    jl paul_at_1b47
    {noimm8s} mov dword ptr [_zoomsize], 0x10000
paul_at_1b47:
    cmp word ptr [esp], 0
    jne paul_at_1b65
    mov eax, dword ptr [_totalclock]
    cmp eax, dword ptr [_keytimer]
    jle paul_at_1b65
    {noimm8s} mov eax, 9
    {disp32} jmp paul_at_1ea1
paul_at_1b65:
    call DoPlasma_
    movsx edx, word ptr [_tilesizy + 6920]
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov edx, 0x41
    sub edx, eax
    xor edi, edi
    mov dword ptr [esp + 0x10], edx
    {disp32} jmp paul_at_1c26
paul_at_1b8c:
    movsx eax, si
    cmp edi, eax
    jne paul_at_1bad
    mov eax, dword ptr [_totalclock]
    shl eax, 4
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 9
    jmp paul_at_1bbe
paul_at_1bad:
    cmp word ptr [esp + edi*2 + 4], 0
    jne paul_at_1bbc
    {noimm8s} mov eax, 0x19
    jmp paul_at_1bbe
paul_at_1bbc:
    xor eax, eax
paul_at_1bbe:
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
paul_at_1c26:
    cmp edi, 5
    {disp32} jl paul_at_1b8c
    movsx eax, si
    imul eax, eax, 0x16
    push 0
    {noimm8s} mov ebx, 0xd8c
    xor ecx, ecx
    lea edi, [eax + 0x35]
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
    jmp paul_at_1ca9
paul_at_1c6d:
    movsx eax, bx
    cmp byte ptr [eax + _KB_KeyDown], 0
    je paul_at_1ca8
paul_at_1c79:
    call ResetKeyTimer_
    movsx eax, si
    cmp eax, edi
    je paul_at_1cb8
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    call PlayLocalSound_
    movsx eax, word ptr [edi*2 + _nMenuKeys]
    xor dh, dh
    mov byte ptr [eax + _KB_KeyDown], dh
    mov esi, edi
    jmp paul_at_1cb8
paul_at_1ca8:
    inc edi
paul_at_1ca9:
    lea edx, [edi + edi]
    mov bx, word ptr [edx + _nMenuKeys]
    test bx, bx
    jne paul_at_1c6d
paul_at_1cb8:
    cmp byte ptr [_KB_KeyDown + 1], 0
    je paul_at_1cf0
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    xor ch, ch
    call PlayLocalSound_
    mov byte ptr [_KB_KeyDown + 1], ch
    cmp word ptr [esp], 0
    jne paul_at_1ce6
    {noimm8s} mov edi, 4
    jmp paul_at_1c79
paul_at_1ce6:
    {noimm8s} mov esi, 0xffffffff
    {disp32} jmp paul_at_1e69
paul_at_1cf0:
    cmp byte ptr [_KB_KeyDown + 57], 0
    jne paul_at_1d02
    cmp byte ptr [_KB_KeyDown + 28], 0
    je paul_at_1d0f
paul_at_1d02:
    {noimm8s} mov dword ptr [esp + 0x14], 1
    {disp32} jmp paul_at_1dd2
paul_at_1d0f:
    cmp word ptr [esp + 0x14], 0
    {disp32} je paul_at_1dd2
    xor edi, edi
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 66]
    mov dword ptr [esp + 0x14], edi
    call PlayLocalSound_
    cmp si, 4
    {disp32} ja paul_at_1dc8
    xor eax, eax
    mov ax, si
    jmp dword ptr cs:[eax*4 + paul_dispatch_1a70]
paul_at_1d47:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    {disp32} jg paul_at_1dc8
    call NewGameMenu_
    mov word ptr [_SavePosition], ax
    cwde
    cmp eax, -1
    je paul_at_1dc8
    {noimm8s} mov eax, 1
    {noimm8s} mov esi, 1
    call FadeOut_
    call StopAllSounds_
    {disp32} jmp paul_at_1e69
paul_at_1d81:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jg paul_at_1dc8
    call LoadGameMenu_
    mov word ptr [_SavePosition], ax
    cwde
    cmp eax, -1
    je paul_at_1dc8
    call StopAllSounds_
    {noimm8s} mov esi, 2
    {disp32} jmp paul_at_1e69
paul_at_1dad:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jg paul_at_1dc8
    {noimm8s} mov esi, 3
    {disp32} jmp paul_at_1e69
paul_at_1dc3:
    call AdjustVolume_
paul_at_1dc8:
    call ResetZoom_
    call ResetKeyTimer_
paul_at_1dd2:
    cmp byte ptr [_KB_KeyDown + 90], 0
    je paul_at_1e0c
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    call PlayLocalSound_
    test si, si
    jle paul_at_1dfb
    dec esi
    jmp paul_at_1e00
paul_at_1df2:
    call StopAllSounds_
    xor esi, esi
    jmp paul_at_1e69
paul_at_1dfb:
    {noimm8s} mov esi, 4
paul_at_1e00:
    xor al, al
    mov byte ptr [_KB_KeyDown + 90], al
    call ResetKeyTimer_
paul_at_1e0c:
    cmp byte ptr [_KB_KeyDown + 91], 0
    je paul_at_1e3e
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 70]
    call PlayLocalSound_
    movsx eax, si
    cmp eax, 4
    jge paul_at_1e2f
    inc esi
    jmp paul_at_1e31
paul_at_1e2f:
    xor esi, esi
paul_at_1e31:
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 91], dl
    call ResetKeyTimer_
paul_at_1e3e:
    cmp byte ptr [_KB_KeyDown + 92], 0
    je paul_at_1e4f
    xor bl, bl
    mov byte ptr [_KB_KeyDown + 92], bl
paul_at_1e4f:
    cmp byte ptr [_KB_KeyDown + 93], 0
    {disp32} je paul_at_1b03
    xor cl, cl
    mov byte ptr [_KB_KeyDown + 93], cl
    {disp32} jmp paul_at_1b03
paul_at_1e69:
    call StopAllSounds_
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
paul_at_1ea1:
    add esp, 0x18
    {disp32} jmp paul_at_02ad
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
    jl paul_at_1f0b
    {noimm8s} mov eax, 6
paul_at_1f0b:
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
    {disp32} jmp paul_at_02ae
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
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12713
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 12716
    call fopen_
    mov ecx, eax
    test eax, eax
    jne paul_at_1fb3
    xor eax, eax
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
paul_at_1fb3:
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
    {disp32} jmp paul_at_02ad
GameSave_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    test ax, ax
    jl paul_at_2104
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12764
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 12716
    call fopen_
    mov ecx, eax
    test eax, eax
    je paul_at_2104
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
paul_at_2104:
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
    jl paul_at_216e
    cmp ecx, 0x10
    jge paul_at_216e
    mov edi, esp
    mov esi, dword ptr [ecx*4 + _cinpalfname]
    {noimm8s} mov edx, 1
    push edi
paul_at_212e:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je paul_at_2146
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne paul_at_212e
paul_at_2146:
    pop edi
    mov eax, esp
    call kopen4load_
    mov esi, eax
    test eax, eax
    jl paul_at_216e
    {noimm8s} mov ebx, 0x300
    {noimm8s} mov edx, OFFSET FLAT:_cinemapal
    call kread_
    mov eax, esi
    call kclose_
    mov eax, ecx
    jmp paul_at_2173
paul_at_216e:
    {noimm8s} mov eax, 0xfffffffe
paul_at_2173:
    add esp, 0x10
    {disp32} jmp paul_at_02ae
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
paul_at_219f:
    mov eax, dword ptr [_cur]
    mov edx, dword ptr [_dest]
    mov cl, byte ptr [eax]
    mov ch, byte ptr [edx]
    inc ebx
    cmp cl, ch
    jae paul_at_21bb
    mov dh, cl
    inc dh
    mov byte ptr [eax], dh
    jmp paul_at_21c6
paul_at_21bb:
    jbe paul_at_21c5
    mov dl, cl
    dec dl
    mov byte ptr [eax], dl
    jmp paul_at_21c6
paul_at_21c5:
    dec ebx
paul_at_21c6:
    mov ecx, dword ptr [_cur]
    mov edi, dword ptr [_dest]
    inc esi
    inc ecx
    inc edi
    mov dword ptr [_cur], ecx
    mov dword ptr [_dest], edi
    {noimm8s} cmp esi, 0x300
    jl paul_at_219f
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    call MySetPalette_
    mov eax, ebx
    {disp32} jmp paul_at_02ae
CinemaFadeIn_:
    push edx
    call BlackOut_
paul_at_2200:
    call IncrementCinemaFadeIn_
    mov edx, eax
    {noimm8s} mov eax, 2
    call WaitTicks_
    test dx, dx
    jne paul_at_2200
    pop edx
    ret
ComputeCinemaText_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    xor edx, edx
    mov dword ptr [_linecount], edx
paul_at_2225:
    mov edx, dword ptr [_linecount]
    movsx ebx, cx
    add edx, ebx
    mov eax, dword ptr [edx*4 + _gString]
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12768
    call strcmp_
    test eax, eax
    je paul_at_2280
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
    jmp paul_at_2225
paul_at_2280:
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
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 12772
    call FindGString_
    cwde
    mov dword ptr [_line], eax
    test eax, eax
    jl paul_at_22ff
    {noimm8s} mov ecx, OFFSET FLAT:__nullarea + 12768
paul_at_22bf:
    test bx, bx
    je paul_at_22f3
paul_at_22c4:
    mov eax, dword ptr [_line]
    mov edx, ecx
    mov eax, dword ptr [eax*4 + _gString]
    call strcmp_
    mov edx, dword ptr [_line]
    inc edx
    test eax, eax
    je paul_at_22ea
    mov dword ptr [_line], edx
    jmp paul_at_22c4
paul_at_22ea:
    mov dword ptr [_line], edx
    dec ebx
    jmp paul_at_22bf
paul_at_22f3:
    movsx eax, word ptr [_line]
    call ComputeCinemaText_
paul_at_22ff:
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
    jne paul_at_2345
    mov edx, dword ptr [esp]
    test dx, dx
    {disp32} je paul_at_23eb
    {disp32} jle paul_at_23eb
paul_at_2345:
    mov eax, dword ptr [_totalclock]
    add eax, 0xe
    mov dword ptr [_nextclock], eax
    test esi, esi
    jle paul_at_23a6
    movsx esi, word ptr [_nCrawlY]
    xor edi, edi
    xor ebp, ebp
    jmp paul_at_238f
paul_at_2363:
    cmp esi, -0xa
    jl paul_at_2388
    mov ebx, dword ptr [_line]
    movsx edx, si
    add ebx, edi
    movsx eax, word ptr [ebp + _nLeft]
    xor ecx, ecx
    mov ebx, dword ptr [ebx*4 + _gString]
    call myprintext_
paul_at_2388:
    add ebp, 2
    inc edi
    add esi, 0xa
paul_at_238f:
    cmp edi, dword ptr [_linecount]
    jge paul_at_239f
    {noimm8s} cmp esi, 0xc7
    jle paul_at_2363
paul_at_239f:
    dec word ptr [_nCrawlY]
paul_at_23a6:
    mov esi, dword ptr [esp]
    mov di, word ptr [_nCDTrackLength]
paul_at_23b0:
    cmp byte ptr [_KB_KeyDown + 1], 0
    jne paul_at_23eb
    cmp byte ptr [_KB_KeyDown + 28], 0
    jne paul_at_23eb
    cmp byte ptr [_KB_KeyDown + 57], 0
    jne paul_at_23eb
    test si, si
    je paul_at_23dc
    test di, di
    jne paul_at_23dc
paul_at_23d5:
    {noimm8s} mov eax, 1
    jmp paul_at_23ed
paul_at_23dc:
    mov eax, dword ptr [_nextclock]
    cmp eax, dword ptr [_totalclock]
    jg paul_at_23b0
    jmp paul_at_23d5
paul_at_23eb:
    xor eax, eax
paul_at_23ed:
    add esp, 4
    {disp32} jmp paul_at_02ad
DoCinemaText_:
    push ebx
    push ecx
    push edx
    cwde
    call ReadyCinemaText_
paul_at_23fe:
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
    jne paul_at_23fe
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
paul_dispatch_2430:
    .long paul_at_248b
paul_dispatch_2434:
    .long paul_at_252d
paul_dispatch_2438:
    .long paul_at_2548
paul_dispatch_243c:
    .long paul_at_2560
paul_dispatch_2440:
    .long paul_at_257b
paul_dispatch_2444:
    .long paul_at_2596
paul_dispatch_2448:
    .long paul_at_25a5
paul_dispatch_244c:
    .long paul_at_25b1
paul_dispatch_2450:
    .long paul_at_25ba
paul_dispatch_2454:
    .long paul_at_25be
paul_dispatch_2458:
    .long paul_at_25c5
paul_dispatch_245c:
    .long paul_at_25cc
paul_dispatch_2460:
    .long paul_at_25d3
paul_dispatch_2464:
    .long paul_at_25da
GoToTheCinema_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0x1c
    mov esi, eax
    call UnMaskStatus_
    lea eax, [esi - 1]
    cmp eax, 6
    {disp32} ja paul_at_267a
    jmp dword ptr cs:[eax*4 + paul_dispatch_2430]
paul_at_248b:
    {noimm8s} mov eax, 1
    {noimm8s} mov ebx, 0xd7e
paul_at_2495:
    call LoadCinemaPalette_
    mov word ptr [_cinematile], bx
paul_at_24a1:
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
    {disp32} ja paul_at_25e1
    jmp dword ptr cs:[eax*4 + paul_dispatch_244c]
paul_at_252d:
    {noimm8s} mov eax, 2
    {noimm8s} mov edx, 0xd7c
paul_at_2537:
    call LoadCinemaPalette_
    mov word ptr [_cinematile], dx
    {disp32} jmp paul_at_24a1
paul_at_2548:
    {noimm8s} mov eax, 3
    call LoadCinemaPalette_
    {noimm8s} mov word ptr [_cinematile], 0xd79
    {disp32} jmp paul_at_24a1
paul_at_2560:
    {noimm8s} mov eax, 4
    {noimm8s} mov edi, 0xd75
    call LoadCinemaPalette_
    mov word ptr [_cinematile], di
    {disp32} jmp paul_at_24a1
paul_at_257b:
    {noimm8s} mov eax, 5
    {noimm8s} mov ecx, 0xd7b
    call LoadCinemaPalette_
    mov word ptr [_cinematile], cx
    {disp32} jmp paul_at_24a1
paul_at_2596:
    {noimm8s} mov eax, 6
    {noimm8s} mov ebx, 0xd78
    {disp32} jmp paul_at_2495
paul_at_25a5:
    {noimm8s} mov eax, 7
    {noimm8s} mov edx, 0xd76
    jmp paul_at_2537
paul_at_25b1:
    {noimm8s} mov ebx, 4
paul_at_25b6:
    mov edx, ebx
    jmp paul_at_25eb
paul_at_25ba:
    xor ebx, edx
    jmp paul_at_25eb
paul_at_25be:
    {noimm8s} mov ebx, 2
    jmp paul_at_25b6
paul_at_25c5:
    {noimm8s} mov ebx, 7
    jmp paul_at_25eb
paul_at_25cc:
    {noimm8s} mov ebx, 3
    jmp paul_at_25b6
paul_at_25d3:
    {noimm8s} mov ebx, 8
    jmp paul_at_25b6
paul_at_25da:
    {noimm8s} mov ebx, 6
    jmp paul_at_25b6
paul_at_25e1:
    {noimm8s} mov eax, 0xa
    call WaitAnyKey_
paul_at_25eb:
    movsx eax, bx
    cmp eax, -1
    je paul_at_2621
    movsx eax, dx
    cmp eax, -1
    je paul_at_2619
    call CDplaying_
    test eax, eax
    je paul_at_2609
    call fadecdaudio_
paul_at_2609:
    movsx eax, dx
    {noimm8s} mov edx, 1
    add eax, 2
    call playCDtrack_
paul_at_2619:
    movsx eax, bx
    call DoCinemaText_
paul_at_2621:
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
paul_at_267a:
    add esp, 0x1c
    {disp32} jmp paul_at_02ae
CheckBeforeScene_:
    push ecx
    push edx
    cwde
    cmp eax, 0x14
    jne paul_at_2692
    call DoLastLevelCinema_
    pop edx
    pop ecx
    ret
paul_at_2692:
    movsx eax, word ptr [eax*2 + _cinpalfname + 62]
    test eax, eax
    je paul_at_26bc
    lea edx, [eax + eax]
    cmp word ptr [edx + _nCinemaSeen], 0
    jne paul_at_26bc
    {noimm8s} mov ecx, 1
    call GoToTheCinema_
    mov word ptr [edx + _nCinemaSeen], cx
paul_at_26bc:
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
    je paul_at_26ec
    call CheckBeforeScene_
paul_at_26ec:
    movsx ebx, bx
    movsx edx, dx
    movsx eax, cx
    call DrawTheMap_
    mov edx, eax
    cwde
    cmp eax, 0xb
    jne paul_at_2707
    call CheckBeforeScene_
paul_at_2707:
    mov eax, edx
    pop ecx
paul_at_270a:
    ret
DoAfterCinemaScene_:
    cwde
    mov ax, word ptr [eax*2 + _nBeforeScene + 38]
    test ax, ax
    je paul_at_270a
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
    je paul_at_2749
    call fadecdaudio_
paul_at_2749:
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, 9
    call playCDtrack_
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
paul_at_2777:
    mov edx, esi
    mov eax, dword ptr [ebx + _gString]
    call strcmp_
    test eax, eax
    jne paul_at_2790
    mov eax, ecx
    inc eax
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
paul_at_2790:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12780
    mov eax, dword ptr [ebx + _gString]
    call strcmp_
    test eax, eax
    jne paul_at_27ae
    {noimm8s} mov eax, 0xffffffff
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
paul_at_27ae:
    add ebx, 4
    inc ecx
    jmp paul_at_2777
CheckForEscape_:
    call KB_KeyWaiting_
    test eax, eax
    je paul_at_27d0
    call KB_Getch_
    movsx eax, al
    cmp eax, 0x1b
    jne paul_at_27d0
    {noimm8s} mov eax, 1
    ret
paul_at_27d0:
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
    {noimm8s} mov eax, 0xe27
    call loadtile_
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov esi, 0xa0
    mov edx, ecx
    sub esi, eax
    mov eax, ecx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov ebp, 0x51
    sub ebp, eax
    lea eax, [esi + ebx]
    mov dword ptr [esp], eax
    mov eax, esi
    shl eax, 2
    sub eax, esi
    shl eax, 3
    add eax, esi
    mov edx, dword ptr [_waloff + 14492]
    shl eax, 3
    add eax, edx
    add ecx, ebp
    lea edi, [eax + ebp]
    jmp paul_at_2853
paul_at_2836:
    mov edx, edi
    mov ebx, ebp
    {noimm8s} add edi, 0xc8
    jmp paul_at_284e
paul_at_2842:
    call RandomBit_
    shl al, 4
    inc ebx
    mov byte ptr [edx], al
    inc edx
paul_at_284e:
    cmp ebx, ecx
    jl paul_at_2842
    inc esi
paul_at_2853:
    cmp esi, dword ptr [esp]
    jl paul_at_2836
    push 0
    {noimm8s} mov ebx, 0xe27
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
    call UnMaskStatus_
    xor edx, edx
    movsx ecx, word ptr [_nScreenHeight]
    movsx ebx, word ptr [_nScreenWidth]
    xor eax, eax
    dec ecx
    dec ebx
    call setview_
    mov ebp, dword ptr [_totalclock]
    {noimm8s} mov eax, 0xffffffff
    {noimm8s} mov edx, 0x10
    call EraseScreen_
    call RestorePalette_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 12784
    mov dword ptr [esp + 4], edx
    call FindGString_
    mov dword ptr [esp + 8], eax
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 150]
    call PlayLocalSound_
    {noimm8s} mov eax, 0xe27
    call loadtile_
    movsx eax, word ptr [_tilesizx + 7246]
    movsx ecx, word ptr [_tilesizy + 7246]
    imul ecx, eax
    {noimm8s} mov ebx, 0xc
    mov edi, dword ptr [_waloff + 14492]
    {noimm8s} add ebp, 0xf0
    mov esi, edi
    mov dword ptr [esp], ebx
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
paul_at_2924:
    call KB_KeyWaiting_
    test eax, eax
    je paul_at_2934
    call KB_Getch_
    jmp paul_at_2924
paul_at_2934:
    cmp ebp, dword ptr [_totalclock]
    jle paul_at_296d
    mov esi, dword ptr [esp + 4]
    cmp esi, 0x74
    jge paul_at_294e
    lea edx, [esi + 0x14]
    mov dword ptr [esp + 4], edx
    jmp paul_at_295f
paul_at_294e:
    mov edi, dword ptr [esp]
    {noimm8s} cmp edi, 0xc0
    jge paul_at_295f
    lea eax, [edi + 0x14]
    mov dword ptr [esp], eax
paul_at_295f:
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [esp]
    call DoStatic_
    jmp paul_at_2934
paul_at_296d:
    mov byte ptr [_loadtilelockmode], 1
    {noimm8s} mov eax, 0xe27
    xor dl, dl
    call loadtile_
    mov byte ptr [_loadtilelockmode], dl
paul_at_2986:
    movsx edi, word ptr [esp + 8]
    mov edi, dword ptr [edi*4 + _gString]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    {disp32} je paul_at_2ac5
    {noimm8s} mov eax, 0xe27
    mov esi, dword ptr [esp + 8]
    call loadtile_
paul_at_29b2:
    movsx ebp, si
    mov edi, dword ptr [ebp*4 + _gString]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    je paul_at_29cd
    inc esi
    jmp paul_at_29b2
paul_at_29cd:
    mov edx, dword ptr [esp + 8]
    movsx eax, dx
    sub ebp, eax
    {noimm8s} mov eax, 0x51
    shl ebp, 2
    sub esi, edx
    sub eax, ebp
    mov dword ptr [esp + 0xc], esi
    mov ebp, eax
paul_at_29e8:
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
    {disp32} je paul_at_2a7e
    {noimm8s} mov edi, 0x46
    mov dword ptr [esp + 8], eax
    mov esi, dword ptr [esi + _gString]
paul_at_2a1c:
    mov dh, byte ptr [esi]
    test dh, dh
    je paul_at_2a76
    movsx eax, dh
    cmp eax, 0x20
    je paul_at_2a39
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 142]
    call PlayLocalSound_
paul_at_2a39:
    {noimm8s} mov edx, 0xe27
    mov ecx, ebp
    mov ebx, edi
    movsx eax, byte ptr [esi]
    call CopyCharToBitmap_
    push 0
    {noimm8s} mov ebx, 0xe27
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
    jne paul_at_2ac5
    jmp paul_at_2a1c
paul_at_2a76:
    add ebp, 8
    {disp32} jmp paul_at_29e8
paul_at_2a7e:
    mov dword ptr [esp + 8], eax
    call KB_FlushKeyboardQueue_
    call KB_ClearKeysDown_
    movsx eax, word ptr [esp + 0xc]
    add eax, 2
    imul eax, eax, 0x78
    mov esi, dword ptr [_totalclock]
    add esi, eax
paul_at_2a9f:
    cmp esi, dword ptr [_totalclock]
    {disp32} jle paul_at_2986
    call KB_KeyWaiting_
    test eax, eax
    je paul_at_2a9f
    call KB_Getch_
    movsx eax, al
    cmp eax, 0x1b
    {disp32} jne paul_at_2986
paul_at_2ac5:
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 150]
    call PlayLocalSound_
paul_at_2ad4:
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [esp]
    mov ecx, dword ptr [esp]
    call DoStatic_
    cmp ecx, 0x14
    jle paul_at_2af0
    lea ebp, [ecx - 0x14]
    mov dword ptr [esp], ebp
    jmp paul_at_2ad4
paul_at_2af0:
    mov esi, dword ptr [esp + 4]
    cmp esi, 0x14
    jle paul_at_2b02
    lea edi, [esi - 0x14]
    mov dword ptr [esp + 4], edi
    jmp paul_at_2ad4
paul_at_2b02:
    {noimm8s} mov eax, 0xffffffff
    call EraseScreen_
    {noimm8s} mov eax, 0xe27
    call loadtile_
    xor eax, eax
    call FadeOut_
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call MySetView_
    call MaskStatus_
    add esp, 0x10
    {disp32} jmp paul_at_02ad
ps_module_end:
