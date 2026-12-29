# Reconstructed fish.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitFishes_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov ebx, 1
    {noimm8s} mov ecx, 0x80
    xor edx, edx
    xor eax, eax
    mov word ptr [_FishCount], dx
    mov word ptr [_FishSprite], bx
    mov word ptr [_nChunksFree], cx
    xor edx, edx
fish_at_0028:
    mov dword ptr [eax + _nFreeChunk], edx
    inc edx
    add eax, 4
    {noimm8s} cmp edx, 0x80
    jl fish_at_0028
    pop edx
    pop ecx
    pop ebx
    ret
BuildFishLimb_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    push edx
    mov dx, word ptr [_nChunksFree]
    test dx, dx
    jg fish_at_005d
    {noimm8s} mov edi, 0xffffffff
    {disp32} jmp fish_at_01dc
fish_at_005d:
    cwde
    shl eax, 4
    mov ax, word ptr [eax + _FishList + 6]
    movsx ebp, ax
    imul ebp, ebp, 0x2b
    mov ebx, edx
    dec ebx
    movsx edx, bx
    mov dx, word ptr [edx*4 + _nFreeChunk]
    {noimm8s} mov edi, OFFSET FLAT:_FishChunk
    mov dword ptr [esp + 8], edx
    movsx edx, dx
    mov word ptr [_nChunksFree], bx
    shl edx, 3
    {noimm8s} add ebp, OFFSET FLAT:_sprite
    add edi, edx
    {noimm8s} mov edx, 0x63
    movsx eax, word ptr [ebp + 0x21]
    call insertsprite_
    movsx edx, ax
    imul esi, edx, 0x2b
    mov dword ptr [esp + 4], eax
    {noimm8s} add esi, OFFSET FLAT:_sprite
    test ax, ax
    jl fish_at_00c5
    {noimm8s} cmp edx, 0x1000
    jl fish_at_00db
fish_at_00c5:
    {noimm8s} mov ecx, 0x7d
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6324
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6331
    xor eax, eax
    call __assert_
fish_at_00db:
    mov eax, dword ptr [esp + 4]
    mov word ptr [edi], ax
    mov eax, dword ptr [esp]
    {noimm8s} add eax, 0x28
    mov word ptr [edi + 4], ax
    movsx edx, word ptr [_SeqOffsets + 38]
    cwde
    add eax, edx
    movsx ebx, word ptr [eax*2 + _SeqSize]
    {noimm8s} mov eax, 3
    xor edx, edx
    call RandomSize_
    div ebx
    mov word ptr [edi + 2], dx
    mov eax, dword ptr [ebp]
    mov dword ptr [esi], eax
    mov eax, dword ptr [ebp + 4]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [ebp + 8]
    {noimm8s} mov word ptr [esi + 0xc], 0
    mov byte ptr [esi + 0xe], 0xf4
    mov dword ptr [esi + 8], eax
    {noimm8s} mov eax, 5
    mov byte ptr [esi + 0xf], 0
    call RandomSize_
    sub eax, 0x10
    shl eax, 8
    mov word ptr [esi + 0x19], ax
    {noimm8s} mov eax, 5
    call RandomSize_
    sub eax, 0x10
    shl eax, 8
    mov word ptr [esi + 0x1b], ax
    call RandomByte_
    mov byte ptr [esi + 0x11], 0x40
    mov byte ptr [esi + 0x12], 0x40
    add ah, 2
    mov byte ptr [esi + 0x13], 0
    neg eax
    mov byte ptr [esi + 0x14], 0
    add eax, eax
    xor ebx, ebx
    mov word ptr [esi + 0x1d], ax
    {noimm8s} mov eax, 0x13
    movsx edx, word ptr [edi + 4]
    call GetSeqPicnum_
    mov eax, dword ptr [esp]
    mov word ptr [esi + 0x15], ax
    call HeadRun_
    inc eax
    movsx edi, word ptr [esp + 8]
    mov word ptr [esi + 0x25], ax
    {noimm8s} mov eax, 3
    mov byte ptr [esi + 0x10], 0
    call GrabTimeSlot_
    mov ax, word ptr [esi + 0x25]
    {noimm8s} or edi, 0x200000
    dec eax
    mov edx, edi
    cwde
    {noimm8s} mov word ptr [esi + 0x29], 0xffff
    call AddRunRec_
    mov word ptr [esi + 0x1f], ax
    mov edx, edi
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [esi + 0x27], ax
fish_at_01dc:
    mov eax, edi
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
BuildBlood_:
    {noimm8s} push 0x80
    push 0x4b
    movsx ecx, cx
    push ecx
    push ebx
    mov ecx, eax
    {noimm8s} mov ebx, 0x24
    push edx
    {noimm8s} mov eax, 0xffffffff
    {noimm8s} mov edx, 0x13
    call BuildAnim_
    ret
