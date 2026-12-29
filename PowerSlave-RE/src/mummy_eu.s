# Reconstructed mummy.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitMummy_:
    push edx
    xor edx, edx
    mov word ptr [_MummyCount], dx
    pop edx
    ret
BuildMummy_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov ebp, edx
    mov dword ptr [esp], ebx
    mov edi, ecx
    movsx eax, word ptr [_MummyCount]
    {noimm8s} cmp eax, 0x96
    jl mummy_at_0033
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp mummy_at_0209
mummy_at_0033:
    mov bx, word ptr [_MummyCount]
    mov dword ptr [esp + 4], ebx
    inc ebx
    movsx eax, si
    mov word ptr [_MummyCount], bx
    cmp eax, -1
    je mummy_at_007d
    imul ebx, eax, 0x2b
    {noimm8s} mov edx, 0x66
    mov ebp, dword ptr [ebx + _sprite]
    mov ecx, dword ptr [ebx + _sprite + 4]
    mov edi, dword ptr [ebx + _sprite + 8]
    mov dword ptr [esp], ecx
    mov bx, word ptr [ebx + _sprite + 23]
    call changespritestat_
    mov dword ptr [esp + 0x1c], ebx
    jmp mummy_at_008e
mummy_at_007d:
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x66
    call insertsprite_
    mov esi, eax
mummy_at_008e:
    test si, si
    jl mummy_at_009d
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl mummy_at_00b3
mummy_at_009d:
    {noimm8s} mov ecx, 0x5b
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 4612
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 4620
    xor eax, eax
    call __assert_
mummy_at_00b3:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    mov eax, dword ptr [esp]
    mov dword ptr [ebx + _sprite], ebp
    mov dword ptr [ebx + _sprite + 4], eax
    {noimm8s} mov edx, 0x101
    mov dword ptr [ebx + _sprite + 8], edi
    mov word ptr [ebx + _sprite + 12], dx
    mov ah, 0xf4
    mov dl, 0x20
    mov byte ptr [ebx + _sprite + 14], ah
    xor edi, edi
    mov byte ptr [ebx + _sprite + 16], dl
    mov word ptr [ebx + _sprite + 25], di
    mov word ptr [ebx + _sprite + 27], di
    movsx eax, word ptr [ebx + _sprite + 33]
    mov word ptr [ebx + _sprite + 29], di
    mov ecx, eax
    mov dh, 0x2a
    shl ecx, 3
    mov byte ptr [ebx + _sprite + 17], dh
    add ecx, eax
    mov byte ptr [ebx + _sprite + 18], dh
    mov al, byte ptr [eax + ecx*4 + _sector + 28]
    xor ch, ch
    mov byte ptr [ebx + _sprite + 15], al
    mov byte ptr [ebx + _sprite + 19], ch
    mov eax, dword ptr [esp + 0x1c]
    mov byte ptr [ebx + _sprite + 20], ch
    {noimm8s} mov ecx, 1
    mov word ptr [ebx + _sprite + 23], ax
    mov word ptr [ebx + _sprite + 21], cx
    call HeadRun_
    add eax, ecx
    mov word ptr [ebx + _sprite + 39], di
    {noimm8s} mov edi, 0xffffffff
    mov word ptr [ebx + _sprite + 37], ax
    {noimm8s} mov eax, 3
    mov word ptr [ebx + _sprite + 41], di
    call GrabTimeSlot_
    movsx eax, word ptr [esp + 4]
    mov ecx, eax
    xor edx, edx
    shl ecx, 4
    {noimm8s} mov edi, 0x280
    mov word ptr [ecx + _MummyList + 4], dx
    mov word ptr [ecx + _MummyList], di
    mov word ptr [ecx + _MummyList + 2], dx
    mov word ptr [ecx + _MummyList + 6], si
    {noimm8s} mov word ptr [ecx + _MummyList + 8], 0xffff
    mov esi, dword ptr [esp + 4]
    xor edi, edi
    mov word ptr [ecx + _MummyList + 10], si
    mov esi, eax
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or esi, 0xe0000
    dec eax
    mov edx, esi
    cwde
    mov word ptr [ecx + _MummyList + 12], di
    call AddRunRec_
    mov edx, esi
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov dx, word ptr [_nCreaturesLeft]
    mov word ptr [ecx + _MummyList + 14], ax
    inc edx
    mov eax, esi
    mov word ptr [_nCreaturesLeft], dx
