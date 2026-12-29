# Reconstructed set.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitSets_:
    {noimm8s} mov word ptr [_SetCount], 0xa
    ret
BuildSet_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov dword ptr [esp], edx
    mov edi, ebx
    mov ebp, ecx
    mov dx, word ptr [_SetCount]
    dec edx
    mov word ptr [_SetCount], dx
    mov dword ptr [esp + 4], edx
    test dx, dx
    {disp32} jl set_at_0225
    movsx ebx, ax
    cmp ebx, -1
    jne set_at_0050
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x78
    call insertsprite_
    mov esi, eax
    jmp set_at_0091
set_at_0050:
    mov eax, ebx
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 0x78
    call changespritestat_
    mov eax, dword ptr [ebx + _sprite]
    mov dword ptr [esp], eax
    mov ax, word ptr [ebx + _sprite + 33]
    movsx ecx, ax
    mov eax, ecx
    shl eax, 3
    add eax, ecx
    mov ebp, dword ptr [ecx + eax*4 + _sector + 16]
    mov ax, word ptr [ebx + _sprite + 23]
    mov edi, dword ptr [ebx + _sprite + 4]
    mov dword ptr [esp + 0x1c], eax
set_at_0091:
    test si, si
    jl set_at_00a0
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl set_at_00b6
set_at_00a0:
    {noimm8s} mov ecx, 0x91
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12028
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12034
    xor eax, eax
    call __assert_
set_at_00b6:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    mov eax, dword ptr [esp]
    mov dword ptr [ebx + _sprite], eax
    mov dword ptr [ebx + _sprite + 4], edi
    {noimm8s} mov ecx, 0x101
    mov dword ptr [ebx + _sprite + 8], ebp
    mov dl, 0x6e
    mov word ptr [ebx + _sprite + 12], cx
    mov byte ptr [ebx + _sprite + 16], dl
    mov ah, 0xf4
    mov dh, 0x57
    movsx ecx, word ptr [ebx + _sprite + 33]
    mov byte ptr [ebx + _sprite + 14], ah
    mov eax, ecx
    {noimm8s} mov edi, 1
    shl eax, 3
    mov byte ptr [ebx + _sprite + 17], dh
    add eax, ecx
    mov word ptr [ebx + _sprite + 21], di
    mov al, byte ptr [ecx + eax*4 + _sector + 28]
    mov cl, 0x60
    mov byte ptr [ebx + _sprite + 15], al
    mov eax, dword ptr [esp + 0x1c]
    mov byte ptr [ebx + _sprite + 18], cl
    xor ch, ch
    mov word ptr [ebx + _sprite + 23], ax
    mov byte ptr [ebx + _sprite + 19], ch
    xor eax, eax
    mov byte ptr [ebx + _sprite + 20], ch
    mov word ptr [ebx + _sprite + 25], ax
    xor cl, cl
    mov word ptr [ebx + _sprite + 27], ax
    mov word ptr [ebx + _sprite + 29], cx
    call HeadRun_
    add eax, edi
    movsx ecx, word ptr [esp + 4]
    mov word ptr [ebx + _sprite + 37], ax
    {noimm8s} mov eax, 0xffffffff
    xor edi, edi
    mov word ptr [ebx + _sprite + 41], ax
    {noimm8s} mov eax, 3
    mov word ptr [ebx + _sprite + 39], di
    call GrabTimeSlot_
    mov eax, ecx
    {noimm8s} mov edx, 1
    shl eax, 4
    {noimm8s} mov edi, 0x1f40
    mov word ptr [eax + _SetList + 4], dx
    mov word ptr [eax + _SetList], di
    mov word ptr [eax + _SetList + 6], si
    xor edx, edx
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [eax + _SetList + 2], dx
    {noimm8s} mov edi, 0x5a
    mov word ptr [eax + _SetList + 8], si
    mov word ptr [eax + _SetList + 10], di
    xor dl, dl
    mov byte ptr [eax + _SetList + 12], dl
    mov esi, dword ptr [esp + 0x20]
    mov byte ptr [eax + _SetList + 13], dl
    mov word ptr [ecx*2 + _SetChan], si
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or ecx, 0x190000
    dec eax
    mov edx, ecx
    cwde
    call AddRunRec_
    mov edx, ecx
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov dx, word ptr [_nCreaturesLeft]
    inc edx
    mov eax, ecx
    mov word ptr [_nCreaturesLeft], dx
    jmp set_at_022a
