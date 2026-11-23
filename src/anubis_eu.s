# Reconstructed anubis.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitAnubis_:
    push ebx
    push edx
    {noimm8s} mov edx, 0x50
    {noimm8s} mov ebx, 1
    mov word ptr [_AnubisCount], dx
    mov word ptr [_AnubisSprite], bx
    mov word ptr [_nAnubisDrum], bx
    pop edx
    pop ebx
    ret
BuildAnubis_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov dword ptr [esp], edx
    mov dword ptr [esp + 4], ebx
    mov ebp, ecx
    mov dx, word ptr [_AnubisCount]
    dec edx
    mov word ptr [_AnubisCount], dx
    mov edi, edx
    test dx, dx
    {disp32} jl anubis_at_0264
    movsx ebx, ax
    cmp ebx, -1
    jne anubis_at_006a
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x65
    call insertsprite_
    mov esi, eax
    jmp anubis_at_00af
anubis_at_006a:
    {noimm8s} mov edx, 0x65
    mov eax, ebx
    call changespritestat_
    imul edx, ebx, 0x2b
    mov eax, dword ptr [edx + _sprite]
    mov dword ptr [esp], eax
    mov eax, dword ptr [edx + _sprite + 4]
    mov dword ptr [esp + 4], eax
    mov ax, word ptr [edx + _sprite + 33]
    movsx ebx, ax
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    mov ebp, dword ptr [ebx + eax*4 + _sector + 16]
    mov ax, word ptr [edx + _sprite + 23]
    mov dword ptr [esp + 0x1c], eax
anubis_at_00af:
    test si, si
    jl anubis_at_00be
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl anubis_at_00d4
anubis_at_00be:
    {noimm8s} mov ecx, 0x7f
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 3192
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 3201
    xor eax, eax
    call __assert_
anubis_at_00d4:
    movsx edx, si
    imul edx, edx, 0x2b
    mov eax, dword ptr [esp]
    mov dword ptr [edx + _sprite], eax
    {noimm8s} mov ebx, 0x101
    mov dword ptr [edx + _sprite + 8], ebp
    xor ch, ch
    mov word ptr [edx + _sprite + 12], bx
    mov byte ptr [edx + _sprite + 19], ch
    mov eax, dword ptr [esp + 4]
    mov dword ptr [edx + _sprite + 4], eax
    mov ah, 0xf4
    movsx ebx, word ptr [edx + _sprite + 33]
    mov byte ptr [edx + _sprite + 14], ah
    mov eax, ebx
    mov byte ptr [edx + _sprite + 20], ch
    shl eax, 3
    {noimm8s} mov ecx, 1
    add eax, ebx
    mov word ptr [edx + _sprite + 21], cx
    mov al, byte ptr [ebx + eax*4 + _sector + 28]
    mov bl, 0x3c
    mov byte ptr [edx + _sprite + 15], al
    mov eax, dword ptr [esp + 0x1c]
    mov byte ptr [edx + _sprite + 16], bl
    mov bh, 0x28
    mov word ptr [edx + _sprite + 23], ax
    mov byte ptr [edx + _sprite + 17], bh
    xor eax, eax
    mov byte ptr [edx + _sprite + 18], bh
    mov word ptr [edx + _sprite + 25], ax
    mov word ptr [edx + _sprite + 27], ax
    mov word ptr [edx + _sprite + 29], ax
    call HeadRun_
    xor ebx, ebx
    add eax, ecx
    mov word ptr [edx + _sprite + 39], bx
    {noimm8s} mov ebx, 0xffffffff
    mov ecx, dword ptr [esp + 0x20]
    mov word ptr [edx + _sprite + 37], ax
    {noimm8s} mov eax, 3
    mov word ptr [edx + _sprite + 41], bx
    call GrabTimeSlot_
    test cx, cx
    jne anubis_at_01b9
    movsx eax, di
    shl eax, 4
    mov word ptr [eax + _AnubisList + 4], cx
    jmp anubis_at_01ec
