# Reconstructed queen.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitQueens_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov edx, 1
    {noimm8s} mov ecx, 0xffffffff
    xor eax, eax
    xor ebx, ebx
    mov word ptr [_QueenCount], dx
    xor edx, edx
queen_at_001a:
    add ebx, 0x10
    mov word ptr [edx + _nEggFree], ax
    add edx, 2
    inc eax
    mov word ptr [ebx + _QueenList + 24], cx
    cmp eax, 0xa
    jl queen_at_001a
    mov word ptr [_nEggsFree], ax
    pop edx
    pop ecx
    pop ebx
    ret
GrabEgg_:
    push ebx
    push edx
    mov dx, word ptr [_nEggsFree]
    test dx, dx
    jne queen_at_0054
    {noimm8s} mov eax, 0xffffffff
    pop edx
    pop ebx
    ret
queen_at_0054:
    mov ebx, edx
    dec ebx
    movsx eax, bx
    mov word ptr [_nEggsFree], bx
    movsx eax, word ptr [eax*2 + _nEggFree]
    pop edx
    pop ebx
    ret
BlowChunks_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, eax
    xor ecx, ecx
    mov esi, ecx
    add esi, 0x29
queen_at_007a:
    {noimm8s} mov eax, 0x10
    movsx edx, si
    xor ebx, ebx
    call GetSeqPicnum_
    inc ecx
    movsx edx, ax
    movsx eax, di
    inc esi
    call BuildCreatureChunk_
    cmp ecx, 4
    jl queen_at_007a
    {disp32} jmp queen_at_061f
DestroyEgg_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, eax
    cwde
    shl eax, 4
    mov si, word ptr [eax + _QueenEgg + 6]
    movsx eax, word ptr [eax + _QueenEgg + 4]
    cmp eax, 4
    je queen_at_00fe
    movsx eax, si
    imul eax, eax, 0x2b
    xor edx, edx
    push 4
    mov dl, byte ptr [eax + _sprite + 17]
    push edx
    movsx edx, word ptr [eax + _sprite + 33]
    push edx
    mov edx, dword ptr [eax + _sprite + 8]
    mov ebx, dword ptr [eax + _sprite + 4]
    push edx
    mov ecx, dword ptr [eax + _sprite]
    {noimm8s} mov eax, 0xffffffff
    push ebx
    {noimm8s} mov edx, 0x22
    xor ebx, ebx
    call BuildAnim_
    jmp queen_at_0131
queen_at_00fe:
    xor ecx, ecx
queen_at_0100:
    {noimm8s} mov ebx, 2
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov eax, 0x38
    add edx, 0x18
    xor ebx, ebx
    movsx edx, dx
    call GetSeqPicnum_
    movsx edx, ax
    movsx eax, si
    inc ecx
    call BuildCreatureChunk_
    cmp ecx, 4
    jl queen_at_0100
queen_at_0131:
    movsx ecx, si
    imul edx, ecx, 0x2b
    movsx eax, word ptr [edx + _sprite + 31]
    call DoSubRunRec_
    mov ax, word ptr [edx + _sprite + 37]
    dec eax
    movsx edx, di
    cwde
    shl edx, 4
    call DoSubRunRec_
    movsx eax, word ptr [edx + _QueenEgg + 8]
    {noimm8s} mov ebx, 0xffffffff
    call SubRunRec_
    mov eax, ecx
    mov word ptr [edx + _QueenEgg + 8], bx
    call mydeletesprite_
    mov dx, word ptr [_nEggsFree]
    movsx eax, dx
    inc edx
    mov word ptr [eax*2 + _nEggFree], di
    mov word ptr [_nEggsFree], dx
    {disp32} jmp queen_at_061f
DestroyAllEggs_:
    push ebx
    push edx
    xor edx, edx
    xor ebx, ebx
queen_at_019b:
    movsx eax, word ptr [ebx + _QueenEgg + 8]
    cmp eax, -1
    jle queen_at_01af
    movsx eax, dx
    call DestroyEgg_
queen_at_01af:
    inc edx
    add ebx, 0x10
    cmp edx, 0xa
    jl queen_at_019b
    pop edx
    pop ebx
    ret
SetHeadVel_:
    push ebx
    push ecx
    push edx
    push esi
    cwde
    imul eax, eax, 0x2b
    mov cx, word ptr [eax + _sprite + 23]
    mov ebx, ecx
    mov dx, word ptr [_nVelShift]
    and bh, 7
    test dx, dx
    jl queen_at_021d
    movsx edx, cx
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx esi, word ptr [edx*2 + _sintable]
    movsx edx, word ptr [_nVelShift]
    movsx ebx, bx
    mov cl, dl
    movsx ebx, word ptr [ebx*2 + _sintable]
    sar esi, cl
    sar ebx, cl
    mov word ptr [eax + _sprite + 25], si
    mov word ptr [eax + _sprite + 27], bx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
queen_at_021d:
    movsx esi, cx
    neg edx
    movsx ebx, bx
    {noimm8s} add esi, 0x200
    mov cl, dl
    {noimm8s} and esi, 0x7ff
    mov dx, word ptr [ebx*2 + _sintable]
    add esi, esi
    shl edx, cl
    mov si, word ptr [esi + _sintable]
    mov word ptr [eax + _sprite + 27], dx
    shl esi, cl
    mov word ptr [eax + _sprite + 25], si
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
QueenAngleChase_:
    push esi
    push edi
    push ebp
    sub esp, 0x10
    push eax
    mov esi, ebx
    mov dword ptr [esp + 8], ecx
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov ecx, OFFSET FLAT:_sprite
    add ecx, eax
    test dx, dx
    jge queen_at_028b
    mov ax, word ptr [ecx + 0x17]
    {noimm8s} mov word ptr [ecx + 0x1d], 0
    mov dword ptr [esp + 0x10], eax
    {disp32} jmp queen_at_0397
queen_at_028b:
    movsx ebx, dx
    imul ebx, ebx, 0x2b
    {noimm8s} add ebx, OFFSET FLAT:_sprite
    movsx eax, word ptr [ebx + 0x15]
    movsx edx, word ptr [eax*2 + _tilesizy]
    xor eax, eax
    mov al, byte ptr [ebx + 0x12]
    mov ebp, eax
    imul ebp, edx
    mov eax, dword ptr [ebx + 4]
    mov edx, dword ptr [ecx + 4]
    mov edi, dword ptr [ecx]
    sub eax, edx
    mov edx, dword ptr [ebx]
    sub edx, edi
    mov edi, edx
    mov edx, eax
    mov eax, edi
    add ebp, ebp
    call GetMyAngle_
    mov edx, dword ptr [ebx + 8]
    mov edi, eax
    sub edx, ebp
    mov ebp, dword ptr [ecx + 8]
    mov eax, dword ptr [ebx + 4]
    sub edx, ebp
    sub eax, dword ptr [ecx + 4]
    imul eax, eax
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [ebx]
    sub eax, dword ptr [ecx]
    imul eax, eax
    mov ebp, dword ptr [esp + 4]
    sar edx, 8
    add eax, ebp
    {noimm8s} mov ebx, 0x400
    call ksqrt_
    call GetMyAngle_
    mov dword ptr [esp + 0xc], eax
    movsx edx, di
    movsx eax, word ptr [ecx + 0x17]
    call AngleDelta_
    mov edx, eax
    mov edi, eax
    test eax, eax
    jns queen_at_031a
    neg eax
queen_at_031a:
    cmp eax, 0x7f
    jle queen_at_0343
    mov eax, edx
    sar eax, 7
    test eax, eax
    jns queen_at_032a
    neg eax
queen_at_032a:
    mov edx, esi
    mov ebx, eax
    sar edx, 0x1f
    mov eax, esi
    idiv ebx
    mov esi, eax
    {noimm8s} cmp eax, 0x100
    jge queen_at_0343
    {noimm8s} mov esi, 0x100
queen_at_0343:
    mov eax, edi
    test eax, eax
    jns queen_at_034b
    neg eax
queen_at_034b:
    mov edx, eax
    movsx eax, word ptr [esp + 8]
    cmp edx, eax
    jle queen_at_0362
    test edi, edi
    jge queen_at_0360
    mov edi, eax
    neg edi
    jmp queen_at_0362
queen_at_0360:
    mov edi, eax
queen_at_0362:
    {noimm8s} mov ebx, 0x18
    mov dx, word ptr [ecx + 0x17]
    movsx eax, word ptr [ecx + 0x1d]
    add edi, edx
    movsx edx, word ptr [esp + 0xc]
    {noimm8s} and edi, 0x7ff
    call AngleDelta_
    mov dword ptr [esp + 0x10], edi
    mov bx, word ptr [ecx + 0x1d]
    mov edi, eax
    add edi, ebx
    {noimm8s} and edi, 0x7ff
    mov word ptr [ecx + 0x1d], di
queen_at_0397:
    mov eax, dword ptr [esp + 0x10]
    mov di, word ptr [ecx + 0x1d]
    mov word ptr [ecx + 0x17], ax
    movsx eax, di
    {noimm8s} add eax, 0x200
    movsx edx, word ptr [esp + 0x10]
    {noimm8s} and eax, 0x7ff
    {noimm8s} add edx, 0x200
    movsx eax, word ptr [eax*2 + _sintable]
    {noimm8s} and edx, 0x7ff
    test eax, eax
    jns queen_at_03cf
    neg eax