set_at_0225:
    {noimm8s} mov eax, 0xffffffff
set_at_022a:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
BuildSoul_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    mov edi, eax
    cwde
    shl eax, 4
    mov ax, word ptr [eax + _SetList + 6]
    mov dword ptr [esp], eax
    cwde
    imul eax, eax, 0x2b
    xor edx, edx
    movsx eax, word ptr [eax + _sprite + 33]
    call insertsprite_
    mov esi, eax
    test ax, ax
    jl set_at_026c
    cwde
    {noimm8s} cmp eax, 0x1000
    jl set_at_0282
set_at_026c:
    {noimm8s} mov ecx, 0xdb
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12028
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12034
    xor eax, eax
    call __assert_
set_at_0282:
    movsx esi, si
    imul ecx, esi, 0x2b
    {noimm8s} mov edx, 0xffff8000
    mov ah, 0x81
    mov word ptr [ecx + _sprite + 12], dx
    mov bl, 1
    mov byte ptr [ecx + _sprite + 14], ah
    mov byte ptr [ecx + _sprite + 17], bl
    mov byte ptr [ecx + _sprite + 18], bl
    xor dl, dl
    mov byte ptr [ecx + _sprite + 15], dl
    mov byte ptr [ecx + _sprite + 16], 5
    {noimm8s} mov eax, 0x30
    mov byte ptr [ecx + _sprite + 19], dl
    xor ebx, ebx
    mov byte ptr [ecx + _sprite + 20], dl
    {noimm8s} mov edx, 0x4b
    call GetSeqPicnum_
    mov word ptr [ecx + _sprite + 21], ax
    {noimm8s} mov eax, 0xb
    xor ebx, ebx
    call RandomSize_
    mov word ptr [ecx + _sprite + 23], ax
    {noimm8s} mov edx, 0xffffff00
    mov word ptr [ecx + _sprite + 25], bx
    {noimm8s} mov eax, 0xa
    mov word ptr [ecx + _sprite + 27], bx
    call RandomSize_
    sub edx, eax
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    mov word ptr [ecx + _sprite + 29], dx
    mov edx, dword ptr [eax + _sprite]
    mov dword ptr [ecx + _sprite], edx
    mov eax, dword ptr [eax + _sprite + 4]
    movsx edx, word ptr [ecx + _sprite + 33]
    mov dword ptr [ecx + _sprite + 4], eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add edx, eax
    mov eax, esi
    call GetSpriteHeight_
    mov edx, dword ptr [edx + _sector + 12]
    sub edx, eax
    {noimm8s} mov eax, 8
    call RandomSize_
    shl eax, 8
    {noimm8s} add eax, 0x2000
    add eax, edx
    mov dword ptr [ecx + _sprite + 8], eax
    call HeadRun_
    mov edx, esi
    inc eax
    mov word ptr [ecx + _sprite + 39], di
    {noimm8s} or edx, 0x230000
    mov word ptr [ecx + _sprite + 37], ax
    {noimm8s} mov eax, 3
    mov word ptr [ecx + _sprite + 41], bx
    call GrabTimeSlot_
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ecx + _sprite + 31], ax
    {noimm8s} mov eax, 0x230000
    add esp, 4
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
FuncSoul_:
    push ecx
    push esi
    push edi
    movsx ecx, bx
    mov edx, eax
    mov bx, word ptr [_SeqOffsets + 96]
    {noimm8s} and edx, 0x7f0000
    mov cx, word ptr [ecx*8 + _RunData]
    add ebx, 0x4b
    {noimm8s} cmp edx, 0x80000
    jb set_at_0410
    {disp32} jbe set_at_0560
    {noimm8s} cmp edx, 0x90000
    {disp32} jb set_at_054d
    {disp32} jbe set_at_0560
    {noimm8s} cmp edx, 0xa0000
    {disp32} je set_at_0560
    {disp32} jmp set_at_054d
set_at_0410:
    {noimm8s} cmp edx, 0x20000
    {disp32} jne set_at_054d
    movsx esi, cx
    mov eax, esi
    imul esi, esi, 0x2b
    movsx edx, bx
    xor ebx, ebx
    call MoveSequence_
    xor eax, eax
    mov al, byte ptr [esi + _sprite + 17]
    cmp eax, 0x20
    jge set_at_0453
    mov ah, al
    mov dl, byte ptr [esi + _sprite + 18]
    inc ah
    inc dl
    mov byte ptr [esi + _sprite + 17], ah
    mov byte ptr [esi + _sprite + 18], dl
