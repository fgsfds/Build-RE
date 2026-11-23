# Reconstructed player.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
PlayerInterruptKeys_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x20
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    jne player_at_0034
    xor ecx, ecx
    mov dword ptr [_lPlayerYVel], ecx
    mov dword ptr [_lPlayerXVel], ecx
    mov dword ptr [_nPlayerDAng], ecx
    {disp32} jmp player_at_0529
player_at_0034:
    {noimm8s} mov ebx, 0x18
    mov eax, esp
    xor edx, edx
    call memset_
    mov eax, esp
    call CONTROL_GetGameInput_
    mov eax, dword ptr [_lMouseSens]
    sar eax, 1
    mov edx, dword ptr [esp + 0xc]
    inc eax
    imul edx, eax
    mov ax, word ptr [_inita]
    mov dword ptr [esp + 0xc], edx
    mov edx, dword ptr [_CONTROL_ButtonState1]
    and ah, 7
    shr edx, 7
    mov word ptr [_inita], ax
    test dl, 1
    je player_at_00ab
    movsx edx, ax
    lea eax, [edx + 0x200]
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    mov ecx, eax
    shl ecx, 4
    shl eax, 2
    sub ecx, eax
    movsx eax, word ptr [edx*2 + _sintable]
    mov ebx, eax
    shl ebx, 4
    shl eax, 2
    jmp player_at_00d9
player_at_00ab:
    cwde
    lea ebx, [eax + 0x200]
    {noimm8s} and ebx, 0x7ff
    add ebx, ebx
    movsx edx, word ptr [ebx + _sintable]
    movsx eax, word ptr [eax*2 + _sintable]
    mov ecx, edx
    mov ebx, eax
    shl ecx, 3
    shl ebx, 3
    add edx, edx
    add eax, eax
    sub ecx, edx
player_at_00d9:
    sub ebx, eax
    test byte ptr [_CONTROL_ButtonState1], 1
    je player_at_0105
    mov esi, dword ptr [_lPlayerXVel]
    mov edi, dword ptr [_lPlayerYVel]
    add esi, ecx
    add edi, ebx
    mov dword ptr [_lPlayerXVel], esi
    mov dword ptr [_lPlayerYVel], edi
    {disp32} jmp player_at_024d
player_at_0105:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 1
    test al, 1
    je player_at_012f
    mov eax, dword ptr [_lPlayerXVel]
    mov edx, dword ptr [_lPlayerYVel]
    sub eax, ecx
    sub edx, ebx
    mov dword ptr [_lPlayerXVel], eax
    mov dword ptr [_lPlayerYVel], edx
    {disp32} jmp player_at_024d
player_at_012f:
    mov edx, dword ptr [esp + 8]
    test edx, edx
    {disp32} je player_at_024d
    {noimm8s} cmp edx, 0xffffe700
    jge player_at_014d
    {noimm8s} mov dword ptr [esp + 8], 0xffffe700
    jmp player_at_015d
player_at_014d:
    {noimm8s} cmp edx, 0x1900
    jle player_at_015d
    {noimm8s} mov dword ptr [esp + 8], 0x1900
player_at_015d:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x19
    test al, 1
    je player_at_01ab
    mov edx, dword ptr [esp + 8]
    mov eax, dword ptr [_nLocalPlayer]
    sar edx, 7
    movsx eax, word ptr [eax*2 + _nVertPan]
    sub eax, edx
    test ax, ax
    jge player_at_0188
    xor eax, eax
    jmp player_at_0198
player_at_0188:
    movsx edx, ax
    {noimm8s} cmp edx, 0xb8
    jle player_at_0198
    {noimm8s} mov eax, 0xb8
player_at_0198:
    mov edx, dword ptr [_nLocalPlayer]
    mov word ptr [edx*2 + _nVertPan], ax
    {disp32} jmp player_at_024d
player_at_01ab:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    mov si, word ptr [_inita]
    shr eax, 7
    {noimm8s} and esi, 0x7ff
    test al, 1
    je player_at_01fe
    movsx eax, word ptr [_inita]
    mov edx, dword ptr [esp + 8]
    {noimm8s} add eax, 0x200
    neg edx
    {noimm8s} and eax, 0x7ff
    sar edx, 7
    movsx eax, word ptr [eax*2 + _sintable]
    imul eax, edx
    mov edi, dword ptr [_lPlayerXVel]
    add edi, eax
    movsx eax, si
    movsx eax, word ptr [eax*2 + _sintable]
    jmp player_at_0236
player_at_01fe:
    movsx eax, word ptr [_inita]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, dword ptr [esp + 8]
    neg eax
    sar eax, 8
    imul edx, eax
    mov edi, dword ptr [_lPlayerXVel]
    movsx esi, si
    add edi, edx
    movsx edx, word ptr [esi*2 + _sintable]
player_at_0236:
    imul eax, edx
    mov ebp, dword ptr [_lPlayerYVel]
    add ebp, eax
    mov dword ptr [_lPlayerXVel], edi
    mov dword ptr [_lPlayerYVel], ebp
player_at_024d:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    mov edx, ecx
    shr eax, 5
    sar edx, 0x1f
    mov dword ptr [esp + 0x18], eax
    mov eax, ecx
    shl edx, 2
    {load} sbb eax, edx
    sar eax, 2
    mov esi, eax
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    shl edx, 2
    {load} sbb eax, edx
    sar eax, 2
    test byte ptr [esp + 0x18], 1
    je player_at_029b
    mov ecx, dword ptr [_lPlayerXVel]
    mov edi, dword ptr [_lPlayerYVel]
    add ecx, eax
    sub edi, esi
    mov dword ptr [_lPlayerXVel], ecx
    {disp32} jmp player_at_0340
player_at_029b:
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 6
    test dl, 1
    je player_at_02ca
    mov edx, dword ptr [_lPlayerXVel]
    mov ebx, dword ptr [_lPlayerYVel]
    sub edx, eax
    add ebx, esi
    mov dword ptr [_lPlayerXVel], edx
    mov dword ptr [_lPlayerYVel], ebx
    {disp32} jmp player_at_04aa
player_at_02ca:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr eax, 4
    shr edx, 3
    mov dword ptr [esp + 0x18], eax
    mov dword ptr [esp + 0x1c], edx
    mov eax, dword ptr [_CONTROL_ButtonState1]
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr eax, 7
    shr edx, 2
    test byte ptr [esp + 0x18], 1
    {disp32} je player_at_03f6
    test dl, 1
    je player_at_0323
    mov ebp, dword ptr [_lPlayerXVel]
    mov eax, dword ptr [_lPlayerYVel]
    add ebp, ebx
    sub eax, ecx
    mov dword ptr [_lPlayerXVel], ebp
    mov dword ptr [_lPlayerYVel], eax
    {disp32} jmp player_at_04aa
player_at_0323:
    test byte ptr [esp + 0x1c], 1
    je player_at_034b
    mov esi, dword ptr [_lPlayerXVel]
    mov edi, dword ptr [_lPlayerYVel]
    sub esi, ebx
    add edi, ecx
player_at_033a:
    mov dword ptr [_lPlayerXVel], esi
player_at_0340:
    mov dword ptr [_lPlayerYVel], edi
    {disp32} jmp player_at_04aa
player_at_034b:
    mov bx, word ptr [_inita]
    and bh, 7
    test al, 1
    je player_at_03ae
    movsx eax, bx
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, dword ptr [esp + 0xc]
    sar eax, 5
    imul edx, eax
    movsx ebx, word ptr [_inita]
    {noimm8s} add ebx, 0x200
    {noimm8s} and ebx, 0x7ff
    mov ebp, dword ptr [_lPlayerXVel]
    add ebx, ebx
    sub ebp, edx
    movsx edx, word ptr [ebx + _sintable]
    imul eax, edx
    mov edx, dword ptr [_lPlayerYVel]
    add edx, eax
    mov dword ptr [_lPlayerXVel], ebp
    mov dword ptr [_lPlayerYVel], edx
    {disp32} jmp player_at_04aa
player_at_03ae:
    movsx eax, bx
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, dword ptr [esp + 0xc]
    sar eax, 7
    imul edx, eax
    mov esi, dword ptr [_lPlayerXVel]
    sub esi, edx
    movsx edx, word ptr [_inita]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    imul eax, edx
    mov edi, dword ptr [_lPlayerYVel]
    add edi, eax
    {disp32} jmp player_at_033a
player_at_03f6:
    test dl, 1
    je player_at_043e
    mov ebp, dword ptr [_nPlayerDAng]
    sub ebp, 2
    mov dword ptr [_nPlayerDAng], ebp
    test al, 1
    je player_at_0426
    cmp ebp, -0xc
    {disp32} jge player_at_04aa
    {noimm8s} mov dword ptr [_nPlayerDAng], 0xfffffff4
    {disp32} jmp player_at_04aa
player_at_0426:
    cmp ebp, -8
    {disp32} jge player_at_04aa
    {noimm8s} mov dword ptr [_nPlayerDAng], 0xfffffff8
    {disp32} jmp player_at_04aa
player_at_043e:
    test byte ptr [esp + 0x1c], 1
    je player_at_047a
    mov edx, dword ptr [_nPlayerDAng]
    add edx, 2
    mov dword ptr [_nPlayerDAng], edx
    test al, 1
    je player_at_0469
    cmp edx, 0xc
    jle player_at_04aa
    {noimm8s} mov dword ptr [_nPlayerDAng], 0xc
    jmp player_at_04aa
player_at_0469:
    cmp edx, 8
    jle player_at_04aa
    {noimm8s} mov dword ptr [_nPlayerDAng], 8
    jmp player_at_04aa
player_at_047a:
    mov ebx, dword ptr [esp + 0xc]
    mov ebp, dword ptr [esp + 0xc]
    sar ebx, 8
    test ebp, ebp
    jge player_at_0497
    mov eax, ebx
    cmp ebx, -2
    jle player_at_04a5
    {noimm8s} mov eax, 0xfffffffe
    jmp player_at_04a5
player_at_0497:
    jle player_at_04aa
    mov eax, ebx
    cmp ebx, 2
    jge player_at_04a5
    {noimm8s} mov eax, 2
player_at_04a5:
    mov dword ptr [_nPlayerDAng], eax
player_at_04aa:
    mov ebp, dword ptr [_nPlayerDAng]
    test ebp, ebp
    jge player_at_04c8
    lea eax, [ebp + 1]
    mov dword ptr [_nPlayerDAng], eax
    test eax, eax
    jle player_at_04c8
    xor ebx, ebx
    mov dword ptr [_nPlayerDAng], ebx
player_at_04c8:
    mov ecx, dword ptr [_nPlayerDAng]
    test ecx, ecx
    jle player_at_04e7
    lea esi, [ecx - 1]
    mov dword ptr [_nPlayerDAng], esi
    test esi, esi
    jge player_at_04e7
    xor ebp, ebp
    mov dword ptr [_nPlayerDAng], ebp
player_at_04e7:
    mov eax, dword ptr [_lPlayerXVel]
    mov edx, dword ptr [_lPlayerXVel]
    sar eax, 5
    sar edx, 6
    add eax, edx
    mov edx, dword ptr [_lPlayerXVel]
    sub edx, eax
    mov eax, dword ptr [_lPlayerYVel]
    mov dword ptr [_lPlayerXVel], edx
    mov edx, dword ptr [_lPlayerYVel]
    sar eax, 6
    sar edx, 5
    mov ebx, dword ptr [_lPlayerYVel]
    add eax, edx
    sub ebx, eax
    mov dword ptr [_lPlayerYVel], ebx
player_at_0529:
    add esp, 0x20
player_at_052c:
    pop ebp
player_at_052d:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
RestoreSavePoint_:
    push esi
    cwde
    shl eax, 4
    {noimm8s} add eax, OFFSET FLAT:_sPlayerSave
    mov esi, dword ptr [eax]
    mov dword ptr [edx], esi
    mov edx, dword ptr [eax + 4]
    mov dword ptr [ebx], edx
    mov edx, dword ptr [eax + 8]
    mov dword ptr [ecx], edx
    mov ebx, dword ptr [esp + 8]
    mov dx, word ptr [eax + 0xc]
    mov word ptr [ebx], dx
    mov edx, dword ptr [esp + 0xc]
    mov ax, word ptr [eax + 0xe]
    mov word ptr [edx], ax
    pop esi
    {noimm8s} ret 8
SetSavePoint_:
    cwde
    shl eax, 4
    {noimm8s} add eax, OFFSET FLAT:_sPlayerSave
    mov dword ptr [eax], edx
    mov dword ptr [eax + 4], ebx
    mov dword ptr [eax + 8], ecx
    mov edx, dword ptr [esp + 4]
    mov word ptr [eax + 0xc], dx
    mov edx, dword ptr [esp + 8]
    mov word ptr [eax + 0xe], dx
    {noimm8s} ret 8
feebtag_:
    push esi
    push edi
    push ebp
    sub esp, 0x24
    mov ebp, dword ptr [esp + 0x34]
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 0xc], ebx
    mov eax, dword ptr [esp + 0x3c]
    mov dword ptr [esp], eax
    mov eax, ecx
    movsx ecx, cx
    mov edx, ecx
    shl edx, 3
    add edx, ecx
    {noimm8s} {disp8} mov word ptr [ebp], 0xffff
    mov bx, word ptr [ecx + edx*4 + _sector]
    mov dx, word ptr [ecx + edx*4 + _sector + 2]
    mov dword ptr [esp + 0x18], edx
    mov edx, dword ptr [esp + 0x38]
    xor dh, dh
    and dl, 2
    mov dword ptr [esp + 0x10], edx
    mov edx, dword ptr [esp + 0x38]
    xor dh, dh
    and dl, 1
    mov dword ptr [esp + 0x14], ebx
    mov dword ptr [esp + 0x1c], edx
player_at_05ea:
    cwde
    cmp eax, -1
    {disp32} je player_at_06c9
    mov bx, word ptr [eax*2 + _headspritesect]
player_at_05fc:
    movsx eax, bx
    cmp eax, -1
    {disp32} je player_at_06c9
    mov dx, word ptr [eax*2 + _nextspritesect]
    imul eax, eax, 0x2b
    mov di, word ptr [eax + _sprite + 35]
    mov dword ptr [esp + 0x20], edx
    movsx edx, di
    {noimm8s} cmp edx, 0x384
    {disp32} jl player_at_06c0
    movsx ecx, word ptr [eax + _sprite + 12]
    {noimm8s} test ecx, 0xffff8000
    {disp32} jne player_at_06c0
    mov esi, dword ptr [esp + 8]
    mov ecx, dword ptr [eax + _sprite]
    sub ecx, esi
    mov esi, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite + 8]
    sub eax, dword ptr [esp + 0xc]
    sub esi, dword ptr [esp + 4]
    {noimm8s} cmp eax, 0x1400
    jge player_at_06c0
    {noimm8s} cmp eax, 0xffff9c00
    jle player_at_06c0
    imul esi, esi
    mov eax, ecx
    imul eax, ecx
    add eax, esi
    call ksqrt_
    mov esi, dword ptr [esp]
    mov ecx, eax
    cmp eax, esi
    jge player_at_06c0
    {noimm8s} cmp edx, 0x3b6
    je player_at_0696
    {noimm8s} cmp edx, 0x3b5
    jne player_at_069f
player_at_0696:
    movsx eax, word ptr [esp + 0x1c]
    test eax, eax
    jne player_at_06c0
player_at_069f:
    movsx eax, di
    {noimm8s} cmp eax, 0x390
    je player_at_06b0
    {noimm8s} cmp eax, 0x391
    jne player_at_06b9