queen_at_03cf:
    movsx edx, word ptr [edx*2 + _sintable]
    imul edx, esi
    mov ebx, dword ptr [esp + 0x10]
    and bh, 7
    movsx ebx, bx
    movsx ebx, word ptr [ebx*2 + _sintable]
    imul ebx, esi
    sar edx, 0xe
    imul edx, eax
    sar ebx, 0xe
    imul ebx, eax
    mov ecx, edx
    sar ecx, 8
    imul ecx, ecx
    mov eax, ebx
    sar eax, 8
    imul eax, eax
    {noimm8s} and edi, 0x7ff
    add eax, ecx
    movsx ecx, di
    call ksqrt_
    movsx ecx, word ptr [ecx*2 + _sintable]
    imul ecx, eax
    mov ax, word ptr [_bobangle]
    sar edx, 2
    and ah, 7
    push 1
    cwde
    sar ebx, 2
    push 0
    movsx eax, word ptr [eax*2 + _sintable]
    sar ecx, 0xd
    sar eax, 5
    push 0
    add ecx, eax
    movsx eax, word ptr [esp + 0xc]
    call movesprite_
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
DestroyTailPart_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov dx, word ptr [_QueenHead + 14]
    test dx, dx
    jne queen_at_0475
    xor eax, eax
    {disp32} jmp queen_at_061f
queen_at_0475:
    mov ebx, edx
    dec ebx
    movsx edi, bx
    mov di, word ptr [edi*2 + _tailspr]
    movsx edx, di
    xor esi, esi
    mov eax, edx
    mov word ptr [_QueenHead + 14], bx
    call BlowChunks_
    mov eax, edx
    movsx ecx, di
    call BuildExplosion_
queen_at_04a0:
    mov eax, ecx
    call GetSpriteHeight_
    movsx edx, si
    mov ebx, eax
    mov eax, ecx
    inc esi
    call BuildLavaLimb_
    cmp esi, 5
    jl queen_at_04a0
    mov eax, ecx
    call mydeletesprite_
    {noimm8s} mov eax, 1
    {disp32} jmp queen_at_061f
BuildTail_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov ax, word ptr [_QueenHead + 6]
    cwde
    imul eax, eax, 0x2b
    xor esi, esi
    xor ecx, ecx
    mov ebp, dword ptr [eax + _sprite]
    mov edi, dword ptr [eax + _sprite + 4]
    mov edx, dword ptr [eax + _sprite + 8]
    mov ax, word ptr [eax + _sprite + 33]
    mov dword ptr [esp], edx
    mov dword ptr [esp + 4], eax
queen_at_0501:
    movsx eax, word ptr [esp + 4]
    {noimm8s} mov edx, 0x79
    call insertsprite_
    mov edx, eax
    mov word ptr [ecx + _tailspr], ax
    test ax, ax
    jge queen_at_052b
    {noimm8s} push OFFSET FLAT:__nullarea + 12132
    call bail2dos_
    add esp, 4
queen_at_052b:
    movsx ebx, dx
    imul ebx, ebx, 0x2b
    call HeadRun_
    inc esi
    inc eax
    mov edx, esi
    mov word ptr [ebx + _sprite + 37], ax
    dec eax
    {noimm8s} or edx, 0x1b0000
    cwde
    call AddRunRec_
    mov word ptr [ebx + _sprite + 31], ax
    mov byte ptr [ebx + _sprite + 14], 0xf4
    movsx eax, word ptr [ebx + _sprite + 33]
    imul eax, eax, 0x25
    mov dword ptr [ebx + _sprite], ebp
    xor edx, edx
    mov dword ptr [ebx + _sprite + 4], edi
    mov word ptr [ebx + _sprite + 39], dx
    mov word ptr [ebx + _sprite + 12], dx
    mov byte ptr [ebx + _sprite + 16], 0x64
    mov dh, 0x50
    mov byte ptr [ebx + _sprite + 17], dh
    mov byte ptr [ebx + _sprite + 18], dh
    {noimm8s} mov word ptr [ebx + _sprite + 21], 1
    mov al, byte ptr [eax + _sector + 28]
    mov byte ptr [ebx + _sprite + 15], al
    xor ah, ah
    mov byte ptr [ebx + _sprite + 19], ah
    mov byte ptr [ebx + _sprite + 20], ah
    mov eax, dword ptr [esp]
    mov dword ptr [ebx + _sprite + 8], eax
    {noimm8s} mov eax, 0xffffffff
    add ecx, 2
    mov word ptr [ebx + _sprite + 41], ax
    cmp esi, 7
    {disp32} jl queen_at_0501
    xor ecx, ecx
    xor ebx, ebx
queen_at_05df:
    add ebx, 4
    mov eax, dword ptr [esp]
    add ecx, 2
    mov dword ptr [ebx + _MoveQY + 96], ebp
    mov dword ptr [ebx + _MoveQX + 96], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [ebx + _nEggFree + 16], edi
    mov word ptr [ecx + _MoveQA + 48], ax
    cmp ecx, 0x32
    jne queen_at_05df
    xor edx, edx
    mov dword ptr [_nQHead], edx
    {noimm8s} mov word ptr [_QueenHead + 14], 7
    add esp, 8
queen_at_061e:
    pop ebp
queen_at_061f:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
BuildQueenEgg_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    push eax
    mov edi, edx
    call GrabEgg_
    mov dword ptr [esp + 0x10], eax
    test ax, ax
    jge queen_at_0648
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp queen_at_0899
queen_at_0648:
    movsx eax, word ptr [esp]
    shl eax, 5
    mov ax, word ptr [eax + _QueenList + 6]
    cwde
    imul eax, eax, 0x2b
    mov edx, dword ptr [eax + _sprite]
    mov dword ptr [esp + 4], edx
    mov dx, word ptr [eax + _sprite + 33]
    movsx ebx, dx
    mov ebp, dword ptr [eax + _sprite + 4]
    mov edx, ebx
    mov ax, word ptr [eax + _sprite + 23]
    shl edx, 3
    mov ecx, ebx
    add edx, ebx
    mov dword ptr [esp + 0xc], eax
    mov edx, dword ptr [ecx + edx*4 + _sector + 16]
    mov eax, ebx
    mov dword ptr [esp + 8], edx
    {noimm8s} mov edx, 0x79
    call insertsprite_
    mov esi, eax
    test ax, ax
    jl queen_at_06ae
    cwde
    {noimm8s} cmp eax, 0x1000
    jl queen_at_06c4
queen_at_06ae:
    {noimm8s} mov ecx, 0x1e7
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12160
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12168
    xor eax, eax
    call __assert_
queen_at_06c4:
    movsx edx, si
    imul edx, edx, 0x2b
    mov eax, dword ptr [esp + 4]
    mov dword ptr [edx + _sprite], eax
    xor bl, bl
    mov dword ptr [edx + _sprite + 4], ebp
    mov byte ptr [edx + _sprite + 15], bl
    mov eax, dword ptr [esp + 8]
    mov bh, 0x32
    mov dword ptr [edx + _sprite + 8], eax
    mov byte ptr [edx + _sprite + 16], bh
    mov byte ptr [edx + _sprite + 19], bl
    mov byte ptr [edx + _sprite + 20], bl
    mov ah, 0xf4
    {noimm8s} mov ebx, 1
    mov byte ptr [edx + _sprite + 14], ah
    mov word ptr [edx + _sprite + 21], bx
    mov ebx, dword ptr [esp + 0xc]
    {noimm8s} mov eax, 9
    {noimm8s} sub ebx, 0x100
    call RandomSize_
    add eax, ebx
    and ah, 7
    mov word ptr [edx + _sprite + 23], ax
    test di, di
    jne queen_at_0796
    mov ah, 0x1e
    mov byte ptr [edx + _sprite + 17], ah
    mov byte ptr [edx + _sprite + 18], ah
    movsx eax, word ptr [edx + _sprite + 23]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov word ptr [edx + _sprite + 25], ax
    mov ax, word ptr [edx + _sprite + 23]
    {noimm8s} mov ecx, 0xffffe890
    and ah, 7
    mov word ptr [edx + _sprite + 12], di
    cwde
    mov word ptr [edx + _sprite + 29], cx
    mov ax, word ptr [eax*2 + _sintable]
    mov word ptr [edx + _sprite + 27], ax
    jmp queen_at_07c9
queen_at_0796:
    mov al, 0x3c
    mov byte ptr [edx + _sprite + 18], al
    xor ecx, ecx
    mov byte ptr [edx + _sprite + 17], al
    mov word ptr [edx + _sprite + 27], cx
    {noimm8s} mov ebx, 0x101
    mov word ptr [edx + _sprite + 25], cx
    mov word ptr [edx + _sprite + 12], bx
    {noimm8s} mov word ptr [edx + _sprite + 29], 0xf830
queen_at_07c9:
    call HeadRun_
    mov edx, eax
    movsx eax, si
    imul eax, eax, 0x2b
    inc edx
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [eax + _sprite + 37], dx
    mov word ptr [eax + _sprite + 41], bx
    xor edx, edx
    {noimm8s} mov ecx, 0xc8
    mov word ptr [eax + _sprite + 39], dx
    {noimm8s} mov eax, 3
    movsx edx, word ptr [esp + 0x10]
    call GrabTimeSlot_
    shl edx, 4
    xor eax, eax
    mov word ptr [edx + _QueenEgg], cx
    mov word ptr [edx + _QueenEgg + 2], ax
    movsx eax, word ptr [esp]
    mov word ptr [edx + _QueenEgg + 6], si
    shl eax, 5
    mov word ptr [edx + _QueenEgg + 14], di
    mov ax, word ptr [eax + _QueenList + 8]
    mov word ptr [edx + _QueenEgg + 10], ax
    test di, di
    je queen_at_084e
    {noimm8s} mov edi, 4
    mov word ptr [edx + _QueenEgg + 12], cx