set_at_0453:
    movsx edi, cx
    imul esi, edi, 0x2b
    mov eax, ecx
    xor ah, ch
    and al, 0xf
    {noimm8s} add eax, 5
    add word ptr [esi + _sprite + 41], ax
    and byte ptr [esi + _sprite + 42], 7
    movsx eax, word ptr [esi + _sprite + 41]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx edx, word ptr [eax*2 + _sintable]
    mov ax, word ptr [esi + _sprite + 23]
    and ah, 7
    cwde
    sar edx, 7
    movsx ebx, word ptr [eax*2 + _sintable]
    imul ebx, edx
    movsx eax, word ptr [esi + _sprite + 23]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    imul edx, eax
    push 0
    push 0
    {noimm8s} push 0x1400
    movsx ecx, word ptr [esi + _sprite + 29]
    mov eax, edi
    call movesprite_
    {noimm8s} test eax, 0x10000
    {disp32} je set_at_0560
    movsx eax, word ptr [esi + _sprite + 39]
    shl eax, 4
    mov ax, word ptr [eax + _SetList + 6]
    cwde
    imul edx, eax, 0x2b
    xor ebx, ebx
    mov word ptr [esi + _sprite + 12], bx
    mov bl, 1
    mov byte ptr [esi + _sprite + 18], bl
    mov byte ptr [esi + _sprite + 17], bl
    mov ebx, dword ptr [edx + _sprite]
    mov dword ptr [esi + _sprite], ebx
    mov ebx, dword ptr [edx + _sprite + 4]
    mov dword ptr [esi + _sprite + 4], ebx
    call GetSpriteHeight_
    sar eax, 1
    mov ebx, dword ptr [edx + _sprite + 8]
    sub ebx, eax
    mov dword ptr [esi + _sprite + 8], ebx
    mov eax, edi
    movsx edx, word ptr [edx + _sprite + 33]
    call mychangespritesect_
    pop edi
    pop esi
    pop ecx
    ret
set_at_054d:
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 12059
    call DebugOut_
    add esp, 8
set_at_0560:
    pop edi
    pop esi
    pop ecx
    ret
set_dispatch_0564:
    .long set_at_07d0
set_dispatch_0568:
    .long set_at_086a
set_dispatch_056c:
    .long set_at_08c0
set_dispatch_0570:
    .long set_at_0993
set_dispatch_0574:
    .long set_at_0c61
set_dispatch_0578:
    .long set_at_0c35
set_dispatch_057c:
    .long set_at_0913
set_dispatch_0580:
    .long set_at_0d30
set_dispatch_0584:
    .long set_at_0db5
set_dispatch_0588:
    .long set_at_0e13
set_dispatch_058c:
    .long set_at_0e49
set_dispatch_0590:
    .long set_at_0eda
FuncSet_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x24
    push eax
    push edx
    movsx edi, bx
    xor edx, edx
    mov di, word ptr [edi*8 + _RunData]
    mov dword ptr [esp + 0x18], edx
    test di, di
    jl set_at_05bb
    movsx eax, di
    cmp eax, 0xa
    jl set_at_05d1
set_at_05bb:
    {noimm8s} mov ecx, 0x14f
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12028
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12084
    xor eax, eax
    call __assert_
set_at_05d1:
    movsx ecx, di
    shl ecx, 4
    mov ax, word ptr [ecx + _SetList + 6]
    movsx ebp, ax
    imul esi, ebp, 0x2b
    mov dword ptr [esp + 0x20], eax
    mov ax, word ptr [ecx + _SetList + 4]
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    {noimm8s} add esi, OFFSET FLAT:_sprite
    {noimm8s} cmp eax, 0x80000
    jb set_at_0630
    {disp32} jbe set_at_0ef9
    {noimm8s} cmp eax, 0x90000
    {disp32} jb set_at_0fd6
    {disp32} jbe set_at_0fa0
    {noimm8s} cmp eax, 0xa0000
    {disp32} je set_at_0ee5
    {disp32} jmp set_at_0fd6