FuncFishLimb_:
    push ecx
    push esi
    push edi
    sub esp, 4
    push eax
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    movsx edi, ax
    mov di, word ptr [edi*8 + _FishChunk]
    mov dword ptr [esp + 4], eax
    movsx eax, di
    imul esi, eax, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_sprite
    test di, di
    jl fish_at_0244
    {noimm8s} cmp eax, 0x1000
    jl fish_at_025a
fish_at_0244:
    {noimm8s} mov ecx, 0xc6
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6324
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6331
    xor eax, eax
    call __assert_
fish_at_025a:
    movsx ebx, word ptr [esp + 4]
    shl ebx, 3
    mov ax, word ptr [_SeqOffsets + 38]
    mov dx, word ptr [ebx + _FishChunk + 4]
    add edx, eax
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x7f0000
    {noimm8s} cmp eax, 0x20000
    {disp32} jb fish_at_03af
    jbe fish_at_0296
    {noimm8s} cmp eax, 0x90000
    {disp32} je fish_at_0397
    {disp32} jmp fish_at_03af
fish_at_0296:
    movsx eax, word ptr [ebx + _FishChunk + 2]
    movsx ecx, dx
    mov edx, eax
    mov eax, ecx
    call GetSeqPicnum2_
    mov word ptr [esi + 0x15], ax
    movsx eax, di
    call Gravity_
    mov ax, word ptr [ebx + _FishChunk + 2]
    inc eax
    mov dx, word ptr [ecx*2 + _SeqSize]
    mov word ptr [ebx + _FishChunk + 2], ax
    cmp ax, dx
    jl fish_at_02f4
    xor ecx, ecx
    mov word ptr [ebx + _FishChunk + 2], cx
    call RandomBit_
    test eax, eax
    je fish_at_02f4
    movsx ecx, word ptr [esi + 0x21]
    mov ebx, dword ptr [esi + 8]
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [esi]
    call BuildBlood_
fish_at_02f4:
    movsx eax, word ptr [esi + 0x21]
    mov ebx, eax
    shl ebx, 3
    add ebx, eax
    mov edx, dword ptr [esi + 8]
    mov eax, dword ptr [eax + ebx*4 + _sector + 16]
    cmp eax, edx
    jg fish_at_035d
    lea ebx, [edx + 0x100]
    mov edx, ebx
    sub edx, eax
    mov dword ptr [esi + 8], ebx
    mov eax, edx
    {noimm8s} cmp edx, 0x6400
    jle fish_at_0351
    movsx eax, word ptr [esi + 0x1f]
    {noimm8s} mov word ptr [esi + 0x1d], 0
    call DoSubRunRec_
    mov ax, word ptr [esi + 0x25]
    dec eax
    cwde
    call FreeRun_
    movsx eax, word ptr [esi + 0x27]
    call SubRunRec_
    movsx eax, di
    call mydeletesprite_
    jmp fish_at_03af