queen_at_084e:
    mov word ptr [edx + _QueenEgg + 4], di
    movsx ecx, si
    imul ecx, ecx, 0x2b
    movsx edi, word ptr [esp + 0x10]
    mov ebx, edi
    mov ax, word ptr [ecx + _sprite + 37]
    {noimm8s} or ebx, 0x1d0000
    dec eax
    mov edx, ebx
    cwde
    call AddRunRec_
    mov edx, ebx
    mov word ptr [ecx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    shl edi, 4
    call AddRunRec_
    mov word ptr [edi + _QueenEgg + 8], ax
    xor eax, eax
queen_at_0899:
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
queen_dispatch_08a4:
    .long queen_at_0a23
queen_dispatch_08a8:
    .long queen_at_0aee
queen_dispatch_08ac:
    .long queen_at_0b17
queen_dispatch_08b0:
    .long queen_at_0b17
queen_dispatch_08b4:
    .long queen_at_0beb
FuncQueenEgg_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push eax
    push edx
    movsx eax, bx
    xor edx, edx
    mov ax, word ptr [eax*8 + _RunData]
    mov dword ptr [esp + 0x10], edx
    movsx edx, ax
    mov ecx, edx
    mov dword ptr [esp + 8], eax
    shl ecx, 4
    mov eax, dword ptr [esp + 4]
    {noimm8s} add ecx, OFFSET FLAT:_QueenEgg
    {noimm8s} and eax, 0x7f0000
    mov si, word ptr [ecx + 6]
    mov di, word ptr [ecx + 4]
    {noimm8s} cmp eax, 0x80000
    jb queen_at_0923
    {disp32} jbe queen_at_0cce
    {noimm8s} cmp eax, 0x90000
    {disp32} jb queen_at_0d25
    {disp32} jbe queen_at_0cf0
    {noimm8s} cmp eax, 0xa0000
    {disp32} je queen_at_0c81
    {disp32} jmp queen_at_0d25
queen_at_0923:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne queen_at_0d25
    cmp word ptr [ecx], 0
    jg queen_at_0940
queen_at_0934:
    mov eax, edx
queen_at_0936:
    call DestroyEgg_
    {disp32} jmp queen_at_0d3c
queen_at_0940:
    test di, di
    je queen_at_094d
    movsx eax, di
    cmp eax, 4
    jne queen_at_0955
queen_at_094d:
    movsx eax, si
    call Gravity_
queen_at_0955:
    movsx edx, word ptr [ecx + 4]
    mov ax, word ptr [_SeqOffsets + 112]
    add ax, word ptr [edx*4 + _EggSeq]
    movsx ebp, ax
    movsx edx, word ptr [ecx + 2]
    mov eax, ebp
    call GetSeqPicnum2_
    mov edx, eax
    movsx eax, si
    imul ebx, eax, 0x2b
    mov word ptr [ebx + _sprite + 21], dx
    movsx edx, di
    cmp edx, 4
    {disp32} je queen_at_0a0c
    mov edx, ebp
    movsx ebx, word ptr [ecx + 2]
    call MoveSequence_
    mov ax, word ptr [ecx + 2]
    inc eax
    mov word ptr [ecx + 2], ax
    cmp ax, word ptr [ebp*2 + _SeqSize]
    jl queen_at_09bd
    {noimm8s} mov ebx, 1
    {noimm8s} mov word ptr [ecx + 2], 0
    mov dword ptr [esp + 0x10], ebx
queen_at_09bd:
    lea eax, [ecx + 0xa]
    call UpdateEnemy_
    mov dword ptr [esp + 0xc], eax
    mov word ptr [ecx + 0xa], ax
    test ax, ax
    jl queen_at_09f5
    cwde
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    jne queen_at_09f5
    {noimm8s} mov word ptr [ecx + 0xa], 0xffff
    {noimm8s} mov word ptr [ecx + 4], 0
    jmp queen_at_0a0c
queen_at_09f5:
    mov eax, esi
    neg eax
    {noimm8s} mov edx, 0x3e8
    cwde
    call FindPlayer_
    mov dword ptr [esp + 0xc], eax
    mov word ptr [ecx + 0xa], ax
queen_at_0a0c:
    cmp di, 4
    {disp32} ja queen_at_0d3c
    xor eax, eax
    mov ax, di
    jmp dword ptr cs:[eax*4 + queen_dispatch_08a4]
queen_at_0a23:
    movsx eax, si
    call MoveCreature_
    mov ebx, eax
    test eax, eax
    {disp32} je queen_at_0d3c
    {noimm8s} test eax, 0x20000
    je queen_at_0a65
    {noimm8s} mov eax, 1
    call RandomSize_
    test eax, eax
    jne queen_at_0a5b
    {noimm8s} mov word ptr [ecx + 4], 1
    {noimm8s} mov word ptr [ecx + 2], 0
    {disp32} jmp queen_at_0d3c
queen_at_0a5b:
    movsx eax, word ptr [esp + 8]
    {disp32} jmp queen_at_0936
queen_at_0a65:
    mov edx, eax
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0x8000
    {disp32} jb queen_at_0d3c
    jbe queen_at_0a98
    {noimm8s} cmp edx, 0xc000
    {disp32} jne queen_at_0d3c
    {noimm8s} and eax, 0x3fff
    imul edx, eax, 0x2b
    mov dx, word ptr [edx + _sprite + 23]
    jmp queen_at_0aa5
queen_at_0a98:
    and bh, 0x3f
    movsx eax, bx
    call GetWallNormal_
    mov edx, eax
queen_at_0aa5:
    movsx eax, si
    imul eax, eax, 0x2b
    movsx ebx, dx
    {noimm8s} add ebx, 0x200
    {noimm8s} and ebx, 0x7ff
    mov word ptr [eax + _sprite + 23], dx
    and dh, 7
    movsx ebx, word ptr [ebx*2 + _sintable]
    movsx edx, dx
    sar ebx, 1
    movsx edx, word ptr [edx*2 + _sintable]
    mov word ptr [eax + _sprite + 25], bx
    sar edx, 1
    mov word ptr [eax + _sprite + 27], dx
    {disp32} jmp queen_at_0d3c
queen_at_0aee:
    cmp word ptr [esp + 0x10], 0
    {disp32} je queen_at_0d3c
    movsx eax, si
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 0x101
    {noimm8s} mov word ptr [ecx + 4], 3
    mov word ptr [eax + _sprite + 12], dx
    {disp32} jmp queen_at_0d3c
queen_at_0b17:
    movsx edx, word ptr [esp + 0xc]
    {noimm8s} mov ecx, 0x40
    movsx ebp, si
    movsx ebx, word ptr [_nHeadVel]
    mov eax, ebp
    call QueenAngleChase_
    mov ebx, eax
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb queen_at_0d3c
    jbe queen_at_0b72
    {noimm8s} cmp eax, 0xc000
    {disp32} jne queen_at_0d3c
    and bh, 0x3f
    movsx eax, bx
    imul edx, eax, 0x2b
    movsx edx, word ptr [edx + _sprite + 35]
    cmp edx, 0x79
    je queen_at_0b72
    {noimm8s} mov ebx, 5
    mov edx, ebp
    call DamageEnemy_
queen_at_0b72:
    movsx ecx, si
    imul ecx, ecx, 0x2b
    {noimm8s} mov eax, 9
    call RandomSize_
    add ah, 3
    add word ptr [ecx + _sprite + 23], ax
    and byte ptr [ecx + _sprite + 24], 7
    {noimm8s} mov eax, 5
    call RandomSize_
    neg eax
    mov word ptr [ecx + _sprite + 29], ax
    movsx eax, word ptr [ecx + _sprite + 23]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 3
    mov word ptr [ecx + _sprite + 25], ax
    mov ax, word ptr [ecx + _sprite + 23]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 3
    mov word ptr [ecx + _sprite + 27], ax
    {disp32} jmp queen_at_0d3c
queen_at_0beb:
    movsx edx, si
    mov eax, edx
    call MoveCreature_
    {noimm8s} test eax, 0x20000
    je queen_at_0c29
    imul eax, edx, 0x2b
    mov dx, word ptr [eax + _sprite + 29]
    {noimm8s} sub edx, 0x100
    neg edx
    mov word ptr [eax + _sprite + 29], dx
    movsx edx, dx
    {noimm8s} cmp edx, 0xfffffe00
    jge queen_at_0c29
    xor edi, edi
    mov word ptr [eax + _sprite + 29], di
queen_at_0c29:
    mov ax, word ptr [ecx + 0xc]
    dec eax
    mov word ptr [ecx + 0xc], ax
    test ax, ax
    {disp32} jg queen_at_0d3c
    movsx esi, si
    imul esi, esi, 0x2b
    movsx eax, word ptr [esi + _sprite + 23]
    mov ecx, dword ptr [esi + _sprite + 8]
    push eax
    movsx eax, word ptr [esi + _sprite + 33]
    mov ebx, dword ptr [esi + _sprite + 4]
    push eax
    mov edx, dword ptr [esi + _sprite]
    {noimm8s} mov eax, 0xfffffffe
    call BuildWasp_
    imul eax, eax, 0x2b
    mov eax, dword ptr [eax + _sprite + 8]
    mov dword ptr [esi + _sprite + 8], eax
    {disp32} jmp queen_at_0a5b
queen_at_0c81:
    movsx eax, word ptr [_nRadialSpr]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    cmp eax, 0x79
    {disp32} je queen_at_0d3c
    movsx eax, si
    imul edx, eax, 0x2b
    mov dx, word ptr [edx + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    {disp32} je queen_at_0d3c
    call CheckRadialDamage_
    mov dword ptr [esp], eax
    mov bx, word ptr [ecx]
    mov eax, dword ptr [esp]
    sub ebx, eax
    mov word ptr [ecx], bx
    jmp queen_at_0d3c
queen_at_0cce:
    cmp dword ptr [esp], 0
    je queen_at_0d3c
    mov di, word ptr [ecx]
    test di, di
    jle queen_at_0d3c
    mov eax, dword ptr [esp]
    mov ebx, edi
    sub ebx, eax
    mov word ptr [ecx], bx
    test bx, bx
    jg queen_at_0d3c
    {disp32} jmp queen_at_0934
queen_at_0cf0:
    mov dx, word ptr [_SeqOffsets + 112]
    movsx eax, di
    movsx ebx, word ptr [ecx + 2]
    mov si, word ptr [eax*4 + _EggSeq]
    mov ecx, dword ptr [esp + 4]
    add edx, esi
    movsx eax, word ptr [eax*4 + _EggSeq + 2]
    movsx edx, dx
    movsx esi, cx
    mov ecx, eax
    mov eax, esi
    call PlotSequence_
    jmp queen_at_0d3c
queen_at_0d25:
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 12193
    call DebugOut_
    add esp, 8
queen_at_0d3c:
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildQueenHead_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, eax
    cwde
    shl eax, 5
    mov ax, word ptr [eax + _QueenList + 6]
    cwde
    imul eax, eax, 0x2b
    mov edx, dword ptr [eax + _sprite + 4]
    mov dword ptr [esp], edx
    mov dx, word ptr [eax + _sprite + 33]
    movsx ecx, dx
    mov ebp, dword ptr [eax + _sprite]
    mov ebx, ecx
    mov ax, word ptr [eax + _sprite + 23]
    shl ebx, 3
    mov edx, ecx
    add ebx, ecx
    mov dword ptr [esp + 8], eax
    mov edx, dword ptr [edx + ebx*4 + _sector + 16]
    mov eax, ecx
    mov dword ptr [esp + 4], edx
    {noimm8s} mov edx, 0x79
    call insertsprite_
    mov edi, eax
    test ax, ax
    jl queen_at_0db1
    cwde
    {noimm8s} cmp eax, 0x1000
    jl queen_at_0dc7
queen_at_0db1:
    {noimm8s} mov ecx, 0x2dc
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12160
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12168
    xor eax, eax
    call __assert_
queen_at_0dc7:
    movsx eax, di
    imul ebx, eax, 0x2b
    mov edx, dword ptr [esp]
    mov dword ptr [ebx + _sprite], ebp
    mov cl, 0x46
    mov dword ptr [ebx + _sprite + 4], edx
    mov byte ptr [ebx + _sprite + 16], cl
    mov edx, dword ptr [esp + 4]
    mov ch, 0x50
    mov dword ptr [ebx + _sprite + 8], edx
    mov byte ptr [ebx + _sprite + 17], ch
    mov byte ptr [ebx + _sprite + 18], ch
    xor edx, edx
    {noimm8s} mov ecx, 1
    mov word ptr [ebx + _sprite + 12], dx
    mov word ptr [ebx + _sprite + 21], cx
    mov byte ptr [ebx + _sprite + 14], 0xf4
    xor dh, dh
    mov byte ptr [ebx + _sprite + 15], dh
    mov byte ptr [ebx + _sprite + 19], dh
    mov byte ptr [ebx + _sprite + 20], dh
    mov edx, dword ptr [esp + 8]
    mov word ptr [ebx + _sprite + 23], dx
    {noimm8s} mov edx, 2
    {noimm8s} mov ecx, 0xffffe000
    mov word ptr [_nVelShift], dx
    call SetHeadVel_
    mov word ptr [ebx + _sprite + 29], cx
    call HeadRun_
    inc eax
    mov word ptr [ebx + _sprite + 37], ax
    xor eax, eax
    {noimm8s} mov edx, 0xffffffff
    mov word ptr [ebx + _sprite + 39], ax
    {noimm8s} mov eax, 3
    mov word ptr [ebx + _sprite + 41], dx
    call GrabTimeSlot_
    {noimm8s} mov word ptr [_QueenHead], 0x320
    movsx eax, si
    xor ecx, ecx
    shl eax, 5
    {noimm8s} mov edx, 0x1b0000
    mov ax, word ptr [eax + _QueenList + 8]
    mov word ptr [_QueenHead + 4], cx
    mov word ptr [_QueenHead + 10], ax
    mov ax, word ptr [ebx + _sprite + 37]
    mov word ptr [_QueenHead + 2], cx
    dec eax
    mov word ptr [_QueenHead + 6], di
    cwde
    mov word ptr [_QueenHead + 12], cx
    call AddRunRec_
    {noimm8s} mov edx, 0x1b0000
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [_QueenHead + 8], ax
    mov word ptr [_QueenHead + 14], cx
    xor eax, eax
    add esp, 0xc
    {disp32} jmp queen_at_061e
queen_dispatch_0efc:
    .long queen_at_105d
queen_dispatch_0f00:
    .long queen_at_11e4
queen_dispatch_0f04:
    .long queen_at_175f
queen_dispatch_0f08:
    .long queen_at_175f
queen_dispatch_0f0c:
    .long queen_at_1220
queen_dispatch_0f10:
    .long queen_at_1426
queen_dispatch_0f14:
    .long queen_at_11c2
queen_dispatch_0f18:
    .long queen_at_1220
queen_dispatch_0f1c:
    .long queen_at_1220
FuncQueenHead_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x20
    mov ecx, eax
    mov di, word ptr [_QueenHead + 6]
    movsx eax, bx
    xor esi, esi
    mov bx, word ptr [eax*8 + _RunData]
    mov eax, ecx
    mov dword ptr [esp + 0x1c], esi
    {noimm8s} and eax, 0x7f0000
    mov si, word ptr [_QueenHead + 4]
    {noimm8s} cmp eax, 0x80000
    jb queen_at_0f7d
    {disp32} jbe queen_at_1648
    {noimm8s} cmp eax, 0x90000
    {disp32} jb queen_at_174b
    {disp32} jbe queen_at_1704
    {noimm8s} cmp eax, 0xa0000
    {disp32} je queen_at_1601
    {disp32} jmp queen_at_174b
queen_at_0f7d:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne queen_at_174b
    test si, si
    jne queen_at_0f95
    movsx eax, di
    call Gravity_
queen_at_0f95:
    movsx edx, word ptr [_QueenHead + 4]
    mov ax, word ptr [_SeqOffsets + 98]
    add ax, word ptr [edx*4 + _HeadSeq]
    movsx ebp, di
    movsx ecx, ax
    mov eax, ebp
    imul ebp, ebp, 0x2b
    movsx ebx, word ptr [_QueenHead + 2]
    mov edx, ecx
    call MoveSequence_
    movsx edx, word ptr [_QueenHead + 2]
    mov eax, ecx
    call GetSeqPicnum2_
    mov word ptr [ebp + _sprite + 21], ax
    mov ax, word ptr [_QueenHead + 2]
    inc eax
    mov dx, word ptr [ecx*2 + _SeqSize]
    mov word ptr [_QueenHead + 2], ax
    cmp ax, dx
    jl queen_at_1004
    xor ebx, ebx
    {noimm8s} mov ecx, 1
    mov word ptr [_QueenHead + 2], bx
    mov dword ptr [esp + 0x1c], ecx
queen_at_1004:
    mov ax, word ptr [_QueenHead + 10]
    mov dword ptr [esp + 0xc], eax
    cwde
    cmp eax, -1
    jle queen_at_102f
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    jne queen_at_1046
    {noimm8s} mov eax, 0xffffffff
    jmp queen_at_103c
queen_at_102f:
    {noimm8s} mov edx, 0x3e8
    movsx eax, di
    call FindPlayer_
queen_at_103c:
    mov word ptr [_QueenHead + 10], ax
    mov dword ptr [esp + 0xc], eax
queen_at_1046:
    cmp si, 8
    {disp32} ja queen_at_175f
    xor eax, eax
    mov ax, si
    jmp dword ptr cs:[eax*4 + queen_dispatch_0efc]
queen_at_105d:
    mov ax, word ptr [_QueenHead + 12]
    test ax, ax
    jle queen_at_10c6
    mov edx, eax
    dec dx
    mov word ptr [_QueenHead + 12], dx
    jne queen_at_10a9
    call BuildTail_
    movsx eax, di
    imul eax, eax, 0x2b
    {noimm8s} mov ecx, 6
    {noimm8s} mov esi, 0x320
    {noimm8s} mov edi, 0x101
    mov word ptr [_QueenHead + 4], cx
    mov word ptr [_nHeadVel], si
    mov word ptr [eax + _sprite + 12], di
    {disp32} jmp queen_at_175f
queen_at_10a9:
    movsx eax, dx
    cmp eax, 0x3c
    {disp32} jge queen_at_175f
    movsx eax, di
    imul eax, eax, 0x2b
    dec byte ptr [eax + _sprite + 14]
    {disp32} jmp queen_at_175f
queen_at_10c6:
    movsx ecx, di
    mov eax, ecx
    call MoveCreature_
    mov edx, eax
    {noimm8s} and edx, 0xfc000
    mov ebx, eax
    {noimm8s} cmp edx, 0xc000
    jb queen_at_10f5
    jbe queen_at_1102
    {noimm8s} cmp edx, 0x20000
    {disp32} je queen_at_1184
    {disp32} jmp queen_at_175f
queen_at_10f5:
    {noimm8s} cmp edx, 0x8000
    je queen_at_1113
    {disp32} jmp queen_at_175f
queen_at_1102:
    {noimm8s} and eax, 0x3fff
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 23]
    jmp queen_at_111e
queen_at_1113:
    and bh, 0x3f
    movsx eax, bx
    call GetWallNormal_
queen_at_111e:
    mov dword ptr [esp + 0x18], eax
queen_at_1122:
    movsx edx, di
    imul eax, edx, 0x2b
    mov cx, word ptr [_nVelShift]
    mov ebx, dword ptr [esp + 0x18]
    inc ecx
    mov word ptr [eax + _sprite + 23], bx
    movsx ebx, cx
    mov word ptr [_nVelShift], cx
    cmp ebx, 5
    jge queen_at_1156
    mov eax, edx
    call SetHeadVel_
    {disp32} jmp queen_at_175f
queen_at_1156:
    xor esi, esi
    mov word ptr [eax + _sprite + 27], si
    mov di, word ptr [eax + _sprite + 29]
    mov word ptr [eax + _sprite + 25], si
    test di, di
    {disp32} jne queen_at_175f
    {noimm8s} mov word ptr [_QueenHead + 12], 0x78
    {disp32} jmp queen_at_175f
queen_at_1184:
    imul eax, ecx, 0x2b
    movsx edx, word ptr [eax + _sprite + 29]
    sar edx, 1
    neg edx
    mov word ptr [eax + _sprite + 29], dx
    movsx edx, dx
    {noimm8s} cmp edx, 0xffffff00
    {disp32} jle queen_at_1122
    {noimm8s} mov ebx, 0x64
    xor edx, edx
    mov word ptr [_nVelShift], bx
    mov word ptr [eax + _sprite + 29], dx
    {disp32} jmp queen_at_1122
queen_at_11c2:
    cmp word ptr [esp + 0x1c], 0
    je queen_at_11e4
    {noimm8s} mov ecx, 1
queen_at_11cf:
    xor esi, esi
    mov word ptr [_QueenHead + 4], cx
    mov word ptr [_QueenHead + 2], si
    {disp32} jmp queen_at_175f
queen_at_11e4:
    movsx eax, word ptr [esp + 0xc]
    imul eax, eax, 0x2b
    mov edx, dword ptr [eax + _sprite + 8]
    movsx eax, di
    imul eax, eax, 0x2b
    {noimm8s} sub edx, 0xc800
    mov ebx, dword ptr [eax + _sprite + 8]
    cmp edx, ebx
    jle queen_at_120f
    {noimm8s} mov ecx, 4
    jmp queen_at_11cf
queen_at_120f:
    lea ecx, [ebx - 0x800]
    mov dword ptr [eax + _sprite + 8], ecx
    {disp32} jmp queen_at_1314
queen_at_1220:
    cmp word ptr [esp + 0x1c], 0
    je queen_at_125c
    {noimm8s} mov eax, 2
    call RandomSize_
    test ax, ax
    jne queen_at_1242
    {noimm8s} mov word ptr [_QueenHead + 4], 4
    jmp queen_at_125c
queen_at_1242:
    cwde
    cmp eax, 1
    jne queen_at_1253
    {noimm8s} mov word ptr [_QueenHead + 4], 7
    jmp queen_at_125c
queen_at_1253:
    {noimm8s} mov word ptr [_QueenHead + 4], 8
queen_at_125c:
    movsx edx, word ptr [esp + 0xc]
    cmp edx, -1
    {disp32} jle queen_at_1314
    {noimm8s} mov ecx, 0x40
    movsx esi, di
    movsx ebx, word ptr [_nHeadVel]
    mov eax, esi
    call QueenAngleChase_
    mov ebx, eax
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb queen_at_1314
    {disp32} jbe queen_at_1314
    {noimm8s} cmp eax, 0xc000
    jne queen_at_1314
    mov ecx, dword ptr [esp + 0xc]
    and bh, 0x3f
    cmp bx, cx
    jne queen_at_1314
    {noimm8s} mov ebx, 0xa
    movsx eax, cx
    mov edx, esi
    call DamageEnemy_
    mov ax, word ptr [_StaticSound + 100]
    or ah, 0x20
    {noimm8s} and eax, 0xffff
    mov edx, esi
    call D3PlayFX_
    imul edx, esi, 0x2b
    {noimm8s} mov eax, 9
    call RandomSize_
    add ah, 3
    add word ptr [edx + _sprite + 23], ax
    mov bl, byte ptr [edx + _sprite + 24]
    and bl, 7
    {noimm8s} mov eax, 6
    mov byte ptr [edx + _sprite + 24], bl
    {noimm8s} mov ebx, 0xffffffec
    call RandomSize_
    sub ebx, eax
    mov eax, esi
    mov word ptr [edx + _sprite + 29], bx
    call SetHeadVel_
queen_at_1314:
    movsx eax, di
    imul eax, eax, 0x2b
    mov edx, dword ptr [_nQHead]
    mov ebx, dword ptr [eax + _sprite]
    mov dword ptr [edx*4 + _MoveQX], ebx
    mov ebx, dword ptr [eax + _sprite + 4]
    xor ecx, ecx
    mov dword ptr [edx*4 + _MoveQY], ebx
    mov ebx, dword ptr [eax + _sprite + 8]
    xor esi, esi
    mov dword ptr [edx*4 + _MoveQZ], ebx
    mov bx, word ptr [eax + _sprite + 33]
    mov ax, word ptr [eax + _sprite + 23]
    mov word ptr [edx*2 + _MoveQS], bx
    mov bx, word ptr [_nQHead]
    mov word ptr [edx*2 + _MoveQA], ax
    {disp32} jmp queen_at_13f4
queen_at_1375:
    sub ebx, 3
    test bx, bx
    jge queen_at_1380
    add ebx, 0x19
queen_at_1380:
    movsx eax, bx
    mov ax, word ptr [eax*2 + _MoveQS]
    mov di, word ptr [esi + _tailspr]
    mov dword ptr [esp + 0x10], eax
    movsx eax, di
    imul ebp, eax, 0x2b
    mov edx, dword ptr [esp + 0x10]
    cmp dx, word ptr [ebp + _sprite + 33]
    je queen_at_13b1
    movsx edx, dx
    call mychangespritesect_
queen_at_13b1:
    movsx edi, di
    imul eax, edi, 0x2b
    movsx ebp, bx
    add esi, 2
    mov edx, dword ptr [ebp*4 + _MoveQZ]
    mov edi, dword ptr [ebp*4 + _MoveQX]
    mov dword ptr [eax + _sprite + 8], edx
    mov dx, word ptr [ebp*2 + _MoveQA]
    mov dword ptr [eax + _sprite], edi
    mov edi, dword ptr [ebp*4 + _MoveQY]
    mov word ptr [eax + _sprite + 23], dx
    inc ecx
    mov dword ptr [eax + _sprite + 4], edi
queen_at_13f4:
    movsx eax, word ptr [_QueenHead + 14]
    cmp ecx, eax
    {disp32} jl queen_at_1375
    mov esi, dword ptr [_nQHead]
    inc esi
    mov dword ptr [_nQHead], esi
    cmp esi, 0x19
    {disp32} jl queen_at_175f
    xor ebp, ebp
    mov dword ptr [_nQHead], ebp
    {disp32} jmp queen_at_175f
queen_at_1426:
    mov ax, word ptr [_QueenHead + 12]
    dec eax
    mov word ptr [_QueenHead + 12], ax
    test ax, ax
    {disp32} jg queen_at_175f
    mov ax, word ptr [_QueenHead + 14]
    mov edx, eax
    {noimm8s} mov ebx, 3
    dec edx
    mov word ptr [_QueenHead + 12], bx
    mov word ptr [_QueenHead + 14], dx
    test ax, ax
    {disp32} je queen_at_1593
    movsx eax, dx
    cmp eax, 0xf
    jge queen_at_1472
    cmp eax, 0xa
    {disp32} jge queen_at_175f
queen_at_1472:
    movsx ebp, di
    imul esi, ebp, 0x2b
    mov eax, dword ptr [esi + _sprite]
    mov dword ptr [esp], eax
    mov eax, dword ptr [esi + _sprite + 4]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [esi + _sprite + 8]
    mov dword ptr [esp + 8], eax
    mov ax, word ptr [esi + _sprite + 33]
    mov dword ptr [esp + 0x14], eax
    {noimm8s} mov eax, 0xb
    call RandomSize_
    and ah, 7
    mov ebx, eax
    mov al, 0x7f
    push 1
    mov ah, byte ptr [_QueenHead + 14]
    push 0
    sub al, ah
    {noimm8s} mov ecx, 0xffff8000
    mov byte ptr [esi + _sprite + 18], al
    push 0
    mov byte ptr [esi + _sprite + 17], al
    {noimm8s} mov eax, 5
    mov word ptr [esi + _sprite + 12], cx
    call RandomSize_
    mov edx, eax
    mov ecx, edx
    movsx edx, bx
    {noimm8s} mov eax, 5
    {noimm8s} add edx, 0x200
    call RandomSize_
    sub ecx, eax
    movsx ebx, word ptr [edx*2 + _sprite + 175104]
    {noimm8s} and edx, 0x7ff
    shl ecx, 7
    mov eax, ebp
    movsx edx, word ptr [edx*2 + _sintable]
    shl ebx, 0xa
    shl edx, 0xa
    call movesprite_
    mov eax, ebp
    call BlowChunks_
    mov eax, ebp
    movsx edx, word ptr [esp + 0x14]
    call BuildExplosion_
    mov eax, ebp
    call mychangespritesect_
    mov eax, dword ptr [esp]
    mov dword ptr [esi + _sprite], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [esi + _sprite + 4], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esi + _sprite + 8], eax
    movsx eax, word ptr [_QueenHead + 14]
    cmp eax, 0xa
    {disp32} jge queen_at_175f
    {noimm8s} mov ecx, 0xa
    sub ecx, eax
    movsx esi, di
    add ecx, ecx
    jmp queen_at_1589
