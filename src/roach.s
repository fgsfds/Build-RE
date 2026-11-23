# Reconstructed roach.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitRoachs_:
    push ebx
    push edx
    {noimm8s} mov edx, 0x64
    {noimm8s} mov ebx, 1
    mov word ptr [_RoachCount], dx
    mov word ptr [_RoachSprite], bx
    pop edx
    pop ebx
    ret
BuildRoach_:
    push esi
    push edi
    push ebp
    sub esp, 4
    push eax
    mov esi, edx
    mov ebp, ebx
    mov dword ptr [esp + 4], ecx
    mov dx, word ptr [_RoachCount]
    dec edx
    mov word ptr [_RoachCount], dx
    mov edi, edx
    test dx, dx
    {disp32} jl roach_at_0243
    movsx ebx, si
    cmp ebx, -1
    jne roach_at_0061
    movsx eax, word ptr [esp + 0x1c]
    {noimm8s} mov edx, 0x69
    call insertsprite_
    mov esi, eax
    jmp roach_at_00a7
roach_at_0061:
    mov eax, ebx
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 0x69
    call changespritestat_
    mov eax, dword ptr [ebx + _sprite + 4]
    mov dword ptr [esp + 4], eax
    mov ax, word ptr [ebx + _sprite + 33]
    movsx ecx, ax
    mov edx, ecx
    shl edx, 3
    add edx, ecx
    mov eax, dword ptr [ecx + edx*4 + _sector + 16]
    mov dword ptr [esp + 0x18], eax
    mov ax, word ptr [ebx + _sprite + 23]
    mov ebp, dword ptr [ebx + _sprite]
    mov dword ptr [esp + 0x20], eax
roach_at_00a7:
    test si, si
    jl roach_at_00b6
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl roach_at_00cc
roach_at_00b6:
    {noimm8s} mov ecx, 0x7c
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12832
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12840
    xor eax, eax
    call __assert_
roach_at_00cc:
    movsx edx, si
    imul edx, edx, 0x2b
    mov eax, dword ptr [esp + 4]
    mov dword ptr [edx + _sprite], ebp
    {noimm8s} mov ebx, 0x101
    mov dword ptr [edx + _sprite + 4], eax
    mov word ptr [edx + _sprite + 12], bx
    mov eax, dword ptr [esp + 0x18]
    mov dword ptr [edx + _sprite + 8], eax
    mov byte ptr [edx + _sprite + 14], 0xf4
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
    mov bl, 0x3c
    mov byte ptr [edx + _sprite + 15], al
    mov eax, dword ptr [esp + 0x20]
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
    mov ecx, dword ptr [esp]
    mov word ptr [edx + _sprite + 37], ax
    {noimm8s} mov eax, 3
    mov word ptr [edx + _sprite + 41], bx
    call GrabTimeSlot_
    test cx, cx
    je roach_at_01b2
    movsx eax, di
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _RoachList + 4], bx
    jmp roach_at_01c1
roach_at_01b2:
    movsx eax, di
    shl eax, 4
    {noimm8s} mov word ptr [eax + _RoachList + 4], 1
roach_at_01c1:
    movsx ecx, di
    mov ebx, ecx
    shl ebx, 4
    mov word ptr [ebx + _RoachList + 6], si
    movsx esi, si
    imul esi, esi, 0x2b
    {noimm8s} mov edx, 0xffffffff
    xor eax, eax
    {noimm8s} mov edi, 0x258
    mov word ptr [ebx + _RoachList + 2], ax
    {noimm8s} or ecx, 0x1c0000
    mov word ptr [ebx + _RoachList + 12], ax
    mov ax, word ptr [esi + _sprite + 37]
    mov word ptr [ebx + _RoachList + 8], dx
    dec eax
    mov edx, ecx
    cwde
    mov word ptr [ebx + _RoachList], di
    call AddRunRec_
    mov edx, ecx
    mov word ptr [esi + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov dx, word ptr [_nCreaturesLeft]
    mov word ptr [ebx + _RoachList + 10], ax
    inc edx
    mov eax, ecx
    mov word ptr [_nCreaturesLeft], dx
    jmp roach_at_0248
roach_at_0243:
    {noimm8s} mov eax, 0xffffffff
roach_at_0248:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
GoRoach_:
    push ebx
    push edx
    cwde
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 23]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    mov ebx, edx
    sar ebx, 1
    sar edx, 3
    sub ebx, edx
    mov dx, word ptr [eax + _sprite + 23]
    and dh, 7
    movsx edx, dx
    movsx edx, word ptr [edx*2 + _sintable]
    mov word ptr [eax + _sprite + 25], bx
    mov ebx, edx
    sar ebx, 1
    sar edx, 3
    sub ebx, edx
    mov word ptr [eax + _sprite + 27], bx
    pop edx
    pop ebx
    ret
    {load} mov eax, eax