fish_at_0351:
    test edx, edx
    jle fish_at_03af
    {noimm8s} mov word ptr [esi + 0x1d], 0x400
    jmp fish_at_03af
fish_at_035d:
    push 1
    movsx eax, di
    movsx ecx, word ptr [esi + 0x1d]
    movsx ebx, word ptr [esi + 0x1b]
    movsx edx, word ptr [esi + 0x19]
    {noimm8s} push 0xfffff600
    shl ebx, 8
    {noimm8s} push 0xa00
    shl edx, 8
    call movesprite_
    test eax, eax
    je fish_at_03af
    {noimm8s} mov word ptr [esi + 0x1b], 0
    mov ax, word ptr [esi + 0x1b]
    mov word ptr [esi + 0x19], ax
    jmp fish_at_03af
fish_at_0397:
    mov eax, dword ptr [esp]
    {noimm8s} mov ecx, 1
    movsx edx, dx
    movsx ebx, word ptr [ebx + _FishChunk + 2]
    cwde
    call PlotSequence_
fish_at_03af:
    add esp, 8
    pop edi
    pop esi
    pop ecx
    ret
BuildFish_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov dword ptr [esp], edx
    mov edi, ebx
    mov ebp, ecx
    mov ax, word ptr [_FishCount]
    mov dword ptr [esp + 4], eax
    movsx edx, ax
    inc eax
    mov word ptr [_FishCount], ax
    {noimm8s} cmp edx, 0x80
    {disp32} jge fish_at_05b1
    movsx eax, si
    cmp eax, -1
    je fish_at_041c
    imul ebx, eax, 0x2b
    mov edx, dword ptr [ebx + _sprite]
    mov dword ptr [esp], edx
    mov dx, word ptr [ebx + _sprite + 23]
    mov edi, dword ptr [ebx + _sprite + 4]
    mov dword ptr [esp + 0x1c], edx
    {noimm8s} mov edx, 0x67
    mov ebp, dword ptr [ebx + _sprite + 8]
    call changespritestat_
    jmp fish_at_042d
fish_at_041c:
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x67
    call insertsprite_
    mov esi, eax
fish_at_042d:
    test si, si
    jl fish_at_043c
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl fish_at_0452
fish_at_043c:
    {noimm8s} mov ecx, 0x113
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6324
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6331
    xor eax, eax
    call __assert_
