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
    mov word ptr [eax + _szPlayerName + 78], dx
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
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1016
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1025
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
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1016
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1050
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
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1016
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1081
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
    {noimm8s} push OFFSET FLAT:__nullarea + 1116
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
    push ebp
    sub esp, 8
    mov esi, eax
    mov dword ptr [esp + 4], edx
    movsx ecx, ax
    mov eax, ecx
    call FreeRa_
    mov eax, ecx
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList + 6]
    mov dword ptr [esp], edx
    xor edx, edx
    mov word ptr [eax + _PlayerList], dx
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    mov ebx, eax
    shl ebx, 3
    add ebx, eax
    shl ebx, 2
    add ebx, eax
    mov di, word ptr [ebx + _sector + 31]
    test di, di
    jle player_at_0f58
    mov eax, edi
    mov edx, ecx
    dec eax
    {noimm8s} or edx, 0x70000
    cwde
    call SignalRun_
player_at_0f58:
    movsx eax, si
    cmp word ptr [eax*2 + _nPlayerGrenade], 0
    jl player_at_0f7b
    {noimm8s} push 0xffffd8f0
    xor ecx, ecx
    xor ebx, ebx
    xor edx, edx
    call ThrowGrenade_
    {disp32} jmp player_at_102c
player_at_0f7b:
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} je player_at_102c
    shl eax, 6
    mov ax, word ptr [eax + _PlayerList + 50]
    test ax, ax
    {disp32} jle player_at_102c
    movsx ebp, ax
    cmp ebp, 6
    {disp32} jg player_at_102c
    movsx ebx, word ptr [esp]
    imul ebx, ebx, 0x2b
    call GrabBodyGunSprite_
    movsx edi, ax
    mov eax, edi
    imul ecx, edi, 0x2b
    movsx edx, word ptr [ebx + _sprite + 33]
    call changespritesect_
    mov eax, dword ptr [ebx + _sprite]
    mov dword ptr [ecx + _sprite], eax
    mov eax, dword ptr [ebx + _sprite + 4]
    mov dword ptr [ecx + _sprite + 4], eax
    movsx eax, word ptr [ebx + _sprite + 33]
    mov ebx, eax
    shl ebx, 3
    add ebx, eax
    mov eax, dword ptr [eax + ebx*4 + _sector + 16]
    {noimm8s} sub eax, 0x200
    mov dword ptr [ecx + _sprite + 8], eax
    mov ax, word ptr [ebp*2 + _nActionEyeLevel + 40]
    {noimm8s} add eax, 0x384
    movsx edx, ax
    mov eax, edi
    call changespritestat_
    mov ax, word ptr [ebp*2 + _nGunLotag + 10]
    mov word ptr [ecx + _sprite + 21], ax
    mov eax, edi
    call BuildItemAnim_
player_at_102c:
    movsx edi, si
    mov eax, edi
    lea ebx, [edi + edi]
    {noimm8s} mov ecx, 0xffffc900
    call StopFiringWeapon_
    mov word ptr [ebx + _eyelevel], cx
    xor ecx, ecx
    mov word ptr [ebx + _nPlayerInvisible], cx
    movsx ecx, word ptr [esp]
    imul ecx, ecx, 0x2b
    {noimm8s} mov eax, 0xf
    {noimm8s} mov edx, 0x5c
    mov word ptr [ebx + _dVertPan], ax
    mov ah, byte ptr [ecx + _sprite + 13]
    mov word ptr [ebx + _nVertPan], dx
    and ah, 0x7f
    {noimm8s} mov edx, 0xfffffffe
    mov byte ptr [ecx + _sprite + 13], ah
    mov eax, edi
    call SetNewWeaponImmediate_
    movsx eax, word ptr [ecx + _sprite + 33]
    cmp word ptr [eax*2 + _SectDamage], 0
    jle player_at_10a5
    {noimm8s} mov word ptr [ebx + _nDeathType], 2
    jmp player_at_10b0
player_at_10a5:
    mov eax, dword ptr [esp + 4]
    mov word ptr [ebx + _nDeathType], ax
player_at_10b0:
    mov edx, dword ptr [esp + 4]
    add dx, dx
    mov dword ptr [esp + 4], edx
    jne player_at_10f0
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    je player_at_10f0
    movsx eax, si
    shl eax, 6
    {noimm8s} mov word ptr [eax + _PlayerList + 4], 0x10
    jmp player_at_1104
player_at_10f0:
    movsx eax, si
    mov edx, dword ptr [esp + 4]
    shl eax, 6
    add edx, 0x11
    mov word ptr [eax + _PlayerList + 4], dx
player_at_1104:
    movsx edx, si
    mov eax, edx
    shl eax, 6
    movsx ebx, word ptr [eax + _PlayerList + 6]
    imul ebx, ebx, 0x2b
    xor edi, edi
    mov word ptr [eax + _PlayerList + 2], di
    {noimm8s} and word ptr [ebx + _sprite + 12], 0xfefe
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jne player_at_1183
    lea eax, [edx + edx]
    mov dx, word ptr [eax + _nPlayerLives]
    test dx, dx
    jle player_at_1156
    mov eax, edx
    dec eax
    imul eax, eax, 3
    {noimm8s} add eax, 7
    xor edx, edx
    cwde
    call BuildStatusAnim_
player_at_1156:
    cmp word ptr [_levelnum], 0
    jle player_at_116b
    movsx eax, si
    dec word ptr [eax*2 + _nPlayerLives]
player_at_116b:
    movsx eax, si
    add eax, eax
    cmp word ptr [eax + _nPlayerLives], 0
    jge player_at_1183
    xor edx, edx
    mov word ptr [eax + _nPlayerLives], dx
player_at_1183:
    movsx eax, si
    xor ebx, ebx
    mov ecx, dword ptr [_nLocalPlayer]
    mov dword ptr [eax*4 + _totalvel], ebx
    cmp eax, ecx
    jne player_at_119e
    call RefreshStatus_
player_at_119e:
    add esp, 8
    pop ebp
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
    jne player_at_11b6
    {noimm8s} mov ebx, 1
player_at_11b6:
    movsx eax, cx
    movsx esi, dx
    shl eax, 6
    mov ax, word ptr [eax + esi*2 + _PlayerList + 32]
    movsx esi, ax
    {noimm8s} cmp esi, 0x12c
    jl player_at_11dd
    test bx, bx
    jle player_at_11dd
    xor eax, eax
    pop edi
    pop esi
    pop ecx
    ret
player_at_11dd:
    add eax, ebx
    movsx ebx, ax
    {noimm8s} cmp ebx, 0x12c
    jle player_at_11ef
    {noimm8s} mov eax, 0x12c
player_at_11ef:
    movsx ebx, cx
    mov esi, ebx
    movsx edi, dx
    shl esi, 6
    mov word ptr [esi + edi*2 + _PlayerList + 32], ax
    cmp ebx, dword ptr [_nLocalPlayer]
    jne player_at_1219
    cmp dx, word ptr [_nCounterBullet]
    jne player_at_1219
    cwde
    call SetCounter_
player_at_1219:
    movsx eax, dx
    cmp eax, 1
    jne player_at_1239
    movsx eax, cx
    add eax, eax
    cmp word ptr [eax + _nPistolClip], 0
    jne player_at_1239
    {noimm8s} mov word ptr [eax + _nPistolClip], 6
player_at_1239:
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
    je player_at_1291
    {noimm8s} mov ecx, 0xd
    {noimm8s} mov esi, 0xa
    mov word ptr [eax + _PlayerList + 4], cx
    mov word ptr [eax + _PlayerList + 16], si
    jmp player_at_12a4
player_at_1291:
    {noimm8s} mov edx, 0x19
    mov word ptr [eax + _PlayerList + 4], si
    mov word ptr [eax + _PlayerList + 16], dx
player_at_12a4:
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
player_at_1302:
    pop edx
    ret
DoKenTest_:
    push edx
    mov ax, word ptr [_PlayerList + 6]
    cwde
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    movsx eax, word ptr [eax*2 + _headspritesect]
player_at_131e:
    cmp eax, -1
    je player_at_1302
    movsx edx, word ptr [eax*2 + _nextspritesect]
    cmp edx, eax
    jne player_at_133c
    {noimm8s} push OFFSET FLAT:__nullarea + 1122
    call bail2dos_
    add esp, 4
player_at_133c:
    mov eax, edx
    jmp player_at_131e
player_dispatch_1340:
    .long player_at_2595
player_dispatch_1344:
    .long player_at_2609
player_dispatch_1348:
    .long player_at_2625
player_dispatch_134c:
    .long player_at_2667
player_dispatch_1350:
    .long player_at_25ca
player_dispatch_1354:
    .long player_at_26c9
player_dispatch_1358:
    .long player_at_26d3
player_dispatch_135c:
    .long player_at_2704
player_dispatch_1360:
    .long player_at_2710
player_dispatch_1364:
    .long player_at_25ca
player_dispatch_1368:
    .long player_at_25ca
player_dispatch_136c:
    .long player_at_281b
player_dispatch_1370:
    .long player_at_287f
player_dispatch_1374:
    .long player_at_2883
player_dispatch_1378:
    .long player_at_288a
player_dispatch_137c:
    .long player_at_2891
player_dispatch_1380:
    .long player_at_2898
player_dispatch_1384:
    .long player_at_289f
player_dispatch_1388:
    .long player_at_25ca
player_dispatch_138c:
    .long player_at_28bd
player_dispatch_1390:
    .long player_at_291d
player_dispatch_1394:
    .long player_at_2667
player_dispatch_1398:
    .long player_at_292b
player_dispatch_139c:
    .long player_at_293c
player_dispatch_13a0:
    .long player_at_2950
player_dispatch_13a4:
    .long player_at_25ca
player_dispatch_13a8:
    .long player_at_2964
player_dispatch_13ac:
    .long player_at_2970
player_dispatch_13b0:
    .long player_at_25ca
player_dispatch_13b4:
    .long player_at_25ca
player_dispatch_13b8:
    .long player_at_25ca
player_dispatch_13bc:
    .long player_at_2a8c
player_dispatch_13c0:
    .long player_at_2a9b
player_dispatch_13c4:
    .long player_at_25ca
player_dispatch_13c8:
    .long player_at_25ca
player_dispatch_13cc:
    .long player_at_25ca
player_dispatch_13d0:
    .long player_at_25ca