roach_dispatch_02ac:
    .long roach_at_0432
roach_dispatch_02b0:
    .long roach_at_046e
roach_dispatch_02b4:
    .long roach_at_04df
roach_dispatch_02b8:
    .long roach_at_0638
roach_dispatch_02bc:
    .long roach_at_06f4
roach_dispatch_02c0:
    .long roach_at_06c8
FuncRoach_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    push eax
    push edx
    movsx edi, bx
    xor edx, edx
    mov di, word ptr [edi*8 + _RunData]
    mov dword ptr [esp + 0xc], edx
    test di, di
    jl roach_at_02eb
    movsx eax, di
    cmp eax, 0x64
    jl roach_at_0301
roach_at_02eb:
    {noimm8s} mov ecx, 0xfa
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12832
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12865
    xor eax, eax
    call __assert_
roach_at_0301:
    movsx esi, di
    shl esi, 4
    mov ax, word ptr [esi + _RoachList + 6]
    movsx ebp, ax
    imul ecx, ebp, 0x2b
    mov dword ptr [esp + 0x18], eax
    mov ax, word ptr [esi + _RoachList + 4]
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    {noimm8s} add ecx, OFFSET FLAT:_sprite
    {noimm8s} cmp eax, 0x80000
    jb roach_at_0360
    {disp32} jbe roach_at_0724
    {noimm8s} cmp eax, 0x90000
    {disp32} jb roach_at_086a
    {disp32} jbe roach_at_0836
    {noimm8s} cmp eax, 0xa0000
    {disp32} je roach_at_071a
    {disp32} jmp roach_at_086a
roach_at_0360:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne roach_at_086a
    mov eax, ebp
    call Gravity_
    movsx edx, word ptr [esi + _RoachList + 4]
    mov ax, word ptr [_SeqOffsets + 100]
    mov bx, word ptr [edx*4 + _ActionSeq]
    add eax, ebx
    mov dword ptr [esp + 0x1c], eax
    cwde
    movsx edx, word ptr [esi + _RoachList + 2]
    mov dword ptr [esp + 8], eax
    call GetSeqPicnum2_
    mov edx, dword ptr [esp + 8]
    mov word ptr [ecx + 0x15], ax
    mov eax, ebp
    movsx ebx, word ptr [esi + _RoachList + 2]
    call MoveSequence_
    mov dx, word ptr [esi + _RoachList + 2]
    mov eax, dword ptr [esp + 8]
    inc edx
    mov bx, word ptr [eax*2 + _SeqSize]
    mov word ptr [esi + _RoachList + 2], dx
    cmp dx, bx
    jl roach_at_03e6
    {noimm8s} mov edx, 1
    xor eax, eax
    mov dword ptr [esp + 0xc], edx
    mov word ptr [esi + _RoachList + 2], ax
roach_at_03e6:
    movsx edx, di
    movsx ebx, word ptr [esp + 0x1c]
    shl edx, 4
    movsx ebx, word ptr [ebx*2 + _SeqBase]
    movsx eax, word ptr [edx + _RoachList + 2]
    add ebx, eax
    mov bx, word ptr [ebx*2 + _FrameFlag]
    mov esi, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x14], ebx
    mov bx, word ptr [edx + _RoachList + 8]
    cmp si, 5
    {disp32} ja roach_at_0881
    xor esi, esi
    mov si, word ptr [esp + 0x10]
    jmp dword ptr cs:[esi*4 + roach_dispatch_02ac]
roach_at_0432:
    cmp eax, 1
    jne roach_at_0467
    mov cx, word ptr [edx + _RoachList + 12]
    dec ecx
    mov word ptr [edx + _RoachList + 12], cx
    test cx, cx
    jg roach_at_045e
    {noimm8s} mov eax, 6
    call RandomSize_
    mov word ptr [edx + _RoachList + 12], ax
    jmp roach_at_0467
roach_at_045e:
    xor eax, eax
    mov word ptr [edx + _RoachList + 2], ax
roach_at_0467:
    {noimm8s} mov eax, 0x32
    jmp roach_at_0473
roach_at_046e:
    {noimm8s} mov eax, 0x64