mummy_at_0209:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 8
CheckMummyRevive_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 8
    push eax
    cwde
    shl eax, 4
    mov ax, word ptr [eax + _MummyList + 6]
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov edi, OFFSET FLAT:_sprite
    {noimm8s} mov ebx, OFFSET FLAT:_MummyList
    xor edx, edx
    xor ebp, ebp
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 8], ebx
    add edi, eax
    {disp32} jmp mummy_at_0310
mummy_at_0248:
    movsx eax, word ptr [esp]
    cmp eax, ecx
    {disp32} je mummy_at_02f9
    mov esi, dword ptr [esp + 8]
    movsx esi, word ptr [esi + 6]
    imul esi, esi, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_sprite
    movsx eax, word ptr [esi + 0x23]
    cmp eax, 0x66
    {disp32} jne mummy_at_02f9
    mov eax, dword ptr [esp + 8]
    movsx eax, word ptr [eax + 4]
    cmp eax, 5
    {disp32} jne mummy_at_02f9
    mov eax, dword ptr [esi]
    sub eax, dword ptr [edi]
    test eax, eax
    jns mummy_at_028d
    neg eax
mummy_at_028d:
    mov edx, eax
    mov ebx, dword ptr [edi + 4]
    mov eax, dword ptr [esi + 4]
    sub eax, ebx
    sar edx, 8
    test eax, eax
    jns mummy_at_02a0
    neg eax
mummy_at_02a0:
    sar eax, 8
    cmp edx, 0x14
    jg mummy_at_02f9
    cmp eax, 0x14
    jg mummy_at_02f9
    movsx eax, word ptr [esi + 0x21]
    push eax
    mov eax, dword ptr [esi + 8]
    {noimm8s} sub eax, 0x2000
    mov ecx, dword ptr [esi + 4]
    push eax
    mov ebx, dword ptr [edi + 8]
    mov edx, dword ptr [edi + 4]
    push ecx
    mov eax, dword ptr [esi]
    {noimm8s} sub ebx, 0x2000
    push eax
    movsx ecx, word ptr [edi + 0x21]
    mov eax, dword ptr [edi]
    call cansee_
    test ax, ax
    je mummy_at_02f9
    {noimm8s} mov edx, 6
    {noimm8s} mov word ptr [esi + 0xc], 0
    xor ebx, ebx
    mov word ptr [ebp + _MummyList + 4], dx
    mov word ptr [ebp + _MummyList + 2], bx
mummy_at_02f9:
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 8]
    add ebp, 0x10
    inc edx
    add ebx, 0x10
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 8], ebx
mummy_at_0310:
    mov ecx, dword ptr [esp + 4]
    movsx eax, word ptr [_MummyCount]
    cmp eax, ecx
    {disp32} jg mummy_at_0248
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
mummy_dispatch_0330:
    .long mummy_at_053b
mummy_dispatch_0334:
    .long mummy_at_05ec
mummy_dispatch_0338:
    .long mummy_at_085c
mummy_dispatch_033c:
    .long mummy_at_08c0
mummy_dispatch_0340:
    .long mummy_at_097b
mummy_dispatch_0344:
    .long mummy_at_099e
mummy_dispatch_0348:
    .long mummy_at_09ac
mummy_dispatch_034c:
    .long mummy_at_09e8
FuncMummy_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x24
    push eax
    push edx
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    mov dword ptr [esp + 0x14], eax
    test ax, ax
    jl mummy_at_0375
    cwde
    {noimm8s} cmp eax, 0x96
    jl mummy_at_038b
mummy_at_0375:
    {noimm8s} mov ecx, 0xc9
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 4612
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 4645
    xor eax, eax
    call __assert_
mummy_at_038b:
    movsx ecx, word ptr [esp + 0x14]
    {noimm8s} mov eax, OFFSET FLAT:_MummyList
    shl ecx, 4
    add eax, ecx
    add eax, 8
    call UpdateEnemy_
    mov dword ptr [esp + 0x10], eax
    mov ax, word ptr [ecx + _MummyList + 6]
    movsx edi, ax
    imul esi, edi, 0x2b
    mov dword ptr [esp + 0x28], eax
    mov ax, word ptr [ecx + _MummyList + 4]
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    {noimm8s} add esi, OFFSET FLAT:_sprite
    {noimm8s} cmp eax, 0x80000
    jb mummy_at_03ff
    {disp32} jbe mummy_at_0a63
    {noimm8s} cmp eax, 0x90000
    {disp32} jb mummy_at_0b60
    {disp32} jbe mummy_at_0b26
    {noimm8s} cmp eax, 0xa0000
    {disp32} je mummy_at_0a4b
    {disp32} jmp mummy_at_0b60
