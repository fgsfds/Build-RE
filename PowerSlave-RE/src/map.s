# Reconstructed map.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitMap_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov ecx, 0x80
    {noimm8s} mov eax, OFFSET FLAT:_show2dsector
    xor edx, edx
    call __STOSB
    {noimm8s} mov ecx, 0x400
    {noimm8s} mov eax, OFFSET FLAT:_show2dwall
    xor edx, edx
    call __STOSB
    {noimm8s} mov ecx, 0x200
    {noimm8s} mov eax, OFFSET FLAT:_show2dsprite
    xor edx, edx
    {noimm8s} mov ebx, 0x40
    call __STOSB
    {noimm8s} mov edx, 0x3e8
    mov dword ptr [_ldMapZoom], ebx
    mov dword ptr [_lMapZoom], edx
    pop edx
    pop ecx
    pop ebx
    ret
GrabMap_:
    push edx
    xor edx, edx
    jmp map_at_005d
map_at_0055:
    mov eax, edx
    call MarkSectorSeen_
    inc edx
map_at_005d:
    movsx eax, word ptr [_numsectors]
    cmp edx, eax
    jl map_at_0055
    pop edx
    ret
MarkSectorSeen_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edx, eax
    {noimm8s} mov edi, 1
    mov ecx, edx
    movsx ebx, ax
    xor ch, ch
    mov eax, ebx
    and cl, 7
    sar eax, 3
    movsx ecx, cx
    movsx esi, byte ptr [eax + _show2dsector]
    shl edi, cl
    test esi, edi
    jne map_at_00ed
    mov cl, dl
    mov dl, 1
    and cl, 7
    shl dl, cl
    or byte ptr [eax + _show2dsector], dl
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    mov edx, ebx
    add eax, ebx
    xor edx, ebx
    xor ebx, ebx
    mov dx, word ptr [eax + _sector]
    mov bx, word ptr [eax + _sector + 2]
    mov eax, edx
    add ebx, edx
    jmp map_at_00e9
map_at_00ca:
    mov cl, al
    and cl, 7
    mov ch, 1
    mov edx, eax
    shl ch, cl
    sar edx, 3
    mov cl, ch
    mov ch, byte ptr [edx + _show2dwall]
    or ch, cl
    inc eax
    mov byte ptr [edx + _show2dwall], ch
map_at_00e9:
    cmp eax, ebx
    jl map_at_00ca
map_at_00ed:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
drawoverheadmap_:
    push esi
    push edi
    push ebp
    sub esp, 0x64
    push eax
    push edx
    {noimm8s} mov eax, 0x800
    movsx edx, cx
    sub eax, edx
    {noimm8s} and eax, 0x7ff
    movsx edi, word ptr [eax*2 + _sintable]
    imul edi, ebx
    {noimm8s} mov eax, 0x600
    sub eax, edx
    {noimm8s} and eax, 0x7ff
    movsx ebp, word ptr [eax*2 + _sintable]
    imul ebp, ebx
    {noimm8s} mov ecx, 0x10
    mov eax, edi
    mov ebx, dword ptr [_yxaspect]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [_yxaspect]
    mov dword ptr [esp + 0x58], eax
    mov eax, ebp
    imul ebx
    shrd eax, edx, cl
    push 0x18
    mov edx, dword ptr [_ydim]
    mov dword ptr [esp + 0x58], eax
    shl edx, 0xb
    mov eax, dword ptr [_xdim]
    lea ecx, [edx + 0x5000]
    shl eax, 0xb
    {noimm8s} sub edx, 0x5000
    mov ebx, eax
    call drawline256_
    push 0x18
    mov edx, dword ptr [_ydim]
    mov ebx, dword ptr [_xdim]
    shl edx, 0xb
    shl ebx, 0xb
    lea ecx, [edx - 0x5000]
    lea eax, [ebx - 0x5000]
    call drawline256_
    push 0x18
    mov edx, dword ptr [_ydim]
    mov ebx, dword ptr [_xdim]
    shl edx, 0xb
    shl ebx, 0xb
    lea ecx, [edx - 0x5000]
    lea eax, [ebx + 0x5000]
    call drawline256_
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 6]
    imul eax, eax, 0x2b
    xor edx, edx
    mov dword ptr [esp + 0x28], edx
    mov eax, dword ptr [eax + _sprite + 8]
    mov dword ptr [esp + 0x34], edx
    mov dword ptr [esp + 0x24], eax
    {disp32} jmp map_at_045c