queen_at_1575:
    mov eax, esi
    call GetSpriteHeight_
    movsx edx, cx
    mov ebx, eax
    mov eax, esi
    dec ecx
    call BuildLavaLimb_
queen_at_1589:
    test ecx, ecx
    {disp32} jle queen_at_175f
    jmp queen_at_1575
queen_at_1593:
    movsx eax, di
    call BuildExplosion_
    xor ecx, ecx
queen_at_159d:
    movsx eax, di
    inc ecx
    call BlowChunks_
    cmp ecx, 0xa
    jl queen_at_159d
    movsx esi, di
    xor ecx, ecx
queen_at_15b0:
    mov eax, esi
    call GetSpriteHeight_
    movsx edx, cx
    mov ebx, eax
    mov eax, esi
    inc ecx
    call BuildLavaLimb_
    cmp ecx, 0x14
    jl queen_at_15b0
    imul eax, esi, 0x2b
    movsx eax, word ptr [eax + _sprite + 31]
    call SubRunRec_
    movsx eax, word ptr [_QueenHead + 8]
    call SubRunRec_
    mov eax, esi
    {noimm8s} mov edx, 1
    call mydeletesprite_
    movsx eax, word ptr [_QueenChan]
    call ChangeChannel_
    {disp32} jmp queen_at_175f