mummy_at_03ff:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne mummy_at_0b60
    mov eax, edi
    call Gravity_
    movsx ebx, word ptr [ecx + _MummyList + 4]
    mov ax, word ptr [_SeqOffsets + 20]
    add ax, word ptr [ebx*4 + _ActionSeq]
    movsx ebp, ax
    {disp8} lea eax, [ebp + ebp]
    movsx edx, word ptr [ecx + _MummyList + 2]
    mov dword ptr [esp + 8], eax
    mov eax, ebp
    call GetSeqPicnum2_
    mov word ptr [esi + 0x15], ax
    mov eax, dword ptr [esp + 8]
    movsx eax, word ptr [eax + _SeqBase]
    movsx ebx, word ptr [ecx + _MummyList + 2]
    add eax, ebx
    mov ax, word ptr [eax*2 + _FrameFlag]
    mov edx, ebp
    mov dword ptr [esp + 0x20], eax
    mov eax, edi
    call MoveSequence_
    mov bx, word ptr [ecx + _MummyList + 2]
    mov edx, dword ptr [esp + 8]
    inc ebx
    mov di, word ptr [edx + _SeqSize]
    mov word ptr [ecx + _MummyList + 2], bx
    cmp bx, di
    jl mummy_at_049b
    xor eax, eax
    mov word ptr [ecx + _MummyList + 2], ax
    {noimm8s} mov ecx, 1
    jmp mummy_at_049d
mummy_at_049b:
    xor ecx, ecx
mummy_at_049d:
    movsx eax, word ptr [esp + 0x10]
    cmp eax, -1
    je mummy_at_04e6
    movsx edx, word ptr [esp + 0x24]
    cmp edx, 4
    jge mummy_at_04e6
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 12]
    test dx, dx
    jne mummy_at_04e6
    cmp word ptr [esp + 0x24], 0
    je mummy_at_04e6
    movsx eax, word ptr [esp + 0x14]
    shl eax, 4
    mov word ptr [eax + _MummyList + 4], dx
    mov word ptr [eax + _MummyList + 2], dx
    mov word ptr [esi + 0x1b], dx
    mov word ptr [esi + 0x19], dx
mummy_at_04e6:
    movsx ebp, word ptr [esp + 0x14]
    movsx edi, word ptr [esp + 0x28]
    mov ebx, ebp
    mov eax, edi
    shl ebx, 4
    call MoveCreatureWithCaution_
    mov dx, word ptr [ebx + _MummyList + 4]
    mov dword ptr [esp + 0xc], eax
    mov dword ptr [esp + 0x1c], edx
    cmp dx, 7
    {disp32} ja mummy_at_0b77
    xor edx, edx
    mov dx, word ptr [esp + 0x1c]
    shl edx, 2
    mov dword ptr [esp + 8], edx
    mov edx, dword ptr [esp + 0x20]
    xor dh, dh
    and dl, 0x80
    mov dword ptr [esp + 0x18], edx
    mov edx, dword ptr [esp + 8]
    jmp dword ptr cs:[edx + mummy_dispatch_0330]
mummy_at_053b:
    mov ax, word ptr [ebx + _MummyList + 10]
    xor ah, ah
    and al, 0x1f
    movsx edx, ax
    mov eax, dword ptr [_totalmoves]
    and eax, 0x1f
    cmp edx, eax
    {disp32} jne mummy_at_0b77
    mov eax, dword ptr [esp + 0x10]
    {noimm8s} mov word ptr [esi + 0xc], 0x101
    test ax, ax
    {disp32} jge mummy_at_0b77
    {noimm8s} mov edx, 0x64
    mov eax, edi
    call FindPlayer_
    mov ecx, eax
    test ax, ax
    {disp32} jl mummy_at_0b77
    xor eax, eax
    mov edx, edi
    mov ax, word ptr [_StaticSound + 14]
    xor edi, edi
    call D3PlayFX_
    mov word ptr [ebx + _MummyList + 2], di
    {noimm8s} mov edx, 1
    mov word ptr [ebx + _MummyList + 8], cx
    mov word ptr [ebx + _MummyList + 4], dx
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
    {noimm8s} mov word ptr [ebx + _MummyList + 12], 0x5a
    {disp32} jmp mummy_at_0b77