map_at_01f3:
    mov eax, dword ptr [esp + 0x34]
    xor edx, edx
    mov ebx, dword ptr [esp + 0x34]
    mov dx, word ptr [eax + _sector]
    xor eax, eax
    mov ax, word ptr [ebx + _sector + 2]
    add eax, edx
    dec eax
    mov dword ptr [esp + 0x38], eax
    mov eax, dword ptr [ebx + _sector + 12]
    mov dword ptr [esp + 0x3c], eax
    mov eax, dword ptr [ebx + _sector + 16]
    mov ebx, dword ptr [esp + 0x24]
    mov dword ptr [esp + 0xc], eax
    sub eax, ebx
    test eax, eax
    jns map_at_0234
    neg eax
map_at_0234:
    sar eax, 0xd
    mov dword ptr [esp + 0x68], eax
    cwde
    cmp eax, 0xc
    jle map_at_0249
    {noimm8s} mov dword ptr [esp + 0x68], 0xc
map_at_0249:
    {noimm8s} mov eax, 0x6f
    mov ecx, dword ptr [esp + 0x68]
    {noimm8s} mov esi, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x60], edx
    sub eax, ecx
    shl edx, 5
    mov dword ptr [esp + 0x68], eax
    add esi, edx
    {disp32} jmp map_at_043a
map_at_026b:
    movsx eax, word ptr [esi + 0xc]
    test eax, eax
    {disp32} jl map_at_042e
    mov edx, dword ptr [esp + 0x60]
    mov ecx, dword ptr [esp + 0x60]
    sar edx, 3
    and ecx, 7
    movsx ebx, byte ptr [edx + _show2dwall]
    {noimm8s} mov edx, 1
    shl edx, cl
    test ebx, edx
    {disp32} je map_at_042e
    cmp eax, dword ptr [esp + 0x60]
    jle map_at_02c3
    mov edx, eax
    and eax, 7
    sar edx, 3
    mov cl, al
    {noimm8s} mov eax, 1
    movsx edx, byte ptr [edx + _show2dwall]
    shl eax, cl
    and eax, edx
    test eax, eax
    {disp32} jg map_at_042e
map_at_02c3:
    movsx eax, word ptr [esi + 0xa]
    imul eax, eax, 0x25
    mov ebx, dword ptr [esp + 0x3c]
    cmp ebx, dword ptr [eax + _sector + 12]
    jne map_at_02fe
    mov ecx, dword ptr [esp + 0xc]
    cmp ecx, dword ptr [eax + _sector + 16]
    jne map_at_02fe
    movsx eax, word ptr [esi + 0xc]
    shl eax, 5
    movsx edx, word ptr [esi + 0x14]
    movsx eax, word ptr [eax + _wall + 20]
    or eax, edx
    test al, 0x30
    {disp32} je map_at_042e
map_at_02fe:
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [esi]
    sub eax, edx
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esi + 4]
    sub eax, ebx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x10], eax
    mov ebx, edi
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x18], eax
    mov ebx, ebp
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x18]
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x58]
    sub edx, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x44], edx
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x54]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x18]
    add edx, eax
    movsx eax, word ptr [esi + 8]
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov ecx, dword ptr [esp + 4]
    mov dword ptr [esp + 0x4c], edx
    mov edx, dword ptr [eax]
    sub edx, ecx
    mov eax, dword ptr [eax + 4]
    mov dword ptr [esp + 0x14], edx
    mov edx, dword ptr [esp]
    mov ebx, edi
    sub eax, edx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x18], eax
    mov ebx, ebp
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x18]
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x58]
    sub edx, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x48], edx
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x54]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, cl
    movsx edx, word ptr [esp + 0x68]
    mov ebx, dword ptr [esp + 0x18]
    push edx
    mov edx, dword ptr [_ydim]
    add eax, ebx
    shl edx, 0xb
    mov ecx, dword ptr [esp + 0x50]
    add eax, edx
    mov ebx, dword ptr [esp + 0x4c]
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [_xdim]
    add edx, ecx
    shl eax, 0xb
    mov ecx, dword ptr [esp + 0x48]
    add ebx, eax
    add eax, ecx
    mov ecx, dword ptr [esp + 0x1c]
    call drawline256_