queen_at_1601:
    movsx eax, word ptr [_nRadialSpr]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    cmp eax, 0x79
    {disp32} je queen_at_175f
    movsx eax, di
    imul edx, eax, 0x2b
    mov dx, word ptr [edx + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    {disp32} je queen_at_175f
    call CheckRadialDamage_
    mov edx, eax
    test eax, eax
    {disp32} je queen_at_175f
queen_at_1648:
    mov ax, word ptr [_QueenHead]
    test ax, ax
    {disp32} jle queen_at_175f
    test edx, edx
    {disp32} je queen_at_175f
    mov ebx, eax
    sub ebx, edx
    {noimm8s} mov eax, 4
    mov word ptr [_QueenHead], bx
    call RandomSize_
    test eax, eax
    jne queen_at_1693
    {noimm8s} mov esi, 7
    mov word ptr [_QueenHead + 10], cx
    xor eax, eax
    mov word ptr [_QueenHead + 4], si
    mov word ptr [_QueenHead + 2], ax
queen_at_1693:
    cmp word ptr [_QueenHead], 0
    {disp32} jg queen_at_175f
    call DestroyTailPart_
    test ax, ax
    je queen_at_16cd
    mov bx, word ptr [_nHeadVel]
    {noimm8s} mov edx, 0xc8
    add ebx, 0x64
    mov word ptr [_QueenHead], dx
    mov word ptr [_nHeadVel], bx
    {disp32} jmp queen_at_175f
queen_at_16cd:
    movsx eax, di
    imul eax, eax, 0x2b
    {noimm8s} mov ecx, 5
    xor ebx, ebx
    {noimm8s} mov edi, 0x50
    mov word ptr [_QueenHead + 4], cx
    mov word ptr [_QueenHead + 2], bx
    mov word ptr [_QueenHead + 12], bx
    mov word ptr [_QueenHead + 14], di
    mov word ptr [eax + _sprite + 12], bx
    jmp queen_at_175f
queen_at_1704:
    mov ax, word ptr [_SeqOffsets + 98]
    test bx, bx
    jne queen_at_1726
    movsx edx, si
    mov di, word ptr [edx*4 + _HeadSeq]
    mov dx, word ptr [edx*4 + _HeadSeq + 2]
    add eax, edi
    jmp queen_at_1730
queen_at_1726:
    {noimm8s} mov edx, 1
    {noimm8s} add eax, 0x49
queen_at_1730:
    movsx esi, word ptr [_QueenHead + 2]
    movsx ebx, dx
    movsx edx, ax
    movsx eax, cx
    mov ecx, ebx
    mov ebx, esi
    call PlotSequence_
    jmp queen_at_175f
queen_at_174b:
    {noimm8s} and ecx, 0x7f0000
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 12223
    call DebugOut_
    add esp, 8
queen_at_175f:
    add esp, 0x20
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildQueen_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov edi, edx
    mov dword ptr [esp], ebx
    mov ebp, ecx
    mov dx, word ptr [_QueenCount]
    dec edx
    mov word ptr [_QueenCount], dx
    mov dword ptr [esp + 4], edx
    test dx, dx
    {disp32} jl queen_at_1972
    movsx ebx, ax
    cmp ebx, -1
    jne queen_at_17ad
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x79
    call insertsprite_
    mov esi, eax
    jmp queen_at_17ee
queen_at_17ad:
    mov eax, ebx
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 0x79
    call changespritestat_
    mov eax, dword ptr [ebx + _sprite + 4]
    mov dword ptr [esp], eax
    mov ax, word ptr [ebx + _sprite + 33]
    movsx ecx, ax
    mov eax, ecx
    shl eax, 3
    add eax, ecx
    mov ebp, dword ptr [ecx + eax*4 + _sector + 16]
    mov ax, word ptr [ebx + _sprite + 23]
    mov edi, dword ptr [ebx + _sprite]
    mov dword ptr [esp + 0x1c], eax
queen_at_17ee:
    test si, si
    jl queen_at_17fd
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl queen_at_1813
queen_at_17fd:
    {noimm8s} mov ecx, 0x441
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12160
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12168
    xor eax, eax
    call __assert_
queen_at_1813:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    mov eax, dword ptr [esp]
    mov dword ptr [ebx + _sprite], edi
    mov dword ptr [ebx + _sprite + 4], eax
    {noimm8s} mov ecx, 0x101
    mov dword ptr [ebx + _sprite + 8], ebp
    xor dl, dl
    mov word ptr [ebx + _sprite + 12], cx
    mov byte ptr [ebx + _sprite + 15], dl
    mov ah, 0xf4
    mov dh, 0x64
    mov byte ptr [ebx + _sprite + 14], ah
    mov cl, 0x50
    mov byte ptr [ebx + _sprite + 16], dh
    mov byte ptr [ebx + _sprite + 17], cl
    mov byte ptr [ebx + _sprite + 18], cl
    mov byte ptr [ebx + _sprite + 19], dl
    {noimm8s} mov edi, 1
    mov byte ptr [ebx + _sprite + 20], dl
    mov word ptr [ebx + _sprite + 21], di
    mov eax, dword ptr [esp + 0x1c]
    xor dh, dh
    mov word ptr [ebx + _sprite + 23], ax
    mov word ptr [ebx + _sprite + 27], dx
    xor eax, eax
    mov word ptr [ebx + _sprite + 25], ax
    mov word ptr [ebx + _sprite + 29], ax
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
    shl eax, 5
    {noimm8s} mov edi, 0xfa0
    mov word ptr [eax + _QueenList + 4], dx
    mov word ptr [eax + _QueenList], di
    mov word ptr [eax + _QueenList + 2], dx
    mov word ptr [eax + _QueenList + 6], si
    {noimm8s} mov esi, 0xffffffff
    xor edi, edi
    mov word ptr [eax + _QueenList + 8], si
    {noimm8s} mov edx, 5
    mov word ptr [eax + _QueenList + 10], di
    mov word ptr [eax + _QueenList + 16], dx
    mov word ptr [eax + _QueenList + 12], di
    mov esi, dword ptr [esp + 0x20]
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} mov edi, 0x320
    dec eax
    mov word ptr [ecx*2 + _QueenChan], si
    {noimm8s} or ecx, 0x1a0000
    cwde
    mov edx, ecx
    mov word ptr [_nHeadVel], di
    call AddRunRec_
    mov edx, ecx
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov dx, word ptr [_nCreaturesLeft]
    inc edx
    mov eax, ecx
    mov word ptr [_nCreaturesLeft], dx
    jmp queen_at_1977