roach_at_0473:
    mov edx, edi
    xor dh, dh
    mov ecx, dword ptr [_totalmoves]
    and dl, 0xf
    and ecx, 0xf
    movsx edx, dx
    cmp edx, ecx
    {disp32} jne roach_at_0881
    test bx, bx
    {disp32} jge roach_at_0881
    movsx ecx, word ptr [esp + 0x18]
    movsx edx, ax
    mov eax, ecx
    call FindPlayer_
    mov edx, eax
    test ax, ax
    {disp32} jl roach_at_0881
    movsx eax, di
    {noimm8s} mov ebx, 2
    shl eax, 4
    xor esi, esi
    mov word ptr [eax + _RoachList + 4], bx
    mov word ptr [eax + _RoachList + 2], si
    mov word ptr [eax + _RoachList + 8], dx
    mov eax, ecx
    call GoRoach_
    {disp32} jmp roach_at_0881
roach_at_04df:
    mov eax, edi
    xor ah, ah
    mov edx, dword ptr [_totalmoves]
    and al, 0xf
    and edx, 0xf
    cwde
    cmp edx, eax
    jne roach_at_0509
    movsx esi, word ptr [esp + 0x18]
    movsx edx, bx
    mov eax, esi
    call PlotCourseToSprite_
    mov eax, esi
    call GoRoach_
roach_at_0509:
    movsx eax, word ptr [esp + 0x18]
    call MoveCreatureWithCaution_
    mov edx, eax
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb roach_at_05b4
    jbe roach_at_059b
    {noimm8s} cmp eax, 0xc000
    {disp32} jne roach_at_05b4
    {noimm8s} and edx, 0x3fff
    movsx eax, bx
    cmp edx, eax
    jne roach_at_059b
roach_at_053f:
    {noimm8s} mov eax, 2
    movsx esi, di
    call RandomSize_
    shl esi, 4
    inc eax
    mov word ptr [esi + _RoachList + 14], ax
    {noimm8s} mov word ptr [esi + _RoachList + 4], 3
    {noimm8s} mov word ptr [ecx + 0x1b], 0
    mov ax, word ptr [ecx + 0x1b]
    mov word ptr [ecx + 0x19], ax
    movsx eax, bx
    imul eax, eax, 0x2b
    mov ebp, dword ptr [ecx + 4]
    mov edx, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite]
    sub edx, ebp
    sub eax, dword ptr [ecx]
    call GetMyAngle_
    xor edx, edx
    mov word ptr [ecx + 0x17], ax
    mov word ptr [esi + _RoachList + 2], dx
    jmp roach_at_05d4
roach_at_059b:
    mov ax, word ptr [ecx + 0x17]
    inc ah
    and ah, 7
    mov word ptr [ecx + 0x17], ax
    movsx eax, word ptr [esp + 0x18]
    call GoRoach_
    jmp roach_at_05d4
roach_at_05b4:
    movsx edx, di
    shl edx, 4
    mov ax, word ptr [edx + _RoachList + 12]
    test ax, ax
    {disp32} je roach_at_053f
    mov esi, eax
    dec esi
    mov word ptr [edx + _RoachList + 12], si
roach_at_05d4:
    movsx eax, bx
    cmp eax, -1
    {disp32} je roach_at_0881
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} jne roach_at_0881
    movsx edx, di
    {noimm8s} mov ebx, 1
    shl edx, 4
    xor esi, esi
    mov word ptr [edx + _RoachList + 4], bx
    {noimm8s} mov edi, 0x64
    mov word ptr [edx + _RoachList + 2], si
    {noimm8s} mov eax, 0xffffffff
    mov word ptr [edx + _RoachList + 12], di
    mov word ptr [edx + _RoachList + 8], ax
    mov word ptr [ecx + 0x1b], si
    mov word ptr [ecx + 0x19], si
    {disp32} jmp roach_at_0881
roach_at_0638:
    cmp word ptr [esp + 0xc], 0
    je roach_at_068d
    mov bx, word ptr [edx + _RoachList + 14]
    dec ebx
    mov word ptr [edx + _RoachList + 14], bx
    test bx, bx
    {disp32} jg roach_at_0881
    {noimm8s} mov esi, 2
    movsx eax, word ptr [esp + 0x18]
    xor edi, edi
    mov word ptr [edx + _RoachList + 4], si
    call GoRoach_
    {noimm8s} mov eax, 7
    mov word ptr [edx + _RoachList + 2], di
    call RandomSize_
    mov word ptr [edx + _RoachList + 12], ax
    {disp32} jmp roach_at_0881