fish_at_0452:
    movsx ecx, si
    imul ecx, ecx, 0x2b
    mov eax, dword ptr [esp]
    mov dword ptr [ecx + _sprite], eax
    {noimm8s} mov edx, 0x101
    mov dword ptr [ecx + _sprite + 4], edi
    mov word ptr [ecx + _sprite + 12], dx
    mov byte ptr [ecx + _sprite + 14], 0xf4
    mov dl, 0x50
    movsx eax, word ptr [ecx + _sprite + 33]
    mov byte ptr [ecx + _sprite + 16], dl
    mov ebx, eax
    mov dh, 0x28
    shl ebx, 3
    mov byte ptr [ecx + _sprite + 17], dh
    add ebx, eax
    mov byte ptr [ecx + _sprite + 18], dh
    mov al, byte ptr [eax + ebx*4 + _sector + 28]
    xor bh, bh
    mov byte ptr [ecx + _sprite + 15], al
    movsx edx, word ptr [_ActionSeq]
    mov byte ptr [ecx + _sprite + 19], bh
    {noimm8s} mov eax, 0x13
    mov byte ptr [ecx + _sprite + 20], bh
    xor ebx, ebx
    mov dword ptr [ecx + _sprite + 8], ebp
    call GetSeqPicnum_
    xor ebx, ebx
    mov word ptr [ecx + _sprite + 21], ax
    mov word ptr [ecx + _sprite + 25], bx
    mov word ptr [ecx + _sprite + 27], bx
    mov eax, dword ptr [esp + 0x1c]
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
    movsx eax, word ptr [esp + 4]
    mov ebx, eax
    xor edi, edi
    shl ebx, 4
    {noimm8s} mov edx, 0xc8
    mov word ptr [ebx + _FishList + 4], di
    mov word ptr [ebx + _FishList], dx
    mov word ptr [ebx + _FishList + 6], si
    {noimm8s} mov edx, 0xffffffff
    {noimm8s} mov esi, 0x3c
    mov word ptr [ebx + _FishList + 8], dx
    mov word ptr [ebx + _FishList + 12], si
    mov esi, eax
    mov ax, word ptr [ecx + _sprite + 37]
    {noimm8s} or esi, 0x120000
    dec eax
    mov edx, esi
    cwde
    mov word ptr [ebx + _FishList + 2], di
    call AddRunRec_
    mov edx, esi
    mov word ptr [ecx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov di, word ptr [_nCreaturesLeft]
    mov word ptr [ebx + _FishList + 14], ax
    inc edi
    mov eax, esi
    mov word ptr [_nCreaturesLeft], di
    jmp fish_at_05b6
fish_at_05b1:
    {noimm8s} mov eax, 0xffffffff
fish_at_05b6:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 8
FishBitesEnemy_:
    push ebx
    movsx ebx, dx
    imul ebx, ebx, 0x2b
    movsx edx, ax
    imul edx, edx, 0x2b
    mov eax, dword ptr [ebx + _sprite]
    sub eax, dword ptr [edx + _sprite]
    test eax, eax
    jns fish_at_05de
    neg eax
fish_at_05de:
    {noimm8s} cmp eax, 0x500
    jg fish_at_0617
    mov eax, dword ptr [ebx + _sprite + 4]
    sub eax, dword ptr [edx + _sprite + 4]
    test eax, eax
    jns fish_at_05f7
    neg eax
fish_at_05f7:
    {noimm8s} cmp eax, 0x500
    jg fish_at_0617
    mov eax, dword ptr [ebx + _sprite + 8]
    sub eax, dword ptr [edx + _sprite + 8]
    test eax, eax
    jns fish_at_0610
    neg eax
fish_at_0610:
    {noimm8s} cmp eax, 0xa00
    jle fish_at_061b
fish_at_0617:
    xor eax, eax
    pop ebx
    ret
fish_at_061b:
    {noimm8s} mov eax, 1
    pop ebx
    ret
IdleFish_:
    push ebx
    push ecx
    push esi
    push edi
    mov ecx, edx
    movsx ebx, ax
    shl ebx, 4
    mov ax, word ptr [ebx + _FishList + 6]
    movsx edx, ax
    imul edx, edx, 0x2b
    {noimm8s} mov edi, 0x100
    {noimm8s} mov eax, 9
    mov si, word ptr [edx + _sprite + 23]
    call RandomSize_
    sub edi, eax
    mov eax, edi
    add ah, 4
    add esi, eax
    {noimm8s} and esi, 0x7ff
    mov word ptr [edx + _sprite + 23], si
    movsx eax, word ptr [edx + _sprite + 23]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 8
    mov word ptr [edx + _sprite + 25], ax
    mov ax, word ptr [edx + _sprite + 23]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    xor esi, esi
    sar eax, 8
    mov word ptr [ebx + _FishList + 4], si
    mov word ptr [edx + _sprite + 27], ax
    {noimm8s} mov eax, 9
    mov word ptr [ebx + _FishList + 2], si
    call RandomSize_
    mov word ptr [edx + _sprite + 29], ax
    test cx, cx
    jne fish_at_06df
    call RandomBit_
    test eax, eax
    je fish_at_06ea
    mov ax, word ptr [edx + _sprite + 29]
    jmp fish_at_06e1
fish_at_06df:
    jge fish_at_06ea
fish_at_06e1:
    neg eax
    mov word ptr [edx + _sprite + 29], ax
fish_at_06ea:
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
DestroyFish_:
    push ebx
    push ecx
    push edx
    movsx ebx, ax
    shl ebx, 4
    mov ax, word ptr [ebx + _FishList + 6]
    movsx ecx, ax
    imul edx, ecx, 0x2b
    movsx eax, word ptr [edx + _sprite + 31]
    call DoSubRunRec_
    mov ax, word ptr [edx + _sprite + 37]
    dec eax
    cwde
    call FreeRun_
    movsx eax, word ptr [ebx + _FishList + 14]
    call SubRunRec_
    mov eax, ecx
    call mydeletesprite_
    pop edx
    pop ecx
    pop ebx
    ret
FuncFish_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x28
    mov esi, eax
    mov dword ptr [esp + 0x14], edx
    movsx edi, bx
    mov di, word ptr [edi*8 + _RunData]
    test di, di
    jl fish_at_075d
    movsx eax, di
    {noimm8s} cmp eax, 0x80
    jl fish_at_0773
fish_at_075d:
    {noimm8s} mov ecx, 0x19e
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6324
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6356
    xor eax, eax
    call __assert_
fish_at_0773:
    movsx edx, di
    shl edx, 4
    mov ax, word ptr [edx + _FishList + 6]
    mov ebx, esi
    mov dword ptr [esp + 0x18], eax
    mov ax, word ptr [edx + _FishList + 4]
    {noimm8s} and ebx, 0x7f0000
    mov dword ptr [esp + 0x20], eax
    {noimm8s} cmp ebx, 0x80000
    jb fish_at_07c8
    {disp32} jbe fish_at_0c78
    {noimm8s} cmp ebx, 0x90000
    {disp32} jb fish_at_0dcf
    {disp32} jbe fish_at_0d90
    {noimm8s} cmp ebx, 0xa0000
    {disp32} je fish_at_0c4b
    {disp32} jmp fish_at_0dcf
fish_at_07c8:
    {noimm8s} cmp ebx, 0x20000
    {disp32} jne fish_at_0dcf
    movsx eax, word ptr [esp + 0x18]
    imul edx, eax, 0x2b
    movsx edx, word ptr [edx + _sprite + 33]
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    jne fish_at_07fd
    call Gravity_
fish_at_07fd:
    movsx esi, di
    shl esi, 4
    movsx edx, word ptr [esi + _FishList + 4]
    mov ax, word ptr [_SeqOffsets + 38]
    add ax, word ptr [edx*4 + _ActionSeq]
    movsx ebp, ax
    movsx edx, word ptr [esi + _FishList + 2]
    mov eax, ebp
    call GetSeqPicnum2_
    mov edx, eax
    movsx eax, word ptr [esp + 0x18]
    imul ebx, eax, 0x2b
    mov word ptr [ebx + _sprite + 21], dx
    mov edx, ebp
    movsx ebx, word ptr [esi + _FishList + 2]
    call MoveSequence_
    mov cx, word ptr [esi + _FishList + 2]
    inc ecx
    mov dx, word ptr [ebp*2 + _SeqSize]
    mov word ptr [esi + _FishList + 2], cx
    cmp cx, dx
    jl fish_at_086d
    xor ebx, ebx
    mov word ptr [esi + _FishList + 2], bx
fish_at_086d:
    movsx esi, di
    mov ebx, esi
    shl ebx, 4
    mov ax, word ptr [ebx + _FishList + 8]
    mov ecx, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x1c], eax
    cmp cx, 4
    jb fish_at_08af
    {disp32} jbe fish_at_0c1e
    cmp cx, 8
    {disp32} jb fish_at_0de3
    {disp32} jbe fish_at_0de3
    cmp cx, 9
    {disp32} je fish_at_0c31
    {disp32} jmp fish_at_0de3