anubis_at_01b9:
    movsx eax, di
    mov dx, word ptr [_nAnubisDrum]
    shl eax, 4
    add edx, 6
    mov word ptr [eax + _AnubisList + 4], dx
    mov ax, word ptr [_nAnubisDrum]
    inc eax
    mov word ptr [_nAnubisDrum], ax
    cwde
    cmp eax, 5
    jl anubis_at_01ec
    xor edx, edx
    mov word ptr [_nAnubisDrum], dx
anubis_at_01ec:
    movsx ebx, di
    mov edx, ebx
    shl edx, 4
    {noimm8s} mov word ptr [edx + _AnubisList], 0x21c
    movsx ecx, si
    imul ecx, ecx, 0x2b
    xor edi, edi
    mov word ptr [edx + _AnubisList + 2], di
    {noimm8s} mov eax, 0xffffffff
    mov word ptr [edx + _AnubisList + 6], si
    {noimm8s} or ebx, 0x90000
    mov word ptr [edx + _AnubisList + 8], ax
    mov ax, word ptr [ecx + _sprite + 37]
    mov word ptr [edx + _AnubisList + 12], di
    dec eax
    mov edx, ebx
    cwde
    call AddRunRec_
    mov edx, ebx
    mov word ptr [ecx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov si, word ptr [_nCreaturesLeft]
    inc esi
    mov eax, ebx
    mov word ptr [_nCreaturesLeft], si
    jmp anubis_at_0269
anubis_at_0264:
    {noimm8s} mov eax, 0xffffffff
anubis_at_0269:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
FuncAnubis_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    push eax
    push edx
    movsx edi, bx
    xor edx, edx
    mov di, word ptr [edi*8 + _RunData]
    mov dword ptr [esp + 0x20], edx
    test di, di
    jl anubis_at_0299
    movsx eax, di
    cmp eax, 0x50
    jl anubis_at_02af
anubis_at_0299:
    {noimm8s} mov ecx, 0x106
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 3192
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 3226
    xor eax, eax
    call __assert_
anubis_at_02af:
    movsx eax, di
    shl eax, 4
    mov dx, word ptr [eax + _AnubisList + 6]
    mov dword ptr [esp + 0x18], edx
    movsx edx, dx
    imul esi, edx, 0x2b
    mov bx, word ptr [eax + _AnubisList + 4]
    mov dword ptr [esp + 0x1c], ebx
    mov ebx, dword ptr [esp + 4]
    {noimm8s} and ebx, 0x7f0000
    {noimm8s} add esi, OFFSET FLAT:_sprite
    {noimm8s} cmp ebx, 0x80000
    jb anubis_at_0312
    {disp32} jbe anubis_at_090c
    {noimm8s} cmp ebx, 0x90000
    {disp32} jb anubis_at_0af3
    {disp32} jbe anubis_at_0abf
    {noimm8s} cmp ebx, 0xa0000
    {disp32} je anubis_at_08f4
    {disp32} jmp anubis_at_0af3
anubis_at_0312:
    {noimm8s} cmp ebx, 0x20000
    {disp32} jne anubis_at_0af3
    movsx eax, word ptr [esp + 0x1c]
    cmp eax, 0xb
    jge anubis_at_032f
    mov eax, edx
    call Gravity_
anubis_at_032f:
    movsx ecx, di
    shl ecx, 4
    movsx edx, word ptr [ecx + _AnubisList + 4]
    mov ax, word ptr [_SeqOffsets + 34]
    mov bx, word ptr [edx*4 + _ActionSeq]
    add eax, ebx
    mov dword ptr [esp + 0x10], eax
    movsx ebp, ax
    movsx ebx, word ptr [ecx + _AnubisList + 2]
    movsx eax, word ptr [esp + 0x18]
    mov edx, ebp
    call MoveSequence_
    mov eax, ebp
    movsx edx, word ptr [ecx + _AnubisList + 2]
    call GetSeqPicnum2_
    mov word ptr [esi + 0x15], ax
    mov ax, word ptr [ecx + _AnubisList + 2]
    inc eax
    mov dx, word ptr [ebp*2 + _SeqSize]
    mov word ptr [ecx + _AnubisList + 2], ax
    cmp ax, dx
    jl anubis_at_03a5
    xor ebx, ebx
    mov word ptr [ecx + _AnubisList + 2], bx
    {noimm8s} mov dword ptr [esp + 0x20], 1
anubis_at_03a5:
    movsx eax, di
    movsx edx, word ptr [esp + 0x10]
    shl eax, 4
    movsx edx, word ptr [edx*2 + _SeqBase]
    movsx ebx, word ptr [eax + _AnubisList + 2]
    mov ax, word ptr [eax + _AnubisList + 8]
    add edx, ebx
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esp + 0x1c]
    mov bx, word ptr [edx*2 + _FrameFlag]
    test ax, ax
    jle anubis_at_03f1
    cwde
    cmp eax, 0xb
    jge anubis_at_03f1
    movsx eax, word ptr [esp + 0x18]
    call MoveCreatureWithCaution_
    mov dword ptr [esp + 8], eax