player_dispatch_13d4:
    .long player_at_25ca
player_dispatch_13d8:
    .long player_at_25ca
player_dispatch_13dc:
    .long player_at_2aa5
player_dispatch_13e0:
    .long player_at_2aa9
player_dispatch_13e4:
    .long player_at_2ab0
player_dispatch_13e8:
    .long player_at_2ab7
player_dispatch_13ec:
    .long player_at_2b55
player_dispatch_13f0:
    .long player_at_2b6d
player_dispatch_13f4:
    .long player_at_25ca
player_dispatch_13f8:
    .long player_at_292b
player_dispatch_13fc:
    .long player_at_293c
player_dispatch_1400:
    .long player_at_2950
player_dispatch_1404:
    .long player_at_2667
player_dispatch_1408:
    .long player_at_2964
player_dispatch_140c:
    .long player_at_2970
player_dispatch_1410:
    .long player_at_25ca
player_dispatch_1414:
    .long player_at_2bd4
player_dispatch_1418:
    .long player_at_2c37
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
    mov dword ptr [esp + 0x13c], edx
    test di, di
    jl player_at_1449
    movsx eax, di
    cmp eax, 8
    jl player_at_145f
player_at_1449:
    {noimm8s} mov ecx, 0x4ba
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1016
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1151
    xor eax, eax
    call __assert_
player_at_145f:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 10]
    cmp edx, -1
    {disp32} je player_at_39d9
    mov dx, word ptr [eax + _PlayerList + 6]
    mov dword ptr [esp + 0x138], edx
    movsx edx, dx
    mov dword ptr [esp + 0x80], edx
    imul esi, edx, 0x2b
    mov dx, word ptr [ebx*2 + _nDoppleSprite]
    mov dword ptr [esp + 0x100], edx
    movsx edx, dx
    imul edx, edx, 0x2b
    mov ecx, dword ptr [esp + 4]
    {noimm8s} mov ebp, OFFSET FLAT:_sprite
    {noimm8s} and ecx, 0x7f0000
    add ebp, edx
    mov dx, word ptr [eax + _PlayerList + 4]
    {noimm8s} add esi, OFFSET FLAT:_sprite
    mov dword ptr [esp + 0x158], edx
    mov dword ptr [esp + 0x154], edx
    {noimm8s} cmp ecx, 0x80000
    jb player_at_150f
    mov edx, dword ptr [esp + 4]
    mov dword ptr [esp + 0x124], edx
    {disp32} jbe player_at_3788
    {noimm8s} cmp ecx, 0x90000
    {disp32} jb player_at_39d9
    {disp32} jbe player_at_3997
    {noimm8s} cmp ecx, 0xa0000
    {disp32} je player_at_3754
    {disp32} jmp player_at_39d9
player_at_150f:
    {noimm8s} cmp ecx, 0x20000
    {disp32} jne player_at_39d9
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
    jle player_at_1554
    mov eax, ebx
    call UseItem_
    mov byte ptr [ecx + _sPlayerInput + 15], 0xff
player_at_1554:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 2]
    mov dword ptr [esp + 0x88], edx
    movsx edx, word ptr [esp + 0x158]
    movsx edx, word ptr [edx*2 + _nHeightTemplate]
    movsx eax, word ptr [eax + _PlayerList + 16]
    movsx edx, word ptr [edx*4 + _ActionSeq]
    mov ebx, dword ptr [esp + 0x88]
    call GetSeqPicnum_
    mov word ptr [esi + 0x15], ax
    mov word ptr [ebp + 0x15], ax
    lea eax, [ecx + ecx]
    mov dx, word ptr [eax + _nPlayerTorch]
    test dx, dx
    jle player_at_15f1
    mov ebx, edx
    dec bx
    mov word ptr [eax + _nPlayerTorch], bx
    jne player_at_15c4
    mov eax, ecx
    xor edx, edx
    call SetTorch_
    jmp player_at_15f1
player_at_15c4:
    cmp ecx, dword ptr [_nLocalPlayer]
    je player_at_15f1
    {noimm8s} mov word ptr [_nFlashDepth], 5
    push 0
    mov ecx, dword ptr [esi + 8]
    mov ebx, dword ptr [esi + 4]
    mov edx, dword ptr [esi]
    movsx eax, word ptr [esi + 0x21]
    call AddFlash_
    {noimm8s} mov word ptr [_nFlashDepth], 2
player_at_15f1:
    movsx edx, di
    lea eax, [edx + edx]
    mov bx, word ptr [eax + _nPlayerDouble]
    test bx, bx
    jle player_at_1629
    mov ecx, ebx
    dec ecx
    mov word ptr [eax + _nPlayerDouble], cx
    movsx eax, cx
    {noimm8s} cmp eax, 0x96
    jne player_at_1629
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_1629
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1181
    call PlayAlert_
player_at_1629:
    movsx edx, di
    lea eax, [edx + edx]
    mov bx, word ptr [eax + _nPlayerInvisible]
    test bx, bx
    jle player_at_1680
    mov ecx, ebx
    dec cx
    mov word ptr [eax + _nPlayerInvisible], cx
    jne player_at_1664
    and byte ptr [esi + 0xd], 0x7f
    movsx eax, word ptr [eax + _nPlayerFloorSprite]
    cmp eax, -1
    jle player_at_1680
    imul eax, eax, 0x2b
    and byte ptr [eax + _sprite + 13], 0x7f
    jmp player_at_1680
player_at_1664:
    movsx eax, cx
    {noimm8s} cmp eax, 0x96
    jne player_at_1680
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_1680
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1213
    call PlayAlert_
player_at_1680:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    mov cx, word ptr [eax + _PlayerList + 12]
    test cx, cx
    jle player_at_16ba
    mov ebx, ecx
    dec ebx
    mov word ptr [eax + _PlayerList + 12], bx
    movsx eax, bx
    {noimm8s} cmp eax, 0x96
    jne player_at_16ba
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_16ba
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1245
    call PlayAlert_
player_at_16ba:
    movsx eax, di
    shl eax, 2
    mov ecx, dword ptr [eax + _nQuake]
    test ecx, ecx
    je player_at_16f0
    mov edx, ecx
    neg edx
    mov dword ptr [eax + _nQuake], edx
    test edx, edx
    jle player_at_16f0
    lea ebx, [edx - 0x200]
    mov dword ptr [eax + _nQuake], ebx
    test ebx, ebx
    jge player_at_16f0
    xor edx, edx
    mov dword ptr [eax + _nQuake], edx
player_at_16f0:
    movsx eax, di
    shl eax, 5
    mov ax, word ptr [eax + _sPlayerInput + 8]
    mov cx, word ptr [esi + 0x17]
    shl eax, 2
    add eax, ecx
    and ah, 7
    movsx edx, word ptr [esp + 0x138]
    mov word ptr [esi + 0x17], ax
    mov eax, edx
    mov bx, word ptr [esi + 0x1d]
    call Gravity_
    movsx eax, word ptr [esi + 0x1d]
    {noimm8s} cmp eax, 0x1964
    jl player_at_1742
    movsx eax, bx
    {noimm8s} cmp eax, 0x1964
    jge player_at_1742
    xor eax, eax
    mov ax, word ptr [_StaticSound + 34]
    call D3PlayFX_
player_at_1742:
    mov ax, word ptr [esi + 0x21]
    movsx edx, di
    mov dword ptr [esp + 0xec], eax
    movsx eax, word ptr [edx*2 + _nPlayerViewSect]
    mov ax, word ptr [eax*2 + _SectFlag]
    mov dword ptr [esp + 0x15c], eax
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0xcc], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [esp + 0xd0], eax
    mov eax, edx
    shl eax, 5
    mov edx, dword ptr [eax + _sPlayerInput]
    mov eax, dword ptr [eax + _sPlayerInput + 4]
    shl eax, 2
    shl edx, 2
    sar eax, 2
    sar edx, 2
    mov dword ptr [esp + 0xe0], eax
    movsx eax, word ptr [esi + 0x1d]
    mov dword ptr [esp + 0xdc], edx
    mov edx, eax
    shl edx, 2
    sar edx, 2
    mov dword ptr [esp + 0x84], edx
    {noimm8s} cmp eax, 0x2000
    jle player_at_17c5
    {noimm8s} mov word ptr [esi + 0x1d], 0x2000
player_at_17c5:
    movsx eax, di
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 8], 0
    je player_at_1803
    mov eax, dword ptr [esp + 0xdc]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [esp + 0xdc], eax
    mov eax, dword ptr [esp + 0xe0]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [esp + 0xe0], eax
player_at_1803:
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0xbc], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [esp + 0x9c], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [esp + 0x74], eax
    mov ax, word ptr [esi + 0x21]
    mov dword ptr [esp + 0x120], eax
    mov eax, dword ptr [esp + 0x15c]
    xor al, al
    and ah, 0x20
    cwde
    test eax, eax
    {noimm8s} mov dword ptr [esp + 0xc0], 0xffffec00
    mov ax, word ptr [esi + 0x1d]
    mov bx, word ptr [_bSlipMode]
    mov dword ptr [esp + 0x140], eax
    test bx, bx
    je player_at_18b2
    mov eax, dword ptr [esp + 0xdc]
    mov ecx, dword ptr [esi]
    mov edx, dword ptr [esi + 4]
    xor ebx, ebx
    sar eax, 0xe
    mov dword ptr [esp + 0xe4], ebx
    add ecx, eax
    mov eax, dword ptr [esp + 0xe0]
    mov dword ptr [esi], ecx
    sar eax, 0xe
    mov ecx, dword ptr [esi + 8]
    add edx, eax
    movsx eax, word ptr [esp + 0x138]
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
    {disp32} jmp player_at_1943
player_at_18b2:
    push 0
    mov eax, dword ptr [esp + 0xc4]
    push eax
    mov ecx, dword ptr [esp + 0x8c]
    mov ebx, dword ptr [esp + 0xe8]
    {noimm8s} push 0x1400
    movsx eax, word ptr [esp + 0x144]
    mov edx, dword ptr [esp + 0xe8]
    mov dword ptr [esp + 0xb8], eax
    call movesprite_
    push 0
    mov edx, dword ptr [esp + 0xc4]
    mov dword ptr [esp + 0xe8], eax
    mov ax, word ptr [esi + 0x21]
    lea ebx, [esi + 8]
    mov dword ptr [esp + 0xec], eax
    push edx
    movsx eax, byte ptr [esi + 0x10]
    {noimm8s} push 0x1400
    shl eax, 2
    lea edx, [esi + 4]
    push eax
    lea ecx, [esp + 0xf8]
    mov eax, esi
    call pushmove_
    mov eax, dword ptr [esp + 0xe8]
    cmp ax, word ptr [esi + 0x21]
    je player_at_1943
    movsx edx, ax
    mov eax, dword ptr [esp + 0xac]
    call mychangespritesect_
