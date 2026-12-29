# Reconstructed anims.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitAnims_:
    push edx
    xor eax, eax
    xor edx, edx
anims_at_0005:
    mov word ptr [edx + _AnimsFree], ax
    inc eax
    add edx, 2
    {noimm8s} cmp eax, 0x190
    jl anims_at_0005
    mov word ptr [_nAnimsFree], ax
    mov ax, word ptr [_SeqOffsets + 82]
    {noimm8s} add eax, 0x15
    mov word ptr [_nMagicSeq], ax
    mov ax, word ptr [_SeqOffsets + 128]
    mov word ptr [_nPreMagicSeq], ax
    mov ax, word ptr [_SeqOffsets + 82]
    {noimm8s} add eax, 0xc
    mov word ptr [_nSavePointSeq], ax
    pop edx
    ret
DestroyAnim_:
    push ebx
    push ecx
    push edx
    mov ebx, eax
    movsx ecx, ax
    mov ax, word ptr [ecx*8 + _AnimList + 6]
    test ax, ax
    jl anims_at_0096
    movsx edx, ax
    mov eax, edx
    imul edx, edx, 0x2b
    call StopSpriteSound_
    movsx eax, word ptr [ecx*2 + _AnimRunRec]
    call SubRunRec_
    movsx eax, word ptr [edx + _sprite + 41]
    call DoSubRunRec_
    mov ax, word ptr [edx + _sprite + 37]
    dec eax
    cwde
    call FreeRun_
anims_at_0096:
    mov ax, word ptr [_nAnimsFree]
    movsx edx, ax
    inc eax
    mov word ptr [edx*2 + _AnimsFree], bx
    mov word ptr [_nAnimsFree], ax
    pop edx
    pop ecx
    pop ebx
    ret
SetAnimCallback_:
    cwde
    mov dword ptr [eax*4 + _AnimCallback], edx
    ret
BuildAnim_:
    push esi
    push edi
    sub esp, 0xc
    mov esi, eax
    mov dword ptr [esp], edx
    mov dword ptr [esp + 4], ebx
    mov dx, word ptr [_nAnimsFree]
    test dx, dx
    jne anims_at_00df
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp anims_at_0291
anims_at_00df:
    mov ebx, edx
    dec ebx
    movsx eax, bx
    mov ax, word ptr [eax*2 + _AnimsFree]
    mov dword ptr [esp + 8], eax
    movsx eax, si
    mov word ptr [_nAnimsFree], bx
    cmp eax, -1
    jne anims_at_0111
    movsx eax, word ptr [esp + 0x20]
    {noimm8s} mov edx, 0x1f4
    call insertsprite_
    mov esi, eax
anims_at_0111:
    movsx eax, si
    imul eax, eax, 0x2b
    mov ebx, dword ptr [esp + 0x18]
    mov dword ptr [eax + _sprite + 4], ebx
    mov ebx, dword ptr [esp + 0x1c]
    mov dword ptr [eax + _sprite + 8], ebx
    mov ebx, dword ptr [esp + 0x28]
    xor bh, bh
    mov dword ptr [eax + _sprite], ecx
    and bl, 4
    xor ecx, ecx
    movsx ebx, bx
    mov word ptr [eax + _sprite + 12], cx
    test ebx, ebx
    je anims_at_015a
    mov byte ptr [eax + _sprite + 15], 4
    mov byte ptr [eax + _sprite + 14], 0xc0
    jmp anims_at_0169
anims_at_015a:
    xor dl, dl
    mov byte ptr [eax + _sprite + 15], dl
    mov byte ptr [eax + _sprite + 14], 0xf4
