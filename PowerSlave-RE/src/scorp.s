# Reconstructed scorp.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitScorp_:
    {noimm8s} mov word ptr [_ScorpCount], 5
    ret
BuildScorp_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov ebp, edx
    mov edi, ebx
    mov dword ptr [esp], ecx
    mov dx, word ptr [_ScorpCount]
    dec edx
    mov word ptr [_ScorpCount], dx
    mov dword ptr [esp + 4], edx
    test dx, dx
    {disp32} jl scorp_at_021b
    movsx ecx, ax
    cmp ecx, -1
    jne scorp_at_0050
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x7a
    call insertsprite_
    mov esi, eax
    jmp scorp_at_008f
scorp_at_0050:
    mov eax, ecx
    imul ecx, ecx, 0x2b
    {noimm8s} mov edx, 0x7a
    call changespritestat_
    mov ax, word ptr [ecx + _sprite + 33]
    cwde
    mov ebx, eax
    shl ebx, 3
    add ebx, eax
    mov eax, dword ptr [eax + ebx*4 + _sector + 16]
    mov ebp, dword ptr [ecx + _sprite]
    mov dword ptr [esp], eax
    mov ax, word ptr [ecx + _sprite + 23]
    mov edi, dword ptr [ecx + _sprite + 4]
    mov dword ptr [esp + 0x1c], eax
scorp_at_008f:
    test si, si
    jl scorp_at_009e
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl scorp_at_00b4
scorp_at_009e:
    {noimm8s} mov ecx, 0x7e
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12384
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12392
    xor eax, eax
    call __assert_
scorp_at_00b4:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    mov dword ptr [ebx + _sprite], ebp
    mov eax, dword ptr [esp]
    mov dword ptr [ebx + _sprite + 4], edi
    {noimm8s} mov ecx, 0x101
    mov dword ptr [ebx + _sprite + 8], eax
    mov dl, 0x46
    mov word ptr [ebx + _sprite + 12], cx
    mov byte ptr [ebx + _sprite + 16], dl
    mov byte ptr [ebx + _sprite + 14], 0xf4
    mov dh, 0x50
    movsx eax, word ptr [ebx + _sprite + 33]
    {noimm8s} mov edi, 1
    mov ecx, eax
    mov byte ptr [ebx + _sprite + 17], dh
    shl ecx, 3
    mov byte ptr [ebx + _sprite + 18], dh
    add ecx, eax
    mov word ptr [ebx + _sprite + 21], di
    mov al, byte ptr [eax + ecx*4 + _sector + 28]
    xor ch, ch
    mov byte ptr [ebx + _sprite + 15], al
    mov byte ptr [ebx + _sprite + 19], ch
    mov eax, dword ptr [esp + 0x1c]
    mov byte ptr [ebx + _sprite + 20], ch
    xor cl, cl
    mov word ptr [ebx + _sprite + 23], ax
    xor eax, eax
    mov word ptr [ebx + _sprite + 29], cx
    mov word ptr [ebx + _sprite + 25], ax
    mov word ptr [ebx + _sprite + 27], ax
    call HeadRun_
    add eax, edi
    mov word ptr [ebx + _sprite + 37], ax
    {noimm8s} mov eax, 0xffffffff
    xor edi, edi
    mov word ptr [ebx + _sprite + 41], ax
    {noimm8s} mov eax, 3
    mov word ptr [ebx + _sprite + 39], di
    call GrabTimeSlot_
    movsx eax, word ptr [esp + 4]
    mov ecx, eax
    xor edx, edx
    shl ecx, 4
    {noimm8s} mov edi, 0x4e20
    mov word ptr [ecx + _ScorpList + 4], dx
    mov word ptr [ecx + _ScorpList], di
    mov word ptr [ecx + _ScorpList + 2], dx
    mov word ptr [ecx + _ScorpList + 6], si
    {noimm8s} mov esi, 0xffffffff
    xor edi, edi
    mov word ptr [ecx + _ScorpList + 8], si
    mov dl, 1
    mov word ptr [ecx + _ScorpList + 12], di
    mov byte ptr [ecx + _ScorpList + 15], dl
    mov edi, dword ptr [esp + 0x20]
    mov esi, eax
    mov word ptr [eax*2 + _ScorpChan], di
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or esi, 0x220000
    dec eax
    mov edx, esi
    cwde
    call AddRunRec_
    mov edx, esi
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov dx, word ptr [_nCreaturesLeft]
    mov word ptr [ecx + _ScorpList + 10], ax
    inc edx
    mov eax, esi
    mov word ptr [_nCreaturesLeft], dx
    jmp scorp_at_0220