set_at_0630:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne set_at_0fd6
    mov eax, ebp
    call Gravity_
    movsx edx, word ptr [ecx + _SetList + 4]
    mov ax, word ptr [_SeqOffsets + 96]
    mov bx, word ptr [edx*4 + _ActionSeq]
    add eax, ebx
    mov dword ptr [esp + 0x28], eax
    cwde
    movsx edx, word ptr [ecx + _SetList + 2]
    mov dword ptr [esp + 8], eax
    call GetSeqPicnum2_
    mov edx, dword ptr [esp + 8]
    mov word ptr [esi + 0x15], ax
    mov eax, ebp
    movsx ebx, word ptr [ecx + _SetList + 2]
    call MoveSequence_
    movsx eax, word ptr [esp + 0x1c]
    cmp eax, 3
    jne set_at_069e
    cmp byte ptr [ecx + _SetList + 13], 0
    je set_at_069e
    inc word ptr [ecx + _SetList + 2]
set_at_069e:
    movsx eax, di
    shl eax, 4
    movsx edx, word ptr [esp + 0x28]
    mov bx, word ptr [eax + _SetList + 2]
    add edx, edx
    inc ebx
    mov cx, word ptr [edx + _SeqSize]
    mov word ptr [eax + _SetList + 2], bx
    cmp bx, cx
    jl set_at_06d8
    sub ebx, ecx
    {noimm8s} mov ecx, 1
    mov word ptr [eax + _SetList + 2], bx
    mov dword ptr [esp + 0x18], ecx
set_at_06d8:
    movsx eax, di
    movsx edx, word ptr [esp + 0x28]
    shl eax, 4
    movsx edx, word ptr [edx*2 + _SeqBase]
    movsx ebx, word ptr [eax + _SetList + 2]
    add edx, ebx
    mov dx, word ptr [edx*2 + _FrameFlag]
    mov dword ptr [esp + 0x14], edx
    mov dx, word ptr [eax + _SetList + 8]
    mov dword ptr [esp + 0x24], edx
    movsx edx, dx
    cmp edx, -1
    jle set_at_0754
    movsx ebx, word ptr [esp + 0x1c]
    cmp ebx, 0xa
    jge set_at_0754
    imul edx, edx, 0x2b
    mov dx, word ptr [edx + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    jne set_at_0754
    {noimm8s} mov edx, 0xffffffff
    xor ecx, ecx
    mov word ptr [eax + _SetList + 8], dx
    mov word ptr [eax + _SetList + 4], cx
    mov dword ptr [esp + 0x24], edx
    mov word ptr [eax + _SetList + 2], cx
set_at_0754:
    movsx eax, word ptr [esp + 0x20]
    lea ecx, [esi + 0x21]
    mov dword ptr [esp + 0x10], eax
    call MoveCreature_
    lea ebx, [esi + 8]
    push 0
    mov dword ptr [esp + 0x10], eax
    mov ebp, eax
    {noimm8s} push 0xffffec00
    movsx eax, byte ptr [esi + 0x10]
    {noimm8s} push 0x1400
    shl eax, 2
    lea edx, [esi + 4]
    push eax
    mov eax, esi
    call pushmove_
    movsx eax, word ptr [esi + 0x1d]
    {noimm8s} cmp eax, 0xfa0
    jle set_at_07ac
    test byte ptr [esp + 0xe], 2
    je set_at_07ac
    {noimm8s} mov edx, 0x64
    mov eax, dword ptr [esp + 0x10]
    call SetQuake_
set_at_07ac:
    mov ebx, dword ptr [esp + 0x1c]
    cmp bx, 0xb
    {disp32} ja set_at_0fed
    xor eax, eax
    mov ax, bx
    mov ebx, dword ptr [esp + 0x14]
    xor bh, bh
    and bl, 0x80
    jmp dword ptr cs:[eax*4 + set_dispatch_0564]
set_at_07d0:
    mov eax, edi
    xor ah, ah
    and al, 0x1f
    movsx edx, ax
    mov eax, dword ptr [_totalmoves]
    and eax, 0x1f
    cmp edx, eax
    {disp32} jne set_at_0fed
    cmp word ptr [esp + 0x24], 0
    jge set_at_0804
    {noimm8s} mov edx, 0x3e8
    movsx eax, word ptr [esp + 0x20]
    call FindPlayer_
    mov dword ptr [esp + 0x24], eax
set_at_0804:
    mov ecx, dword ptr [esp + 0x24]
    test cx, cx
    {disp32} jl set_at_0fed
    movsx eax, di
    {noimm8s} mov edi, 3
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _SetList + 4], di
    mov word ptr [eax + _SetList + 2], dx
    mov word ptr [eax + _SetList + 8], cx
    movsx eax, word ptr [esi + 0x17]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 1
    mov word ptr [esi + 0x19], ax
    mov ax, word ptr [esi + 0x17]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 1