player_at_1943:
    movsx ebx, word ptr [esi + 0x21]
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [esi]
    call inside_
    test eax, eax
    jne player_at_1991
    movsx edx, word ptr [esp + 0x120]
    movsx eax, word ptr [esp + 0x138]
    call mychangespritesect_
    mov eax, dword ptr [esp + 0xbc]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0x9c]
    mov dx, word ptr [esi + 0x1d]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 0x140]
    cmp ax, dx
    jge player_at_1991
    mov word ptr [esi + 0x1d], ax
player_at_1991:
    movsx ebx, word ptr [esi + 0x21]
    mov ax, word ptr [_bTouchFloor]
    mov bx, word ptr [ebx*2 + _SectFlag]
    mov dword ptr [esp + 0x10c], eax
    mov eax, ebx
    xor al, bl
    and ah, 0x20
    mov dword ptr [esp + 0x14c], eax
    test ax, ax
    je player_at_19ee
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
player_at_19ee:
    movsx eax, bx
    test ah, 0x80
    {disp32} je player_at_1ac6
    cmp word ptr [esp + 0x10c], 0
    {disp32} je player_at_1ac6
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jle player_at_1a1f
    call FinishLevel_
    {disp32} jmp player_at_39d9
player_at_1a1f:
    movsx eax, word ptr [esp + 0x138]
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
    {disp32} jge player_at_39d9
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
    jne player_at_1ab5
    mov esi, ebx
    add esi, 0x2e
    mov word ptr [eax + _nDestVertPan], si
    {disp32} jmp player_at_39d9
player_at_1ab5:
    mov ecx, ebx
    add ecx, 0xb
    mov word ptr [eax + _nDestVertPan], cx
    {disp32} jmp player_at_39d9
player_at_1ac6:
    {noimm8s} test dword ptr [esp + 0xe4], 0x3c000
    {disp32} je player_at_1da5
    cmp word ptr [esp + 0x10c], 0
    {disp32} je player_at_1be7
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
    jne player_at_1b40
    movsx eax, word ptr [esp + 0x140]
    test eax, eax
    jns player_at_1b2f
    neg eax
player_at_1b2f:
    {noimm8s} cmp eax, 0x200
    jle player_at_1b40
    {noimm8s} mov word ptr [ebx*2 + _nDestVertPan], 0x5c
player_at_1b40:
    movsx eax, word ptr [esp + 0x140]
    {noimm8s} cmp eax, 0x1964
    {disp32} jl player_at_1be7
    movsx ecx, word ptr [esp + 0x138]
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
    jg player_at_1bd2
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
    jmp player_at_1be7
player_at_1bd2:
    mov ax, word ptr [_StaticSound + 54]
    or ah, 0x20
    {noimm8s} and eax, 0xffff
    mov edx, ecx
    call D3PlayFX_
player_at_1be7:
    mov eax, dword ptr [esp + 0xe4]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x4000
    {disp32} jb player_at_1da5
    jbe player_at_1c0c
    {noimm8s} cmp eax, 0x8000
    je player_at_1c18
    {disp32} jmp player_at_1da5
player_at_1c0c:
    mov ebx, dword ptr [esp + 0xe4]
    and bh, 0x3f
    jmp player_at_1c2f
player_at_1c18:
    mov ebx, dword ptr [esp + 0xe4]
    {noimm8s} and ebx, 0x3fff
    shl ebx, 5
    mov bx, word ptr [ebx + _wall + 10]
player_at_1c2f:
    test bx, bx
    {disp32} jl player_at_1da5
    movsx eax, bx
    mov dword ptr [esp + 0xb0], eax
    mov edx, eax
    shl eax, 3
    add eax, edx
    movsx eax, word ptr [edx + eax*4 + _sector + 33]
    cmp eax, 0x2d
    {disp32} jne player_at_1da5
    cmp word ptr [esp + 0x10c], 0
    {disp32} je player_at_1da5
    mov eax, dword ptr [esp + 0xe4]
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
    jns player_at_1c93
    neg eax
player_at_1c93:
    {noimm8s} cmp eax, 0x100
    {disp32} jg player_at_1da5
    movsx edx, di
    lea eax, [edx + edx]
    mov dword ptr [esp + 0x98], eax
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
    mov eax, dword ptr [esp + 0xb0]
    call MoveSector_
    mov eax, dword ptr [esp + 0x98]
    movsx eax, word ptr [eax + _nPlayerPushSound]
    cmp eax, -1
    jle player_at_1d2f
    mov eax, dword ptr [esp + 0xbc]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0x9c]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 0x74]
    movsx edx, word ptr [esp + 0x120]
    mov dword ptr [esi + 8], eax
    movsx eax, word ptr [esp + 0x138]
    call mychangespritesect_
    jmp player_at_1d72
player_at_1d2f:
    mov eax, dword ptr [esp + 0x98]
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
player_at_1d72:
    push 0
    mov eax, dword ptr [esp + 0xc4]
    mov ecx, dword ptr [esp + 0x88]
    push eax
    mov ebx, dword ptr [esp + 0x80]
    mov edx, dword ptr [esp + 0x84]
    {noimm8s} push 0x1400
    movsx eax, word ptr [esp + 0x144]
    call movesprite_
    jmp player_at_1ded
player_at_1da5:
    movsx edx, di
    add edx, edx
    movsx eax, word ptr [edx + _nPlayerPushSound]
    cmp eax, -1
    jle player_at_1ded
    movsx edx, word ptr [edx + _nPlayerPushSect]
    cmp edx, -1
    jle player_at_1de0
    mov eax, edx
    shl eax, 3
    add eax, edx
    movsx eax, word ptr [edx + eax*4 + _sector + 35]
    shl eax, 4
    movsx eax, word ptr [eax + _sBlockInfo + 12]
    call StopSpriteSound_
player_at_1de0:
    movsx eax, di
    {noimm8s} mov word ptr [eax*2 + _nPlayerPushSound], 0xffff
player_at_1ded:
    cmp word ptr [_bPlayerPan], 0
    jne player_at_1e3e
    cmp word ptr [_bLockPan], 0
    jne player_at_1e3e
    mov edx, dword ptr [esp + 0x74]
    mov ebx, dword ptr [esi + 8]
    sub edx, ebx
    mov eax, edx
    sar edx, 0x1f
    shl edx, 5
    {load} sbb eax, edx
    sar eax, 5
    add eax, 0x5c
    test ax, ax
    jge player_at_1e23
    xor eax, eax
    jmp player_at_1e33
player_at_1e23:
    movsx edx, ax
    {noimm8s} cmp edx, 0xb7
    jle player_at_1e33
    {noimm8s} mov eax, 0xb7
player_at_1e33:
    movsx edx, di
    mov word ptr [edx*2 + _nDestVertPan], ax
player_at_1e3e:
    mov ecx, dword ptr [esp + 0xcc]
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esp + 0xd0]
    sub ecx, eax
    sub edx, dword ptr [esi + 4]
    mov eax, ecx
    imul eax, ecx
    mov dword ptr [esp + 0xd0], edx
    imul edx, edx
    add eax, edx
    movsx ebx, di
    call ksqrt_
    mov dword ptr [ebx*4 + _totalvel], eax
    mov dword ptr [esp + 0xcc], ecx
    mov dx, word ptr [esi + 0x21]
    movsx ecx, word ptr [ebx*2 + _eyelevel]
    mov dword ptr [esp + 0x150], edx
    mov edx, dword ptr [esi + 8]
    mov ebx, dword ptr [ebx*4 + _nQuake]
    add ecx, edx
    add ecx, ebx
player_at_1e9b:
    movsx edx, word ptr [esp + 0x150]
    imul eax, edx, 0x25
    cmp ecx, dword ptr [eax + _sector + 12]
    jge player_at_1ecc
    mov eax, edx
    shl eax, 2
    cmp dword ptr [eax + _SectAbove], -1
    jle player_at_1ecc
    mov ax, word ptr [eax + _SectAbove]
    mov dword ptr [esp + 0x150], eax
    jmp player_at_1e9b
player_at_1ecc:
    cmp word ptr [esp + 0x14c], 0
    {disp32} je player_at_1fff
    mov eax, dword ptr [esp + 0x150]
    mov dx, word ptr [esi + 0x21]
    cmp ax, dx
    {disp32} je player_at_1fff
    mov eax, dword ptr [esp + 0xe4]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jne player_at_1fff
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0x70], eax
    mov eax, dword ptr [esi + 4]
    movsx ebx, word ptr [esp + 0x150]
    mov dword ptr [esp + 0xa8], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [esp + 0xf4], edx
    mov dword ptr [esp + 0xa0], eax
    movsx eax, word ptr [esp + 0x138]
    mov edx, ebx
    mov dword ptr [esp + 0xd4], eax
    call mychangespritesect_
    mov eax, dword ptr [esp + 0xbc]
    xor ecx, ecx
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0x9c]
    push 0
    mov dword ptr [esi + 4], eax
    mov eax, ebx
    push 0
    shl eax, 3
    mov edx, ebx
    add eax, ebx
    {noimm8s} push 0x1400
    mov ebx, dword ptr [esp + 0xcc]
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov edx, dword ptr [esp + 0xe8]
    add eax, ebx
    mov ebx, dword ptr [esp + 0xec]
    mov dword ptr [esp + 0xb0], eax
    mov dword ptr [esi + 8], eax
    mov eax, dword ptr [esp + 0xe0]
    call movesprite_
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    jne player_at_1fdc
    movsx edx, word ptr [esp + 0xf4]
    mov eax, dword ptr [esp + 0xd4]
    call mychangespritesect_
    mov eax, dword ptr [esp + 0x70]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0xa8]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 0xa0]
    mov dword ptr [esi + 8], eax
    jmp player_at_1fff
player_at_1fdc:
    mov eax, dword ptr [esp + 0xa4]
    {noimm8s} sub eax, 0x100
    mov dword ptr [esi + 8], eax
    xor eax, eax
    mov edx, dword ptr [esp + 0xd4]
    mov ax, word ptr [_StaticSound + 84]
    call D3PlayFX_