scorp_at_021b:
    {noimm8s} mov eax, 0xffffffff
scorp_at_0220:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
    {disp8} lea eax, [eax]
scorp_dispatch_022c:
    .long scorp_at_03cd
scorp_dispatch_0230:
    .long scorp_at_049b
scorp_dispatch_0234:
    .long scorp_at_06cf
scorp_dispatch_0238:
    .long scorp_at_07a7
scorp_dispatch_023c:
    .long scorp_at_096b
scorp_dispatch_0240:
    .long scorp_at_096b
scorp_dispatch_0244:
    .long scorp_at_096b
scorp_dispatch_0248:
    .long scorp_at_096b
scorp_dispatch_024c:
    .long scorp_at_086f
scorp_dispatch_0250:
    .long scorp_at_09df
FuncScorp_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov esi, eax
    mov dword ptr [esp], edx
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    xor edi, edi
    mov dword ptr [esp + 0xc], eax
    test ax, ax
    jl scorp_at_027c
    cwde
    cmp eax, 5
    jl scorp_at_0292
scorp_at_027c:
    {noimm8s} mov ecx, 0x101
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12384
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12417
    xor eax, eax
    call __assert_
scorp_at_0292:
    movsx eax, word ptr [esp + 0xc]
    shl eax, 4
    mov dx, word ptr [eax + _ScorpList + 6]
    mov dword ptr [esp + 0x10], edx
    mov dx, word ptr [eax + _ScorpList + 4]
    mov dword ptr [esp + 4], edx
    mov edx, esi
    {noimm8s} and edx, 0x7f0000
    {noimm8s} cmp edx, 0x80000
    jb scorp_at_02e9
    {disp32} jbe scorp_at_0a40
    {noimm8s} cmp edx, 0x90000
    {disp32} jb scorp_at_0ba8
    {disp32} jbe scorp_at_0b76
    {noimm8s} cmp edx, 0xa0000
    {disp32} je scorp_at_0a2b
    {disp32} jmp scorp_at_0ba8
scorp_at_02e9:
    {noimm8s} cmp edx, 0x20000
    {disp32} jne scorp_at_0ba8
    cmp word ptr [eax + _ScorpList], 0
    je scorp_at_0309
    movsx eax, word ptr [esp + 0x10]
    call Gravity_
scorp_at_0309:
    movsx esi, word ptr [esp + 0xc]
    shl esi, 4
    movsx edx, word ptr [esi + _ScorpList + 4]
    mov cx, word ptr [_SeqOffsets + 48]
    add cx, word ptr [edx*4 + _ActionSeq]
    movsx ebp, cx
    movsx edx, word ptr [esi + _ScorpList + 2]
    mov eax, ebp
    call GetSeqPicnum2_
    mov edx, eax
    movsx eax, word ptr [esp + 0x10]
    imul ebx, eax, 0x2b
    mov word ptr [ebx + _sprite + 21], dx
    mov edx, ebp
    movsx ebx, word ptr [esi + _ScorpList + 2]
    call MoveSequence_
    mov ax, word ptr [esi + _ScorpList + 2]
    inc eax
    mov dx, word ptr [ebp*2 + _SeqSize]
    mov word ptr [esi + _ScorpList + 2], ax
    cmp ax, dx
    jl scorp_at_0381
    xor ebx, ebx
    {noimm8s} mov edi, 1
    mov word ptr [esi + _ScorpList + 2], bx
scorp_at_0381:
    movsx edx, word ptr [esp + 0xc]
    mov ebx, edx
    movsx eax, cx
    shl ebx, 4
    movsx eax, word ptr [eax*2 + _SeqBase]
    movsx esi, word ptr [ebx + _ScorpList + 2]
    add eax, esi
    mov cx, word ptr [eax*2 + _FrameFlag]
    mov ax, word ptr [ebx + _ScorpList + 8]
    mov esi, dword ptr [esp + 4]
    mov dword ptr [esp + 8], eax
    cmp si, 9
    {disp32} ja scorp_at_0bbc
    xor eax, eax
    mov ax, si
    jmp dword ptr cs:[eax*4 + scorp_dispatch_022c]
