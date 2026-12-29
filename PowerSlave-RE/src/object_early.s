# Reconstructed object.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitObjects_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov ebx, 0xa0
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sTrail
    mov word ptr [_ObjectCount], dx
    mov word ptr [_nTraps], dx
    mov word ptr [_nDrips], dx
    mov word ptr [_nBobs], dx
    mov word ptr [_nTrails], dx
    mov word ptr [_nTrailPoints], dx
    mov word ptr [_nMoveSects], dx
    {noimm8s} mov edx, 0xff
    xor ecx, ecx
    call memset_
    mov word ptr [_nEnergyBlocks], cx
    pop edx
    pop ecx
    pop ebx
    ret
InitElev_:
    {noimm8s} mov word ptr [_ElevCount], 0x400
    ret
BuildWallSprite_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 8
    movsx ebx, ax
    mov ecx, ebx
    shl ecx, 3
    add ecx, ebx
    shl ecx, 2
    add ecx, ebx
    mov dx, word ptr [ecx + _sector]
    movsx eax, dx
    shl eax, 5
    mov edi, dword ptr [eax + _wall]
    inc edx
    mov dword ptr [esp + 4], edi
    mov edi, dword ptr [eax + _wall + 4]
    movsx eax, dx
    shl eax, 5
    mov edx, dword ptr [eax + _wall]
    mov ebp, dword ptr [eax + _wall + 4]
    mov dword ptr [esp], edx
    mov eax, ebx
    {noimm8s} mov edx, 0x191
    mov ebx, dword ptr [esp]
    call insertsprite_
    mov edx, dword ptr [esp + 4]
    add edx, ebx
    mov esi, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx ebx, si
    imul ebx, ebx, 0x2b
    lea edx, [edi + ebp]
    mov dword ptr [ebx + _sprite], eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov edi, dword ptr [ecx + _sector + 12]
    mov edx, dword ptr [ecx + _sector + 16]
    add edx, edi
    mov dword ptr [ebx + _sprite + 4], eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov edx, 0xffff8000
    mov dword ptr [ebx + _sprite + 8], eax
    mov eax, esi
    mov word ptr [ebx + _sprite + 12], dx
    add esp, 8
object_at_0118:
    pop ebp
object_at_0119:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
FindWallSprites_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    push eax
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add edx, eax
    {noimm8s} mov ecx, 0x7fffffff
    {noimm8s} mov edi, 0x80000002
    mov ax, word ptr [edx + _sector]
    mov dx, word ptr [edx + _sector + 2]
    mov dword ptr [esp + 8], ecx
    mov dword ptr [esp + 0xc], edx
    mov edx, ecx
    mov esi, edi
    xor edx, ecx
    jmp object_at_01ae
object_at_0160:
    movsx ebx, ax
    shl ebx, 5
    mov ebp, dword ptr [ebx + _wall]
    cmp ebp, dword ptr [esp + 8]
    jge object_at_0176
    mov dword ptr [esp + 8], ebp
object_at_0176:
    movsx ebx, ax
    shl ebx, 5
    mov ebp, dword ptr [ebx + _wall]
    cmp esi, ebp
    jge object_at_0188
    mov esi, ebp
object_at_0188:
    movsx ebx, ax
    shl ebx, 5
    mov ebp, dword ptr [ebx + _wall + 4]
    cmp ecx, ebp
    jle object_at_019a
    mov ecx, ebp
object_at_019a:
    movsx ebx, ax
    shl ebx, 5
    mov ebp, dword ptr [ebx + _wall + 4]
    cmp edi, ebp
    jge object_at_01ac
    mov edi, ebp
object_at_01ac:
    inc eax
    inc edx
object_at_01ae:
    movsx ebx, word ptr [esp + 0xc]
    cmp edx, ebx
    jl object_at_0160
    {noimm8s} mov edx, 0xffffffff
    mov ebx, dword ptr [esp + 8]
    sub ecx, 5
    add esi, 5
    add edi, 5
    xor eax, eax
    sub ebx, 5
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp + 8], ebx
    xor edx, edx
object_at_01d8:
    cmp word ptr [eax + _sprite + 37], 0
    jne object_at_022b
    mov bx, word ptr [eax + _sprite + 12]
    xor bh, bh
    and bl, 0x50
    movsx ebx, bx
    cmp ebx, 0x50
    jne object_at_022b
    mov ebx, dword ptr [eax + _sprite]
    mov dword ptr [esp + 4], ebx
    mov ebp, dword ptr [esp + 4]
    mov ebx, dword ptr [eax + _sprite + 4]
    cmp ebp, dword ptr [esp + 8]
    jl object_at_022b
    cmp esi, ebp
    jl object_at_022b
    cmp ebx, ecx
    jl object_at_022b
    cmp ebx, edi
    jg object_at_022b
    mov ebx, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x10], edx
    mov word ptr [eax + _sprite + 31], bx
object_at_022b:
    inc edx
    add eax, 0x2b
    {noimm8s} cmp edx, 0x1000
    jl object_at_01d8
    cmp word ptr [esp + 0x10], 0
    {disp32} jge object_at_02c2
    mov edx, dword ptr [esp + 8]
    add edx, esi
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    lea edx, [ecx + edi]
    mov esi, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx ebx, word ptr [esp]
    {noimm8s} mov edx, 0x191
    mov ecx, eax
    mov eax, ebx
    call insertsprite_
    mov dword ptr [esp + 0x10], eax
    cwde
    imul eax, eax, 0x2b
    mov edx, ebx
    shl edx, 3
    add edx, ebx
    mov dword ptr [eax + _sprite], esi
    mov edx, dword ptr [ebx + edx*4 + _sector + 16]
    mov dword ptr [eax + _sprite + 4], ecx
    {noimm8s} mov ebx, 0xffff8000
    mov dword ptr [eax + _sprite + 8], edx
    mov word ptr [eax + _sprite + 12], bx
    {noimm8s} mov edx, 0xffffffff
    xor ecx, ecx
    mov word ptr [eax + _sprite + 31], dx
    mov word ptr [eax + _sprite + 37], cx
    mov word ptr [eax + _sprite + 39], cx
object_at_02c2:
    mov eax, dword ptr [esp + 0x10]
    add esp, 0x14
    {disp32} jmp object_at_0118
BuildElevF_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    cmp word ptr [_ElevCount], 0
    jg object_at_02f3
    {noimm8s} mov ecx, 0x11b
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1792
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1801
    xor eax, eax
    call __assert_
object_at_02f3:
    mov bx, word ptr [_ElevCount]
    test bx, bx
    jg object_at_0309
    {noimm8s} mov ecx, 0xffffffff
    {disp32} jmp object_at_03cc
object_at_0309:
    mov ecx, ebx
    dec ecx
    movsx edx, cx
    imul edx, edx, 0x36
    {noimm8s} mov edi, 2
    mov eax, dword ptr [esp + 0x24]
    mov word ptr [_ElevCount], cx
    mov esi, ecx
    mov word ptr [edx + _Elevator], di
    {noimm8s} mov ecx, 0xffffffff
    mov dword ptr [edx + _Elevator + 6], eax
    mov word ptr [edx + _Elevator + 50], cx
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [edx + _Elevator + 10], eax
    mov eax, dword ptr [esp + 0x18]
    mov word ptr [edx + _Elevator + 2], ax
    mov eax, dword ptr [esp + 0x1c]
    mov word ptr [edx + _Elevator + 4], ax
    xor eax, eax
    mov word ptr [edx + _Elevator + 14], ax
    mov edi, dword ptr [esp + 0x20]
    mov word ptr [edx + _Elevator + 16], ax
    test di, di
    jge object_at_0384
    movsx eax, word ptr [esp + 0x1c]
    call BuildWallSprite_
    mov dword ptr [esp + 0x20], eax
object_at_0384:
    movsx edx, si
    imul edx, edx, 0x36
    mov eax, dword ptr [esp + 0x20]
    lea ebx, [esp + 0x30]
    mov edi, dword ptr [esp + 0x2c]
    mov word ptr [edx + _Elevator + 52], ax
object_at_039d:
    movsx ecx, si
    imul edx, ecx, 0x36
    mov ax, word ptr [edx + _Elevator + 14]
    cmp ax, di
    jge object_at_03cc
    movsx ecx, ax
    inc eax
    shl ecx, 2
    mov word ptr [edx + _Elevator + 14], ax
    add edx, ecx
    mov ecx, dword ptr [ebx]
    add ebx, 4
    mov dword ptr [edx + _Elevator + 18], ecx
    jmp object_at_039d
object_at_03cc:
    mov eax, ecx
    {disp32} jmp object_at_0119
BuildElevC_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, dword ptr [esp + 0x28]
    cmp word ptr [_ElevCount], 0
    jg object_at_03fc
    {noimm8s} mov ecx, 0x144
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1792
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1801
    xor eax, eax
    call __assert_
object_at_03fc:
    mov bx, word ptr [_ElevCount]
    test bx, bx
    jg object_at_040f
    {noimm8s} mov ecx, 0xffffffff
    jmp object_at_03cc
object_at_040f:
    mov ecx, ebx
    dec ecx
    movsx eax, cx
    imul eax, eax, 0x36
    mov edx, dword ptr [esp + 0x18]
    mov word ptr [eax + _Elevator], dx
    mov eax, edx
    xor ah, dh
    and al, 4
    mov word ptr [_ElevCount], cx
    cwde
    mov esi, ecx
    test eax, eax
    je object_at_0443
    mov eax, edi
    cwd
    {load} sub ax, dx
    sar ax, 1
    mov edi, eax
object_at_0443:
    movsx edx, si
    imul edx, edx, 0x36
    movsx eax, di
    xor edi, edi
    mov dword ptr [edx + _Elevator + 6], eax
    mov word ptr [edx + _Elevator + 14], di
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [edx + _Elevator + 16], di
    mov word ptr [edx + _Elevator + 50], bx
    movsx eax, word ptr [esp + 0x2c]
    mov dword ptr [edx + _Elevator + 10], eax
    mov eax, dword ptr [esp + 0x1c]
    mov word ptr [edx + _Elevator + 2], ax
    mov eax, dword ptr [esp + 0x20]
    mov ecx, dword ptr [esp + 0x24]
    mov word ptr [edx + _Elevator + 4], ax
    test cx, cx
    jge object_at_04a2
    cwde
    call BuildWallSprite_
    mov dword ptr [esp + 0x24], eax
object_at_04a2:
    movsx eax, si
    imul eax, eax, 0x36
    mov edx, dword ptr [esp + 0x24]
    lea ebx, [esp + 0x34]
    mov edi, dword ptr [esp + 0x30]
    mov word ptr [eax + _Elevator + 52], dx
object_at_04bb:
    movsx ecx, si
    imul edx, ecx, 0x36
    mov ax, word ptr [edx + _Elevator + 14]
    cmp ax, di
    {disp32} jge object_at_03cc
    movsx ecx, ax
    inc eax
    shl ecx, 2
    mov word ptr [edx + _Elevator + 14], ax
    add edx, ecx
    mov ecx, dword ptr [ebx]
    add ebx, 4
    mov dword ptr [edx + _Elevator + 18], ecx
    jmp object_at_04bb
LongSeek_:
    sub edx, dword ptr [eax]
    test edx, edx
    jge object_at_04fe
    neg ebx
    cmp ebx, edx
    jle object_at_04fc
    mov edx, ebx
object_at_04fc:
    add dword ptr [eax], edx
object_at_04fe:
    test edx, edx
    jle object_at_050a
    cmp ecx, edx
    jge object_at_0508
    mov edx, ecx
object_at_0508:
    add dword ptr [eax], edx
object_at_050a:
    mov eax, edx
    ret
CheckSectorSprites_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    push edx
    xor edx, edx
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 4], edx
    test bx, bx
    jne object_at_0564
    cwde
    mov ax, word ptr [eax*2 + _headspritesect]
    jmp object_at_0555
object_at_052f:
    imul eax, ecx, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    je object_at_054d
object_at_0543:
    {noimm8s} mov eax, 1
    {disp32} jmp object_at_0643
object_at_054d:
    mov ax, word ptr [ecx*2 + _nextspritesect]
object_at_0555:
    movsx ecx, ax
    cmp ecx, -1
    jne object_at_052f
    xor eax, eax
    {disp32} jmp object_at_0643
object_at_0564:
    movsx ebx, ax
    mov eax, ebx
    shl eax, 3
    mov edx, ebx
    add eax, ebx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov ecx, dword ptr [edx + eax*4 + _sector + 12]
    mov di, word ptr [ebx*2 + _headspritesect]
    sub ebp, ecx
    {disp32} jmp object_at_0633
object_at_058d:
    imul ecx, esi, 0x2b
    mov ax, word ptr [ecx + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} je object_at_0628
    mov eax, esi
    call GetSpriteHeight_
    cmp ebp, eax
    {disp32} jge object_at_0628
    movsx eax, word ptr [esp]
    cmp eax, 1
    jne object_at_0543
    {noimm8s} mov eax, 1
    {noimm8s} mov ebx, 5
    {noimm8s} mov edx, 0xffffffff
    mov dword ptr [esp + 4], eax
    mov eax, esi
    call DamageEnemy_
    movsx eax, word ptr [ecx + _sprite + 35]
    cmp eax, 0x64
    jne object_at_0628
    mov eax, esi
    call GetPlayerFromSprite_
    cwde
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    jg object_at_0628
    mov ax, word ptr [ecx + _sprite + 33]
    mov ebx, dword ptr [ecx + _sprite + 4]
    or ah, 0x40
    mov edx, dword ptr [ecx + _sprite]
    cwde
    xor esi, esi
    push eax
    mov eax, dword ptr [ecx + _sprite + 8]
    mov si, word ptr [_StaticSound + 120]
    mov ecx, eax
    mov eax, esi
    call PlayFXAtXYZ_
