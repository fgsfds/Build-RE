# Reconstructed rat.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitRats_:
    push ebx
    push ecx
    push edx
    push esi
    {noimm8s} mov ebx, 0x270f
    xor edx, edx
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [_nRatCount], dx
    mov word ptr [_nMinChunk], bx
    mov word ptr [_nMaxChunk], cx
    {noimm8s} mov ecx, 0x7a
rat_at_002a:
    {noimm8s} mov eax, 0x19
    movsx edx, cx
    xor ebx, ebx
    call GetSeqPicnum_
    mov si, word ptr [_nMinChunk]
    mov edx, eax
    cmp ax, si
    jge rat_at_004d
    mov word ptr [_nMinChunk], ax
rat_at_004d:
    cmp dx, word ptr [_nMaxChunk]
    jle rat_at_005d
    mov word ptr [_nMaxChunk], dx
rat_at_005d:
    inc ecx
    {noimm8s} cmp ecx, 0x83
    jle rat_at_002a
    {noimm8s} mov edx, 0x78
    {noimm8s} mov eax, 0x19
    xor ebx, ebx
    call GetSeqPicnum_
    mov word ptr [_nPlayerPic], ax
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
SetRatVel_:
    push ebx
    push edx
    cwde
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 23]
    movsx ebx, dx
    {noimm8s} add ebx, 0x200
    and dh, 7
    {noimm8s} and ebx, 0x7ff
    movsx edx, dx
    movsx ebx, word ptr [ebx*2 + _sintable]
    movsx edx, word ptr [edx*2 + _sintable]
    sar ebx, 2
    sar edx, 2
    mov word ptr [eax + _sprite + 25], bx
    mov word ptr [eax + _sprite + 27], dx
    pop edx
    pop ebx
    ret
BuildRat_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov dword ptr [esp], edx
    mov dword ptr [esp + 4], ebx
    mov ebp, ecx
    movsx eax, word ptr [_nRatCount]
    cmp eax, 0x32
    jl rat_at_00f2
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp rat_at_02c8
rat_at_00f2:
    mov ax, word ptr [_nRatCount]
    mov edi, eax
    inc eax
    mov word ptr [_nRatCount], ax
    test si, si
    jl rat_at_0123
    movsx eax, si
    imul edx, eax, 0x2b
    mov dx, word ptr [edx + _sprite + 23]
    mov dword ptr [esp + 0x1c], edx
    {noimm8s} mov edx, 0x6c
    call changespritestat_
    jmp rat_at_0176
rat_at_0123:
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x6c
    call insertsprite_
    mov esi, eax
    test ax, ax
    jl rat_at_0141
    cwde
    {noimm8s} cmp eax, 0x1000
    jl rat_at_0157
rat_at_0141:
    {noimm8s} mov ecx, 0x8b
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 13456
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13462
    xor eax, eax
    call __assert_
rat_at_0157:
    movsx edx, si
    imul edx, edx, 0x2b
    mov eax, dword ptr [esp]
    mov dword ptr [edx + _sprite], eax
    mov dword ptr [edx + _sprite + 8], ebp
    mov eax, dword ptr [esp + 4]
    mov dword ptr [edx + _sprite + 4], eax