player_at_1fff:
    movsx edx, di
    mov ebx, dword ptr [esp + 0x150]
    mov word ptr [edx*2 + _nPlayerViewSect], bx
    mov ecx, dword ptr [esp + 0xbc]
    mov ebx, dword ptr [esi]
    sub ebx, ecx
    mov dword ptr [edx*4 + _nPlayerDX], ebx
    mov ecx, dword ptr [esp + 0x9c]
    mov ebx, dword ptr [esi + 4]
    sub ebx, ecx
    movsx eax, word ptr [esp + 0x150]
    mov dword ptr [edx*4 + _nPlayerDY], ebx
    mov bx, word ptr [eax*2 + _SectFlag]
    mov eax, edx
    xor bl, bl
    shl eax, 5
    and bh, 0x20
    mov ax, word ptr [eax + _sPlayerInput + 10]
    {noimm8s} and eax, 0xffff
    mov dword ptr [esp + 0xd8], eax
    mov eax, edx
    mov cl, byte ptr [esp + 0xd8]
    shl eax, 6
    test cl, 0x40
    je player_at_20c7
    cmp word ptr [eax + _PlayerList + 12], 0
    jge player_at_208e
    xor edx, edx
    mov word ptr [eax + _PlayerList + 12], dx
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1278
    jmp player_at_209c
player_at_208e:
    {noimm8s} mov word ptr [eax + _PlayerList + 12], 0xffff
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1282
player_at_209c:
    movsx edx, di
    push edx
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 1285
    lea eax, [esp + 0x14]
    push eax
    call sprintf_
    add esp, 0x10
    lea eax, [esp + 8]
    push eax
    {noimm8s} push 0x96
    call StatusMessage_
    add esp, 8
    jmp player_at_212a
player_at_20c7:
    test cl, 0x20
    je player_at_20db
    mov eax, edx
    call FillWeapons_
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 1313
    jmp player_at_211d
player_at_20db:
    test cl, 0x80
    je player_at_2106
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 1346
    {noimm8s} mov ecx, 0xffff
    {noimm8s} push 0x96
    mov word ptr [eax + _PlayerList + 20], cx
    call StatusMessage_
    add esp, 0xc
    call RefreshStatus_
    jmp player_at_212a
player_at_2106:
    test byte ptr [esp + 0xd9], 1
    je player_at_212a
    mov eax, edx
    call FillItems_
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 1369
player_at_211d:
    {noimm8s} push 0x96
    call StatusMessage_
    add esp, 0xc
player_at_212a:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jle player_at_3300
    mov cx, word ptr [eax + _PlayerList + 18]
    test cx, cx
    jle player_at_2170
    dec ecx
    mov word ptr [eax + _PlayerList + 18], cx
    movsx eax, cx
    {noimm8s} cmp eax, 0x96
    jne player_at_2170
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_2170
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1400
    call PlayAlert_
player_at_2170:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 12], 0
    {disp32} jne player_at_22dd
    lea edx, [ecx + ecx]
    dec word ptr [edx + _nBreathTimer]
    cmp word ptr [edx + _nBreathTimer], 0
    {disp32} jg player_at_22dd
    {noimm8s} mov word ptr [edx + _nBreathTimer], 0x5a
    test bx, bx
    {disp32} je player_at_22c0
    cmp word ptr [eax + _PlayerList + 18], 0
    jle player_at_2205
    cmp ecx, dword ptr [_nLocalPlayer]
    jne player_at_21ce
    {noimm8s} mov eax, 0x84
    xor edx, edx
    call BuildStatusAnim_
player_at_21ce:
    xor eax, eax
    mov word ptr [_airpages], ax
    mov ax, word ptr [_StaticSound + 60]
    movsx edx, word ptr [esp + 0x138]
    or ah, 0x10
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    movsx eax, di
    shl eax, 6
    {noimm8s} mov word ptr [eax + _PlayerList + 14], 0x64
    {disp32} jmp player_at_22b1
player_at_2205:
    mov dx, word ptr [eax + _PlayerList + 14]
    sub edx, 0x19
    mov word ptr [eax + _PlayerList + 14], dx
    test dx, dx
    jle player_at_2230
    xor eax, eax
    movsx edx, word ptr [esp + 0x138]
    mov ax, word ptr [_StaticSound + 50]
    {disp32} jmp player_at_22ac
player_at_2230:
    shl edx, 2
    add word ptr [eax + _PlayerList], dx
    cmp word ptr [eax + _PlayerList], 0
    jg player_at_2256
    xor edx, edx
    mov word ptr [eax + _PlayerList], dx
    mov eax, ecx
    xor edx, edx
    call StartDeathSeq_
player_at_2256:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    jne player_at_226d
    {noimm8s} mov eax, 0xffffffff
    call SetHealthFrame_
player_at_226d:
    movsx eax, di
    shl eax, 6
    xor ecx, ecx
    mov word ptr [eax + _PlayerList + 14], cx
    movsx eax, word ptr [eax + _PlayerList]
    {noimm8s} cmp eax, 0x12c
    jge player_at_229c
    xor eax, eax
    movsx edx, word ptr [esp + 0x138]
    mov ax, word ptr [_StaticSound + 158]
    jmp player_at_22ac
player_at_229c:
    xor eax, eax
    movsx edx, word ptr [esp + 0x138]
    mov ax, word ptr [_StaticSound + 38]
player_at_22ac:
    call D3PlayFX_
player_at_22b1:
    movsx eax, di
    call DoBubbles_
    call SetAirFrame_
    jmp player_at_22dd
player_at_22c0:
    cmp ecx, dword ptr [_nLocalPlayer]
    jne player_at_22d4
    {noimm8s} mov eax, 0x84
    xor edx, edx
    call BuildStatusAnim_
player_at_22d4:
    xor ecx, ecx
    mov word ptr [_airpages], cx
player_at_22dd:
    test bx, bx
    je player_at_230d
    movsx ebx, di
    lea eax, [ebx + ebx]
    cmp word ptr [eax + _nPlayerTorch], 0
    {disp32} jle player_at_2408
    xor ecx, ecx
    xor edx, edx
    mov word ptr [eax + _nPlayerTorch], cx
    mov eax, ebx
    call SetTorch_
    {disp32} jmp player_at_2408
player_at_230d:
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 0x19
    jle player_at_236a
    movsx ebx, word ptr [esi + 0x21]
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    add eax, ebx
    mov edx, dword ptr [esi + 8]
    cmp edx, dword ptr [eax + _sector + 16]
    jle player_at_236a
    cmp dword ptr [ebx*4 + _SectDepth], 0
    je player_at_236a
    add ebx, ebx
    cmp word ptr [ebx + _SectSpeed], 0
    jne player_at_236a
    cmp word ptr [ebx + _SectDamage], 0
    jne player_at_236a
    xor eax, eax
    movsx edx, word ptr [esp + 0x138]
    mov ax, word ptr [_StaticSound + 84]
    call D3PlayFX_
player_at_236a:
    mov eax, dword ptr [esp + 0x15c]
    xor al, al
    and ah, 0x20
    cwde
    test eax, eax
    je player_at_23af
    movsx eax, di
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 14]
    cmp eax, 0x32
    jge player_at_23a2
    xor eax, eax
    movsx edx, word ptr [esp + 0x138]
    mov ax, word ptr [_StaticSound + 28]
    call D3PlayFX_
player_at_23a2:
    movsx eax, di
    {noimm8s} mov word ptr [eax*2 + _nBreathTimer], 1
player_at_23af:
    movsx edx, di
    lea eax, [edx + edx]
    mov bx, word ptr [eax + _nBreathTimer]
    dec ebx
    mov word ptr [eax + _nBreathTimer], bx
    test bx, bx
    jg player_at_23e8
    {noimm8s} mov word ptr [eax + _nBreathTimer], 0x5a
    mov ebx, dword ptr [_nLocalPlayer]
    cmp edx, ebx
    jne player_at_23e8
    {noimm8s} mov eax, 0x84
    xor edx, ebx
    call BuildStatusAnim_
player_at_23e8:
    movsx edx, di
    shl edx, 6
    movsx eax, word ptr [edx + _PlayerList + 14]
    cmp eax, 0x64
    jge player_at_2408
    {noimm8s} mov word ptr [edx + _PlayerList + 14], 0x64
    call SetAirFrame_
player_at_2408:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jle player_at_2465
    movsx eax, di
    add eax, eax
    movsx edx, word ptr [eax + _nPlayerFloorSprite]
    imul edx, edx, 0x2b
    {noimm8s} mov ecx, OFFSET FLAT:_sprite
    add ecx, edx
    mov edx, dword ptr [esi]
    mov dword ptr [ecx], edx
    mov edx, dword ptr [esi + 4]
    mov dword ptr [ecx + 4], edx
    mov dx, word ptr [ecx + 0x21]
    mov bx, word ptr [esi + 0x21]
    cmp dx, bx
    je player_at_2450
    movsx edx, bx
    movsx eax, word ptr [eax + _nPlayerFloorSprite]
    call mychangespritesect_
player_at_2450:
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov dword ptr [ecx + 8], eax
player_at_2465:
    movsx eax, di
    shl eax, 6
    xor ecx, ecx
    movsx eax, word ptr [eax + _PlayerList]
    mov word ptr [esp + 0x108], cx
    {noimm8s} cmp eax, 0x320
    jl player_at_248d
    {noimm8s} mov word ptr [esp + 0x108], 2
player_at_248d:
    movsx eax, di
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 22]
    {noimm8s} cmp eax, 0x3e8
    jl player_at_24a9
    or byte ptr [esp + 0x108], 1