object_at_0628:
    movsx edi, di
    mov di, word ptr [edi*2 + _nextspritesect]
object_at_0633:
    movsx esi, di
    cmp esi, -1
    {disp32} jne object_at_058d
    mov eax, dword ptr [esp + 4]
object_at_0643:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
MoveSectorSprites_:
    push ebx
    push ecx
    mov ecx, edx
    movsx edx, ax
    mov dx, word ptr [edx*2 + _headspritesect]
    jmp object_at_0680
object_at_065d:
    imul eax, eax, 0x2b
    movsx ebx, word ptr [eax + _sprite + 35]
    {noimm8s} cmp ebx, 0xc8
    je object_at_0675
    add dword ptr [eax + _sprite + 8], ecx
object_at_0675:
    movsx edx, dx
    mov dx, word ptr [edx*2 + _nextspritesect]
object_at_0680:
    movsx eax, dx
    cmp eax, -1
    jne object_at_065d
    pop ecx
    pop ebx
    ret
StartElevSound_:
    xor dh, dh
    and dl, 2
    movsx edx, dx
    test edx, edx
    je object_at_06a3
    movsx edx, ax
    movsx eax, word ptr [_nElevSound]
    jmp object_at_06ad
object_at_06a3:
    movsx edx, ax
    movsx eax, word ptr [_nStoneSound]
object_at_06ad:
    mov ax, word ptr [eax*2 + _StaticSound]
    {noimm8s} and eax, 0xffff
    {disp32} jmp D3PlayFX_
FuncElev_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x28
    mov esi, eax
    mov dword ptr [esp + 0x1c], ebx
    movsx edi, bx
    mov di, word ptr [edi*8 + _RunData]
    test di, di
    jl object_at_06e6
    movsx eax, di
    {noimm8s} cmp eax, 0x400
    jl object_at_06fc
object_at_06e6:
    {noimm8s} mov ecx, 0x1ce
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1792
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1813
    xor eax, eax
    call __assert_
object_at_06fc:
    movsx eax, di
    imul eax, eax, 0x36
    mov dx, word ptr [eax + _Elevator + 2]
    mov dword ptr [esp + 0x24], edx
    movsx edx, dx
    mov ax, word ptr [eax + _Elevator]
    mov ebp, edx
    mov ebx, dword ptr [esp + 0x24]
    shl ebp, 3
    mov dword ptr [esp + 0x18], eax
    {noimm8s} add ebp, OFFSET FLAT:_channel
    test bx, bx
    jl object_at_0737
    {noimm8s} cmp edx, 0x1000
    jl object_at_074d
object_at_0737:
    {noimm8s} mov ecx, 0x1d4
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1792
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1837
    xor eax, eax
    call __assert_
object_at_074d:
    mov eax, esi
    {noimm8s} and eax, 0x7f0000
    {noimm8s} cmp eax, 0x10000
    {disp32} jb object_at_08c4
    mov edx, dword ptr [esp + 0x18]
    xor dh, dh
    and dl, 0x10
    mov dword ptr [esp + 0x10], edx
    {noimm8s} cmp eax, 0x10000
    jbe object_at_0783
    {noimm8s} cmp eax, 0x20000
    {disp32} je object_at_08cc
    {disp32} jmp object_at_08c4
object_at_0783:
    mov eax, dword ptr [esp + 0x18]
    xor ah, ah
    and al, 8
    cwde
    mov dx, word ptr [ebp + 4]
    test eax, eax
    je object_at_07af
    test dx, dx
    je object_at_07a6
    {noimm8s} mov dword ptr [esp + 0x20], 1
    {disp32} jmp object_at_0849
object_at_07a6:
    mov dword ptr [esp + 0x20], edx
    {disp32} jmp object_at_0849
object_at_07af:
    movsx eax, word ptr [esp + 0x10]
    test eax, eax
    je object_at_0807
    movsx esi, di
    imul esi, esi, 0x36
    cmp word ptr [esi + _Elevator + 50], 0
    {disp32} jge object_at_0849
    movsx eax, word ptr [esp + 0x1c]
    mov edx, dword ptr [eax*8 + _RunData]
    movsx eax, word ptr [_NewRun]
    {noimm8s} mov ecx, 1
    call AddRunRec_
    mov word ptr [esi + _Elevator + 50], ax
    movsx edx, word ptr [esp + 0x18]
    movsx eax, word ptr [esi + _Elevator + 52]
    mov dword ptr [esp + 0x20], ecx
    call StartElevSound_
    jmp object_at_0849
object_at_0807:
    movsx eax, di
    imul eax, eax, 0x36
    cmp dx, word ptr [eax + _Elevator + 16]
    je object_at_0843
    cmp dx, word ptr [eax + _Elevator + 14]
    jge object_at_0843
    test dx, dx
    jl object_at_0843
    {noimm8s} mov edx, 1
    movsx ebx, word ptr [esp + 0x24]
    mov dword ptr [esp + 0x20], edx
    mov dx, word ptr [ebx*8 + _channel + 4]
    mov word ptr [eax + _Elevator + 16], dx
    jmp object_at_0849
object_at_0843:
    xor eax, eax
    mov dword ptr [esp + 0x20], eax
object_at_0849:
    cmp word ptr [esp + 0x20], 0
    je object_at_089a
    movsx ebx, di
    imul ebx, ebx, 0x36
    cmp word ptr [ebx + _Elevator + 50], 0
    {disp32} jge object_at_08c4
    movsx eax, word ptr [esp + 0x1c]
    mov edx, dword ptr [eax*8 + _RunData]
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ebx + _Elevator + 50], ax
    movsx edx, word ptr [esp + 0x18]
    movsx eax, word ptr [ebx + _Elevator + 52]
object_at_0890:
    call StartElevSound_
    {disp32} jmp object_at_08c4
object_at_089a:
    movsx esi, di
    imul esi, esi, 0x36
    mov bx, word ptr [esi + _Elevator + 50]
    test bx, bx
    {disp32} jl object_at_08c4
    movsx eax, bx
    {noimm8s} mov ecx, 0xffffffff
    call SubRunRec_
    mov word ptr [esi + _Elevator + 50], cx
object_at_08c4:
    add esp, 0x28
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
object_at_08cc:
    movsx esi, di
    imul esi, esi, 0x36
    mov ax, word ptr [esi + _Elevator + 4]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esp + 0x18]
    xor ah, ah
    and al, 2
    cwde
    mov di, word ptr [esi + _Elevator + 52]
    test eax, eax
    {disp32} je object_at_0a02
    movsx eax, word ptr [esi + _Elevator + 16]
    mov ebp, dword ptr [esi + eax*4 + _Elevator + 18]
    movsx eax, word ptr [esp + 0x14]
    mov dword ptr [esp + 0xc], eax
    mov ebx, eax
    shl eax, 3
    add eax, ebx
    shl eax, 2
    mov ecx, dword ptr [esi + _Elevator + 10]
    add eax, ebx
    mov edx, dword ptr [esi + _Elevator + 6]
    {noimm8s} add eax, OFFSET FLAT:_sector
    mov ebx, edx
    add eax, 0x10
    mov edx, ebp
    call LongSeek_
    mov ebx, eax
    mov ebp, eax
    test eax, eax
    jne object_at_09b4
    movsx eax, word ptr [esp + 0x10]
    test eax, eax
    je object_at_0967
    mov dl, byte ptr [esi + _Elevator + 16]
    xor dl, 1
    movsx eax, di
    mov byte ptr [esi + _Elevator + 16], dl
    movsx edx, word ptr [esp + 0x18]
    call StartElevSound_
    {disp32} jmp object_at_0b6e
object_at_0967:
    movsx eax, di
    call StopSpriteSound_
    movsx eax, word ptr [esp + 0x1c]
    {noimm8s} mov ebx, 0xffffffff
    call SubRunRec_
    movsx eax, word ptr [esp + 0x24]
    mov word ptr [esi + _Elevator + 50], bx
    call ReadyChannel_
    movsx eax, word ptr [_nStopSound]
    movsx edx, word ptr [esi + _Elevator + 52]
    mov ax, word ptr [eax*2 + _StaticSound]
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    {disp32} jmp object_at_0b6e
object_at_09b4:
    mov edx, eax
    mov eax, dword ptr [esp + 0xc]
    call MoveSectorSprites_
    test ebx, ebx
    {disp32} jge object_at_0b6e
    {noimm8s} mov edx, 2
    mov eax, dword ptr [esp + 0xc]
    call CheckSectorSprites_
    test ax, ax
    {disp32} je object_at_0b6e
    movsx eax, word ptr [esp + 0x24]
    cmp word ptr [eax*8 + _channel + 4], 0
    sete al
    xor edx, edx
object_at_09f1:
    mov dl, al
    movsx eax, word ptr [esp + 0x24]
    call ChangeChannel_
    {disp32} jmp object_at_08c4
object_at_0a02:
    movsx ebx, word ptr [esp + 0x14]
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add eax, ebx
    add edx, eax
    mov eax, dword ptr [edx + 0xc]
    mov ecx, dword ptr [esi + _Elevator + 10]
    mov dword ptr [esp], eax
    movsx eax, word ptr [esi + _Elevator + 16]
    mov ebx, dword ptr [esi + _Elevator + 6]
    mov eax, dword ptr [esi + eax*4 + _Elevator + 18]
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp + 4], eax
    mov edx, eax
    mov eax, esp
    call LongSeek_
    mov ebp, eax
    test eax, eax
    jne object_at_0ac3
    movsx eax, word ptr [esp + 0x10]
    test eax, eax
    je object_at_0a72
    xor byte ptr [esi + _Elevator + 16], 1
    movsx edx, word ptr [esp + 0x18]
    movsx eax, word ptr [esi + _Elevator + 52]
    {disp32} jmp object_at_0890
object_at_0a72:
    movsx eax, word ptr [esp + 0x1c]
    {noimm8s} mov edi, 0xffffffff
    call SubRunRec_
    movsx eax, word ptr [esi + _Elevator + 52]
    mov word ptr [esi + _Elevator + 50], di
    call StopSpriteSound_
    movsx eax, word ptr [_nStopSound]
    movsx edx, word ptr [esi + _Elevator + 52]
    mov ax, word ptr [eax*2 + _StaticSound]
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    movsx eax, word ptr [esp + 0x24]
    call ReadyChannel_
    {disp32} jmp object_at_08c4
object_at_0ac3:
    {disp32} jle object_at_0b64
    mov eax, dword ptr [esp]
    cmp eax, dword ptr [esp + 4]
    jne object_at_0b12
    movsx eax, di
    imul esi, eax, 0x2b
    mov edx, dword ptr [esp + 0x18]
    xor dh, dh
    and dl, 4
    movsx edx, dx
    {noimm8s} add esi, OFFSET FLAT:_sprite
    test edx, edx
    je object_at_0af8
    {noimm8s} mov edx, 0x1e
    call SetQuake_
object_at_0af8:
    movsx eax, word ptr [esi + 0x21]
    mov ecx, dword ptr [esi + 8]
    mov ebx, dword ptr [esi + 4]
    push eax
    xor eax, eax
    mov edx, dword ptr [esi]
    mov ax, word ptr [_StaticSound + 52]
    call PlayFXAtXYZ_
object_at_0b12:
    mov eax, dword ptr [esp + 0x18]
    xor ah, ah
    and al, 4
    cwde
    test eax, eax
    je object_at_0b39
    movsx eax, word ptr [esp + 0x14]
    {noimm8s} mov edx, 1
    call CheckSectorSprites_
    test ax, ax
    {disp32} jne object_at_08c4
    jmp object_at_0b64
object_at_0b39:
    movsx eax, word ptr [esp + 0x14]
    xor edx, edx
    call CheckSectorSprites_
    test ax, ax
    je object_at_0b64
    movsx eax, word ptr [esp + 0x24]
    mov cx, word ptr [eax*8 + _channel + 4]
    xor edx, edx
    test cx, cx
    sete al
    {disp32} jmp object_at_09f1
object_at_0b64:
    mov edx, dword ptr [esp + 8]
    mov eax, dword ptr [esp]
    mov dword ptr [edx + 0xc], eax
object_at_0b6e:
    movsx eax, di
    cmp eax, -1
    {disp32} je object_at_08c4
    imul eax, eax, 0x2b
    mov ebx, dword ptr [eax + _sprite + 8]
    add ebx, ebp
    mov di, word ptr [eax + _sprite + 31]
    mov dword ptr [eax + _sprite + 8], ebx
    jmp object_at_0b6e
InitWallFace_:
    {noimm8s} mov word ptr [_WallFaceCount], 0x1000
    ret
BuildWallFace_:
    push ebx
    push ecx
    push edx
    push esi
    mov dx, word ptr [_WallFaceCount]
    test dx, dx
    jle object_at_0bbd
    mov ebx, edx
    dec ebx
    mov word ptr [_WallFaceCount], bx
    movsx esi, bx
    jmp object_at_0bca
object_at_0bbd:
    {noimm8s} push OFFSET FLAT:__nullarea + 1861
    call bail2dos_
    add esp, 4