fish_at_08af:
    test cx, cx
    jbe fish_at_08c3
    cmp cx, 2
    {disp32} jb fish_at_0de3
    {disp32} jmp fish_at_0979
fish_at_08c3:
    mov cx, word ptr [ebx + _FishList + 12]
    dec ecx
    mov word ptr [ebx + _FishList + 12], cx
    test cx, cx
    {disp32} jg fish_at_0a55
    movsx ebp, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x3c
    mov eax, ebp
    call FindPlayer_
    mov dword ptr [esp + 0x1c], eax
    test ax, ax
    jl fish_at_096b
    imul esi, ebp, 0x2b
    mov word ptr [ebx + _FishList + 8], ax
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 2
    xor ecx, ecx
    mov word ptr [ebx + _FishList + 4], dx
    mov word ptr [ebx + _FishList + 2], cx
    mov ebp, dword ptr [esi + _sprite + 8]
    mov ecx, dword ptr [esi + _sprite]
    mov edx, dword ptr [eax + _sprite + 8]
    mov eax, dword ptr [eax + _sprite]
    sub edx, ebp
    sub eax, ecx
    call GetMyAngle_
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 5
    mov word ptr [esi + _sprite + 29], ax
    {noimm8s} mov eax, 6
    call RandomSize_
    {noimm8s} add eax, 0x5a
    mov word ptr [ebx + _FishList + 12], ax
    {disp32} jmp fish_at_0a55