rat_at_0176:
    movsx edx, si
    imul edx, edx, 0x2b
    {noimm8s} mov ebx, 0x101
    mov ah, 0xf4
    mov word ptr [edx + _sprite + 12], bx
    mov byte ptr [edx + _sprite + 14], ah
    xor ch, ch
    movsx eax, word ptr [edx + _sprite + 33]
    mov byte ptr [edx + _sprite + 19], ch
    mov ebx, eax
    mov byte ptr [edx + _sprite + 20], ch
    shl ebx, 3
    {noimm8s} mov ecx, 1
    add ebx, eax
    mov word ptr [edx + _sprite + 21], cx
    mov al, byte ptr [eax + ebx*4 + _sector + 28]
    mov bl, 0x1e
    mov byte ptr [edx + _sprite + 15], al
    mov eax, dword ptr [esp + 0x1c]
    mov byte ptr [edx + _sprite + 16], bl
    mov bh, 0x32
    mov word ptr [edx + _sprite + 23], ax
    mov byte ptr [edx + _sprite + 17], bh
    xor eax, eax
    mov byte ptr [edx + _sprite + 18], bh
    mov word ptr [edx + _sprite + 27], ax
    mov word ptr [edx + _sprite + 25], ax
    mov word ptr [edx + _sprite + 29], ax
    call HeadRun_
    add eax, ecx
    xor ecx, ecx
    mov word ptr [edx + _sprite + 37], ax
    {noimm8s} mov eax, 0xffffffff
    mov word ptr [edx + _sprite + 39], cx
    mov word ptr [edx + _sprite + 41], ax
    cmp word ptr [esp + 0x1c], 0
    jge rat_at_0239
    movsx eax, di
    shl eax, 4
    {noimm8s} mov word ptr [eax + _RatList + 2], 4
    jmp rat_at_0248
rat_at_0239:
    movsx eax, di
    shl eax, 4
    {noimm8s} mov word ptr [eax + _RatList + 2], 2
rat_at_0248:
    movsx ecx, si
    imul ecx, ecx, 0x2b
    movsx edi, di
    mov ebx, edi
    shl ebx, 4
    xor eax, eax
    mov word ptr [ebx + _RatList], ax
    {noimm8s} mov edx, 0xffffffff
    mov word ptr [ebx + _RatList + 4], si
    {noimm8s} mov eax, 5
    mov word ptr [ebx + _RatList + 8], dx
    call RandomSize_
    mov word ptr [ebx + _RatList + 10], ax
    {noimm8s} mov eax, 3
    call RandomSize_
    mov word ptr [ebx + _RatList + 12], ax
    mov ax, word ptr [ecx + _sprite + 37]
    {noimm8s} or edi, 0x240000
    dec eax
    mov edx, edi
    cwde
    call AddRunRec_
    mov edx, edi
    mov word ptr [ecx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ebx + _RatList + 6], ax
    xor eax, eax
rat_at_02c8:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 8
FindFood_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    push eax
    movsx edx, ax
    imul edx, edx, 0x2b
    mov ax, word ptr [edx + _sprite + 33]
    movsx ecx, ax
    mov eax, ecx
    mov ebp, dword ptr [edx + _sprite]
    shl eax, 3
    mov ebx, ecx
    add eax, ecx
    mov edi, dword ptr [edx + _sprite + 4]
    mov edx, dword ptr [edx + _sprite + 8]
    mov esi, dword ptr [ebx + eax*4 + _sector + 12]
    add edx, esi
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dx, word ptr [_nChunkTotal]
    mov ebx, eax
    test dx, dx
    je rat_at_037b
    {noimm8s} mov eax, 7
    call RandomSize_
    xor edx, edx
    movsx esi, word ptr [_nChunkTotal]
    div esi
    movsx esi, dx
    add esi, esi
    movsx eax, word ptr [esi + _nChunkSprite]
    cmp eax, -1
    je rat_at_037b
    imul eax, eax, 0x2b
    {noimm8s} add eax, OFFSET FLAT:_sprite
    movsx edx, word ptr [eax + 0x21]
    push edx
    mov edx, dword ptr [eax + 8]
    push edx
    mov edx, dword ptr [eax + 4]
    push edx
    mov edx, dword ptr [eax]
    push edx
    mov eax, ebp
    mov edx, edi
    call cansee_
    test ax, ax
    je rat_at_037b
    mov ax, word ptr [esi + _nChunkSprite]
    {disp32} jmp rat_at_0403