object_at_0bca:
    imul eax, esi, 0x16
    xor ecx, ecx
    mov edx, dword ptr [esp + 0x18]
    mov word ptr [eax + _WallFace + 4], cx
    mov word ptr [eax + _WallFace + 2], dx
    mov edx, dword ptr [esp + 0x14]
    mov word ptr [eax + _WallFace], dx
    movsx eax, word ptr [esp + 0x1c]
    cmp eax, 8
    jle object_at_0bfd
    {noimm8s} mov word ptr [esp + 0x1c], 8
object_at_0bfd:
    lea ebx, [esp + 0x20]
    imul edx, esi, 0x16
object_at_0c04:
    mov ecx, dword ptr [esp + 0x1c]
    mov ax, word ptr [edx + _WallFace + 4]
    cmp ax, cx
    jge object_at_0c33
    movsx ecx, ax
    inc eax
    add ecx, ecx
    mov word ptr [edx + _WallFace + 4], ax
    lea eax, [edx + ecx]
    mov cx, word ptr [ebx]
    add ebx, 4
    mov word ptr [eax + _WallFace + 6], cx
    jmp object_at_0c04
object_at_0c33:
    mov eax, esi
    {noimm8s} or eax, 0x70000
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
FuncWallFace_:
    push ecx
    push esi
    push edi
    mov edi, eax
    movsx esi, bx
    mov si, word ptr [esi*8 + _RunData]
    test si, si
    jl object_at_0c5e
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl object_at_0c74
object_at_0c5e:
    {noimm8s} mov ecx, 0x290
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1792
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1883
    xor eax, eax
    call __assert_
object_at_0c74:
    movsx eax, si
    imul eax, eax, 0x16
    {noimm8s} and edi, 0x7f0000
    mov bx, word ptr [eax + _WallFace]
    {noimm8s} cmp edi, 0x10000
    jne object_at_0cca
    movsx esi, bx
    mov dx, word ptr [eax + _WallFace + 4]
    mov si, word ptr [esi*8 + _channel + 4]
    cmp si, dx
    jg object_at_0cca
    test si, si
    jl object_at_0cca
    movsx esi, si
    add esi, esi
    add esi, eax
    movsx eax, word ptr [eax + _WallFace + 2]
    shl eax, 5
    mov bx, word ptr [esi + _WallFace + 6]
    mov word ptr [eax + _wall + 14], bx
object_at_0cca:
    pop edi
    pop esi
    pop ecx
    ret
InitPoint_:
    push edx
    xor edx, edx
    xor eax, eax
    mov word ptr [_PointCount], dx
    jmp object_at_0ce5
object_at_0cdc:
    mov word ptr [edx*2 + _PointFree], ax
    inc eax
object_at_0ce5:
    movsx edx, ax
    {noimm8s} cmp edx, 0x400
    jl object_at_0cdc
    pop edx
    ret
GrabPoint_:
    push edx
    mov ax, word ptr [_PointCount]
    movsx edx, ax
    inc eax
    mov dx, word ptr [edx*2 + _PointFree]
    mov word ptr [_PointCount], ax
    mov eax, edx
    pop edx
    ret
DropPoint_:
    push ebx
    push edx
    mov ebx, eax
    mov ax, word ptr [_PointCount]
    movsx edx, ax
    dec eax
    mov word ptr [edx*2 + _PointFree], bx
    mov word ptr [_PointCount], ax
    pop edx
    pop ebx
    ret
InitSlide_:
    push edx
    {noimm8s} mov edx, 0x80
    xor eax, eax
    mov dword ptr [_SlideCount], edx
    xor edx, edx
object_at_0d3e:
    mov word ptr [eax + _SlideFree], dx
    inc edx
    add eax, 2
    {noimm8s} cmp edx, 0x80
    jl object_at_0d3e
    pop edx
    ret
GrabSlide_:
    push edx
    mov edx, dword ptr [_SlideCount]
    dec edx
    mov ax, word ptr [edx*2 + _SlideFree]
    mov dword ptr [_SlideCount], edx
    pop edx
    ret
IdentifySector_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, eax
    xor esi, esi
    jmp object_at_0dae
object_at_0d76:
    xor edx, edx
    jmp object_at_0d97
object_at_0d7a:
    mov ax, word ptr [eax + _sector]
    {noimm8s} and eax, 0xffff
    add ebx, eax
    movsx eax, di
    cmp ebx, eax
    jne object_at_0d96
    mov eax, esi
    {disp32} jmp object_at_0119
object_at_0d96:
    inc edx
object_at_0d97:
    movsx eax, si
    imul eax, eax, 0x25
    xor ecx, ecx
    movsx ebx, dx
    mov cx, word ptr [eax + _sector + 2]
    cmp ebx, ecx
    jl object_at_0d7a
    inc esi
object_at_0dae:
    cmp si, word ptr [_numsectors]
    jl object_at_0d76
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp object_at_0119
BuildSlide_:
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov esi, eax
    mov dword ptr [esp + 4], edx
    mov ebp, ebx
    mov dword ptr [esp], ecx
    mov edx, dword ptr [_SlideCount]
    test edx, edx
    jg object_at_0df3
    {noimm8s} push OFFSET FLAT:__nullarea + 1907
    call bail2dos_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
    {disp32} jmp object_at_1060
object_at_0df3:
    lea ebx, [edx - 1]
    mov dword ptr [_SlideCount], ebx
    mov ax, word ptr [_SlideCount]
    mov dword ptr [esp + 8], eax
    movsx edx, word ptr [esp + 8]
    movsx eax, word ptr [esp + 4]
    shl edx, 4
    {noimm8s} mov ecx, 0xffffffff
    call IdentifySector_
    mov word ptr [edx + _SlideData2 + 4], cx
    mov ebx, eax
    mov word ptr [edx + _SlideData2], si
    mov dword ptr [esp + 0x10], eax
    mov word ptr [edx + _SlideData2 + 2], cx
    call GrabPoint_
    mov ecx, eax
    cwde
    mov si, word ptr [edx + _SlideData2 + 2]
    shl eax, 4
    mov word ptr [edx + _SlideData2 + 2], cx
    mov word ptr [eax + _PointList + 14], si
    movsx edx, bx
    mov word ptr [eax + _PointList], bx
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov bx, word ptr [edx + eax*4 + _sector]
    mov ax, word ptr [edx + eax*4 + _sector + 2]
    mov dword ptr [esp + 0xc], eax
object_at_0e7d:
    mov edi, dword ptr [esp + 0xc]
    dec edi
    mov dword ptr [esp + 0xc], edi
    cmp di, -1
    {disp32} je object_at_0f13
    movsx eax, word ptr [esp + 8]
    shl eax, 4
    mov ax, word ptr [eax + _SlideData2 + 2]
    jmp object_at_0ec2
object_at_0ea1:
    movsx edx, bx
    cwde
    shl edx, 5
    shl eax, 4
    mov dx, word ptr [edx + _wall + 10]
    cmp dx, word ptr [eax + _PointList]
    je object_at_0f0d
    mov ax, word ptr [eax + _PointList + 14]
object_at_0ec2:
    test ax, ax
    jge object_at_0ea1
    movsx edx, bx
    shl edx, 5
    cmp word ptr [edx + _wall + 10], 0
    jl object_at_0f0d
    call GrabPoint_
    movsx ecx, word ptr [esp + 8]
    mov esi, eax
    cwde
    shl ecx, 4
    shl eax, 4
    mov di, word ptr [ecx + _SlideData2 + 2]
    mov dx, word ptr [edx + _wall + 10]
    mov word ptr [eax + _PointList + 14], di
    mov word ptr [eax + _PointList], dx
    mov word ptr [ecx + _SlideData2 + 2], si
object_at_0f0d:
    inc ebx
    {disp32} jmp object_at_0e7d
object_at_0f13:
    movsx edi, word ptr [esp + 8]
    mov eax, edi
    shl eax, 6
    mov edx, dword ptr [esp + 4]
    mov dword ptr [eax + _SlideData], edx
    mov edx, dword ptr [esp + 0x24]
    mov ecx, dword ptr [esp + 4]
    mov dword ptr [eax + _SlideData + 8], edx
    mov edx, dword ptr [esp + 0x28]
    shl ecx, 5
    mov dword ptr [eax + _SlideData + 12], edx
    mov edx, dword ptr [ecx + _wall]
    mov dword ptr [eax + _SlideData + 16], edx
    mov edx, dword ptr [ecx + _wall + 4]
    mov dword ptr [eax + _SlideData + 20], edx
    mov edx, dword ptr [esp + 0x24]
    shl edx, 5
    mov ebx, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov dword ptr [eax + _SlideData + 28], edx
    mov edx, ebp
    shl edx, 5
    mov dword ptr [eax + _SlideData + 24], ebx
    mov ebx, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov dword ptr [eax + _SlideData + 36], edx
    mov edx, dword ptr [esp + 0x28]
    shl edx, 5
    mov dword ptr [eax + _SlideData + 32], ebx
    mov ebx, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov dword ptr [eax + _SlideData + 44], edx
    mov edx, dword ptr [esp]
    shl edx, 5
    mov dword ptr [eax + _SlideData + 40], ebx
    mov ebx, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov dword ptr [eax + _SlideData + 52], edx
    mov edx, dword ptr [esp + 0x2c]
    mov dword ptr [eax + _SlideData + 4], ebp
    shl edx, 5
    mov dword ptr [eax + _SlideData + 48], ebx
    mov ebx, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov dword ptr [eax + _SlideData + 56], ebx
    movsx esi, word ptr [esp + 0x10]
    mov dword ptr [eax + _SlideData + 60], edx
    {noimm8s} mov edx, 0x383
    mov eax, esi
    call insertsprite_
    movsx edx, ax
    imul edx, edx, 0x2b
    mov ebx, edi
    shl ebx, 4
    mov word ptr [ebx + _SlideData2 + 6], ax
    {noimm8s} mov word ptr [edx + _sprite + 12], 0x8000
    mov eax, dword ptr [ecx + _wall]
    mov dword ptr [edx + _sprite], eax
    mov eax, dword ptr [ecx + _wall + 4]
    mov dword ptr [edx + _sprite + 4], eax
    mov eax, esi
    shl eax, 3
    add eax, esi
    mov eax, dword ptr [esi + eax*4 + _sector + 16]
    mov dword ptr [edx + _sprite + 8], eax
    mov eax, edi
    xor edx, edx
    {noimm8s} or eax, 0x80000
    mov word ptr [ebx + _SlideData2 + 8], dx
object_at_1060:
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
FuncSlide_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x30
    push eax
    mov esi, ebx
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    xor ebp, ebp
    mov dword ptr [esp + 0x30], eax
    test ax, ax
    jl object_at_1091
    cwde
    {noimm8s} cmp eax, 0x80
    jl object_at_10a7
object_at_1091:
    {noimm8s} mov ecx, 0x389
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1792
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1925
    xor eax, eax
    call __assert_
object_at_10a7:
    movsx edx, word ptr [esp + 0x30]
    mov edi, edx
    shl edi, 4
    mov ax, word ptr [edi + _SlideData2]
    mov dword ptr [esp + 0x2c], eax
    movsx ecx, ax
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x7f0000
    mov cx, word ptr [ecx*8 + _channel + 4]
    {noimm8s} cmp eax, 0x10000
    {disp32} jb object_at_1501
    jbe object_at_10ec
    {noimm8s} cmp eax, 0x20000
    {disp32} je object_at_1191
    {disp32} jmp object_at_1501
object_at_10ec:
    mov cx, word ptr [edi + _SlideData2 + 4]
    test cx, cx
    jl object_at_1109
    movsx eax, cx
    call SubRunRec_
    {noimm8s} mov word ptr [edi + _SlideData2 + 4], 0xffff
object_at_1109:
    movsx eax, word ptr [esp + 0x2c]
    shl eax, 3
    mov dx, word ptr [eax + _channel + 4]
    test dx, dx
    je object_at_1129
    movsx eax, dx
    cmp eax, 1
    {disp32} jne object_at_1501
object_at_1129:
    movsx edi, word ptr [esp + 0x2c]
    movsx eax, si
    movsx esi, word ptr [esp + 0x30]
    mov edx, dword ptr [eax*8 + _RunData]
    movsx eax, word ptr [_NewRun]
    shl esi, 4
    shl edi, 3
    call AddRunRec_
    mov bx, word ptr [esi + _SlideData2 + 8]
    mov word ptr [esi + _SlideData2 + 4], ax
    cmp bx, word ptr [edi + _channel + 4]
    {disp32} je object_at_1501
    xor eax, eax
    movsx edx, word ptr [esi + _SlideData2 + 6]
    mov ax, word ptr [_StaticSound + 46]
    call D3PlayFX_
    mov ax, word ptr [edi + _channel + 4]
    mov word ptr [esi + _SlideData2 + 8], ax
    {disp32} jmp object_at_1501