set_at_0861:
    mov word ptr [esi + 0x1b], ax
    {disp32} jmp set_at_0fed
set_at_086a:
    {noimm8s} mov edx, 0x3e8
    movsx eax, word ptr [esp + 0x20]
    call FindPlayer_
    test ax, ax
    {disp32} jl set_at_0fed
    movsx eax, di
    shl eax, 4
    mov cx, word ptr [eax + _SetList + 10]
    dec ecx
    mov word ptr [eax + _SetList + 10], cx
    test cx, cx
    {disp32} jg set_at_0fed
set_at_08a0:
    movsx eax, di
    {noimm8s} mov edi, 2
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _SetList + 4], di
    mov word ptr [eax + _SetList + 2], dx
    {disp32} jmp set_at_0fed
set_at_08c0:
    cmp word ptr [esp + 0x18], 0
    {disp32} je set_at_0fed
    movsx ecx, di
    shl ecx, 4
    {noimm8s} mov word ptr [ecx + _SetList + 4], 7
    mov byte ptr [ecx + _SetList + 12], bh
    xor bl, bl
    mov word ptr [ecx + _SetList + 2], bx
    {noimm8s} mov word ptr [esi + 0x1b], 0
    mov ax, word ptr [esi + 0x1b]
    {noimm8s} mov edx, 0x3e8
    mov word ptr [esi + 0x19], ax
    movsx eax, word ptr [esp + 0x20]
    call FindPlayer_
    mov word ptr [ecx + _SetList + 8], ax
    {disp32} jmp set_at_0fed
set_at_0913:
    movsx eax, bx
    test eax, eax
    {disp32} je set_at_0fed
    movsx ebp, word ptr [esp + 0x24]
    push 1
    lea eax, [ebp + 0x2710]
    push eax
    movsx eax, word ptr [esi + 0x17]
    {noimm8s} mov edx, 0xb
    push eax
    xor ecx, ecx
    xor ebx, ebx
    push -1
    movsx eax, word ptr [esp + 0x30]
    call BuildBullet_
    sar eax, 0x10
    mov edx, ebp
    cwde
    call SetBulletEnemy_
    movsx eax, di
    shl eax, 4
    mov si, word ptr [eax + _SetList + 14]
    dec esi
    mov word ptr [eax + _SetList + 14], si
    test si, si
    jle set_at_0978
    call RandomBit_
    test eax, eax
    {disp32} jne set_at_0fed
set_at_0978:
    movsx eax, di
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _SetList + 4], bx
    mov word ptr [eax + _SetList + 2], bx
    {disp32} jmp set_at_0fed
set_at_0993:
    movsx eax, word ptr [esp + 0x24]
    cmp eax, -1
    jne set_at_09b8
    movsx eax, di
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _SetList + 4], cx
    mov word ptr [eax + _SetList + 2], cx
    {disp32} jmp set_at_0fed
set_at_09b8:
    mov eax, dword ptr [esp + 0x14]
    xor ah, ah
    and al, 0x10
    cwde
    test eax, eax
    je set_at_09dc
    {noimm8s} test ebp, 0x20000
    je set_at_09dc
    movsx eax, word ptr [esp + 0x20]
    {noimm8s} mov edx, 0x64
    call SetQuake_
set_at_09dc:
    movsx edx, word ptr [esp + 0x24]
    movsx eax, word ptr [esp + 0x20]
    call PlotCourseToSprite_
    mov ebx, eax
    mov eax, edi
    xor ah, ah
    mov edx, dword ptr [_totalmoves]
    and al, 0x1f
    and edx, 0x1f
    cwde
    cmp edx, eax
    {disp32} jne set_at_0ac2
    {noimm8s} mov eax, 3
    call RandomSize_
    {noimm8s} cmp ax, 1
    jb set_at_0a22
    jbe set_at_0a27
    {noimm8s} cmp ax, 2