player_at_24a9:
    push 2
    {noimm8s} push 0x400
    lea eax, [esp + 0x74]
    push eax
    lea eax, [esp + 0x110]
    push eax
    lea eax, [esp + 0x12c]
    push eax
    lea eax, [esp + 0x158]
    movsx ecx, word ptr [esi + 0x21]
    push eax
    movsx eax, word ptr [esi + 0x17]
    mov ebx, dword ptr [esi + 8]
    push eax
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [esi]
    call neartag_
    {noimm8s} push 0x300
    movsx eax, word ptr [esp + 0x10c]
    movsx ecx, word ptr [esi + 0x21]
    push eax
    lea eax, [esp + 0x120]
    mov ebx, dword ptr [esi + 8]
    push eax
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [esi]
    call feebtag_
    mov edx, dword ptr [esp + 0x118]
    test dx, dx
    {disp32} jl player_at_2d10
    movsx ebx, dx
    imul eax, ebx, 0x2b
    movsx edx, word ptr [eax + _sprite + 35]
    {noimm8s} cmp edx, 0x384
    {disp32} jl player_at_2d10
    {noimm8s} mov ecx, 0x10
    xor edx, edx
    mov dword ptr [esp + 0xf8], ecx
    mov dword ptr [esp + 0xfc], edx
    mov dx, word ptr [eax + _sprite + 35]
    {noimm8s} mov ecx, 9
    {noimm8s} sub edx, 0x384
    mov dword ptr [esp + 0x134], ecx
    mov dword ptr [esp + 0x12c], edx
    sub edx, 6
    {noimm8s} mov ecx, 0xffffffff
    mov dword ptr [esp + 0x114], edx
    cmp dx, 0x36
    {disp32} ja player_at_25ca
    xor edx, edx
    mov dx, word ptr [esp + 0x114]
    shl edx, 2
    jmp dword ptr cs:[edx + player_dispatch_1340]
player_at_2595:
    movsx eax, word ptr [esp + 0x118]
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 1
player_at_25a5:
    movsx ebx, word ptr [eax + _sprite + 39]
player_at_25ac:
    movsx eax, di
player_at_25af:
    call AddAmmo_
    test ax, ax
    {disp32} je player_at_2d10
    mov ax, word ptr [_StaticSound + 138]
    mov dword ptr [esp + 0x134], eax
player_at_25ca:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    {disp32} jle player_at_2c71
    mov ecx, dword ptr [esp + 0x12c]
    cmp cx, 0x19
    jb player_at_25f7
    {disp32} jbe player_at_2c71
    cmp cx, 0x32
    {disp32} je player_at_2c71
player_at_25f7:
    movsx eax, word ptr [esp + 0x118]
    call StartRegenerate_
    {disp32} jmp player_at_2c8b
player_at_2609:
    movsx ebx, word ptr [esp + 0x118]
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 3
    movsx eax, di
    movsx ebx, word ptr [ebx + _sprite + 39]
    jmp player_at_25af
player_at_2625:
    movsx ebx, word ptr [esp + 0x118]
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 2
    movsx eax, di
    movsx ebx, word ptr [ebx + _sprite + 39]
    call AddAmmo_
    test ax, ax
    {disp32} je player_at_2d10
    mov ax, word ptr [_StaticSound + 138]
    mov dword ptr [esp + 0x134], eax
    movsx eax, di
    call CheckClip_
    {disp32} jmp player_at_25ca
player_at_2667:
    {noimm8s} mov ebx, 1
    movsx ecx, di
    {noimm8s} mov edx, 4
    mov eax, ecx
    call AddAmmo_
    test ax, ax
    {disp32} je player_at_2d10
    mov ax, word ptr [_StaticSound + 138]
    mov dword ptr [esp + 0x134], eax
    lea eax, [ecx + ecx]
    mov dx, word ptr [eax + _nPlayerWeapons]
    test dl, 0x10
    jne player_at_26b3
    or byte ptr [eax + _nPlayerWeapons], 0x10
    {noimm8s} mov edx, 4
    mov eax, ecx
    call SetNewWeaponIfBetter_
player_at_26b3:
    movsx eax, word ptr [esp + 0x12c]
    cmp eax, 0x37
    {disp32} je player_at_2a6e
    {disp32} jmp player_at_25ca
player_at_26c9:
    call GrabMap_
    {disp32} jmp player_at_25ca
player_at_26d3:
    movsx eax, word ptr [esp + 0x118]
    imul eax, eax, 0x2b
    cmp word ptr [eax + _sprite + 39], 0
    {disp32} je player_at_2d10
    {noimm8s} mov ebx, 0x14
    {noimm8s} mov edx, 0x28
    {noimm8s} mov ecx, 1
    mov dword ptr [esp + 0x134], ebx
    jmp player_at_2715
player_at_2704:
    {noimm8s} mov edx, 0xa0
    {noimm8s} mov ecx, 1
    jmp player_at_2715
player_at_2710:
    {noimm8s} mov edx, 0xffffff38
player_at_2715:
    test dx, dx
    jle player_at_272e
    mov eax, dword ptr [esp + 0x108]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    {disp32} jne player_at_2d10
player_at_272e:
    movsx eax, di
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 12], 0
    je player_at_2743
    test dx, dx
    jle player_at_278b
player_at_2743:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    add word ptr [eax + _PlayerList], dx
    movsx edx, word ptr [eax + _PlayerList]
    {noimm8s} cmp edx, 0x320
    jle player_at_276c
    {noimm8s} mov word ptr [eax + _PlayerList], 0x320
    jmp player_at_278b
player_at_276c:
    cmp word ptr [eax + _PlayerList], 0
    jge player_at_278b
    {noimm8s} mov eax, 0xffffffff
    xor edx, edx
    mov dword ptr [esp + 0x134], eax
    mov eax, ebx
    call StartDeathSeq_
player_at_278b:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    jne player_at_27a0
    movsx eax, cx
    call SetHealthFrame_
player_at_27a0:
    movsx eax, word ptr [esp + 0x12c]
    cmp eax, 0xc
    jne player_at_27de
    movsx ebx, word ptr [esp + 0x118]
    imul eax, ebx, 0x2b
    xor edx, edx
    mov cx, word ptr [eax + _sprite + 21]
    mov word ptr [eax + _sprite + 39], dx
    inc ecx
    xor edx, edx
    mov word ptr [eax + _sprite + 21], cx
    mov eax, ebx
    call changespritestat_
    {disp32} jmp player_at_2c8b
player_at_27de:
    cmp eax, 0xe
    jne player_at_280b
    mov eax, dword ptr [esp + 0xf8]
    {noimm8s} mov ecx, 0x16
    mov dword ptr [esp + 0xfc], eax
    xor eax, eax
    mov dword ptr [esp + 0x134], ecx
    mov dword ptr [esp + 0xf8], eax
    {disp32} jmp player_at_25ca
player_at_280b:
    {noimm8s} mov dword ptr [esp + 0x134], 0x15
    {disp32} jmp player_at_25ca
player_at_281b:
    movsx eax, di
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList + 14]
    add edx, 0xa
    mov word ptr [eax + _PlayerList + 14], dx
    movsx edx, dx
    cmp edx, 0x64
    jle player_at_2843
    {noimm8s} mov word ptr [eax + _PlayerList + 14], 0x64
player_at_2843:
    call SetAirFrame_
    movsx eax, di
    movsx eax, word ptr [eax*2 + _nBreathTimer]
    cmp eax, 0x59
    jge player_at_286d
    xor eax, eax
    movsx edx, word ptr [esp + 0x138]
    mov ax, word ptr [_StaticSound + 26]
    call D3PlayFX_
player_at_286d:
    movsx eax, di
    {noimm8s} mov word ptr [eax*2 + _nBreathTimer], 0x5a
    {disp32} jmp player_at_2d10
player_at_287f:
    xor eax, eax
    jmp player_at_28a4
player_at_2883:
    {noimm8s} mov eax, 1
    jmp player_at_28a4
player_at_288a:
    {noimm8s} mov eax, 3
    jmp player_at_28a4
player_at_2891:
    {noimm8s} mov eax, 4
    jmp player_at_28a4
player_at_2898:
    {noimm8s} mov eax, 2
    jmp player_at_28a4
player_at_289f:
    {noimm8s} mov eax, 5
player_at_28a4:
    movsx edx, ax
    movsx eax, di
    call GrabItem_
    test ax, ax
    {disp32} je player_at_2d10
    {disp32} jmp player_at_25ca
player_at_28bd:
    movsx edx, di
    lea eax, [edx + edx]
    movsx ebx, word ptr [eax + _nPlayerLives]
    mov dword ptr [esp + 0x134], ecx
    cmp ebx, 5
    {disp32} jge player_at_2d10
    mov bx, word ptr [eax + _nPlayerLives]
    inc ebx
    mov word ptr [eax + _nPlayerLives], bx
    mov eax, ebx
    mov ebx, dword ptr [_nLocalPlayer]
    cmp edx, ebx
    jne player_at_2905
    dec eax
    add eax, eax
    {noimm8s} add eax, 0x92
    xor edx, ebx
    cwde
    call BuildStatusAnim_
player_at_2905:
    {noimm8s} mov ecx, 0x20
    mov dword ptr [esp + 0xf8], ecx
    mov dword ptr [esp + 0xfc], ecx
    {disp32} jmp player_at_25ca
player_at_291d:
    xor ecx, ecx
    xor ebx, ebx
player_at_2921:
    mov word ptr [esp + 0x130], cx
    jmp player_at_297f
player_at_292b:
    {noimm8s} mov word ptr [esp + 0x130], 1
    {noimm8s} mov ebx, 6
    jmp player_at_297f
player_at_293c:
    {noimm8s} mov edx, 2
    {noimm8s} mov ebx, 0x18
    mov word ptr [esp + 0x130], dx
    jmp player_at_297f
player_at_2950:
    {noimm8s} mov eax, 3
    {noimm8s} mov ebx, 0x64
    mov word ptr [esp + 0x130], ax
    jmp player_at_297f
player_at_2964:
    {noimm8s} mov ecx, 5
    {noimm8s} mov ebx, 0x14
    jmp player_at_2921
player_at_2970:
    {noimm8s} mov word ptr [esp + 0x130], 6
    {noimm8s} mov ebx, 2
player_at_297f:
    mov cl, byte ptr [esp + 0x130]
    {noimm8s} mov eax, 1
    shl eax, cl
    movsx ecx, di
    mov dword ptr [esp + 0x128], eax
    lea eax, [ecx + ecx]
    mov dword ptr [esp + 0xc4], eax
    mov edx, dword ptr [esp + 0xc4]
    xor eax, eax
    mov ax, word ptr [edx + _nPlayerWeapons]
    mov dword ptr [esp + 0x88], eax
    movsx eax, word ptr [esp + 0x128]
    test dword ptr [esp + 0x88], eax
    jne player_at_2a20
    movsx eax, word ptr [esp + 0x130]
    mov dword ptr [esp + 0x88], eax
    mov edx, eax
    mov eax, ecx
    call SetNewWeaponIfBetter_
    mov edx, dword ptr [esp + 0xc4]
    mov eax, dword ptr [esp + 0x128]
    or word ptr [edx + _nPlayerWeapons], ax
    mov edx, dword ptr [esp + 0x88]
    movsx ebx, bx
    shl edx, 6
    mov eax, ecx
    movsx edx, word ptr [edx + _WeaponInfo + 26]
    call AddAmmo_
    mov ax, word ptr [_StaticSound + 144]
    mov dword ptr [esp + 0x134], eax
    jmp player_at_2a48
