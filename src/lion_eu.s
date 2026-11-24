# Reconstructed lion.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitLion_:
    {noimm8s} mov word ptr [_LionCount], 0x28
    ret
BuildLion_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov edi, edx
    mov dword ptr [esp], ebx
    mov ebp, ecx
    mov dx, word ptr [_LionCount]
    dec edx
    mov word ptr [_LionCount], dx
    mov dword ptr [esp + 4], edx
    test dx, dx
    {disp32} jl lion_at_0216
    movsx ebx, ax
    cmp ebx, -1
    jne lion_at_0050
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x68
    call insertsprite_
    mov esi, eax
    jmp lion_at_0091
lion_at_0050:
    mov eax, ebx
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 0x68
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
lion_at_0091:
    test si, si
    jl lion_at_00a0
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl lion_at_00b6
lion_at_00a0:
    {noimm8s} mov ecx, 0x6b
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12460
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12467
    xor eax, eax
    call __assert_
lion_at_00b6:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    mov eax, dword ptr [esp]
    mov dword ptr [ebx + _sprite], edi
    mov dword ptr [ebx + _sprite + 4], eax
    {noimm8s} mov ecx, 0x101
    mov dword ptr [ebx + _sprite + 8], ebp
    mov dl, 0x3c
    mov word ptr [ebx + _sprite + 12], cx
    mov byte ptr [ebx + _sprite + 16], dl
    mov ah, 0xf4
    mov dh, 0x28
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
    xor edi, edi
    mov word ptr [ebx + _sprite + 37], ax
    {noimm8s} mov eax, 0xffffffff
    mov word ptr [ebx + _sprite + 39], di
    mov word ptr [ebx + _sprite + 41], ax
    {noimm8s} mov eax, 3
    movsx edi, word ptr [esp + 4]
    call GrabTimeSlot_
    mov eax, edi
    xor edx, edx
    shl eax, 4
    {noimm8s} mov ecx, 0x1f4
    mov word ptr [eax + _LionList + 4], dx
    mov word ptr [eax + _LionList], cx
    mov word ptr [eax + _LionList + 2], dx
    mov word ptr [eax + _LionList + 6], si
    {noimm8s} mov ecx, 0xffffffff
    xor esi, esi
    mov word ptr [eax + _LionList + 8], cx
    mov word ptr [eax + _LionList + 12], si
    mov ecx, dword ptr [esp + 4]
    mov word ptr [eax + _LionList + 10], cx
    mov ax, word ptr [ebx + _sprite + 37]
    mov ecx, edi
    dec eax
    {noimm8s} or ecx, 0x130000
    cwde
    mov edx, ecx
    call AddRunRec_
    mov edx, ecx
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [edi*2 + _MoveHook], ax
    mov di, word ptr [_nCreaturesLeft]
    inc edi
    mov eax, ecx
    mov word ptr [_nCreaturesLeft], di
    jmp lion_at_021b
lion_at_0216:
    {noimm8s} mov eax, 0xffffffff
lion_at_021b:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 8
lion_dispatch_0224:
    .long lion_at_03ea
lion_dispatch_0228:
    .long lion_at_03ea
lion_dispatch_022c:
    .long lion_at_0550
lion_dispatch_0230:
    .long lion_at_075a
lion_dispatch_0234:
    .long lion_at_0875
lion_dispatch_0238:
    .long lion_at_0935
lion_dispatch_023c:
    .long lion_at_0ae3
lion_dispatch_0240:
    .long lion_at_0bcc
lion_dispatch_0244:
    .long lion_at_08cc
lion_dispatch_0248:
    .long lion_at_08fe
lion_dispatch_024c:
    .long lion_at_0832
lion_dispatch_0250:
    .long lion_at_0832
FuncLion_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x48
    mov esi, eax
    mov dword ptr [esp + 0xc], edx
    movsx eax, bx
    xor edx, edx
    mov ax, word ptr [eax*8 + _RunData]
    mov dword ptr [esp + 0x40], edx
    mov dword ptr [esp + 0x34], eax
    test ax, ax
    jl lion_at_0281
    cwde
    cmp eax, 0x28
    jl lion_at_0297