scorp_at_03cd:
    mov ax, word ptr [ebx + _ScorpList + 12]
    test ax, ax
    jle scorp_at_03e8
    mov edx, eax
    dec edx
    mov word ptr [ebx + _ScorpList + 12], dx
    {disp32} jmp scorp_at_0bbc
scorp_at_03e8:
    mov eax, dword ptr [esp + 0xc]
    xor ah, ah
    mov edx, dword ptr [_totalmoves]
    and al, 0x1f
    and edx, 0x1f
    cwde
    cmp eax, edx
    {disp32} jne scorp_at_0bbc
    cmp word ptr [esp + 8], 0
    {disp32} jge scorp_at_0bbc
    movsx esi, word ptr [esp + 0x10]
    {noimm8s} mov edx, 0x1f4
    mov eax, esi
    call FindPlayer_
    mov edi, eax
    test ax, ax
    {disp32} jl scorp_at_0bbc
    xor eax, eax
    mov edx, esi
    mov ax, word ptr [_StaticSound + 82]
    call D3PlayFX_
    xor eax, eax
    mov word ptr [ebx + _ScorpList + 2], ax
    imul eax, esi, 0x2b
    movsx edx, word ptr [eax + _sprite + 23]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    mov dx, word ptr [edx*2 + _sintable]
    mov word ptr [eax + _sprite + 25], dx
    mov dx, word ptr [eax + _sprite + 23]
    and dh, 7
    {noimm8s} mov ecx, 1
    movsx edx, dx
    mov word ptr [ebx + _ScorpList + 4], cx
    mov dx, word ptr [edx*2 + _sintable]
    mov word ptr [ebx + _ScorpList + 8], di
    mov word ptr [eax + _sprite + 27], dx
    {disp32} jmp scorp_at_0bbc
scorp_at_049b:
    mov dh, byte ptr [ebx + _ScorpList + 15]
    dec dh
    mov byte ptr [ebx + _ScorpList + 15], dh
    test dh, dh
    jg scorp_at_04c2
    {noimm8s} mov eax, 5
    call RandomSize_
    mov byte ptr [ebx + _ScorpList + 15], al
    {disp32} jmp scorp_at_055b
scorp_at_04c2:
    movsx esi, word ptr [esp + 0x10]
    mov eax, esi
    call MoveCreatureWithCaution_
    mov edx, eax
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0x8000
    {disp32} jb scorp_at_05c2
    jbe scorp_at_055b
    {noimm8s} cmp edx, 0xc000
    {disp32} jne scorp_at_05c2
    mov edx, eax
    movsx eax, word ptr [esp + 8]
    {noimm8s} and edx, 0x3fff
    cmp edx, eax
    jne scorp_at_055b
    imul eax, eax, 0x2b
    imul esi, esi, 0x2b
    mov edx, dword ptr [eax + _sprite + 4]
    mov ecx, dword ptr [esi + _sprite + 4]
    mov edi, dword ptr [esi + _sprite]
    mov eax, dword ptr [eax + _sprite]
    sub edx, ecx
    sub eax, edi
    call getangle_
    movsx ecx, word ptr [esi + _sprite + 23]
    mov edx, eax
    mov eax, ecx
    call AngleDiff_
    cmp eax, 0x40
    {disp32} jge scorp_at_072a
    {noimm8s} mov eax, 2
    xor edx, edx
    mov word ptr [ebx + _ScorpList + 4], ax
    mov word ptr [ebx + _ScorpList + 2], dx
    {disp32} jmp scorp_at_072a
scorp_at_055b:
    movsx ebx, word ptr [esp + 0x10]
    mov eax, ebx
    imul ebx, ebx, 0x2b
    movsx edx, word ptr [esp + 8]
    call PlotCourseToSprite_
    {noimm8s} mov eax, 7
    call RandomSize_
    sub eax, 0x3f
    add word ptr [ebx + _sprite + 23], ax
    and byte ptr [ebx + _sprite + 24], 7
    mov dx, word ptr [ebx + _sprite + 23]
    movsx eax, dx
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    and dh, 7
    mov word ptr [ebx + _sprite + 25], ax
    movsx eax, dx
    mov ax, word ptr [eax*2 + _sintable]
    mov word ptr [ebx + _sprite + 27], ax