player_at_2a20:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jle player_at_2a48
    movsx edx, word ptr [esp + 0x130]
    movsx ebx, bx
    shl edx, 6
    mov eax, ecx
    movsx edx, word ptr [edx + _WeaponInfo + 26]
    call AddAmmo_
player_at_2a48:
    movsx eax, word ptr [esp + 0x130]
    cmp eax, 2
    jne player_at_2a5d
    movsx eax, di
    call CheckClip_
player_at_2a5d:
    movsx eax, word ptr [esp + 0x12c]
    cmp eax, 0x32
    {disp32} jle player_at_25ca
player_at_2a6e:
    movsx eax, word ptr [esp + 0x118]
    imul edx, eax, 0x2b
    {noimm8s} mov word ptr [edx + _sprite + 12], 0x8000
    call DestroyItemAnim_
    {disp32} jmp player_at_2c8b
player_at_2a8c:
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 5
    {disp32} jmp player_at_25ac
player_at_2a9b:
    {noimm8s} mov edx, 6
    {disp32} jmp player_at_25a5
player_at_2aa5:
    xor eax, eax
    jmp player_at_2abc
player_at_2aa9:
    {noimm8s} mov eax, 1
    jmp player_at_2abc
player_at_2ab0:
    {noimm8s} mov eax, 2
    jmp player_at_2abc
player_at_2ab7:
    {noimm8s} mov eax, 3
player_at_2abc:
    {noimm8s} mov dword ptr [esp + 0x134], 0xffffffff
    test ax, ax
    je player_at_2ad9
    {noimm8s} mov edx, 0x1000
    mov cl, al
    shl edx, cl
    mov ecx, edx
    jmp player_at_2ade
player_at_2ad9:
    {noimm8s} mov ecx, 0x1000
player_at_2ade:
    movsx edx, di
    mov dword ptr [esp + 0xb4], edx
    shl edx, 6
    mov dx, word ptr [edx + _PlayerList + 20]
    {noimm8s} and edx, 0xffff
    mov dword ptr [esp + 0x88], edx
    xor edx, edx
    mov ebx, dword ptr [esp + 0x88]
    mov dx, cx
    test edx, ebx
    {disp32} jne player_at_2d10
    mov edx, dword ptr [esp + 0xb4]
    mov ebx, dword ptr [_nLocalPlayer]
    cmp edx, ebx
    jne player_at_2b33
    add eax, eax
    {noimm8s} add eax, 0x24
    xor edx, ebx
    cwde
    call BuildStatusAnim_
player_at_2b33:
    movsx eax, di
    shl eax, 6
    or word ptr [eax + _PlayerList + 20], cx
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    {disp32} jg player_at_2c8b
    {disp32} jmp player_at_25ca
player_at_2b55:
    movsx eax, di
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 22]
    {noimm8s} cmp eax, 0x3e8
    {disp32} jge player_at_2d10
player_at_2b6d:
    movsx eax, di
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 22]
    {noimm8s} cmp edx, 0x3e8
    {disp32} jge player_at_2d10
    mov dx, word ptr [_StaticSound + 134]
    mov dword ptr [esp + 0x134], edx
    mov dx, word ptr [eax + _PlayerList + 22]
    add edx, 0x64
    mov word ptr [eax + _PlayerList + 22], dx
    movsx edx, dx
    {noimm8s} cmp edx, 0x3e8
    jl player_at_2bb9
    {noimm8s} mov word ptr [eax + _PlayerList + 22], 0x3e8
player_at_2bb9:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    {disp32} jne player_at_25ca
    call SetMagicFrame_
    {disp32} jmp player_at_25ca
player_at_2bd4:
    mov ecx, dword ptr [_nLocalPlayer]
    movsx edx, di
    cmp edx, ecx
    jne player_at_2c18
    mov ax, word ptr [eax + _sprite + 31]
    movsx edx, ax
    inc word ptr [edx*8 + _AnimList]
    xor ecx, ecx
    mov word ptr [edx*8 + _AnimList + 2], cx
    mov cl, byte ptr [edx + _AnimFlags]
    and cl, 0xef
    mov eax, ebx
    mov byte ptr [edx + _AnimFlags], cl
    {noimm8s} mov edx, 0x383
    call changespritestat_
player_at_2c18:
    movsx eax, word ptr [esi + 0x17]
    mov ecx, dword ptr [esi + 8]
    push eax
    movsx eax, word ptr [esi + 0x21]
    mov ebx, dword ptr [esi + 4]
    push eax
    movsx eax, di
    mov edx, dword ptr [esi]
    call SetSavePoint_
    {disp32} jmp player_at_2d10
player_at_2c37:
    cmp word ptr [_bInDemo], 0
    je player_at_2c4d
    {noimm8s} mov eax, 0x20
    call KB_Addch_
    jmp player_at_2c52
player_at_2c4d:
    call FinishLevel_
player_at_2c52:
    movsx eax, word ptr [esp + 0x118]
    call DestroyItemAnim_
    movsx eax, word ptr [esp + 0x118]
    call mydeletesprite_
    {disp32} jmp player_at_2d10
player_at_2c71:
    movsx eax, word ptr [esp + 0x118]
    call DestroyItemAnim_
    movsx eax, word ptr [esp + 0x118]
    call mydeletesprite_
player_at_2c8b:
    mov ebx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, ebx
    {disp32} jne player_at_2d10
    movsx edx, word ptr [esp + 0x12c]
    movsx edx, word ptr [edx*2 + _nItemText]
    cmp edx, -1
    jle player_at_2cdb
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jne player_at_2cdb
    movsx eax, word ptr [_nItemTextIndex]
    add eax, edx
    mov ecx, dword ptr [eax*4 + _gString]
    push ecx
    {noimm8s} push 0x190
    call StatusMessage_
    add esp, 8
player_at_2cdb:
    movsx edx, word ptr [esp + 0xf8]
    movsx eax, word ptr [esp + 0xfc]
    xor ebx, ebx
    call TintPalette_
    movsx eax, word ptr [esp + 0x134]
    cmp eax, -1
    jle player_at_2d10
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [esp + 0x134]
    call PlayLocalSound_
player_at_2d10:
    cmp word ptr [esp + 0x10c], 0
    je player_at_2d49
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov cx, word ptr [eax + _sector + 31]
    test cx, cx
    jle player_at_2d49
    mov eax, ecx
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x50000
    cwde
    call SignalRun_
player_at_2d49:
    mov eax, dword ptr [esp + 0xec]
    cmp ax, word ptr [esi + 0x21]
    je player_at_2db1
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov bx, word ptr [eax + _sector + 31]
    test bx, bx
    jle player_at_2d83
    mov eax, ebx
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x70000
    cwde
    call SignalRun_
player_at_2d83:
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov cx, word ptr [eax + _sector + 31]
    test cx, cx
    jle player_at_2db1
    mov eax, ecx
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x60000
    cwde
    call SignalRun_
player_at_2db1:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 8], 0
    {disp32} jne player_at_30dd
    test byte ptr [esp + 0xd8], 4
    {disp32} je player_at_2e45
    mov eax, edx
    call ClearSpaceBar_
    mov ebx, dword ptr [esp + 0x11c]
    test bx, bx
    jl player_at_2e09
    movsx eax, bx
    shl eax, 5
    mov cx, word ptr [eax + _wall + 26]
    test cx, cx
    jle player_at_2e09
    mov eax, ecx
    dec eax
    {noimm8s} or edx, 0x40000
    cwde
    call SignalRun_
player_at_2e09:
    mov eax, dword ptr [esp + 0x144]
    test ax, ax
    jl player_at_2e45
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    cmp word ptr [eax + _sector + 31], 0
    jle player_at_2e45
    mov ax, word ptr [eax + _sector + 31]
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x40000
    cwde
    call SignalRun_
player_at_2e45:
    mov eax, dword ptr [esp + 0xd8]
    xor ah, ah
    and al, 8
    mov dword ptr [esp + 0x110], eax
    test ax, ax
    je player_at_2e66
    movsx eax, di
    call FireWeapon_
    jmp player_at_2e6e
player_at_2e66:
    movsx eax, di
    call StopFiringWeapon_
player_at_2e6e:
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
    jle player_at_2ea1
    {noimm8s} mov dword ptr [esp + 0x13c], 1
player_at_2ea1:
    mov cl, byte ptr [esp + 0xd8]
    test cl, 1
    je player_at_2f0b
    cmp word ptr [esp + 0x14c], 0
    je player_at_2ecf
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov word ptr [esi + 0x1d], 0xf800
    mov dword ptr [esp + 0x154], ebx
    {disp32} jmp player_at_3087
player_at_2ecf:
    cmp word ptr [esp + 0x10c], 0
    {disp32} je player_at_3087
    movsx eax, word ptr [esp + 0x158]
    cmp eax, 6
    jl player_at_2ef4
    cmp eax, 8
    {disp32} jle player_at_3087
player_at_2ef4:
    {noimm8s} mov edx, 3
    {noimm8s} mov word ptr [esi + 0x1d], 0xf200
    mov dword ptr [esp + 0x154], edx
    {disp32} jmp player_at_3087
player_at_2f0b:
    test cl, 0x10
    {disp32} je player_at_2f89
    cmp word ptr [esp + 0x14c], 0
    jne player_at_2f72
    movsx eax, di
    add eax, eax
    movsx edx, word ptr [eax + _eyelevel]
    {noimm8s} cmp edx, 0xffffdf80
    jge player_at_2f45
    {noimm8s} mov ebx, 0xffffdf80
    sub ebx, edx
    sar ebx, 1
    add edx, ebx
    mov word ptr [eax + _eyelevel], dx
player_at_2f45:
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 1
    jge player_at_2f62
    {noimm8s} mov dword ptr [esp + 0x154], 6
    {disp32} jmp player_at_3087
