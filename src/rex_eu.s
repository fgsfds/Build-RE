# Reconstructed rex.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitRexs_:
    {noimm8s} mov word ptr [_RexCount], 0x32
    ret
BuildRex_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov dword ptr [esp], edx
    mov edi, ebx
    mov ebp, ecx
    mov dx, word ptr [_RexCount]
    dec edx
    mov word ptr [_RexCount], dx
    mov dword ptr [esp + 4], edx
    test dx, dx
    {disp32} jl rex_at_020d
    movsx ebx, ax
    cmp ebx, -1
    jne rex_at_0050
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x77
    call insertsprite_
    mov esi, eax
    jmp rex_at_0091
rex_at_0050:
    mov eax, ebx
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 0x77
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
rex_at_0091:
    test si, si
    jl rex_at_00a0
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl rex_at_00b6
rex_at_00a0:
    {noimm8s} mov ecx, 0x82
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 11948
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 11954
    xor eax, eax
    call __assert_
rex_at_00b6:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    mov eax, dword ptr [esp]
    mov dword ptr [ebx + _sprite], eax
    mov dword ptr [ebx + _sprite + 4], edi
    {noimm8s} mov ecx, 0x101
    mov dword ptr [ebx + _sprite + 8], ebp
    mov dl, 0x50
    mov word ptr [ebx + _sprite + 12], cx
    mov byte ptr [ebx + _sprite + 16], dl
    mov ah, 0xf4
    mov dh, 0x40
    {noimm8s} mov edi, 1
    movsx ecx, word ptr [ebx + _sprite + 33]
    mov byte ptr [ebx + _sprite + 14], ah
    mov eax, ecx
    mov byte ptr [ebx + _sprite + 17], dh
    shl eax, 3
    mov byte ptr [ebx + _sprite + 18], dh
    add eax, ecx
    mov word ptr [ebx + _sprite + 21], di
    mov al, byte ptr [ecx + eax*4 + _sector + 28]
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
    movsx ecx, word ptr [esp + 4]
    mov word ptr [ebx + _sprite + 37], ax
    {noimm8s} mov eax, 0xffffffff
    xor edi, edi
    mov word ptr [ebx + _sprite + 41], ax
    {noimm8s} mov eax, 3
    mov word ptr [ebx + _sprite + 39], di
    call GrabTimeSlot_
    mov eax, ecx
    xor edx, edx
    shl eax, 4
    {noimm8s} mov edi, 0xfa0
    mov word ptr [eax + _RexList + 4], dx
    mov word ptr [eax + _RexList], di
    mov word ptr [eax + _RexList + 2], dx
    mov word ptr [eax + _RexList + 6], si
    {noimm8s} mov esi, 0xffffffff
    xor edi, edi
    mov word ptr [eax + _RexList + 8], si
    mov word ptr [eax + _RexList + 10], di
    mov ax, word ptr [ebx + _sprite + 37]
    mov esi, dword ptr [esp + 0x20]
    dec eax
    mov word ptr [ecx*2 + _RexChan], si
    {noimm8s} or ecx, 0x180000
    cwde
    mov edx, ecx
    call AddRunRec_
    mov edx, ecx
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov dx, word ptr [_nCreaturesLeft]
    inc edx
    mov eax, ecx
    mov word ptr [_nCreaturesLeft], dx
    jmp rex_at_0212
rex_at_020d:
    {noimm8s} mov eax, 0xffffffff
rex_at_0212:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
    nop
rex_dispatch_021c:
    .long rex_at_03d3
rex_dispatch_0220:
    .long rex_at_0799
rex_dispatch_0224:
    .long rex_at_0515
rex_dispatch_0228:
    .long rex_at_077f
rex_dispatch_022c:
    .long rex_at_093e
rex_dispatch_0230:
    .long rex_at_0915
rex_dispatch_0234:
    .long rex_at_09f5
rex_dispatch_0238:
    .long rex_at_0a2d
FuncRex_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x20
    push eax
    push edx
    movsx esi, bx
    xor edx, edx
    mov si, word ptr [esi*8 + _RunData]
    mov dword ptr [esp + 0x1c], edx
    test si, si
    jl rex_at_0263
    movsx eax, si
    cmp eax, 0x32
    jl rex_at_0279
rex_at_0263:
    {noimm8s} mov ecx, 0xd4
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 11948
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 11979
    xor eax, eax
    call __assert_