map_at_042e:
    mov eax, dword ptr [esp + 0x60]
    inc eax
    add esi, 0x20
    mov dword ptr [esp + 0x60], eax
map_at_043a:
    mov eax, dword ptr [esp + 0x60]
    cmp eax, dword ptr [esp + 0x38]
    {disp32} jle map_at_026b
    mov esi, dword ptr [esp + 0x34]
    mov eax, dword ptr [esp + 0x28]
    add esi, 0x25
    inc eax
    mov dword ptr [esp + 0x34], esi
    mov dword ptr [esp + 0x28], eax
map_at_045c:
    mov ecx, dword ptr [esp + 0x28]
    movsx eax, word ptr [_numsectors]
    cmp eax, ecx
    {disp32} jg map_at_01f3
    xor esi, esi
    mov dword ptr [esp + 0x2c], esi
    mov dword ptr [esp + 0x30], esi
    {disp32} jmp map_at_07d0
map_at_047e:
    mov eax, dword ptr [esp + 0x30]
    xor edx, edx
    mov ebx, dword ptr [esp + 0x30]
    mov dx, word ptr [eax + _sector]
    xor eax, eax
    mov ax, word ptr [ebx + _sector + 2]
    add eax, edx
    dec eax
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [ebx + _sector + 16]
    sub eax, dword ptr [esp + 0x24]
    test eax, eax
    jns map_at_04af
    neg eax
map_at_04af:
    sar eax, 0xd
    mov dword ptr [esp + 0x64], eax
    cwde
    cmp eax, 0xf
    {disp32} jg map_at_07bc
    {noimm8s} mov eax, 0x6f
    mov esi, dword ptr [esp + 0x64]
    mov dword ptr [esp + 0x5c], edx
    shl edx, 5
    sub eax, esi
    {noimm8s} mov esi, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x64], eax
    add esi, edx
    {disp32} jmp map_at_066b
map_at_04e2:
    cmp word ptr [esi + 0xc], 0
    {disp32} jge map_at_065f
    mov ecx, dword ptr [esp + 0x5c]
    {noimm8s} mov edx, 1
    sar eax, 3
    and ecx, 7
    movsx eax, byte ptr [eax + _show2dwall]
    shl edx, cl
    test eax, edx
    {disp32} je map_at_065f
    movsx eax, word ptr [esi + 0xe]
    add eax, eax
    cmp word ptr [eax + _tilesizx], 0
    {disp32} je map_at_065f
    cmp word ptr [eax + _tilesizy], 0
    {disp32} je map_at_065f
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [esi]
    sub eax, edx
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esi + 4]
    sub eax, ebx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x10], eax
    mov ebx, edi
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x18], eax
    mov ebx, ebp
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x18]
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x58]
    sub edx, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x20], edx
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x54]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x18]
    add edx, eax
    movsx eax, word ptr [esi + 8]
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov ecx, dword ptr [esp + 4]
    mov dword ptr [esp + 8], edx
    mov edx, dword ptr [eax]
    sub edx, ecx
    mov eax, dword ptr [eax + 4]
    mov dword ptr [esp + 0x14], edx
    mov edx, dword ptr [esp]
    mov ebx, edi
    sub eax, edx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x18], eax
    mov ebx, ebp
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x18]
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x58]
    sub edx, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x1c], edx
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x54]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, cl
    mov ecx, dword ptr [esp + 0x18]
    mov ebx, dword ptr [_xdim]
    mov edx, dword ptr [esp + 0x1c]
    shl ebx, 0xb
    add ecx, eax
    movsx eax, word ptr [esp + 0x64]
    add edx, ebx
    push eax
    mov eax, dword ptr [_ydim]
    mov dword ptr [esp + 0x20], edx
    shl eax, 0xb
    mov edx, dword ptr [esp + 0xc]
    add ecx, eax
    add edx, eax
    mov eax, dword ptr [esp + 0x24]
    add eax, ebx
    mov ebx, dword ptr [esp + 0x20]
    call drawline256_