anubis_at_03f1:
    xor bh, bh
    mov edx, dword ptr [esp + 0x1c]
    and bl, 0x80
    cmp dx, 3
    jb anubis_at_0433
    {disp32} jbe anubis_at_07b3
    cmp dx, 6
    {disp32} jb anubis_at_0879
    cmp dx, 0xa
    {disp32} jbe anubis_at_08ac
    cmp dx, 0xc
    {disp32} jbe anubis_at_0847
    cmp dx, 0xe
    {disp32} jbe anubis_at_08e9
    {disp32} jmp anubis_at_0b0a
anubis_at_0433:
    mov ecx, dword ptr [esp + 0x1c]
    mov edx, edi
    mov eax, dword ptr [_totalmoves]
    xor dh, dh
    and eax, 0x1f
    and dl, 0x1f
    cmp cx, 1
    jb anubis_at_0457
    {disp32} jbe anubis_at_04ff
    {disp32} jmp anubis_at_06e2
anubis_at_0457:
    test cx, cx
    {disp32} jne anubis_at_0b0a
    movsx edx, dx
    cmp edx, eax
    {disp32} jne anubis_at_0b0a
    cmp word ptr [esp + 0x14], 0
    jge anubis_at_0486
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x64
    call FindPlayer_
    mov dword ptr [esp + 0x14], eax
anubis_at_0486:
    cmp word ptr [esp + 0x14], 0
    {disp32} jl anubis_at_0b0a
    xor eax, eax
    movsx edx, word ptr [esp + 0x18]
    mov ax, word ptr [_StaticSound + 16]
    call D3PlayFX_
    movsx edx, di
    {noimm8s} mov ebx, 1
    shl edx, 4
    xor ecx, ecx
    mov word ptr [edx + _AnubisList + 4], bx
    mov eax, dword ptr [esp + 0x14]
    mov word ptr [edx + _AnubisList + 2], cx
    mov word ptr [edx + _AnubisList + 8], ax
    movsx eax, word ptr [esi + 0x17]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    mov word ptr [esi + 0x19], ax
    movsx eax, word ptr [esi + 0x17]
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    mov word ptr [esi + 0x1b], ax
    {disp32} jmp anubis_at_0b0a
anubis_at_04ff:
    movsx edx, dx
    cmp eax, edx
    jne anubis_at_054c
    movsx edx, word ptr [esp + 0x14]
    movsx eax, word ptr [esp + 0x18]
    call PlotCourseToSprite_
    mov ax, word ptr [esi + 0x17]
    and al, 0xf8
    movsx edx, ax
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    and ah, 7
    sar edx, 2
    cwde
    mov word ptr [esi + 0x19], dx
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    mov word ptr [esi + 0x1b], ax
anubis_at_054c:
    mov eax, dword ptr [esp + 8]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb anubis_at_0616
    jbe anubis_at_05d3
    {noimm8s} cmp eax, 0xc000
    {disp32} jne anubis_at_0616
    mov edx, dword ptr [esp + 8]
    movsx eax, word ptr [esp + 0x14]
    {noimm8s} and edx, 0x3fff
    cmp edx, eax
    jne anubis_at_05d3
    imul eax, eax, 0x2b
    mov ebx, dword ptr [esi + 4]
    mov ecx, dword ptr [esi]
    mov edx, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite]
    sub edx, ebx
    sub eax, ecx
    call getangle_
    movsx ebx, word ptr [esi + 0x17]
    mov edx, eax
    mov eax, ebx
    call AngleDiff_
    cmp eax, 0x40
    {disp32} jge anubis_at_0744
    movsx eax, di
    {noimm8s} mov edx, 2
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _AnubisList + 4], dx
    mov word ptr [eax + _AnubisList + 2], bx
    {disp32} jmp anubis_at_0744