rex_at_0279:
    movsx edx, si
    shl edx, 4
    mov ax, word ptr [edx + _RexList + 4]
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    mov di, word ptr [edx + _RexList + 6]
    {noimm8s} cmp eax, 0x80000
    jb rex_at_02c8
    {disp32} jbe rex_at_0a56
    {noimm8s} cmp eax, 0x90000
    {disp32} jb rex_at_0b61
    {disp32} jbe rex_at_0b2d
    {noimm8s} cmp eax, 0xa0000
    {disp32} je rex_at_0a41
    {disp32} jmp rex_at_0b61
rex_at_02c8:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne rex_at_0b61
    movsx ebx, di
    mov eax, ebx
    imul ebx, ebx, 0x2b
    call Gravity_
    movsx ecx, word ptr [edx + _RexList + 4]
    mov ax, word ptr [_SeqOffsets + 94]
    add ax, word ptr [ecx*4 + _ActionSeq]
    movsx edx, word ptr [edx + _RexList + 2]
    mov dword ptr [esp + 0x20], eax
    cwde
    call GetSeqPicnum2_
    mov word ptr [ebx + _sprite + 21], ax
    movsx eax, word ptr [esp + 0x24]
    cmp eax, 2
    jne rex_at_031e
    {noimm8s} mov ecx, 2
    jmp rex_at_0323
rex_at_031e:
    {noimm8s} mov ecx, 1
rex_at_0323:
    dec ecx
    cmp cx, -1
    je rex_at_0383
    movsx ebx, si
    movsx edx, word ptr [esp + 0x20]
    shl ebx, 4
    movsx eax, di
    movsx ebx, word ptr [ebx + _RexList + 2]
    call MoveSequence_
    movsx eax, si
    shl eax, 4
    mov dx, word ptr [eax + _RexList + 2]
    inc edx
    movsx ebx, word ptr [esp + 0x20]
    mov word ptr [eax + _RexList + 2], dx
    mov eax, edx
    cmp ax, word ptr [ebx*2 + _SeqSize]
    jl rex_at_0323
    movsx eax, si
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _RexList + 2], bx
    {noimm8s} mov dword ptr [esp + 0x1c], 1
    jmp rex_at_0323
rex_at_0383:
    movsx edx, si
    mov ebx, edx
    movsx eax, word ptr [esp + 0x20]
    shl ebx, 4
    movsx eax, word ptr [eax*2 + _SeqBase]
    movsx ecx, word ptr [ebx + _RexList + 2]
    add eax, ecx
    mov ax, word ptr [eax*2 + _FrameFlag]
    mov dword ptr [esp + 0xc], eax
    mov ax, word ptr [ebx + _RexList + 8]
    mov dword ptr [esp + 0x18], eax
    cmp word ptr [esp + 0x24], 7
    {disp32} ja rex_at_0b78
    xor eax, eax
    mov ax, word ptr [esp + 0x24]
    jmp dword ptr cs:[eax*4 + rex_dispatch_021c]
rex_at_03d3:
    cmp word ptr [ebx + _RexList + 10], 0
    {disp32} je rex_at_049d
    movsx eax, si
    shl eax, 4
    mov cx, word ptr [eax + _RexList + 10]
    dec ecx
    mov word ptr [eax + _RexList + 10], cx
    test cx, cx
    {disp32} jg rex_at_0b78
    movsx eax, si
    shl eax, 4
    {noimm8s} mov word ptr [eax + _RexList + 4], 1
    movsx eax, si
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _RexList + 2], cx
    movsx eax, di
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 23]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    mov edx, eax
    movsx eax, di
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 25], dx
    movsx eax, di
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 23]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    mov edx, eax
    movsx eax, di
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 27], dx
    xor eax, eax
    movsx edx, di
    mov ax, word ptr [_StaticSound + 96]
    call D3PlayFX_
    movsx eax, si
    shl eax, 4
    {noimm8s} mov word ptr [eax + _RexList + 10], 0x1e
    {disp32} jmp rex_at_0b78
rex_at_049d:
    mov eax, esi
    xor ah, ah
    and al, 0x1f
    movsx edx, ax
    mov eax, dword ptr [_totalmoves]
    and eax, 0x1f
    cmp edx, eax
    {disp32} jne rex_at_0b78
    cmp word ptr [esp + 0x18], 0
    jge rex_at_0501
    movsx eax, di
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 23]
    {noimm8s} mov edx, 0x3c
    mov dword ptr [esp + 0x14], eax
    movsx eax, di
    call FindPlayer_
    mov edx, eax
    movsx eax, si
    shl eax, 4
    mov word ptr [eax + _RexList + 8], dx
    movsx eax, di
    imul eax, eax, 0x2b
    mov edx, dword ptr [esp + 0x14]
    mov word ptr [eax + _sprite + 23], dx
    {disp32} jmp rex_at_0b78