rat_at_037b:
    cmp word ptr [_nBodyTotal], 0
    {disp32} je rat_at_03fe
    {noimm8s} mov eax, 7
    call RandomSize_
    xor edx, edx
    movsx ebx, word ptr [_nBodyTotal]
    div ebx
    lea esi, [edx + edx]
    movsx eax, word ptr [esi + _nBodySprite]
    cmp eax, -1
    je rat_at_03fe
    imul eax, eax, 0x2b
    {noimm8s} add eax, OFFSET FLAT:_sprite
    mov cx, word ptr [_nPlayerPic]
    cmp cx, word ptr [eax + 0x15]
    jne rat_at_03fe
    movsx edx, word ptr [eax + 0x21]
    mov ebx, dword ptr [eax + 8]
    mov ecx, dword ptr [eax + 4]
    push edx
    mov edx, dword ptr [eax]
    movsx eax, word ptr [esp + 4]
    imul eax, eax, 0x2b
    push ebx
    push ecx
    push edx
    mov edx, edi
    movsx ecx, word ptr [eax + _sprite + 33]
    mov ebx, dword ptr [eax + _sprite + 8]
    mov eax, ebp
    call cansee_
    test ax, ax
    je rat_at_03fe
    mov ax, word ptr [esi + _nBodySprite]
    jmp rat_at_0403
rat_at_03fe:
    {noimm8s} mov eax, 0xffffffff
rat_at_0403:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
rat_dispatch_0410:
    .long rat_at_073a
rat_dispatch_0414:
    .long rat_at_062b
rat_dispatch_0418:
    .long rat_at_054d
rat_dispatch_041c:
    .long rat_at_081b
rat_dispatch_0420:
    .long rat_at_08fb
FuncRat_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    push eax
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    movsx esi, ax
    shl esi, 4
    mov di, word ptr [esi + _RatList + 4]
    xor ecx, ecx
    movsx ebp, di
    mov dword ptr [esp + 8], ecx
    imul ecx, ebp, 0x2b
    mov dword ptr [esp + 0x10], eax
    mov ax, word ptr [esi + _RatList + 2]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x7f0000
    {noimm8s} add ecx, OFFSET FLAT:_sprite
    {noimm8s} cmp eax, 0x80000
    jb rat_at_049b
    {disp32} jbe rat_at_086b
    {noimm8s} cmp eax, 0x90000
    {disp32} jb rat_at_08e5
    {disp32} jbe rat_at_08af
    {noimm8s} cmp eax, 0xa0000
    {disp32} je rat_at_0862
    {disp32} jmp rat_at_08e5
rat_at_049b:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne rat_at_08e5
    movsx edx, word ptr [esp + 0xc]
    mov ax, word ptr [_SeqOffsets + 154]
    add ax, word ptr [edx*4 + _ActionSeq]
    cwde
    movsx edx, word ptr [esi + _RatList]
    mov dword ptr [esp + 4], eax
    call GetSeqPicnum2_
    mov edx, dword ptr [esp + 4]
    mov word ptr [ecx + 0x15], ax
    mov eax, ebp
    movsx ebx, word ptr [esi + _RatList]
    call MoveSequence_
    mov dx, word ptr [esi + _RatList]
    mov eax, dword ptr [esp + 4]
    inc edx
    mov bx, word ptr [eax*2 + _SeqSize]
    mov word ptr [esi + _RatList], dx
    cmp dx, bx
    jl rat_at_0512
    {noimm8s} mov edx, 1
    xor eax, eax
    mov dword ptr [esp + 8], edx
    mov word ptr [esi + _RatList], ax
rat_at_0512:
    movsx edx, word ptr [esp + 0x10]
    shl edx, 4
    mov ax, word ptr [edx + _RatList + 8]
    movsx ebx, di
    mov dword ptr [esp + 0x14], eax
    mov eax, ebx
    mov esi, dword ptr [esp + 0xc]
    call Gravity_
    cmp si, 4
    {disp32} ja rat_at_08fb
    xor eax, eax
    mov ax, si
    imul esi, ebx, 0x2b
    jmp dword ptr cs:[eax*4 + rat_dispatch_0410]
rat_at_054d:
    movsx edx, word ptr [ecx + 0x19]
    movsx eax, word ptr [ecx + 0x1b]
    or edx, eax
    movsx eax, word ptr [ecx + 0x1d]
    or eax, edx
    je rat_at_0566
    mov eax, ebx
    call MoveCreature_