scorp_at_05c2:
    movsx edi, word ptr [esp + 0xc]
    shl edi, 4
    mov si, word ptr [edi + _ScorpList + 12]
    test si, si
    {disp32} jne scorp_at_06ca
    movsx eax, word ptr [esp + 8]
    imul ebp, eax, 0x2b
    {noimm8s} mov word ptr [edi + _ScorpList + 12], 0x2d
    movsx edx, word ptr [ebp + _sprite + 33]
    push edx
    call GetSpriteHeight_
    mov edx, dword ptr [ebp + _sprite + 8]
    sub edx, eax
    push edx
    mov eax, dword ptr [ebp + _sprite + 4]
    push eax
    movsx eax, word ptr [esp + 0x1c]
    imul esi, eax, 0x2b
    mov edx, dword ptr [ebp + _sprite]
    push edx
    movsx ecx, word ptr [esi + _sprite + 33]
    call GetSpriteHeight_
    mov ebx, dword ptr [esi + _sprite + 8]
    mov edx, dword ptr [esi + _sprite + 4]
    sub ebx, eax
    mov eax, dword ptr [esi + _sprite]
    call cansee_
    test ax, ax
    {disp32} je scorp_at_072a
    xor ebx, ebx
    mov word ptr [esi + _sprite + 27], bx
    mov word ptr [esi + _sprite + 25], bx
    mov ecx, dword ptr [esi + _sprite]
    mov edx, dword ptr [ebp + _sprite + 4]
    mov ebx, dword ptr [esi + _sprite + 4]
    mov eax, dword ptr [ebp + _sprite]
    sub edx, ebx
    sub eax, ecx
    call GetMyAngle_
    mov word ptr [esi + _sprite + 23], ax
    {noimm8s} mov eax, 3
    call RandomSize_
    mov edx, eax
    {noimm8s} mov eax, 2
    call RandomSize_
    add al, dl
    mov byte ptr [edi + _ScorpList + 14], al
    jne scorp_at_06b3
    {noimm8s} mov eax, 5
    call RandomSize_
scorp_at_06a7:
    mov word ptr [edi + _ScorpList + 12], ax
    {disp32} jmp scorp_at_072a
scorp_at_06b3:
    {noimm8s} mov ecx, 3
    xor esi, esi
    mov word ptr [edi + _ScorpList + 4], cx
    mov word ptr [edi + _ScorpList + 2], si
    jmp scorp_at_072a
scorp_at_06ca:
    mov eax, esi
    dec eax
    jmp scorp_at_06a7
scorp_at_06cf:
    movsx esi, word ptr [esp + 8]
    cmp esi, -1
    je scorp_at_0715
    movsx edi, word ptr [esp + 0x10]
    mov edx, esi
    mov eax, edi
    call PlotCourseToSprite_
    {noimm8s} cmp eax, 0x300
    jge scorp_at_070a
    xor ch, ch
    and cl, 0x80
    movsx eax, cx
    test eax, eax
    je scorp_at_072a
    {noimm8s} mov ebx, 7
    mov edx, edi
    mov eax, esi
    call DamageEnemy_
    jmp scorp_at_072a
scorp_at_070a:
    {noimm8s} mov word ptr [ebx + _ScorpList + 4], 1
    jmp scorp_at_072a
scorp_at_0715:
    xor ecx, ecx
    {noimm8s} mov esi, 5
    mov word ptr [ebx + _ScorpList + 4], cx
    mov word ptr [ebx + _ScorpList + 12], si
scorp_at_072a:
    cmp word ptr [esp + 4], 0
    {disp32} je scorp_at_0bbc
    movsx eax, word ptr [esp + 8]
    cmp eax, -1
    {disp32} je scorp_at_0bbc
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} jne scorp_at_0bbc
    movsx eax, word ptr [esp + 0xc]
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _ScorpList + 4], dx
    {noimm8s} mov ecx, 0x1e
    mov word ptr [eax + _ScorpList + 2], dx
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [eax + _ScorpList + 12], cx
    mov word ptr [eax + _ScorpList + 8], si
    movsx eax, word ptr [esp + 0x10]
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 27], dx
    mov word ptr [eax + _sprite + 25], dx
    {disp32} jmp scorp_at_0bbc