rex_at_0501:
    movsx eax, si
    shl eax, 4
    {noimm8s} mov word ptr [eax + _RexList + 10], 0x3c
    {disp32} jmp rex_at_0b78
rex_at_0515:
    mov ax, word ptr [ebx + _RexList + 10]
    dec eax
    mov word ptr [ebx + _RexList + 10], ax
    test ax, ax
    jg rex_at_054f
    {noimm8s} mov esi, 1
    xor edi, edi
    mov word ptr [ebx + _RexList + 4], si
    {noimm8s} mov eax, 0x5a
    mov word ptr [ebx + _RexList + 2], di
    mov word ptr [ebx + _RexList + 10], ax
    {disp32} jmp rex_at_0b78
rex_at_054f:
    movsx ebp, di
    movsx edx, word ptr [esp + 0x18]
    mov eax, ebp
    call PlotCourseToSprite_
    imul edx, ebp, 0x2b
    mov ax, word ptr [edx + _sprite + 23]
    mov word ptr [esp + 0x10], ax
    cwde
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 1
    mov word ptr [edx + _sprite + 25], ax
    mov eax, dword ptr [esp + 0x10]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 1
    mov word ptr [edx + _sprite + 27], ax
    mov eax, ebp
    call MoveCreatureWithCaution_
    mov ecx, eax
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb rex_at_0b78
    {disp32} jbe rex_at_06e8
    {noimm8s} cmp eax, 0xc000
    {disp32} jne rex_at_0b78
    mov edi, ecx
    {noimm8s} and edi, 0x3fff
    imul ecx, edi, 0x2b
    {noimm8s} mov word ptr [ebx + _RexList + 4], 3
    xor eax, eax
    {noimm8s} add ecx, OFFSET FLAT:_sprite
    mov word ptr [ebx + _RexList + 2], ax
    mov bx, word ptr [ecx + 0x23]
    test bx, bx
    {disp32} je rex_at_06d5
    movsx eax, bx
    cmp eax, 0x6b
    {disp32} jge rex_at_06d5
    {noimm8s} mov ebx, 0xf
    movsx edi, di
    mov ax, word ptr [edx + _sprite + 23]
    mov dword ptr [esp + 8], ebx
    mov dword ptr [esp + 0x14], eax
    mov edx, ebp
    movsx ebx, word ptr [esp + 8]
    mov eax, edi
    call DamageEnemy_
    movsx eax, word ptr [esp + 0x14]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, dword ptr [esp + 0x14]
    mov ebx, edx
    and ah, 7
    shl ebx, 4
    cwde
    sub ebx, edx
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, edx
    shl eax, 4
    sub eax, edx
    mov edx, eax
    movsx eax, word ptr [ecx + 0x23]
    cmp eax, 0x64
    jne rex_at_06a3
    mov eax, edi
    call GetPlayerFromSprite_
    shl ebx, 4
    cwde
    shl edx, 4
    mov edi, dword ptr [eax*4 + _nXDamage]
    mov ebp, dword ptr [eax*4 + _nYDamage]
    add edi, ebx
    add ebp, edx
    mov dword ptr [eax*4 + _nXDamage], edi
    mov dword ptr [eax*4 + _nYDamage], ebp
    {noimm8s} mov word ptr [ecx + 0x1d], 0xf200
    jmp rex_at_06d5
rex_at_06a3:
    sar ebx, 3
    movsx eax, word ptr [ecx + 0x19]
    add eax, ebx
    mov word ptr [ecx + 0x19], ax
    sar edx, 3
    movsx eax, word ptr [ecx + 0x1b]
    add eax, edx
    mov edx, dword ptr [esp + 8]
    mov word ptr [ecx + 0x1b], ax
    mov eax, dword ptr [esp + 8]
    shl edx, 6
    shl eax, 8
    sub eax, edx
    mov edi, eax
    neg edi
    mov word ptr [ecx + 0x1d], di
rex_at_06d5:
    movsx eax, si
    shl eax, 4
    sar word ptr [eax + _RexList + 10], 2
    {disp32} jmp rex_at_0b78
rex_at_06e8:
    {noimm8s} mov edx, 0x19
    mov eax, ebp
    {noimm8s} mov ecx, 0x3c
    call SetQuake_
    mov word ptr [ebx + _RexList + 10], cx