lion_at_0281:
    {noimm8s} mov ecx, 0xc5
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12460
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12492
    xor eax, eax
    call __assert_
lion_at_0297:
    movsx eax, word ptr [esp + 0x34]
    shl eax, 4
    mov dx, word ptr [eax + _LionList + 6]
    mov dword ptr [esp + 0x38], edx
    movsx edx, dx
    imul ecx, edx, 0x2b
    mov ebx, esi
    {noimm8s} and ebx, 0x7f0000
    mov di, word ptr [eax + _LionList + 4]
    {noimm8s} add ecx, OFFSET FLAT:_sprite
    {noimm8s} cmp ebx, 0x80000
    jb lion_at_02f6
    {disp32} jbe lion_at_0c41
    {noimm8s} cmp ebx, 0x90000
    {disp32} jb lion_at_0e34
    {disp32} jbe lion_at_0e04
    {noimm8s} cmp ebx, 0xa0000
    {disp32} je lion_at_0c36
    {disp32} jmp lion_at_0e34
lion_at_02f6:
    {noimm8s} cmp ebx, 0x20000
    {disp32} jne lion_at_0e34
    movsx eax, di
    cmp eax, 7
    je lion_at_0311
    mov eax, edx
    call Gravity_
lion_at_0311:
    movsx ecx, word ptr [esp + 0x34]
    shl ecx, 4
    movsx edx, word ptr [ecx + _LionList + 4]
    mov ax, word ptr [_SeqOffsets + 80]
    add ax, word ptr [edx*4 + _ActionSeq]
    movsx edx, word ptr [ecx + _LionList + 2]
    movsx esi, ax
    mov dword ptr [esp + 0x3c], eax
    mov eax, esi
    call GetSeqPicnum2_
    mov ebx, eax
    movsx eax, word ptr [esp + 0x38]
    imul edx, eax, 0x2b
    mov word ptr [edx + _sprite + 21], bx
    mov edx, esi
    movsx ebx, word ptr [ecx + _LionList + 2]
    call MoveSequence_
    mov ax, word ptr [ecx + _LionList + 2]
    inc eax
    mov dx, word ptr [esi*2 + _SeqSize]
    mov word ptr [ecx + _LionList + 2], ax
    cmp ax, dx
    jl lion_at_038f
    xor ebx, ebx
    mov word ptr [ecx + _LionList + 2], bx
    {noimm8s} mov dword ptr [esp + 0x40], 1
lion_at_038f:
    movsx ebx, word ptr [esp + 0x34]
    movsx eax, word ptr [esp + 0x3c]
    shl ebx, 4
    movsx eax, word ptr [eax*2 + _SeqBase]
    movsx edx, word ptr [ebx + _LionList + 2]
    add eax, edx
    mov ax, word ptr [eax*2 + _FrameFlag]
    movsx ebp, word ptr [esp + 0x38]
    mov dword ptr [esp + 0x44], eax
    mov eax, ebp
    mov si, word ptr [ebx + _LionList + 8]
    call MoveCreatureWithCaution_
    mov dword ptr [esp + 0x10], eax
    cmp di, 0xb
    {disp32} ja lion_at_0e48
    xor edx, edx
    mov dx, di
    imul ecx, ebp, 0x2b
    jmp dword ptr cs:[edx*4 + lion_dispatch_0224]
lion_at_03ea:
    movsx ebx, word ptr [esp + 0x34]
    shl ebx, 4
    mov ax, word ptr [ebx + _LionList + 10]
    xor ah, ah
    and al, 0x1f
    movsx edx, ax
    mov eax, dword ptr [_totalmoves]
    and eax, 0x1f
    cmp edx, eax
    {disp32} jne lion_at_049d
    test si, si
    {disp32} jge lion_at_049d
    movsx ecx, word ptr [esp + 0x38]
    {noimm8s} mov edx, 0x28
    mov eax, ecx
    call FindPlayer_
    mov esi, eax
    test ax, ax
    jl lion_at_049d
    xor eax, eax
    mov edx, ecx
    mov ax, word ptr [_StaticSound + 48]
    call D3PlayFX_
    {noimm8s} mov word ptr [ebx + _LionList + 4], 2
    imul eax, ecx, 0x2b
    xor edx, edx
    mov word ptr [ebx + _LionList + 2], dx
    movsx edx, word ptr [eax + _sprite + 23]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 1
    mov word ptr [eax + _sprite + 25], dx
    movsx edx, word ptr [eax + _sprite + 23]
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 1
    mov word ptr [ebx + _LionList + 8], si
    mov word ptr [eax + _sprite + 27], dx
    {disp32} jmp lion_at_0e48