scorp_at_07a7:
    test di, di
    je scorp_at_081b
    mov ah, byte ptr [ebx + _ScorpList + 14]
    dec ah
    mov byte ptr [ebx + _ScorpList + 14], ah
    test ah, ah
    jg scorp_at_081b
    {noimm8s} mov word ptr [ebx + _ScorpList + 4], 1
    movsx eax, word ptr [esp + 0x10]
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 23]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    mov dx, word ptr [edx*2 + _sintable]
    mov word ptr [eax + _sprite + 25], dx
    mov dx, word ptr [eax + _sprite + 23]
    and dh, 7
    movsx edx, dx
    mov dx, word ptr [edx*2 + _sintable]
    mov word ptr [eax + _sprite + 27], dx
    xor edx, edx
    mov word ptr [ebx + _ScorpList + 2], dx
    {disp32} jmp scorp_at_0bbc
scorp_at_081b:
    xor ch, ch
    and cl, 0x80
    movsx eax, cx
    test eax, eax
    {disp32} je scorp_at_0bbc
    movsx esi, word ptr [esp + 8]
    push 1
    lea eax, [esi + 0x2710]
    push eax
    movsx eax, word ptr [esp + 0x18]
    imul edx, eax, 0x2b
    movsx edx, word ptr [edx + _sprite + 23]
    push edx
    xor ecx, ecx
    push -1
    xor ebx, ebx
    {noimm8s} mov edx, 0x10
    call BuildBullet_
    cwde
    cmp eax, -1
    {disp32} jle scorp_at_0bbc
    mov edx, esi
    call PlotCourseToSprite_
    {disp32} jmp scorp_at_0bbc
scorp_at_086f:
    test di, di
    je scorp_at_089c
    inc eax
    xor ecx, ecx
    mov word ptr [ebx + _ScorpList + 4], ax
    movsx eax, word ptr [edx*2 + _ScorpChan]
    {noimm8s} mov edx, 1
    mov word ptr [ebx + _ScorpList + 2], cx
    call ChangeChannel_
    {disp32} jmp scorp_at_0bbc
scorp_at_089c:
    movsx eax, word ptr [esp + 0x10]
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 23]
    mov ecx, dword ptr [eax + _sprite + 8]
    push edx
    movsx edx, word ptr [eax + _sprite + 33]
    mov ebx, dword ptr [eax + _sprite + 4]
    push edx
    mov edx, dword ptr [eax + _sprite]
    {noimm8s} mov eax, 0xffffffff
    call BuildSpider_
    cmp eax, -1
    {disp32} je scorp_at_0bbc
    {noimm8s} and eax, 0xffff
    shl eax, 4
    mov dx, word ptr [eax + _SpiderList + 6]
    movsx ebx, dx
    imul ebx, ebx, 0x2b
    {noimm8s} mov eax, 0xb
    call RandomSize_
    mov ecx, eax
    mov word ptr [ebx + _sprite + 23], ax
    {noimm8s} mov eax, 5
    call RandomSize_
    lea edx, [eax + 1]
    movsx eax, cx
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 8
    imul eax, edx
    and ch, 7
    mov word ptr [ebx + _sprite + 25], ax
    movsx eax, cx
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 8
    imul eax, edx
    mov word ptr [ebx + _sprite + 27], ax
    {noimm8s} mov eax, 5
    call RandomSize_
    {noimm8s} add eax, 3
    neg eax
    shl eax, 8
    mov word ptr [ebx + _sprite + 29], ax
    {disp32} jmp scorp_at_0bbc
scorp_at_096b:
    test di, di
    {disp32} je scorp_at_0bbc
    movsx ebx, word ptr [esp + 0xc]
    shl ebx, 4
    cmp word ptr [ebx + _ScorpList], 0
    jg scorp_at_09be
    mov cx, word ptr [ebx + _ScorpList + 12]
    dec ecx
    mov word ptr [ebx + _ScorpList + 12], cx
    test cx, cx
    jg scorp_at_09a8
    {noimm8s} mov word ptr [ebx + _ScorpList + 4], 8
    {disp32} jmp scorp_at_0bbc
scorp_at_09a8:
    call RandomBit_
    {noimm8s} add eax, 6
    mov word ptr [ebx + _ScorpList + 4], ax
    {disp32} jmp scorp_at_0bbc
scorp_at_09be:
    {noimm8s} mov edi, 1
    xor eax, eax
    mov word ptr [ebx + _ScorpList + 4], di
    mov word ptr [ebx + _ScorpList + 2], ax
    mov word ptr [ebx + _ScorpList + 12], ax
    {disp32} jmp scorp_at_0bbc