fish_at_096b:
    mov eax, esi
    xor edx, edx
    call IdleFish_
    {disp32} jmp fish_at_0a55
fish_at_0979:
    mov ax, word ptr [ebx + _FishList + 12]
    dec eax
    mov word ptr [ebx + _FishList + 12], ax
    test ax, ax
    jg fish_at_099b
fish_at_098d:
    mov eax, esi
fish_at_098f:
    xor edx, edx
fish_at_0991:
    call IdleFish_
    {disp32} jmp fish_at_0de3
fish_at_099b:
    movsx esi, word ptr [esp + 0x1c]
    mov edx, esi
    imul esi, esi, 0x2b
    movsx ebx, word ptr [esp + 0x18]
    mov eax, ebx
    call PlotCourseToSprite_
    imul edx, ebx, 0x2b
    mov eax, ebx
    mov esi, dword ptr [esi + _sprite + 8]
    mov ecx, dword ptr [edx + _sprite + 8]
    call GetSpriteHeight_
    sub esi, ecx
    mov ebx, eax
    mov eax, esi
    sar ebx, 1
    test eax, eax
    jns fish_at_09d5
    neg eax
fish_at_09d5:
    cmp eax, ebx
    jle fish_at_09eb
    xor ebx, ebx
    mov word ptr [edx + _sprite + 27], bx
    mov word ptr [edx + _sprite + 25], bx
    jmp fish_at_0a41
fish_at_09eb:
    movsx eax, word ptr [edx + _sprite + 23]
    mov bx, word ptr [edx + _sprite + 23]
    {noimm8s} add eax, 0x200
    and bh, 7
    {noimm8s} and eax, 0x7ff
    movsx ecx, word ptr [eax*2 + _sintable]
    movsx ebx, bx
    mov eax, ecx
    movsx ebx, word ptr [ebx*2 + _sintable]
    sar eax, 5
    sar ecx, 7
    mov dword ptr [esp + 4], ebx
    sub eax, ecx
    mov ecx, dword ptr [esp + 4]
    sar ebx, 5
    sar ecx, 7
    mov word ptr [edx + _sprite + 25], ax
    sub ebx, ecx
    mov word ptr [edx + _sprite + 27], bx
fish_at_0a41:
    movsx eax, word ptr [esp + 0x18]
    imul eax, eax, 0x2b
    mov edx, esi
    sar edx, 3
    mov word ptr [eax + _sprite + 29], dx