set_at_0a1b:
    je set_at_0a6a
    {disp32} jmp set_at_0aa0
set_at_0a22:
    test ax, ax
    jmp set_at_0a1b
set_at_0a27:
    movsx edx, word ptr [esp + 0x24]
    movsx eax, word ptr [esp + 0x20]
    call PlotCourseToSprite_
    movsx eax, di
    {noimm8s} mov ebx, 6
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _SetList + 4], bx
    {noimm8s} mov edi, 5
    mov word ptr [eax + _SetList + 2], cx
    mov word ptr [eax + _SetList + 14], di
    mov word ptr [esi + 0x1b], cx
    mov word ptr [esi + 0x19], cx
    {disp32} jmp set_at_0fed
set_at_0a6a:
    movsx eax, di
    shl eax, 4
    xor dl, dl
    mov byte ptr [eax + _SetList + 12], dl
set_at_0a78:
    movsx eax, di
    {noimm8s} mov edx, 7
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _SetList + 4], dx
    mov word ptr [eax + _SetList + 2], bx
    mov word ptr [esi + 0x1b], bx
    mov word ptr [esi + 0x19], bx
    {disp32} jmp set_at_0fed
set_at_0aa0:
    cmp ebx, 0x64
    jle set_at_0ab4
    movsx eax, di
    shl eax, 4
    mov byte ptr [eax + _SetList + 13], 1
    jmp set_at_0ac2
set_at_0ab4:
    movsx eax, di
    shl eax, 4
    xor bl, bl
    mov byte ptr [eax + _SetList + 13], bl
set_at_0ac2:
    mov ax, word ptr [esi + 0x17]
    and al, 0xf8
    movsx edx, ax
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    and ah, 7
    sar edx, 1
    cwde
    mov word ptr [esi + 0x19], dx
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 1
    mov word ptr [esi + 0x1b], ax
    movsx eax, di
    shl eax, 4
    cmp byte ptr [eax + _SetList + 13], 0
    je set_at_0b1a
    mov ax, word ptr [esi + 0x19]
    mov dx, word ptr [esi + 0x1b]
    add eax, eax
    add edx, edx
    mov word ptr [esi + 0x19], ax
    mov word ptr [esi + 0x1b], dx
set_at_0b1a:
    mov eax, ebp
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb set_at_0cc3
    mov edx, ebp
    {noimm8s} and edx, 0x3fff
    {noimm8s} cmp eax, 0x8000
    jbe set_at_0ba6
    {noimm8s} cmp eax, 0xc000
    {disp32} jne set_at_0cc3
    movsx eax, word ptr [esp + 0x24]
    cmp edx, eax
    {disp32} jne set_at_0be2
    imul eax, eax, 0x2b
    mov ebp, dword ptr [esi + 4]
    mov ebx, dword ptr [esi]
    mov edx, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite]
    sub edx, ebp
    sub eax, ebx
    call getangle_
    movsx ecx, word ptr [esi + 0x17]
    mov edx, eax
    mov eax, ecx
    call AngleDiff_
    cmp eax, 0x40
    {disp32} jge set_at_0cc3
    movsx eax, di
    {noimm8s} mov ebx, 4
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _SetList + 4], bx
    mov word ptr [eax + _SetList + 2], cx
    {disp32} jmp set_at_0cc3
set_at_0ba6:
    mov eax, edx
    shl eax, 5
    mov ax, word ptr [eax + _wall + 10]
    test ax, ax
    jl set_at_0bf4
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov edx, dword ptr [esi + 8]
    sub edx, dword ptr [eax + _sector + 16]
    {noimm8s} cmp edx, 0xd6d8
    jge set_at_0bf4
    mov edx, dword ptr [esi + 8]
    cmp edx, dword ptr [eax + _sector + 12]
    jle set_at_0bf4
set_at_0be2:
    movsx eax, di
    shl eax, 4
    mov byte ptr [eax + _SetList + 12], 1
    {disp32} jmp set_at_0a78
set_at_0bf4:
    mov ax, word ptr [esi + 0x17]
    inc ah
    and ah, 7
    mov word ptr [esi + 0x17], ax
    cwde
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 1
    mov word ptr [esi + 0x19], ax
    mov ax, word ptr [esi + 0x17]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 1
    mov word ptr [esi + 0x1b], ax
    {disp32} jmp set_at_0cc3