object_at_1191:
    movsx eax, cx
    lea ebx, [ebp + 1]
    mov esi, edx
    mov dword ptr [esp + 0xc], ebx
    shl esi, 6
    cmp eax, 1
    {disp32} jne object_at_1340
    mov edx, dword ptr [esi + _SlideData + 4]
    shl edx, 5
    mov eax, dword ptr [edx + _wall]
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [edx + _wall + 4]
    mov ebx, ecx
    mov dword ptr [esp + 4], eax
    mov edx, dword ptr [esi + _SlideData + 48]
    lea eax, [esp + 8]
    call LongSeek_
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 0x10], eax
    mov dword ptr [esp + 0x24], eax
    mov edx, dword ptr [esi + _SlideData + 52]
    lea eax, [esp + 4]
    mov ebx, ecx
    call LongSeek_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x18], eax
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [esi + _SlideData + 4]
    xor ecx, ecx
    call dragpoint_
    push 1
    mov ebx, dword ptr [esp + 0x1c]
    mov edx, dword ptr [esp + 0x14]
    movsx eax, word ptr [edi + _SlideData2 + 6]
    push 0
    shl ebx, 0xe
    push 0
    shl edx, 0xe
    call movesprite_
    cmp dword ptr [esp + 0x10], 0
    jne object_at_1249
    cmp dword ptr [esp + 0x18], 0
    jne object_at_1249
    mov ebp, dword ptr [esp + 0xc]
object_at_1249:
    movsx esi, word ptr [esp + 0x30]
    shl esi, 6
    mov eax, dword ptr [esi + _SlideData]
    shl eax, 5
    mov ecx, dword ptr [esp + 0x20]
    mov edx, dword ptr [eax + _wall]
    mov eax, dword ptr [eax + _wall + 4]
    add eax, ecx
    mov ebx, dword ptr [esp + 0x24]
    mov dword ptr [esp + 4], eax
    add edx, ebx
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [esi + _SlideData]
    mov dword ptr [esp + 8], edx
    call dragpoint_
    mov edx, dword ptr [esi + _SlideData + 12]
    shl edx, 5
    mov eax, dword ptr [edx + _wall]
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [edx + _wall + 4]
    mov ebx, ecx
    mov dword ptr [esp + 4], eax
    mov edx, dword ptr [esi + _SlideData + 56]
    lea eax, [esp + 8]
    call LongSeek_
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 0x14], eax
    mov dword ptr [esp + 0x24], eax
    mov edx, dword ptr [esi + _SlideData + 60]
    lea eax, [esp + 4]
    mov ebx, ecx
    call LongSeek_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov edi, eax
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [esi + _SlideData + 12]
    mov esi, dword ptr [esp + 0x14]
    call dragpoint_
    test esi, esi
    jne object_at_1300
    test edi, edi
    jne object_at_1300
    inc ebp
object_at_1300:
    movsx edx, word ptr [esp + 0x30]
    shl edx, 6
    mov eax, dword ptr [edx + _SlideData + 8]
    shl eax, 5
    mov edi, dword ptr [esp + 0x24]
    mov ebx, dword ptr [eax + _wall]
    add ebx, edi
    mov eax, dword ptr [eax + _wall + 4]
    mov dword ptr [esp + 8], ebx
    mov ebx, dword ptr [esp + 0x20]
    add eax, ebx
    mov dword ptr [esp + 4], eax
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [edx + _SlideData + 8]
    {disp32} jmp object_at_14a9
object_at_1340:
    test cx, cx
    {disp32} jne object_at_14b2
    mov edx, dword ptr [esi + _SlideData]
    shl edx, 5
    mov eax, dword ptr [edx + _wall]
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [edx + _wall + 4]
    mov ebx, ecx
    mov dword ptr [esp + 4], eax
    mov edx, dword ptr [esi + _SlideData + 16]
    lea eax, [esp + 8]
    call LongSeek_
    {noimm8s} mov ecx, 0x14
    mov edi, eax
    mov dword ptr [esp + 0x28], eax
    mov edx, dword ptr [esi + _SlideData + 20]
    lea eax, [esp + 4]
    mov ebx, ecx
    call LongSeek_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov ecx, eax
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esi + _SlideData]
    call dragpoint_
    test edi, edi
    jne object_at_13bd
    test ecx, ecx
    jne object_at_13bd
    mov ebp, dword ptr [esp + 0xc]
object_at_13bd:
    movsx esi, word ptr [esp + 0x30]
    shl esi, 6
    mov eax, dword ptr [esi + _SlideData + 4]
    shl eax, 5
    mov ecx, dword ptr [esp + 0x1c]
    mov edx, dword ptr [eax + _wall]
    mov eax, dword ptr [eax + _wall + 4]
    add eax, ecx
    mov ebx, dword ptr [esp + 0x28]
    mov dword ptr [esp + 4], eax
    add edx, ebx
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [esi + _SlideData + 4]
    mov dword ptr [esp + 8], edx
    call dragpoint_
    mov edx, dword ptr [esi + _SlideData + 8]
    shl edx, 5
    mov eax, dword ptr [edx + _wall]
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [edx + _wall + 4]
    mov ebx, ecx
    mov dword ptr [esp + 4], eax
    mov edx, dword ptr [esi + _SlideData + 24]
    lea eax, [esp + 8]
    call LongSeek_
    {noimm8s} mov ecx, 0x14
    mov edi, eax
    mov dword ptr [esp + 0x28], eax
    mov edx, dword ptr [esi + _SlideData + 28]
    lea eax, [esp + 4]
    mov ebx, ecx
    call LongSeek_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov ecx, eax
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esi + _SlideData + 8]
    call dragpoint_
    test edi, edi
    jne object_at_146e
    test ecx, ecx
    jne object_at_146e
    inc ebp
object_at_146e:
    movsx edx, word ptr [esp + 0x30]
    shl edx, 6
    mov eax, dword ptr [edx + _SlideData + 12]
    shl eax, 5
    mov edi, dword ptr [esp + 0x1c]
    mov ebx, dword ptr [eax + _wall]
    mov eax, dword ptr [eax + _wall + 4]
    mov esi, dword ptr [esp + 0x28]
    add eax, edi
    add ebx, esi
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 8], ebx
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [edx + _SlideData + 12]
object_at_14a9:
    mov edx, dword ptr [esp + 8]
    call dragpoint_
object_at_14b2:
    cmp ebp, 2
    jl object_at_1501
    movsx esi, word ptr [esp + 0x30]
    shl esi, 4
    movsx eax, word ptr [esi + _SlideData2 + 4]
    {noimm8s} mov ebx, 0xffffffff
    call SubRunRec_
    movsx eax, word ptr [_nStopSound]
    movsx edx, word ptr [esi + _SlideData2 + 6]
    mov word ptr [esi + _SlideData2 + 4], bx
    mov ax, word ptr [eax*2 + _StaticSound]
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    movsx eax, word ptr [esp + 0x2c]
    call ReadyChannel_
object_at_1501:
    add esp, 0x34
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildTrap_:
    push esi
    push edi
    sub esp, 0x10
    mov esi, eax
    mov dword ptr [esp], edx
    mov dword ptr [esp + 4], ebx
    mov dword ptr [esp + 8], ecx
    movsx eax, word ptr [_nTraps]
    cmp eax, 0x28
    jl object_at_1534
    {noimm8s} push OFFSET FLAT:__nullarea + 1952
    call bail2dos_
    add esp, 4
object_at_1534:
    mov bx, word ptr [_nTraps]
    mov eax, ebx
    inc eax
    movsx ecx, si
    mov word ptr [_nTraps], ax
    mov eax, ecx
    imul ecx, ecx, 0x2b
    xor edx, edx
    call changespritestat_
    {noimm8s} mov edx, 0xffff8000
    xor edi, edi
    mov word ptr [ecx + _sprite + 12], dx
    mov word ptr [ecx + _sprite + 25], di
    mov word ptr [ecx + _sprite + 27], di
    mov dword ptr [esp + 0xc], ebx
    mov word ptr [ecx + _sprite + 29], di
    {noimm8s} mov edi, 0xffffffff
    movsx ebx, bx
    mov word ptr [ecx + _sprite + 41], di
    call HeadRun_
    mov edi, ebx
    inc eax
    {noimm8s} or edi, 0x1f0000
    mov word ptr [ecx + _sprite + 37], ax
    movsx eax, word ptr [_NewRun]
    mov edx, edi
    call AddRunRec_
    mov word ptr [ecx + _sprite + 39], ax
    mov ax, word ptr [ecx + _sprite + 37]
    dec eax
    mov edx, edi
    cwde
    call AddRunRec_
    mov word ptr [ecx + _sprite + 31], ax
    {noimm8s} mov eax, 3
    call GrabTimeSlot_
    mov eax, ebx
    shl eax, 4
    mov edx, dword ptr [esp]
    mov word ptr [eax + _sTrap + 2], si
    test dx, dx
    sete al
    {noimm8s} and eax, 0xff
    add eax, 0xe
    movsx edx, word ptr [esp + 0xc]
    mov ebx, eax
    mov eax, edx
    shl eax, 4
    mov word ptr [eax + _sTrap + 4], bx
    {noimm8s} mov word ptr [eax + _sTrap], 0xffff
    mov eax, dword ptr [esp + 8]
    {noimm8s} mov ebx, 0x40
    add eax, eax
    sub ebx, eax
    lea eax, [edx + edx]
    movsx edx, bx
    mov word ptr [eax + _nTrapInterval], bx
    cmp edx, 5
    jge object_at_1635
    {noimm8s} mov word ptr [eax + _nTrapInterval], 5
object_at_1635:
    movsx eax, word ptr [esp + 0xc]
    shl eax, 4
    xor edi, edi
    mov word ptr [eax + _sTrap + 12], di
    movsx edx, word ptr [esp + 4]
    mov word ptr [eax + _sTrap + 10], di
    cmp edx, -1
    {disp32} je object_at_16f4
    {noimm8s} mov edx, 0xffffffff
    mov word ptr [eax + _sTrap + 6], dx
    mov word ptr [eax + _sTrap + 8], dx
    movsx eax, si
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 33]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    {noimm8s} mov esi, OFFSET FLAT:_sector
    add eax, edx
    add esi, eax
    xor ecx, ecx
    mov bx, word ptr [esi]
    jmp object_at_16ea
object_at_1695:
    movsx edx, bx
    shl edx, 5
    mov edi, dword ptr [esp + 4]
    cmp di, word ptr [edx + _wall + 28]
    jne object_at_16e8
    movsx eax, word ptr [esp + 0xc]
    shl eax, 4
    movsx edi, word ptr [eax + _sTrap + 6]
    cmp edi, -1
    je object_at_16d3
    mov dx, word ptr [edx + _wall + 14]
    mov word ptr [eax + _sTrap + 8], bx
    mov word ptr [eax + _sTrap + 12], dx
    jmp object_at_16f4
object_at_16d3:
    mov dx, word ptr [edx + _wall + 14]
    mov word ptr [eax + _sTrap + 6], bx
    mov word ptr [eax + _sTrap + 10], dx
object_at_16e8:
    inc ecx
    inc ebx
object_at_16ea:
    xor eax, eax
    mov ax, word ptr [esi + 2]
    cmp ecx, eax
    jl object_at_1695
object_at_16f4:
    movsx eax, word ptr [esp + 0xc]
    {noimm8s} or eax, 0x1f0000
    add esp, 0x10
    pop edi
    pop esi
    ret
FuncTrap_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov edi, eax
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    movsx edx, ax
    mov esi, edx
    shl esi, 4
    {noimm8s} add esi, OFFSET FLAT:_sTrap
    mov ax, word ptr [esi + 2]
    mov dword ptr [esp], eax
    mov eax, edi
    {noimm8s} and eax, 0x7f0000
    {noimm8s} cmp eax, 0x30000
    jb object_at_1765
    {disp32} jbe object_at_18d5
    {noimm8s} cmp eax, 0x90000
    jb object_at_175e
    {disp32} jbe object_at_18d5
    {noimm8s} cmp eax, 0xa0000
object_at_1753:
    {disp32} je object_at_18d5
    {disp32} jmp object_at_18c1
object_at_175e:
    {noimm8s} cmp eax, 0x80000
    jmp object_at_1753
object_at_1765:
    {noimm8s} cmp eax, 0x10000
    {disp32} jb object_at_18c1
    {disp32} jbe object_at_189f
    {noimm8s} cmp eax, 0x20000
    {disp32} jne object_at_18c1
    mov bx, word ptr [esi]
    test bx, bx
    {disp32} jl object_at_18d5
    mov ecx, ebx
    dec ecx
    movsx edi, cx
    mov word ptr [esi], cx
    cmp edi, 0xa
    {disp32} jg object_at_18d5
    mov ax, word ptr [esi + 4]
    test cx, cx
    jne object_at_17f4
    mov dx, word ptr [edx*2 + _nTrapInterval]
    cwde
    mov word ptr [esi], dx
    cmp eax, 0xe
    {disp32} jne object_at_18d5
    movsx eax, word ptr [esi + 6]
    cmp eax, -1
    jle object_at_17d4
    shl eax, 5
    mov dx, word ptr [esi + 0xa]
    mov word ptr [eax + _wall + 14], dx
object_at_17d4:
    movsx eax, word ptr [esi + 8]
    cmp eax, -1
    {disp32} jle object_at_18d5
    shl eax, 5
    mov dx, word ptr [esi + 0xc]
    mov word ptr [eax + _wall + 14], dx
    {disp32} jmp object_at_18d5
object_at_17f4:
    cmp edi, 5
    {disp32} jne object_at_18d5
    movsx edi, word ptr [esp]
    imul edx, edi, 0x2b
    push 1
    push 0
    movsx edx, word ptr [edx + _sprite + 23]
    movsx ebp, ax
    push edx
    xor ecx, ecx
    xor ebx, ebx
    push 0
    mov eax, edi
    mov edx, ebp
    call BuildBullet_
    cmp ebp, 0xf
    jne object_at_1856
    cwde
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 23]
    {noimm8s} sub edx, 0x200
    and dh, 7
    mov word ptr [eax + _sprite + 23], dx
    xor eax, eax
    mov edx, edi
    mov ax, word ptr [_StaticSound + 64]