lion_at_049d:
    test di, di
    {disp32} je lion_at_0e48
    movsx eax, word ptr [esp + 0x34]
    shl eax, 4
    mov bx, word ptr [eax + _LionList + 12]
    dec ebx
    mov word ptr [eax + _LionList + 12], bx
    test bx, bx
    {disp32} jg lion_at_0e48
    call RandomBit_
    test eax, eax
    jne lion_at_04e9
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    xor esi, esi
    mov word ptr [eax + _sprite + 27], si
    mov word ptr [eax + _sprite + 25], si
    jmp lion_at_053a
lion_at_04e9:
    call RandomWord_
    and ah, 7
    mov edx, eax
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 23], dx
    movsx edx, dx
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 1
    mov word ptr [eax + _sprite + 25], dx
    movsx edx, word ptr [eax + _sprite + 23]
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 1
    mov word ptr [eax + _sprite + 27], dx
lion_at_053a:
    movsx eax, word ptr [esp + 0x34]
    shl eax, 4
    {noimm8s} mov word ptr [eax + _LionList + 12], 0x64
    {disp32} jmp lion_at_0e48
lion_at_0550:
    mov ax, word ptr [ebx + _LionList + 10]
    xor ah, ah
    and al, 0x1f
    movsx edx, ax
    mov eax, dword ptr [_totalmoves]
    and eax, 0x1f
    cmp eax, edx
    {disp32} jne lion_at_0619
    movsx edx, si
    mov eax, ebp
    call PlotCourseToSprite_
    mov ax, word ptr [ecx + _sprite + 23]
    movsx edx, word ptr [ecx + _sprite + 12]
    and al, 0xf8
    {noimm8s} test edx, 0xffff8000
    je lion_at_05d0
    movsx edx, ax
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    mov bx, word ptr [edx*2 + _sintable]
    movsx edx, word ptr [esp + 0x38]
    imul edx, edx, 0x2b
    and ah, 7
    add ebx, ebx
    cwde
    mov word ptr [edx + _sprite + 25], bx
    mov dx, word ptr [eax*2 + _sintable]
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    add edx, edx
    jmp lion_at_0612
lion_at_05d0:
    movsx edx, ax
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 1
    mov ebx, edx
    movsx edx, word ptr [esp + 0x38]
    imul edx, edx, 0x2b
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 1
    mov word ptr [edx + _sprite + 25], bx
    mov edx, eax
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
lion_at_0612:
    mov word ptr [eax + _sprite + 27], dx
lion_at_0619:
    mov eax, dword ptr [esp + 0x10]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb lion_at_07b2
    {disp32} jbe lion_at_06ff
    {noimm8s} cmp eax, 0xc000
    {disp32} jne lion_at_07b2
    mov edx, dword ptr [esp + 0x10]
    movsx eax, si
    {noimm8s} and edx, 0x3fff
    cmp edx, eax
    {disp32} jne lion_at_06ff
    movsx ebx, word ptr [esp + 0x38]
    imul ebx, ebx, 0x2b
    movsx edx, word ptr [ebx + _sprite + 12]
    {noimm8s} test edx, 0xffff8000
    je lion_at_069f
    movsx eax, word ptr [esp + 0x34]
    {noimm8s} mov ecx, 9
    mov dh, byte ptr [ebx + _sprite + 13]
    shl eax, 4
    and dh, 0x7f
    mov word ptr [eax + _LionList + 4], cx
    mov byte ptr [ebx + _sprite + 13], dh
    xor eax, eax
    mov word ptr [ebx + _sprite + 27], ax
    mov word ptr [ebx + _sprite + 25], ax
    jmp lion_at_06e9