mummy_at_05ec:
    mov cx, word ptr [ebx + _MummyList + 12]
    test cx, cx
    jle mummy_at_0602
    mov edi, ecx
    dec edi
    mov word ptr [ebx + _MummyList + 12], di
mummy_at_0602:
    movsx edi, word ptr [esp + 0x14]
    shl edi, 4
    mov ax, word ptr [edi + _MummyList + 10]
    xor ah, ah
    mov edx, dword ptr [_totalmoves]
    and al, 0x1f
    and edx, 0x1f
    cwde
    cmp edx, eax
    {disp32} jne mummy_at_06bf
    movsx ecx, word ptr [esp + 0x10]
    movsx ebp, word ptr [esp + 0x28]
    mov edx, ecx
    mov eax, ebp
    {noimm8s} mov word ptr [esi + 0xc], 0x101
    call PlotCourseToSprite_
    movsx eax, word ptr [edi + _MummyList + 4]
    cmp eax, 1
    jne mummy_at_06bf
    call RandomBit_
    test eax, eax
    je mummy_at_06bf
    imul ebx, ecx, 0x2b
    movsx eax, word ptr [ebx + _sprite + 33]
    push eax
    mov eax, ecx
    call GetSpriteHeight_
    mov edx, dword ptr [ebx + _sprite + 8]
    sub edx, eax
    push edx
    mov ecx, dword ptr [ebx + _sprite + 4]
    push ecx
    mov eax, dword ptr [ebx + _sprite]
    push eax
    mov eax, ebp
    movsx ecx, word ptr [esi + 0x21]
    call GetSpriteHeight_
    mov ebx, dword ptr [esi + 8]
    mov edx, dword ptr [esi + 4]
    sub ebx, eax
    mov eax, dword ptr [esi]
    call cansee_
    test ax, ax
    je mummy_at_06bf
    {noimm8s} mov ebx, 3
    xor ecx, ecx
    mov word ptr [edi + _MummyList + 4], bx
    mov word ptr [edi + _MummyList + 2], cx
    mov word ptr [esi + 0x1b], cx
    mov word ptr [esi + 0x19], cx
    {disp32} jmp mummy_at_0b77
mummy_at_06bf:
    movsx eax, word ptr [esp + 0x14]
    shl eax, 4
    cmp word ptr [eax + _MummyList + 2], 0
    jne mummy_at_0703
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
    mov word ptr [esi + 0x1b], ax
mummy_at_0703:
    cmp word ptr [esi + 0x19], 0
    jne mummy_at_0715
    cmp word ptr [esi + 0x1b], 0
    {disp32} je mummy_at_0773
mummy_at_0715:
    mov di, word ptr [esi + 0x19]
    test di, di
    jle mummy_at_0731
    mov ebx, edi
    {noimm8s} sub ebx, 0x400
    mov word ptr [esi + 0x19], bx
    test bx, bx
    jge mummy_at_0744
    jmp mummy_at_073e
mummy_at_0731:
    jge mummy_at_0744
    add byte ptr [esi + 0x1a], 4
    cmp word ptr [esi + 0x19], 0
    jle mummy_at_0744
mummy_at_073e:
    {noimm8s} mov word ptr [esi + 0x19], 0
mummy_at_0744:
    mov di, word ptr [esi + 0x1b]
    test di, di
    jle mummy_at_0760
    mov ebx, edi
    {noimm8s} sub ebx, 0x400
    mov word ptr [esi + 0x1b], bx
    test bx, bx
    jge mummy_at_0773
    jmp mummy_at_076d
mummy_at_0760:
    jge mummy_at_0773
    add byte ptr [esi + 0x1c], 4
    cmp word ptr [esi + 0x1b], 0
    jle mummy_at_0773
mummy_at_076d:
    {noimm8s} mov word ptr [esi + 0x1b], 0