object_at_184c:
    call D3PlayFX_
    {disp32} jmp object_at_18d5
object_at_1856:
    cwde
    imul eax, eax, 0x2b
    mov byte ptr [eax + _sprite + 16], 0x32
    movsx eax, word ptr [esi + 6]
    cmp eax, -1
    jle object_at_1879
    mov dx, word ptr [esi + 0xa]
    shl eax, 5
    inc edx
    mov word ptr [eax + _wall + 14], dx
object_at_1879:
    movsx eax, word ptr [esi + 8]
    cmp eax, -1
    jle object_at_1891
    mov dx, word ptr [esi + 0xc]
    shl eax, 5
    inc edx
    mov word ptr [eax + _wall + 14], dx
object_at_1891:
    xor eax, eax
    movsx edx, word ptr [esp]
    mov ax, word ptr [_StaticSound + 72]
    jmp object_at_184c
object_at_189f:
    {noimm8s} and edi, 0x3fff
    movsx eax, di
    cmp word ptr [eax*8 + _channel + 4], 0
    jle object_at_18ba
    {noimm8s} mov word ptr [esi], 0xc
    jmp object_at_18d5
object_at_18ba:
    {noimm8s} mov word ptr [esi], 0xffff
    jmp object_at_18d5
object_at_18c1:
    {noimm8s} and edi, 0x7f0000
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 1969
    call printf_
    add esp, 8
object_at_18d5:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildArrow_:
    push ebx
    push ecx
    {noimm8s} mov ebx, 0xffffffff
    movsx ecx, dx
    cwde
    xor edx, edx
    call BuildTrap_
    pop ecx
    pop ebx
    ret
BuildFireBall_:
    push ecx
    movsx ecx, bx
    cwde
    movsx ebx, dx
    {noimm8s} mov edx, 1
    call BuildTrap_
    pop ecx
    ret
BuildEnergyBlock_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 8
    {noimm8s} mov ecx, 1
    mov dx, word ptr [_nEnergyBlocks]
    movsx edi, ax
    inc edx
    mov eax, edi
    mov ebx, edi
    mov word ptr [_nEnergyBlocks], dx
    shl ebx, 3
    {noimm8s} mov edx, 0x196
    add ebx, edi
    call insertsprite_
    shl ebx, 2
    mov dword ptr [esp], eax
    lea esi, [edi + ebx]
    mov dword ptr [esp + 4], eax
    mov ebx, ecx
    mov edx, dword ptr [esi + _sector + 16]
    mov word ptr [esi + _sector + 35], ax
    mov eax, edi
    call nextsectorneighborz_
    movsx ebx, word ptr [esp]
    imul ebx, ebx, 0x2b
    mov edx, dword ptr [esi + _sector + 16]
    mov dword ptr [ebx + _sprite + 8], eax
    sub eax, edx
    sar eax, 7
    {noimm8s} cmp eax, 0xff
    jle object_at_197f
    {noimm8s} mov eax, 0xff
object_at_197f:
    movsx esi, word ptr [esp + 4]
    imul ebx, esi, 0x2b
    {noimm8s} mov ecx, 0xffff8000
    mov byte ptr [ebx + _sprite + 17], al
    xor edi, edi
    mov word ptr [ebx + _sprite + 12], cx
    mov word ptr [ebx + _sprite + 25], di
    mov word ptr [ebx + _sprite + 27], di
    mov word ptr [ebx + _sprite + 29], di
    {noimm8s} mov word ptr [ebx + _sprite + 41], 0xffff
    call HeadRun_
    inc eax
    mov word ptr [ebx + _sprite + 37], ax
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or esi, 0x250000
    dec eax
    mov edx, esi
    cwde
    mov word ptr [ebx + _sprite + 39], di
    call AddRunRec_
    mov word ptr [ebx + _sprite + 31], ax
    {noimm8s} mov eax, 3
    call GrabTimeSlot_
    mov eax, esi
    add esp, 8
    {disp32} jmp object_at_0119
ExplodeEnergyBlock_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push eax
    cwde
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 33]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    {noimm8s} mov esi, OFFSET FLAT:_sector
    add eax, edx
    add esi, eax
    xor edi, edi
    mov di, word ptr [esi]
    mov edx, edi
    xor ebx, ebx
    shl edx, 5
    jmp object_at_1a5b
object_at_1a30:
    movsx eax, word ptr [edx + _wall + 12]
    {noimm8s} mov ecx, 0xe25
    shl eax, 5
    inc ebx
    mov word ptr [eax + _wall + 14], cx
    xor cl, cl
    add edx, 0x20
    mov byte ptr [eax + _wall + 19], cl
    mov ch, 0x32
    inc edi
    mov byte ptr [eax + _wall + 18], ch
object_at_1a5b:
    xor eax, eax
    mov ax, word ptr [esi + 2]
    cmp ebx, eax
    jl object_at_1a30
    movsx eax, word ptr [esp]
    imul edx, eax, 0x2b
    {noimm8s} mov word ptr [esi + 6], 0xe25
    mov byte ptr [esi + 0x1d], 0
    mov byte ptr [esi + 0x15], 0x32
    mov bl, 0x64
    {noimm8s} mov word ptr [esi + 0x23], 0xffff
    mov byte ptr [edx + _sprite + 17], bl
    xor bh, bh
    call BuildExplosion_
    mov byte ptr [edx + _sprite + 17], bh
    add esp, 4
    {disp32} jmp object_at_0119
FuncEnergyBlock_:
    push ecx
    push esi
    push edi
    push ebp
    mov esi, eax
    mov ecx, edx
    movsx edi, bx
    {noimm8s} and eax, 0x7f0000
    mov di, word ptr [edi*8 + _RunData]
    {noimm8s} cmp eax, 0x80000
    jb object_at_1adf
    {disp32} jbe object_at_1b6f
    {noimm8s} cmp eax, 0x90000
    {disp32} jb object_at_1ba8
    {disp32} jbe object_at_1bbc
    {noimm8s} cmp eax, 0xa0000
    je object_at_1b00
    {disp32} jmp object_at_1ba8
object_at_1adf:
    {noimm8s} cmp eax, 0x20000
    {disp32} jb object_at_1ba8
    {disp32} jbe object_at_1bbc
    {noimm8s} cmp eax, 0x30000
    {disp32} je object_at_1bbc
    {disp32} jmp object_at_1ba8
object_at_1b00:
    movsx ecx, di
    imul edx, ecx, 0x2b
    mov ax, word ptr [edx + _sprite + 33]
    movsx ebx, ax
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    add ebx, eax
    movsx eax, word ptr [ebx + _sector + 35]
    cmp eax, -1
    {disp32} je object_at_1bbc
    mov eax, dword ptr [edx + _sprite + 8]
    mov esi, dword ptr [ebx + _sector + 16]
    mov dword ptr [ebx + _sector + 16], eax
    lea ebp, [eax - 0x100]
    mov eax, ecx
    mov dword ptr [edx + _sprite + 8], ebp
    call CheckRadialDamage_
    mov dword ptr [ebx + _sector + 16], esi
    mov ebx, dword ptr [edx + _sprite + 8]
    {noimm8s} add ebx, 0x100
    mov ecx, eax
    mov dword ptr [edx + _sprite + 8], ebx
    test eax, eax
    jle object_at_1bbc
object_at_1b6f:
    test ecx, ecx
    jle object_at_1bbc
    movsx edx, di
    imul eax, edx, 0x2b
    xor ebx, ebx
    mov bl, byte ptr [eax + _sprite + 17]
    cmp ecx, ebx
    jl object_at_1b99
    xor bl, bl
    mov byte ptr [eax + _sprite + 17], bl
    mov eax, edx
    call ExplodeEnergyBlock_
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
object_at_1b99:
    mov dl, bl
    sub dl, cl
    mov byte ptr [eax + _sprite + 17], dl
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
object_at_1ba8:
    {noimm8s} and esi, 0x7f0000
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 1994
    call printf_
    add esp, 8
object_at_1bbc:
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildObject_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov edi, eax
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 8], ebx
    movsx eax, word ptr [_ObjectCount]
    {noimm8s} cmp eax, 0x80
    jl object_at_1bed
    {noimm8s} push OFFSET FLAT:__nullarea + 2021
    call bail2dos_
    add esp, 4
object_at_1bed:
    mov si, word ptr [_ObjectCount]
    mov eax, esi
    inc eax
    movsx ebx, di
    mov word ptr [_ObjectCount], ax
    mov eax, ebx
    imul ebx, ebx, 0x2b
    movsx ebp, word ptr [esp + 4]
    movsx edx, word ptr [ebp*2 + _ObjectStatnum]
    call changespritestat_
    xor eax, eax
    mov word ptr [ebx + _sprite + 25], ax
    mov word ptr [ebx + _sprite + 27], ax
    mov dx, word ptr [ebx + _sprite + 12]
    mov word ptr [ebx + _sprite + 29], ax
    {noimm8s} or edx, 0x101
    {noimm8s} mov eax, 0xffffffff
    mov word ptr [ebx + _sprite + 12], dx
    mov ecx, edx
    mov word ptr [ebx + _sprite + 41], ax
    {noimm8s} and ecx, 0x7ffd
    mov word ptr [ebx + _sprite + 12], cx
    call HeadRun_
    inc eax
    xor edx, edx
    mov word ptr [ebx + _sprite + 37], ax
    movsx eax, si
    mov word ptr [ebx + _sprite + 39], dx
    mov dword ptr [esp], eax
    mov ecx, eax
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or ecx, 0x170000
    dec eax
    mov edx, ecx
    cwde
    call AddRunRec_
    mov word ptr [ebx + _sprite + 31], ax
    {noimm8s} mov eax, 3
    call GrabTimeSlot_
    mov eax, dword ptr [esp]
    mov ebx, eax
    shl ebx, 3
    sub ebx, eax
    add ebx, ebx
    {noimm8s} mov eax, 0x78
    mov edx, ecx
    mov word ptr [ebx + _ObjectList + 2], ax
    movsx eax, word ptr [_NewRun]
    mov word ptr [ebx + _ObjectList + 6], di
    call AddRunRec_
    mov word ptr [ebx + _ObjectList + 4], ax
    movsx eax, word ptr [ebp*2 + _ObjectSeq]
    cmp eax, -1
    {disp32} jle object_at_1d84
    mov ax, word ptr [eax*2 + _SeqOffsets]
    mov word ptr [ebx + _ObjectList + 8], ax
    cmp word ptr [esp + 4], 0
    jne object_at_1d25
    movsx eax, word ptr [ebx + _ObjectList + 8]
    movsx edx, word ptr [eax*2 + _SeqSize]
    lea ecx, [edx - 1]
    {noimm8s} mov eax, 4
    xor edx, edx
    call RandomSize_
    div ecx
    mov word ptr [ebx + _ObjectList], dx
object_at_1d25:
    movsx ecx, di
    imul ecx, ecx, 0x2b
    xor edx, edx
    movsx eax, word ptr [ecx + _sprite + 33]
    call insertsprite_
    mov edx, eax
    movsx eax, si
    mov ebx, eax
    shl ebx, 3
    sub ebx, eax
    mov eax, edx
    mov word ptr [ebx*2 + _ObjectList + 10], dx
    movsx ebx, ax
    imul ebx, ebx, 0x2b
    {noimm8s} mov word ptr [ebx + _sprite + 12], 0x8000
    mov eax, dword ptr [ecx + _sprite]
    mov dword ptr [ebx + _sprite], eax
    mov eax, dword ptr [ecx + _sprite + 4]
    mov dword ptr [ebx + _sprite + 4], eax
    mov eax, dword ptr [ecx + _sprite + 8]
    mov dword ptr [ebx + _sprite + 8], eax
    jmp object_at_1da6
object_at_1d84:
    {noimm8s} mov edx, 0xffffffff
    mov eax, dword ptr [esp + 8]
    xor ecx, ecx
    mov word ptr [ebx + _ObjectList + 8], dx
    neg eax
    mov word ptr [ebx + _ObjectList], cx
    mov word ptr [ebx + _ObjectList + 10], ax
object_at_1da6:
    movsx eax, si
    {noimm8s} or eax, 0x170000
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
FuncObject_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push eax
    mov edi, edx
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    sub eax, edx
    {noimm8s} mov esi, OFFSET FLAT:_ObjectList
    add eax, eax
    add esi, eax
    mov ax, word ptr [esi + 6]
    movsx ecx, ax
    imul edx, ecx, 0x2b
    mov dword ptr [esp + 8], eax
    mov ax, word ptr [edx + _sprite + 35]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x7f0000
    mov bx, word ptr [esi + 8]
    {noimm8s} cmp eax, 0x80000
    jb object_at_1e31
    {disp32} jbe object_at_22ce
    {noimm8s} cmp eax, 0x90000
    {disp32} jb object_at_2366
    {disp32} jbe object_at_2344
    {noimm8s} cmp eax, 0xa0000
    {disp32} je object_at_215a
    {disp32} jmp object_at_2366
object_at_1e31:
    {noimm8s} cmp eax, 0x20000
    {disp32} jb object_at_2366
    jbe object_at_1e4e
    {noimm8s} cmp eax, 0x30000
    {disp32} je object_at_2087
    {disp32} jmp object_at_2366
object_at_1e4e:
    mov ax, word ptr [edx + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} je object_at_2087
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x98
    je object_at_1e76
    mov eax, ecx
    call Gravity_