queen_at_1972:
    {noimm8s} mov eax, 0xffffffff
queen_at_1977:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
SetQueenSpeed_:
    push ebx
    push ecx
    push esi
    mov ebx, edx
    cwde
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 23]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx esi, word ptr [edx*2 + _sintable]
    movsx edx, bx
    {noimm8s} mov ebx, 2
    sub ebx, edx
    mov cl, bl
    mov bx, word ptr [eax + _sprite + 23]
    and bh, 7
    movsx ebx, bx
    sar esi, cl
    movsx ebx, word ptr [ebx*2 + _sintable]
    mov word ptr [eax + _sprite + 25], si
    sar ebx, cl
    mov word ptr [eax + _sprite + 27], bx
    pop esi
    pop ecx
    pop ebx
    ret
    nop
queen_dispatch_19dc:
    .long queen_at_1bc5
queen_dispatch_19e0:
    .long queen_at_1c70
queen_dispatch_19e4:
    .long queen_at_1c70
queen_dispatch_19e8:
    .long queen_at_1c70
queen_dispatch_19ec:
    .long queen_at_1e36
queen_dispatch_19f0:
    .long queen_at_1e36
queen_dispatch_19f4:
    .long queen_at_1c2a
queen_dispatch_19f8:
    .long queen_at_1ee5