fish_at_0a55:
    movsx eax, word ptr [esp + 0x18]
    mov dword ptr [esp], eax
    imul ebp, eax, 0x2b
    push 0
    push 0
    {noimm8s} mov esi, OFFSET FLAT:_sprite
    push 0
    movsx ecx, word ptr [ebp + _sprite + 29]
    add esi, ebp
    movsx ebx, word ptr [ebp + _sprite + 27]
    mov eax, dword ptr [esi]
    movsx edx, word ptr [ebp + _sprite + 25]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esi + 4]
    shl ecx, 2
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esi + 8]
    shl ebx, 0xd
    mov dword ptr [esp + 0x1c], eax
    mov ax, word ptr [esi + 0x21]
    shl edx, 0xd
    mov dword ptr [esp + 0x30], eax
    mov eax, dword ptr [esp + 0xc]
    call movesprite_
    movsx edx, word ptr [esi + 0x21]
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    mov ebx, eax
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    jne fish_at_0af6
    movsx edx, word ptr [esp + 0x24]
    mov eax, dword ptr [esp]
    call mychangespritesect_
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 0x10]
    xor edx, edx
    mov dword ptr [esi + 8], eax
fish_at_0aee:
    movsx eax, di
    {disp32} jmp fish_at_0991
fish_at_0af6:
    movsx esi, word ptr [esp + 0x20]
    cmp esi, 5
    {disp32} jge fish_at_0de3
    test eax, eax
    {disp32} je fish_at_0bf5
    {noimm8s} test eax, 0x30000
    je fish_at_0b28
    {noimm8s} test eax, 0x20000
    je fish_at_0b21
    {noimm8s} mov edx, 0xffffffff
    jmp fish_at_0aee
fish_at_0b21:
    {noimm8s} mov edx, 1
    jmp fish_at_0aee
fish_at_0b28:
    mov edx, eax
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0x8000
    {disp32} jb fish_at_0de3
    {disp32} jbe fish_at_0bed
    {noimm8s} cmp edx, 0xc000
    {disp32} jne fish_at_0de3
    {noimm8s} and eax, 0x3fff
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    cmp eax, 0x64
    {disp32} jne fish_at_0de3
    and bh, 0x3f
    mov eax, ebx
    movsx ebx, di
    shl ebx, 4
    mov word ptr [ebx + _FishList + 8], ax
    movsx eax, word ptr [esp + 0x1c]
    imul eax, eax, 0x2b
    mov ecx, dword ptr [ebp + _sprite + 4]
    mov edx, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite]
    sub edx, ecx
    sub eax, dword ptr [ebp + _sprite]
    call GetMyAngle_
    mov word ptr [ebp + _sprite + 23], ax
    cmp esi, 3
    je fish_at_0bc0
    {noimm8s} mov eax, 3
    xor edx, edx
    mov word ptr [ebx + _FishList + 4], ax
    mov word ptr [ebx + _FishList + 2], dx
fish_at_0bc0:
    movsx eax, di
    shl eax, 4
    cmp word ptr [eax + _FishList + 2], 0
    {disp32} jne fish_at_0de3
    movsx edx, word ptr [esp + 0x18]
    movsx eax, word ptr [esp + 0x1c]
    {noimm8s} mov ebx, 2
    call DamageEnemy_
    {disp32} jmp fish_at_0de3
fish_at_0bed:
    movsx eax, di
    {disp32} jmp fish_at_098f
fish_at_0bf5:
    cmp esi, 3
    {disp32} jne fish_at_0de3
    movsx eax, di
    {noimm8s} mov esi, 2
    shl eax, 4
    xor edi, edi
    mov word ptr [eax + _FishList + 4], si
    mov word ptr [eax + _FishList + 2], di
    {disp32} jmp fish_at_0de3
fish_at_0c1e:
    cmp word ptr [ebx + _FishList + 2], 0
    {disp32} jne fish_at_0de3
    {disp32} jmp fish_at_098d