object_at_1e76:
    movsx eax, bx
    cmp eax, -1
    je object_at_1eae
    mov dx, word ptr [esi]
    inc edx
    mov word ptr [esi], dx
    cmp dx, word ptr [eax*2 + _SeqSize]
    jl object_at_1e94
    {noimm8s} mov word ptr [esi], 0
object_at_1e94:
    movsx eax, bx
    movsx edx, word ptr [esi]
    call GetSeqPicnum2_
    movsx edx, word ptr [esp + 8]
    imul edx, edx, 0x2b
    mov word ptr [edx + _sprite + 21], ax
object_at_1eae:
    mov di, word ptr [esi + 2]
    test di, di
    {disp32} jge object_at_208f
    mov eax, edi
    inc ax
    mov word ptr [esi + 2], ax
    {disp32} jne object_at_208f
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x98
    je object_at_1efa
    movsx edx, word ptr [esp + 8]
    imul edx, edx, 0x2b
    movsx ecx, word ptr [edx + _sprite + 33]
    mov eax, ecx
    shl eax, 3
    add eax, ecx
    mov edx, dword ptr [edx + _sprite + 8]
    cmp edx, dword ptr [ecx + eax*4 + _sector + 16]
    jge object_at_1f04
object_at_1efa:
    {noimm8s} mov dword ptr [esp + 0xc], 0x24
    jmp object_at_1f0c
object_at_1f04:
    {noimm8s} mov dword ptr [esp + 0xc], 0x22
object_at_1f0c:
    movsx edi, word ptr [esp + 8]
    imul edi, edi, 0x2b
    {noimm8s} push 0x80
    mov ecx, dword ptr [edi + _sprite + 8]
    mov ebx, dword ptr [edi + _sprite + 4]
    mov edx, dword ptr [edi + _sprite]
    movsx eax, word ptr [edi + _sprite + 33]
    call AddFlash_
    movsx edx, word ptr [edi + _sprite + 33]
    mov eax, edx
    push 4
    shl eax, 3
    {noimm8s} push 0xf0
    add eax, edx
    mov ebp, dword ptr [edi + _sprite + 4]
    push edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    xor ebx, ebx
    push ecx
    movsx edx, word ptr [esp + 0x1c]
    push ebp
    {noimm8s} mov eax, 0xffffffff
    mov ecx, dword ptr [edi + _sprite]
    call BuildAnim_
    mov edi, dword ptr [esp + 8]
    movsx eax, word ptr [esp + 4]
    {noimm8s} or edi, 0x4000
    {noimm8s} cmp eax, 0x8d
    jne object_at_1fca
    {noimm8s} mov ecx, 4
object_at_1f8e:
    mov eax, ecx
    sar eax, 2
    inc eax
    xor ebx, ebx
    movsx edx, ax
    {noimm8s} mov eax, 0x2e
    call GetSeqPicnum_
    movsx edx, ax
    movsx eax, di
    inc ecx
    call BuildCreatureChunk_
    cmp ecx, 8
    jl object_at_1f8e
    movsx eax, word ptr [esp + 8]
    {noimm8s} mov ebx, 0x14
    {noimm8s} mov edx, 0xc8
    call RadialDamageEnemy_
    jmp object_at_1ffa
object_at_1fca:
    {noimm8s} cmp eax, 0x98
    jne object_at_1ffa
    xor ecx, ecx
object_at_1fd3:
    mov eax, ecx
    sar eax, 1
    add eax, 3
    xor ebx, ebx
    movsx edx, ax
    {noimm8s} mov eax, 0x2e
    call GetSeqPicnum_
    movsx edx, ax
    movsx eax, di
    inc ecx
    call BuildCreatureChunk_
    cmp ecx, 8
    jl object_at_1fd3
object_at_1ffa:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jle object_at_2063
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x8d
    jne object_at_2063
    movsx ecx, word ptr [esp + 8]
    mov eax, ecx
    imul edx, ecx, 0x2b
    call StartRegenerate_
    mov ax, word ptr [esi + 0xa]
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [esi + 2], 0x78
    mov ebx, dword ptr [eax + _sprite]
    mov dword ptr [edx + _sprite], ebx
    mov ebx, dword ptr [eax + _sprite + 4]
    mov dword ptr [edx + _sprite + 4], ebx
    mov ebx, dword ptr [eax + _sprite + 8]
    mov dword ptr [edx + _sprite + 8], ebx
    movsx edx, word ptr [eax + _sprite + 33]
    mov eax, ecx
    call mychangespritesect_
    jmp object_at_2087
object_at_2063:
    movsx edx, word ptr [esp + 8]
    imul eax, edx, 0x2b
    movsx eax, word ptr [eax + _sprite + 31]
    call SubRunRec_
    movsx eax, word ptr [esi + 4]
    call SubRunRec_
    mov eax, edx
object_at_2082:
    call mydeletesprite_
object_at_2087:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
object_at_208f:
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x98
    je object_at_2087
    movsx eax, word ptr [esp + 8]
    imul esi, eax, 0x2b
    push 0
    push 0
    push 0
    movsx ecx, word ptr [esi + _sprite + 29]
    movsx ebx, word ptr [esi + _sprite + 27]
    movsx edx, word ptr [esi + _sprite + 25]
    shl ebx, 6
    shl edx, 6
    call movesprite_
    mov ecx, eax
    movsx eax, word ptr [esi + _sprite + 35]
    {noimm8s} cmp eax, 0x8d
    jne object_at_20e0
    mov byte ptr [esi + _sprite + 15], 1
object_at_20e0:
    {noimm8s} test ecx, 0x20000
    je object_at_211a
    movsx eax, word ptr [esp + 8]
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 25]
    mov ebx, edx
    sar ebx, 3
    sub edx, ebx
    mov word ptr [eax + _sprite + 25], dx
    movsx edx, word ptr [eax + _sprite + 27]
    mov ebx, edx
    sar ebx, 3
    sub edx, ebx
    mov word ptr [eax + _sprite + 27], dx
object_at_211a:
    mov eax, ecx
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb object_at_2087
    {disp32} jbe object_at_2087
    {noimm8s} cmp eax, 0xc000
    {disp32} jne object_at_2087
    movsx eax, word ptr [esp + 8]
    imul eax, eax, 0x2b
    xor ebx, ebx
    mov word ptr [eax + _sprite + 27], bx
    mov word ptr [eax + _sprite + 25], bx
    {disp32} jmp object_at_2087
object_at_215a:
    cmp word ptr [esi + 2], 0
    {disp32} jle object_at_2087
    mov ax, word ptr [edx + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} je object_at_2087
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x98
    jne object_at_21cb
    movsx eax, word ptr [_nRadialSpr]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0xc9
    je object_at_21cb
    movsx eax, word ptr [_nRadialBullet]
    cmp eax, 3
    je object_at_21af
    cmp eax, -1
    jg object_at_21cb
object_at_21af:
    movsx eax, word ptr [_nRadialSpr]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0x8d
    {disp32} jne object_at_2087
object_at_21cb:
    movsx edx, word ptr [esp + 8]
    mov eax, edx
    call CheckRadialDamage_
    mov edi, eax
    test eax, eax
    {disp32} jle object_at_2087
    imul edx, edx, 0x2b
    movsx eax, word ptr [edx + _sprite + 35]
    cmp eax, 0x62
    je object_at_21f4
    sub word ptr [esi + 2], di
object_at_21f4:
    movsx eax, word ptr [esp + 8]
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 35]
    {noimm8s} cmp edx, 0x98
    jne object_at_2224
    xor ecx, ecx
    mov word ptr [eax + _sprite + 29], cx
    mov word ptr [eax + _sprite + 27], cx
    mov word ptr [eax + _sprite + 25], cx
    jmp object_at_225c
object_at_2224:
    cmp edx, 0x62
    je object_at_225c
    mov di, word ptr [eax + _sprite + 25]
    mov dx, word ptr [eax + _sprite + 27]
    mov bx, word ptr [eax + _sprite + 29]
    sar di, 1
    sar dx, 1
    mov word ptr [eax + _sprite + 25], di
    sar bx, 1
    mov word ptr [eax + _sprite + 27], dx
    mov word ptr [eax + _sprite + 29], bx
object_at_225c:
    cmp word ptr [esi + 2], 0
    {disp32} jg object_at_2087
    movsx eax, word ptr [esp + 8]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0x98
    jne object_at_22b8
    mov dx, word ptr [esi + 0xa]
    {noimm8s} mov word ptr [esi + 2], 0xffff
    test dx, dx
    {disp32} jl object_at_2087
    movsx edx, dx
    mov eax, edx
    shl eax, 3
    sub eax, edx
    add eax, eax
    cmp word ptr [eax + _ObjectList + 2], 0
    {disp32} jle object_at_2087
    {noimm8s} mov word ptr [eax + _ObjectList + 2], 0xffff
    {disp32} jmp object_at_2087
object_at_22b8:
    {noimm8s} mov eax, 4
    call RandomSize_
    inc eax
    neg eax
    mov word ptr [esi + 2], ax
    {disp32} jmp object_at_2087
object_at_22ce:
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x96
    {disp32} jge object_at_2087
    mov dx, word ptr [esi + 2]
    test dx, dx
    {disp32} jle object_at_2087
    cmp eax, 0x62
    je object_at_2319
    mov ebx, edx
    sub ebx, edi
    mov word ptr [esi + 2], bx
    test bx, bx
    {disp32} jg object_at_2087
    {noimm8s} mov eax, 3
    call RandomSize_
    inc eax
    mov edi, eax
    neg edi
    mov word ptr [esi + 2], di
    {disp32} jmp object_at_2087
object_at_2319:
    {noimm8s} mov eax, 2
    call RandomSize_
    mov edx, eax
    mov ax, word ptr [_StaticSound + 94]
    shl edx, 9
    or ah, 0x20
    or eax, edx
    {noimm8s} and eax, 0xffff
    mov edx, ecx
    call D3PlayFX_
    {disp32} jmp object_at_2087
object_at_2344:
    movsx edx, bx
    cmp edx, -1
    {disp32} jle object_at_2087
    mov eax, dword ptr [esp]
    {noimm8s} mov ecx, 1
    movsx ebx, word ptr [esi]
    cwde
    call PlotSequence_
    {disp32} jmp object_at_2087
object_at_2366:
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 1994
    call printf_
    add esp, 8
    {disp32} jmp object_at_2087
BuildDrip_:
    push ebx
    push edx
    mov ebx, eax
    movsx eax, word ptr [_nDrips]
    cmp eax, 0x32
    jl object_at_239e
    {noimm8s} push OFFSET FLAT:__nullarea + 2040
    call bail2dos_
    add esp, 4
object_at_239e:
    mov ax, word ptr [_nDrips]
    movsx edx, ax
    inc eax
    shl edx, 2
    mov word ptr [_nDrips], ax
    {noimm8s} mov eax, 8
    {noimm8s} add edx, OFFSET FLAT:_sDrip
    call RandomSize_
    {noimm8s} add eax, 0x5a
    mov word ptr [edx], bx
    mov word ptr [edx + 2], ax
    movsx edx, bx
    imul edx, edx, 0x2b
    {noimm8s} mov word ptr [edx + _sprite + 12], 0x8000
    pop edx
    pop ebx
    ret
DoDrips_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    {noimm8s} mov ecx, OFFSET FLAT:_sDrip
    xor edi, edi
    {disp32} jmp object_at_246d
object_at_23f4:
    mov dx, word ptr [ecx + 2]
    dec edx
    mov word ptr [ecx + 2], dx
    test dx, dx
    jg object_at_2469
    mov ax, word ptr [ecx]
    mov dword ptr [esp], eax
    cwde
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    mov bx, word ptr [_SeqOffsets + 124]
    and ah, 0x40
    {noimm8s} and eax, 0xffff
    jne object_at_242f
    inc ebx
object_at_242f:
    {noimm8s} mov eax, 2
    movsx esi, bx
    xor edx, edx
    movsx ebx, word ptr [esi*2 + _SeqSize]
    call RandomSize_
    div ebx
    movsx eax, word ptr [esp]
    movsx ebx, dx
    mov edx, esi
    call MoveSequence_
    {noimm8s} mov eax, 8
    call RandomSize_
    {noimm8s} add eax, 0x5a
    mov word ptr [ecx + 2], ax
object_at_2469:
    inc edi
    add ecx, 4
object_at_246d:
    movsx eax, word ptr [_nDrips]
    cmp edi, eax
    {disp32} jl object_at_23f4
    xor esi, esi
    xor ebx, ebx
    jmp object_at_24f3
object_at_2482:
    add byte ptr [ebx + _sBob + 2], 4
    xor eax, eax
    mov al, byte ptr [ebx + _sBob + 2]
    shl eax, 3
    {noimm8s} and eax, 0x7ff
    movsx edx, word ptr [eax*2 + _sintable]
    mov cl, byte ptr [ebx + _sBob + 3]
    sar edx, 4
    test cl, cl
    je object_at_24c8
    movsx eax, word ptr [ebx + _sBob]
    imul eax, eax, 0x25
    mov ecx, dword ptr [ebx + _sBob + 4]
    add edx, ecx
    mov dword ptr [eax + _sector + 12], edx
    jmp object_at_24ef
object_at_24c8:
    movsx eax, word ptr [ebx + _sBob]
    imul ecx, eax, 0x25
    mov edi, dword ptr [ebx + _sBob + 4]
    add edi, edx
    mov edx, edi
    mov ebp, dword ptr [ecx + _sector + 16]
    sub edx, ebp
    mov dword ptr [ecx + _sector + 16], edi
    call MoveSectorSprites_