rex_at_0700:
    movsx eax, di
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 23]
    inc dh
    and dh, 7
    mov word ptr [eax + _sprite + 23], dx
    movsx edx, dx
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 2
    mov word ptr [eax + _sprite + 25], dx
    mov dx, word ptr [eax + _sprite + 23]
    and dh, 7
    movsx edx, dx
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 2
    {noimm8s} mov ecx, 1
    mov word ptr [eax + _sprite + 27], dx
    movsx eax, si
    mov edx, ecx
    shl eax, 4
    xor edx, ecx
    mov word ptr [eax + _RexList + 4], cx
    mov dword ptr [esp + 0x24], ecx
    mov word ptr [eax + _RexList + 2], dx
    {disp32} jmp rex_at_0981
rex_at_077f:
    cmp word ptr [esp + 0x1c], 0
    {disp32} je rex_at_0b78
    {noimm8s} mov word ptr [ebx + _RexList + 4], 2
    {disp32} jmp rex_at_0b78
rex_at_0799:
    mov dx, word ptr [ebx + _RexList + 10]
    test dx, dx
    jle rex_at_07af
    mov ecx, edx
    dec ecx
    mov word ptr [ebx + _RexList + 10], cx
rex_at_07af:
    mov eax, esi
    xor ah, ah
    and al, 0xf
    movsx edx, ax
    mov eax, dword ptr [_totalmoves]
    and eax, 0xf
    cmp eax, edx
    {disp32} jne rex_at_08af
    {noimm8s} mov eax, 1
    call RandomSize_
    test eax, eax
    jne rex_at_080a
    movsx eax, si
    {noimm8s} mov edx, 5
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _RexList + 4], dx
    mov word ptr [eax + _RexList + 2], bx
    movsx eax, di
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 27], bx
    mov word ptr [eax + _sprite + 25], bx
    {disp32} jmp rex_at_0b78
rex_at_080a:
    movsx ecx, di
    movsx edx, word ptr [esp + 0x18]
    mov eax, ecx
    call PlotCourseToSprite_
    sar eax, 8
    cmp eax, 0x3c
    jge rex_at_0866
    movsx ebx, si
    shl ebx, 4
    cmp word ptr [ebx + _RexList + 10], 0
    jg rex_at_0866
    {noimm8s} mov esi, 2
    {noimm8s} mov edi, 0xf0
    mov edx, ecx
    xor eax, eax
    mov word ptr [ebx + _RexList + 4], si
    mov ax, word ptr [_StaticSound + 96]
    mov word ptr [ebx + _RexList + 10], di
    call D3PlayFX_
    xor eax, eax
    mov word ptr [ebx + _RexList + 2], ax
    {disp32} jmp rex_at_0b78
rex_at_0866:
    movsx eax, di
    imul eax, eax, 0x2b
    mov bx, word ptr [eax + _sprite + 23]
    and bl, 0xf8
    movsx edx, bx
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 2
    and bh, 7
    mov word ptr [eax + _sprite + 25], dx
    movsx edx, bx
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 2
    mov word ptr [eax + _sprite + 27], dx
rex_at_08af:
    movsx ebx, di
    mov eax, ebx
    call MoveCreatureWithCaution_
    mov edx, eax
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0x8000
    {disp32} jb rex_at_0981
    {disp32} jbe rex_at_0700
    {noimm8s} cmp edx, 0xc000
    {disp32} jne rex_at_0981
    movsx edx, word ptr [esp + 0x18]
    {noimm8s} and eax, 0x3fff
    cmp eax, edx
    {disp32} jne rex_at_0700
    mov eax, ebx
    call PlotCourseToSprite_
    movsx eax, si
    {noimm8s} mov edx, 4
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _RexList + 4], dx
    mov word ptr [eax + _RexList + 2], bx
    jmp rex_at_0981
rex_at_0915:
    cmp word ptr [esp + 0x1c], 0
    {disp32} je rex_at_0b78
    {noimm8s} mov edx, 1
    {noimm8s} mov ecx, 0xf
    mov word ptr [ebx + _RexList + 4], dx
    mov word ptr [ebx + _RexList + 10], cx
    {disp32} jmp rex_at_0b78