player_at_06b0:
    movsx eax, word ptr [esp + 0x10]
    test eax, eax
    jne player_at_06c0
player_at_06b9:
    mov dword ptr [esp], ecx
    {disp8} mov word ptr [ebp], bx
player_at_06c0:
    mov ebx, dword ptr [esp + 0x20]
    {disp32} jmp player_at_05fc
player_at_06c9:
    mov edx, dword ptr [esp + 0x18]
    dec edx
    movsx eax, dx
    mov dword ptr [esp + 0x18], edx
    cmp eax, -1
    jl player_at_06f7
    mov ebx, dword ptr [esp + 0x14]
    movsx eax, word ptr [esp + 0x14]
    inc ebx
    shl eax, 5
    mov dword ptr [esp + 0x14], ebx
    mov ax, word ptr [eax + _wall + 10]
    {disp32} jmp player_at_05ea
player_at_06f7:
    add esp, 0x24
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
InitPlayer_:
    push edx
    {noimm8s} mov edx, 0xffffffff
    xor eax, eax
player_at_0708:
    add eax, 0x40
    mov word ptr [eax + _nPlayerTorch + 6], dx
    {noimm8s} cmp eax, 0x200
    jne player_at_0708
    pop edx
    ret
InitPlayerKeys_:
    push edx
    cwde
    shl eax, 6
    xor edx, edx
    mov word ptr [eax + _PlayerList + 20], dx
    pop edx
    ret
InitPlayerInventory_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, eax
    movsx esi, ax
    {noimm8s} mov ebx, 0x40
    mov ecx, esi
    {noimm8s} mov eax, OFFSET FLAT:_PlayerList
    shl ecx, 6
    xor edx, edx
    add eax, ecx
    call memset_
    {noimm8s} mov ebx, 0xffffffff
    {noimm8s} mov eax, 4
    mov word ptr [esi*2 + _nPlayerItem], bx
    mov word ptr [esi*2 + _nPlayerSwear], ax
    mov eax, esi
    {noimm8s} mov ebx, 3
    call ResetPlayerWeapons_
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_nLocalPlayer]
    mov word ptr [esi*2 + _nPlayerLives], bx
    mov word ptr [ecx + _PlayerList + 6], ax
    {noimm8s} mov ebx, 6
    mov word ptr [ecx + _PlayerList + 62], ax
    xor eax, eax
    mov word ptr [esi*2 + _nPistolClip], bx
    mov word ptr [esi*2 + _nPlayerClip], ax
    mov word ptr [ecx + _PlayerList + 50], ax
    cmp esi, edx
    jne player_at_07bc
    mov word ptr [_bMapMode], ax
player_at_07bc:
    movsx edx, di
    xor ecx, ecx
    {noimm8s} add edi, 0xdf3
    mov ebx, edx
    movsx eax, di
    mov word ptr [edx*2 + _nPlayerScore], cx
    call loadtile_
    mov ecx, dword ptr [edx*4 + _waloff + 14284]
    movsx eax, word ptr [edx*2 + _tilesizx + 7142]
    movsx edx, word ptr [edx*2 + _tilesizy + 7142]
    imul edx, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx ax, byte ptr [ecx + eax]
    mov word ptr [ebx*2 + _nPlayerColor], ax
    {disp32} jmp player_at_052d
GetPlayerFromSprite_:
    cwde
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 31]
    mov ax, word ptr [eax*8 + _RunData]
    ret
RestartPlayer_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov edi, eax
    movsx esi, ax
    mov ecx, esi
    shl ecx, 6
    add esi, esi
    mov ax, word ptr [ecx + _PlayerList + 6]
    mov dx, word ptr [esi + _nDoppleSprite]
    movsx ebx, ax
    mov dword ptr [esp + 8], edx
    cmp ebx, -1
    jle player_at_08c4
    imul edx, ebx, 0x2b
    movsx eax, word ptr [edx + _sprite + 31]
    call DoSubRunRec_
    mov dx, word ptr [edx + _sprite + 37]
    dec edx
    movsx eax, dx
    call FreeRun_
    mov eax, ebx
    xor edx, edx
    call changespritestat_
    {noimm8s} mov edx, 0xffffffff
    movsx eax, word ptr [esi + _nPlayerFloorSprite]
    mov word ptr [ecx + _PlayerList + 6], dx
    cmp eax, -1
    jle player_at_0896
    call mydeletesprite_
player_at_0896:
    movsx ebx, word ptr [esp + 8]
    cmp ebx, -1
    jle player_at_08c4
    imul edx, ebx, 0x2b
    movsx eax, word ptr [edx + _sprite + 31]
    call DoSubRunRec_
    mov ax, word ptr [edx + _sprite + 37]
    dec eax
    cwde
    call FreeRun_
    mov eax, ebx
    call mydeletesprite_
player_at_08c4:
    call GrabBody_
    movsx esi, di
    mov ecx, eax
    shl esi, 4
    movsx ebx, ax
    {noimm8s} add esi, OFFSET FLAT:_sPlayerSave
    mov dword ptr [esp + 0xc], eax
    mov eax, ebx
    movsx edx, word ptr [esi + 0xc]
    call mychangespritesect_
    {noimm8s} mov edx, 0x64
    mov eax, ebx
    call changespritestat_
    test cx, cx
    jl player_at_0902
    {noimm8s} cmp ebx, 0x1000
    jl player_at_0918
player_at_0902:
    {noimm8s} mov ecx, 0x2e5
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1024
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1033
    xor eax, eax
    call __assert_
player_at_0918:
    movsx eax, word ptr [esp + 0xc]
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 0x64
    movsx eax, word ptr [eax + _sprite + 33]
    call insertsprite_
    mov edx, eax
    movsx eax, di
    mov word ptr [eax*2 + _nDoppleSprite], dx
    mov eax, edx
    mov dword ptr [esp + 4], eax
    test ax, ax
    jl player_at_0951
    cwde
    {noimm8s} cmp eax, 0x1000
    jl player_at_0967
player_at_0951:
    {noimm8s} mov ecx, 0x2ec
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1024
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1058
    xor eax, eax
    call __assert_
player_at_0967:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    {disp32} jle player_at_0a78
    mov dx, word ptr [_nCurStartSprite]
    movsx eax, dx
    movsx eax, word ptr [eax*2 + _nNetStartSprite]
    imul eax, eax, 0x2b
    inc edx
    {noimm8s} mov ecx, OFFSET FLAT:_sprite
    mov word ptr [_nCurStartSprite], dx
    add ecx, eax
    mov eax, edx
    cmp ax, word ptr [_nNetStartSprites]
    jl player_at_09af
    xor ebx, ebx
    mov word ptr [_nCurStartSprite], bx
player_at_09af:
    movsx eax, word ptr [esp + 0xc]
    imul ebx, eax, 0x2b
    mov edx, dword ptr [ecx]
    mov dword ptr [ebx + _sprite], edx
    mov edx, dword ptr [ecx + 4]
    mov dword ptr [ebx + _sprite + 4], edx
    mov edx, dword ptr [ecx + 8]
    mov dword ptr [ebx + _sprite + 8], edx
    movsx edx, word ptr [ecx + 0x21]
    call mychangespritesect_
    mov ax, word ptr [ecx + 0x17]
    mov word ptr [ebx + _sprite + 23], ax
    xor edx, edx
    movsx eax, word ptr [ebx + _sprite + 33]
    call insertsprite_
    mov dword ptr [esp + 0x10], eax
    test ax, ax
    jl player_at_0a04
    cwde
    {noimm8s} cmp eax, 0x1000
    jl player_at_0a1a
player_at_0a04:
    {noimm8s} mov ecx, 0x300
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1024
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1089
    xor eax, eax
    call __assert_
player_at_0a1a:
    movsx ebx, word ptr [esp + 0xc]
    imul ebx, ebx, 0x2b
    movsx edx, word ptr [esp + 0x10]
    imul edx, edx, 0x2b
    mov eax, dword ptr [ebx + _sprite]
    mov dword ptr [edx + _sprite], eax
    mov eax, dword ptr [ebx + _sprite + 4]
    mov dword ptr [edx + _sprite + 4], eax
    mov eax, dword ptr [ebx + _sprite + 8]
    mov dword ptr [edx + _sprite + 8], eax
    mov ah, 0x40
    mov byte ptr [edx + _sprite + 18], ah
    {noimm8s} mov ecx, 0x20
    mov byte ptr [edx + _sprite + 17], ah
    mov eax, edi
    mov word ptr [edx + _sprite + 12], cx
    {noimm8s} add eax, 0xdf3
    mov word ptr [edx + _sprite + 21], ax
    jmp player_at_0abc
player_at_0a78:
    movsx ebx, word ptr [esp + 0xc]
    imul ebx, ebx, 0x2b
    mov eax, dword ptr [esi]
    mov dword ptr [ebx + _sprite], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [ebx + _sprite + 4], eax
    movsx eax, word ptr [esi + 0xc]
    mov edx, eax
    shl edx, 3
    add edx, eax
    mov eax, dword ptr [eax + edx*4 + _sector + 16]
    mov dword ptr [ebx + _sprite + 8], eax
    mov ax, word ptr [esi + 0xe]
    mov word ptr [ebx + _sprite + 23], ax
    {noimm8s} mov dword ptr [esp + 0x10], 0xffffffff
player_at_0abc:
    movsx ebp, word ptr [esp + 0xc]
    imul ecx, ebp, 0x2b
    movsx eax, di
    mov edx, dword ptr [esp + 0x10]
    mov dword ptr [esp], eax
    mov word ptr [eax*2 + _nPlayerFloorSprite], dx
    {noimm8s} mov eax, 0x101
    mov dl, 0xf4
    mov word ptr [ecx + _sprite + 12], ax
    mov bl, 0x3a
    mov byte ptr [ecx + _sprite + 14], dl
    mov byte ptr [ecx + _sprite + 16], bl
    xor dh, dh
    mov bh, 0x28
    mov byte ptr [ecx + _sprite + 15], dh
    mov byte ptr [ecx + _sprite + 17], bh
    mov byte ptr [ecx + _sprite + 18], bh
    mov byte ptr [ecx + _sprite + 19], dh
    {noimm8s} mov eax, 0x19
    mov byte ptr [ecx + _sprite + 20], dh
    {noimm8s} mov edx, 0x12
    xor ebx, ebx
    call GetSeqPicnum_
    mov word ptr [ecx + _sprite + 21], ax
    mov eax, ebp
    xor edx, edx
    call GetSpriteHeight_
    mov word ptr [ecx + _sprite + 25], dx
    mov word ptr [ecx + _sprite + 27], dx
    mov word ptr [_nStandHeight], ax
    mov word ptr [ecx + _sprite + 29], dx
    call HeadRun_
    mov word ptr [ecx + _sprite + 39], dx
    movsx edx, word ptr [esp + 4]
    imul edx, edx, 0x2b
    {noimm8s} mov ebx, 0xffffffff
    inc eax
    mov word ptr [ecx + _sprite + 41], bx
    mov word ptr [ecx + _sprite + 37], ax
    mov eax, dword ptr [ecx + _sprite]
    mov dword ptr [edx + _sprite], eax
    mov eax, dword ptr [ecx + _sprite + 4]
    mov dword ptr [edx + _sprite + 4], eax
    mov eax, dword ptr [ecx + _sprite + 8]
    mov dword ptr [edx + _sprite + 8], eax
    mov al, byte ptr [ecx + _sprite + 17]
    mov byte ptr [edx + _sprite + 17], al
    mov al, byte ptr [ecx + _sprite + 18]
    xor bl, bl
    mov byte ptr [edx + _sprite + 18], al
    mov byte ptr [edx + _sprite + 20], bl
    mov byte ptr [edx + _sprite + 19], bl
    mov al, byte ptr [ecx + _sprite + 14]
    mov byte ptr [edx + _sprite + 14], al
    mov ax, word ptr [ecx + _sprite + 23]
    mov word ptr [edx + _sprite + 23], ax
    mov ax, word ptr [ecx + _sprite + 12]
    mov word ptr [edx + _sprite + 12], ax
    call HeadRun_
    inc eax
    mov word ptr [edx + _sprite + 37], ax
    mov edx, dword ptr [esp]
    xor ecx, ecx
    shl edx, 6
    {noimm8s} mov eax, 0x320
    mov word ptr [edx + _PlayerList + 4], cx
    mov ebx, dword ptr [_nNetPlayerCount]
    mov word ptr [edx + _PlayerList], ax
    test ebx, ebx
    je player_at_0c27
    mov ebx, eax
    add ebx, eax
    mov word ptr [edx + _PlayerList], bx
player_at_0c27:
    movsx edx, di
    xor ecx, ecx
    shl edx, 6
    mov eax, dword ptr [esp + 0xc]
    mov word ptr [edx + _PlayerList + 2], cx
    mov word ptr [edx + _PlayerList + 6], ax
    mov bx, word ptr [edx + _PlayerList + 12]
    mov word ptr [edx + _PlayerList + 8], cx
    test bx, bx
    jl player_at_0c5b
    mov word ptr [edx + _PlayerList + 12], cx
player_at_0c5b:
    movsx eax, di
    mov ecx, eax
    xor edx, edx
    shl ecx, 6
    mov word ptr [eax*2 + _nPlayerTorch], dx
    mov word ptr [ecx + _PlayerList + 18], dx
    xor edx, edx
    mov ebx, eax
    call SetTorch_
    xor eax, eax
    mov word ptr [ebx*2 + _nPlayerInvisible], ax
    xor edx, edx
    mov ax, word ptr [esi + 0xc]
    mov word ptr [ecx + _PlayerList + 54], dx
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [ecx + _PlayerList + 52], dx
    mov word ptr [ebx*2 + _nPlayerViewSect], ax
    mov word ptr [ecx + _PlayerList + 58], dx
    {noimm8s} mov eax, 0x19
    mov word ptr [ebx*2 + _nPlayerDouble], dx
    mov word ptr [ecx + _PlayerList + 16], ax
    mov word ptr [ebx*2 + _nPlayerPushSound], si
    movsx eax, word ptr [ecx + _PlayerList + 50]
    mov word ptr [ecx + _PlayerList + 56], si
    cmp eax, 7
    jne player_at_0cec
    mov ax, word ptr [ecx + _PlayerList + 60]
    mov word ptr [ecx + _PlayerList + 50], ax
player_at_0cec:
    movsx eax, di
    mov edx, eax
    xor ebx, ebx
    shl edx, 6
    {noimm8s} mov ecx, 0x64
    mov word ptr [edx + _PlayerList + 60], bx
    movsx ebx, word ptr [_levelnum]
    mov word ptr [edx + _PlayerList + 14], cx
    cmp ebx, 0x14
    jle player_at_0d25
    xor esi, esi
    call ResetPlayerWeapons_
    mov word ptr [edx + _PlayerList + 22], si
    jmp player_at_0d2a
player_at_0d25:
    call RestoreMinAmmo_