lion_at_069f:
    imul eax, eax, 0x2b
    mov ecx, dword ptr [ebx + _sprite + 4]
    mov ebp, dword ptr [ebx + _sprite]
    mov edx, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite]
    sub edx, ecx
    sub eax, ebp
    call getangle_
    movsx ebx, word ptr [ebx + _sprite + 23]
    mov edx, eax
    mov eax, ebx
    call AngleDiff_
    cmp eax, 0x40
    jge lion_at_06e9
    movsx eax, word ptr [esp + 0x34]
    shl eax, 4
    {noimm8s} mov word ptr [eax + _LionList + 4], 3
lion_at_06e9:
    movsx eax, word ptr [esp + 0x34]
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _LionList + 2], dx
    {disp32} jmp lion_at_07b2
lion_at_06ff:
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 23]
    inc dh
    and dh, 7
    mov word ptr [eax + _sprite + 23], dx
    movsx edx, dx
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 1
    mov word ptr [eax + _sprite + 25], dx
    mov dx, word ptr [eax + _sprite + 23]
    and dh, 7
    movsx edx, dx
    movsx edx, word ptr [edx*2 + _sintable]
    sar edx, 1
    mov word ptr [eax + _sprite + 27], dx
    jmp lion_at_07b2
lion_at_075a:
    movsx ecx, si
    cmp ecx, -1
    je lion_at_079a
    mov edx, ecx
    mov eax, ebp
    call PlotCourseToSprite_
    {noimm8s} cmp eax, 0x300
    jge lion_at_078f
    mov eax, dword ptr [esp + 0x44]
    xor ah, ah
    and al, 0x80
    cwde
    test eax, eax
    je lion_at_07b2
    {noimm8s} mov ebx, 0xa
    mov edx, ebp
    mov eax, ecx
    call DamageEnemy_
    jmp lion_at_07b2
lion_at_078f:
    {noimm8s} mov word ptr [ebx + _LionList + 4], 2
    jmp lion_at_07b2
lion_at_079a:
    {noimm8s} mov ecx, 1
    {noimm8s} mov eax, 0x32
    mov word ptr [ebx + _LionList + 4], cx
    mov word ptr [ebx + _LionList + 12], ax
lion_at_07b2:
    movsx eax, di
    cmp eax, 1
    {disp32} je lion_at_0e48
    movsx eax, si
    cmp eax, -1
    {disp32} je lion_at_0e48
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} jne lion_at_0e48
    movsx eax, word ptr [esp + 0x34]
    {noimm8s} mov ebx, 1
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _LionList + 4], bx
    {noimm8s} mov esi, 0x64
    mov word ptr [eax + _LionList + 2], cx
    {noimm8s} mov edi, 0xffffffff
    mov word ptr [eax + _LionList + 12], si
    mov word ptr [eax + _LionList + 8], di
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 27], cx
    mov word ptr [eax + _sprite + 25], cx
    {disp32} jmp lion_at_0e48
lion_at_0832:
    cmp word ptr [esp + 0x40], 0
    {disp32} je lion_at_0e48
    movsx edx, word ptr [esp + 0x38]
    imul edx, edx, 0x2b
    movsx eax, word ptr [edx + _sprite + 31]
    call SubRunRec_
    movsx eax, word ptr [esp + 0x34]
    movsx eax, word ptr [eax*2 + _MoveHook]
    {noimm8s} mov edi, 0xffff8000
    call SubRunRec_
    mov word ptr [edx + _sprite + 12], di
    {disp32} jmp lion_at_0e48
lion_at_0875:
    cmp word ptr [esp + 0x40], 0
    je lion_at_0892
    {noimm8s} mov esi, 2
    xor edi, edi
    mov word ptr [ebx + _LionList + 4], si
    mov word ptr [ebx + _LionList + 2], di