set_at_0c35:
    cmp word ptr [esp + 0x18], 0
    {disp32} je set_at_0fed
    movsx eax, di
    shl eax, 4
    xor edi, edi
    {noimm8s} mov edx, 0xf
    mov word ptr [eax + _SetList + 4], di
    mov word ptr [eax + _SetList + 10], dx
    {disp32} jmp set_at_0fed
set_at_0c61:
    movsx ecx, word ptr [esp + 0x24]
    cmp ecx, -1
    je set_at_0ca8
    movsx ebp, word ptr [esp + 0x20]
    mov edx, ecx
    mov eax, ebp
    call PlotCourseToSprite_
    {noimm8s} cmp eax, 0x300
    jge set_at_0c97
    movsx eax, bx
    test eax, eax
    je set_at_0cc3
    {noimm8s} mov ebx, 5
    mov edx, ebp
    mov eax, ecx
    call DamageEnemy_
    jmp set_at_0cc3
set_at_0c97:
    movsx eax, di
    shl eax, 4
    {noimm8s} mov word ptr [eax + _SetList + 4], 3
    jmp set_at_0cc3
set_at_0ca8:
    movsx eax, di
    xor bl, bl
    shl eax, 4
    {noimm8s} mov ecx, 0x32
    mov word ptr [eax + _SetList + 4], bx
    mov word ptr [eax + _SetList + 10], cx
set_at_0cc3:
    cmp word ptr [esp + 0x1c], 0
    {disp32} je set_at_0fed
    movsx eax, word ptr [esp + 0x24]
    cmp eax, -1
    {disp32} je set_at_0fed
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} jne set_at_0fed
    movsx eax, di
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _SetList + 4], dx
    {noimm8s} mov ecx, 0x64
    mov word ptr [eax + _SetList + 2], dx
    {noimm8s} mov edi, 0xffffffff
    mov word ptr [eax + _SetList + 10], cx
    mov word ptr [eax + _SetList + 8], di
    mov word ptr [esi + 0x1b], dx
    mov word ptr [esi + 0x19], dx
    {disp32} jmp set_at_0fed
set_at_0d30:
    cmp word ptr [esp + 0x18], 0
    {disp32} je set_at_0fed
    movsx eax, di
    shl eax, 4
    cmp byte ptr [eax + _SetList + 12], 0
    jne set_at_0d64
    movsx edx, word ptr [esp + 0x24]
    movsx eax, word ptr [esp + 0x20]
    call PlotCourseToSprite_
    mov edx, eax
    neg edx
    mov word ptr [esi + 0x1d], dx
    jmp set_at_0d6a
set_at_0d64:
    {noimm8s} mov word ptr [esi + 0x1d], 0xd8f0
set_at_0d6a:
    movsx eax, di
    {noimm8s} mov ebx, 8
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _SetList + 4], bx
    mov word ptr [eax + _SetList + 2], cx
    mov ax, word ptr [esi + 0x17]
    movsx edx, ax
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    and ah, 7
    mov dx, word ptr [edx*2 + _sintable]
    cwde
    mov word ptr [esi + 0x19], dx
    mov ax, word ptr [eax*2 + _sintable]
    {disp32} jmp set_at_0861
set_at_0db5:
    cmp word ptr [esp + 0x18], 0
    je set_at_0dd8
    movsx eax, word ptr [esp + 0x28]
    mov dx, word ptr [eax*2 + _SeqSize]
    movsx eax, di
    shl eax, 4
    dec edx
    mov word ptr [eax + _SetList + 2], dx
set_at_0dd8:
    {noimm8s} test ebp, 0x20000
    {disp32} je set_at_0fed
    movsx eax, word ptr [esp + 0x20]
    {noimm8s} mov edx, 0xc8
    call SetQuake_
    movsx eax, di
    {noimm8s} mov esi, 9
    shl eax, 4
    xor edi, edi
    mov word ptr [eax + _SetList + 4], si
    mov word ptr [eax + _SetList + 2], di
    {disp32} jmp set_at_0fed