mummy_at_0773:
    mov edx, dword ptr [esp + 0xc]
    test edx, edx
    {disp32} je mummy_at_0b77
    mov eax, edx
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb mummy_at_0b77
    jbe mummy_at_080e
    {noimm8s} cmp eax, 0xc000
    {disp32} jne mummy_at_0b77
    movsx eax, word ptr [esp + 0x10]
    {noimm8s} and edx, 0x3fff
    cmp edx, eax
    {disp32} jne mummy_at_0b77
    imul eax, eax, 0x2b
    mov ecx, dword ptr [esi + 4]
    mov edi, dword ptr [esi]
    mov edx, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite]
    sub edx, ecx
    sub eax, edi
    call getangle_
    movsx ebx, word ptr [esi + 0x17]
    mov edx, eax
    mov eax, ebx
    call AngleDiff_
    cmp eax, 0x40
    {disp32} jge mummy_at_0b77
    movsx eax, word ptr [esp + 0x14]
    {noimm8s} mov edi, 2
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _MummyList + 4], di
    mov word ptr [eax + _MummyList + 2], dx
    mov word ptr [esi + 0x1b], dx
    mov word ptr [esi + 0x19], dx
    {disp32} jmp mummy_at_0b77
mummy_at_080e:
    mov bx, word ptr [esi + 0x17]
    call RandomWord_
    and ah, 3
    add ah, 4
    add ebx, eax
    and bh, 7
    movsx eax, bx
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    mov word ptr [esi + 0x17], bx
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    and bh, 7
    mov word ptr [esi + 0x19], ax
    movsx eax, bx
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    mov word ptr [esi + 0x1b], ax
    {disp32} jmp mummy_at_0b77
mummy_at_085c:
    movsx ecx, word ptr [esp + 0x10]
    cmp ecx, -1
    je mummy_at_08a1
    mov edx, ecx
    mov eax, edi
    call PlotCourseToSprite_
    {noimm8s} cmp eax, 0x400
    jge mummy_at_0896
    movsx eax, word ptr [esp + 0x18]
    test eax, eax
    {disp32} je mummy_at_0b77
    {noimm8s} mov ebx, 5
    mov edx, edi
    mov eax, ecx
    call DamageEnemy_
    {disp32} jmp mummy_at_0b77
mummy_at_0896:
    {noimm8s} mov word ptr [ebx + _MummyList + 4], 1
    jmp mummy_at_08aa
mummy_at_08a1:
    xor edi, edi
    mov word ptr [ebx + _MummyList + 4], di
mummy_at_08aa:
    movsx eax, word ptr [esp + 0x14]
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _MummyList + 2], dx
    {disp32} jmp mummy_at_0b77
mummy_at_08c0:
    test cx, cx
    je mummy_at_08f2
    xor eax, eax
    mov word ptr [ebx + _MummyList + 2], ax
    {noimm8s} mov ecx, 0x64
    mov word ptr [ebx + _MummyList + 4], ax
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [ebx + _MummyList + 12], cx
    mov word ptr [ebx + _MummyList + 8], si
    {disp32} jmp mummy_at_0b77
mummy_at_08f2:
    movsx eax, word ptr [esp + 0x18]
    test eax, eax
    {disp32} je mummy_at_0b77
    {noimm8s} mov edx, 0x64
    mov eax, edi
    call SetQuake_
    mov ax, word ptr [esi + 0x17]
    movsx esi, word ptr [esp + 0x10]
    push 1
    lea edx, [esi + 0x2710]
    push edx
    cwde
    push eax
    xor ecx, ecx
    xor ebx, ebx
    {noimm8s} push 0xffffc400
    {noimm8s} mov edx, 9
    mov eax, edi
    call BuildBullet_
    mov ebx, eax
    mov eax, ebp
    call CheckMummyRevive_
    cmp ebx, -1
    {disp32} jle mummy_at_0b77
    {noimm8s} mov eax, 3
    call RandomSize_
    test eax, eax
    {disp32} jne mummy_at_0b77
    mov eax, ebx
    sar eax, 0x10
    mov edx, esi
    cwde
    call SetBulletEnemy_
    mov eax, ebx
    {noimm8s} and eax, 0xffff
    imul eax, eax, 0x2b
    mov byte ptr [eax + _sprite + 15], 5
    {disp32} jmp mummy_at_0b77
mummy_at_097b:
    test cx, cx
    {disp32} je mummy_at_0b77
    xor esi, esi
    {noimm8s} mov edi, 5
    mov word ptr [ebx + _MummyList + 2], si
    mov word ptr [ebx + _MummyList + 4], di
    {disp32} jmp mummy_at_0b77
mummy_at_099e:
    xor ecx, ecx
    mov word ptr [ebx + _MummyList + 2], cx
    {disp32} jmp mummy_at_0b77