rat_at_0566:
    movsx edx, word ptr [esp + 0x10]
    shl edx, 4
    mov bx, word ptr [edx + _RatList + 10]
    dec ebx
    mov word ptr [edx + _RatList + 10], bx
    test bx, bx
    {disp32} jg rat_at_08fb
    movsx ebx, di
    mov eax, ebx
    call FindFood_
    mov esi, eax
    mov word ptr [edx + _RatList + 8], ax
    cwde
    cmp eax, -1
    jle rat_at_05e1
rat_at_059f:
    movsx ebx, di
    movsx edx, si
    mov eax, ebx
    call PlotCourseToSprite_
    mov eax, ebx
    call SetRatVel_
    movsx eax, word ptr [esp + 0x10]
    {noimm8s} mov esi, 1
    shl eax, 4
    {noimm8s} mov edi, 0x384
    mov word ptr [eax + _RatList + 2], si
    xor edx, edx
    mov word ptr [eax + _RatList + 12], di
    mov word ptr [eax + _RatList], dx
    {disp32} jmp rat_at_08fb
rat_at_05e1:
    {noimm8s} mov eax, 6
    call RandomSize_
    mov word ptr [edx + _RatList + 10], ax
    movsx edx, word ptr [ecx + 0x19]
    movsx eax, word ptr [ecx + 0x1b]
    or eax, edx
    jne rat_at_0618
    {noimm8s} mov eax, 0xb
    call RandomSize_
    mov word ptr [ecx + 0x17], ax
    mov eax, ebx
    call SetRatVel_
    {disp32} jmp rat_at_08fb
rat_at_0618:
    {noimm8s} mov word ptr [ecx + 0x1b], 0
    mov ax, word ptr [ecx + 0x1b]
    mov word ptr [ecx + 0x19], ax
    {disp32} jmp rat_at_08fb
rat_at_062b:
    mov ax, word ptr [edx + _RatList + 12]
    dec eax
    mov word ptr [edx + _RatList + 12], ax
    test ax, ax
    jg rat_at_066e
    {noimm8s} mov ecx, 2
    xor eax, eax
    mov word ptr [edx + _RatList + 2], cx
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [edx + _RatList], ax
    mov word ptr [esi + _sprite + 27], ax
    mov word ptr [edx + _RatList + 8], bx
    mov word ptr [esi + _sprite + 25], ax
rat_at_066e:
    movsx ebx, word ptr [esp + 0x14]
    imul ebx, ebx, 0x2b
    movsx edx, di
    mov eax, edx
    imul edx, edx, 0x2b
    call MoveCreature_
    mov ecx, dword ptr [ebx + _sprite]
    mov eax, dword ptr [edx + _sprite]
    sub eax, ecx
    test eax, eax
    jns rat_at_0697
    neg eax
rat_at_0697:
    mov ecx, eax
    mov esi, dword ptr [ebx + _sprite + 4]
    mov eax, dword ptr [edx + _sprite + 4]
    sub eax, esi
    test eax, eax
    jns rat_at_06ad
    neg eax
rat_at_06ad:
    cmp ecx, 0x32
    jge rat_at_06f3
    cmp eax, 0x32
    jge rat_at_06f3
    movsx ebx, word ptr [esp + 0x10]
    shl ebx, 4
    xor ecx, ecx
    mov word ptr [ebx + _RatList + 2], cx
    {noimm8s} mov eax, 3
    mov word ptr [ebx + _RatList], cx
    call RandomSize_
    mov word ptr [edx + _sprite + 27], cx
    mov word ptr [ebx + _RatList + 12], ax
    mov word ptr [edx + _sprite + 25], cx
    {disp32} jmp rat_at_08fb
rat_at_06f3:
    movsx ebx, word ptr [esp + 0x10]
    shl ebx, 4
    mov si, word ptr [ebx + _RatList + 10]
    dec esi
    mov word ptr [ebx + _RatList + 10], si
    test si, si
    {disp32} jge rat_at_08fb
    movsx ecx, di
    movsx edx, word ptr [esp + 0x14]
    mov eax, ecx
    call PlotCourseToSprite_
    mov eax, ecx
    {noimm8s} mov edx, 0x20
    call SetRatVel_
    mov word ptr [ebx + _RatList + 10], dx
    {disp32} jmp rat_at_08fb