player_at_0d2a:
    {noimm8s} mov eax, 0xffffffff
    {noimm8s} mov ebx, 0xffffc900
    movsx ecx, di
    xor esi, esi
    mov word ptr [ecx*2 + _nPlayerGrenade], ax
    mov word ptr [ecx*2 + _eyelevel], bx
    mov word ptr [ecx*2 + _dVertPan], si
    mov word ptr [ecx*2 + _nTemperature], si
    xor esi, esi
    {noimm8s} mov eax, 3
    mov dword ptr [ecx*4 + _nYDamage], esi
    mov dword ptr [ecx*4 + _nXDamage], esi
    {noimm8s} mov esi, 0x5c
    call RandomSize_
    mov word ptr [ecx*2 + _nVertPan], si
    mov word ptr [ecx*2 + _nDestVertPan], si
    movsx esi, word ptr [esp + 4]
    imul esi, esi, 0x2b
    {noimm8s} mov ebx, 0x5a
    {noimm8s} add eax, 3
    mov word ptr [ecx*2 + _nBreathTimer], bx
    mov ebx, ecx
    mov word ptr [ecx*2 + _nTauntTimer], ax
    mov ax, word ptr [esi + _sprite + 37]
    {noimm8s} or ebx, 0xa0000
    dec eax
    mov edx, ebx
    cwde
    call AddRunRec_
    mov word ptr [esi + _sprite + 31], ax
    movsx esi, word ptr [esp + 0xc]
    imul esi, esi, 0x2b
    mov ax, word ptr [esi + _sprite + 37]
    dec eax
    mov edx, ebx
    cwde
    shl ecx, 6
    call AddRunRec_
    mov word ptr [esi + _sprite + 31], ax
    cmp word ptr [ecx + _PlayerList + 62], 0
    jge player_at_0e0a
    movsx eax, word ptr [_NewRun]
    mov edx, ebx
    call AddRunRec_
    mov word ptr [ecx + _PlayerList + 62], ax
player_at_0e0a:
    movsx edx, di
    mov eax, edx
    call BuildRa_
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_0e47
    mov eax, dword ptr [esp + 0xc]
    mov word ptr [_nLocalSpr], ax
    xor eax, eax
    xor edx, edx
    mov dword ptr [_nPlayerDAng], eax
    call SetMagicFrame_
    call RestoreGreenPal_
    mov word ptr [_bPlayerPan], dx
    mov word ptr [_bLockPan], dx
player_at_0e47:
    movsx esi, di
    push esi
    imul edi, esi, 0xb
    {noimm8s} push OFFSET FLAT:__nullarea + 1124
    {noimm8s} add edi, OFFSET FLAT:_szPlayerName
    {noimm8s} mov ebx, 0x20
    push edi
    xor edx, edx
    mov ebp, esi
    call sprintf_
    add esp, 0xc
    shl ebp, 5
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    {noimm8s} mov eax, OFFSET FLAT:_sPlayerInput
    mov word ptr [esi*2 + _namelen], cx
    mov dword ptr [esi*4 + _totalvel], edx
    add eax, ebp
    mov ecx, esi
    call memset_
    mov bh, 0xff
    xor ecx, esi
    mov byte ptr [ebp + _sPlayerInput + 15], bh
    mov word ptr [esi*2 + _nDeathType], cx
    xor ebx, ebx
    mov ecx, dword ptr [_nLocalPlayer]
    mov dword ptr [esi*4 + _nQuake], ebx
    cmp esi, ecx
    jne player_at_0ec1
    xor eax, eax
    call SetHealthFrame_
player_at_0ec1:
    add esp, 0x14
    {disp32} jmp player_at_052c
GrabPlayer_:
    push edx
    movsx eax, word ptr [_PlayerCount]
    cmp eax, 8
    jge player_at_0eea
    mov dx, word ptr [_PlayerCount]
    movsx eax, dx
    inc edx
    mov word ptr [_PlayerCount], dx
    pop edx
    ret
player_at_0eea:
    {noimm8s} mov eax, 0xffffffff
    pop edx
    ret
StartDeathSeq_:
    push ebx
    push ecx
    push esi
    push edi
    sub esp, 0xc
    mov esi, eax
    mov dword ptr [esp + 8], edx
    movsx ecx, ax
    mov eax, ecx
    call FreeRa_
    mov eax, ecx
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList + 6]
    mov dword ptr [esp + 4], edx
    xor edx, edx
    mov word ptr [eax + _PlayerList], dx
    movsx eax, word ptr [esp + 4]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    mov ebx, eax
    shl ebx, 3
    add ebx, eax
    shl ebx, 2
    add ebx, eax
    mov di, word ptr [ebx + _sector + 31]
    test di, di
    jle player_at_0f59
    mov eax, edi
    mov edx, ecx
    dec eax
    {noimm8s} or edx, 0x70000
    cwde
    call SignalRun_
player_at_0f59:
    movsx eax, si
    cmp word ptr [eax*2 + _nPlayerGrenade], 0
    jl player_at_0f7c
    {noimm8s} push 0xffffd8f0
    xor ecx, ecx
    xor ebx, ebx
    xor edx, edx
    call ThrowGrenade_
    {disp32} jmp player_at_104f
player_at_0f7c:
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} je player_at_104f
    shl eax, 6
    mov ax, word ptr [eax + _PlayerList + 50]
    mov dword ptr [esp], eax
    test ax, ax
    {disp32} jle player_at_104f
    cwde
    cmp eax, 6
    {disp32} jg player_at_104f
    movsx ebx, word ptr [esp + 4]
    imul ebx, ebx, 0x2b
    mov bx, word ptr [ebx + _sprite + 33]
    movsx eax, bx
    shl eax, 2
    cmp dword ptr [eax + _SectBelow], -1
    jle player_at_0fce
    mov bx, word ptr [eax + _SectBelow]
player_at_0fce:
    call GrabBodyGunSprite_
    movsx ebx, bx
    movsx edi, ax
    mov edx, ebx
    mov eax, edi
    call changespritesect_
    movsx eax, word ptr [esp + 4]
    imul eax, eax, 0x2b
    imul ecx, edi, 0x2b
    mov edx, dword ptr [eax + _sprite]
    mov dword ptr [ecx + _sprite], edx
    mov eax, dword ptr [eax + _sprite + 4]
    mov dword ptr [ecx + _sprite + 4], eax
    mov eax, ebx
    shl ebx, 3
    add ebx, eax
    mov eax, dword ptr [eax + ebx*4 + _sector + 16]
    {noimm8s} sub eax, 0x200
    movsx ebx, word ptr [esp]
    mov dword ptr [ecx + _sprite + 8], eax
    mov ax, word ptr [ebx*2 + _nActionEyeLevel + 40]
    {noimm8s} add eax, 0x384
    movsx edx, ax
    mov eax, edi
    call changespritestat_
    mov ax, word ptr [ebx*2 + _nGunLotag + 10]
    mov word ptr [ecx + _sprite + 21], ax
    mov eax, edi
    call BuildItemAnim_
player_at_104f:
    movsx edi, si
    mov eax, edi
    lea ebx, [edi + edi]
    {noimm8s} mov ecx, 0x5c
    call StopFiringWeapon_
    mov word ptr [ebx + _nVertPan], cx
    movsx ecx, word ptr [esp + 4]
    imul ecx, ecx, 0x2b
    {noimm8s} mov word ptr [ebx + _eyelevel], 0xc900
    xor eax, eax
    {noimm8s} mov edx, 0xf
    mov word ptr [ebx + _nPlayerInvisible], ax
    mov ah, byte ptr [ecx + _sprite + 13]
    mov word ptr [ebx + _dVertPan], dx
    and ah, 0x7f
    {noimm8s} mov edx, 0xfffffffe
    mov byte ptr [ecx + _sprite + 13], ah
    mov eax, edi
    call SetNewWeaponImmediate_
    movsx eax, word ptr [ecx + _sprite + 33]
    cmp word ptr [eax*2 + _SectDamage], 0
    jle player_at_10c6
    {noimm8s} mov word ptr [ebx + _nDeathType], 2
    jmp player_at_10d1
player_at_10c6:
    mov eax, dword ptr [esp + 8]
    mov word ptr [ebx + _nDeathType], ax
player_at_10d1:
    mov edi, dword ptr [esp + 8]
    add di, di
    mov dword ptr [esp + 8], edi
    jne player_at_1112
    movsx eax, word ptr [esp + 4]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    je player_at_1112
    movsx eax, si
    shl eax, 6
    {noimm8s} mov word ptr [eax + _PlayerList + 4], 0x10
    jmp player_at_1126
player_at_1112:
    movsx eax, si
    mov edx, dword ptr [esp + 8]
    shl eax, 6
    add edx, 0x11
    mov word ptr [eax + _PlayerList + 4], dx
player_at_1126:
    movsx edx, si
    mov eax, edx
    shl eax, 6
    xor ebx, ebx
    mov word ptr [eax + _PlayerList + 2], bx
    movsx eax, word ptr [eax + _PlayerList + 6]
    imul eax, eax, 0x2b
    {noimm8s} and word ptr [eax + _sprite + 12], 0xfefe
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jne player_at_11a5
    lea eax, [edx + edx]
    mov di, word ptr [eax + _nPlayerLives]
    test di, di
    jle player_at_1178
    mov eax, edi
    dec eax
    imul eax, eax, 3
    {noimm8s} add eax, 7
    xor edx, edx
    cwde
    call BuildStatusAnim_
player_at_1178:
    cmp word ptr [_levelnum], 0
    jle player_at_118d
    movsx eax, si
    dec word ptr [eax*2 + _nPlayerLives]
player_at_118d:
    movsx eax, si
    add eax, eax
    cmp word ptr [eax + _nPlayerLives], 0
    jge player_at_11a5
    xor ecx, ecx
    mov word ptr [eax + _nPlayerLives], cx
player_at_11a5:
    movsx edx, si
    xor esi, esi
    mov edi, dword ptr [_nLocalPlayer]
    mov dword ptr [edx*4 + _totalvel], esi
    cmp edx, edi
    jne player_at_11c0
    call RefreshStatus_
player_at_11c0:
    add esp, 0xc
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
AddAmmo_:
    push ecx
    push esi
    push edi
    mov ecx, eax
    test bx, bx
    jne player_at_11d7
    {noimm8s} mov ebx, 1
player_at_11d7:
    movsx eax, cx
    movsx esi, dx
    shl eax, 6
    mov ax, word ptr [eax + esi*2 + _PlayerList + 32]
    movsx esi, ax
    {noimm8s} cmp esi, 0x12c
    jl player_at_11fe
    test bx, bx
    jle player_at_11fe
    xor eax, eax
    pop edi
    pop esi
    pop ecx
    ret
player_at_11fe:
    add eax, ebx
    movsx ebx, ax
    {noimm8s} cmp ebx, 0x12c
    jle player_at_1210
    {noimm8s} mov eax, 0x12c
player_at_1210:
    movsx ebx, cx
    mov esi, ebx
    movsx edi, dx
    shl esi, 6
    mov word ptr [esi + edi*2 + _PlayerList + 32], ax
    cmp ebx, dword ptr [_nLocalPlayer]
    jne player_at_123a
    cmp dx, word ptr [_nCounterBullet]
    jne player_at_123a
    cwde
    call SetCounter_
player_at_123a:
    movsx eax, dx
    cmp eax, 1
    jne player_at_125a
    movsx eax, cx
    add eax, eax
    cmp word ptr [eax + _nPistolClip], 0
    jne player_at_125a
    {noimm8s} mov word ptr [eax + _nPistolClip], 6
player_at_125a:
    {noimm8s} mov eax, 1
    pop edi
    pop esi
    pop ecx
    ret
SetPlayerMummified_:
    push ebx
    push ecx
    push esi
    push edi
    mov ebx, eax
    mov ecx, edx
    cwde
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList + 6]
    movsx edx, dx
    imul edx, edx, 0x2b
    xor esi, esi
    mov word ptr [edx + _sprite + 27], si
    mov word ptr [eax + _PlayerList + 8], cx
    mov word ptr [edx + _sprite + 25], si
    test cx, cx
    je player_at_12b2
    {noimm8s} mov ecx, 0xd
    {noimm8s} mov esi, 0xa
    mov word ptr [eax + _PlayerList + 4], cx
    mov word ptr [eax + _PlayerList + 16], si
    jmp player_at_12c5
player_at_12b2:
    {noimm8s} mov edx, 0x19
    mov word ptr [eax + _PlayerList + 4], si
    mov word ptr [eax + _PlayerList + 16], dx
player_at_12c5:
    movsx eax, bx
    shl eax, 6
    xor edi, edi
    mov word ptr [eax + _PlayerList + 2], di
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
ShootStaff_:
    push ebx
    push ecx
    push edx
    cwde
    {noimm8s} mov edx, 0xf
    shl eax, 6
    xor ebx, ebx
    mov word ptr [eax + _PlayerList + 4], dx
    {noimm8s} mov ecx, 0x19
    mov word ptr [eax + _PlayerList + 2], bx
    mov word ptr [eax + _PlayerList + 16], cx
    pop edx
    pop ecx
    pop ebx
    ret
PlayAlert_:
    push edx
    push eax
    {noimm8s} push 0x12c
    call StatusMessage_
    add esp, 8
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 126]
    call PlayLocalSound_
player_at_1323:
    pop edx
    ret
DoKenTest_:
    push edx
    mov ax, word ptr [_PlayerList + 6]
    cwde
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    movsx eax, word ptr [eax*2 + _headspritesect]
player_at_133f:
    cmp eax, -1
    je player_at_1323
    movsx edx, word ptr [eax*2 + _nextspritesect]
    cmp edx, eax
    jne player_at_135d
    {noimm8s} push OFFSET FLAT:__nullarea + 1130
    call bail2dos_
    add esp, 4
player_at_135d:
    mov eax, edx
    jmp player_at_133f
    {disp8} lea eax, [eax]
player_dispatch_1364:
    .long player_at_25ef
player_dispatch_1368:
    .long player_at_260b
player_dispatch_136c:
    .long player_at_267f
player_dispatch_1370:
    .long player_at_26be
player_dispatch_1374:
    .long player_at_2640
player_dispatch_1378:
    .long player_at_2720
player_dispatch_137c:
    .long player_at_272a
player_dispatch_1380:
    .long player_at_275b
player_dispatch_1384:
    .long player_at_2767
player_dispatch_1388:
    .long player_at_2640
player_dispatch_138c:
    .long player_at_2640
player_dispatch_1390:
    .long player_at_2872
player_dispatch_1394:
    .long player_at_28d6
player_dispatch_1398:
    .long player_at_28da
player_dispatch_139c:
    .long player_at_28e1
player_dispatch_13a0:
    .long player_at_28e8
player_dispatch_13a4:
    .long player_at_28ef
player_dispatch_13a8:
    .long player_at_28f6
player_dispatch_13ac:
    .long player_at_2640
player_dispatch_13b0:
    .long player_at_2914
player_dispatch_13b4:
    .long player_at_2974
player_dispatch_13b8:
    .long player_at_26be
player_dispatch_13bc:
    .long player_at_2982
player_dispatch_13c0:
    .long player_at_2993
player_dispatch_13c4:
    .long player_at_29a7
player_dispatch_13c8:
    .long player_at_2640
player_dispatch_13cc:
    .long player_at_29bb
player_dispatch_13d0:
    .long player_at_29c7
player_dispatch_13d4:
    .long player_at_2640
player_dispatch_13d8:
    .long player_at_2640
player_dispatch_13dc:
    .long player_at_2640
player_dispatch_13e0:
    .long player_at_2ae5
player_dispatch_13e4:
    .long player_at_2af4
player_dispatch_13e8:
    .long player_at_2640
player_dispatch_13ec:
    .long player_at_2640
player_dispatch_13f0:
    .long player_at_2640
player_dispatch_13f4:
    .long player_at_2640
player_dispatch_13f8:
    .long player_at_2640
player_dispatch_13fc:
    .long player_at_2640
player_dispatch_1400:
    .long player_at_2afe
player_dispatch_1404:
    .long player_at_2b02
player_dispatch_1408:
    .long player_at_2b09
player_dispatch_140c:
    .long player_at_2b10
player_dispatch_1410:
    .long player_at_2bae