lion_at_0892:
    test byte ptr [esp + 0x12], 2
    {disp32} je lion_at_0e48
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 25]
    mov bx, word ptr [eax + _sprite + 27]
    sar dx, 1
    sar bx, 1
    mov word ptr [eax + _sprite + 25], dx
    mov word ptr [eax + _sprite + 27], bx
    {disp32} jmp lion_at_0e48
lion_at_08cc:
    cmp word ptr [esp + 0x40], 0
    {disp32} je lion_at_0e48
    {noimm8s} mov word ptr [ebx + _LionList + 4], 2
    mov ah, byte ptr [ecx + _sprite + 13]
    xor edx, edx
    or ah, 0x80
    mov word ptr [ebx + _LionList + 2], dx
    mov byte ptr [ecx + _sprite + 13], ah
    {disp32} jmp lion_at_0e48
lion_at_08fe:
    cmp word ptr [esp + 0x40], 0
    {disp32} je lion_at_0e48
    mov dx, word ptr [ecx + _sprite + 12]
    xor esi, esi
    {noimm8s} or edx, 0x101
    mov word ptr [ebx + _LionList + 2], si
    mov word ptr [ecx + _sprite + 12], dx
    {noimm8s} mov word ptr [ebx + _LionList + 4], 2
    {disp32} jmp lion_at_0e48
lion_at_0935:
    mov si, word ptr [ebx + _LionList + 12]
    dec esi
    mov word ptr [ebx + _LionList + 12], si
    test si, si
    {disp32} jg lion_at_0e48
    {noimm8s} mov word ptr [ecx + _sprite + 29], 0xf060
    xor edx, edi
    mov eax, dword ptr [ecx + _sprite + 4]
    mov edi, dword ptr [ecx + _sprite]
    mov dword ptr [esp + 0x1c], eax
    mov eax, ebp
    mov word ptr [ebx + _LionList + 12], dx
    call GetSpriteHeight_
    sar eax, 1
    mov edx, dword ptr [ecx + _sprite + 8]
    {noimm8s} mov ebp, 0x7fffffff
    sub edx, eax
    mov ax, word ptr [ecx + _sprite + 33]
    mov dword ptr [esp + 0x18], ebp
    mov dword ptr [esp + 0x2c], eax
    mov ax, word ptr [ecx + _sprite + 23]
    mov dword ptr [esp + 0x14], edx
    mov esi, eax
    xor ebp, ebp
    {noimm8s} sub esi, 0x200
    mov dword ptr [esp + 0x30], eax
    {noimm8s} and esi, 0x7ff
lion_at_09b3:
    mov eax, esp
    push eax
    lea eax, [esp + 8]
    push eax
    lea eax, [esp + 0x10]
    push eax
    lea eax, [esp + 0x2c]
    push eax
    lea eax, [esp + 0x38]
    push eax
    lea eax, [esp + 0x38]
    push eax
    mov eax, esi
    and ah, 7
    cwde
    push 0
    movsx eax, word ptr [eax*2 + _sintable]
    push eax
    movsx eax, si
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx ecx, word ptr [esp + 0x4c]
    movsx eax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [esp + 0x34]
    push eax
    mov edx, dword ptr [esp + 0x40]
    mov eax, edi
    call hitscan_
    movsx eax, word ptr [esp + 0x28]
    cmp eax, -1
    jle lion_at_0a44
    mov eax, dword ptr [esp + 8]
    sub eax, edi
    mov edx, dword ptr [esp + 0x1c]
    test eax, eax
    jns lion_at_0a24
    neg eax
lion_at_0a24:
    mov ebx, eax
    mov eax, dword ptr [esp + 4]
    sub eax, edx
    mov ecx, dword ptr [esp + 0x18]
    test eax, eax
    jns lion_at_0a36
    neg eax
lion_at_0a36:
    add ebx, eax
    cmp ebx, ecx
    jge lion_at_0a44
    mov dword ptr [esp + 0x18], ebx
    mov dword ptr [esp + 0x30], esi
lion_at_0a44:
    {noimm8s} add esi, 0x100
    inc ebp
    {noimm8s} and esi, 0x7ff
    cmp ebp, 5
    {disp32} jl lion_at_09b3
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    mov edx, dword ptr [esp + 0x30]
    mov word ptr [eax + _sprite + 23], dx
lion_at_0a6d:
    movsx eax, word ptr [esp + 0x34]
    {noimm8s} mov ebx, 6
    shl eax, 4
    movsx edx, word ptr [esp + 0x38]
    mov word ptr [eax + _LionList + 4], bx
    imul eax, edx, 0x2b
    mov cx, word ptr [eax + _sprite + 23]
    movsx ebx, cx
    {noimm8s} add ebx, 0x200
    {noimm8s} and ebx, 0x7ff
    movsx ebx, word ptr [ebx*2 + _sintable]
    mov esi, ebx
    sar esi, 3
    sub ebx, esi
    and ch, 7
    mov word ptr [eax + _sprite + 25], bx
    movsx ebx, cx
    movsx ebx, word ptr [ebx*2 + _sintable]
    mov ecx, ebx
    sar ecx, 3
    sub ebx, ecx
    mov word ptr [eax + _sprite + 27], bx
    xor eax, eax
    mov ax, word ptr [_StaticSound + 48]
    call D3PlayFX_
    {disp32} jmp lion_at_0e48
lion_at_0ae3:
    {noimm8s} test eax, 0x30000
    je lion_at_0b04
    {noimm8s} mov eax, 2
    xor edx, edi
    mov word ptr [ebx + _LionList + 4], ax
    mov word ptr [ebx + _LionList + 2], dx
    {disp32} jmp lion_at_0e48
lion_at_0b04:
    mov edx, eax
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0x8000
    {disp32} jb lion_at_0e48
    jbe lion_at_0b90
    {noimm8s} cmp edx, 0xc000
    {disp32} jne lion_at_0e48
    mov edx, eax
    {noimm8s} and edx, 0x3fff
    movsx eax, si
    cmp edx, eax
    {disp32} jne lion_at_06ff
    imul eax, eax, 0x2b
    mov esi, dword ptr [ecx + _sprite + 4]
    mov edi, dword ptr [ecx + _sprite]
    mov edx, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite]
    sub edx, esi
    sub eax, edi
    call getangle_
    movsx ecx, word ptr [ecx + _sprite + 23]
    mov edx, eax
    mov eax, ecx
    call AngleDiff_
    cmp eax, 0x40
    {disp32} jge lion_at_0e48
    {noimm8s} mov ecx, 3
    xor esi, esi
    mov word ptr [ebx + _LionList + 4], cx
    mov word ptr [ebx + _LionList + 2], si
    {disp32} jmp lion_at_0e48
lion_at_0b90:
    mov eax, dword ptr [esp + 0x10]
    and ah, 0x3f
    {noimm8s} mov edi, 7
    cwde
    mov word ptr [ebx + _LionList + 4], di
    call GetWallNormal_
    add ah, 4
    and ah, 7
    mov word ptr [ecx + _sprite + 23], ax
    {noimm8s} mov eax, 4
    call RandomSize_
    mov word ptr [ebx + _LionList + 12], ax
    {disp32} jmp lion_at_0e48
lion_at_0bcc:
    mov di, word ptr [ebx + _LionList + 12]
    dec edi
    mov word ptr [ebx + _LionList + 12], di
    test di, di
    {disp32} jg lion_at_0e48
    xor edx, edx
    movsx eax, si
    mov word ptr [ebx + _LionList + 12], dx
    cmp eax, -1
    jle lion_at_0c00
    mov edx, eax
    mov eax, ebp
    call PlotCourseToSprite_
    jmp lion_at_0c20
lion_at_0c00:
    mov dx, word ptr [ecx + _sprite + 23]
    {noimm8s} mov eax, 9
    add dh, 3
    call RandomSize_
    add eax, edx
    and ah, 7
    mov word ptr [ecx + _sprite + 23], ax
lion_at_0c20:
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _sprite + 29], 0xfc18
    {disp32} jmp lion_at_0a6d
lion_at_0c36:
    mov eax, edx
    call CheckRadialDamage_
    mov dword ptr [esp + 0xc], eax
lion_at_0c41:
    cmp dword ptr [esp + 0xc], 0
    {disp32} je lion_at_0e48
    movsx edx, word ptr [esp + 0x34]
    shl edx, 4
    cmp word ptr [edx + _LionList], 0
    {disp32} jle lion_at_0e48
    mov eax, dword ptr [esp + 0xc]
    sub word ptr [edx + _LionList], ax
    cmp word ptr [edx + _LionList], 0
    jg lion_at_0ce5
    movsx ecx, word ptr [esp + 0x38]
    imul eax, ecx, 0x2b
    xor esi, esi
    mov word ptr [eax + _sprite + 29], si
    mov word ptr [eax + _sprite + 27], si
    mov word ptr [eax + _sprite + 25], si
    mov word ptr [edx + _LionList], si
    {noimm8s} and word ptr [eax + _sprite + 12], 0xfefe
    movsx eax, di
    dec word ptr [_nCreaturesLeft]
    cmp eax, 0xa
    {disp32} jge lion_at_0e48
    mov eax, ecx
    call DropMagic_
    {noimm8s} cmp ebx, 0xa0000
    sete al
    xor ah, ah
    {noimm8s} add eax, 0xa
    mov word ptr [edx + _LionList + 4], ax
    xor eax, eax
    mov word ptr [edx + _LionList + 2], ax
    {disp32} jmp lion_at_0e48
lion_at_0ce5:
    test si, si
    {disp32} jl lion_at_0e48
    movsx eax, si
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0xc7
    jge lion_at_0d09
    mov word ptr [edx + _LionList + 8], si
lion_at_0d09:
    movsx eax, di
    cmp eax, 6
    {disp32} je lion_at_0e48
    movsx ebx, word ptr [esp + 0x34]
    shl ebx, 4
    movsx edx, word ptr [ebx + _LionList]
    {noimm8s} mov eax, 8
    sar edx, 2
    call RandomSize_
    cmp eax, edx
    {disp32} jbe lion_at_0dd0
    {noimm8s} mov eax, 1
    call RandomSize_
    test eax, eax
    je lion_at_0d96
    movsx eax, word ptr [esp + 0x38]
    movsx edx, si
    call PlotCourseToSprite_
    {noimm8s} mov eax, 1
    call RandomSize_
    shl eax, 8
    mov dx, word ptr [ecx + 0x17]
    sub edx, eax
    {noimm8s} mov eax, 1
    call RandomSize_
    shl eax, 8
    add edx, eax
    {noimm8s} mov word ptr [ebx + _LionList + 4], 5
    {noimm8s} mov eax, 3
    call RandomSize_
    mov word ptr [ebx + _LionList + 12], ax
    mov word ptr [ecx + 0x17], dx
    jmp lion_at_0df1
lion_at_0d96:
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    xor edi, edi
    mov word ptr [eax + _sprite + 27], di
    {noimm8s} mov esi, 8
    mov cx, word ptr [eax + _sprite + 12]
    mov word ptr [eax + _sprite + 25], di
    {noimm8s} and ecx, 0xfffffefe
    mov word ptr [ebx + _LionList + 4], si
    mov word ptr [eax + _sprite + 12], cx
    jmp lion_at_0df1
lion_at_0dd0:
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [ebx + _LionList + 4], 4
    xor ebx, ebx
    mov word ptr [eax + _sprite + 27], bx
    mov word ptr [eax + _sprite + 25], bx
lion_at_0df1:
    movsx eax, word ptr [esp + 0x34]
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _LionList + 2], dx
    jmp lion_at_0e48
lion_at_0e04:
    movsx edx, di
    movsx ebx, word ptr [eax + _LionList + 2]
    mov di, word ptr [_SeqOffsets + 80]
    mov cx, word ptr [edx*4 + _ActionSeq]
    movsx eax, si
    add edi, ecx
    movsx ecx, word ptr [edx*4 + _ActionSeq + 2]
    movsx edx, di
    call PlotSequence_
    jmp lion_at_0e48
lion_at_0e34:
    {noimm8s} and esi, 0x7f0000
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 12516
    call DebugOut_
    add esp, 8
lion_at_0e48:
    add esp, 0x48
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