rat_at_073a:
    mov ax, word ptr [edx + _RatList + 10]
    dec eax
    mov word ptr [edx + _RatList + 10], ax
    test ax, ax
    {disp32} jg rat_at_08fb
    movsx esi, word ptr [esp + 0x14]
    imul esi, esi, 0x2b
    mov eax, dword ptr [ecx]
    sub eax, dword ptr [esi + _sprite]
    test eax, eax
    jns rat_at_0768
    neg eax
rat_at_0768:
    mov ebp, eax
    mov eax, dword ptr [ecx + 4]
    sub eax, dword ptr [esi + _sprite + 4]
    test eax, eax
    jns rat_at_0779
    neg eax
rat_at_0779:
    cmp ebp, 0x32
    jg rat_at_0783
    cmp eax, 0x32
    jle rat_at_07c5
rat_at_0783:
    movsx eax, word ptr [esp + 0x10]
    {noimm8s} mov ebx, 2
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _RatList + 2], bx
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [eax + _RatList], cx
    mov word ptr [eax + _RatList + 8], si
    movsx eax, di
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 27], cx
    mov word ptr [eax + _sprite + 25], cx
    {disp32} jmp rat_at_08fb
rat_at_07c5:
    xor byte ptr [edx + _RatList], 1
    {noimm8s} mov eax, 5
    call RandomSize_
    {noimm8s} add eax, 4
    mov word ptr [edx + _RatList + 10], ax
    mov ax, word ptr [edx + _RatList + 12]
    dec eax
    mov word ptr [edx + _RatList + 12], ax
    test ax, ax
    {disp32} jg rat_at_08fb
    mov eax, ebx
    call FindFood_
    movsx ebx, ax
    mov esi, eax
    cmp ebx, -1
    {disp32} je rat_at_08fb
    mov word ptr [edx + _RatList + 8], ax
    {disp32} jmp rat_at_059f
rat_at_081b:
    cmp word ptr [esp + 8], 0
    {disp32} je rat_at_08fb
    movsx eax, word ptr [esi + _sprite + 31]
    call DoSubRunRec_
    mov ax, word ptr [esi + _sprite + 37]
    dec eax
    cwde
    call FreeRun_
    movsx eax, word ptr [edx + _RatList + 6]
    call SubRunRec_
    {noimm8s} mov word ptr [esi + _sprite + 12], 0x8000
    mov eax, ebx
    call mydeletesprite_
    {disp32} jmp rat_at_08fb
rat_at_0862:
    mov eax, ebp
    call CheckRadialDamage_
    mov edx, eax
rat_at_086b:
    test edx, edx
    {disp32} je rat_at_08fb
    movsx edx, di
    imul edx, edx, 0x2b
    xor eax, eax
    {noimm8s} mov ebx, 3
    mov word ptr [edx + _sprite + 12], ax
    movsx eax, word ptr [esp + 0x10]
    xor ecx, ecx
    shl eax, 4
    mov word ptr [edx + _sprite + 27], cx
    mov word ptr [eax + _RatList + 2], bx
    mov word ptr [edx + _sprite + 25], cx
    mov word ptr [eax + _RatList], cx
    jmp rat_at_08fb
rat_at_08af:
    movsx eax, word ptr [esp + 0xc]
    mov dx, word ptr [_SeqOffsets + 154]
    movsx ebx, word ptr [esi + _RatList]
    mov di, word ptr [eax*4 + _ActionSeq]
    mov ax, word ptr [eax*4 + _ActionSeq + 2]
    add edx, edi
    movsx ecx, ax
    mov eax, dword ptr [esp]
    movsx edx, dx
    cwde
    call PlotSequence_
    jmp rat_at_08fb
rat_at_08e5:
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 13487
    call DebugOut_
    add esp, 8
rat_at_08fb:
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