rex_at_093e:
    movsx ecx, word ptr [esp + 0x18]
    cmp ecx, -1
    je rex_at_0978
    movsx ebp, di
    mov edx, ecx
    mov eax, ebp
    call PlotCourseToSprite_
    {noimm8s} cmp eax, 0x300
    jge rex_at_0978
    mov eax, dword ptr [esp + 0xc]
    xor ah, ah
    and al, 0x80
    cwde
    test eax, eax
    je rex_at_0981
    {noimm8s} mov ebx, 0xf
    mov edx, ebp
    mov eax, ecx
    call DamageEnemy_
    jmp rex_at_0981
rex_at_0978:
    {noimm8s} mov word ptr [ebx + _RexList + 4], 1
rex_at_0981:
    cmp word ptr [esp + 0x24], 0
    {disp32} jle rex_at_0b78
    movsx eax, word ptr [esp + 0x18]
    cmp eax, -1
    {disp32} je rex_at_0b78
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} jne rex_at_0b78
    movsx eax, si
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _RexList + 4], cx
    mov word ptr [eax + _RexList + 2], cx
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [eax + _RexList + 10], cx
    mov word ptr [eax + _RexList + 8], bx
    movsx eax, di
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 27], cx
    mov word ptr [eax + _sprite + 25], cx
    {disp32} jmp rex_at_0b78
rex_at_09f5:
    cmp word ptr [esp + 0x1c], 0
    {disp32} je rex_at_0b78
    {noimm8s} mov esi, 7
    movsx eax, word ptr [edx*2 + _RexChan]
    xor edi, edi
    mov word ptr [ebx + _RexList + 4], si
    {noimm8s} mov edx, 1
    mov word ptr [ebx + _RexList + 2], di
    call ChangeChannel_
    {disp32} jmp rex_at_0b78
rex_at_0a2d:
    movsx eax, di
    imul eax, eax, 0x2b
    {noimm8s} and word ptr [eax + _sprite + 12], 0xfefe
    {disp32} jmp rex_at_0b78
rex_at_0a41:
    movsx eax, word ptr [esp + 0x24]
    cmp eax, 5
    jne rex_at_0a56
    movsx eax, di
    call CheckRadialDamage_
    mov dword ptr [esp], eax
rex_at_0a56:
    cmp dword ptr [esp], 0
    {disp32} je rex_at_0b78
    mov eax, dword ptr [esp + 4]
    test ax, ax
    jl rex_at_0a88
    movsx edx, ax
    imul edx, edx, 0x2b
    movsx edx, word ptr [edx + _sprite + 35]
    cmp edx, 0x64
    jne rex_at_0a88
    movsx edx, si
    shl edx, 4
    mov word ptr [edx + _RexList + 8], ax
rex_at_0a88:
    movsx eax, si
    shl eax, 4
    movsx edx, word ptr [eax + _RexList + 4]
    cmp edx, 5
    {disp32} jne rex_at_0b78
    mov si, word ptr [eax + _RexList]
    test si, si
    {disp32} jle rex_at_0b78
    mov edx, dword ptr [esp]
    mov ebx, esi
    sub ebx, edx
    mov word ptr [eax + _RexList], bx
    test bx, bx
    {disp32} jg rex_at_0b78
    movsx edx, di
    imul edx, edx, 0x2b
    xor esi, esi
    mov word ptr [edx + _sprite + 29], si
    mov cx, word ptr [_nCreaturesLeft]
    mov word ptr [edx + _sprite + 27], si
    dec ecx
    mov bx, word ptr [edx + _sprite + 12]
    mov word ptr [edx + _sprite + 25], si
    {noimm8s} and ebx, 0xfefe
    mov word ptr [eax + _RexList], si
    mov word ptr [edx + _sprite + 12], bx
    movsx edx, word ptr [esp + 0x24]
    mov word ptr [_nCreaturesLeft], cx
    cmp edx, 6
    jge rex_at_0b78
    {noimm8s} mov esi, 6
    xor edi, edi
    mov word ptr [eax + _RexList + 4], si
    mov word ptr [eax + _RexList + 2], di
    jmp rex_at_0b78
rex_at_0b2d:
    movsx eax, word ptr [esp + 0x24]
    mov si, word ptr [_SeqOffsets + 94]
    mov cx, word ptr [eax*4 + _ActionSeq]
    movsx ebx, word ptr [edx + _RexList + 2]
    add esi, ecx
    movsx ecx, word ptr [eax*4 + _ActionSeq + 2]
    mov eax, dword ptr [esp + 4]
    movsx edx, si
    cwde
    call PlotSequence_
    jmp rex_at_0b78
rex_at_0b61:
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 12001
    call DebugOut_
    add esp, 8
rex_at_0b78:
    add esp, 0x28
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