player_dispatch_1414:
    .long player_at_2bc6
player_dispatch_1418:
    .long player_at_2640
player_dispatch_141c:
    .long player_at_2982
player_dispatch_1420:
    .long player_at_2993
player_dispatch_1424:
    .long player_at_29a7
player_dispatch_1428:
    .long player_at_26be
player_dispatch_142c:
    .long player_at_29bb
player_dispatch_1430:
    .long player_at_29c7
player_dispatch_1434:
    .long player_at_2640
player_dispatch_1438:
    .long player_at_2c2d
player_dispatch_143c:
    .long player_at_2c99
FuncPlayer_:
    push ecx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x158
    push eax
    push edx
    movsx edi, bx
    xor edx, edx
    mov di, word ptr [edi*8 + _RunData]
    mov dword ptr [esp + 0x128], edx
    test di, di
    jl player_at_146d
    movsx eax, di
    cmp eax, 8
    jl player_at_1483
player_at_146d:
    {noimm8s} mov ecx, 0x4bf
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1024
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1159
    xor eax, eax
    call __assert_
player_at_1483:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 10]
    cmp edx, -1
    {disp32} je player_at_3a43
    mov dx, word ptr [eax + _PlayerList + 6]
    mov dword ptr [esp + 0x134], edx
    movsx edx, dx
    imul esi, edx, 0x2b
    mov cx, word ptr [ebx*2 + _nDoppleSprite]
    mov dword ptr [esp + 0x144], ecx
    movsx ecx, cx
    imul ecx, ecx, 0x2b
    {noimm8s} mov ebp, OFFSET FLAT:_sprite
    add ebp, ecx
    mov cx, word ptr [eax + _PlayerList + 4]
    mov dword ptr [esp + 0xf0], ecx
    mov dword ptr [esp + 0x15c], ecx
    mov ecx, dword ptr [esp + 4]
    {noimm8s} and ecx, 0x7f0000
    {noimm8s} add esi, OFFSET FLAT:_sprite
    {noimm8s} cmp ecx, 0x80000
    jb player_at_152c
    mov ebx, dword ptr [esp + 4]
    mov dword ptr [esp + 0x108], ebx
    {disp32} jbe player_at_37e4
    {noimm8s} cmp ecx, 0x90000
    {disp32} jb player_at_3a43
    {disp32} jbe player_at_3a01
    {noimm8s} cmp ecx, 0xa0000
    {disp32} je player_at_37b5
    {disp32} jmp player_at_3a43
player_at_152c:
    {noimm8s} cmp ecx, 0x20000
    {disp32} jne player_at_3a43
    mov ecx, ebx
    shl ecx, 5
    mov eax, dword ptr [ecx + _sPlayerInput]
    sar eax, 0xe
    mov word ptr [esi + 0x19], ax
    mov eax, dword ptr [ecx + _sPlayerInput + 4]
    sar eax, 0xe
    mov word ptr [esi + 0x1b], ax
    movsx edx, byte ptr [ecx + _sPlayerInput + 15]
    cmp edx, -1
    jle player_at_1571
    mov eax, ebx
    call UseItem_
    mov byte ptr [ecx + _sPlayerInput + 15], 0xff
player_at_1571:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 2]
    mov dword ptr [esp + 0x84], edx
    movsx edx, word ptr [esp + 0xf0]
    movsx eax, word ptr [eax + _PlayerList + 16]
    movsx edx, word ptr [edx*2 + _nHeightTemplate]
    mov ebx, dword ptr [esp + 0x84]
    movsx edx, word ptr [edx*4 + _ActionSeq]
    call GetSeqPicnum_
    mov word ptr [esi + 0x15], ax
    mov word ptr [ebp + 0x15], ax
    lea eax, [ecx + ecx]
    mov dx, word ptr [eax + _nPlayerTorch]
    test dx, dx
    jle player_at_160e
    mov ebx, edx
    dec bx
    mov word ptr [eax + _nPlayerTorch], bx
    jne player_at_15e1
    mov eax, ecx
    xor edx, edx
    call SetTorch_
    jmp player_at_160e
player_at_15e1:
    cmp ecx, dword ptr [_nLocalPlayer]
    je player_at_160e
    {noimm8s} mov word ptr [_nFlashDepth], 5
    push 0
    mov ecx, dword ptr [esi + 8]
    mov ebx, dword ptr [esi + 4]
    mov edx, dword ptr [esi]
    movsx eax, word ptr [esi + 0x21]
    call AddFlash_
    {noimm8s} mov word ptr [_nFlashDepth], 2
player_at_160e:
    movsx edx, di
    lea eax, [edx + edx]
    mov bx, word ptr [eax + _nPlayerDouble]
    test bx, bx
    jle player_at_1646
    mov ecx, ebx
    dec ecx
    mov word ptr [eax + _nPlayerDouble], cx
    movsx eax, cx
    {noimm8s} cmp eax, 0x96
    jne player_at_1646
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_1646
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1189
    call PlayAlert_
player_at_1646:
    movsx edx, di
    lea eax, [edx + edx]
    mov bx, word ptr [eax + _nPlayerInvisible]
    test bx, bx
    jle player_at_169d
    mov ecx, ebx
    dec cx
    mov word ptr [eax + _nPlayerInvisible], cx
    jne player_at_1681
    and byte ptr [esi + 0xd], 0x7f
    movsx eax, word ptr [eax + _nPlayerFloorSprite]
    cmp eax, -1
    jle player_at_169d
    imul eax, eax, 0x2b
    and byte ptr [eax + _sprite + 13], 0x7f
    jmp player_at_169d
player_at_1681:
    movsx eax, cx
    {noimm8s} cmp eax, 0x96
    jne player_at_169d
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_169d
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1221
    call PlayAlert_
player_at_169d:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    mov cx, word ptr [eax + _PlayerList + 12]
    test cx, cx
    jle player_at_16d7
    mov ebx, ecx
    dec ebx
    mov word ptr [eax + _PlayerList + 12], bx
    movsx eax, bx
    {noimm8s} cmp eax, 0x96
    jne player_at_16d7
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_16d7
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1253
    call PlayAlert_
player_at_16d7:
    movsx eax, di
    shl eax, 2
    mov ecx, dword ptr [eax + _nQuake]
    test ecx, ecx
    je player_at_170d
    mov edx, ecx
    neg edx
    mov dword ptr [eax + _nQuake], edx
    test edx, edx
    jle player_at_170d
    lea ebx, [edx - 0x200]
    mov dword ptr [eax + _nQuake], ebx
    test ebx, ebx
    jge player_at_170d
    xor edx, edx
    mov dword ptr [eax + _nQuake], edx
player_at_170d:
    movsx eax, di
    shl eax, 5
    mov ax, word ptr [eax + _sPlayerInput + 8]
    mov cx, word ptr [esi + 0x17]
    shl eax, 2
    add eax, ecx
    and ah, 7
    movsx edx, word ptr [esp + 0x134]
    mov word ptr [esi + 0x17], ax
    mov eax, edx
    mov bx, word ptr [esi + 0x1d]
    call Gravity_
    movsx eax, word ptr [esi + 0x1d]
    {noimm8s} cmp eax, 0x1964
    jl player_at_175f
    movsx eax, bx
    {noimm8s} cmp eax, 0x1964
    jge player_at_175f
    xor eax, eax
    mov ax, word ptr [_StaticSound + 34]
    call D3PlayFX_
player_at_175f:
    mov ax, word ptr [esi + 0x21]
    movsx edx, di
    mov dword ptr [esp + 0x14c], eax
    movsx eax, word ptr [edx*2 + _nPlayerViewSect]
    mov ax, word ptr [eax*2 + _SectFlag]
    mov dword ptr [esp + 0xec], eax
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0xd8], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [esp + 0xb4], eax
    mov eax, edx
    shl eax, 5
    mov edx, dword ptr [eax + _sPlayerInput]
    mov eax, dword ptr [eax + _sPlayerInput + 4]
    shl eax, 2
    shl edx, 2
    sar eax, 2
    sar edx, 2
    mov dword ptr [esp + 0x8c], eax
    movsx eax, word ptr [esi + 0x1d]
    mov dword ptr [esp + 0x88], edx
    mov edx, eax
    shl edx, 2
    sar edx, 2
    mov dword ptr [esp + 0x6c], edx
    {noimm8s} cmp eax, 0x2000
    jle player_at_17df
    {noimm8s} mov word ptr [esi + 0x1d], 0x2000
player_at_17df:
    movsx eax, di
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 8], 0
    je player_at_181d
    mov eax, dword ptr [esp + 0x88]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [esp + 0x88], eax
    mov eax, dword ptr [esp + 0x8c]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [esp + 0x8c], eax
player_at_181d:
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0xd4], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [esp + 0xd0], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [esp + 0xa0], eax
    mov ax, word ptr [esi + 0x21]
    mov dword ptr [esp + 0xfc], eax
    mov eax, dword ptr [esp + 0xec]
    xor al, al
    and ah, 0x20
    cwde
    test eax, eax
    {noimm8s} mov dword ptr [esp + 0xb8], 0xffffec00
    mov ax, word ptr [esi + 0x1d]
    mov bx, word ptr [_bSlipMode]
    mov dword ptr [esp + 0x13c], eax
    test bx, bx
    je player_at_18cf
    mov eax, dword ptr [esp + 0x88]
    mov ecx, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    xor ebx, ebx
    sar eax, 0xe
    mov dword ptr [esp + 0xdc], ebx
    add ecx, eax
    mov eax, dword ptr [esp + 0x8c]
    mov dword ptr [esi], ecx
    sar eax, 0xe
    mov ecx, dword ptr [esi + 8]
    add edx, eax
    movsx eax, word ptr [esp + 0x134]
    mov dword ptr [esi + 4], edx
    mov ebx, edx
    mov edx, dword ptr [esi]
    call setsprite_
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov dword ptr [esi + 8], eax
    {disp32} jmp player_at_195d
player_at_18cf:
    push 0
    mov eax, dword ptr [esp + 0xbc]
    push eax
    mov ecx, dword ptr [esp + 0x74]
    mov ebx, dword ptr [esp + 0x94]
    {noimm8s} push 0x1400
    movsx eax, word ptr [esp + 0x140]
    mov edx, dword ptr [esp + 0x94]
    mov dword ptr [esp + 0xbc], eax
    call movesprite_
    push 0
    mov edx, dword ptr [esp + 0xbc]
    mov dword ptr [esp + 0xe0], eax
    mov ax, word ptr [esi + 0x21]
    lea ebx, [esi + 8]
    mov dword ptr [esp + 0x120], eax
    push edx
    movsx eax, byte ptr [esi + 0x10]
    {noimm8s} push 0x1400
    shl eax, 2
    lea edx, [esi + 4]
    push eax
    lea ecx, [esp + 0x12c]
    mov eax, esi
    call pushmove_
    mov eax, dword ptr [esp + 0x11c]
    cmp ax, word ptr [esi + 0x21]
    je player_at_195d
    movsx edx, ax
    mov eax, dword ptr [esp + 0xb0]
    call mychangespritesect_
player_at_195d:
    movsx ebx, word ptr [esi + 0x21]
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [esi]
    call inside_
    test eax, eax
    jne player_at_19ab
    movsx edx, word ptr [esp + 0xfc]
    movsx eax, word ptr [esp + 0x134]
    call mychangespritesect_
    mov eax, dword ptr [esp + 0xd4]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0xd0]
    mov dx, word ptr [esi + 0x1d]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 0x13c]
    cmp ax, dx
    jge player_at_19ab
    mov word ptr [esi + 0x1d], ax
player_at_19ab:
    mov ax, word ptr [_bTouchFloor]
    mov dword ptr [esp + 0x150], eax
    movsx eax, word ptr [esi + 0x21]
    mov bx, word ptr [eax*2 + _SectFlag]
    mov eax, ebx
    xor al, bl
    and ah, 0x20
    mov dword ptr [esp + 0x110], eax
    test ax, ax
    je player_at_1a08
    movsx ecx, di
    mov eax, dword ptr [ecx*4 + _nXDamage]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [ecx*4 + _nXDamage], eax
    mov eax, dword ptr [ecx*4 + _nYDamage]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [ecx*4 + _nYDamage], eax
player_at_1a08:
    movsx eax, bx
    test ah, 0x80
    {disp32} je player_at_1ae0
    cmp word ptr [esp + 0x150], 0
    {disp32} je player_at_1ae0
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jle player_at_1a39
    call FinishLevel_
    {disp32} jmp player_at_3a43
player_at_1a39:
    movsx eax, word ptr [esp + 0x134]
    movsx edx, word ptr [_nSpiritSprite]
    call GetAngleToSprite_
    xor ecx, ecx
    mov word ptr [esi + 0x17], ax
    mov dword ptr [_lPlayerYVel], ecx
    mov dword ptr [_lPlayerXVel], ecx
    {noimm8s} mov word ptr [esi + 0x1d], 0
    {noimm8s} mov word ptr [esi + 0x1b], 0
    mov ax, word ptr [esi + 0x1b]
    mov word ptr [esi + 0x19], ax
    movsx eax, word ptr [_nFreeze]
    mov dword ptr [_nPlayerDAng], ecx
    cmp eax, 1
    {disp32} jge player_at_3a43
    {noimm8s} mov word ptr [_nFreeze], 1
    call StopAllSounds_
    call StopLocalSound_
    call InitSpiritHead_
    movsx eax, di
    {noimm8s} mov ebx, 0x5c
    add eax, eax
    movsx edx, word ptr [_levelnum]
    mov word ptr [eax + _nDestVertPan], bx
    cmp edx, 0xb
    jne player_at_1acf
    mov esi, ebx
    add esi, 0x2e
    mov word ptr [eax + _nDestVertPan], si
    {disp32} jmp player_at_3a43
player_at_1acf:
    mov ecx, ebx
    add ecx, 0xb
    mov word ptr [eax + _nDestVertPan], cx
    {disp32} jmp player_at_3a43
player_at_1ae0:
    {noimm8s} test dword ptr [esp + 0xdc], 0x3c000
    {disp32} je player_at_1dbf
    cmp word ptr [esp + 0x150], 0
    {disp32} je player_at_1c01
    movsx ebx, di
    mov eax, dword ptr [ebx*4 + _nXDamage]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [ebx*4 + _nXDamage], eax
    mov eax, dword ptr [ebx*4 + _nYDamage]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov ecx, dword ptr [_nLocalPlayer]
    mov dword ptr [ebx*4 + _nYDamage], eax
    cmp ebx, ecx
    jne player_at_1b5a
    movsx eax, word ptr [esp + 0x13c]
    test eax, eax
    jns player_at_1b49
    neg eax
player_at_1b49:
    {noimm8s} cmp eax, 0x200
    jle player_at_1b5a
    {noimm8s} mov word ptr [ebx*2 + _nDestVertPan], 0x5c
player_at_1b5a:
    movsx eax, word ptr [esp + 0x13c]
    {noimm8s} cmp eax, 0x1964
    {disp32} jl player_at_1c01
    movsx ecx, word ptr [esp + 0x134]
    {noimm8s} sub eax, 0x1964
    mov dx, word ptr [esi + 0x19]
    mov bx, word ptr [esi + 0x1b]
    sar dx, 2
    sar bx, 2
    sar eax, 7
    mov word ptr [esi + 0x19], dx
    add eax, 0xa
    mov word ptr [esi + 0x1b], bx
    {noimm8s} mov edx, 0xffffffff
    movsx ebx, ax
    mov eax, ecx
    call DamageEnemy_
    movsx eax, di
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    jg player_at_1bec
    {noimm8s} mov word ptr [esi + 0x1b], 0
    mov ax, word ptr [esi + 0x1b]
    mov word ptr [esi + 0x19], ax
    mov eax, ecx
    call StopSpriteSound_
    mov ax, word ptr [esi + 0x21]
    or ah, 0x40
    mov ecx, dword ptr [esi + 8]
    cwde
    mov ebx, dword ptr [esi + 4]
    push eax
    xor eax, eax
    mov edx, dword ptr [esi]
    mov ax, word ptr [_StaticSound + 120]
    call PlayFXAtXYZ_
    jmp player_at_1c01
player_at_1bec:
    mov ax, word ptr [_StaticSound + 54]
    or ah, 0x20
    {noimm8s} and eax, 0xffff
    mov edx, ecx
    call D3PlayFX_
player_at_1c01:
    mov eax, dword ptr [esp + 0xdc]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x4000
    {disp32} jb player_at_1dbf
    jbe player_at_1c26
    {noimm8s} cmp eax, 0x8000
    je player_at_1c32
    {disp32} jmp player_at_1dbf
player_at_1c26:
    mov ebx, dword ptr [esp + 0xdc]
    and bh, 0x3f
    jmp player_at_1c49
player_at_1c32:
    mov ebx, dword ptr [esp + 0xdc]
    {noimm8s} and ebx, 0x3fff
    shl ebx, 5
    mov bx, word ptr [ebx + _wall + 10]
player_at_1c49:
    test bx, bx
    {disp32} jl player_at_1dbf
    movsx eax, bx
    mov dword ptr [esp + 0xbc], eax
    mov edx, eax
    shl eax, 3
    add eax, edx
    movsx eax, word ptr [edx + eax*4 + _sector + 33]
    cmp eax, 0x2d
    {disp32} jne player_at_1dbf
    cmp word ptr [esp + 0x150], 0
    {disp32} je player_at_1dbf
    mov eax, dword ptr [esp + 0xdc]
    and ah, 0x3f
    cwde
    call GetWallNormal_
    mov dx, word ptr [esi + 0x17]
    add dh, 4
    and dh, 7
    cwde
    movsx edx, dx
    call AngleDiff_
    cwde
    test eax, eax
    jns player_at_1cad
    neg eax
player_at_1cad:
    {noimm8s} cmp eax, 0x100
    {disp32} jg player_at_1dbf
    movsx edx, di
    lea eax, [edx + edx]
    mov dword ptr [esp + 0xa4], eax
    shl edx, 5
    mov word ptr [eax + _nPlayerPushSect], bx
    mov eax, dword ptr [edx + _sPlayerInput]
    mov dword ptr [esp + 0x7c], eax
    mov eax, dword ptr [edx + _sPlayerInput + 4]
    lea ecx, [esp + 0x78]
    mov dword ptr [esp + 0x78], eax
    mov edx, eax
    mov eax, dword ptr [esp + 0x7c]
    lea ebx, [esp + 0x7c]
    call GetMyAngle_
    movsx edx, ax
    mov eax, dword ptr [esp + 0xbc]
    call MoveSector_
    mov eax, dword ptr [esp + 0xa4]
    movsx eax, word ptr [eax + _nPlayerPushSound]
    cmp eax, -1
    jle player_at_1d4c
    mov eax, dword ptr [esp + 0xd4]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0xd0]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 0xa0]
    movsx edx, word ptr [esp + 0xfc]
    mov dword ptr [esi + 8], eax
    movsx eax, word ptr [esp + 0x134]
    call mychangespritesect_
    jmp player_at_1d8f
player_at_1d4c:
    mov eax, dword ptr [esp + 0xa4]
    {noimm8s} mov word ptr [eax + _nPlayerPushSound], 1
    movsx edx, word ptr [eax + _nPlayerPushSect]
    mov eax, edx
    shl eax, 3
    add eax, edx
    movsx eax, word ptr [edx + eax*4 + _sector + 35]
    shl eax, 4
    mov ax, word ptr [eax + _sBlockInfo + 12]
    or ah, 0x40
    movsx edx, ax
    xor eax, eax
    mov ax, word ptr [_StaticSound + 46]
    call D3PlayFX_
player_at_1d8f:
    push 0
    mov eax, dword ptr [esp + 0xbc]
    mov ecx, dword ptr [esp + 0x70]
    push eax
    mov ebx, dword ptr [esp + 0x80]
    mov edx, dword ptr [esp + 0x84]
    {noimm8s} push 0x1400
    movsx eax, word ptr [esp + 0x140]
    call movesprite_
    jmp player_at_1e07
player_at_1dbf:
    movsx eax, di
    add eax, eax
    movsx edx, word ptr [eax + _nPlayerPushSound]
    cmp edx, -1
    jle player_at_1e07
    movsx edx, word ptr [eax + _nPlayerPushSect]
    cmp edx, -1
    jle player_at_1dfa
    mov eax, edx
    shl eax, 3
    add eax, edx
    movsx eax, word ptr [edx + eax*4 + _sector + 35]
    shl eax, 4
    movsx eax, word ptr [eax + _sBlockInfo + 12]
    call StopSpriteSound_
player_at_1dfa:
    movsx eax, di
    {noimm8s} mov word ptr [eax*2 + _nPlayerPushSound], 0xffff
player_at_1e07:
    cmp word ptr [_bPlayerPan], 0
    jne player_at_1e5b
    cmp word ptr [_bLockPan], 0
    jne player_at_1e5b
    mov edx, dword ptr [esp + 0xa0]
    mov ebx, dword ptr [esi + 8]
    sub edx, ebx
    mov eax, edx
    sar edx, 0x1f
    shl edx, 5
    {load} sbb eax, edx
    sar eax, 5
    add eax, 0x5c
    test ax, ax
    jge player_at_1e40
    xor eax, eax
    jmp player_at_1e50
player_at_1e40:
    movsx edx, ax
    {noimm8s} cmp edx, 0xb7
    jle player_at_1e50
    {noimm8s} mov eax, 0xb7
player_at_1e50:
    movsx edx, di
    mov word ptr [edx*2 + _nDestVertPan], ax
player_at_1e5b:
    mov ecx, dword ptr [esp + 0xd8]
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esp + 0xb4]
    sub ecx, eax
    mov eax, dword ptr [esi + 4]
    sub edx, eax
    mov dword ptr [esp + 0xb4], edx
    mov edx, ecx
    imul edx, ecx
    mov eax, dword ptr [esp + 0xb4]
    imul eax, eax
    add eax, edx
    movsx ebx, di
    call ksqrt_
    mov dword ptr [ebx*4 + _totalvel], eax
    mov dword ptr [esp + 0xd8], ecx
    mov dx, word ptr [esi + 0x21]
    movsx ecx, word ptr [ebx*2 + _eyelevel]
    mov dword ptr [esp + 0x10c], edx
    mov edx, dword ptr [esi + 8]
    mov ebx, dword ptr [ebx*4 + _nQuake]
    add ecx, edx
    add ecx, ebx
player_at_1ec1:
    movsx edx, word ptr [esp + 0x10c]
    imul eax, edx, 0x25
    cmp ecx, dword ptr [eax + _sector + 12]
    jge player_at_1ef2
    mov eax, edx
    shl eax, 2
    cmp dword ptr [eax + _SectAbove], -1
    jle player_at_1ef2
    mov ax, word ptr [eax + _SectAbove]
    mov dword ptr [esp + 0x10c], eax
    jmp player_at_1ec1
player_at_1ef2:
    cmp word ptr [esp + 0x110], 0
    {disp32} je player_at_2028
    mov eax, dword ptr [esp + 0x10c]
    mov dx, word ptr [esi + 0x21]
    cmp ax, dx
    {disp32} je player_at_2028
    mov eax, dword ptr [esp + 0xdc]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jne player_at_2028
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0xac], eax
    mov eax, dword ptr [esi + 4]
    movsx ebx, word ptr [esp + 0x10c]
    mov dword ptr [esp + 0x9c], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [esp + 0x148], edx
    mov dword ptr [esp + 0xa8], eax
    movsx eax, word ptr [esp + 0x134]
    mov edx, ebx
    mov dword ptr [esp + 0xcc], eax
    call mychangespritesect_
    mov eax, dword ptr [esp + 0xd4]
    xor ecx, ecx
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0xd0]
    push 0
    mov dword ptr [esi + 4], eax
    mov eax, ebx
    push 0
    shl eax, 3
    mov edx, ebx
    add eax, ebx
    {noimm8s} push 0x1400
    mov ebx, dword ptr [esp + 0xc4]
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov edx, dword ptr [esp + 0x94]
    add eax, ebx
    mov ebx, dword ptr [esp + 0x98]
    mov dword ptr [esp + 0x80], eax
    mov dword ptr [esi + 8], eax
    mov eax, dword ptr [esp + 0xd8]
    call movesprite_
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    jne player_at_2008
    movsx edx, word ptr [esp + 0x148]
    mov eax, dword ptr [esp + 0xcc]
    call mychangespritesect_
    mov eax, dword ptr [esp + 0xac]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0x9c]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 0xa8]
    mov dword ptr [esi + 8], eax
    jmp player_at_2028
player_at_2008:
    mov eax, dword ptr [esp + 0x74]
    {noimm8s} sub eax, 0x100
    mov dword ptr [esi + 8], eax
    xor eax, eax
    mov edx, dword ptr [esp + 0xcc]
    mov ax, word ptr [_StaticSound + 84]
    call D3PlayFX_
player_at_2028:
    mov ebx, dword ptr [esp + 0x10c]
    mov ecx, dword ptr [esp + 0xd4]
    movsx eax, word ptr [esp + 0x10c]
    movsx edx, di
    mov ax, word ptr [eax*2 + _SectFlag]
    mov word ptr [edx*2 + _nPlayerViewSect], bx
    xor al, al
    mov ebx, dword ptr [esi]
    and ah, 0x20
    sub ebx, ecx
    mov ecx, dword ptr [esp + 0xd0]
    mov dword ptr [esp + 0x114], eax
    mov dword ptr [edx*4 + _nPlayerDX], ebx
    mov eax, edx
    mov ebx, dword ptr [esi + 4]
    shl eax, 5
    sub ebx, ecx
    mov ax, word ptr [eax + _sPlayerInput + 10]
    mov dword ptr [edx*4 + _nPlayerDY], ebx
    {noimm8s} and eax, 0xffff
    mov dword ptr [esp + 0xc8], eax
    mov eax, edx
    mov bl, byte ptr [esp + 0xc8]
    shl eax, 6
    test bl, 0x40
    je player_at_210b
    cmp word ptr [eax + _PlayerList + 12], 0
    jge player_at_20be
    xor ebx, ebx
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1286
    mov word ptr [eax + _PlayerList + 12], bx
    jmp player_at_20cc
player_at_20be:
    {noimm8s} mov word ptr [eax + _PlayerList + 12], 0xffff
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1290
player_at_20cc:
    movsx ebx, di
    mov eax, ebx
    shl eax, 5
    push ebx
    mov cl, byte ptr [eax + _sPlayerInput + 10]
    push edx
    and cl, 0xbf
    {noimm8s} push OFFSET FLAT:__nullarea + 1293
    mov byte ptr [eax + _sPlayerInput + 10], cl
    lea eax, [esp + 0x14]
    push eax
    call sprintf_
    add esp, 0x10
    lea eax, [esp + 8]
    push eax
    {noimm8s} push 0x96
    call StatusMessage_
    add esp, 8
    jmp player_at_216e
player_at_210b:
    test bl, 0x20
    je player_at_211f
    mov eax, edx
    call FillWeapons_
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 1321
    jmp player_at_2161
player_at_211f:
    test bl, 0x80
    je player_at_214a
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 1354
    {noimm8s} mov ebx, 0xffff
    {noimm8s} push 0x96
    mov word ptr [eax + _PlayerList + 20], bx
    call StatusMessage_
    add esp, 0xc
    call RefreshStatus_
    jmp player_at_216e
player_at_214a:
    test byte ptr [esp + 0xc9], 1
    je player_at_216e
    mov eax, edx
    call FillItems_
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 1377
player_at_2161:
    {noimm8s} push 0x96
    call StatusMessage_
    add esp, 0xc
player_at_216e:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jle player_at_3362
    mov cx, word ptr [eax + _PlayerList + 18]
    test cx, cx
    jle player_at_21b6
    mov ebx, ecx
    dec ebx
    mov word ptr [eax + _PlayerList + 18], bx
    movsx eax, bx
    {noimm8s} cmp eax, 0x96
    jne player_at_21b6
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_21b6
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1408
    call PlayAlert_
player_at_21b6:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 12], 0
    {disp32} jne player_at_2332
    lea edx, [ecx + ecx]
    mov bx, word ptr [edx + _nBreathTimer]
    dec ebx
    mov word ptr [edx + _nBreathTimer], bx
    test bx, bx
    {disp32} jg player_at_2332
    {noimm8s} mov word ptr [edx + _nBreathTimer], 0x5a
    cmp word ptr [esp + 0x114], 0
    {disp32} je player_at_2315
    cmp word ptr [eax + _PlayerList + 18], 0
    jle player_at_2254
    cmp ecx, dword ptr [_nLocalPlayer]
    jne player_at_221d
    {noimm8s} mov eax, 0x84
    xor edx, edx
    call BuildStatusAnim_
player_at_221d:
    xor eax, eax
    mov word ptr [_airpages], ax
    mov ax, word ptr [_StaticSound + 60]
    movsx edx, word ptr [esp + 0x134]
    or ah, 0x10
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    movsx eax, di
    shl eax, 6
    {noimm8s} mov word ptr [eax + _PlayerList + 14], 0x64
    {disp32} jmp player_at_2306
player_at_2254:
    mov bx, word ptr [eax + _PlayerList + 14]
    sub ebx, 0x19
    mov word ptr [eax + _PlayerList + 14], bx
    test bx, bx
    jle player_at_227f
    xor eax, eax
    movsx edx, word ptr [esp + 0x134]
    mov ax, word ptr [_StaticSound + 50]
    {disp32} jmp player_at_2301
player_at_227f:
    mov edx, ebx
    shl edx, 2
    mov bx, word ptr [eax + _PlayerList]
    add ebx, edx
    mov word ptr [eax + _PlayerList], bx
    test bx, bx
    jg player_at_22ab
    xor ebx, ebx
    xor edx, edx
    mov word ptr [eax + _PlayerList], bx
    mov eax, ecx
    call StartDeathSeq_
player_at_22ab:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    jne player_at_22c2
    {noimm8s} mov eax, 0xffffffff
    call SetHealthFrame_
player_at_22c2:
    movsx eax, di
    shl eax, 6
    xor ecx, ecx
    mov word ptr [eax + _PlayerList + 14], cx
    movsx eax, word ptr [eax + _PlayerList]
    {noimm8s} cmp eax, 0x12c
    jge player_at_22f1
    xor eax, eax
    movsx edx, word ptr [esp + 0x134]
    mov ax, word ptr [_StaticSound + 158]
    jmp player_at_2301
player_at_22f1:
    xor eax, eax
    movsx edx, word ptr [esp + 0x134]
    mov ax, word ptr [_StaticSound + 38]
player_at_2301:
    call D3PlayFX_
player_at_2306:
    movsx eax, di
    call DoBubbles_
    call SetAirFrame_
    jmp player_at_2332
player_at_2315:
    cmp ecx, dword ptr [_nLocalPlayer]
    jne player_at_2329
    {noimm8s} mov eax, 0x84
    xor edx, edx
    call BuildStatusAnim_
player_at_2329:
    xor ebx, ebx
    mov word ptr [_airpages], bx
player_at_2332:
    cmp word ptr [esp + 0x114], 0
    je player_at_2368
    movsx ebx, di
    lea eax, [ebx + ebx]
    cmp word ptr [eax + _nPlayerTorch], 0
    {disp32} jle player_at_2464
    xor ecx, ecx
    xor edx, edx
    mov word ptr [eax + _nPlayerTorch], cx
    mov eax, ebx
    call SetTorch_
    {disp32} jmp player_at_2464
player_at_2368:
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 0x19
    jle player_at_23c6
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov ebx, dword ptr [esi + 8]
    cmp ebx, dword ptr [eax + _sector + 16]
    jle player_at_23c6
    cmp dword ptr [edx*4 + _SectDepth], 0
    je player_at_23c6
    lea eax, [edx + edx]
    cmp word ptr [eax + _SectSpeed], 0
    jne player_at_23c6
    cmp word ptr [eax + _SectDamage], 0
    jne player_at_23c6
    xor eax, eax
    movsx edx, word ptr [esp + 0x134]
    mov ax, word ptr [_StaticSound + 84]
    call D3PlayFX_
player_at_23c6:
    mov eax, dword ptr [esp + 0xec]
    xor al, al
    and ah, 0x20
    cwde
    test eax, eax
    je player_at_240b
    movsx eax, di
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 14]
    cmp eax, 0x32
    jge player_at_23fe
    xor eax, eax
    movsx edx, word ptr [esp + 0x134]
    mov ax, word ptr [_StaticSound + 28]
    call D3PlayFX_
player_at_23fe:
    movsx eax, di
    {noimm8s} mov word ptr [eax*2 + _nBreathTimer], 1
player_at_240b:
    movsx edx, di
    lea eax, [edx + edx]
    mov cx, word ptr [eax + _nBreathTimer]
    dec ecx
    mov word ptr [eax + _nBreathTimer], cx
    test cx, cx
    jg player_at_2444
    {noimm8s} mov word ptr [eax + _nBreathTimer], 0x5a
    mov ecx, dword ptr [_nLocalPlayer]
    cmp edx, ecx
    jne player_at_2444
    {noimm8s} mov eax, 0x84
    xor edx, ecx
    call BuildStatusAnim_
player_at_2444:
    movsx edx, di
    shl edx, 6
    movsx eax, word ptr [edx + _PlayerList + 14]
    cmp eax, 0x64
    jge player_at_2464
    {noimm8s} mov word ptr [edx + _PlayerList + 14], 0x64
    call SetAirFrame_
player_at_2464:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jle player_at_24c1
    movsx ebx, di
    add ebx, ebx
    movsx eax, word ptr [ebx + _nPlayerFloorSprite]
    imul eax, eax, 0x2b
    {noimm8s} mov ecx, OFFSET FLAT:_sprite
    add ecx, eax
    mov eax, dword ptr [esi]
    mov dword ptr [ecx], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [ecx + 4], eax
    mov ax, word ptr [ecx + 0x21]
    mov dx, word ptr [esi + 0x21]
    cmp ax, dx
    je player_at_24ac
    movsx eax, word ptr [ebx + _nPlayerFloorSprite]
    movsx edx, dx
    call mychangespritesect_
player_at_24ac:
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov dword ptr [ecx + 8], eax
player_at_24c1:
    movsx eax, di
    shl eax, 6
    xor ebx, ebx
    movsx eax, word ptr [eax + _PlayerList]
    mov word ptr [esp + 0x140], bx
    {noimm8s} cmp eax, 0x320
    jl player_at_24e9
    {noimm8s} mov word ptr [esp + 0x140], 2
player_at_24e9:
    movsx eax, di
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 22]
    {noimm8s} cmp eax, 0x3e8
    jl player_at_2505
    or byte ptr [esp + 0x140], 1
player_at_2505:
    push 2
    {noimm8s} push 0x400
    lea eax, [esp + 0x78]
    push eax
    lea eax, [esp + 0x104]
    push eax
    lea eax, [esp + 0x104]
    push eax
    lea eax, [esp + 0x138]
    movsx ecx, word ptr [esi + 0x21]
    push eax
    movsx eax, word ptr [esi + 0x17]
    mov ebx, dword ptr [esi + 8]
    push eax
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [esi]
    call neartag_
    {noimm8s} push 0x300
    movsx eax, word ptr [esp + 0x144]
    movsx ecx, word ptr [esi + 0x21]
    push eax
    lea eax, [esp + 0x128]
    mov ebx, dword ptr [esi + 8]
    push eax
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [esi]
    call feebtag_
    mov eax, dword ptr [esp + 0x120]
    test ax, ax
    {disp32} jl player_at_2d72
    movsx ebx, ax
    imul eax, ebx, 0x2b
    movsx edx, word ptr [eax + _sprite + 35]
    {noimm8s} cmp edx, 0x384
    {disp32} jl player_at_2d72
    {noimm8s} mov dword ptr [esp + 0xe4], 0x10
    {noimm8s} mov dword ptr [esp + 0xe8], 9
    mov dx, word ptr [eax + _sprite + 35]
    xor ecx, ecx
    {noimm8s} sub edx, 0x384
    mov dword ptr [esp + 0x12c], ecx
    mov dword ptr [esp + 0x100], edx
    sub edx, 6
    {noimm8s} mov ecx, 0xffffffff
    mov dword ptr [esp + 0x104], edx
    cmp dx, 0x36
    {disp32} ja player_at_2640
    xor edx, edx
    mov dx, word ptr [esp + 0x104]
    shl edx, 2
    jmp dword ptr cs:[edx + player_dispatch_1364]
player_at_25ef:
    movsx ebx, word ptr [esp + 0x120]
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 1
    movsx eax, di
    movsx ebx, word ptr [ebx + _sprite + 39]
    jmp player_at_2625
player_at_260b:
    movsx eax, word ptr [esp + 0x120]
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 3
player_at_261b:
    movsx ebx, word ptr [eax + _sprite + 39]
player_at_2622:
    movsx eax, di
player_at_2625:
    call AddAmmo_
    test ax, ax
    {disp32} je player_at_2d72
    mov ax, word ptr [_StaticSound + 138]
    mov dword ptr [esp + 0xe8], eax
player_at_2640:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    {disp32} jle player_at_2cd3
    mov ecx, dword ptr [esp + 0x100]
    cmp cx, 0x19
    jb player_at_266d
    {disp32} jbe player_at_2cd3
    cmp cx, 0x32
    {disp32} je player_at_2cd3
player_at_266d:
    movsx eax, word ptr [esp + 0x120]
    call StartRegenerate_
    {disp32} jmp player_at_2ced
player_at_267f:
    movsx ebx, word ptr [esp + 0x120]
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 2
    movsx eax, di
    movsx ebx, word ptr [ebx + _sprite + 39]
    call AddAmmo_
    test ax, ax
    {disp32} je player_at_2d72
    mov ax, word ptr [_StaticSound + 138]
    mov dword ptr [esp + 0xe8], eax
    movsx eax, di
    call CheckClip_
    jmp player_at_2640
player_at_26be:
    {noimm8s} mov ebx, 1
    movsx ecx, di
    {noimm8s} mov edx, 4
    mov eax, ecx
    call AddAmmo_
    test ax, ax
    {disp32} je player_at_2d72
    mov ax, word ptr [_StaticSound + 138]
    mov dword ptr [esp + 0xe8], eax
    lea eax, [ecx + ecx]
    mov dx, word ptr [eax + _nPlayerWeapons]
    test dl, 0x10
    jne player_at_270a
    or byte ptr [eax + _nPlayerWeapons], 0x10
    {noimm8s} mov edx, 4
    mov eax, ecx
    call SetNewWeaponIfBetter_
player_at_270a:
    movsx eax, word ptr [esp + 0x100]
    cmp eax, 0x37
    {disp32} je player_at_2ac7
    {disp32} jmp player_at_2640
player_at_2720:
    call GrabMap_
    {disp32} jmp player_at_2640
player_at_272a:
    movsx eax, word ptr [esp + 0x120]
    imul eax, eax, 0x2b
    cmp word ptr [eax + _sprite + 39], 0
    {disp32} je player_at_2d72
    {noimm8s} mov ebx, 0x14
    {noimm8s} mov edx, 0x28
    {noimm8s} mov ecx, 1
    mov dword ptr [esp + 0xe8], ebx
    jmp player_at_276c
player_at_275b:
    {noimm8s} mov edx, 0xa0
    {noimm8s} mov ecx, 1
    jmp player_at_276c
player_at_2767:
    {noimm8s} mov edx, 0xffffff38
player_at_276c:
    test dx, dx
    jle player_at_2785
    mov eax, dword ptr [esp + 0x140]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    {disp32} jne player_at_2d72
player_at_2785:
    movsx eax, di
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 12], 0
    je player_at_279a
    test dx, dx
    jle player_at_27e2
player_at_279a:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    add word ptr [eax + _PlayerList], dx
    movsx edx, word ptr [eax + _PlayerList]
    {noimm8s} cmp edx, 0x320
    jle player_at_27c3
    {noimm8s} mov word ptr [eax + _PlayerList], 0x320
    jmp player_at_27e2
player_at_27c3:
    cmp word ptr [eax + _PlayerList], 0
    jge player_at_27e2
    {noimm8s} mov eax, 0xffffffff
    xor edx, edx
    mov dword ptr [esp + 0xe8], eax
    mov eax, ebx
    call StartDeathSeq_
player_at_27e2:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    jne player_at_27f7
    movsx eax, cx
    call SetHealthFrame_
player_at_27f7:
    movsx eax, word ptr [esp + 0x100]
    cmp eax, 0xc
    jne player_at_2835
    movsx ebx, word ptr [esp + 0x120]
    imul eax, ebx, 0x2b
    xor edx, edx
    mov cx, word ptr [eax + _sprite + 21]
    mov word ptr [eax + _sprite + 39], dx
    inc ecx
    xor edx, edx
    mov word ptr [eax + _sprite + 21], cx
    mov eax, ebx
    call changespritestat_
    {disp32} jmp player_at_2ced
player_at_2835:
    cmp eax, 0xe
    jne player_at_2862
    mov eax, dword ptr [esp + 0xe4]
    {noimm8s} mov ecx, 0x16
    mov dword ptr [esp + 0x12c], eax
    xor eax, eax
    mov dword ptr [esp + 0xe8], ecx
    mov dword ptr [esp + 0xe4], eax
    {disp32} jmp player_at_2640
player_at_2862:
    {noimm8s} mov dword ptr [esp + 0xe8], 0x15
    {disp32} jmp player_at_2640
player_at_2872:
    movsx eax, di
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList + 14]
    add edx, 0xa
    mov word ptr [eax + _PlayerList + 14], dx
    movsx edx, dx
    cmp edx, 0x64
    jle player_at_289a
    {noimm8s} mov word ptr [eax + _PlayerList + 14], 0x64
player_at_289a:
    call SetAirFrame_
    movsx eax, di
    movsx eax, word ptr [eax*2 + _nBreathTimer]
    cmp eax, 0x59
    jge player_at_28c4
    xor eax, eax
    movsx edx, word ptr [esp + 0x134]
    mov ax, word ptr [_StaticSound + 26]
    call D3PlayFX_
player_at_28c4:
    movsx eax, di
    {noimm8s} mov word ptr [eax*2 + _nBreathTimer], 0x5a
    {disp32} jmp player_at_2d72
player_at_28d6:
    xor eax, eax
    jmp player_at_28fb
player_at_28da:
    {noimm8s} mov eax, 1
    jmp player_at_28fb
player_at_28e1:
    {noimm8s} mov eax, 3
    jmp player_at_28fb
player_at_28e8:
    {noimm8s} mov eax, 4
    jmp player_at_28fb
player_at_28ef:
    {noimm8s} mov eax, 2
    jmp player_at_28fb
player_at_28f6:
    {noimm8s} mov eax, 5
player_at_28fb:
    movsx edx, ax
    movsx eax, di
    call GrabItem_
    test ax, ax
    {disp32} je player_at_2d72
    {disp32} jmp player_at_2640
player_at_2914:
    movsx ebx, di
    lea eax, [ebx + ebx]
    movsx edx, word ptr [eax + _nPlayerLives]
    mov dword ptr [esp + 0xe8], ecx
    cmp edx, 5
    {disp32} jge player_at_2d72
    mov dx, word ptr [eax + _nPlayerLives]
    inc edx
    mov ecx, dword ptr [_nLocalPlayer]
    mov word ptr [eax + _nPlayerLives], dx
    mov eax, edx
    cmp ebx, ecx
    jne player_at_295c
    dec eax
    add eax, eax
    {noimm8s} add eax, 0x92
    xor edx, edx
    cwde
    call BuildStatusAnim_
player_at_295c:
    {noimm8s} mov ebx, 0x20
    mov dword ptr [esp + 0xe4], ebx
    mov dword ptr [esp + 0x12c], ebx
    {disp32} jmp player_at_2640
player_at_2974:
    xor ecx, ecx
    xor ebx, ebx
player_at_2978:
    mov word ptr [esp + 0x130], cx
    jmp player_at_29d6
player_at_2982:
    {noimm8s} mov word ptr [esp + 0x130], 1
    {noimm8s} mov ebx, 6
    jmp player_at_29d6
player_at_2993:
    {noimm8s} mov edx, 2
    {noimm8s} mov ebx, 0x18
    mov word ptr [esp + 0x130], dx
    jmp player_at_29d6
player_at_29a7:
    {noimm8s} mov eax, 3
    {noimm8s} mov ebx, 0x64
    mov word ptr [esp + 0x130], ax
    jmp player_at_29d6
player_at_29bb:
    {noimm8s} mov ecx, 5
    {noimm8s} mov ebx, 0x14
    jmp player_at_2978
player_at_29c7:
    {noimm8s} mov word ptr [esp + 0x130], 6
    {noimm8s} mov ebx, 2
player_at_29d6:
    mov cl, byte ptr [esp + 0x130]
    {noimm8s} mov eax, 1
    shl eax, cl
    movsx ecx, di
    mov dword ptr [esp + 0x158], eax
    lea eax, [ecx + ecx]
    mov dword ptr [esp + 0xc0], eax
    mov edx, dword ptr [esp + 0xc0]
    xor eax, eax
    mov ax, word ptr [edx + _nPlayerWeapons]
    mov dword ptr [esp + 0x84], eax
    movsx eax, word ptr [esp + 0x158]
    test dword ptr [esp + 0x84], eax
    jne player_at_2a79
    movsx eax, word ptr [esp + 0x130]
    mov dword ptr [esp + 0x84], eax
    mov edx, eax
    mov eax, ecx
    call SetNewWeaponIfBetter_
    mov edx, dword ptr [esp + 0xc0]
    mov eax, dword ptr [esp + 0x158]
    or word ptr [edx + _nPlayerWeapons], ax
    mov eax, dword ptr [esp + 0x84]
    shl eax, 6
    movsx eax, word ptr [eax + _WeaponInfo + 26]
    movsx ebx, bx
    mov edx, eax
    mov eax, ecx
    call AddAmmo_
    mov ax, word ptr [_StaticSound + 144]
    mov dword ptr [esp + 0xe8], eax
    jmp player_at_2aa1
player_at_2a79:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jle player_at_2aa1
    movsx edx, word ptr [esp + 0x130]
    movsx ebx, bx
    shl edx, 6
    mov eax, ecx
    movsx edx, word ptr [edx + _WeaponInfo + 26]
    call AddAmmo_
player_at_2aa1:
    movsx eax, word ptr [esp + 0x130]
    cmp eax, 2
    jne player_at_2ab6
    movsx eax, di
    call CheckClip_
