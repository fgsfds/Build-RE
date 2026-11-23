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
    sub esp, 0x68
    push eax
    push edx
    {noimm8s} mov edx, 0x800
    movsx eax, cx
    sub edx, eax
    {noimm8s} and edx, 0x7ff
    movsx ebp, word ptr [edx*2 + _sintable]
    imul ebp, ebx
    {noimm8s} mov edx, 0x600
    sub edx, eax
    mov eax, edx
    {noimm8s} and eax, 0x7ff
    movsx edi, word ptr [eax*2 + _sintable]
    imul edi, ebx
    {noimm8s} mov ecx, 0x10
    mov eax, ebp
    mov ebx, dword ptr [_yxaspect]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [_yxaspect]
    mov dword ptr [esp + 0x58], eax
    mov eax, edi
    imul ebx
    shrd eax, edx, cl
    push 0x18
    mov edx, dword ptr [_ydim]
    mov dword ptr [esp + 0x60], eax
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
    mov dword ptr [esp + 0x38], edx
    mov dword ptr [esp + 0x24], eax
    {disp32} jmp map_at_045b
map_at_01f6:
    mov eax, dword ptr [esp + 0x38]
    xor edx, edx
    mov ebx, dword ptr [esp + 0x38]
    mov dx, word ptr [eax + _sector]
    xor eax, eax
    mov ax, word ptr [ebx + _sector + 2]
    add eax, edx
    dec eax
    mov dword ptr [esp + 0x44], eax
    mov eax, dword ptr [ebx + _sector + 12]
    mov dword ptr [esp + 0x3c], eax
    mov eax, dword ptr [ebx + _sector + 16]
    mov ebx, dword ptr [esp + 0x24]
    mov dword ptr [esp + 8], eax
    sub eax, ebx
    test eax, eax
    jns map_at_0237
    neg eax
map_at_0237:
    sar eax, 0xd
    mov dword ptr [esp + 0x6c], eax
    cwde
    cmp eax, 0xf
    {disp32} jg map_at_0447
    {noimm8s} mov eax, 0x6f
    mov ebx, dword ptr [esp + 0x6c]
    {noimm8s} mov esi, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x64], edx
    sub eax, ebx
    shl edx, 5
    mov dword ptr [esp + 0x6c], eax
    add esi, edx
    {disp32} jmp map_at_0439
map_at_026a:
    movsx eax, word ptr [esi + 0xc]
    test eax, eax
    {disp32} jl map_at_042d
    mov edx, dword ptr [esp + 0x64]
    mov ecx, dword ptr [esp + 0x64]
    {noimm8s} mov ebx, 1
    sar edx, 3
    and ecx, 7
    movsx edx, byte ptr [edx + _show2dwall]
    shl ebx, cl
    test edx, ebx
    {disp32} je map_at_042d
    cmp eax, dword ptr [esp + 0x64]
    jle map_at_02c2
    mov edx, eax
    and eax, 7
    sar edx, 3
    mov cl, al
    {noimm8s} mov eax, 1
    movsx edx, byte ptr [edx + _show2dwall]
    shl eax, cl
    and eax, edx
    test eax, eax
    {disp32} jg map_at_042d
map_at_02c2:
    movsx eax, word ptr [esi + 0xa]
    imul eax, eax, 0x25
    mov ebx, dword ptr [esp + 0x3c]
    cmp ebx, dword ptr [eax + _sector + 12]
    jne map_at_02fd
    mov ecx, dword ptr [esp + 8]
    cmp ecx, dword ptr [eax + _sector + 16]
    jne map_at_02fd
    movsx eax, word ptr [esi + 0xc]
    shl eax, 5
    movsx edx, word ptr [eax + _wall + 20]
    movsx eax, word ptr [esi + 0x14]
    or eax, edx
    test al, 0x30
    {disp32} je map_at_042d
map_at_02fd:
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [esi]
    sub eax, edx
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esi + 4]
    sub eax, ebx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0xc], eax
    mov ebx, ebp
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x14], eax
    mov ebx, edi
    mov eax, dword ptr [esp + 0xc]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x14]
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x58]
    sub edx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x48], edx
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x14]
    add edx, eax
    movsx eax, word ptr [esi + 8]
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov ecx, dword ptr [esp + 4]
    mov dword ptr [esp + 0x4c], edx
    mov edx, dword ptr [eax]
    sub edx, ecx
    mov eax, dword ptr [eax + 4]
    mov dword ptr [esp + 0x10], edx
    mov edx, dword ptr [esp]
    mov ebx, ebp
    sub eax, edx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x14], eax
    mov ebx, edi
    mov eax, dword ptr [esp + 0xc]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x14]
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x58]
    sub edx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x50], edx
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    movsx edx, word ptr [esp + 0x6c]
    mov ebx, dword ptr [esp + 0x14]
    push edx
    mov edx, dword ptr [_ydim]
    add eax, ebx
    shl edx, 0xb
    mov ecx, dword ptr [esp + 0x50]
    add eax, edx
    mov ebx, dword ptr [esp + 0x54]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [_xdim]
    add edx, ecx
    shl eax, 0xb
    mov ecx, dword ptr [esp + 0x4c]
    add ebx, eax
    add eax, ecx
    mov ecx, dword ptr [esp + 0x18]
    call drawline256_
map_at_042d:
    mov eax, dword ptr [esp + 0x64]
    inc eax
    add esi, 0x20
    mov dword ptr [esp + 0x64], eax
map_at_0439:
    mov eax, dword ptr [esp + 0x64]
    cmp eax, dword ptr [esp + 0x44]
    {disp32} jle map_at_026a
map_at_0447:
    mov edx, dword ptr [esp + 0x38]
    mov ebx, dword ptr [esp + 0x28]
    add edx, 0x25
    inc ebx
    mov dword ptr [esp + 0x38], edx
    mov dword ptr [esp + 0x28], ebx
map_at_045b:
    mov ecx, dword ptr [esp + 0x28]
    movsx eax, word ptr [_numsectors]
    cmp eax, ecx
    {disp32} jg map_at_01f6
    xor esi, esi
    mov dword ptr [esp + 0x30], esi
    mov dword ptr [esp + 0x34], esi
    mov dword ptr [esp + 0x2c], esi
    {disp32} jmp map_at_07f7
map_at_0481:
    mov eax, dword ptr [esp + 0x34]
    xor edx, edx
    mov ebx, dword ptr [esp + 0x34]
    mov dx, word ptr [eax + _sector]
    xor eax, eax
    mov ax, word ptr [ebx + _sector + 2]
    add eax, edx
    dec eax
    mov esi, dword ptr [esp + 0x24]
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [ebx + _sector + 16]
    sub eax, esi
    test eax, eax
    jns map_at_04b4
    neg eax
map_at_04b4:
    sar eax, 0xd
    mov dword ptr [esp + 0x68], eax
    cwde
    cmp eax, 0xf
    {disp32} jg map_at_07d8
    {noimm8s} mov eax, 0x6f
    mov ecx, dword ptr [esp + 0x68]
    {noimm8s} mov esi, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x60], edx
    sub eax, ecx
    shl edx, 5
    mov dword ptr [esp + 0x68], eax
    add esi, edx
    {disp32} jmp map_at_0677
map_at_04e7:
    cmp word ptr [esi + 0xc], 0
    {disp32} jge map_at_066b
    mov eax, dword ptr [esp + 0x60]
    mov ecx, dword ptr [esp + 0x60]
    {noimm8s} mov edx, 1
    sar eax, 3
    and ecx, 7
    movsx eax, byte ptr [eax + _show2dwall]
    shl edx, cl
    test eax, edx
    {disp32} je map_at_066b
    movsx eax, word ptr [esi + 0xe]
    add eax, eax
    cmp word ptr [eax + _tilesizx], 0
    {disp32} je map_at_066b
    cmp word ptr [eax + _tilesizy], 0
    {disp32} je map_at_066b
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [esi]
    sub eax, ebx
    mov ecx, dword ptr [esp]
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esi + 4]
    mov ebx, ebp
    sub eax, ecx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x14], eax
    mov ebx, edi
    mov eax, dword ptr [esp + 0xc]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x14]
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x58]
    sub edx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x20], edx
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x14]
    add edx, eax
    movsx eax, word ptr [esi + 8]
    shl eax, 5
    mov ebx, dword ptr [esp + 4]
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov ecx, dword ptr [esp]
    mov dword ptr [esp + 0x1c], edx
    mov edx, dword ptr [eax]
    mov eax, dword ptr [eax + 4]
    sub edx, ebx
    mov ebx, ebp
    sub eax, ecx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0xc], eax
    mov eax, edx
    mov dword ptr [esp + 0x10], edx
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x14], eax
    mov ebx, edi
    mov eax, dword ptr [esp + 0xc]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x14]
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x58]
    sub edx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x18], edx
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    mov ecx, dword ptr [esp + 0x14]
    add ecx, eax
    movsx eax, word ptr [esp + 0x68]
    push eax
    mov eax, dword ptr [_ydim]
    mov ebx, dword ptr [esp + 0x1c]
    shl eax, 0xb
    mov edx, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x1c], eax
    add ecx, eax
    mov eax, dword ptr [_xdim]
    add edx, dword ptr [esp + 0x1c]
    shl eax, 0xb
    mov dword ptr [esp + 0x1c], edx
    mov edx, dword ptr [esp + 0x24]
    add ebx, eax
    add eax, edx
    mov edx, dword ptr [esp + 0x1c]
    call drawline256_