scorp_at_09df:
    movsx edx, word ptr [esp + 0x10]
    imul esi, edx, 0x2b
    {noimm8s} and word ptr [esi + _sprite + 12], 0xfefe
    test di, di
    {disp32} je scorp_at_0bbc
    movsx eax, word ptr [ebx + _ScorpList + 10]
    call SubRunRec_
    movsx eax, word ptr [esi + _sprite + 31]
    call DoSubRunRec_
    mov ax, word ptr [esi + _sprite + 37]
    dec eax
    cwde
    call FreeRun_
    mov eax, edx
    call mydeletesprite_
    {disp32} jmp scorp_at_0bbc
scorp_at_0a2b:
    movsx eax, word ptr [esp + 0x10]
    call CheckRadialDamage_
    mov dword ptr [esp], eax
    test eax, eax
    {disp32} je scorp_at_0bbc
scorp_at_0a40:
    movsx eax, word ptr [esp + 0xc]
    shl eax, 4
    mov di, word ptr [eax + _ScorpList]
    test di, di
    {disp32} jle scorp_at_0bbc
    mov edx, dword ptr [esp]
    mov ebx, edi
    sub ebx, edx
    mov word ptr [eax + _ScorpList], bx
    test bx, bx
    jg scorp_at_0ad8
    movsx ebx, word ptr [esp + 0x10]
    imul ebx, ebx, 0x2b
    {noimm8s} mov edi, 4
    mov cx, word ptr [_nCreaturesLeft]
    xor edx, edx
    dec ecx
    mov word ptr [ebx + _sprite + 29], dx
    mov word ptr [eax + _ScorpList], dx
    mov word ptr [ebx + _sprite + 27], dx
    mov word ptr [eax + _ScorpList + 4], di
    mov si, word ptr [ebx + _sprite + 12]
    mov word ptr [ebx + _sprite + 25], dx
    {noimm8s} and esi, 0xfefe
    mov word ptr [eax + _ScorpList + 2], dx
    mov word ptr [ebx + _sprite + 12], si
    {noimm8s} mov ebx, 0xa
    mov word ptr [_nCreaturesLeft], cx
    mov word ptr [eax + _ScorpList + 12], bx
    {disp32} jmp scorp_at_0bbc
scorp_at_0ad8:
    mov dword ptr [esp + 8], esi
    test si, si
    jl scorp_at_0b1c
    movsx eax, si
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 35]
    cwde
    cmp eax, 0x64
    je scorp_at_0b09
    {noimm8s} cmp eax, 0xc7
    jge scorp_at_0b1c
    {noimm8s} mov eax, 5
    call RandomSize_
    test eax, eax
    jne scorp_at_0b1c
scorp_at_0b09:
    movsx eax, word ptr [esp + 0xc]
    shl eax, 4
    mov edx, dword ptr [esp + 8]
    mov word ptr [eax + _ScorpList + 8], dx
scorp_at_0b1c:
    {noimm8s} mov eax, 5
    call RandomSize_
    test eax, eax
    jne scorp_at_0b53
    {noimm8s} mov eax, 2
    call RandomSize_
    mov edx, eax
    movsx eax, word ptr [esp + 0xc]
    add edx, 4
    shl eax, 4
    xor edi, edi
    mov word ptr [eax + _ScorpList + 4], dx
    mov word ptr [eax + _ScorpList + 2], di
    jmp scorp_at_0bbc
scorp_at_0b53:
    {noimm8s} mov eax, 2
    call RandomSize_
    test eax, eax
    jne scorp_at_0bbc
    movsx edx, word ptr [esp + 0x10]
    mov ax, word ptr [_StaticSound + 82]
    call D3PlayFX_
    {disp32} jmp scorp_at_055b
scorp_at_0b76:
    movsx edx, word ptr [esp + 4]
    mov di, word ptr [_SeqOffsets + 48]
    movsx ebx, word ptr [eax + _ScorpList + 2]
    mov cx, word ptr [edx*4 + _ActionSeq]
    movsx eax, si
    add edi, ecx
    movsx ecx, word ptr [edx*4 + _ActionSeq + 2]
    movsx edx, di
    call PlotSequence_
    jmp scorp_at_0bbc
scorp_at_0ba8:
    {noimm8s} and esi, 0x7f0000
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 12444
    call DebugOut_
    add esp, 8
scorp_at_0bbc:
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