player_at_2ab6:
    movsx eax, word ptr [esp + 0x100]
    cmp eax, 0x32
    {disp32} jle player_at_2640
player_at_2ac7:
    movsx eax, word ptr [esp + 0x120]
    imul edx, eax, 0x2b
    {noimm8s} mov word ptr [edx + _sprite + 12], 0x8000
    call DestroyItemAnim_
    {disp32} jmp player_at_2ced
player_at_2ae5:
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 5
    {disp32} jmp player_at_2622
player_at_2af4:
    {noimm8s} mov edx, 6
    {disp32} jmp player_at_261b
player_at_2afe:
    xor eax, eax
    jmp player_at_2b15
player_at_2b02:
    {noimm8s} mov eax, 1
    jmp player_at_2b15
player_at_2b09:
    {noimm8s} mov eax, 2
    jmp player_at_2b15
player_at_2b10:
    {noimm8s} mov eax, 3
player_at_2b15:
    {noimm8s} mov dword ptr [esp + 0xe8], 0xffffffff
    test ax, ax
    je player_at_2b32
    {noimm8s} mov edx, 0x1000
    mov cl, al
    shl edx, cl
    mov ecx, edx
    jmp player_at_2b37
player_at_2b32:
    {noimm8s} mov ecx, 0x1000
player_at_2b37:
    movsx edx, di
    mov dword ptr [esp + 0x80], edx
    shl edx, 6
    mov dx, word ptr [edx + _PlayerList + 20]
    {noimm8s} and edx, 0xffff
    mov dword ptr [esp + 0x84], edx
    xor edx, edx
    mov ebx, dword ptr [esp + 0x84]
    mov dx, cx
    test edx, ebx
    {disp32} jne player_at_2d72
    mov edx, dword ptr [esp + 0x80]
    mov ebx, dword ptr [_nLocalPlayer]
    cmp edx, ebx
    jne player_at_2b8c
    add eax, eax
    {noimm8s} add eax, 0x24
    xor edx, ebx
    cwde
    call BuildStatusAnim_
player_at_2b8c:
    movsx eax, di
    shl eax, 6
    or word ptr [eax + _PlayerList + 20], cx
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    {disp32} jg player_at_2ced
    {disp32} jmp player_at_2640
player_at_2bae:
    movsx eax, di
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 22]
    {noimm8s} cmp eax, 0x3e8
    {disp32} jge player_at_2d72
player_at_2bc6:
    movsx eax, di
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 22]
    {noimm8s} cmp edx, 0x3e8
    {disp32} jge player_at_2d72
    mov dx, word ptr [_StaticSound + 134]
    mov dword ptr [esp + 0xe8], edx
    mov dx, word ptr [eax + _PlayerList + 22]
    add edx, 0x64
    mov word ptr [eax + _PlayerList + 22], dx
    movsx edx, dx
    {noimm8s} cmp edx, 0x3e8
    jl player_at_2c12
    {noimm8s} mov word ptr [eax + _PlayerList + 22], 0x3e8
player_at_2c12:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    {disp32} jne player_at_2640
    call SetMagicFrame_
    {disp32} jmp player_at_2640
player_at_2c2d:
    mov ecx, dword ptr [_nLocalPlayer]
    movsx edx, di
    cmp edx, ecx
    jne player_at_2c7a
    mov ax, word ptr [eax + _sprite + 31]
    movsx edx, ax
    mov cx, word ptr [edx*8 + _AnimList]
    mov ah, byte ptr [edx + _AnimFlags]
    inc ecx
    and ah, 0xef
    mov word ptr [edx*8 + _AnimList], cx
    mov byte ptr [edx + _AnimFlags], ah
    xor ecx, ecx
    mov eax, ebx
    mov word ptr [edx*8 + _AnimList + 2], cx
    {noimm8s} mov edx, 0x383
    call changespritestat_
player_at_2c7a:
    movsx eax, word ptr [esi + 0x17]
    mov ecx, dword ptr [esi + 8]
    push eax
    movsx eax, word ptr [esi + 0x21]
    mov ebx, dword ptr [esi + 4]
    push eax
    movsx eax, di
    mov edx, dword ptr [esi]
    call SetSavePoint_
    {disp32} jmp player_at_2d72
player_at_2c99:
    cmp word ptr [_bInDemo], 0
    je player_at_2caf
    {noimm8s} mov eax, 0x20
    call KB_Addch_
    jmp player_at_2cb4
player_at_2caf:
    call FinishLevel_
player_at_2cb4:
    movsx eax, word ptr [esp + 0x120]
    call DestroyItemAnim_
    movsx eax, word ptr [esp + 0x120]
    call mydeletesprite_
    {disp32} jmp player_at_2d72
player_at_2cd3:
    movsx eax, word ptr [esp + 0x120]
    call DestroyItemAnim_
    movsx eax, word ptr [esp + 0x120]
    call mydeletesprite_
player_at_2ced:
    mov ebx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, ebx
    {disp32} jne player_at_2d72
    movsx edx, word ptr [esp + 0x100]
    movsx edx, word ptr [edx*2 + _nItemText]
    cmp edx, -1
    jle player_at_2d3d
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jne player_at_2d3d
    movsx eax, word ptr [_nItemTextIndex]
    add eax, edx
    mov ecx, dword ptr [eax*4 + _gString]
    push ecx
    {noimm8s} push 0x190
    call StatusMessage_
    add esp, 8
player_at_2d3d:
    movsx edx, word ptr [esp + 0xe4]
    movsx eax, word ptr [esp + 0x12c]
    xor ebx, ebx
    call TintPalette_
    movsx eax, word ptr [esp + 0xe8]
    cmp eax, -1
    jle player_at_2d72
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [esp + 0xe8]
    call PlayLocalSound_
player_at_2d72:
    cmp word ptr [esp + 0x150], 0
    je player_at_2dab
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov cx, word ptr [eax + _sector + 31]
    test cx, cx
    jle player_at_2dab
    mov eax, ecx
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x50000
    cwde
    call SignalRun_
player_at_2dab:
    mov eax, dword ptr [esp + 0x14c]
    cmp ax, word ptr [esi + 0x21]
    je player_at_2e13
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov bx, word ptr [eax + _sector + 31]
    test bx, bx
    jle player_at_2de5
    mov eax, ebx
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x70000
    cwde
    call SignalRun_
player_at_2de5:
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov cx, word ptr [eax + _sector + 31]
    test cx, cx
    jle player_at_2e13
    mov eax, ecx
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x60000
    cwde
    call SignalRun_
player_at_2e13:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 8], 0
    {disp32} jne player_at_313f
    test byte ptr [esp + 0xc8], 4
    {disp32} je player_at_2ea7
    mov eax, edx
    call ClearSpaceBar_
    mov ebx, dword ptr [esp + 0xf4]
    test bx, bx
    jl player_at_2e6b
    movsx eax, bx
    shl eax, 5
    mov cx, word ptr [eax + _wall + 26]
    test cx, cx
    jle player_at_2e6b
    mov eax, ecx
    dec eax
    {noimm8s} or edx, 0x40000
    cwde
    call SignalRun_
player_at_2e6b:
    mov eax, dword ptr [esp + 0x124]
    test ax, ax
    jl player_at_2ea7
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    cmp word ptr [eax + _sector + 31], 0
    jle player_at_2ea7
    mov ax, word ptr [eax + _sector + 31]
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x40000
    cwde
    call SignalRun_
player_at_2ea7:
    mov eax, dword ptr [esp + 0xc8]
    xor ah, ah
    and al, 8
    mov dword ptr [esp + 0x138], eax
    test ax, ax
    je player_at_2ec8
    movsx eax, di
    call FireWeapon_
    jmp player_at_2ed0
player_at_2ec8:
    movsx eax, di
    call StopFiringWeapon_
player_at_2ed0:
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} add eax, OFFSET FLAT:_sector
    mov edx, dword ptr [eax + 0x10]
    mov ebx, dword ptr [eax + 0xc]
    movsx eax, word ptr [_nStandHeight]
    sub edx, ebx
    cmp eax, edx
    jle player_at_2f03
    {noimm8s} mov dword ptr [esp + 0x128], 1
player_at_2f03:
    mov cl, byte ptr [esp + 0xc8]
    test cl, 1
    je player_at_2f6d
    cmp word ptr [esp + 0x110], 0
    je player_at_2f31
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov word ptr [esi + 0x1d], 0xf800
    mov dword ptr [esp + 0x15c], ebx
    {disp32} jmp player_at_30e9
player_at_2f31:
    cmp word ptr [esp + 0x150], 0
    {disp32} je player_at_30e9
    movsx eax, word ptr [esp + 0xf0]
    cmp eax, 6
    jl player_at_2f56
    cmp eax, 8
    {disp32} jle player_at_30e9
player_at_2f56:
    {noimm8s} mov edx, 3
    {noimm8s} mov word ptr [esi + 0x1d], 0xf200
    mov dword ptr [esp + 0x15c], edx
    {disp32} jmp player_at_30e9
player_at_2f6d:
    test cl, 0x10
    {disp32} je player_at_2feb
    cmp word ptr [esp + 0x110], 0
    jne player_at_2fd4
    movsx eax, di
    add eax, eax
    movsx edx, word ptr [eax + _eyelevel]
    {noimm8s} cmp edx, 0xffffdf80
    jge player_at_2fa7
    {noimm8s} mov ebx, 0xffffdf80
    sub ebx, edx
    sar ebx, 1
    add edx, ebx
    mov word ptr [eax + _eyelevel], dx
player_at_2fa7:
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 1
    jge player_at_2fc4
    {noimm8s} mov dword ptr [esp + 0x15c], 6
    {disp32} jmp player_at_30e9
player_at_2fc4:
    {noimm8s} mov dword ptr [esp + 0x15c], 7
    {disp32} jmp player_at_30e9
player_at_2fd4:
    {noimm8s} mov eax, 0xa
    {noimm8s} mov word ptr [esi + 0x1d], 0x800
    mov dword ptr [esp + 0x15c], eax
    {disp32} jmp player_at_30e9
player_at_2feb:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jle player_at_30a9
    movsx ebx, word ptr [esp + 0xf0]
    movsx ebx, word ptr [ebx*2 + _nActionEyeLevel]
    mov dword ptr [esp + 0x84], ebx
    mov ecx, dword ptr [esp + 0x84]
    movsx ebx, word ptr [edx*2 + _eyelevel]
    sub ecx, ebx
    mov eax, edx
    sar ecx, 1
    shl eax, 2
    add ebx, ecx
    mov ecx, dword ptr [esp + 0x110]
    mov word ptr [edx*2 + _eyelevel], bx
    test cx, cx
    je player_at_3069
    cmp dword ptr [eax + _totalvel], 1
    jle player_at_305c
    {noimm8s} mov dword ptr [esp + 0x15c], 0xa
    jmp player_at_30a9
player_at_305c:
    {noimm8s} mov dword ptr [esp + 0x15c], 9
    jmp player_at_30a9
player_at_3069:
    cmp word ptr [esp + 0x128], 0
    {disp32} jne player_at_2fa7
    mov edx, dword ptr [eax + _totalvel]
    cmp edx, 1
    jle player_at_30a2
    cmp edx, 0x1e
    jle player_at_3095
    {noimm8s} mov dword ptr [esp + 0x15c], 1
    jmp player_at_30a9
player_at_3095:
    {noimm8s} mov dword ptr [esp + 0x15c], 2
    jmp player_at_30a9
player_at_30a2:
    mov dword ptr [esp + 0x15c], ecx
player_at_30a9:
    cmp word ptr [esp + 0x138], 0
    je player_at_30e9
    cmp word ptr [esp + 0x110], 0
    je player_at_30cc
    {noimm8s} mov dword ptr [esp + 0x15c], 0xb
    jmp player_at_30e9
player_at_30cc:
    movsx eax, word ptr [esp + 0x15c]
    cmp eax, 2
    je player_at_30e9
    cmp eax, 1
    je player_at_30e9
    {noimm8s} mov dword ptr [esp + 0x15c], 5
player_at_30e9:
    mov eax, dword ptr [esp + 0xc8]
    sar eax, 0xd
    and eax, 0xf
    mov dword ptr [esp + 0xe0], eax
    {disp32} je player_at_3182
    mov ecx, dword ptr [esp + 0xe0]
    {noimm8s} mov edx, 1
    dec ecx
    movsx eax, di
    mov dword ptr [esp + 0xe0], ecx
    xor ebx, ebx
    mov cl, byte ptr [esp + 0xe0]
    mov bx, word ptr [eax*2 + _nPlayerWeapons]
    shl edx, cl
    test ebx, edx
    je player_at_3182
    mov edx, dword ptr [esp + 0xe0]
    call SetNewWeapon_
    jmp player_at_3182
player_at_313f:
    test byte ptr [esp + 0xc8], 8
    je player_at_3150
    mov eax, edx
    call FireWeapon_
player_at_3150:
    movsx eax, word ptr [esp + 0xf0]
    cmp eax, 0xf
    je player_at_3182
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 1
    jle player_at_3177
    {noimm8s} mov dword ptr [esp + 0x15c], 0xe
    jmp player_at_3182
player_at_3177:
    {noimm8s} mov dword ptr [esp + 0x15c], 0xd
player_at_3182:
    mov eax, dword ptr [esp + 0x15c]
    mov ecx, dword ptr [esp + 0xf0]
    cmp ax, cx
    je player_at_31c1
    movsx eax, cx
    cmp eax, 4
    je player_at_31c1
    movsx eax, di
    mov edx, dword ptr [esp + 0x15c]
    shl eax, 6
    mov dword ptr [esp + 0xf0], edx
    mov word ptr [eax + _PlayerList + 4], dx
    xor edx, edx
    mov word ptr [eax + _PlayerList + 2], dx
player_at_31c1:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    {disp32} jne player_at_347a
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 0xc
    test dl, 1
    je player_at_322d
    xor ecx, ecx
    mov word ptr [_bLockPan], cx
player_at_31e9:
    movsx eax, di
    add eax, eax
    xor edx, edx
    mov dx, word ptr [eax + _nVertPan]
    {noimm8s} cmp edx, 0xb4
    jge player_at_3209
    add edx, 4
player_at_3202:
    mov word ptr [eax + _nVertPan], dx
player_at_3209:
    movsx eax, di
    {noimm8s} mov ebx, 1
    mov dx, word ptr [eax*2 + _nVertPan]
    mov word ptr [_bPlayerPan], bx
    mov word ptr [eax*2 + _nDestVertPan], dx
    {disp32} jmp player_at_32c1
player_at_322d:
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 0xd
    test dl, 1
    je player_at_325b
    xor eax, eax
    mov word ptr [_bLockPan], ax
player_at_3243:
    movsx eax, di
    add eax, eax
    xor edx, edx
    mov dx, word ptr [eax + _nVertPan]
    cmp edx, 4
    jle player_at_3209
    sub edx, 4
    jmp player_at_3202
player_at_325b:
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 0xe
    test dl, 1
    je player_at_3290
    xor edx, edx
    {noimm8s} mov ebx, 0x5c
    mov word ptr [_bLockPan], dx
    mov word ptr [_bPlayerPan], dx
    mov word ptr [eax*2 + _nVertPan], bx
    mov word ptr [eax*2 + _nDestVertPan], bx
    jmp player_at_32c1
player_at_3290:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0xf
    test al, 1
    je player_at_32aa
    {noimm8s} mov word ptr [_bLockPan], 1
    {disp32} jmp player_at_31e9