player_at_2f62:
    {noimm8s} mov dword ptr [esp + 0x154], 7
    {disp32} jmp player_at_3087
player_at_2f72:
    {noimm8s} mov eax, 0xa
    {noimm8s} mov word ptr [esi + 0x1d], 0x800
    mov dword ptr [esp + 0x154], eax
    {disp32} jmp player_at_3087
player_at_2f89:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jle player_at_3047
    movsx ebx, word ptr [esp + 0x158]
    movsx ebx, word ptr [ebx*2 + _nActionEyeLevel]
    mov dword ptr [esp + 0x88], ebx
    mov ecx, dword ptr [esp + 0x88]
    movsx ebx, word ptr [edx*2 + _eyelevel]
    sub ecx, ebx
    mov eax, edx
    sar ecx, 1
    shl eax, 2
    add ebx, ecx
    mov ecx, dword ptr [esp + 0x14c]
    mov word ptr [edx*2 + _eyelevel], bx
    test cx, cx
    je player_at_3007
    cmp dword ptr [eax + _totalvel], 1
    jle player_at_2ffa
    {noimm8s} mov dword ptr [esp + 0x154], 0xa
    jmp player_at_3047
player_at_2ffa:
    {noimm8s} mov dword ptr [esp + 0x154], 9
    jmp player_at_3047
player_at_3007:
    cmp word ptr [esp + 0x13c], 0
    {disp32} jne player_at_2f45
    mov edx, dword ptr [eax + _totalvel]
    cmp edx, 1
    jle player_at_3040
    cmp edx, 0x1e
    jle player_at_3033
    {noimm8s} mov dword ptr [esp + 0x154], 1
    jmp player_at_3047
player_at_3033:
    {noimm8s} mov dword ptr [esp + 0x154], 2
    jmp player_at_3047
player_at_3040:
    mov dword ptr [esp + 0x154], ecx
player_at_3047:
    cmp word ptr [esp + 0x110], 0
    je player_at_3087
    cmp word ptr [esp + 0x14c], 0
    je player_at_306a
    {noimm8s} mov dword ptr [esp + 0x154], 0xb
    jmp player_at_3087
player_at_306a:
    movsx eax, word ptr [esp + 0x154]
    cmp eax, 2
    je player_at_3087
    cmp eax, 1
    je player_at_3087
    {noimm8s} mov dword ptr [esp + 0x154], 5
player_at_3087:
    mov eax, dword ptr [esp + 0xd8]
    sar eax, 0xd
    and eax, 0xf
    mov dword ptr [esp + 0xb8], eax
    {disp32} je player_at_3120
    mov ecx, dword ptr [esp + 0xb8]
    {noimm8s} mov edx, 1
    dec ecx
    movsx eax, di
    mov dword ptr [esp + 0xb8], ecx
    xor ebx, ebx
    mov cl, byte ptr [esp + 0xb8]
    mov bx, word ptr [eax*2 + _nPlayerWeapons]
    shl edx, cl
    test ebx, edx
    je player_at_3120
    mov edx, dword ptr [esp + 0xb8]
    call SetNewWeapon_
    jmp player_at_3120
player_at_30dd:
    test byte ptr [esp + 0xd8], 8
    je player_at_30ee
    mov eax, edx
    call FireWeapon_
player_at_30ee:
    movsx eax, word ptr [esp + 0x158]
    cmp eax, 0xf
    je player_at_3120
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 1
    jle player_at_3115
    {noimm8s} mov dword ptr [esp + 0x154], 0xe
    jmp player_at_3120
player_at_3115:
    {noimm8s} mov dword ptr [esp + 0x154], 0xd
player_at_3120:
    mov eax, dword ptr [esp + 0x154]
    mov ecx, dword ptr [esp + 0x158]
    cmp ax, cx
    je player_at_315f
    movsx eax, cx
    cmp eax, 4
    je player_at_315f
    movsx eax, di
    mov edx, dword ptr [esp + 0x154]
    shl eax, 6
    mov dword ptr [esp + 0x158], edx
    mov word ptr [eax + _PlayerList + 4], dx
    xor edx, edx
    mov word ptr [eax + _PlayerList + 2], dx
player_at_315f:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    {disp32} jne player_at_3419
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 0xc
    test dl, 1
    je player_at_31cb
    xor ecx, ecx
    mov word ptr [_bLockPan], cx
player_at_3187:
    movsx eax, di
    add eax, eax
    xor edx, edx
    mov dx, word ptr [eax + _nVertPan]
    {noimm8s} cmp edx, 0xb4
    jge player_at_31a7
    add edx, 4
player_at_31a0:
    mov word ptr [eax + _nVertPan], dx
player_at_31a7:
    movsx eax, di
    {noimm8s} mov ebx, 1
    mov dx, word ptr [eax*2 + _nVertPan]
    mov word ptr [_bPlayerPan], bx
    mov word ptr [eax*2 + _nDestVertPan], dx
    {disp32} jmp player_at_325f
player_at_31cb:
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 0xd
    test dl, 1
    je player_at_31f9
    xor eax, eax
    mov word ptr [_bLockPan], ax
player_at_31e1:
    movsx eax, di
    add eax, eax
    xor edx, edx
    mov dx, word ptr [eax + _nVertPan]
    cmp edx, 4
    jle player_at_31a7
    sub edx, 4
    jmp player_at_31a0
player_at_31f9:
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 0xe
    test dl, 1
    je player_at_322e
    xor edx, edx
    {noimm8s} mov ebx, 0x5c
    mov word ptr [_bLockPan], dx
    mov word ptr [_bPlayerPan], dx
    mov word ptr [eax*2 + _nVertPan], bx
    mov word ptr [eax*2 + _nDestVertPan], bx
    jmp player_at_325f
player_at_322e:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0xf
    test al, 1
    je player_at_3248
    {noimm8s} mov word ptr [_bLockPan], 1
    {disp32} jmp player_at_3187
player_at_3248:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x10
    test al, 1
    je player_at_325f
    {noimm8s} mov word ptr [_bLockPan], 1
    jmp player_at_31e1
player_at_325f:
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 0x14
    jle player_at_3275
    xor ecx, ecx
    mov word ptr [_bPlayerPan], cx
player_at_3275:
    movsx eax, di
    mov cx, word ptr [eax*2 + _nDestVertPan]
    mov dx, word ptr [eax*2 + _nVertPan]
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x19
    sub ecx, edx
    test al, 1
    je player_at_3298
    xor ecx, ecx
player_at_3298:
    test cx, cx
    {disp32} je player_at_3419
    movsx edx, cx
    mov eax, edx
    sar edx, 0x1f
    shl edx, 2
    {load} sbb eax, edx
    sar eax, 2
    test eax, eax
    jne player_at_32c8
    test cx, cx
    jge player_at_32c1
    {noimm8s} mov ecx, 0xffffffff
    jmp player_at_32f0
player_at_32c1:
    {noimm8s} mov ecx, 1
    jmp player_at_32f0
player_at_32c8:
    mov eax, ecx
    cwd
    shl dx, 2
    {load} sbb ax, dx
    sar ax, 2
    mov ecx, eax
    cwde
    cmp eax, 4
    jle player_at_32e6
    {noimm8s} mov ecx, 4
    jmp player_at_32f0
player_at_32e6:
    cmp eax, -4
    jge player_at_32f0
    {noimm8s} mov ecx, 0xfffffffc
player_at_32f0:
    movsx eax, di
    add word ptr [eax*2 + _nVertPan], cx
    {disp32} jmp player_at_3419
player_at_3300:
    test byte ptr [esp + 0xd8], 4
    {disp32} je player_at_3419
    mov eax, edx
    call ClearSpaceBar_
    movsx eax, word ptr [esp + 0x158]
    cmp eax, 0x10
    {disp32} jl player_at_3419
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_333d
    call StopAllSounds_
    call StopLocalSound_
    call GrabPalette_
player_at_333d:
    movsx edx, di
    mov eax, edx
    shl edx, 6
    mov bx, word ptr [eax*2 + _nPlayerOldWeapon]
    mov word ptr [edx + _PlayerList + 50], bx
    cmp word ptr [eax*2 + _nPlayerLives], 0
    {disp32} je player_at_33ea
    cmp dword ptr [_nNetTime], 0
    {disp32} je player_at_33ea
    movsx eax, word ptr [esp + 0x158]
    cmp eax, 0x14
    je player_at_33ad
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
player_at_33ad:
    movsx edx, di
    mov eax, edx
    call RestartPlayer_
    mov eax, edx
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 6]
    imul eax, eax, 0x2b
    {noimm8s} mov esi, OFFSET FLAT:_sprite
    add esi, eax
    mov ax, word ptr [edx*2 + _nDoppleSprite]
    movsx ebp, ax
    imul ebp, ebp, 0x2b
    mov dword ptr [esp + 0x100], eax
    {noimm8s} add ebp, OFFSET FLAT:_sprite
    jmp player_at_3419
player_at_33ea:
    call CDplaying_
    test eax, eax
    je player_at_33f8
    call fadecdaudio_
player_at_33f8:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jne player_at_340b
    call DoFailedFinalScene_
    jmp player_at_3410
player_at_340b:
    call DoGameOverScene_
player_at_3410:
    {noimm8s} mov word ptr [_levelnew], 0x64
player_at_3419:
    mov ecx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, ecx
    jne player_at_343a
    mov ax, word ptr [ecx*2 + _nPlayerViewSect]
    mov word ptr [_nLocalEyeSect], ax
    cwde
    call CheckAmbience_
player_at_343a:
    movsx ecx, di
    shl ecx, 6
    movsx edx, word ptr [esp + 0x158]
    movsx eax, word ptr [ecx + _PlayerList + 16]
    mov bx, word ptr [edx*4 + _ActionSeq]
    mov ax, word ptr [eax*2 + _SeqOffsets]
    add eax, ebx
    movsx edx, ax
    lea eax, [edx + edx]
    mov dword ptr [esp + 0xc8], eax
    movsx eax, word ptr [esp + 0x138]
    movsx ebx, word ptr [ecx + _PlayerList + 2]
    call MoveSequence_
    mov ax, word ptr [ecx + _PlayerList + 2]
    mov edx, dword ptr [esp + 0xc8]
    inc eax
    mov bx, word ptr [edx + _SeqSize]
    mov word ptr [ecx + _PlayerList + 2], ax
    cmp ax, bx
    {disp32} jl player_at_35cc
    xor eax, eax
    mov word ptr [ecx + _PlayerList + 2], ax
    mov ax, word ptr [ecx + _PlayerList + 4]
    {noimm8s} cmp ax, 0x11
    jb player_at_34d1
    jbe player_at_350b
    {noimm8s} cmp ax, 0x13
    {disp32} jb player_at_35cc
    jbe player_at_3519
    {disp32} jmp player_at_35cc
player_at_34d1:
    {noimm8s} cmp ax, 4
    jb player_at_34e4
    jbe player_at_34fd
    {noimm8s} cmp ax, 0x10
    je player_at_3532
    {disp32} jmp player_at_35cc
player_at_34e4:
    {noimm8s} cmp ax, 3
    {disp32} jne player_at_35cc
    mov eax, ebx
    dec eax
    mov word ptr [ecx + _PlayerList + 2], ax
    {disp32} jmp player_at_35cc
player_at_34fd:
    xor eax, eax
    mov word ptr [ecx + _PlayerList + 4], ax
    {disp32} jmp player_at_35cc
player_at_350b:
    {noimm8s} mov word ptr [ecx + _PlayerList + 4], 0x12
    {disp32} jmp player_at_35cc
player_at_3519:
    mov al, byte ptr [esi + 0xd]
    or al, 0x80
    {noimm8s} mov edx, 0x14
    mov byte ptr [esi + 0xd], al
    mov word ptr [ecx + _PlayerList + 4], dx
    {disp32} jmp player_at_35cc
player_at_3532:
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
    jge player_at_3560
    lea ecx, [edx + 0x100]
    mov dword ptr [esi + 8], ecx
player_at_3560:
    {noimm8s} mov eax, 5
    call RandomSize_
    test eax, eax
    jne player_at_35cc
    lea eax, [esp + 0x148]
    lea ecx, [esp + 0x8c]
    lea ebx, [esp + 0x90]
    lea edx, [esp + 0x94]
    push eax
    movsx eax, di
    call WheresMyMouth_
    {noimm8s} push 0x80
    push 0x4b
    movsx eax, word ptr [esp + 0x150]
    push eax
    mov eax, dword ptr [esi + 8]
    {noimm8s} add eax, 0xf00
    mov ecx, dword ptr [esp + 0xa0]
    push eax
    mov eax, dword ptr [esp + 0xa0]
    {noimm8s} mov edx, 0x47
    push eax
    xor ebx, ebx
    {noimm8s} mov eax, 0xffffffff
    call BuildAnim_
player_at_35cc:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    jne player_at_3604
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
player_at_3604:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jne player_at_36f9
    lea eax, [ebx + ebx]
    xor ecx, ecx
    movsx edx, word ptr [eax + _eyelevel]
    mov dword ptr [ebx*4 + _nYDamage], ecx
    mov dword ptr [ebx*4 + _nXDamage], ecx
    {noimm8s} cmp edx, 0xfffff500
    {disp32} jge player_at_36e4
    xor edx, edx
    mov dx, word ptr [eax + _nVertPan]
    cmp edx, 0x5c
    jge player_at_3679
    mov dx, word ptr [eax + _dVertPan]
    mov bx, word ptr [eax + _eyelevel]
    shl edx, 8
    {noimm8s} mov ecx, 0x5b
    sub ebx, edx
    mov word ptr [eax + _nVertPan], cx
    mov word ptr [eax + _eyelevel], bx
    {disp32} jmp player_at_36f9
player_at_3679:
    mov dx, word ptr [eax + _dVertPan]
    mov cx, word ptr [eax + _nVertPan]
    add ecx, edx
    xor edx, edx
    mov dx, cx
    mov word ptr [eax + _nVertPan], cx
    {noimm8s} cmp edx, 0xc8
    jl player_at_36a8
    {noimm8s} mov word ptr [eax + _nVertPan], 0xc7
    jmp player_at_36d7
player_at_36a8:
    cmp edx, 0x5c
    jg player_at_36d7
    movsx edx, word ptr [esi + 0x21]
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    jne player_at_36d7
    movsx edx, word ptr [eax + _nDeathType]
    add edx, 8
    mov eax, ebx
    call SetNewWeapon_
player_at_36d7:
    movsx eax, di
    dec word ptr [eax*2 + _dVertPan]
    jmp player_at_36f9
player_at_36e4:
    {noimm8s} mov ebx, 0xfffff500
    xor ecx, ecx
    mov word ptr [eax + _eyelevel], bx
    mov word ptr [eax + _dVertPan], cx
player_at_36f9:
    mov eax, dword ptr [esi]
    {disp8} mov dword ptr [ebp], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [ebp + 4], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [ebp + 8], eax
    movsx eax, word ptr [esi + 0x21]
    cmp dword ptr [eax*4 + _SectAbove], -1
    jle player_at_3741
    mov ax, word ptr [esi + 0x17]
    mov word ptr [ebp + 0x17], ax
    movsx eax, word ptr [esi + 0x21]
    movsx edx, word ptr [eax*4 + _SectAbove]
    movsx eax, word ptr [esp + 0x100]
    call mychangespritesect_
    {noimm8s} mov word ptr [ebp + 0xc], 0x101
    jmp player_at_3747
player_at_3741:
    {noimm8s} mov word ptr [ebp + 0xc], 0x8000
player_at_3747:
    movsx eax, di
    call MoveWeapons_
    {disp32} jmp player_at_39d9
player_at_3754:
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jle player_at_39d9
    mov eax, dword ptr [esp + 0x80]
    call CheckRadialDamage_
    mov dword ptr [esp], eax
    test eax, eax
    {disp32} je player_at_39d9
    mov ax, word ptr [_nRadialOwner]
    mov dword ptr [esp + 0xf0], eax
    jmp player_at_3799
player_at_3788:
    cmp dword ptr [esp], 0
    {disp32} je player_at_39d9
    mov dword ptr [esp + 0xf0], edx
player_at_3799:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} je player_at_39d9
    cmp word ptr [eax + _PlayerList + 12], 0
    jne player_at_37e6
    mov edx, dword ptr [esp]
    mov ebp, dword ptr [_nLocalPlayer]
    sub word ptr [eax + _PlayerList], dx
    cmp ebx, ebp
    jne player_at_37e6
    mov eax, dword ptr [esp]
    xor ebx, ebp
    xor edx, edx
    sar eax, 2
    call TintPalette_
    {noimm8s} mov eax, 0xffffffff
    call SetHealthFrame_
player_at_37e6:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jg player_at_38af
    movsx eax, word ptr [esp + 0xf0]
    imul edx, eax, 0x2b
    movsx edx, word ptr [edx + _sprite + 35]
    cmp edx, 0x64
    jne player_at_3835
    call GetPlayerFromSprite_
    cmp ax, di
    jne player_at_382a
    movsx eax, di
    dec word ptr [eax*2 + _nPlayerScore]
    jmp player_at_3848
player_at_382a:
    cwde
    inc word ptr [eax*2 + _nPlayerScore]
    jmp player_at_3848
player_at_3835:
    cmp word ptr [esp + 0xf0], 0
    jge player_at_3848
    dec word ptr [ebx*2 + _nPlayerScore]
player_at_3848:
    {noimm8s} cmp ecx, 0xa0000
    jne player_at_38a8
    {noimm8s} mov dword ptr [esp + 0xb8], 0x7a
player_at_385b:
    movsx edx, word ptr [esp + 0xb8]
    {noimm8s} mov eax, 0x19
    xor ebx, ebx
    call GetSeqPicnum_
    movsx edx, ax
    movsx eax, word ptr [esp + 0x138]
    call BuildCreatureChunk_
    mov edx, dword ptr [esp + 0xb8]
    inc edx
    mov dword ptr [esp + 0xb8], edx
    {noimm8s} cmp edx, 0x83
    jle player_at_385b
    {noimm8s} mov edx, 1
    movsx eax, di
player_at_389e:
    call StartDeathSeq_
    {disp32} jmp player_at_39d9
player_at_38a8:
    movsx eax, di
    xor edx, edx
    jmp player_at_389e
player_at_38af:
    cmp dword ptr [esp], 0x28
    jg player_at_38c6
    mov eax, dword ptr [_totalmoves]
    and eax, 0xf
    cmp eax, 2
    {disp32} jge player_at_39d9
player_at_38c6:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    mov bx, word ptr [eax + _PlayerList + 12]
    test bx, bx
    {disp32} jne player_at_39d9
    movsx edx, word ptr [esi + 0x21]
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    je player_at_3922
    movsx edx, word ptr [esp + 0x158]
    cmp edx, 0xc
    {disp32} je player_at_39d9
    {noimm8s} mov ebx, 0xc
    xor ecx, ecx
    mov word ptr [eax + _PlayerList + 4], bx
    mov word ptr [eax + _PlayerList + 2], cx
    {disp32} jmp player_at_39d9
player_at_3922:
    movsx edx, word ptr [esp + 0x158]
    cmp edx, 4
    {disp32} je player_at_39d9
    {noimm8s} mov esi, 4
    mov word ptr [eax + _PlayerList + 2], bx
    mov word ptr [eax + _PlayerList + 4], si
    movsx eax, word ptr [esp + 0xf0]
    cmp eax, -1
    {disp32} jle player_at_39d9
    add ecx, ecx
    mov ax, word ptr [ecx + _nPlayerSwear]
    dec eax
    mov word ptr [ecx + _nPlayerSwear], ax
    test ax, ax
    jg player_at_39d9
    xor eax, eax
    movsx edx, word ptr [esp + 0x100]
    mov ax, word ptr [_StaticSound + 104]
    call D3PlayFX_
    {noimm8s} mov eax, 3
    call RandomSize_
    add eax, esi
    mov word ptr [ecx + _nPlayerSwear], ax
    jmp player_at_39d9
player_at_3997:
    movsx ebx, word ptr [eax + _PlayerList + 16]
    movsx edx, word ptr [esp + 0x158]
    mov bx, word ptr [ebx*2 + _SeqOffsets]
    mov cx, word ptr [edx*4 + _ActionSeq]
    mov esi, ebx
    movsx ebx, word ptr [eax + _PlayerList + 2]
    add esi, ecx
    movsx eax, word ptr [esp + 0x124]
    movsx ecx, word ptr [edx*4 + _ActionSeq + 2]
    movsx edx, si
    call PlotSequence_
player_at_39d9:
    {noimm8s} add esp, 0x160
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