anims_at_0169:
    movsx eax, si
    imul eax, eax, 0x2b
    mov cl, 0xa
    mov bl, byte ptr [esp + 0x24]
    mov byte ptr [eax + _sprite + 16], cl
    {noimm8s} mov edi, 1
    mov byte ptr [eax + _sprite + 17], bl
    xor dl, dl
    mov byte ptr [eax + _sprite + 18], bl
    xor dh, dh
    mov word ptr [eax + _sprite + 21], di
    mov word ptr [eax + _sprite + 23], dx
    xor ch, ch
    mov byte ptr [eax + _sprite + 19], ch
    xor ebx, ebx
    mov byte ptr [eax + _sprite + 20], ch
    mov word ptr [eax + _sprite + 25], bx
    mov word ptr [eax + _sprite + 29], bx
    xor cl, cl
    movsx ebx, word ptr [eax + _sprite + 35]
    mov word ptr [eax + _sprite + 27], cx
    {noimm8s} cmp ebx, 0x384
    jge anims_at_01dd
    {noimm8s} mov word ptr [eax + _sprite + 39], 0xffff
anims_at_01dd:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    call HeadRun_
    inc eax
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [ebx + _sprite + 37], ax
    mov word ptr [ebx + _sprite + 31], cx
    movsx ecx, word ptr [esp + 8]
    mov ax, word ptr [ebx + _sprite + 37]
    mov edi, ecx
    dec eax
    {noimm8s} or edi, 0x100000
    cwde
    mov edx, edi
    call AddRunRec_
    mov edx, edi
    mov word ptr [ebx + _sprite + 41], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ecx*2 + _AnimRunRec], ax
    movsx eax, word ptr [esp]
    mov di, word ptr [eax*2 + _SeqOffsets]
    mov eax, dword ptr [esp + 4]
    xor edx, edx
    add edi, eax
    mov al, byte ptr [esp + 0x28]
    mov word ptr [ecx*8 + _AnimList + 6], si
    mov byte ptr [ecx + _AnimFlags], al
    mov eax, dword ptr [esp + 0x28]
    mov word ptr [ecx*8 + _AnimList + 2], dx
    xor ah, ah
    mov word ptr [ecx*8 + _AnimList], di
    and al, 0x80
    {noimm8s} mov edi, 0x100
    cwde
    mov word ptr [ecx*8 + _AnimList + 4], di
    test eax, eax
    je anims_at_028d
    or byte ptr [ebx + _sprite + 12], 2
anims_at_028d:
    mov eax, dword ptr [esp + 8]
anims_at_0291:
    add esp, 0xc
    pop edi
    pop esi
    {noimm8s} ret 0x14
GetAnimSprite_:
    cwde
    mov ax, word ptr [eax*8 + _AnimList + 6]
    ret
FuncAnim_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push eax
    movsx esi, bx
    mov si, word ptr [esi*8 + _RunData]
    test si, si
    jl anims_at_02c5
    movsx eax, si
    {noimm8s} cmp eax, 0x190
    jl anims_at_02db
anims_at_02c5:
    {noimm8s} mov ecx, 0xd4
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6168
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6176
    xor eax, eax
    call __assert_
anims_at_02db:
    movsx eax, si
    mov ecx, dword ptr [esp]
    shl eax, 3
    {noimm8s} and ecx, 0x7f0000
    mov dx, word ptr [eax + _AnimList + 6]
    mov di, word ptr [eax + _AnimList]
    mov dword ptr [esp + 0xc], edx
    {noimm8s} cmp ecx, 0x90000
    jb anims_at_031b
    {disp32} jbe anims_at_055d
    {noimm8s} cmp ecx, 0xa0000
    {disp32} je anims_at_05a1
    {disp32} jmp anims_at_058b
anims_at_031b:
    {noimm8s} cmp ecx, 0x20000
    {disp32} jne anims_at_058b
    mov ax, word ptr [eax + _AnimList + 2]
    mov dword ptr [esp + 4], eax
    movsx eax, dx
    imul edx, eax, 0x2b
    movsx edx, word ptr [edx + _sprite + 12]
    {noimm8s} test edx, 0xffff8000
    jne anims_at_0354
    movsx ebx, word ptr [esp + 4]
    movsx edx, di
    call MoveSequence_
anims_at_0354:
    movsx ebx, word ptr [esp + 0xc]
    imul eax, ebx, 0x2b
    movsx edx, word ptr [eax + _sprite + 35]
    {noimm8s} cmp edx, 0x194
    {disp32} jne anims_at_049b
    mov dx, word ptr [eax + _sprite + 39]
    movsx ecx, dx
    mov dword ptr [esp + 8], edx
    cmp ecx, -1
    {disp32} jle anims_at_049b
    imul ecx, ecx, 0x2b
    mov edx, dword ptr [ecx + _sprite]
    mov dword ptr [eax + _sprite], edx
    mov edx, dword ptr [ecx + _sprite + 4]
    mov dword ptr [eax + _sprite + 4], edx
    mov edx, dword ptr [ecx + _sprite + 8]
    mov dword ptr [eax + _sprite + 8], edx
    mov cx, word ptr [ecx + _sprite + 33]
    cmp cx, word ptr [eax + _sprite + 33]
    je anims_at_03dc
    test cx, cx
    {disp32} jl anims_at_0484
    movsx edx, cx
    {noimm8s} cmp edx, 0x400
    {disp32} jge anims_at_0484
    mov eax, ebx
    call mychangespritesect_
anims_at_03dc:
    cmp word ptr [esp + 4], 0
    {disp32} jne anims_at_049b
    movsx eax, word ptr [esp + 8]
    imul ecx, eax, 0x2b
    {noimm8s} cmp word ptr [ecx + _sprite + 12], 0x8000
    je anims_at_0412
    mov dx, word ptr [ecx + _sprite + 39]
    movsx ebp, dx
    dec edx
    mov word ptr [ecx + _sprite + 39], dx
    cmp ebp, 0xf
    jge anims_at_0437
anims_at_0412:
    movsx eax, word ptr [esp + 8]
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _sprite + 39], 1
    movsx eax, si
    call DestroyAnim_
    movsx eax, word ptr [esp + 0xc]
    call mydeletesprite_
    jmp anims_at_049b
anims_at_0437:
    sub edx, 0xe
    add edx, edx
    movsx ebx, dx
    {noimm8s} mov edx, 0xffffffff
    call DamageEnemy_
    movsx eax, byte ptr [ecx + _sprite + 14]
    cmp eax, 0x64
    jge anims_at_046b
    mov ah, byte ptr [ecx + _sprite + 14]
    xor dl, dl
    inc ah
    mov byte ptr [ecx + _sprite + 15], dl
    mov byte ptr [ecx + _sprite + 14], ah
anims_at_046b:
    movsx eax, word ptr [esp + 8]
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    jne anims_at_049b
anims_at_0484:
    movsx eax, si
anims_at_0487:
    call DestroyAnim_
    movsx eax, word ptr [esp + 0xc]
    call mydeletesprite_
    {disp32} jmp anims_at_05a1
anims_at_049b:
    movsx ecx, si
    mov eax, ecx
    shl eax, 3
    mov si, word ptr [eax + _AnimList + 2]
    inc esi
    movsx edx, di
    mov ebx, esi
    mov word ptr [eax + _AnimList + 2], si
    cmp bx, word ptr [edx*2 + _SeqSize]
    {disp32} jl anims_at_05a1
    mov dl, byte ptr [ecx + _AnimFlags]
    and dl, 0x10
    {noimm8s} and edx, 0xff
    je anims_at_04e4
    xor ebx, ebx
    mov word ptr [eax + _AnimList + 2], bx
    {disp32} jmp anims_at_05a1
anims_at_04e4:
    cmp di, word ptr [_nPreMagicSeq]
    jne anims_at_0521
    xor edx, edx
    mov word ptr [eax + _AnimList + 2], dx
    mov dx, word ptr [_nMagicSeq]
    mov word ptr [eax + _AnimList], dx
    movsx eax, word ptr [eax + _AnimList + 6]
    imul eax, eax, 0x2b
    or byte ptr [ecx + _AnimFlags], 0x10
    or byte ptr [eax + _sprite + 12], 2
    {disp32} jmp anims_at_05a1
anims_at_0521:
    mov bx, word ptr [_nSavePointSeq]
    cmp di, bx
    jne anims_at_0556
    mov si, word ptr [eax + _AnimList]
    mov dh, byte ptr [ecx + _AnimFlags]
    xor edi, ebx
    inc esi
    mov word ptr [eax + _AnimList + 2], di
    or dh, 0x10
    mov word ptr [eax + _AnimList], si
    mov byte ptr [ecx + _AnimFlags], dh
    jmp anims_at_05a1