queen_dispatch_19fc:
    .long queen_at_1f0e
queen_dispatch_1a00:
    .long queen_at_1f0e
queen_dispatch_1a04:
    .long queen_at_202f
FuncQueen_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    push eax
    push edx
    movsx eax, bx
    xor edx, edx
    mov ax, word ptr [eax*8 + _RunData]
    mov dword ptr [esp + 0x1c], edx
    mov dword ptr [esp + 0x14], eax
    test ax, ax
    jl queen_at_1a31
    cwde
    cmp eax, 1
    jl queen_at_1a47
queen_at_1a31:
    {noimm8s} mov ecx, 0x499
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12160
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12253
    xor eax, eax
    call __assert_
queen_at_1a47:
    movsx eax, word ptr [esp + 0x14]
    mov ecx, dword ptr [esp + 4]
    shl eax, 5
    {noimm8s} and ecx, 0x7f0000
    mov di, word ptr [eax + _QueenList + 6]
    mov dx, word ptr [eax + _QueenList + 4]
    mov si, word ptr [eax + _QueenList + 10]
    mov dword ptr [esp + 0x20], edx
    {noimm8s} cmp ecx, 0x80000
    jb queen_at_1aa3
    {disp32} jbe queen_at_208b
    {noimm8s} cmp ecx, 0x90000
    {disp32} jb queen_at_2222
    {disp32} jbe queen_at_21f0
    {noimm8s} cmp ecx, 0xa0000
    {disp32} je queen_at_2043
    {disp32} jmp queen_at_2222
queen_at_1aa3:
    {noimm8s} cmp ecx, 0x20000
    {disp32} jne queen_at_2222
    movsx eax, si
    cmp eax, 3
    jge queen_at_1abf
    movsx eax, di
    call Gravity_
queen_at_1abf:
    movsx ecx, word ptr [esp + 0x14]
    shl ecx, 5
    movsx edx, word ptr [ecx + _QueenList + 4]
    mov ax, word ptr [_SeqOffsets + 98]
    add ax, word ptr [edx*4 + _ActionSeq]
    movsx edx, word ptr [ecx + _QueenList + 2]
    movsx ebp, ax
    mov dword ptr [esp + 0x10], eax
    mov eax, ebp
    call GetSeqPicnum2_
    mov edx, eax
    movsx eax, di
    imul ebx, eax, 0x2b
    mov word ptr [ebx + _sprite + 21], dx
    mov edx, ebp
    movsx ebx, word ptr [ecx + _QueenList + 2]
    call MoveSequence_
    mov ax, word ptr [ecx + _QueenList + 2]
    inc eax
    mov dx, word ptr [ebp*2 + _SeqSize]
    mov word ptr [ecx + _QueenList + 2], ax
    cmp ax, dx
    jl queen_at_1b3b
    xor ebx, ebx
    mov word ptr [ecx + _QueenList + 2], bx
    {noimm8s} mov dword ptr [esp + 0x1c], 1
queen_at_1b3b:
    movsx eax, word ptr [esp + 0x14]
    movsx edx, word ptr [esp + 0x10]
    shl eax, 5
    movsx edx, word ptr [edx*2 + _SeqBase]
    movsx ebx, word ptr [eax + _QueenList + 2]
    add edx, ebx
    mov dx, word ptr [edx*2 + _FrameFlag]
    mov cx, word ptr [eax + _QueenList + 8]
    mov dword ptr [esp + 0xc], edx
    movsx edx, cx
    cmp edx, -1
    jle queen_at_1baa
    movsx ebx, word ptr [esp + 0x20]
    cmp ebx, 7
    jge queen_at_1baa
    imul edx, edx, 0x2b
    mov dx, word ptr [edx + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    jne queen_at_1baa
    {noimm8s} mov ecx, 0xffffffff
    xor ebx, ebx
    mov word ptr [eax + _QueenList + 8], cx
    mov word ptr [eax + _QueenList + 4], bx
queen_at_1baa:
    cmp word ptr [esp + 0x20], 0xa
    {disp32} ja queen_at_2239
    xor eax, eax
    mov ax, word ptr [esp + 0x20]
    jmp dword ptr cs:[eax*4 + queen_dispatch_19dc]
queen_at_1bc5:
    test cx, cx
    jge queen_at_1bd9
    {noimm8s} mov edx, 0x3c
    movsx eax, di
    call FindPlayer_
    mov ecx, eax
queen_at_1bd9:
    test cx, cx
    {disp32} jl queen_at_2239
    movsx edx, word ptr [esp + 0x14]
    shl edx, 5
    mov ax, word ptr [edx + _QueenList + 10]
    inc eax
    mov word ptr [edx + _QueenList + 4], ax
    xor eax, eax
    mov word ptr [edx + _QueenList + 2], ax
    {noimm8s} mov eax, 7
    mov word ptr [edx + _QueenList + 8], cx
    call RandomSize_
    mov word ptr [edx + _QueenList + 12], ax
    movsx edx, si
    movsx eax, di
    call SetQueenSpeed_
    {disp32} jmp queen_at_2239
queen_at_1c2a:
    cmp word ptr [esp + 0x1c], 0
    {disp32} je queen_at_2239
    movsx ebx, word ptr [esp + 0x14]
    {noimm8s} mov edx, 1
    mov eax, ebx
    call BuildQueenEgg_
    mov edx, ebx
    shl edx, 5
    {noimm8s} mov word ptr [edx + _QueenList + 4], 3
    {noimm8s} mov eax, 6
    call RandomSize_
    {noimm8s} add eax, 0x3c
queen_at_1c64:
    mov word ptr [edx + _QueenList + 12], ax
    {disp32} jmp queen_at_2239
queen_at_1c70:
    movsx edx, word ptr [esp + 0x14]
    mov eax, dword ptr [esp + 0x14]
    mov ebx, dword ptr [_totalmoves]
    xor ah, ah
    shl edx, 5
    and al, 0x1f
    and ebx, 0x1f
    cwde
    dec word ptr [edx + _QueenList + 12]
    cmp ebx, eax
    {disp32} jne queen_at_1d4d
    movsx eax, si
    cmp eax, 2
    jge queen_at_1cfd
    cmp word ptr [edx + _QueenList + 12], 0
    jg queen_at_1ce8
    xor eax, eax
    mov word ptr [edx + _QueenList + 2], ax
    movsx eax, di
    imul eax, eax, 0x2b
    xor ebx, ebx
    mov word ptr [eax + _sprite + 27], bx
    add esi, 4
    mov word ptr [eax + _sprite + 25], bx
    {noimm8s} mov eax, 6
    mov word ptr [edx + _QueenList + 4], si
    call RandomSize_
    {noimm8s} add eax, 0x1e
    {disp32} jmp queen_at_1c64
queen_at_1ce8:
    movsx eax, word ptr [edx + _QueenList + 16]
    cmp eax, 5
    jge queen_at_1d36
    inc word ptr [edx + _QueenList + 16]
    jmp queen_at_1d36
queen_at_1cfd:
    cmp word ptr [edx + _QueenList + 12], 0
    jg queen_at_1d36
    movsx eax, word ptr [_nWaspCount]
    cmp eax, 0x64
    jge queen_at_1d2d
    {noimm8s} mov ecx, 6
    xor esi, esi
    mov word ptr [edx + _QueenList + 4], cx
    mov word ptr [edx + _QueenList + 2], si
    {disp32} jmp queen_at_2239
queen_at_1d2d:
    {noimm8s} mov word ptr [edx + _QueenList + 12], 0x7530
queen_at_1d36:
    movsx ebx, di
    movsx edx, cx
    mov eax, ebx
    call PlotCourseToSprite_
    movsx edx, si
    mov eax, ebx
    call SetQueenSpeed_
queen_at_1d4d:
    movsx edx, di
    mov eax, edx
    call MoveCreatureWithCaution_
    mov ebx, eax
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    jb queen_at_1dbd
    jbe queen_at_1d8f
    {noimm8s} cmp eax, 0xc000
    jne queen_at_1dbd
    movsx eax, si
    cmp eax, 2
    jne queen_at_1d8f
    {noimm8s} and ebx, 0x3fff
    movsx eax, cx
    cmp ebx, eax
    jne queen_at_1d8f
    {noimm8s} mov ebx, 5
    call DamageEnemy_
    jmp queen_at_1dbd
queen_at_1d8f:
    movsx ebx, di
    imul eax, ebx, 0x2b
    mov dx, word ptr [eax + _sprite + 23]
    mov word ptr [esp + 0x18], dx
    inc byte ptr [esp + 0x19]
    mov edx, dword ptr [esp + 0x18]
    and dh, 7
    mov word ptr [eax + _sprite + 23], dx
    movsx edx, si
    mov eax, ebx
    call SetQueenSpeed_
queen_at_1dbd:
    cmp word ptr [esp + 0x20], 0
    {disp32} je queen_at_2239
    movsx eax, cx
    cmp eax, -1
    {disp32} je queen_at_2239
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} jne queen_at_2239
    movsx eax, word ptr [esp + 0x14]
    shl eax, 5
    xor edx, edx
    mov word ptr [eax + _QueenList + 4], dx
    {noimm8s} mov ecx, 0x64
    mov word ptr [eax + _QueenList + 2], dx
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [eax + _QueenList + 12], cx
    mov word ptr [eax + _QueenList + 8], si
    movsx eax, di
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 27], dx
    mov word ptr [eax + _sprite + 25], dx
    {disp32} jmp queen_at_2239