player_at_32aa:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x10
    test al, 1
    je player_at_32c1
    {noimm8s} mov word ptr [_bLockPan], 1
    jmp player_at_3243
player_at_32c1:
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 0x14
    jle player_at_32d7
    xor ecx, ecx
    mov word ptr [_bPlayerPan], cx
player_at_32d7:
    movsx eax, di
    mov cx, word ptr [eax*2 + _nDestVertPan]
    mov dx, word ptr [eax*2 + _nVertPan]
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x19
    sub ecx, edx
    test al, 1
    je player_at_32fa
    xor ecx, ecx
player_at_32fa:
    test cx, cx
    {disp32} je player_at_347a
    movsx edx, cx
    mov eax, edx
    sar edx, 0x1f
    shl edx, 2
    {load} sbb eax, edx
    sar eax, 2
    test eax, eax
    jne player_at_332a
    test cx, cx
    jge player_at_3323
    {noimm8s} mov ecx, 0xffffffff
    jmp player_at_3352
player_at_3323:
    {noimm8s} mov ecx, 1
    jmp player_at_3352
player_at_332a:
    mov eax, ecx
    cwd
    shl dx, 2
    {load} sbb ax, dx
    sar ax, 2
    mov ecx, eax
    cwde
    cmp eax, 4
    jle player_at_3348
    {noimm8s} mov ecx, 4
    jmp player_at_3352
player_at_3348:
    cmp eax, -4
    jge player_at_3352
    {noimm8s} mov ecx, 0xfffffffc
player_at_3352:
    movsx eax, di
    add word ptr [eax*2 + _nVertPan], cx
    {disp32} jmp player_at_347a
player_at_3362:
    test byte ptr [esp + 0xc8], 4
    {disp32} je player_at_347a
    mov eax, edx
    call ClearSpaceBar_
    movsx eax, word ptr [esp + 0xf0]
    cmp eax, 0x10
    {disp32} jl player_at_347a
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_339f
    call StopAllSounds_
    call StopLocalSound_
    call GrabPalette_
player_at_339f:
    movsx edx, di
    mov eax, edx
    shl edx, 6
    mov bx, word ptr [eax*2 + _nPlayerOldWeapon]
    mov word ptr [edx + _PlayerList + 50], bx
    cmp word ptr [eax*2 + _nPlayerLives], 0
    {disp32} je player_at_344b
    cmp dword ptr [_nNetTime], 0
    {disp32} je player_at_344b
    movsx eax, word ptr [esp + 0xf0]
    cmp eax, 0x14
    je player_at_340f
    {noimm8s} mov edx, 0x78
    {noimm8s} mov eax, 0x19
    xor ebx, ebx
    call GetSeqPicnum_
    movsx edx, word ptr [esi + 0x21]
    mov word ptr [esi + 0x15], ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov word ptr [esi + 0xc], 0
    mov dword ptr [esi + 8], eax
player_at_340f:
    movsx edx, di
    mov eax, edx
    call RestartPlayer_
    mov eax, edx
    shl eax, 6
    movsx esi, word ptr [eax + _PlayerList + 6]
    imul esi, esi, 0x2b
    mov ax, word ptr [edx*2 + _nDoppleSprite]
    movsx ebp, ax
    imul ebp, ebp, 0x2b
    mov dword ptr [esp + 0x144], eax
    {noimm8s} add esi, OFFSET FLAT:_sprite
    {noimm8s} add ebp, OFFSET FLAT:_sprite
    jmp player_at_347a
player_at_344b:
    call CDplaying_
    test eax, eax
    je player_at_3459
    call fadecdaudio_
player_at_3459:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jne player_at_346c
    call DoFailedFinalScene_
    jmp player_at_3471
player_at_346c:
    call DoGameOverScene_
player_at_3471:
    {noimm8s} mov word ptr [_levelnew], 0x64
player_at_347a:
    mov ecx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, ecx
    jne player_at_349b
    mov ax, word ptr [ecx*2 + _nPlayerViewSect]
    mov word ptr [_nLocalEyeSect], ax
    cwde
    call CheckAmbience_
player_at_349b:
    movsx ecx, di
    shl ecx, 6
    movsx edx, word ptr [esp + 0xf0]
    movsx eax, word ptr [ecx + _PlayerList + 16]
    mov bx, word ptr [edx*4 + _ActionSeq]
    mov ax, word ptr [eax*2 + _SeqOffsets]
    add eax, ebx
    movsx edx, ax
    lea eax, [edx + edx]
    mov dword ptr [esp + 0xc4], eax
    movsx eax, word ptr [esp + 0x134]
    movsx ebx, word ptr [ecx + _PlayerList + 2]
    call MoveSequence_
    mov ax, word ptr [ecx + _PlayerList + 2]
    mov edx, dword ptr [esp + 0xc4]
    inc eax
    mov bx, word ptr [edx + _SeqSize]
    mov word ptr [ecx + _PlayerList + 2], ax
    cmp ax, bx
    {disp32} jl player_at_362d
    xor eax, eax
    mov word ptr [ecx + _PlayerList + 2], ax
    mov ax, word ptr [ecx + _PlayerList + 4]
    {noimm8s} cmp ax, 0x11
    jb player_at_3532
    jbe player_at_356c
    {noimm8s} cmp ax, 0x13
    {disp32} jb player_at_362d
    jbe player_at_357a
    {disp32} jmp player_at_362d
player_at_3532:
    {noimm8s} cmp ax, 4
    jb player_at_3545
    jbe player_at_355e
    {noimm8s} cmp ax, 0x10
    je player_at_3593
    {disp32} jmp player_at_362d
player_at_3545:
    {noimm8s} cmp ax, 3
    {disp32} jne player_at_362d
    mov eax, ebx
    dec eax
    mov word ptr [ecx + _PlayerList + 2], ax
    {disp32} jmp player_at_362d
player_at_355e:
    xor eax, eax
    mov word ptr [ecx + _PlayerList + 4], ax
    {disp32} jmp player_at_362d
player_at_356c:
    {noimm8s} mov word ptr [ecx + _PlayerList + 4], 0x12
    {disp32} jmp player_at_362d
player_at_357a:
    mov al, byte ptr [esi + 0xd]
    or al, 0x80
    {noimm8s} mov edx, 0x14
    mov byte ptr [esi + 0xd], al
    mov word ptr [ecx + _PlayerList + 4], dx
    {disp32} jmp player_at_362d
player_at_3593:
    mov eax, ebx
    dec eax
    mov word ptr [ecx + _PlayerList + 2], ax
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov edx, dword ptr [esi + 8]
    cmp edx, dword ptr [eax + _sector + 16]
    jge player_at_35c1
    lea ecx, [edx + 0x100]
    mov dword ptr [esi + 8], ecx
player_at_35c1:
    {noimm8s} mov eax, 5
    call RandomSize_
    test eax, eax
    jne player_at_362d
    lea eax, [esp + 0x154]
    lea ecx, [esp + 0x90]
    lea ebx, [esp + 0x94]
    lea edx, [esp + 0x98]
    push eax
    movsx eax, di
    call WheresMyMouth_
    {noimm8s} push 0x80
    push 0x4b
    movsx eax, word ptr [esp + 0x15c]
    push eax
    mov eax, dword ptr [esi + 8]
    {noimm8s} add eax, 0xf00
    mov ecx, dword ptr [esp + 0xa4]
    push eax
    mov eax, dword ptr [esp + 0xa4]
    {noimm8s} mov edx, 0x47
    push eax
    xor ebx, ebx
    {noimm8s} mov eax, 0xffffffff
    call BuildAnim_
player_at_362d:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    jne player_at_3665
    mov eax, dword ptr [esi]
    mov dword ptr [_initx], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [_inity], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [_initz], eax
    mov ax, word ptr [esi + 0x21]
    mov word ptr [_initsect], ax
    mov ax, word ptr [esi + 0x17]
    mov word ptr [_inita], ax
player_at_3665:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jne player_at_375a
    lea eax, [ecx + ecx]
    xor ebx, ebx
    movsx edx, word ptr [eax + _eyelevel]
    mov dword ptr [ecx*4 + _nYDamage], ebx
    mov dword ptr [ecx*4 + _nXDamage], ebx
    {noimm8s} cmp edx, 0xfffff500
    {disp32} jge player_at_3745
    xor edx, edx
    mov dx, word ptr [eax + _nVertPan]
    cmp edx, 0x5c
    jge player_at_36da
    mov dx, word ptr [eax + _dVertPan]
    mov cx, word ptr [eax + _eyelevel]
    shl edx, 8
    {noimm8s} mov ebx, 0x5b
    sub ecx, edx
    mov word ptr [eax + _nVertPan], bx
    mov word ptr [eax + _eyelevel], cx
    {disp32} jmp player_at_375a
player_at_36da:
    mov dx, word ptr [eax + _dVertPan]
    mov bx, word ptr [eax + _nVertPan]
    add ebx, edx
    xor edx, edx
    mov dx, bx
    mov word ptr [eax + _nVertPan], bx
    {noimm8s} cmp edx, 0xc8
    jl player_at_3709
    {noimm8s} mov word ptr [eax + _nVertPan], 0xc7
    jmp player_at_3738
player_at_3709:
    cmp edx, 0x5c
    jg player_at_3738
    movsx edx, word ptr [esi + 0x21]
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    jne player_at_3738
    movsx edx, word ptr [eax + _nDeathType]
    add edx, 8
    mov eax, ecx
    call SetNewWeapon_
player_at_3738:
    movsx eax, di
    dec word ptr [eax*2 + _dVertPan]
    jmp player_at_375a
player_at_3745:
    {noimm8s} mov ebx, 0xfffff500
    xor ecx, ecx
    mov word ptr [eax + _eyelevel], bx
    mov word ptr [eax + _dVertPan], cx
player_at_375a:
    mov eax, dword ptr [esi]
    {disp8} mov dword ptr [ebp], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [ebp + 4], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [ebp + 8], eax
    movsx eax, word ptr [esi + 0x21]
    cmp dword ptr [eax*4 + _SectAbove], -1
    jle player_at_37a2
    mov ax, word ptr [esi + 0x17]
    mov word ptr [ebp + 0x17], ax
    movsx eax, word ptr [esi + 0x21]
    movsx edx, word ptr [eax*4 + _SectAbove]
    movsx eax, word ptr [esp + 0x144]
    call mychangespritesect_
    {noimm8s} mov word ptr [ebp + 0xc], 0x101
    jmp player_at_37a8
player_at_37a2:
    {noimm8s} mov word ptr [ebp + 0xc], 0x8000
player_at_37a8:
    movsx eax, di
    call MoveWeapons_
    {disp32} jmp player_at_3a43
player_at_37b5:
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jle player_at_3a43
    mov eax, edx
    call CheckRadialDamage_
    mov dword ptr [esp], eax
    test eax, eax
    {disp32} je player_at_3a43
    mov ax, word ptr [_nRadialOwner]
    mov dword ptr [esp + 0x118], eax
    jmp player_at_37f5
player_at_37e4:
    cmp dword ptr [esp], 0
    {disp32} je player_at_3a43
    mov dword ptr [esp + 0x118], ebx
player_at_37f5:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} je player_at_3a43
    cmp word ptr [eax + _PlayerList + 12], 0
    jne player_at_3842
    mov edx, dword ptr [esp]
    mov ebp, dword ptr [_nLocalPlayer]
    sub word ptr [eax + _PlayerList], dx
    cmp ebx, ebp
    jne player_at_3842
    mov eax, dword ptr [esp]
    xor ebx, ebp
    xor edx, edx
    sar eax, 2
    call TintPalette_
    {noimm8s} mov eax, 0xffffffff
    call SetHealthFrame_
player_at_3842:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jg player_at_3918
    movsx ebx, word ptr [esp + 0x118]
    imul eax, ebx, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    cmp eax, 0x64
    jne player_at_3893
    mov eax, ebx
    call GetPlayerFromSprite_
    cmp ax, di
    jne player_at_3888
    movsx eax, di
    dec word ptr [eax*2 + _nPlayerScore]
    jmp player_at_38b1
player_at_3888:
    cwde
    inc word ptr [eax*2 + _nPlayerScore]
    jmp player_at_38b1
player_at_3893:
    cmp word ptr [esp + 0x118], 0
    jge player_at_38b1
    mov eax, edx
    mov dx, word ptr [edx*2 + _nPlayerScore]
    dec edx
    mov word ptr [eax*2 + _nPlayerScore], dx
player_at_38b1:
    {noimm8s} cmp ecx, 0xa0000
    jne player_at_3911
    {noimm8s} mov dword ptr [esp + 0xe0], 0x7a
player_at_38c4:
    movsx edx, word ptr [esp + 0xe0]
    {noimm8s} mov eax, 0x19
    xor ebx, ebx
    call GetSeqPicnum_
    movsx edx, ax
    movsx eax, word ptr [esp + 0x134]
    call BuildCreatureChunk_
    mov edx, dword ptr [esp + 0xe0]
    inc edx
    mov dword ptr [esp + 0xe0], edx
    {noimm8s} cmp edx, 0x83
    jle player_at_38c4
    {noimm8s} mov edx, 1
    movsx eax, di
player_at_3907:
    call StartDeathSeq_
    {disp32} jmp player_at_3a43
player_at_3911:
    movsx eax, di
    xor edx, edx
    jmp player_at_3907
player_at_3918:
    cmp dword ptr [esp], 0x28
    jg player_at_392f
    mov eax, dword ptr [_totalmoves]
    and eax, 0xf
    cmp eax, 2
    {disp32} jge player_at_3a43
player_at_392f:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    mov di, word ptr [eax + _PlayerList + 12]
    test di, di
    {disp32} jne player_at_3a43
    movsx edx, word ptr [esi + 0x21]
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    je player_at_3989
    movsx edx, word ptr [esp + 0xf0]
    cmp edx, 0xc
    {disp32} je player_at_3a43
    {noimm8s} mov edx, 0xc
    mov word ptr [eax + _PlayerList + 2], di
    mov word ptr [eax + _PlayerList + 4], dx
    {disp32} jmp player_at_3a43
player_at_3989:
    movsx edx, word ptr [esp + 0xf0]
    cmp edx, 4
    {disp32} je player_at_3a43
    {noimm8s} mov edx, 4
    mov word ptr [eax + _PlayerList + 2], di
    mov word ptr [eax + _PlayerList + 4], dx
    movsx eax, word ptr [esp + 0x118]
    cmp eax, -1
    {disp32} jle player_at_3a43
    add ecx, ecx
    mov si, word ptr [ecx + _nPlayerSwear]
    dec esi
    mov word ptr [ecx + _nPlayerSwear], si
    test si, si
    jg player_at_3a43
    xor eax, eax
    movsx edx, word ptr [esp + 0x144]
    mov ax, word ptr [_StaticSound + 104]
    call D3PlayFX_
    {noimm8s} mov eax, 3
    call RandomSize_
    {noimm8s} add eax, 4
    mov word ptr [ecx + _nPlayerSwear], ax
    jmp player_at_3a43
player_at_3a01:
    movsx ebx, word ptr [eax + _PlayerList + 16]
    movsx edx, word ptr [esp + 0xf0]
    mov bx, word ptr [ebx*2 + _SeqOffsets]
    mov cx, word ptr [edx*4 + _ActionSeq]
    mov esi, ebx
    movsx ebx, word ptr [eax + _PlayerList + 2]
    add esi, ecx
    movsx eax, word ptr [esp + 0x108]
    movsx ecx, word ptr [edx*4 + _ActionSeq + 2]
    movsx edx, si
    call PlotSequence_
player_at_3a43:
    {noimm8s} add esp, 0x160
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