set_at_0e13:
    mov ax, word ptr [esi + 0x19]
    mov dx, word ptr [esi + 0x1b]
    sar ax, 1
    sar dx, 1
    mov word ptr [esi + 0x19], ax
    mov ebx, dword ptr [esp + 0x18]
    mov word ptr [esi + 0x1b], dx
    test bx, bx
    {disp32} je set_at_0fed
    {noimm8s} mov word ptr [esi + 0x1b], 0
    mov ax, word ptr [esi + 0x1b]
    mov word ptr [esi + 0x19], ax
    {disp32} jmp set_at_0a27
set_at_0e49:
    movsx eax, bx
    test eax, eax
    je set_at_0e89
    movsx ecx, word ptr [esp + 0x20]
    mov eax, ecx
    call GetSpriteHeight_
    mov ebx, dword ptr [esi + 8]
    {noimm8s} mov edx, 0x4c
    sub ebx, eax
    {noimm8s} mov eax, 0x30
    mov dword ptr [esi + 8], ebx
    xor ebx, ebx
    call GetSeqPicnum_
    movsx edx, ax
    mov eax, ecx
    call BuildCreatureChunk_
    mov eax, ecx
    call GetSpriteHeight_
    add dword ptr [esi + 8], eax
set_at_0e89:
    cmp word ptr [esp + 0x18], 0
    {disp32} je set_at_0fed
    movsx edx, di
    mov eax, edx
    {noimm8s} mov ebx, 0xb
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _SetList + 4], bx
    mov word ptr [eax + _SetList + 2], cx
    movsx eax, word ptr [edx*2 + _SetChan]
    {noimm8s} mov edx, 1
    call ChangeChannel_
    xor edx, edx
set_at_0ec6:
    movsx eax, di
    inc edx
    call BuildSoul_
    cmp edx, 0x14
    {disp32} jge set_at_0fed
    jmp set_at_0ec6
set_at_0eda:
    {noimm8s} and word ptr [esi + 0xc], 0xfefe
    {disp32} jmp set_at_0fed
set_at_0ee5:
    movsx eax, word ptr [esp + 0x1c]
    cmp eax, 5
    jne set_at_0ef9
    mov eax, ebp
    call CheckRadialDamage_
    mov dword ptr [esp], eax
set_at_0ef9:
    cmp dword ptr [esp], 0
    {disp32} je set_at_0fed
    movsx eax, di
    shl eax, 4
    mov cx, word ptr [eax + _SetList]
    test cx, cx
    {disp32} jle set_at_0fed
    movsx edx, word ptr [esp + 0x1c]
    cmp edx, 1
    je set_at_0f31
    mov edx, dword ptr [esp]
    mov ebx, ecx
    sub ebx, edx
    mov word ptr [eax + _SetList], bx
set_at_0f31:
    movsx eax, di
    shl eax, 4
    cmp word ptr [eax + _SetList], 0
    jg set_at_0f90
    {noimm8s} mov word ptr [esi + 0x1d], 0
    mov dx, word ptr [esi + 0x1d]
    mov word ptr [esi + 0x1b], dx
    xor edi, edi
    mov word ptr [esi + 0x19], dx
    mov word ptr [eax + _SetList], di
    {noimm8s} and word ptr [esi + 0xc], 0xfefe
    mov bx, word ptr [_nCreaturesLeft]
    dec ebx
    movsx edx, word ptr [esp + 0x1c]
    mov word ptr [_nCreaturesLeft], bx
    cmp edx, 0xa
    jge set_at_0fed
    {noimm8s} mov ecx, 0xa
    mov word ptr [eax + _SetList + 2], di
    mov word ptr [eax + _SetList + 4], cx
    jmp set_at_0fed
set_at_0f90:
    movsx eax, word ptr [esp + 0x1c]
    cmp eax, 1
    {disp32} je set_at_08a0
    jmp set_at_0fed
set_at_0fa0:
    movsx eax, word ptr [esp + 0x1c]
    mov dx, word ptr [_SeqOffsets + 96]
    add dx, word ptr [eax*4 + _ActionSeq]
    movsx esi, word ptr [ecx + _SetList + 2]
    movsx edx, dx
    movsx ebx, word ptr [eax*4 + _ActionSeq + 2]
    mov eax, dword ptr [esp + 4]
    mov ecx, ebx
    cwde
    mov ebx, esi
    call PlotSequence_
    jmp set_at_0fed
set_at_0fd6:
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 12106
    call DebugOut_
    add esp, 8
set_at_0fed:
    add esp, 0x2c
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