map_at_065f:
    mov ebx, dword ptr [esp + 0x5c]
    inc ebx
    add esi, 0x20
    mov dword ptr [esp + 0x5c], ebx
map_at_066b:
    mov eax, dword ptr [esp + 0x5c]
    cmp eax, dword ptr [esp + 0x40]
    {disp32} jle map_at_04e2
    cmp word ptr [_bShowTowers], 0
    {disp32} je map_at_07bc
    movsx eax, word ptr [_headspritestat + 812]
    {disp32} jmp map_at_07ab
map_at_0693:
    imul esi, ecx, 0x2b
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [esi + _sprite]
    sub eax, edx
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esi + _sprite + 4]
    sub eax, ebx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x10], eax
    mov ebx, edi
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov esi, eax
    mov ebx, ebp
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x58]
    sub esi, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x20], esi
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x54]
    mov esi, eax
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} push 0xaa
    mov ebx, dword ptr [esp + 0x24]
    add esi, eax
    mov edx, dword ptr [_ydim]
    lea eax, [esi + 0x800]
    shl edx, 0xb
    mov dword ptr [esp + 0xc], eax
    lea ecx, [eax + edx]
    {noimm8s} sub ebx, 0x800
    mov eax, dword ptr [_xdim]
    shl eax, 0xb
    {noimm8s} sub esi, 0x800
    add eax, ebx
    add edx, esi
    mov ebx, eax
    call drawline256_
    {noimm8s} push 0xaa
    mov ecx, dword ptr [esp + 0xc]
    mov ebx, dword ptr [esp + 0x24]
    mov eax, dword ptr [_xdim]
    mov edx, dword ptr [_ydim]
    shl eax, 0xb
    shl edx, 0xb
    add eax, ebx
    add ecx, edx
    mov ebx, eax
    add edx, esi
    call drawline256_
    {noimm8s} push 0xaa
    mov ecx, dword ptr [esp + 0xc]
    mov ebx, dword ptr [esp + 0x24]
    mov edx, dword ptr [_ydim]
    mov eax, dword ptr [_xdim]
    shl edx, 0xb
    {noimm8s} add ebx, 0x800
    shl eax, 0xb
    add eax, ebx
    add ecx, edx
    mov ebx, eax
    add edx, esi
    call drawline256_
    mov eax, dword ptr [esp + 0x50]
    movsx eax, word ptr [eax*2 + _nextspritestat]
map_at_07ab:
    mov dword ptr [esp + 0x50], eax
    mov ecx, dword ptr [esp + 0x50]
    cmp ecx, -1
    {disp32} jne map_at_0693
map_at_07bc:
    mov ecx, dword ptr [esp + 0x30]
    mov esi, dword ptr [esp + 0x2c]
    add ecx, 0x25
    inc esi
    mov dword ptr [esp + 0x30], ecx
    mov dword ptr [esp + 0x2c], esi
map_at_07d0:
    mov edx, dword ptr [esp + 0x2c]
    movsx eax, word ptr [_numsectors]
    cmp eax, edx
    {disp32} jg map_at_047e
    add esp, 0x6c
    pop ebp
    pop edi
    pop esi
    ret
UpdateMap_:
    push edx
    movsx edx, word ptr [_initsect]
    mov eax, edx
    shl eax, 3
    add eax, edx
    movsx eax, byte ptr [edx + eax*4 + _sector + 28]
    cmp eax, 3
    jne map_at_0816
    mov eax, dword ptr [_nLocalPlayer]
    cmp word ptr [eax*2 + _nPlayerTorch], 0
    je map_at_0822
map_at_0816:
    movsx eax, word ptr [_initsect]
    call MarkSectorSeen_
map_at_0822:
    pop edx
    ret
DrawMap_:
    push ebx
    push ecx
    push edx
    cmp word ptr [_nFreeze], 0
    jne map_at_0851
    mov eax, dword ptr [_initx]
    mov edx, dword ptr [_inity]
    movsx ecx, word ptr [_inita]
    mov ebx, dword ptr [_lMapZoom]
    movsx ecx, cx
    call drawoverheadmap_
map_at_0851:
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