fish_at_0c31:
    cmp word ptr [ebx + _FishList + 2], 0
    {disp32} jne fish_at_0de3
fish_at_0c3f:
    mov eax, esi
    call DestroyFish_
    {disp32} jmp fish_at_0de3
fish_at_0c4b:
    cmp word ptr [edx + _FishList], 0
    {disp32} jle fish_at_0de3
    movsx eax, word ptr [esp + 0x18]
    call CheckRadialDamage_
    mov dword ptr [esp + 0x14], eax
    test eax, eax
    {disp32} je fish_at_0de3
    {noimm8s} mov word ptr [edx + _FishList + 12], 0xa
fish_at_0c78:
    cmp dword ptr [esp + 0x14], 0
    {disp32} je fish_at_0de3
    movsx edx, di
    shl edx, 4
    mov eax, dword ptr [esp + 0x14]
    mov cx, word ptr [edx + _FishList]
    sub ecx, eax
    mov word ptr [edx + _FishList], cx
    test cx, cx
    {disp32} jg fish_at_0d45
    xor eax, eax
    mov word ptr [edx + _FishList], ax
    movsx eax, word ptr [esp + 0x18]
    imul eax, eax, 0x2b
    mov si, word ptr [_nCreaturesLeft]
    mov cx, word ptr [eax + _sprite + 12]
    dec esi
    {noimm8s} and ecx, 0xfefe
    mov word ptr [_nCreaturesLeft], si
    mov word ptr [eax + _sprite + 12], cx
    {noimm8s} cmp ebx, 0x80000
    jne fish_at_0d2b
    movsx esi, di
    xor ebx, ebx
fish_at_0ce7:
    movsx edx, bx
    mov eax, esi
    inc ebx
    call BuildFishLimb_
    cmp ebx, 3
    jl fish_at_0ce7
    movsx edx, word ptr [esp + 0x18]
    imul edx, edx, 0x2b
    movsx eax, word ptr [edx + _sprite + 33]
    mov ecx, dword ptr [edx + _sprite + 8]
    mov ebx, dword ptr [edx + _sprite + 4]
    push eax
    xor eax, eax
    mov edx, dword ptr [edx + _sprite]
    mov ax, word ptr [_StaticSound + 80]
    call PlayFXAtXYZ_
    {disp32} jmp fish_at_0c3f
fish_at_0d2b:
    {noimm8s} mov edi, 9
    xor eax, eax
    mov word ptr [edx + _FishList + 4], di
    mov word ptr [edx + _FishList + 2], ax
    {disp32} jmp fish_at_0de3
fish_at_0d45:
    test si, si
    jl fish_at_0d65
    movsx eax, si
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0xc7
    jge fish_at_0d65
    mov word ptr [edx + _FishList + 8], si
fish_at_0d65:
    movsx edx, di
    shl edx, 4
    {noimm8s} mov word ptr [edx + _FishList + 4], 4
    xor ecx, ecx
    mov si, word ptr [edx + _FishList + 12]
    mov word ptr [edx + _FishList + 2], cx
    add esi, 0xa
    mov word ptr [edx + _FishList + 12], si
    jmp fish_at_0de3
fish_at_0d90:
    cwde
    mov di, word ptr [_SeqOffsets + 38]
    add di, word ptr [eax*4 + _ActionSeq]
    movsx ebx, word ptr [edx + _FishList + 2]
    movsx edx, di
    movsx ecx, word ptr [eax*4 + _ActionSeq + 2]
    movsx eax, si
    call PlotSequence_
    mov eax, esi
    {noimm8s} and eax, 0xffff
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _tsprite + 31], 0xffff
    jmp fish_at_0de3
fish_at_0dcf:
    {noimm8s} and esi, 0x7f0000
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 6382
    call DebugOut_
    add esp, 8
fish_at_0de3:
    add esp, 0x28
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