anubis_at_05d3:
    mov ax, word ptr [esi + 0x17]
    inc ah
    and ah, 7
    mov word ptr [esi + 0x17], ax
    cwde
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    mov word ptr [esi + 0x19], ax
    mov ax, word ptr [esi + 0x17]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    mov word ptr [esi + 0x1b], ax
    {disp32} jmp anubis_at_0744
anubis_at_0616:
    movsx eax, di
    shl eax, 4
    mov cx, word ptr [eax + _AnubisList + 12]
    mov dword ptr [esp + 0xc], eax
    test cx, cx
    {disp32} jne anubis_at_06d6
    {noimm8s} mov word ptr [eax + _AnubisList + 12], 0x3c
    movsx eax, word ptr [esp + 0x14]
    imul ebp, eax, 0x2b
    movsx edx, word ptr [ebp + _sprite + 33]
    push edx
    call GetSpriteHeight_
    mov edx, dword ptr [ebp + _sprite + 8]
    sub edx, eax
    push edx
    mov eax, dword ptr [ebp + _sprite + 4]
    push eax
    mov edx, dword ptr [ebp + _sprite]
    movsx eax, word ptr [esp + 0x24]
    push edx
    movsx ecx, word ptr [esi + 0x21]
    call GetSpriteHeight_
    mov ebx, dword ptr [esi + 8]
    mov edx, dword ptr [esi + 4]
    sub ebx, eax
    mov eax, dword ptr [esi]
    call cansee_
    test ax, ax
    {disp32} je anubis_at_0744
    mov eax, dword ptr [esp + 0xc]
    {noimm8s} mov word ptr [eax + _AnubisList + 4], 3
    {noimm8s} mov word ptr [esi + 0x1b], 0
    mov ax, word ptr [esi + 0x1b]
    mov word ptr [esi + 0x19], ax
    mov ebx, dword ptr [esi + 4]
    mov ecx, dword ptr [esi]
    mov edx, dword ptr [ebp + _sprite + 4]
    mov eax, dword ptr [ebp + _sprite]
    sub edx, ebx
    sub eax, ecx
    call GetMyAngle_
    mov word ptr [esi + 0x17], ax
    mov eax, dword ptr [esp + 0xc]
    xor edx, edx
    mov word ptr [eax + _AnubisList + 2], dx
    {disp32} jmp anubis_at_0744
anubis_at_06d6:
    mov edx, ecx
    dec edx
    mov word ptr [eax + _AnubisList + 12], dx
    jmp anubis_at_0744
anubis_at_06e2:
    movsx ecx, word ptr [esp + 0x14]
    cmp ecx, -1
    je anubis_at_0729
    movsx ebp, word ptr [esp + 0x18]
    mov edx, ecx
    mov eax, ebp
    call PlotCourseToSprite_
    {noimm8s} cmp eax, 0x300
    jge anubis_at_0718
    movsx eax, bx
    test eax, eax
    je anubis_at_0744
    {noimm8s} mov ebx, 7
    mov edx, ebp
    mov eax, ecx
    call DamageEnemy_
    jmp anubis_at_0744
anubis_at_0718:
    movsx eax, di
    shl eax, 4
    {noimm8s} mov word ptr [eax + _AnubisList + 4], 1
    jmp anubis_at_0744
anubis_at_0729:
    movsx eax, di
    xor dl, dl
    shl eax, 4
    {noimm8s} mov ebx, 0x32
    mov word ptr [eax + _AnubisList + 4], dx
    mov word ptr [eax + _AnubisList + 12], bx