queen_at_1e36:
    cmp word ptr [esp + 0x1c], 0
    je queen_at_1e6a
    movsx eax, word ptr [esp + 0x14]
    shl eax, 5
    cmp word ptr [eax + _QueenList + 16], 0
    jg queen_at_1e6a
    xor esi, esi
    {noimm8s} mov edi, 0xf
    mov word ptr [eax + _QueenList + 4], si
    mov word ptr [eax + _QueenList + 12], di
    {disp32} jmp queen_at_2239
queen_at_1e6a:
    mov eax, dword ptr [esp + 0xc]
    xor ah, ah
    and al, 0x80
    cwde
    test eax, eax
    {disp32} je queen_at_2239
    movsx eax, word ptr [esp + 0x14]
    mov dword ptr [esp + 8], eax
    shl eax, 5
    movsx ebx, cx
    mov cx, word ptr [eax + _QueenList + 16]
    movsx ebp, di
    dec ecx
    mov edx, ebx
    mov word ptr [eax + _QueenList + 16], cx
    mov eax, ebp
    call PlotCourseToSprite_
    test si, si
    jne queen_at_1ed5
    imul eax, ebp, 0x2b
    push 1
    {noimm8s} add ebx, 0x2710
    push ebx
    movsx eax, word ptr [eax + _sprite + 23]
    push eax
    {noimm8s} mov edx, 0xc
    xor ecx, ecx
    push -1
    xor ebx, ebx
    mov eax, ebp
    call BuildBullet_
    {disp32} jmp queen_at_2239
queen_at_1ed5:
    mov eax, dword ptr [esp + 8]
    xor edx, edx
    call BuildQueenEgg_
    {disp32} jmp queen_at_2239
queen_at_1ee5:
    cmp word ptr [esp + 0x1c], 0
    {disp32} je queen_at_2239
    movsx eax, word ptr [esp + 0x14]
    shl eax, 5
    xor ecx, ecx
    mov word ptr [eax + _QueenList + 4], cx
    mov word ptr [eax + _QueenList + 2], cx
    {disp32} jmp queen_at_2239
queen_at_1f0e:
    cmp word ptr [esp + 0x1c], 0
    {disp32} je queen_at_2239
    movsx eax, word ptr [esp + 0x20]
    cmp eax, 9
    {disp32} jne queen_at_201b
    movsx eax, word ptr [esp + 0x14]
    shl eax, 5
    mov cx, word ptr [eax + _QueenList + 12]
    dec ecx
    mov word ptr [eax + _QueenList + 12], cx
    test cx, cx
    {disp32} jg queen_at_2239
    movsx eax, di
    imul eax, eax, 0x2b
    {noimm8s} mov ebp, 3
    movsx esi, di
    xor edx, edx
    xor ecx, ecx
    mov word ptr [eax + _sprite + 12], dx
queen_at_1f61:
    {noimm8s} mov edx, 0x39
    {noimm8s} mov eax, 0x31
    xor ebx, ebx
    call GetSeqPicnum_
    movsx edx, ax
    mov eax, esi
    call BuildCreatureChunk_
    mov ebx, eax
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv ebp
    movsx eax, bx
    imul eax, eax, 0x2b
    {noimm8s} add edx, 0xc2d
    mov word ptr [eax + _sprite + 21], dx
    mov dh, 0x64
    mov byte ptr [eax + _sprite + 18], dh
    inc ecx
    mov byte ptr [eax + _sprite + 17], dh
    cmp ecx, 0x14
    jl queen_at_1f61
    {noimm8s} mov edx, 0x39
    {noimm8s} mov eax, 0x31
    xor ebx, ebx
    call GetSeqPicnum_
    movsx edx, ax
    mov eax, esi
    imul esi, esi, 0x2b
    call BuildCreatureChunk_
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 0xc36
    mov bl, 0x64
    mov word ptr [eax + _sprite + 21], dx
    mov byte ptr [eax + _sprite + 18], bl
    mov byte ptr [eax + _sprite + 17], bl
    movsx eax, word ptr [esi + _sprite + 33]
    mov ecx, dword ptr [esi + _sprite + 8]
    mov ebx, dword ptr [esi + _sprite + 4]
    push eax
    xor eax, eax
    mov edx, dword ptr [esi + _sprite]
    mov ax, word ptr [_StaticSound + 80]
    call PlayFXAtXYZ_
    movsx eax, word ptr [esp + 0x14]
    call BuildQueenHead_
queen_at_201b:
    movsx eax, word ptr [esp + 0x14]
    shl eax, 5
    inc word ptr [eax + _QueenList + 4]
    {disp32} jmp queen_at_2239
queen_at_202f:
    movsx eax, di
    imul eax, eax, 0x2b
    {noimm8s} and word ptr [eax + _sprite + 12], 0xfefe
    {disp32} jmp queen_at_2239
queen_at_2043:
    movsx eax, word ptr [_nRadialSpr]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    cmp eax, 0x79
    {disp32} je queen_at_2239
    movsx eax, di
    imul edx, eax, 0x2b
    mov dx, word ptr [edx + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    {disp32} je queen_at_2239
    call CheckRadialDamage_
    mov dword ptr [esp], eax
    test eax, eax
    {disp32} je queen_at_2239
queen_at_208b:
    movsx ecx, word ptr [esp + 0x14]
    shl ecx, 5
    cmp word ptr [ecx + _QueenList], 0
    {disp32} jle queen_at_2239
    mov eax, dword ptr [esp]
    mov dx, word ptr [ecx + _QueenList]
    sub edx, eax
    mov word ptr [ecx + _QueenList], dx
    test dx, dx
    {disp32} jg queen_at_21c6
    movsx eax, di
    imul eax, eax, 0x2b
    xor edx, edx
    mov bx, word ptr [ecx + _QueenList + 10]
    mov word ptr [eax + _sprite + 29], dx
    inc ebx
    mov word ptr [eax + _sprite + 27], dx
    mov word ptr [ecx + _QueenList + 10], bx
    mov word ptr [eax + _sprite + 25], dx
    mov edx, ebx
    cmp bx, 2
    jb queen_at_2102
    jbe queen_at_2161
    cmp bx, 3
    {disp32} je queen_at_2180
    {disp32} jmp queen_at_21b0
queen_at_2102:
    cmp bx, 1
    {disp32} jne queen_at_21b0
    {noimm8s} mov word ptr [ecx + _QueenList], 0xfa0
    xor edx, edx
    push 4
    mov dl, byte ptr [eax + _sprite + 17]
    push edx
    movsx edx, word ptr [eax + _sprite + 33]
    {noimm8s} mov edi, 7
    push edx
    mov edx, dword ptr [eax + _sprite + 8]
    xor ebx, ebx
    {noimm8s} sub edx, 0x1e00
    mov word ptr [ecx + _QueenList + 4], di
    push edx
    mov edx, dword ptr [eax + _sprite + 4]
    mov ecx, dword ptr [eax + _sprite]
    push edx
    {noimm8s} mov eax, 0xffffffff
    {noimm8s} mov edx, 0x24
    call BuildAnim_
    jmp queen_at_21b0
queen_at_2161:
    {noimm8s} mov ebx, 0xfa0
    {noimm8s} mov esi, 7
    mov word ptr [ecx + _QueenList], bx
    mov word ptr [ecx + _QueenList + 4], si
    call DestroyAllEggs_
    jmp queen_at_21b0
queen_at_2180:
    {noimm8s} mov esi, 8
    {noimm8s} mov eax, 5
    xor edi, edi
    mov word ptr [ecx + _QueenList + 4], si
    mov dx, word ptr [_nCreaturesLeft]
    mov word ptr [ecx + _QueenList], di
    dec edx
    mov word ptr [ecx + _QueenList + 12], ax
    mov word ptr [_nCreaturesLeft], dx
queen_at_21b0:
    movsx eax, word ptr [esp + 0x14]
    shl eax, 5
    xor ebx, ebx
    mov word ptr [eax + _QueenList + 2], bx
    {disp32} jmp queen_at_2239
queen_at_21c6:
    test si, si
    jle queen_at_2239
    {noimm8s} mov eax, 4
    call RandomSize_
    test eax, eax
    jne queen_at_2239
    {noimm8s} mov esi, 7
    xor edi, edi
    mov word ptr [ecx + _QueenList + 4], si
    mov word ptr [ecx + _QueenList + 2], di
    jmp queen_at_2239
queen_at_21f0:
    mov si, word ptr [_SeqOffsets + 98]
    movsx edx, dx
    movsx ebx, word ptr [eax + _QueenList + 2]
    mov eax, dword ptr [esp + 4]
    mov cx, word ptr [edx*4 + _ActionSeq]
    cwde
    add esi, ecx
    movsx ecx, word ptr [edx*4 + _ActionSeq + 2]
    movsx edx, si
    call PlotSequence_
    jmp queen_at_2239
queen_at_2222:
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 12281
    call DebugOut_
    add esp, 8
queen_at_2239:
    add esp, 0x24
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