mummy_at_09ac:
    test cx, cx
    {disp32} je mummy_at_0b77
    xor edi, edi
    mov word ptr [ebx + _MummyList + 4], di
    {noimm8s} mov eax, 0x12c
    {noimm8s} mov word ptr [esi + 0xc], 0x101
    {noimm8s} mov edx, 0xffffffff
    mov word ptr [ebx + _MummyList], ax
    mov word ptr [ebx + _MummyList + 8], dx
    inc word ptr [_nCreaturesLeft]
    {disp32} jmp mummy_at_0b77
mummy_at_09e8:
    {noimm8s} test eax, 0x20000
    je mummy_at_0a05
    mov bx, word ptr [esi + 0x19]
    mov di, word ptr [esi + 0x1b]
    sar bx, 1
    sar di, 1
    mov word ptr [esi + 0x19], bx
    mov word ptr [esi + 0x1b], di
mummy_at_0a05:
    test cx, cx
    {disp32} je mummy_at_0b77
    {noimm8s} mov word ptr [esi + 0x1b], 0
    mov ax, word ptr [esi + 0x1b]
    mov word ptr [esi + 0x19], ax
    movsx eax, word ptr [esp + 0x14]
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _MummyList + 4], dx
    mov word ptr [eax + _MummyList + 2], dx
    {noimm8s} mov ecx, 0xffffffff
    {noimm8s} mov word ptr [esi + 0xc], 0x101
    mov word ptr [eax + _MummyList + 8], cx
    {disp32} jmp mummy_at_0b77
mummy_at_0a4b:
    cmp word ptr [ecx + _MummyList], 0
    {disp32} jle mummy_at_0b77
    mov eax, edi
    call CheckRadialDamage_
    mov dword ptr [esp], eax
mummy_at_0a63:
    cmp dword ptr [esp], 0
    {disp32} jle mummy_at_0b77
    movsx ebx, word ptr [esp + 0x14]
    shl ebx, 4
    mov di, word ptr [ebx + _MummyList]
    test di, di
    {disp32} jle mummy_at_0b77
    mov eax, dword ptr [esp]
    mov edx, edi
    sub edx, eax
    mov word ptr [ebx + _MummyList], dx
    test dx, dx
    jg mummy_at_0af9
    xor edx, edx
    mov word ptr [ebx + _MummyList], dx
    {noimm8s} and word ptr [esi + 0xc], 0xfefe
    mov di, word ptr [_nCreaturesLeft]
    dec edi
    movsx eax, word ptr [esp + 0x28]
    mov word ptr [_nCreaturesLeft], di
    call DropMagic_
    {noimm8s} mov eax, 4
    mov word ptr [ebx + _MummyList + 2], dx
    mov word ptr [ebx + _MummyList + 4], ax
    movsx eax, word ptr [esi + 0x21]
    mov ebx, eax
    mov word ptr [esi + 0x1d], dx
    shl ebx, 3
    mov word ptr [esi + 0x1b], dx
    add ebx, eax
    mov word ptr [esi + 0x19], dx
    mov eax, dword ptr [eax + ebx*4 + _sector + 16]
    mov dword ptr [esi + 8], eax
    {disp32} jmp mummy_at_0b77
mummy_at_0af9:
    {noimm8s} mov eax, 2
    call RandomSize_
    test eax, eax
    jne mummy_at_0b77
    {noimm8s} mov edi, 7
    xor eax, eax
    mov word ptr [ebx + _MummyList + 4], di
    mov word ptr [ebx + _MummyList + 2], ax
    mov word ptr [esi + 0x1b], ax
    mov word ptr [esi + 0x19], ax
    jmp mummy_at_0b77
mummy_at_0b26:
    movsx eax, word ptr [esp + 0x24]
    mov dx, word ptr [_SeqOffsets + 20]
    movsx ebx, word ptr [ecx + _MummyList + 2]
    mov si, word ptr [eax*4 + _ActionSeq]
    mov ecx, dword ptr [esp + 4]
    add edx, esi
    movsx eax, word ptr [eax*4 + _ActionSeq + 2]
    movsx edx, dx
    movsx esi, cx
    mov ecx, eax
    mov eax, esi
    call PlotSequence_
    jmp mummy_at_0b77
mummy_at_0b60:
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 4675
    call DebugOut_
    add esp, 8
mummy_at_0b77:
    add esp, 0x2c
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