object_at_24ef:
    add ebx, 8
    inc esi
object_at_24f3:
    movsx eax, word ptr [_nBobs]
    cmp esi, eax
    jl object_at_2482
    add esp, 4
    {disp32} jmp object_at_0118
SnapBobs_:
    push ebx
    push ecx
    push esi
    push edi
    push eax
    mov edi, edx
    {noimm8s} mov ecx, 0xffffffff
    xor edx, edx
    xor eax, eax
    mov ebx, ecx
    jmp object_at_2541
object_at_251a:
    mov si, word ptr [eax + _sBob]
    cmp si, word ptr [esp]
    jne object_at_252e
    movsx esi, cx
    mov ebx, edx
    jmp object_at_2538
object_at_252e:
    cmp di, si
    jne object_at_253d
    movsx esi, bx
    mov ecx, edx
object_at_2538:
    cmp esi, -1
    jne object_at_254c
object_at_253d:
    add eax, 8
    inc edx
object_at_2541:
    movsx esi, word ptr [_nBobs]
    cmp edx, esi
    jl object_at_251a
object_at_254c:
    movsx eax, cx
    cmp eax, -1
    jle object_at_256a
    movsx edx, bx
    cmp edx, -1
    jle object_at_256a
    mov dl, byte ptr [edx*8 + _sBob + 2]
    mov byte ptr [eax*8 + _sBob + 2], dl
object_at_256a:
    add esp, 4
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
AddSectorBob_:
    push ecx
    sub esp, 4
    mov ecx, eax
    mov word ptr [esp], dx
    movsx eax, word ptr [_nBobs]
    {noimm8s} cmp eax, 0xc8
    jl object_at_2597
    {noimm8s} push OFFSET FLAT:__nullarea + 2057
    call bail2dos_
    add esp, 4
object_at_2597:
    movsx edx, word ptr [_nBobs]
    shl edx, 3
    mov byte ptr [edx + _sBob + 3], bl
    test bx, bx
    je object_at_25bf
    movsx ebx, cx
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    mov eax, dword ptr [ebx + eax*4 + _sector + 12]
    jmp object_at_25d0
object_at_25bf:
    movsx ebx, cx
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    mov eax, dword ptr [ebx + eax*4 + _sector + 16]
object_at_25d0:
    mov dword ptr [edx + _sBob + 4], eax
    mov bl, byte ptr [esp]
    movsx edx, word ptr [_nBobs]
    shl bl, 4
    mov eax, edx
    mov byte ptr [edx*8 + _sBob + 2], bl
    mov edx, dword ptr [esp]
    mov word ptr [eax*2 + _sBobID], dx
    mov dx, word ptr [_nBobs]
    movsx eax, dx
    mov word ptr [eax*8 + _sBob], cx
    movsx eax, cx
    mov bl, byte ptr [eax*2 + _SectFlag + 1]
    inc edx
    or bl, 0x10
    mov word ptr [_nBobs], dx
    mov byte ptr [eax*2 + _SectFlag + 1], bl
    add esp, 4
    pop ecx
    ret
FindTrail_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    movsx ebx, word ptr [_nTrails]
    xor edx, edx
    xor eax, eax
    jmp object_at_264f
object_at_263c:
    cmp cx, word ptr [eax + _sTrail + 2]
    jne object_at_264b
    mov eax, edx
    pop edx
    pop ecx
    pop ebx
    ret
object_at_264b:
    add eax, 8
    inc edx
object_at_264f:
    cmp edx, ebx
    jl object_at_263c
    mov dx, word ptr [_nTrails]
    movsx eax, dx
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [eax*8 + _sTrail + 2], cx
    mov word ptr [eax*8 + _sTrail], bx
    mov eax, edx
    inc edx
    mov word ptr [_nTrails], dx
    pop edx
    pop ecx
    pop ebx
    ret
ProcessTrailSprite_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    push eax
    push edx
    mov edx, ebx
    movsx eax, word ptr [_nTrailPoints]
    cmp eax, 0x64
    jl object_at_26a4
    {noimm8s} push OFFSET FLAT:__nullarea + 2073
    call bail2dos_
    add esp, 4
object_at_26a4:
    movsx eax, word ptr [esp + 4]
    imul eax, eax, 0x2b
    mov bx, word ptr [_nTrailPoints]
    movsx edi, bx
    mov ebp, dword ptr [eax + _sprite]
    mov eax, dword ptr [eax + _sprite + 4]
    mov dword ptr [edi*8 + _sTrailPoint + 4], eax
    movsx eax, dx
    mov edx, ebx
    inc edx
    mov dword ptr [edi*8 + _sTrailPoint], ebp
    mov word ptr [_nTrailPoints], dx
    call FindTrail_
    mov dword ptr [esp + 8], eax
    movsx ecx, ax
    mov eax, dword ptr [esp]
    {noimm8s} {load} sub eax, 0x384
    mov word ptr [esp + 0xc], ax
    shl ecx, 3
    mov al, byte ptr [esp + 0xc]
    mov dx, word ptr [ecx + _sTrail]
    mov byte ptr [edi + _nTrailPointVal], al
    movsx eax, dx
    mov esi, ebx
    cmp eax, -1
    jne object_at_273d
    mov word ptr [ecx + _sTrail], bx
    {noimm8s} mov edx, 0xffffffff
    mov word ptr [ecx + _sTrail + 4], bx
    mov word ptr [edi*2 + _nTrailPointNext], dx
    mov word ptr [edi*2 + _nTrailPointPrev], dx
    {disp32} jmp object_at_27d8
object_at_273d:
    {noimm8s} mov ecx, 0xffffffff
    mov edi, dword ptr [esp + 0xc]
object_at_2746:
    movsx eax, dx
    cmp eax, -1
    je object_at_27a3
    xor ebx, ebx
    mov bl, byte ptr [eax + _nTrailPointVal]
    add eax, eax
    cmp bx, di
    jle object_at_2798
    movsx ebx, si
    mov di, word ptr [eax + _nTrailPointPrev]
    mov word ptr [ebx*2 + _nTrailPointPrev], di
    mov word ptr [eax + _nTrailPointPrev], si
    movsx eax, word ptr [esp + 8]
    shl eax, 3
    mov word ptr [ebx*2 + _nTrailPointNext], dx
    cmp dx, word ptr [eax + _sTrail]
    jne object_at_27a3
    mov word ptr [eax + _sTrail], si
    jmp object_at_27a3
object_at_2798:
    mov ecx, edx
    mov dx, word ptr [eax + _nTrailPointNext]
    jmp object_at_2746
object_at_27a3:
    movsx eax, dx
    cmp eax, -1
    jne object_at_27d8
    movsx eax, cx
    mov word ptr [eax*2 + _nTrailPointNext], si
    movsx eax, si
    mov word ptr [eax*2 + _nTrailPointPrev], cx
    {noimm8s} mov word ptr [eax*2 + _nTrailPointNext], 0xffff
    movsx eax, word ptr [esp + 8]
    mov word ptr [eax*8 + _sTrail + 4], si
object_at_27d8:
    movsx eax, word ptr [esp + 4]
    {disp32} jmp object_at_2082
SectIsMoving_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    xor edx, edx
    xor eax, eax
    jmp object_at_2803
object_at_27ed:
    cmp cx, word ptr [eax + _sMoveSect]
    jne object_at_27ff
    {noimm8s} mov eax, 1
    pop edx
    pop ecx
    pop ebx
    ret
object_at_27ff:
    add eax, 0x10
    inc edx
object_at_2803:
    movsx ebx, word ptr [_nMoveSects]
    cmp edx, ebx
    jl object_at_27ed
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
AddMovingSector_:
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, eax
    mov dword ptr [esp], edx
    mov edi, ecx
    movsx eax, word ptr [_nMoveSects]
    cmp eax, 0x32
    jl object_at_283a
    {noimm8s} push OFFSET FLAT:__nullarea + 2141
    call bail2dos_
    add esp, 4
object_at_283a:
    movsx eax, si
    movsx ecx, bx
    call CreatePushBlock_
    mov eax, ecx
    call FindTrail_
    movsx edx, word ptr [_nMoveSects]
    {noimm8s} mov ebx, 1
    mov word ptr [edx*2 + _sMoveDir], bx
    mov dx, word ptr [_nMoveSects]
    movsx ebp, dx
    shl ebp, 4
    add edx, ebx
    {noimm8s} mov ebx, OFFSET FLAT:_sMoveSect
    mov word ptr [_nMoveSects], dx
    add ebx, ebp
    movsx edx, word ptr [esp]
    {noimm8s} mov ebp, 0x3e8
    mov word ptr [ebx + 2], ax
    mov eax, edx
    sar edx, 0x1f
    idiv ebp
    {noimm8s} mov word ptr [ebx + 4], 0xffff
    {noimm8s} mov word ptr [ebx + 8], 0xffff
    mov word ptr [ebx + 6], di
    inc eax
    and edi, 8
    mov dword ptr [ebx + 0xa], eax
    movsx eax, di
    mov word ptr [ebx], si
    test eax, eax
    je object_at_28c9
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv ebp
    movsx eax, dx
    call AllocChannel_
    mov word ptr [ebx + 0xe], ax
    jmp object_at_28cf
object_at_28c9:
    {noimm8s} mov word ptr [ebx + 0xe], 0xffff
object_at_28cf:
    movsx edx, si
    mov ebx, edx
    shl ebx, 3
    add ebx, edx
    or byte ptr [edx + ebx*4 + _sector + 27], 0x40
    add esp, 4
    pop ebp
    pop edi
    pop esi
    ret
DoMovingSects_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    {noimm8s} mov esi, OFFSET FLAT:_sMoveSect
    xor edx, edx
    xor edi, edi
    mov dword ptr [esp + 0x10], edx
    {disp32} jmp object_at_2b08
object_at_2903:
    movsx eax, word ptr [esi]
    cmp eax, -1
    {disp32} je object_at_2af9
    mov ax, word ptr [esi + 0xe]
    cwde
    cmp eax, -1
    je object_at_2928
    cmp word ptr [eax*8 + _channel + 4], 0
    {disp32} je object_at_2af9
object_at_2928:
    mov ax, word ptr [esi]
    mov dword ptr [esp + 0x14], eax
    cwde
    imul eax, eax, 0x25
    movsx ebx, word ptr [eax + _sector + 35]
    shl ebx, 4
    movsx eax, word ptr [esi + 4]
    {noimm8s} add ebx, OFFSET FLAT:_sBlockInfo
    cmp eax, -1
    jne object_at_29b3
    mov cx, word ptr [esi + 6]
    mov eax, ecx
    xor ah, ch
    and al, 0x20
    cwde
    test eax, eax
    je object_at_2966
    movsx eax, word ptr [esi + 0xe]
    xor edx, edx
    call ChangeChannel_
object_at_2966:
    xor ch, ch
    and cl, 0x10
    movsx eax, cx
    test eax, eax
    je object_at_29a3
    mov ax, word ptr [edi + _sMoveDir]
    neg eax
    mov word ptr [edi + _sMoveDir], ax
    test ax, ax
    jle object_at_2995
    movsx eax, word ptr [esi + 2]
    mov ax, word ptr [eax*8 + _sTrail]
    jmp object_at_29af
object_at_2995:
    movsx eax, word ptr [esi + 2]
    mov ax, word ptr [eax*8 + _sTrail + 4]
    jmp object_at_29af
object_at_29a3:
    movsx eax, word ptr [esi + 2]
    mov ax, word ptr [eax*8 + _sTrail]
object_at_29af:
    mov word ptr [esi + 4], ax
object_at_29b3:
    movsx eax, word ptr [esi + 4]
    shl eax, 3
    {noimm8s} add eax, OFFSET FLAT:_sTrailPoint
    mov ebp, dword ptr [ebx]
    mov ecx, dword ptr [eax]
    mov eax, dword ptr [eax + 4]
    mov edx, dword ptr [ebx + 4]
    mov ebx, eax
    sub ecx, ebp
    sub ebx, edx
    mov eax, ecx
    mov edx, ebx
    call GetMyAngle_
    movsx edx, ax
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    mov ebp, dword ptr [esi + 0xa]
    shl edx, 4
    imul ebp, edx
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    mov dword ptr [esp + 0xc], ebp
    shl eax, 4
    mov edx, dword ptr [esi + 0xa]
    imul edx, eax
    shl ecx, 0xe
    mov eax, ebp
    mov dword ptr [esp + 8], edx
    test eax, eax
    jns object_at_2a20
    neg eax
object_at_2a20:
    mov edx, eax
    mov eax, ecx
    shl ebx, 0xe
    test eax, eax
    jns object_at_2a2d
    neg eax
object_at_2a2d:
    cmp edx, eax
    jg object_at_2a49
    mov eax, dword ptr [esp + 8]
    test eax, eax
    jns object_at_2a3b
    neg eax
object_at_2a3b:
    mov edx, eax
    mov eax, ebx
    test eax, eax
    jns object_at_2a45
    neg eax
object_at_2a45:
    cmp edx, eax
    jle object_at_2a7b
object_at_2a49:
    mov dword ptr [esp + 0xc], ecx
    mov ax, word ptr [edi + _sMoveDir]
    mov dword ptr [esp + 8], ebx
    test ax, ax
    jle object_at_2a6b
    movsx eax, word ptr [esi + 4]
    mov ax, word ptr [eax*2 + _nTrailPointNext]
    jmp object_at_2a77