map_at_066b:
    mov ebx, dword ptr [esp + 0x60]
    inc ebx
    add esi, 0x20
    mov dword ptr [esp + 0x60], ebx
map_at_0677:
    mov eax, dword ptr [esp + 0x60]
    cmp eax, dword ptr [esp + 0x40]
    {disp32} jle map_at_04e7
    mov eax, dword ptr [esp + 0x2c]
    movsx eax, word ptr [eax + _headspritesect]
    {disp32} jmp map_at_07c7
map_at_0695:
    imul esi, ecx, 0x2b
    movsx eax, word ptr [esi + _sprite + 35]
    cmp eax, 0x78
    {disp32} jne map_at_07bb
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [esi + _sprite]
    sub eax, edx
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esi + _sprite + 4]
    sub eax, ebx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0xc], eax
    mov ebx, ebp
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov esi, eax
    mov ebx, edi
    mov eax, dword ptr [esp + 0xc]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x58]
    sub esi, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x20], esi
    imul ebx
    shrd eax, edx, cl
    {noimm8s} mov ecx, 0x10
    mov ebx, dword ptr [esp + 0x5c]
    mov esi, eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, cl
    {noimm8s} push 0x98
    lea edx, [esi + eax]
    mov eax, dword ptr [_ydim]
    mov ebx, dword ptr [esp + 0x24]
    shl eax, 0xb
    lea esi, [edx + 0x800]
    mov dword ptr [esp + 0x1c], eax
    lea ecx, [eax + esi]
    {noimm8s} sub ebx, 0x800
    mov eax, dword ptr [_xdim]
    shl eax, 0xb
    {noimm8s} sub edx, 0x800
    add eax, ebx
    mov ebx, dword ptr [esp + 0x1c]
    mov dword ptr [esp + 0x1c], edx
    add edx, ebx
    mov ebx, eax
    call drawline256_
    {noimm8s} push 0x98
    mov ebx, dword ptr [esp + 0x24]
    mov eax, dword ptr [_xdim]
    mov edx, dword ptr [_ydim]
    shl eax, 0xb
    shl edx, 0xb
    add eax, ebx
    mov ebx, dword ptr [esp + 0x1c]
    lea ecx, [esi + edx]
    add edx, ebx
    mov ebx, eax
    call drawline256_
    {noimm8s} push 0x98
    mov eax, dword ptr [esp + 0x24]
    mov edx, dword ptr [_ydim]
    mov ebx, dword ptr [_xdim]
    shl edx, 0xb
    shl ebx, 0xb
    {noimm8s} add eax, 0x800
    lea ecx, [esi + edx]
    add eax, ebx
    mov esi, dword ptr [esp + 0x1c]
    mov ebx, eax
    add edx, esi
    call drawline256_
map_at_07bb:
    mov eax, dword ptr [esp + 0x54]
    movsx eax, word ptr [eax*2 + _nextspritesect]
map_at_07c7:
    mov dword ptr [esp + 0x54], eax
    mov ecx, dword ptr [esp + 0x54]
    cmp ecx, -1
    {disp32} jne map_at_0695
map_at_07d8:
    mov eax, dword ptr [esp + 0x34]
    mov edx, dword ptr [esp + 0x2c]
    mov ebx, dword ptr [esp + 0x30]
    add eax, 0x25
    add edx, 2
    inc ebx
    mov dword ptr [esp + 0x34], eax
    mov dword ptr [esp + 0x2c], edx
    mov dword ptr [esp + 0x30], ebx
map_at_07f7:
    mov ecx, dword ptr [esp + 0x30]
    movsx eax, word ptr [_numsectors]
    cmp eax, ecx
    {disp32} jg map_at_0481
    add esp, 0x70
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
    jne map_at_083d
    mov eax, dword ptr [_nLocalPlayer]
    cmp word ptr [eax*2 + _nPlayerTorch], 0
    je map_at_0849
map_at_083d:
    movsx eax, word ptr [_initsect]
    call MarkSectorSeen_
map_at_0849:
    pop edx
    ret
DrawMap_:
    push ebx
    push ecx
    push edx
    cmp word ptr [_nFreeze], 0
    jne map_at_0878
    mov eax, dword ptr [_initx]
    mov edx, dword ptr [_inity]
    movsx ecx, word ptr [_inita]
    mov ebx, dword ptr [_lMapZoom]
    movsx ecx, cx
    call drawoverheadmap_
map_at_0878:
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
