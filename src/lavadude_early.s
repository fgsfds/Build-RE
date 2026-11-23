# Reconstructed lavadude.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitLava_:
    push ebx
    push edx
    xor edx, edx
    {noimm8s} mov ebx, 1
    mov word ptr [_LavaCount], dx
    mov word ptr [_LavaSprite], bx
    pop edx
    pop ebx
    ret
BuildLavaLimb_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, eax
    mov edi, edx
    mov ebp, ebx
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 0x76
    movsx eax, word ptr [eax + _sprite + 33]
    call insertsprite_
    mov dword ptr [esp], eax
    test ax, ax
    jl lavadude_at_004c
    cwde
    {noimm8s} cmp eax, 0x1000
    jl lavadude_at_0062
lavadude_at_004c:
    {noimm8s} mov ecx, 0x67
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6648
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6659
    xor eax, eax
    call __assert_
lavadude_at_0062:
    movsx ecx, si
    imul ecx, ecx, 0x2b
    movsx esi, word ptr [esp]
    imul ebx, esi, 0x2b
    mov eax, dword ptr [ecx + _sprite]
    mov dword ptr [ebx + _sprite], eax
    mov eax, dword ptr [ecx + _sprite + 4]
    xor edx, edx
    mov dword ptr [ebx + _sprite + 4], eax
    call RandomLong_
    div ebp
    mov eax, dword ptr [ecx + _sprite + 8]
    sub eax, edx
    xor edx, edx
    mov dword ptr [ebx + _sprite + 8], eax
    mov ah, 0x81
    mov word ptr [ebx + _sprite + 12], dx
    mov dl, 1
    mov byte ptr [ebx + _sprite + 14], ah
    {noimm8s} mov eax, 5
    mov byte ptr [ebx + _sprite + 15], dl
    call RandomSize_
    sub eax, 0x10
    shl eax, 8
    mov word ptr [ebx + _sprite + 25], ax
    {noimm8s} mov eax, 5
    call RandomSize_
    sub eax, 0x10
    shl eax, 8
    and edi, 3
    mov word ptr [ebx + _sprite + 27], ax
    {noimm8s} mov eax, 5
    {noimm8s} mov edx, 0xa00
    call RandomSize_
    shl eax, 8
    xor ch, ch
    sub edx, eax
    mov byte ptr [ebx + _sprite + 19], ch
    mov eax, edx
    mov word ptr [ebx + _sprite + 29], dx
    mov dh, 0x5a
    {noimm8s} mov ecx, 3
    mov byte ptr [ebx + _sprite + 17], dh
    xor al, dl
    mov byte ptr [ebx + _sprite + 18], dh
    movsx edx, di
    mov byte ptr [ebx + _sprite + 20], al
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov word ptr [ebx + _sprite + 21], dx
    call HeadRun_
    xor ecx, ecx
    inc eax
    mov word ptr [ebx + _sprite + 39], cx
    mov word ptr [ebx + _sprite + 37], ax
    xor ah, ah
    {noimm8s} mov edi, 0xffffffff
    mov byte ptr [ebx + _sprite + 16], ah
    {noimm8s} mov eax, 3
    mov ecx, esi
    call GrabTimeSlot_
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or ecx, 0x160000
    dec eax
    mov edx, ecx
    cwde
    mov word ptr [ebx + _sprite + 41], di
    call AddRunRec_
    mov edx, ecx
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ebx + _sprite + 39], ax
    mov eax, esi
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
FuncLavaLimb_:
    push ecx
    push esi
    push edi
    mov esi, eax
    movsx edi, bx
    mov di, word ptr [edi*8 + _RunData]
    test di, di
    jl lavadude_at_01ca
    movsx eax, di
    {noimm8s} cmp eax, 0x1000
    jl lavadude_at_01e0
lavadude_at_01ca:
    {noimm8s} mov ecx, 0x9d
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6648
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6659
    xor eax, eax
    call __assert_
lavadude_at_01e0:
    mov edx, esi
    {noimm8s} and edx, 0x7f0000
    {noimm8s} cmp edx, 0x20000
    {disp32} jb lavadude_at_02cf
    jbe lavadude_at_0206
    {noimm8s} cmp edx, 0x90000
    {disp32} je lavadude_at_02a4
    pop edi
    pop esi
    pop ecx
    ret
lavadude_at_0206:
    movsx eax, di
    imul esi, eax, 0x2b
    mov dl, byte ptr [esi + _sprite + 14]
    push 1
    add dl, 3
    {noimm8s} push 0xfffff600
    mov byte ptr [esi + _sprite + 14], dl
    {noimm8s} push 0xa00
    movsx ecx, word ptr [esi + _sprite + 29]
    movsx ebx, word ptr [esi + _sprite + 27]
    movsx edx, word ptr [esi + _sprite + 25]
    shl ebx, 0xc
    shl edx, 0xc
    call movesprite_
    test eax, eax
    jne lavadude_at_0257
    movsx eax, byte ptr [esi + _sprite + 14]
    cmp eax, 0x64
    jle lavadude_at_02cf
lavadude_at_0257:
    movsx esi, di
    imul edx, esi, 0x2b
    xor ecx, ecx
    mov word ptr [edx + _sprite + 29], cx
    mov word ptr [edx + _sprite + 27], cx
    movsx eax, word ptr [edx + _sprite + 31]
    mov word ptr [edx + _sprite + 25], cx
    call DoSubRunRec_
    movsx eax, word ptr [edx + _sprite + 37]
    dec eax
    call FreeRun_
    movsx eax, word ptr [edx + _sprite + 39]
    call SubRunRec_
    mov eax, esi
    call mydeletesprite_
    pop edi
    pop esi
    pop ecx
    ret
lavadude_at_02a4:
    movsx eax, di
    imul eax, eax, 0x2b
    mov dx, word ptr [_SeqOffsets + 84]
    add edx, 0x1e
    mov bx, word ptr [eax + _sprite + 21]
    {noimm8s} mov ecx, 1
    add edx, ebx
    movsx eax, si
    movsx edx, dx
    xor ebx, ebx
    call PlotSequence_
lavadude_at_02cf:
    pop edi
    pop esi
    pop ecx
    ret
BuildLava_:
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, eax
    mov edi, edx
    mov ebp, ebx
    mov ax, word ptr [_LavaCount]
    mov dword ptr [esp], eax
    movsx edx, ax
    inc eax
    mov word ptr [_LavaCount], ax
    cmp edx, 0x14
    {disp32} jge lavadude_at_04c2
    movsx eax, si
    cmp eax, -1
    je lavadude_at_0334
    imul ebx, eax, 0x2b
    mov dx, word ptr [ebx + _sprite + 33]
    mov dword ptr [esp + 0x14], edx
    mov dx, word ptr [ebx + _sprite + 23]
    mov edi, dword ptr [ebx + _sprite]
    mov dword ptr [esp + 0x18], edx
    {noimm8s} mov edx, 0x76
    mov ebp, dword ptr [ebx + _sprite + 4]
    call changespritestat_
    jmp lavadude_at_0345
lavadude_at_0334:
    movsx eax, word ptr [esp + 0x14]
    {noimm8s} mov edx, 0x76
    call insertsprite_
    mov esi, eax
lavadude_at_0345:
    test si, si
    jl lavadude_at_0354
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl lavadude_at_036a
lavadude_at_0354:
    {noimm8s} mov ecx, 0xc7
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6648
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6659
    xor eax, eax
    call __assert_
lavadude_at_036a:
    movsx ecx, si
    imul ecx, ecx, 0x2b
    movsx eax, word ptr [esp + 0x14]
    mov ebx, eax
    shl ebx, 3
    add ebx, eax
    mov eax, dword ptr [eax + ebx*4 + _sector + 16]
    mov dword ptr [ecx + _sprite], edi
    {noimm8s} mov edx, 0xffff8000
    mov dword ptr [ecx + _sprite + 8], eax
    mov bl, 0xc8
    mov word ptr [ecx + _sprite + 12], dx
    mov byte ptr [ecx + _sprite + 17], bl
    mov byte ptr [ecx + _sprite + 18], bl
    mov ah, 0xf4
    xor dl, dl
    mov byte ptr [ecx + _sprite + 14], ah
    mov byte ptr [ecx + _sprite + 15], dl
    mov byte ptr [ecx + _sprite + 16], 0x7f
    xor ebx, ebx
    mov byte ptr [ecx + _sprite + 19], dl
    {noimm8s} mov eax, 0x2a
    mov byte ptr [ecx + _sprite + 20], dl
    movsx edx, word ptr [_ActionSeq + 12]
    mov dword ptr [ecx + _sprite + 4], ebp
    call GetSeqPicnum_
    xor ebx, ebx
    mov word ptr [ecx + _sprite + 21], ax
    mov word ptr [ecx + _sprite + 25], bx
    mov word ptr [ecx + _sprite + 27], bx
    mov eax, dword ptr [esp + 0x18]
    mov word ptr [ecx + _sprite + 29], bx
    mov word ptr [ecx + _sprite + 23], ax
    call HeadRun_
    inc eax
    mov word ptr [ecx + _sprite + 39], bx
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [ecx + _sprite + 37], ax
    {noimm8s} mov eax, 3
    mov word ptr [ecx + _sprite + 41], bx
    call GrabTimeSlot_
    movsx eax, word ptr [esp]
    mov ebx, eax
    xor edi, edi
    shl ebx, 4
    {noimm8s} mov edx, 0xfa0
    mov word ptr [ebx + _LavaList + 4], di
    mov word ptr [ebx + _LavaList + 8], dx
    mov word ptr [ebx + _LavaList], si
    mov esi, eax
    {noimm8s} mov edx, 0xffffffff
    {noimm8s} or esi, 0x150000
    mov ax, word ptr [ecx + _sprite + 37]
    mov word ptr [ebx + _LavaList + 6], dx
    dec eax
    mov edx, dword ptr [esp + 0x1c]
    cwde
    mov word ptr [ebx + _LavaList + 12], dx
    mov edx, esi
    mov word ptr [ebx + _LavaList + 10], di
    call AddRunRec_
    mov edx, esi
    mov word ptr [ecx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ebx + _LavaList + 2], ax
    mov bx, word ptr [_nCreaturesLeft]
    inc ebx
    mov eax, esi
    mov word ptr [_nCreaturesLeft], bx
    jmp lavadude_at_04c7
lavadude_at_04c2:
    {noimm8s} mov eax, 0xffffffff
lavadude_at_04c7:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
lavadude_dispatch_04d0:
    .long lavadude_at_06a8
lavadude_dispatch_04d4:
    .long lavadude_at_0b5e
lavadude_dispatch_04d8:
    .long lavadude_at_08f1
lavadude_dispatch_04dc:
    .long lavadude_at_093a
lavadude_dispatch_04e0:
    .long lavadude_at_0ada
lavadude_dispatch_04e4:
    .long lavadude_at_09f2
lavadude_dispatch_04e8:
    .long lavadude_at_0b5e
lavadude_dispatch_04ec:
    .long lavadude_at_0b08
lavadude_dispatch_04f0:
    .long lavadude_at_0b2f
FuncLava_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x28
    push eax
    push edx
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    mov dword ptr [esp + 0x28], eax
    test ax, ax
    jl lavadude_at_0517
    cwde
    cmp eax, 0x14
    jl lavadude_at_052d
lavadude_at_0517:
    {noimm8s} mov ecx, 0x115
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6648
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6684
    xor eax, eax
    call __assert_
lavadude_at_052d:
    movsx ecx, word ptr [esp + 0x28]
    shl ecx, 4
    mov di, word ptr [ecx + _LavaList + 4]
    movsx ebp, di
    shl ebp, 2
    mov ax, word ptr [_SeqOffsets + 84]
    mov bx, word ptr [ebp + _ActionSeq]
    add ebx, eax
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    mov si, word ptr [ecx + _LavaList]
    {noimm8s} cmp eax, 0x80000
    jb lavadude_at_0593
    mov edx, dword ptr [esp + 4]
    {disp32} jbe lavadude_at_0b70
    {noimm8s} cmp eax, 0x90000
    {disp32} jb lavadude_at_0c85
    {disp32} jbe lavadude_at_0c4f
    {noimm8s} cmp eax, 0xa0000
    {disp32} je lavadude_at_0c9c
    {disp32} jmp lavadude_at_0c85
lavadude_at_0593:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne lavadude_at_0c85
    movsx ebp, bx
    movsx edx, word ptr [ecx + _LavaList + 10]
    mov eax, ebp
    call GetSeqPicnum2_
    mov ebx, eax
    movsx eax, si
    imul edx, eax, 0x2b
    mov word ptr [edx + _sprite + 21], bx
    movsx edx, word ptr [ecx + _LavaList + 10]
    mov dword ptr [esp + 8], edx
    {disp8} lea edx, [ebp + ebp]
    mov dword ptr [esp + 0x18], edx
    movsx edx, word ptr [edx + _SeqBase]
    mov ebx, dword ptr [esp + 8]
    add edx, ebx
    mov dx, word ptr [edx*2 + _FrameFlag]
    mov dword ptr [esp + 0x1c], edx
    test di, di
    je lavadude_at_062f
    mov edx, ebp
    call MoveSequence_
    mov ax, word ptr [ecx + _LavaList + 10]
    mov edx, dword ptr [esp + 0x18]
    inc eax
    mov bx, word ptr [edx + _SeqSize]
    mov word ptr [ecx + _LavaList + 10], ax
    cmp ax, bx
    jl lavadude_at_0629
    {noimm8s} mov edx, 1
    xor eax, eax
    mov dword ptr [esp + 0x20], edx
    mov word ptr [ecx + _LavaList + 10], ax
    jmp lavadude_at_062f
lavadude_at_0629:
    xor ecx, ecx
    mov dword ptr [esp + 0x20], ecx
lavadude_at_062f:
    movsx eax, word ptr [esp + 0x28]
    shl eax, 4
    mov ax, word ptr [eax + _LavaList + 6]
    mov dword ptr [esp + 0x24], eax
    test ax, ax
    jl lavadude_at_0691
    movsx eax, di
    cmp eax, 4
    jge lavadude_at_0691
    movsx eax, word ptr [esp + 0x24]
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    je lavadude_at_0679
    movsx eax, word ptr [eax + _sprite + 33]
    {noimm8s} cmp eax, 0x400
    jl lavadude_at_0691
lavadude_at_0679:
    movsx eax, word ptr [esp + 0x28]
    {noimm8s} mov ecx, 0xffffffff
    shl eax, 4
    mov dword ptr [esp + 0x24], ecx
    mov word ptr [eax + _LavaList + 6], cx
lavadude_at_0691:
    cmp di, 8
    {disp32} ja lavadude_at_0b5e
    xor eax, eax
    mov ax, di
    jmp dword ptr cs:[eax*4 + lavadude_dispatch_04d0]
lavadude_at_06a8:
    mov eax, dword ptr [esp + 0x28]
    xor ah, ah
    and al, 0x1f
    movsx edx, ax
    mov eax, dword ptr [_totalmoves]
    and eax, 0x1f
    cmp edx, eax
    {disp32} jne lavadude_at_0757
    cmp word ptr [esp + 0x24], 0
    jge lavadude_at_06dc
    {noimm8s} mov edx, 0x12c00
    movsx eax, si
    call FindPlayer_
    mov dword ptr [esp + 0x24], eax
lavadude_at_06dc:
    movsx ecx, si
    movsx edx, word ptr [esp + 0x24]
    mov eax, ecx
    call PlotCourseToSprite_
    imul eax, ecx, 0x2b
    movsx edx, word ptr [eax + _sprite + 23]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    mov dx, word ptr [edx*2 + _sintable]
    mov word ptr [eax + _sprite + 25], dx
    mov dx, word ptr [eax + _sprite + 23]
    and dh, 7
    movsx edx, dx
    mov dx, word ptr [edx*2 + _sintable]
    mov ecx, dword ptr [esp + 0x24]
    mov word ptr [eax + _sprite + 27], dx
    test cx, cx
    jl lavadude_at_0757
    {noimm8s} mov eax, 1
    call RandomSize_
    test eax, eax
    jne lavadude_at_0757
    movsx eax, word ptr [esp + 0x28]
    shl eax, 4
    mov word ptr [eax + _LavaList + 6], cx
    {disp32} jmp lavadude_at_0863
lavadude_at_0757:
    movsx ebp, si
    imul edi, ebp, 0x2b
    push 0
    push 0
    xor ecx, ecx
    push 0
    mov eax, dword ptr [edi + _sprite]
    movsx ebx, word ptr [edi + _sprite + 27]
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [edi + _sprite + 4]
    movsx edx, word ptr [edi + _sprite + 25]
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [edi + _sprite + 8]
    shl ebx, 8
    mov dword ptr [esp + 0x18], eax
    mov ax, word ptr [edi + _sprite + 33]
    shl edx, 8
    mov dword ptr [esp + 0x38], eax
    mov eax, ebp
    call movesprite_
    mov ebx, dword ptr [esp + 0x2c]
    cmp bx, word ptr [edi + _sprite + 33]
    je lavadude_at_07e3
    movsx edx, bx
    mov eax, ebp
    call changespritesect_
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [edi + _sprite], eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [edi + _sprite + 4], eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [edi + _sprite + 8], eax
    {disp32} jmp lavadude_at_0897
lavadude_at_07e3:
    test eax, eax
    {disp32} je lavadude_at_0b5e
    mov edx, eax
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0x8000
    {disp32} jb lavadude_at_0b5e
    {disp32} jbe lavadude_at_0897
    {noimm8s} cmp edx, 0xc000
    {disp32} jne lavadude_at_0b5e
    mov edx, eax
    movsx eax, word ptr [esp + 0x24]
    {noimm8s} and edx, 0x3fff
    cmp edx, eax
    {disp32} jne lavadude_at_0b5e
    imul eax, eax, 0x2b
    mov ecx, dword ptr [edi + _sprite + 4]
    mov ebp, dword ptr [edi + _sprite]
    mov edx, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite]
    sub edx, ecx
    sub eax, ebp
    call getangle_
    movsx ebx, word ptr [edi + _sprite + 23]
    mov edx, eax
    mov eax, ebx
    call AngleDiff_
    cmp eax, 0x40
    {disp32} jge lavadude_at_0b5e
lavadude_at_0863:
    movsx edx, si
    imul edx, edx, 0x2b
    movsx eax, word ptr [esp + 0x28]
    {noimm8s} mov ecx, 2
    shl eax, 4
    {noimm8s} mov edi, 0x101
    mov word ptr [eax + _LavaList + 4], cx
    mov word ptr [edx + _sprite + 12], di
    xor edx, edx
lavadude_at_088b:
    mov word ptr [eax + _LavaList + 10], dx
    {disp32} jmp lavadude_at_0b5e
lavadude_at_0897:
    movsx edx, si
    imul edx, edx, 0x2b
    mov cx, word ptr [edx + _sprite + 23]
    call RandomWord_
    and ah, 3
    add ah, 4
    add ecx, eax
    and ch, 7
    movsx eax, cx
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    mov word ptr [edx + _sprite + 23], cx
    mov ax, word ptr [eax*2 + _sintable]
    and ch, 7
    mov word ptr [edx + _sprite + 25], ax
    movsx eax, cx
    mov ax, word ptr [eax*2 + _sintable]
    mov word ptr [edx + _sprite + 27], ax
    {disp32} jmp lavadude_at_0b5e
lavadude_at_08f1:
    cmp word ptr [esp + 0x20], 0
    {disp32} je lavadude_at_0b5e
    movsx eax, word ptr [esp + 0x28]
    {noimm8s} mov ecx, 3
    movsx edx, word ptr [esp + 0x24]
    shl eax, 4
    xor edi, edi
    mov word ptr [eax + _LavaList + 4], cx
    movsx ecx, si
    mov word ptr [eax + _LavaList + 10], di
    mov eax, ecx
    call PlotCourseToSprite_
    imul eax, ecx, 0x2b
    {noimm8s} or word ptr [eax + _sprite + 12], 0x101
    {disp32} jmp lavadude_at_0b5e
lavadude_at_093a:
    mov eax, dword ptr [esp + 0x1c]
    xor ah, ah
    and al, 0x80
    cwde
    test eax, eax
    je lavadude_at_09be
    movsx ebp, word ptr [esp + 0x24]
    cmp ebp, -1
    jle lavadude_at_09be
    movsx edi, si
    mov eax, edi
    {noimm8s} mov edx, 0xffff0600
    call GetSpriteHeight_
    mov ecx, eax
    mov ebx, ebp
    sar ecx, 1
    mov eax, edi
    neg ecx
    call GetUpAngle_
    imul eax, edi, 0x2b
    {noimm8s} add ebp, 0x2710
    mov ax, word ptr [eax + _sprite + 23]
    push 1
    movsx edx, ax
    and ah, 7
    push ebp
    cwde
    push edx
    movsx ecx, word ptr [eax*2 + _sintable]
    lea eax, [edx + 0x200]
    push -1
    {noimm8s} and eax, 0x7ff
    shl ecx, 8
    movsx ebx, word ptr [eax*2 + _sintable]
    {noimm8s} mov edx, 0xa
    shl ebx, 8
    mov eax, edi
    call BuildBullet_
    {disp32} jmp lavadude_at_0b5e
lavadude_at_09be:
    cmp word ptr [esp + 0x20], 0
    {disp32} je lavadude_at_0b5e
    movsx edx, word ptr [esp + 0x24]
    movsx eax, si
    call PlotCourseToSprite_
    movsx eax, word ptr [esp + 0x28]
    {noimm8s} mov edi, 7
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _LavaList + 4], di
    {disp32} jmp lavadude_at_088b
lavadude_at_09f2:
    mov eax, dword ptr [esp + 0x1c]
    xor ah, ah
    and al, 0x40
    cwde
    test eax, eax
    je lavadude_at_0a2b
    movsx eax, word ptr [esp + 0x28]
    shl eax, 4
    {noimm8s} mov ebx, 0xfa00
    movsx edx, word ptr [eax + _LavaList + 10]
    movsx eax, si
    call BuildLavaLimb_
    movsx edx, ax
    xor eax, eax
    mov ax, word ptr [_StaticSound + 52]
    call D3PlayFX_
lavadude_at_0a2b:
    movsx eax, word ptr [esp + 0x28]
    shl eax, 4
    cmp word ptr [eax + _LavaList + 10], 0
    jne lavadude_at_0a93
    movsx edi, si
    xor ecx, ecx
lavadude_at_0a42:
    {noimm8s} mov ebx, 0x100
    movsx edx, cx
    mov eax, edi
    inc ecx
    call BuildLavaLimb_
    cmp ecx, 0x1e
    jl lavadude_at_0a42
    imul edx, edi, 0x2b
    movsx eax, word ptr [edx + _sprite + 31]
    call DoSubRunRec_
    movsx eax, word ptr [edx + _sprite + 37]
    dec eax
    call FreeRun_
    movsx eax, word ptr [esp + 0x28]
    shl eax, 4
    movsx eax, word ptr [eax + _LavaList + 2]
    call SubRunRec_
    mov eax, edi
    call mydeletesprite_
    {disp32} jmp lavadude_at_0b5e
lavadude_at_0a93:
    mov eax, dword ptr [esp + 0x1c]
    xor ah, ah
    and al, 0x80
    cwde
    test eax, eax
    {disp32} je lavadude_at_0b5e
    xor ecx, ecx
lavadude_at_0aa6:
    {noimm8s} mov ebx, 0xfa00
    movsx edx, cx
    movsx eax, si
    inc ecx
    call BuildLavaLimb_
    cmp ecx, 0x14
    jl lavadude_at_0aa6
    movsx eax, word ptr [esp + 0x28]
    shl eax, 4
    {noimm8s} mov edx, 1
    movsx eax, word ptr [eax + _LavaList + 12]
    call ChangeChannel_
    {disp32} jmp lavadude_at_0b5e
lavadude_at_0ada:
    cmp word ptr [esp + 0x20], 0
    {disp32} je lavadude_at_0b5e
    movsx eax, word ptr [esp + 0x28]
    shl eax, 4
    {noimm8s} mov word ptr [eax + _LavaList + 4], 7
    movsx eax, si
    imul eax, eax, 0x2b
    {noimm8s} and word ptr [eax + _sprite + 12], 0xfefe
    jmp lavadude_at_0b5e
lavadude_at_0b08:
    cmp word ptr [esp + 0x20], 0
    je lavadude_at_0b5e
    movsx eax, word ptr [esp + 0x28]
    {noimm8s} mov edx, 8
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _LavaList + 4], dx
    mov word ptr [eax + _LavaList + 10], bx
    jmp lavadude_at_0b5e
lavadude_at_0b2f:
    cmp word ptr [esp + 0x20], 0
    je lavadude_at_0b5e
    movsx eax, word ptr [esp + 0x28]
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _LavaList + 4], dx
    mov word ptr [eax + _LavaList + 10], dx
    movsx eax, si
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _sprite + 12], 0x8000
lavadude_at_0b5e:
    movsx eax, si
    imul eax, eax, 0x2b
    mov byte ptr [eax + _sprite + 15], 1
    {disp32} jmp lavadude_at_0c9c
lavadude_at_0b70:
    cmp dword ptr [esp], 0
    {disp32} je lavadude_at_0c9c
    mov eax, dword ptr [esp]
    mov bx, word ptr [ecx + _LavaList + 8]
    sub ebx, eax
    mov word ptr [ecx + _LavaList + 8], bx
    test bx, bx
    jg lavadude_at_0bdc
    movsx eax, si
    imul eax, eax, 0x2b
    xor edi, edi
    {noimm8s} mov ebx, 5
    mov word ptr [ecx + _LavaList + 8], di
    mov word ptr [ecx + _LavaList + 4], bx
    mov word ptr [ecx + _LavaList + 10], di
    mov di, word ptr [_nCreaturesLeft]
    mov dx, word ptr [eax + _sprite + 12]
    dec edi
    {noimm8s} and edx, 0xfefe
    mov word ptr [_nCreaturesLeft], di
    mov word ptr [eax + _sprite + 12], dx
    {disp32} jmp lavadude_at_0c9c
lavadude_at_0bdc:
    test dx, dx
    jl lavadude_at_0bfc
    movsx eax, dx
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0xc7
    jge lavadude_at_0bfc
    mov word ptr [ecx + _LavaList + 6], dx
lavadude_at_0bfc:
    movsx eax, di
    cmp eax, 3
    jne lavadude_at_0c39
    {noimm8s} mov eax, 2
    call RandomSize_
    test eax, eax
    jne lavadude_at_0c39
    movsx eax, word ptr [esp + 0x28]
    shl eax, 4
    {noimm8s} mov word ptr [eax + _LavaList + 4], 4
    movsx edx, si
    imul edx, edx, 0x2b
    xor ebx, ebx
    mov word ptr [eax + _LavaList + 10], bx
    mov word ptr [edx + _sprite + 12], bx
lavadude_at_0c39:
    {noimm8s} mov ebx, 0xfa00
    movsx edx, word ptr [_totalmoves]
    movsx eax, si
    call BuildLavaLimb_
    jmp lavadude_at_0c9c
lavadude_at_0c4f:
    movsx esi, bx
    movsx eax, dx
    movsx ebp, word ptr [ebp + _ActionSeq + 2]
    movsx edi, word ptr [ecx + _LavaList + 10]
    mov ecx, ebp
    mov ebx, edi
    mov edx, esi
    call PlotSequence_
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0xffff
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _tsprite + 31], 0xffff
    jmp lavadude_at_0c9c
lavadude_at_0c85:
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 6710
    call printf_
    add esp, 8
lavadude_at_0c9c:
    add esp, 0x30
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