roach_at_068d:
    mov eax, dword ptr [esp + 0x14]
    xor ah, ah
    and al, 0x80
    cwde
    test eax, eax
    {disp32} je roach_at_0881
    movsx eax, bx
    push 1
    {noimm8s} add eax, 0x2710
    push eax
    movsx eax, word ptr [ecx + 0x17]
    {noimm8s} mov edx, 0xd
    push eax
    xor ebx, ebx
    xor ecx, ecx
    push -1
    movsx eax, word ptr [esp + 0x28]
    call BuildBullet_
    {disp32} jmp roach_at_0881
roach_at_06c8:
    cmp word ptr [esp + 0xc], 0
    {disp32} je roach_at_0881
    {noimm8s} mov eax, 6
    {noimm8s} mov word ptr [ecx + 0xc], 0
    xor ebx, ebx
    mov word ptr [edx + _RoachList + 4], ax
    mov word ptr [edx + _RoachList + 2], bx
    {disp32} jmp roach_at_0881
roach_at_06f4:
    cmp word ptr [esp + 0xc], 0
    {disp32} je roach_at_0881
    {noimm8s} mov esi, 2
    xor edi, edi
    mov word ptr [edx + _RoachList + 4], si
roach_at_070e:
    mov word ptr [edx + _RoachList + 2], di
    {disp32} jmp roach_at_0881
roach_at_071a:
    mov eax, ebp
    call CheckRadialDamage_
    mov dword ptr [esp], eax
roach_at_0724:
    cmp dword ptr [esp], 0
    {disp32} je roach_at_0881
    movsx edx, di
    shl edx, 4
    mov si, word ptr [edx + _RoachList]
    test si, si
    {disp32} jle roach_at_0881
    mov eax, dword ptr [esp]
    mov ebx, esi
    sub ebx, eax
    mov word ptr [edx + _RoachList], bx
    test bx, bx
    jg roach_at_07b0
    {noimm8s} mov word ptr [ecx + 0x1d], 0
    mov ax, word ptr [ecx + 0x1d]
    mov word ptr [ecx + 0x1b], ax
    xor edi, edi
    mov word ptr [ecx + 0x19], ax
    mov word ptr [edx + _RoachList], di
    {noimm8s} and word ptr [ecx + 0xc], 0xfefe
    mov bx, word ptr [_nCreaturesLeft]
    inc ebx
    movsx eax, word ptr [esp + 0x10]
    mov word ptr [_nCreaturesLeft], bx
    cmp eax, 5
    {disp32} jge roach_at_0881
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov ecx, 5
    call DropMagic_
    mov word ptr [edx + _RoachList + 4], cx
    {disp32} jmp roach_at_070e
roach_at_07b0:
    mov eax, dword ptr [esp + 4]
    test ax, ax
    {disp32} jl roach_at_0881
    movsx ebx, ax
    imul ebx, ebx, 0x2b
    movsx ebx, word ptr [ebx + _sprite + 35]
    {noimm8s} cmp ebx, 0xc7
    jge roach_at_07d9
    mov word ptr [edx + _RoachList + 8], ax
roach_at_07d9:
    cmp word ptr [esp + 0x10], 0
    jne roach_at_080b
    {noimm8s} mov ecx, 2
    movsx edx, di
    movsx eax, word ptr [esp + 0x18]
    shl edx, 4
    xor esi, esi
    mov word ptr [edx + _RoachList + 4], cx
    call GoRoach_
    mov word ptr [edx + _RoachList + 2], si
    {disp32} jmp roach_at_0881
roach_at_080b:
    {noimm8s} mov eax, 4
    call RandomSize_
    test eax, eax
    jne roach_at_0881
    movsx eax, di
    {noimm8s} mov edx, 4
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _RoachList + 4], dx
    mov word ptr [eax + _RoachList + 2], bx
    jmp roach_at_0881
roach_at_0836:
    movsx eax, word ptr [esp + 0x10]
    mov dx, word ptr [_SeqOffsets + 100]
    mov bx, word ptr [eax*4 + _ActionSeq]
    movsx ecx, word ptr [eax*4 + _ActionSeq + 2]
    add edx, ebx
    mov eax, dword ptr [esp + 4]
    movsx edx, dx
    cwde
    movsx ebx, word ptr [esi + _RoachList + 2]
    call PlotSequence_
    jmp roach_at_0881
roach_at_086a:
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 12892
    call DebugOut_
    add esp, 8
roach_at_0881:
    add esp, 0x20
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