anubis_at_0744:
    cmp word ptr [esp + 0x1c], 0
    {disp32} je anubis_at_0b0a
    movsx eax, word ptr [esp + 0x14]
    cmp eax, -1
    {disp32} je anubis_at_0b0a
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} jne anubis_at_0b0a
    movsx edx, di
    xor ecx, ecx
    shl edx, 4
    xor edi, edi
    mov word ptr [edx + _AnubisList + 4], cx
    {noimm8s} mov eax, 0x64
    mov word ptr [edx + _AnubisList + 2], di
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [edx + _AnubisList + 12], ax
    mov word ptr [edx + _AnubisList + 8], bx
    mov word ptr [esi + 0x1b], di
    mov word ptr [esi + 0x19], di
    {disp32} jmp anubis_at_0b0a
anubis_at_07b3:
    cmp word ptr [esp + 0x20], 0
    je anubis_at_0810
    movsx eax, di
    shl eax, 4
    {noimm8s} mov word ptr [eax + _AnubisList + 4], 1
    movsx edx, word ptr [esi + 0x17]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 2
    mov word ptr [esi + 0x19], dx
    mov dx, word ptr [esi + 0x17]
    and dh, 7
    movsx edx, dx
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 2
    mov word ptr [esi + 0x1b], dx
    xor edx, edx
anubis_at_0804:
    mov word ptr [eax + _AnubisList + 2], dx
    {disp32} jmp anubis_at_0b0a
anubis_at_0810:
    movsx eax, bx
    test eax, eax
    {disp32} je anubis_at_0b0a
    movsx eax, word ptr [esp + 0x14]
    push 1
    {noimm8s} add eax, 0x2710
    push eax
    movsx eax, word ptr [esi + 0x17]
    {noimm8s} mov edx, 8
    push eax
    xor ecx, ecx
    xor ebx, ebx
    push -1
    movsx eax, word ptr [esp + 0x28]
    call BuildBullet_
    {disp32} jmp anubis_at_0b0a
anubis_at_0847:
    cmp word ptr [esp + 0x20], 0
    {disp32} je anubis_at_0b0a
    movsx eax, di
    shl eax, 4
    add edx, 2
    mov word ptr [eax + _AnubisList + 4], dx
    xor edx, edx
    mov word ptr [eax + _AnubisList + 2], dx
    mov word ptr [esi + 0x1b], dx
    mov word ptr [esi + 0x19], dx
    {disp32} jmp anubis_at_0b0a
anubis_at_0879:
    {noimm8s} mov word ptr [esi + 0x1b], 0
    mov ax, word ptr [esi + 0x1b]
    mov word ptr [esi + 0x19], ax
    cmp word ptr [esp + 0x20], 0
    {disp32} je anubis_at_0b0a
    movsx eax, di
    {noimm8s} mov edi, 1
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _AnubisList + 4], di
    {disp32} jmp anubis_at_0804
anubis_at_08ac:
    cmp word ptr [esp + 0x20], 0
    {disp32} je anubis_at_0b0a
    {noimm8s} mov eax, 3
    {noimm8s} mov ebx, 5
    xor edx, edx
    call RandomSize_
    div ebx
    movsx eax, di
    add edx, 6
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _AnubisList + 4], dx
    mov word ptr [eax + _AnubisList + 2], cx
    {disp32} jmp anubis_at_0b0a
anubis_at_08e9:
    {noimm8s} and word ptr [esi + 0xc], 0xfefe
    {disp32} jmp anubis_at_0b0a
anubis_at_08f4:
    movsx eax, word ptr [esp + 0x1c]
    cmp eax, 0xb
    {disp32} jge anubis_at_0b0a
    mov eax, edx
    call CheckRadialDamage_
    mov dword ptr [esp], eax