object_at_2a6b:
    movsx eax, word ptr [esi + 4]
    mov ax, word ptr [eax*2 + _nTrailPointPrev]
object_at_2a77:
    mov word ptr [esi + 4], ax
object_at_2a7b:
    movsx eax, word ptr [esi + 8]
    cmp eax, -1
    je object_at_2a96
    lea ecx, [esp + 8]
    lea ebx, [esp + 0xc]
    {noimm8s} mov edx, 0xffffffff
    call MoveSector_
object_at_2a96:
    mov eax, dword ptr [esp + 0xc]
    lea ecx, [esp + 8]
    lea ebx, [esp + 0xc]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [esp + 8]
    {noimm8s} mov edx, 0xffffffff
    mov dword ptr [esp], eax
    movsx eax, word ptr [esp + 0x14]
    call MoveSector_
    mov eax, dword ptr [esp + 0xc]
    cmp eax, dword ptr [esp + 4]
    jne object_at_2acf
    mov eax, dword ptr [esp + 8]
    cmp eax, dword ptr [esp]
    je object_at_2af9
object_at_2acf:
    mov ecx, esp
    lea ebx, [esp + 4]
    {noimm8s} mov edx, 0xffffffff
    movsx eax, word ptr [esi + 8]
    call MoveSector_
    lea ecx, [esp + 8]
    lea ebx, [esp + 0xc]
    {noimm8s} mov edx, 0xffffffff
    movsx eax, word ptr [esi + 8]
    call MoveSector_
object_at_2af9:
    mov ebp, dword ptr [esp + 0x10]
    add edi, 2
    inc ebp
    add esi, 0x10
    mov dword ptr [esp + 0x10], ebp
object_at_2b08:
    mov ebx, dword ptr [esp + 0x10]
    movsx eax, word ptr [_nMoveSects]
    cmp eax, ebx
    {disp32} jg object_at_2903
    add esp, 0x18
    {disp32} jmp object_at_0118
PostProcess_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x30
    {noimm8s} mov edi, OFFSET FLAT:_sMoveSect
    xor esi, esi
    xor ebp, ebp
    {disp32} jmp object_at_2be8
object_at_2b3a:
    movsx eax, word ptr [edi + 2]
    mov ax, word ptr [eax*8 + _sTrail]
    mov word ptr [edi + 4], ax
    mov ax, word ptr [edi + 6]
    xor ah, ah
    and al, 0x40
    cwde
    test eax, eax
    je object_at_2b65
    {noimm8s} mov edx, 1
    movsx eax, word ptr [edi + 0xe]
    call ChangeChannel_
object_at_2b65:
    movsx eax, word ptr [edi]
    mov dx, word ptr [eax*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    je object_at_2be1
    imul eax, eax, 0x25
    {noimm8s} add eax, OFFSET FLAT:_sector
    or byte ptr [eax + 0x1a], 0x40
    mov dh, byte ptr [eax + 0x1b]
    and dh, 0xbf
    xor ecx, ecx
    mov byte ptr [eax + 0x1b], dh
    xor eax, eax
    jmp object_at_2bd6
object_at_2b98:
    cmp esi, ecx
    je object_at_2bd2
    mov dx, word ptr [edi + 2]
    cmp dx, word ptr [eax + _sMoveSect + 2]
    jne object_at_2bd2
    mov dx, word ptr [edi]
    xor ebx, ebx
    mov word ptr [eax + _sMoveSect + 8], dx
    movsx edx, dx
    movsx eax, word ptr [eax + _sMoveSect]
    {noimm8s} mov ecx, 0xffffffff
    call SnapSectors_
    mov word ptr [ebp + _sMoveSect], cx
    jmp object_at_2be1
object_at_2bd2:
    add eax, 0x10
    inc ecx
object_at_2bd6:
    movsx edx, word ptr [_nMoveSects]
    cmp ecx, edx
    jl object_at_2b98
object_at_2be1:
    add ebp, 0x10
    inc esi
    add edi, 0x10
object_at_2be8:
    movsx eax, word ptr [_nMoveSects]
    cmp esi, eax
    {disp32} jl object_at_2b3a
    xor esi, esi
    mov dword ptr [esp + 0x24], esi
    mov dword ptr [esp + 0x1c], esi
    {disp32} jmp object_at_2c79
object_at_2c06:
    mov eax, dword ptr [esp + 0x24]
    cmp byte ptr [eax + _sBob + 3], 0
    jne object_at_2c62
    mov eax, dword ptr [esp + 0x1c]
    mov ebp, dword ptr [esp + 0x24]
    xor ecx, ecx
    mov ax, word ptr [eax + _sBobID]
    xor edi, edi
    mov dword ptr [esp + 0x2c], eax
    jmp object_at_2c57
object_at_2c2c:
    cmp ecx, esi
    je object_at_2c53
    cmp byte ptr [ebp + _sBob + 3], 0
    je object_at_2c53
    mov edx, dword ptr [esp + 0x2c]
    cmp dx, word ptr [edi + _sBobID]
    jne object_at_2c53
    movsx edx, cx
    movsx eax, si
    xor ebx, ebx
    call SnapSectors_
object_at_2c53:
    add edi, 2
    inc ecx
object_at_2c57:
    movsx eax, word ptr [_nBobs]
    cmp ecx, eax
    jl object_at_2c2c
object_at_2c62:
    mov edx, dword ptr [esp + 0x24]
    mov ebx, dword ptr [esp + 0x1c]
    inc esi
    add edx, 8
    add ebx, 2
    mov dword ptr [esp + 0x24], edx
    mov dword ptr [esp + 0x1c], ebx
object_at_2c79:
    movsx eax, word ptr [_nBobs]
    cmp esi, eax
    jl object_at_2c06
    movsx eax, word ptr [_levelnew]
    cmp eax, 0x14
    {disp32} jne object_at_2d78
    xor esi, esi
    xor ebp, ebp
    mov dword ptr [esp + 0x20], esi
    {disp32} jmp object_at_2d23
object_at_2ca1:
    mov eax, dword ptr [esp + 0x20]
    mov edx, dword ptr [esp + 0x20]
    xor edi, edi
    xor ecx, ecx
    mov di, word ptr [ebp + _sector]
    mov cx, word ptr [ebp + _sector + 2]
    mov word ptr [eax + _SectSoundSect], si
    mov ax, word ptr [_StaticSound + 124]
    add ecx, edi
    mov word ptr [edx + _SectSound], ax
    mov edx, edi
    shl ecx, 5
    shl edx, 5
    jmp object_at_2d10
object_at_2cdb:
    movsx eax, word ptr [edx + _wall + 14]
    {noimm8s} cmp eax, 0xe14
    jne object_at_2d0c
    mov byte ptr [edx + _wall + 19], 1
    mov ax, word ptr [edx + _wall + 10]
    cwde
    imul ebx, eax, 0x25
    movsx ebx, word ptr [ebx + _sector + 35]
    cmp ebx, -1
    jne object_at_2d0c
    call BuildEnergyBlock_
object_at_2d0c:
    add edx, 0x20
    inc edi
object_at_2d10:
    cmp edx, ecx
    jl object_at_2cdb
    mov ebx, dword ptr [esp + 0x20]
    add ebp, 0x25
    add ebx, 2
    inc esi
    mov dword ptr [esp + 0x20], ebx
object_at_2d23:
    movsx eax, word ptr [_numsectors]
    cmp esi, eax
    {disp32} jl object_at_2ca1
    xor esi, esi
    xor ecx, ecx
object_at_2d36:
    movsx eax, word ptr [ecx + _sprite + 35]
    {noimm8s} cmp eax, 0x400
    jge object_at_2d66
    movsx eax, word ptr [ecx + _sprite + 21]
    {noimm8s} cmp eax, 0xe13
    jne object_at_2d66
    {noimm8s} mov edx, 0x195
    movsx eax, si
    call changespritestat_
    mov byte ptr [ecx + _sprite + 15], 1
object_at_2d66:
    inc esi
    add ecx, 0x2b
    {noimm8s} cmp esi, 0x1000
    {disp32} jge object_at_2f04
    jmp object_at_2d36
object_at_2d78:
    xor esi, esi
    mov dword ptr [esp], esi
    mov dword ptr [esp + 0x18], esi
    mov dword ptr [esp + 4], esi
    {disp32} jmp object_at_2ef5
object_at_2d8a:
    mov eax, dword ptr [esp + 0x18]
    {noimm8s} mov ecx, 0x7530
    mov bx, word ptr [eax + _SectSpeed]
    mov dword ptr [esp + 0xc], ecx
    test bx, bx
    je object_at_2de7
    mov eax, dword ptr [esp]
    cmp dword ptr [eax + _SectDepth], 0
    je object_at_2de7
    mov eax, dword ptr [esp + 0x18]
    mov ax, word ptr [eax + _SectFlag]
    xor al, al
    and ah, 0x40
    {noimm8s} and eax, 0xffff
    jne object_at_2de7
    mov eax, dword ptr [esp + 0x18]
    mov edx, dword ptr [esp + 0x18]
    mov word ptr [eax + _SectSoundSect], si
    mov ax, word ptr [_StaticSound + 86]
    mov word ptr [edx + _SectSound], ax
    {disp32} jmp object_at_2ed5
object_at_2de7:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 0x18]
    xor ecx, ecx
    xor ebp, ebp
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp + 0x14], ecx
    {disp32} jmp object_at_2ec6
object_at_2e00:
    cmp esi, ecx
    {disp32} je object_at_2eb7
    cmp word ptr [ebp + _SectSpeed], 0
    {disp32} je object_at_2eb7
    mov ax, word ptr [edx + _SectFlag]
    xor al, al
    and ah, 0x40
    {noimm8s} and eax, 0xffff
    {disp32} jne object_at_2eb7
    mov eax, dword ptr [esp + 8]
    mov ax, word ptr [eax + _sector]
    mov ebx, dword ptr [esp + 0x14]
    movsx edi, ax
    mov bx, word ptr [ebx + _sector]
    shl edi, 5
    movsx ebx, bx
    mov eax, dword ptr [edi + _wall]
    shl ebx, 5
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [ebx + _wall]
    sub dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esp + 0x10]
    test eax, eax
    jns object_at_2e6d
    neg eax
object_at_2e6d:
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [edi + _wall + 4]
    sub eax, dword ptr [ebx + _wall + 4]
    mov ebx, dword ptr [esp + 0x28]
    test eax, eax
    jns object_at_2e87
    neg eax
object_at_2e87:
    {noimm8s} cmp ebx, 0x3a98
    jge object_at_2eb7
    {noimm8s} cmp eax, 0x3a98
    jge object_at_2eb7
    add eax, ebx
    cmp eax, dword ptr [esp + 0xc]
    jge object_at_2eb7
    mov bx, word ptr [_StaticSound + 86]
    mov dword ptr [esp + 0xc], eax
    mov word ptr [edx + _SectSoundSect], cx
    mov word ptr [edx + _SectSound], bx
object_at_2eb7:
    mov edi, dword ptr [esp + 0x14]
    add ebp, 2
    add edi, 0x25
    inc ecx
    mov dword ptr [esp + 0x14], edi
object_at_2ec6:
    movsx eax, word ptr [_numsectors]
    cmp ecx, eax
    {disp32} jl object_at_2e00
object_at_2ed5:
    mov ebp, dword ptr [esp]
    mov eax, dword ptr [esp + 0x18]
    mov edx, dword ptr [esp + 4]
    inc esi
    add ebp, 4
    add eax, 2
    add edx, 0x25
    mov dword ptr [esp], ebp
    mov dword ptr [esp + 0x18], eax
    mov dword ptr [esp + 4], edx
object_at_2ef5:
    movsx eax, word ptr [_numsectors]
    cmp esi, eax
    {disp32} jl object_at_2d8a
object_at_2f04:
    xor esi, esi
    xor ebx, ebx
    {disp32} jmp object_at_2f9e
object_at_2f0d:
    mov ax, word ptr [ebx + _ObjectList + 6]
    cwde
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0x98
    {disp32} jne object_at_2f9a
    mov ax, word ptr [ebx + _ObjectList + 10]
    test ax, ax
    je object_at_2f91
    {noimm8s} mov ecx, 0xffffffff
    mov edi, eax
    xor edx, edx
    mov word ptr [ebx + _ObjectList + 10], cx
    xor ecx, ecx
    jmp object_at_2f84
object_at_2f4a:
    cmp ecx, esi
    je object_at_2f80
    mov ax, word ptr [edx + _ObjectList + 6]
    cwde
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0x98
    jne object_at_2f80
    cmp di, word ptr [edx + _ObjectList + 10]
    jne object_at_2f80
    mov word ptr [ebx + _ObjectList + 10], cx
    mov word ptr [edx + _ObjectList + 10], si
    jmp object_at_2f9a
object_at_2f80:
    add edx, 0xe
    inc ecx
object_at_2f84:
    movsx eax, word ptr [_ObjectCount]
    cmp ecx, eax
    jl object_at_2f4a
    jmp object_at_2f9a
object_at_2f91:
    {noimm8s} mov word ptr [ebx + _ObjectList + 10], 0xffff
object_at_2f9a:
    add ebx, 0xe
    inc esi
object_at_2f9e:
    movsx eax, word ptr [_ObjectCount]
    cmp esi, eax
    {disp32} jl object_at_2f0d
    add esp, 0x30
    {disp32} jmp object_at_0118
ps_module_end:
