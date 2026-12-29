# Reconstructed snake.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitSnakes_:
    push ebx
    push edx
    xor edx, edx
    xor eax, eax
    mov dword ptr [_nSnakeCount], edx
    jmp snake_at_0017
snake_at_000e:
    mov word ptr [edx*2 + _SnakeFree], ax
    inc eax
snake_at_0017:
    movsx edx, ax
    cmp edx, 0x32
    jl snake_at_000e
    {noimm8s} mov ebx, 0x10
    {noimm8s} mov eax, OFFSET FLAT:_nPlayerSnake
    mov dword ptr [_nSnakesFree], edx
    xor edx, edx
    call memset_
    pop edx
    pop ebx
    ret
GrabSnake_:
    push edx
    mov edx, dword ptr [_nSnakesFree]
    dec edx
    mov ax, word ptr [edx*2 + _SnakeFree]
    mov dword ptr [_nSnakesFree], edx
    pop edx
    ret
DestroySnake_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    cwde
    shl eax, 5
    movsx eax, word ptr [eax + _SnakeList + 20]
    xor ebx, ebx
    call SubRunRec_
snake_at_0069:
    movsx eax, si
    shl eax, 5
    mov ax, word ptr [ebx + eax + _SnakeList + 2]
    movsx ecx, ax
    imul edx, ecx, 0x2b
    mov ax, word ptr [edx + _sprite + 37]
    dec eax
    cwde
    call DoSubRunRec_
    movsx eax, word ptr [edx + _sprite + 31]
    call DoSubRunRec_
    mov eax, ecx
    add ebx, 2
    call mydeletesprite_
    cmp ebx, 0x10
    jne snake_at_0069
    mov eax, dword ptr [_nSnakesFree]
    inc eax
    mov dx, word ptr [_nSnakeCam]
    mov word ptr [eax*2 + _nSnakePlayer + 98], si
    mov dword ptr [_nSnakesFree], eax
    cmp si, dx
    jne snake_at_00e2
    {noimm8s} mov ebx, 0xffffffff
    mov cx, word ptr [_bFullScreen]
    mov word ptr [_nSnakeCam], bx
    test cx, cx
    jne snake_at_00e2
    call RefreshStatus_
snake_at_00e2:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ExplodeSnakeSprite_:
    push ebx
    push ecx
    push esi
    push edi
    mov ecx, eax
    movsx ebx, dx
    mov si, word ptr [ebx*2 + _nPlayerDouble]
    mov ax, word ptr [_BulletInfo + 160]
    test si, si
    jle snake_at_0105
    add eax, eax
snake_at_0105:
    movsx edi, cx
    imul esi, edi, 0x2b
    movsx ebx, dx
    shl ebx, 6
    mov dx, word ptr [ebx + _PlayerList + 6]
    movsx ebx, word ptr [_BulletInfo + 176]
    mov cx, word ptr [esi + _sprite + 31]
    mov word ptr [esi + _sprite + 31], dx
    movsx edx, ax
    mov eax, edi
    call RadialDamageEnemy_
    push 4
    push 0x28
    movsx eax, word ptr [esi + _sprite + 33]
    mov edx, dword ptr [esi + _sprite + 8]
    push eax
    mov ebx, dword ptr [esi + _sprite + 4]
    mov word ptr [esi + _sprite + 31], cx
    push edx
    mov ecx, dword ptr [esi + _sprite]
    {noimm8s} mov eax, 0xffffffff
    push ebx
    {noimm8s} mov edx, 0x17
    xor ebx, ebx
    call BuildAnim_
    {noimm8s} push 0x80
    mov ecx, dword ptr [esi + _sprite + 8]
    mov ebx, dword ptr [esi + _sprite + 4]
    mov edx, dword ptr [esi + _sprite]
    movsx eax, word ptr [esi + _sprite + 33]
    call AddFlash_
    mov eax, edi
    call StopSpriteSound_
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
BuildSnake_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x40
    push eax
    push edx
    cmp dword ptr [_nSnakesFree], 0
    jne snake_at_01bb
    {noimm8s} mov edx, 0xffffffff
    {disp32} jmp snake_at_05ea
snake_at_01bb:
    movsx ebp, ax
    mov ebx, dword ptr [esp]
    mov eax, ebp
    xor edx, edx
    shl eax, 6
    {noimm8s} sub ebx, 0x500
    mov ax, word ptr [eax + _PlayerList + 6]
    mov dword ptr [esp], ebx
    mov dword ptr [esp + 0x28], eax
    mov ax, word ptr [ebp*2 + _nPlayerViewSect]
    xor ebx, ebx
    mov dword ptr [esp + 0x30], eax
    {noimm8s} mov eax, 0x15
    call GetSeqPicnum_
    mov dword ptr [esp + 0x3c], eax
    movsx eax, word ptr [esp + 0x28]
    imul eax, eax, 0x2b
    mov edx, dword ptr [eax + _sprite + 4]
    mov ecx, dword ptr [esp]
    mov dword ptr [esp + 0xc], edx
    mov edx, dword ptr [eax + _sprite + 8]
    add edx, ecx
    {noimm8s} sub edx, 0xa00
    mov dword ptr [esp + 8], edx
    lea edx, [esp + 0x10]
    push edx
    lea edx, [esp + 0x18]
    push edx
    lea edx, [esp + 0x20]
    push edx
    lea edx, [esp + 0x2c]
    push edx
    lea edx, [esp + 0x50]
    push edx
    lea edx, [esp + 0x40]
    mov bx, word ptr [eax + _sprite + 23]
    push edx
    mov edx, ebx
    and dh, 7
    movsx edx, dx
    push 0
    movsx edx, word ptr [edx*2 + _sintable]
    movsx edi, bx
    push edx
    lea edx, [edi + 0x200]
    mov esi, dword ptr [eax + _sprite]
    {noimm8s} and edx, 0x7ff
    movsx ecx, word ptr [eax + _sprite + 33]
    movsx edx, word ptr [edx*2 + _sintable]
    mov eax, esi
    push edx
    mov ebx, dword ptr [esp + 0x2c]
    mov edx, dword ptr [esp + 0x30]
    call hitscan_
    mov edx, dword ptr [esp + 0x18]
    sub edx, esi
    imul edx, edx
    mov eax, dword ptr [esp + 0x14]
    sub eax, dword ptr [esp + 0xc]
    imul eax, eax
    movsx ebx, word ptr [_sintable + 1024]
    add eax, edx
    sar ebx, 4
    call ksqrt_
    cmp eax, ebx
    jge snake_at_0310
    lea edx, [esp + 0x14]
    lea eax, [esp + 0x18]
    mov ebx, edi
    call BackUpBullet_
    movsx eax, word ptr [esp + 0x2c]
    {noimm8s} mov edx, 0xca
    call insertsprite_
    movsx ebx, ax
    imul edx, ebx, 0x2b
    mov eax, dword ptr [esp + 0x18]
    mov dword ptr [edx + _sprite], eax
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [edx + _sprite + 4], eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [edx + _sprite + 8], eax
    mov edx, ebp
    mov eax, ebx
    call ExplodeSnakeSprite_
    mov eax, ebx
    {noimm8s} mov edx, 0xffffffff
    call mydeletesprite_
    {disp32} jmp snake_at_05ea
snake_at_0310:
    mov edx, dword ptr [esp + 0x20]
    test dx, dx
    jl snake_at_0338
    movsx eax, dx
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    cmp eax, 0x5a
    jl snake_at_0338
    {noimm8s} cmp eax, 0xc7
    jg snake_at_0338
    mov dword ptr [esp + 0x24], edx
    jmp snake_at_034b
snake_at_0338:
    movsx eax, word ptr [esp + 4]
    shl eax, 5
    mov ax, word ptr [eax + _sPlayerInput + 12]
    mov dword ptr [esp + 0x24], eax
snake_at_034b:
    call GrabSnake_
    mov dword ptr [esp + 0x34], eax
    xor edi, edi
    {noimm8s} mov eax, 3
    mov dword ptr [esp + 0x1c], edi
    call GrabTimeSlot_
    mov al, byte ptr [esp + 0x1c]
    add al, al
    xor ebp, ebp
    mov byte ptr [esp + 0x44], al
snake_at_0370:
    movsx eax, word ptr [esp + 0x30]
    {noimm8s} mov edx, 0xca
    call insertsprite_
    mov esi, eax
    test ax, ax
    jl snake_at_038e
    cwde
    {noimm8s} cmp eax, 0x1000
    jl snake_at_03a4
snake_at_038e:
    {noimm8s} mov ecx, 0xcd
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6224
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6232
    xor eax, eax
    call __assert_
snake_at_03a4:
    movsx eax, si
    imul eax, eax, 0x2b
    mov edx, dword ptr [esp + 0x28]
    mov word ptr [eax + _sprite + 31], dx
    mov edx, dword ptr [esp + 0x3c]
    mov word ptr [eax + _sprite + 21], dx
    cmp dword ptr [esp + 0x1c], 0
    jne snake_at_0415
    movsx ebx, word ptr [esp + 0x28]
    imul ebx, ebx, 0x2b
    mov edx, dword ptr [ebx + _sprite]
    mov ecx, dword ptr [ebx + _sprite + 4]
    mov dword ptr [eax + _sprite], edx
    mov dword ptr [eax + _sprite + 4], ecx
    mov edx, dword ptr [ebx + _sprite + 8]
    add edx, dword ptr [esp]
    mov bl, 0x20
    mov dword ptr [eax + _sprite + 8], edx
    mov byte ptr [eax + _sprite + 17], bl
    mov dword ptr [esp + 0x38], esi
    mov dx, word ptr [eax + _sprite + 33]
    mov byte ptr [eax + _sprite + 18], bl
    mov dword ptr [esp + 0x30], edx
    jmp snake_at_045b
snake_at_0415:
    movsx ebx, word ptr [esp + 0x38]
    imul ebx, ebx, 0x2b
    mov edx, dword ptr [ebx + _sprite]
    mov dword ptr [eax + _sprite], edx
    mov edx, dword ptr [ebx + _sprite + 4]
    mov dword ptr [eax + _sprite + 4], edx
    mov edx, dword ptr [ebx + _sprite + 8]
    mov dword ptr [eax + _sprite + 8], edx
    mov dl, byte ptr [esp + 0x44]
    mov dh, byte ptr [esp + 0x1c]
    mov bl, 0x28
    add dl, dh
    sub bl, dl
    mov byte ptr [eax + _sprite + 17], bl
    mov byte ptr [eax + _sprite + 18], bl
snake_at_045b:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    mov byte ptr [ebx + _sprite + 16], 0xa
    movsx eax, word ptr [esp + 0x28]
    imul eax, eax, 0x2b
    xor ecx, ecx
    mov word ptr [ebx + _sprite + 12], cx
    mov byte ptr [ebx + _sprite + 14], 0xc0
    xor ch, ch
    mov byte ptr [ebx + _sprite + 15], ch
    mov byte ptr [ebx + _sprite + 19], ch
    mov byte ptr [ebx + _sprite + 20], ch
    mov ax, word ptr [eax + _sprite + 23]
    xor edi, edi
    mov word ptr [ebx + _sprite + 23], ax
    xor dl, dl
    mov word ptr [ebx + _sprite + 25], di
    xor dh, dh
    mov word ptr [ebx + _sprite + 27], di
    xor cl, cl
    mov word ptr [ebx + _sprite + 29], dx
    call HeadRun_
    {noimm8s} mov edi, 0xffffffff
    mov word ptr [ebx + _sprite + 39], cx
    inc eax
    mov word ptr [ebx + _sprite + 41], di
    movsx edi, word ptr [esp + 0x34]
    mov word ptr [ebx + _sprite + 37], ax
    mov edx, edi
    mov eax, dword ptr [esp + 0x1c]
    shl edx, 8
    mov ecx, edi
    or edx, eax
    mov ax, word ptr [ebx + _sprite + 37]
    shl ecx, 5
    dec eax
    {noimm8s} or edx, 0x110000
    cwde
    mov word ptr [ecx + ebp + _SnakeList + 2], si
    call AddRunRec_
    add byte ptr [esp + 0x44], 2
    mov edx, dword ptr [esp + 0x1c]
    add ebp, 2
    inc edx
    mov word ptr [ebx + _sprite + 31], ax
    mov dword ptr [esp + 0x1c], edx
    cmp edx, 8
    {disp32} jl snake_at_0370
    mov edx, edi
    movsx eax, word ptr [_NewRun]
    {noimm8s} or edx, 0x110000
    mov bl, 2
    call AddRunRec_
    mov word ptr [ecx + _SnakeList + 20], ax
    mov dl, 5
    mov byte ptr [ecx + _SnakeList + 23], bl
    mov bh, 4
    mov byte ptr [ecx + _SnakeList + 27], dl
    mov al, 6
    mov byte ptr [ecx + _SnakeList + 24], bh
    mov byte ptr [ecx + _SnakeList + 25], al
    mov ah, 7
    mov byte ptr [ecx + _SnakeList + 26], ah
    mov byte ptr [ecx + _SnakeList + 28], al
    mov byte ptr [ecx + _SnakeList + 29], ah
    mov eax, dword ptr [esp + 0x24]
    mov word ptr [ecx + _SnakeList], ax
    {noimm8s} mov eax, 0x4b0
    xor edx, edx
    mov word ptr [ecx + _SnakeList + 18], ax
    mov eax, dword ptr [esp + 4]
    mov word ptr [ecx + _SnakeList + 30], dx
    mov word ptr [edi*2 + _nSnakePlayer], ax
    cwde
    mov edx, dword ptr [esp + 0x34]
    mov bx, word ptr [_bSnakeCam]
    mov word ptr [eax*2 + _nPlayerSnake], dx
    test bx, bx
    je snake_at_05d6
    cmp word ptr [_nSnakeCam], 0
    jge snake_at_05d6
    mov word ptr [_nSnakeCam], dx
snake_at_05d6:
    xor eax, eax
    movsx edx, word ptr [esp + 0x38]
    mov ax, word ptr [_StaticSound + 12]
    call D3PlayFX_
    mov edx, esi
snake_at_05ea:
    mov eax, edx
    add esp, 0x48
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
FindSnakeEnemy_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0x10
    push eax
    movsx edx, ax
    movsx eax, word ptr [edx*2 + _nSnakePlayer]
    shl eax, 6
    mov ax, word ptr [eax + _PlayerList + 6]
    mov dword ptr [esp + 0x10], eax
    mov eax, edx
    shl eax, 5
    mov ax, word ptr [eax + _SnakeList + 2]
    mov dword ptr [esp + 0xc], eax
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov esi, 0x800
    mov dx, word ptr [eax + _sprite + 23]
    movsx ebx, word ptr [eax + _sprite + 33]
    mov dword ptr [esp + 8], edx
    {noimm8s} mov edx, 0xffffffff
    mov bx, word ptr [ebx*2 + _headspritesect]
    mov dword ptr [esp + 4], edx
    {disp32} jmp snake_at_06c3
snake_at_0658:
    movsx edx, bx
    imul eax, edx, 0x2b
    movsx ecx, word ptr [eax + _sprite + 35]
    mov di, word ptr [edx*2 + _nextspritesect]
    cmp ecx, 0x5a
    jl snake_at_06c1
    {noimm8s} cmp ecx, 0x96
    jge snake_at_06c1
    mov cx, word ptr [eax + _sprite + 12]
    {noimm8s} and ecx, 0x101
    movsx ecx, cx
    test ecx, ecx
    je snake_at_06c1
    cmp bx, word ptr [esp + 0x10]
    je snake_at_06c1
    movsx eax, word ptr [eax + _sprite + 12]
    test ah, 0x80
    jne snake_at_06c1
    movsx eax, word ptr [esp + 0xc]
    call GetAngleToSprite_
    mov edx, dword ptr [esp + 8]
    sub edx, eax
    mov eax, edx
    and ah, 7
    cmp ax, si
    jge snake_at_06c1
    mov dword ptr [esp + 4], ebx
    mov esi, eax
snake_at_06c1:
    mov ebx, edi
snake_at_06c3:
    test bx, bx
    jge snake_at_0658
    movsx eax, word ptr [esp + 4]
    cmp eax, -1
    je snake_at_06df
    movsx eax, word ptr [esp]
    shl eax, 5
    mov edx, dword ptr [esp + 4]
    jmp snake_at_0705
snake_at_06df:
    movsx eax, word ptr [esp]
    shl eax, 5
    mov bx, word ptr [eax + _SnakeList]
    dec ebx
    movsx edx, bx
    mov word ptr [eax + _SnakeList], bx
    cmp edx, -0x19
    jge snake_at_070c
    mov edx, dword ptr [esp + 0x10]
    mov dword ptr [esp + 4], edx
snake_at_0705:
    mov word ptr [eax + _SnakeList], dx
snake_at_070c:
    mov eax, dword ptr [esp + 4]
    add esp, 0x14
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
FuncSnake_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x44
    mov edx, eax
    {noimm8s} and edx, 0x7f0000
    {noimm8s} cmp edx, 0x90000
    jb snake_at_0747
    {disp32} jbe snake_at_0ac1
    {noimm8s} cmp edx, 0xa0000
    {disp32} je snake_at_0b1a
    {disp32} jmp snake_at_0b07
snake_at_0747:
    {noimm8s} cmp edx, 0x20000
    {disp32} jne snake_at_0b07
    movsx eax, bx
    mov edi, dword ptr [eax*8 + _RunData]
    {noimm8s} and edi, 0xffff
    test edi, edi
    jl snake_at_076c
    cmp edi, 0x32
    jl snake_at_0782
snake_at_076c:
    {noimm8s} mov ecx, 0x169
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6224
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6257
    xor eax, eax
    call __assert_
snake_at_0782:
    mov ecx, edi
    shl ecx, 5
    mov dx, word ptr [ecx + _SnakeList + 2]
    mov ax, word ptr [_SeqOffsets + 40]
    mov dword ptr [esp + 0x38], edx
    xor ebx, ebx
    movsx esi, word ptr [esp + 0x38]
    movsx edx, ax
    mov eax, esi
    call MoveSequence_
    mov ax, word ptr [ecx + _SnakeList]
    test ax, ax
    {disp32} jge snake_at_084b
snake_at_07b9:
    movsx esi, word ptr [esp + 0x38]
    imul eax, esi, 0x2b
    mov bx, word ptr [eax + _sprite + 23]
    movsx eax, bx
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, edx
    shl eax, 2
    add eax, edx
    shl eax, 3
    mov ebp, eax
    shl ebp, 4
    and bh, 7
    sub ebp, eax
    movsx eax, bx
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, edx
    shl eax, 2
    add eax, edx
    shl eax, 3
    mov ebx, eax
    shl ebx, 4
    sub ebx, eax
    mov eax, edi
    shl eax, 5
    mov ax, word ptr [eax + _SnakeList + 30]
    push 1
    and ah, 7
    push 0
    cwde
    push 0
    movsx ecx, word ptr [eax*2 + _sintable]
    mov edx, ebp
    sar ecx, 5
    mov eax, esi
    call movesprite_
    mov dword ptr [esp + 0xc], eax
    movsx eax, di
    xor ebx, ebx
    call FindSnakeEnemy_
    mov dword ptr [esp + 0x28], ebx
    jmp snake_at_08a6
snake_at_084b:
    movsx edx, ax
    imul eax, edx, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    jne snake_at_0870
    {noimm8s} mov word ptr [ecx + _SnakeList], 0xffff
    {disp32} jmp snake_at_07b9
snake_at_0870:
    imul ebp, esi, 0x2b
    push 0x20
    {noimm8s} mov ebx, 0x4b0
    mov eax, dword ptr [ebp + _sprite + 8]
    movsx ecx, word ptr [ecx + _SnakeList + 30]
    mov dword ptr [esp + 0x2c], eax
    mov eax, esi
    call AngleChase_
    mov edx, dword ptr [esp + 0x28]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [ebp + _sprite + 8]
    sub eax, edx
    mov dword ptr [esp + 0x28], eax
snake_at_08a6:
    mov edx, edi
    mov ecx, dword ptr [esp + 0xc]
    shl edx, 5
    test ecx, ecx
    je snake_at_08ee
    mov ax, word ptr [edi*2 + _nSnakePlayer]
    movsx ecx, ax
    movsx eax, word ptr [edx + _SnakeList + 2]
    mov edx, ecx
    {noimm8s} mov esi, 0xffffffff
    call ExplodeSnakeSprite_
    movsx eax, di
    mov word ptr [ecx*2 + _nPlayerSnake], si
    mov word ptr [edi*2 + _nSnakePlayer], si
    call DestroySnake_
    {disp32} jmp snake_at_0b1a
snake_at_08ee:
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    mov bx, word ptr [eax + _sprite + 23]
    mov dword ptr [esp + 0x30], ebx
    movsx ebx, bx
    {noimm8s} add ebx, 0x200
    {noimm8s} and ebx, 0x7ff
    movsx ebx, word ptr [ebx*2 + _sintable]
    shl ebx, 6
    mov esi, ebx
    neg esi
    mov dword ptr [esp + 0x24], ebx
    mov ebx, esi
    shl ebx, 3
    mov dword ptr [esp + 0x24], esi
    lea ecx, [esi + ebx]
    mov ebx, dword ptr [esp + 0x30]
    and bh, 7
    movsx ebx, bx
    movsx ebx, word ptr [ebx*2 + _sintable]
    shl ebx, 6
    mov edi, ebx
    neg edi
    mov dword ptr [esp + 0x20], ebx
    mov ebx, edi
    shl ebx, 3
    mov dword ptr [esp + 0x14], ecx
    lea ecx, [esi + ebx]
    mov bx, word ptr [edx + _SnakeList + 30]
    mov dword ptr [esp + 0x34], ebx
    add ebx, 0x40
    and bh, 7
    mov word ptr [edx + _SnakeList + 30], bx
    mov ebx, dword ptr [esp + 0x30]
    add bh, 2
    and bh, 7
    mov dword ptr [esp + 0x2c], ebx
    mov bx, word ptr [eax + _sprite + 33]
    mov dword ptr [esp + 0x40], ebx
    mov ebx, dword ptr [eax + _sprite]
    mov dword ptr [esp + 0x18], ebx
    mov ebx, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite + 8]
    mov dword ptr [esp], eax
    mov eax, dword ptr [esp + 0x28]
    mov ebp, eax
    mov dword ptr [esp + 0x20], edi
    shl ebp, 3
    mov dword ptr [esp + 8], ecx
    sub ebp, eax
    mov eax, dword ptr [esp + 0x2c]
    mov dword ptr [esp + 0x1c], ebx
    mov dword ptr [esp + 0x3c], eax
    lea eax, [edx + 7]
    neg ebp
    lea edi, [edx + 0xe]
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 0x10], edx
snake_at_09d1:
    mov ax, word ptr [edi + _SnakeList + 2]
    movsx esi, ax
    imul eax, esi, 0x2b
    mov edx, dword ptr [esp + 0x30]
    mov word ptr [eax + _sprite + 23], dx
    mov edx, dword ptr [esp + 0x18]
    mov dword ptr [eax + _sprite], edx
    mov edx, dword ptr [esp + 0x1c]
    mov dword ptr [eax + _sprite + 4], edx
    mov edx, dword ptr [esp]
    mov dword ptr [eax + _sprite + 8], edx
    movsx edx, word ptr [esp + 0x40]
    mov eax, esi
    mov ebx, dword ptr [esp + 0x14]
    call mychangespritesect_
    mov eax, dword ptr [esp + 0x24]
    mov ecx, dword ptr [esp + 8]
    sub ebx, eax
    sub ecx, dword ptr [esp + 0x20]
    add ebp, dword ptr [esp + 0x28]
    mov eax, dword ptr [esp + 0x34]
    and ah, 7
    mov edx, dword ptr [esp + 4]
    cwde
    movsx edx, byte ptr [edx + _SnakeList + 22]
    movsx eax, word ptr [eax*2 + _sintable]
    imul eax, edx
    movsx edx, word ptr [esp + 0x2c]
    {noimm8s} add edx, 0x200
    mov dword ptr [esp + 8], ecx
    {noimm8s} and edx, 0x7ff
    sar eax, 9
    movsx ecx, word ptr [edx*2 + _sintable]
    imul ecx, eax
    movsx edx, word ptr [esp + 0x3c]
    movsx edx, word ptr [edx*2 + _sintable]
    imul eax, edx
    push 1
    push 0
    push 0
    mov dword ptr [esp + 0x20], ebx
    mov ebx, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x20]
    add ebx, eax
    mov eax, esi
    add edx, ecx
    mov ecx, ebp
    sub edi, 2
    call movesprite_
    mov eax, dword ptr [esp + 0x34]
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 0x10]
    {noimm8s} add eax, 0x80
    dec edx
    and ah, 7
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 0x34], eax
    cmp edi, ebx
    je snake_at_0b1a
    {disp32} jmp snake_at_09d1
snake_at_0ac1:
    mov ecx, eax
    movsx eax, bx
    mov edi, dword ptr [eax*8 + _RunData]
    {noimm8s} and edi, 0xffff
    {noimm8s} and di, 0xff
    jne snake_at_0ae2
    mov ax, word ptr [_SeqOffsets + 40]
    jmp snake_at_0ae8
snake_at_0ae2:
    mov ax, word ptr [_SeqOffsets + 42]
snake_at_0ae8:
    movsx esi, cx
    movsx edx, ax
    mov eax, esi
    imul esi, esi, 0x2b
    xor ebx, ebx
    xor ecx, ecx
    call PlotSequence_
    {noimm8s} mov word ptr [esi + _tsprite + 31], 0xffff
    jmp snake_at_0b1a
snake_at_0b07:
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 6288
    call DebugOut_
    add esp, 8
snake_at_0b1a:
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