anubis_at_090c:
    cmp dword ptr [esp], 0
    {disp32} je anubis_at_0b0a
    movsx edx, di
    shl edx, 4
    cmp word ptr [edx + _AnubisList], 0
    {disp32} jle anubis_at_0b0a
    mov eax, dword ptr [esp]
    mov cx, word ptr [edx + _AnubisList]
    sub ecx, eax
    mov word ptr [edx + _AnubisList], cx
    test cx, cx
    {disp32} jg anubis_at_09ce
    {noimm8s} mov word ptr [esi + 0x1d], 0
    mov ax, word ptr [esi + 0x1d]
    mov word ptr [esi + 0x1b], ax
    mov word ptr [esi + 0x19], ax
    movsx eax, word ptr [esi + 0x21]
    mov ecx, eax
    shl ecx, 3
    add ecx, eax
    mov eax, dword ptr [eax + ecx*4 + _sector + 16]
    xor ecx, ecx
    mov dword ptr [esi + 8], eax
    mov word ptr [edx + _AnubisList], cx
    {noimm8s} and word ptr [esi + 0xc], 0xfefe
    mov cx, word ptr [_nCreaturesLeft]
    dec ecx
    movsx eax, word ptr [esp + 0x1c]
    mov word ptr [_nCreaturesLeft], cx
    cmp eax, 0xb
    {disp32} jge anubis_at_0b0a
    movsx eax, word ptr [esp + 0x18]
    call DropMagic_
    {noimm8s} cmp ebx, 0xa0000
    sete al
    xor ah, ah
    {noimm8s} add eax, 0xb
    mov word ptr [edx + _AnubisList + 4], ax
    movsx eax, di
    shl eax, 4
    xor esi, esi
    mov word ptr [eax + _AnubisList + 2], si
    {disp32} jmp anubis_at_0b0a
anubis_at_09ce:
    mov edx, dword ptr [esp + 4]
    movsx eax, dx
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 35]
    test dx, dx
    {disp32} jl anubis_at_0b0a
    cwde
    cmp eax, 0x64
    je anubis_at_09f5
    {noimm8s} cmp eax, 0xc7
    jge anubis_at_0a10
anubis_at_09f5:
    {noimm8s} mov eax, 5
    call RandomSize_
    test eax, eax
    jne anubis_at_0a10
    movsx eax, di
    shl eax, 4
    mov word ptr [eax + _AnubisList + 8], dx
anubis_at_0a10:
    {noimm8s} mov eax, 1
    call RandomSize_
    test eax, eax
    {disp32} je anubis_at_0aad
    movsx eax, word ptr [esp + 0x1c]
    cmp eax, 6
    jl anubis_at_0a90
    cmp eax, 0xa
    jg anubis_at_0a90
    {noimm8s} mov edx, 0x62
    movsx eax, word ptr [esi + 0x21]
    call insertsprite_
    cwde
    imul ecx, eax, 0x2b
    mov edx, dword ptr [esi]
    mov dword ptr [ecx + _sprite], edx
    mov edx, dword ptr [esi + 4]
    movsx ebx, word ptr [ecx + _sprite + 33]
    mov dword ptr [ecx + _sprite + 4], edx
    mov edx, ebx
    shl edx, 3
    add edx, ebx
    mov edx, dword ptr [ebx + edx*4 + _sector + 16]
    mov dword ptr [ecx + _sprite + 8], edx
    mov dl, 0x28
    mov byte ptr [ecx + _sprite + 18], dl
    xor ebx, ebx
    mov byte ptr [ecx + _sprite + 17], dl
    {noimm8s} mov edx, 2
    call BuildObject_
    mov byte ptr [ecx + _sprite + 14], 0xc0
anubis_at_0a90:
    movsx eax, di
    {noimm8s} mov edx, 4
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _AnubisList + 4], dx
    mov word ptr [eax + _AnubisList + 2], bx
    jmp anubis_at_0b0a
anubis_at_0aad:
    movsx edx, word ptr [esp + 0x18]
    mov ax, word ptr [_StaticSound + 78]
    call D3PlayFX_
    jmp anubis_at_0b0a
anubis_at_0abf:
    movsx edx, word ptr [esp + 0x1c]
    mov si, word ptr [_SeqOffsets + 34]
    movsx ebx, word ptr [eax + _AnubisList + 2]
    mov eax, dword ptr [esp + 4]
    mov cx, word ptr [edx*4 + _ActionSeq]
    cwde
    add esi, ecx
    movsx ecx, word ptr [edx*4 + _ActionSeq + 2]
    movsx edx, si
    call PlotSequence_
    jmp anubis_at_0b0a
anubis_at_0af3:
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 3256
    call DebugOut_
    add esp, 8
anubis_at_0b0a:
    add esp, 0x24
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