anims_at_0556:
    mov eax, ecx
    {disp32} jmp anims_at_0487
anims_at_055d:
    {noimm8s} mov ecx, 0x101
    movsx ebx, word ptr [eax + _AnimList + 2]
    mov eax, dword ptr [esp]
    movsx edx, di
    cwde
    call PlotSequence_
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0xffff
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _tsprite + 31], 0xffff
    jmp anims_at_05a1
anims_at_058b:
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 6207
    call DebugOut_
    add esp, 8
anims_at_05a1:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildExplosion_:
    push ebx
    push ecx
    push edx
    push edi
    push ebp
    mov ecx, eax
    movsx edx, ax
    imul edx, edx, 0x2b
    movsx ebx, word ptr [edx + _sprite + 33]
    mov ax, word ptr [ebx*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    je anims_at_05d8
    {noimm8s} mov edx, 0x4b
    jmp anims_at_05fa
anims_at_05d8:
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    mov edx, dword ptr [edx + _sprite + 8]
    cmp edx, dword ptr [ebx + eax*4 + _sector + 16]
    jne anims_at_05f5
    {noimm8s} mov edx, 0x22
    jmp anims_at_05fa
anims_at_05f5:
    {noimm8s} mov edx, 0x24
anims_at_05fa:
    movsx eax, cx
    imul eax, eax, 0x2b
    xor ebx, ebx
    push 4
    mov bl, byte ptr [eax + _sprite + 17]
    push ebx
    movsx ebx, word ptr [eax + _sprite + 33]
    mov edi, dword ptr [eax + _sprite + 8]
    push ebx
    movsx edx, dx
    push edi
    mov ebp, dword ptr [eax + _sprite + 4]
    mov ecx, dword ptr [eax + _sprite]
    push ebp
    {noimm8s} mov eax, 0xffffffff
    xor ebx, ebx
    call BuildAnim_
    pop ebp
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
BuildSplash_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov ecx, eax
    mov esi, edx
    movsx ebx, ax
    imul ebx, ebx, 0x2b
    movsx eax, word ptr [ebx + _sprite + 35]
    {noimm8s} cmp eax, 0xc8
    jne anims_at_0668
    {noimm8s} mov eax, 0x14
    {noimm8s} mov edi, 1
    jmp anims_at_0684
anims_at_0668:
    movzx edi, byte ptr [ebx + _sprite + 17]
    xor edx, edx
    call RandomWord_
    div edi
    xor eax, eax
    mov al, byte ptr [ebx + _sprite + 17]
    xor edi, edi
    add eax, edx
anims_at_0684:
    movsx edx, si
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x40
    mov dword ptr [esp], edx
    test dx, dx
    je anims_at_06a8
    {noimm8s} mov edx, 0x2b
    {noimm8s} mov ebx, 4
    jmp anims_at_06af
anims_at_06a8:
    {noimm8s} mov edx, 0x23
    xor ebx, ebx
anims_at_06af:
    movsx ebx, bx
    cwde
    push ebx
    movsx ebx, si
    push eax
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    mov esi, dword ptr [ebx + eax*4 + _sector + 16]
    movsx eax, cx
    imul eax, eax, 0x2b
    push ebx
    movsx edx, dx
    push esi
    mov ebp, dword ptr [eax + _sprite + 4]
    xor ebx, ebx
    push ebp
    mov ecx, dword ptr [eax + _sprite]
    {noimm8s} mov eax, 0xffffffff
    call BuildAnim_
    movsx ebx, ax
    mov ecx, dword ptr [esp]
    mov bx, word ptr [ebx*8 + _AnimList + 6]
    test cx, cx
    jne anims_at_0718
    movsx eax, di
    mov ax, word ptr [eax*2 + _StaticSound]
    movsx edx, bx
    or ah, 0xa
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
anims_at_0718:
    mov eax, ebx
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
