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
    xor esi, esi
    mov dword ptr [_lPlayerYVel], esi
    mov dword ptr [_lPlayerXVel], esi
    mov dword ptr [_nPlayerDAng], esi
    {disp32} jmp player_at_0492
player_at_0034:
    {noimm8s} mov ebx, 0x18
    mov eax, esp
    xor edx, edx
    call memset_
    mov eax, esp
    call CONTROL_GetGameInput_
    mov ax, word ptr [_inita]
    mov edx, dword ptr [_CONTROL_ButtonState1]
    and ah, 7
    shr edx, 7
    mov word ptr [_inita], ax
    test dl, 1
    je player_at_0098
    movsx ebx, ax
    lea eax, [ebx + 0x200]
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    mov edx, eax
    shl edx, 4
    shl eax, 2
    movsx ebx, word ptr [ebx*2 + _sintable]
    sub edx, eax
    mov eax, ebx
    shl ebx, 4
    shl eax, 2
    jmp player_at_00c7
player_at_0098:
    cwde
    lea edx, [eax + 0x200]
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    mov ebx, edx
    shl ebx, 3
    add edx, edx
    sub ebx, edx
    movsx eax, word ptr [eax*2 + _sintable]
    mov edx, ebx
    mov ebx, eax
    shl ebx, 3
    add eax, eax
player_at_00c7:
    sub ebx, eax
    mov eax, ebx
    test byte ptr [_CONTROL_ButtonState1], 1
    je player_at_00f5
    mov esi, dword ptr [_lPlayerXVel]
    mov edi, dword ptr [_lPlayerYVel]
    add esi, edx
    add edi, eax
    mov dword ptr [_lPlayerXVel], esi
    mov dword ptr [_lPlayerYVel], edi
    {disp32} jmp player_at_01db
player_at_00f5:
    mov ebx, dword ptr [_CONTROL_ButtonState1]
    shr ebx, 1
    test bl, 1
    je player_at_0123
    mov ebx, dword ptr [_lPlayerXVel]
    mov ecx, dword ptr [_lPlayerYVel]
    sub ebx, edx
    sub ecx, eax
    mov dword ptr [_lPlayerXVel], ebx
    mov dword ptr [_lPlayerYVel], ecx
    {disp32} jmp player_at_01db
player_at_0123:
    mov ebx, dword ptr [esp + 8]
    test ebx, ebx
    {disp32} je player_at_01db
    {noimm8s} cmp ebx, 0xffffe700
    jge player_at_0141
    {noimm8s} mov dword ptr [esp + 8], 0xffffe700
    jmp player_at_0151
player_at_0141:
    {noimm8s} cmp ebx, 0x1900
    jle player_at_0151
    {noimm8s} mov dword ptr [esp + 8], 0x1900
player_at_0151:
    mov ebx, dword ptr [_CONTROL_ButtonState1]
    mov si, word ptr [_inita]
    shr ebx, 7
    {noimm8s} and esi, 0x7ff
    test bl, 1
    je player_at_018a
    movsx ebx, word ptr [_inita]
    mov ecx, dword ptr [esp + 8]
    {noimm8s} add ebx, 0x200
    neg ecx
    {noimm8s} and ebx, 0x7ff
    sar ecx, 7
    jmp player_at_01a6
player_at_018a:
    movsx ebx, word ptr [_inita]
    mov ecx, dword ptr [esp + 8]
    {noimm8s} add ebx, 0x200
    neg ecx
    {noimm8s} and ebx, 0x7ff
    sar ecx, 8
player_at_01a6:
    movsx ebx, word ptr [ebx*2 + _sintable]
    imul ebx, ecx
    mov edi, dword ptr [_lPlayerXVel]
    add edi, ebx
    movsx ebx, si
    movsx ebx, word ptr [ebx*2 + _sintable]
    imul ebx, ecx
    mov ebp, dword ptr [_lPlayerYVel]
    add ebp, ebx
    mov dword ptr [_lPlayerXVel], edi
    mov dword ptr [_lPlayerYVel], ebp
player_at_01db:
    mov ebx, dword ptr [_CONTROL_ButtonState1]
    shr ebx, 5
    mov ecx, dword ptr [_lPlayerXVel]
    mov dword ptr [esp + 0x18], ebx
    mov ebx, dword ptr [_lPlayerYVel]
    add ecx, eax
    sub ebx, edx
    test byte ptr [esp + 0x18], 1
    je player_at_0210
    mov dword ptr [_lPlayerXVel], ecx
    mov dword ptr [_lPlayerYVel], ebx
    {disp32} jmp player_at_0412
player_at_0210:
    mov esi, dword ptr [_CONTROL_ButtonState1]
    shr esi, 6
    mov dword ptr [esp + 0x18], esi
    test byte ptr [esp + 0x18], 1
    je player_at_0243
    mov ebp, dword ptr [_lPlayerXVel]
    sub ebp, eax
    mov eax, dword ptr [_lPlayerYVel]
    add eax, edx
    mov dword ptr [_lPlayerXVel], ebp
    mov dword ptr [_lPlayerYVel], eax
    {disp32} jmp player_at_0412
player_at_0243:
    mov esi, dword ptr [_CONTROL_ButtonState1]
    shr esi, 4
    mov dword ptr [esp + 0x18], esi
    mov esi, dword ptr [_CONTROL_ButtonState1]
    shr esi, 2
    mov dword ptr [esp + 0x1c], esi
    test byte ptr [esp + 0x18], 1
    {disp32} je player_at_0365
    test byte ptr [esp + 0x1c], 1
    je player_at_027b
    mov dword ptr [_lPlayerXVel], ecx
    mov dword ptr [_lPlayerYVel], ebx
player_at_027b:
    mov ebx, dword ptr [_CONTROL_ButtonState1]
    shr ebx, 3
    test bl, 1
    je player_at_02aa
    mov esi, dword ptr [_lPlayerXVel]
    mov edi, dword ptr [_lPlayerYVel]
    sub esi, eax
    add edi, edx
    mov dword ptr [_lPlayerXVel], esi
    mov dword ptr [_lPlayerYVel], edi
    {disp32} jmp player_at_0412
player_at_02aa:
    mov edx, dword ptr [_CONTROL_ButtonState1]
    mov ax, word ptr [_inita]
    shr edx, 7
    and ah, 7
    test dl, 1
    je player_at_0313
    cwde
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, dword ptr [esp + 0xc]
    sar eax, 3
    imul edx, eax
    mov ebx, dword ptr [_lPlayerXVel]
    sub ebx, edx
    movsx edx, word ptr [_inita]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    imul eax, edx
    mov ecx, dword ptr [_lPlayerYVel]
    add ecx, eax
    mov dword ptr [_lPlayerXVel], ebx
    mov dword ptr [_lPlayerYVel], ecx
    {disp32} jmp player_at_0412
player_at_0313:
    cwde
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, dword ptr [esp + 0xc]
    sar eax, 5
    imul edx, eax
    mov ebp, dword ptr [_lPlayerXVel]
    sub ebp, edx
    movsx edx, word ptr [_inita]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    imul eax, edx
    mov edx, dword ptr [_lPlayerYVel]
    add edx, eax
    mov dword ptr [_lPlayerXVel], ebp
    mov dword ptr [_lPlayerYVel], edx
    {disp32} jmp player_at_0412
player_at_0365:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    mov bh, byte ptr [esp + 0x1c]
    shr eax, 7
    test bh, 1
    je player_at_03b6
    mov edx, dword ptr [_nPlayerDAng]
    sub edx, 2
    mov dword ptr [_nPlayerDAng], edx
    test al, 1
    je player_at_03a1
    cmp edx, -0xc
    {disp32} jge player_at_0412
    {noimm8s} mov dword ptr [_nPlayerDAng], 0xfffffff4
    {disp32} jmp player_at_0412
player_at_03a1:
    cmp edx, -8
    {disp32} jge player_at_0412
    {noimm8s} mov dword ptr [_nPlayerDAng], 0xfffffff8
    jmp player_at_0412
player_at_03b6:
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 3
    test dl, 1
    je player_at_03f9
    mov ecx, dword ptr [_nPlayerDAng]
    add ecx, 2
    mov dword ptr [_nPlayerDAng], ecx
    test al, 1
    je player_at_03e8
    cmp ecx, 0xc
    jle player_at_0412
    {noimm8s} mov dword ptr [_nPlayerDAng], 0xc
    jmp player_at_0412
player_at_03e8:
    cmp ecx, 8
    jle player_at_0412
    {noimm8s} mov dword ptr [_nPlayerDAng], 8
    jmp player_at_0412
player_at_03f9:
    mov ebp, dword ptr [esp + 0xc]
    mov eax, dword ptr [_nPlayerDAng]
    add eax, ebp
    sar eax, 8
    test ebp, ebp
    jl player_at_040d
    jle player_at_0412
player_at_040d:
    mov dword ptr [_nPlayerDAng], eax
player_at_0412:
    mov edx, dword ptr [_nPlayerDAng]
    test edx, edx
    jge player_at_0431
    lea ebx, [edx + 1]
    mov dword ptr [_nPlayerDAng], ebx
    test ebx, ebx
    jle player_at_0431
    xor esi, esi
    mov dword ptr [_nPlayerDAng], esi
player_at_0431:
    mov edi, dword ptr [_nPlayerDAng]
    test edi, edi
    jle player_at_0450
    lea ebp, [edi - 1]
    mov dword ptr [_nPlayerDAng], ebp
    test ebp, ebp
    jge player_at_0450
    xor edx, edx
    mov dword ptr [_nPlayerDAng], edx
player_at_0450:
    mov edx, dword ptr [_lPlayerXVel]
    mov eax, dword ptr [_lPlayerXVel]
    sar edx, 5
    sar eax, 6
    mov ebx, dword ptr [_lPlayerXVel]
    add eax, edx
    mov edx, dword ptr [_lPlayerYVel]
    sub ebx, eax
    mov eax, dword ptr [_lPlayerYVel]
    sar edx, 5
    sar eax, 6
    mov ecx, dword ptr [_lPlayerYVel]
    add eax, edx
    sub ecx, eax
    mov dword ptr [_lPlayerXVel], ebx
    mov dword ptr [_lPlayerYVel], ecx
player_at_0492:
    add esp, 0x20
player_at_0495:
    pop ebp
player_at_0496:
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
player_at_0553:
    cwde
    cmp eax, -1
    {disp32} je player_at_0632
    mov bx, word ptr [eax*2 + _headspritesect]
player_at_0565:
    movsx eax, bx
    cmp eax, -1
    {disp32} je player_at_0632
    mov dx, word ptr [eax*2 + _nextspritesect]
    imul eax, eax, 0x2b
    mov di, word ptr [eax + _sprite + 35]
    mov dword ptr [esp + 0x20], edx
    movsx edx, di
    {noimm8s} cmp edx, 0x384
    {disp32} jl player_at_0629
    movsx ecx, word ptr [eax + _sprite + 12]
    {noimm8s} test ecx, 0xffff8000
    {disp32} jne player_at_0629
    mov esi, dword ptr [esp + 8]
    mov ecx, dword ptr [eax + _sprite]
    sub ecx, esi
    mov esi, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite + 8]
    sub eax, dword ptr [esp + 0xc]
    sub esi, dword ptr [esp + 4]
    {noimm8s} cmp eax, 0x1400
    jge player_at_0629
    {noimm8s} cmp eax, 0xffff9c00
    jle player_at_0629
    imul esi, esi
    mov eax, ecx
    imul eax, ecx
    add eax, esi
    call ksqrt_
    mov esi, dword ptr [esp]
    mov ecx, eax
    cmp eax, esi
    jge player_at_0629
    {noimm8s} cmp edx, 0x3b6
    je player_at_05ff
    {noimm8s} cmp edx, 0x3b5
    jne player_at_0608
player_at_05ff:
    movsx eax, word ptr [esp + 0x1c]
    test eax, eax
    jne player_at_0629
player_at_0608:
    movsx eax, di
    {noimm8s} cmp eax, 0x390
    je player_at_0619
    {noimm8s} cmp eax, 0x391
    jne player_at_0622
player_at_0619:
    movsx eax, word ptr [esp + 0x10]
    test eax, eax
    jne player_at_0629
player_at_0622:
    mov dword ptr [esp], ecx
    {disp8} mov word ptr [ebp], bx
player_at_0629:
    mov ebx, dword ptr [esp + 0x20]
    {disp32} jmp player_at_0565
player_at_0632:
    mov edx, dword ptr [esp + 0x18]
    dec edx
    movsx eax, dx
    mov dword ptr [esp + 0x18], edx
    cmp eax, -1
    jl player_at_0660
    mov ebx, dword ptr [esp + 0x14]
    movsx eax, word ptr [esp + 0x14]
    inc ebx
    shl eax, 5
    mov dword ptr [esp + 0x14], ebx
    mov ax, word ptr [eax + _wall + 10]
    {disp32} jmp player_at_0553
player_at_0660:
    add esp, 0x24
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
InitPlayer_:
    push edx
    {noimm8s} mov edx, 0xffffffff
    xor eax, eax
player_at_0671:
    add eax, 0x40
    mov word ptr [eax + _nPlayerPushSound + 6], dx
    {noimm8s} cmp eax, 0x200
    jne player_at_0671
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
    {noimm8s} mov edx, 0xffffffff
    mov eax, esi
    mov word ptr [esi*2 + _nPlayerItem], dx
    call ResetPlayerWeapons_
    mov word ptr [ecx + _PlayerList + 6], dx
    {noimm8s} mov eax, 3
    mov word ptr [ecx + _PlayerList + 62], dx
    xor edx, edx
    mov word ptr [esi*2 + _nPlayerLives], ax
    {noimm8s} mov eax, 6
    mov word ptr [esi*2 + _nPlayerClip], dx
    mov word ptr [ecx + _PlayerList + 50], dx
    mov edx, dword ptr [_nLocalPlayer]
    mov word ptr [esi*2 + _nPistolClip], ax
    cmp esi, edx
    jne player_at_0716
    xor ebx, ebx
    mov word ptr [_bMapMode], bx
player_at_0716:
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
    {disp32} jmp player_at_0496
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
    movsx ecx, ax
    mov ebx, ecx
    shl ebx, 6
    add ecx, ecx
    mov ax, word ptr [ebx + _PlayerList + 6]
    mov dx, word ptr [ecx + _nDoppleSprite]
    movsx esi, ax
    mov dword ptr [esp + 4], edx
    cmp esi, -1
    jle player_at_081a
    imul edx, esi, 0x2b
    movsx eax, word ptr [edx + _sprite + 31]
    call DoSubRunRec_
    movsx eax, word ptr [edx + _sprite + 37]
    dec eax
    call FreeRun_
    xor edx, edx
    mov eax, esi
    call changespritestat_
    {noimm8s} mov edx, 0xffffffff
    movsx eax, word ptr [ecx + _nPlayerFloorSprite]
    mov word ptr [ebx + _PlayerList + 6], dx
    cmp eax, -1
    jle player_at_07ed
    call mydeletesprite_
player_at_07ed:
    movsx edx, word ptr [esp + 4]
    cmp edx, -1
    jle player_at_081a
    imul ebx, edx, 0x2b
    movsx eax, word ptr [ebx + _sprite + 31]
    call DoSubRunRec_
    movsx eax, word ptr [ebx + _sprite + 37]
    dec eax
    call FreeRun_
    mov eax, edx
    call mydeletesprite_
player_at_081a:
    movsx eax, di
    {noimm8s} mov esi, OFFSET FLAT:_sPlayerSave
    shl eax, 4
    add esi, eax
    call GrabBody_
    mov ecx, eax
    mov dword ptr [esp + 0xc], eax
    movsx ebx, ax
    movsx edx, word ptr [esi + 0xc]
    mov eax, ebx
    call mychangespritesect_
    {noimm8s} mov edx, 0x64
    mov eax, ebx
    call changespritestat_
    test cx, cx
    jl player_at_0859
    {noimm8s} cmp ebx, 0x1000
    jl player_at_086f
player_at_0859:
    {noimm8s} mov ecx, 0x2aa
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 956
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 965
    xor eax, eax
    call __assert_
player_at_086f:
    movsx eax, word ptr [esp + 0xc]
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 0x64
    movsx eax, word ptr [eax + _sprite + 33]
    call insertsprite_
    mov edx, eax
    movsx eax, di
    mov word ptr [eax*2 + _nDoppleSprite], dx
    mov eax, edx
    mov dword ptr [esp + 0x10], eax
    test ax, ax
    jl player_at_08a8
    cwde
    {noimm8s} cmp eax, 0x1000
    jl player_at_08be
player_at_08a8:
    {noimm8s} mov ecx, 0x2b1
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 956
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 990
    xor eax, eax
    call __assert_
player_at_08be:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    {disp32} jle player_at_09cf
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
    jl player_at_0906
    xor ebx, ebx
    mov word ptr [_nCurStartSprite], bx
player_at_0906:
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
    mov dword ptr [esp + 8], eax
    test ax, ax
    jl player_at_095b
    cwde
    {noimm8s} cmp eax, 0x1000
    jl player_at_0971
player_at_095b:
    {noimm8s} mov ecx, 0x2c5
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 956
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1021
    xor eax, eax
    call __assert_
player_at_0971:
    movsx ebx, word ptr [esp + 0xc]
    imul ebx, ebx, 0x2b
    movsx edx, word ptr [esp + 8]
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
    jmp player_at_0a13
player_at_09cf:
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
    {noimm8s} mov dword ptr [esp + 8], 0xffffffff
player_at_0a13:
    movsx ebp, word ptr [esp + 0xc]
    imul ecx, ebp, 0x2b
    movsx eax, di
    mov edx, dword ptr [esp + 8]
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
    movsx edx, word ptr [esp + 0x10]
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
    xor bh, bh
    mov word ptr [edx + _PlayerList], ax
    mov word ptr [edx + _PlayerList + 2], bx
    mov eax, dword ptr [esp + 0xc]
    mov word ptr [edx + _PlayerList + 6], ax
    mov ax, word ptr [edx + _PlayerList + 12]
    mov word ptr [edx + _PlayerList + 8], cx
    test ax, ax
    jl player_at_0b97
    mov word ptr [edx + _PlayerList + 12], bx
player_at_0b97:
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
    jne player_at_0c28
    mov ax, word ptr [ecx + _PlayerList + 60]
    mov word ptr [ecx + _PlayerList + 50], ax
player_at_0c28:
    movsx eax, di
    mov edx, eax
    xor ebx, ebx
    shl edx, 6
    {noimm8s} mov ecx, 0x64
    mov word ptr [edx + _PlayerList + 60], bx
    movsx ebx, word ptr [_levelnum]
    mov word ptr [edx + _PlayerList + 14], cx
    cmp ebx, 0x14
    jle player_at_0c61
    xor esi, esi
    call ResetPlayerWeapons_
    mov word ptr [edx + _PlayerList + 22], si
    jmp player_at_0c66
player_at_0c61:
    call RestoreMinAmmo_
player_at_0c66:
    {noimm8s} mov eax, 0xffffffff
    {noimm8s} mov ebx, 0xffffc900
    movsx esi, di
    xor ecx, ecx
    mov word ptr [esi*2 + _nPlayerGrenade], ax
    mov word ptr [esi*2 + _eyelevel], bx
    mov word ptr [esi*2 + _dVertPan], cx
    mov word ptr [esi*2 + _nTemperature], cx
    xor ecx, ecx
    {noimm8s} mov eax, 3
    mov dword ptr [esi*4 + _nYDamage], ecx
    mov dword ptr [esi*4 + _nXDamage], ecx
    {noimm8s} mov ecx, 0x5c
    call RandomSize_
    mov word ptr [esi*2 + _nVertPan], cx
    mov word ptr [esi*2 + _nDestVertPan], cx
    movsx ecx, word ptr [esp + 0x10]
    imul ecx, ecx, 0x2b
    {noimm8s} mov ebx, 0x5a
    {noimm8s} add eax, 3
    mov word ptr [esi*2 + _nBreathTimer], bx
    mov ebx, esi
    mov word ptr [esi*2 + _nTauntTimer], ax
    mov ax, word ptr [ecx + _sprite + 37]
    {noimm8s} or ebx, 0xa0000
    dec eax
    mov edx, ebx
    cwde
    call AddRunRec_
    mov word ptr [ecx + _sprite + 31], ax
    movsx ecx, word ptr [esp + 0xc]
    imul ecx, ecx, 0x2b
    mov ax, word ptr [ecx + _sprite + 37]
    dec eax
    mov edx, ebx
    cwde
    call AddRunRec_
    mov word ptr [ecx + _sprite + 31], ax
    mov ecx, esi
    shl ecx, 6
    cmp word ptr [ecx + _PlayerList + 62], 0
    jge player_at_0d48
    movsx eax, word ptr [_NewRun]
    mov edx, ebx
    call AddRunRec_
    mov word ptr [ecx + _PlayerList + 62], ax
player_at_0d48:
    movsx edx, di
    mov eax, edx
    call BuildRa_
    mov esi, dword ptr [_nLocalPlayer]
    cmp edx, esi
    jne player_at_0d89
    mov eax, dword ptr [esp + 0xc]
    xor ebp, ebp
    xor edx, esi
    mov word ptr [_nLocalSpr], ax
    mov dword ptr [_nPlayerDAng], ebp
    call SetMagicFrame_
    call RestoreGreenPal_
    xor eax, eax
    mov word ptr [_bLockPan], dx
    mov word ptr [_bPlayerPan], ax
player_at_0d89:
    movsx ecx, di
    push ecx
    imul edx, ecx, 0xb
    {noimm8s} push OFFSET FLAT:__nullarea + 1056
    {noimm8s} add edx, OFFSET FLAT:_szPlayerName
    push edx
    {noimm8s} mov ebx, 0x20
    call sprintf_
    add esp, 0xc
    mov eax, edx
    mov ebp, ecx
    call strlen_
    mov word ptr [ecx*2 + _namelen], ax
    xor eax, eax
    shl ebp, 5
    mov dword ptr [ecx*4 + _totalvel], eax
    {noimm8s} mov eax, OFFSET FLAT:_sPlayerInput
    xor edx, edx
    add eax, ebp
    call memset_
    mov byte ptr [ebp + _sPlayerInput + 15], 0xff
    xor ebx, ebx
    xor edx, edx
    mov word ptr [ecx*2 + _nDeathType], bx
    mov ebx, dword ptr [_nLocalPlayer]
    mov dword ptr [ecx*4 + _nQuake], edx
    cmp ecx, ebx
    jne player_at_0dff
    xor eax, eax
    call SetHealthFrame_
player_at_0dff:
    add esp, 0x14
    {disp32} jmp player_at_0495
GrabPlayer_:
    push edx
    movsx eax, word ptr [_PlayerCount]
    cmp eax, 8
    jge player_at_0e28
    mov dx, word ptr [_PlayerCount]
    movsx eax, dx
    inc edx
    mov word ptr [_PlayerCount], dx
    pop edx
    ret
player_at_0e28:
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
    movsx edi, ax
    xor edx, edx
    mov eax, edi
    mov ebx, edi
    call FreeRa_
    shl ebx, 6
    mov cx, word ptr [edi*2 + _nPlayerGrenade]
    mov ax, word ptr [ebx + _PlayerList + 6]
    mov word ptr [ebx + _PlayerList], dx
    mov dword ptr [esp], eax
    test cx, cx
    jl player_at_0e83
    {noimm8s} push 0xffffd8f0
    mov eax, edi
    xor ecx, ecx
    xor ebx, ebx
    xor edx, edx
    call ThrowGrenade_
    {disp32} jmp player_at_0f34
player_at_0e83:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    {disp32} jle player_at_0f34
    mov ax, word ptr [ebx + _PlayerList + 50]
    test ax, ax
    {disp32} jle player_at_0f34
    movsx ebp, ax
    cmp ebp, 6
    {disp32} jg player_at_0f34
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
player_at_0f34:
    movsx edi, si
    mov eax, edi
    lea ebx, [edi + edi]
    {noimm8s} mov ecx, 0x5c
    call StopFiringWeapon_
    mov word ptr [ebx + _nVertPan], cx
    movsx ecx, word ptr [esp]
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
    jle player_at_0faa
    {noimm8s} mov word ptr [ebx + _nDeathType], 2
    jmp player_at_0fb5
player_at_0faa:
    mov eax, dword ptr [esp + 4]
    mov word ptr [ebx + _nDeathType], ax
player_at_0fb5:
    mov edi, dword ptr [esp + 4]
    add di, di
    mov dword ptr [esp + 4], edi
    jne player_at_0ff5
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    je player_at_0ff5
    movsx eax, si
    shl eax, 6
    {noimm8s} mov word ptr [eax + _PlayerList + 4], 0x10
    jmp player_at_1009
player_at_0ff5:
    movsx eax, si
    mov edx, dword ptr [esp + 4]
    shl eax, 6
    add edx, 0x11
    mov word ptr [eax + _PlayerList + 4], dx
player_at_1009:
    movsx eax, si
    mov ebx, eax
    shl ebx, 6
    xor ecx, ecx
    mov word ptr [ebx + _PlayerList + 2], cx
    movsx ebx, word ptr [ebx + _PlayerList + 6]
    imul ebx, ebx, 0x2b
    mov di, word ptr [ebx + _sprite + 12]
    {noimm8s} and edi, 0xfffffefe
    movsx edx, word ptr [_nTotalPlayers]
    mov word ptr [ebx + _sprite + 12], di
    cmp edx, 1
    jne player_at_1091
    lea ebx, [eax + eax]
    mov ax, word ptr [ebx + _nPlayerLives]
    test ax, ax
    jle player_at_1064
    dec eax
    imul eax, eax, 3
    {noimm8s} add eax, 7
    xor edx, edx
    cwde
    call BuildStatusAnim_
player_at_1064:
    cmp word ptr [_levelnum], 0
    jle player_at_1079
    movsx ebx, si
    dec word ptr [ebx*2 + _nPlayerLives]
player_at_1079:
    movsx ebx, si
    add ebx, ebx
    cmp word ptr [ebx + _nPlayerLives], 0
    jge player_at_1091
    xor eax, eax
    mov word ptr [ebx + _nPlayerLives], ax
player_at_1091:
    movsx edx, si
    xor ebx, ebx
    mov ecx, dword ptr [_nLocalPlayer]
    mov dword ptr [edx*4 + _totalvel], ebx
    cmp edx, ecx
    jne player_at_10ac
    call RefreshStatus_
player_at_10ac:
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
    jne player_at_10c4
    {noimm8s} mov ebx, 1
player_at_10c4:
    movsx eax, cx
    movsx esi, dx
    shl eax, 6
    mov ax, word ptr [eax + esi*2 + _PlayerList + 32]
    movsx esi, ax
    {noimm8s} cmp esi, 0x12c
    jl player_at_10eb
    test bx, bx
    jle player_at_10eb
    xor eax, eax
    pop edi
    pop esi
    pop ecx
    ret
player_at_10eb:
    add eax, ebx
    movsx ebx, ax
    {noimm8s} cmp ebx, 0x12c
    jle player_at_10fd
    {noimm8s} mov eax, 0x12c
player_at_10fd:
    movsx ebx, cx
    mov esi, ebx
    movsx edi, dx
    shl esi, 6
    mov word ptr [esi + edi*2 + _PlayerList + 32], ax
    cmp ebx, dword ptr [_nLocalPlayer]
    jne player_at_1127
    cmp dx, word ptr [_nCounterBullet]
    jne player_at_1127
    cwde
    call SetCounter_
player_at_1127:
    movsx eax, dx
    cmp eax, 1
    jne player_at_1147
    movsx eax, cx
    add eax, eax
    cmp word ptr [eax + _nPistolClip], 0
    jne player_at_1147
    {noimm8s} mov word ptr [eax + _nPistolClip], 6
player_at_1147:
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
    je player_at_119f
    {noimm8s} mov ecx, 0xd
    {noimm8s} mov esi, 0xa
    mov word ptr [eax + _PlayerList + 4], cx
    mov word ptr [eax + _PlayerList + 16], si
    jmp player_at_11b2
player_at_119f:
    {noimm8s} mov edx, 0x19
    mov word ptr [eax + _PlayerList + 4], si
    mov word ptr [eax + _PlayerList + 16], dx
player_at_11b2:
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
    pop edx
    ret
    {load} mov eax, eax
player_dispatch_1214:
    .long player_at_23ee
player_dispatch_1218:
    .long player_at_2462
player_dispatch_121c:
    .long player_at_2474
player_dispatch_1220:
    .long player_at_24b6
player_dispatch_1224:
    .long player_at_2423
player_dispatch_1228:
    .long player_at_2513
player_dispatch_122c:
    .long player_at_251d
player_dispatch_1230:
    .long player_at_254e
player_dispatch_1234:
    .long player_at_2555
player_dispatch_1238:
    .long player_at_2423
player_dispatch_123c:
    .long player_at_2423
player_dispatch_1240:
    .long player_at_2660
player_dispatch_1244:
    .long player_at_26c4
player_dispatch_1248:
    .long player_at_26c8
player_dispatch_124c:
    .long player_at_26cf
player_dispatch_1250:
    .long player_at_26d6
player_dispatch_1254:
    .long player_at_26dd
player_dispatch_1258:
    .long player_at_26e4
player_dispatch_125c:
    .long player_at_2423
player_dispatch_1260:
    .long player_at_2702
player_dispatch_1264:
    .long player_at_2762
player_dispatch_1268:
    .long player_at_24b6
player_dispatch_126c:
    .long player_at_2770
player_dispatch_1270:
    .long player_at_2781
player_dispatch_1274:
    .long player_at_2795
player_dispatch_1278:
    .long player_at_2423
player_dispatch_127c:
    .long player_at_27a9
player_dispatch_1280:
    .long player_at_27b5
player_dispatch_1284:
    .long player_at_2423
player_dispatch_1288:
    .long player_at_2423
player_dispatch_128c:
    .long player_at_2423
player_dispatch_1290:
    .long player_at_28d1
player_dispatch_1294:
    .long player_at_28e0
player_dispatch_1298:
    .long player_at_2423
player_dispatch_129c:
    .long player_at_2423
player_dispatch_12a0:
    .long player_at_2423
player_dispatch_12a4:
    .long player_at_2423
player_dispatch_12a8:
    .long player_at_2423
player_dispatch_12ac:
    .long player_at_2423
player_dispatch_12b0:
    .long player_at_28ea
player_dispatch_12b4:
    .long player_at_28ee
player_dispatch_12b8:
    .long player_at_28f5
player_dispatch_12bc:
    .long player_at_28fc
player_dispatch_12c0:
    .long player_at_2994
player_dispatch_12c4:
    .long player_at_29ac
player_dispatch_12c8:
    .long player_at_2423
player_dispatch_12cc:
    .long player_at_2770
player_dispatch_12d0:
    .long player_at_2781
player_dispatch_12d4:
    .long player_at_2795
player_dispatch_12d8:
    .long player_at_24b6
player_dispatch_12dc:
    .long player_at_27a9
player_dispatch_12e0:
    .long player_at_27b5
player_dispatch_12e4:
    .long player_at_2423
player_dispatch_12e8:
    .long player_at_2a13
player_dispatch_12ec:
    .long player_at_2a76
FuncPlayer_:
    push ecx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x14c
    push eax
    push edx
    movsx edi, bx
    xor edx, edx
    mov di, word ptr [edi*8 + _RunData]
    mov dword ptr [esp + 0x104], edx
    test di, di
    jl player_at_131d
    movsx eax, di
    cmp eax, 8
    jl player_at_1333
player_at_131d:
    {noimm8s} mov ecx, 0x466
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 956
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1062
    xor eax, eax
    call __assert_
player_at_1333:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 10]
    cmp edx, -1
    {disp32} je player_at_37c0
    mov cx, word ptr [ebx*2 + _nDoppleSprite]
    movsx ebp, cx
    imul ebp, ebp, 0x2b
    mov dx, word ptr [eax + _PlayerList + 6]
    mov dword ptr [esp + 0x150], edx
    movsx edx, dx
    imul esi, edx, 0x2b
    mov dword ptr [esp + 0x138], ecx
    mov cx, word ptr [eax + _PlayerList + 4]
    mov dword ptr [esp + 0x124], ecx
    mov dword ptr [esp + 0x128], ecx
    mov ecx, dword ptr [esp + 4]
    {noimm8s} and ecx, 0x7f0000
    {noimm8s} add ebp, OFFSET FLAT:_sprite
    {noimm8s} add esi, OFFSET FLAT:_sprite
    {noimm8s} cmp ecx, 0x80000
    jb player_at_13db
    mov ebx, dword ptr [esp + 4]
    mov dword ptr [esp + 0x10c], ebx
    {disp32} jbe player_at_359c
    {noimm8s} cmp ecx, 0x90000
    {disp32} jb player_at_37c0
    {disp32} jbe player_at_377e
    {noimm8s} cmp ecx, 0xa0000
    {disp32} je player_at_356d
    {disp32} jmp player_at_37c0
player_at_13db:
    {noimm8s} cmp ecx, 0x20000
    {disp32} jne player_at_37c0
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
    jle player_at_1420
    mov eax, ebx
    call UseItem_
    mov byte ptr [ecx + _sPlayerInput + 15], 0xff
player_at_1420:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 2]
    mov dword ptr [esp + 0x84], edx
    movsx edx, word ptr [esp + 0x124]
    movsx edx, word ptr [edx*2 + _nHeightTemplate]
    movsx eax, word ptr [eax + _PlayerList + 16]
    movsx edx, word ptr [edx*4 + _ActionSeq]
    mov ebx, dword ptr [esp + 0x84]
    call GetSeqPicnum_
    mov word ptr [esi + 0x15], ax
    mov word ptr [ebp + 0x15], ax
    lea eax, [ecx + ecx]
    mov dx, word ptr [eax + _nPlayerTorch]
    test dx, dx
    jle player_at_14bd
    mov ebx, edx
    dec bx
    mov word ptr [eax + _nPlayerTorch], bx
    jne player_at_1490
    mov eax, ecx
    xor edx, edx
    call SetTorch_
    jmp player_at_14bd
player_at_1490:
    cmp ecx, dword ptr [_nLocalPlayer]
    je player_at_14bd
    {noimm8s} mov word ptr [_nFlashDepth], 5
    push 0
    mov ecx, dword ptr [esi + 8]
    mov ebx, dword ptr [esi + 4]
    mov edx, dword ptr [esi]
    movsx eax, word ptr [esi + 0x21]
    call AddFlash_
    {noimm8s} mov word ptr [_nFlashDepth], 2
player_at_14bd:
    movsx eax, di
    add eax, eax
    mov dx, word ptr [eax + _nPlayerDouble]
    test dx, dx
    jle player_at_14ec
    mov ebx, edx
    dec ebx
    mov word ptr [eax + _nPlayerDouble], bx
    movsx eax, bx
    {noimm8s} cmp eax, 0x96
    jne player_at_14ec
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1092
    call PlayAlert_
player_at_14ec:
    movsx eax, di
    add eax, eax
    mov cx, word ptr [eax + _nPlayerInvisible]
    test cx, cx
    jle player_at_153a
    mov edx, ecx
    dec dx
    mov word ptr [eax + _nPlayerInvisible], dx
    jne player_at_1526
    and byte ptr [esi + 0xd], 0x7f
    movsx eax, word ptr [eax + _nPlayerFloorSprite]
    cmp eax, -1
    jle player_at_153a
    imul eax, eax, 0x2b
    and byte ptr [eax + _sprite + 13], 0x7f
    jmp player_at_153a
player_at_1526:
    movsx eax, dx
    {noimm8s} cmp eax, 0x96
    jne player_at_153a
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1124
    call PlayAlert_
player_at_153a:
    movsx eax, di
    shl eax, 6
    mov cx, word ptr [eax + _PlayerList + 12]
    test cx, cx
    jle player_at_156a
    mov edx, ecx
    dec edx
    mov word ptr [eax + _PlayerList + 12], dx
    movsx eax, dx
    {noimm8s} cmp eax, 0x96
    jne player_at_156a
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1156
    call PlayAlert_
player_at_156a:
    movsx eax, di
    shl eax, 2
    mov edx, dword ptr [eax + _nQuake]
    test edx, edx
    je player_at_159e
    neg edx
    mov dword ptr [eax + _nQuake], edx
    test edx, edx
    jle player_at_159e
    lea ecx, [edx - 0x200]
    mov dword ptr [eax + _nQuake], ecx
    test ecx, ecx
    jge player_at_159e
    xor ebx, ebx
    mov dword ptr [eax + _nQuake], ebx
player_at_159e:
    movsx eax, di
    shl eax, 5
    mov ax, word ptr [eax + _sPlayerInput + 8]
    mov bx, word ptr [esi + 0x17]
    shl eax, 2
    add eax, ebx
    and ah, 7
    movsx edx, word ptr [esp + 0x150]
    mov word ptr [esi + 0x17], ax
    mov eax, edx
    mov bx, word ptr [esi + 0x1d]
    call Gravity_
    movsx eax, word ptr [esi + 0x1d]
    {noimm8s} cmp eax, 0x1964
    jl player_at_15f0
    movsx eax, bx
    {noimm8s} cmp eax, 0x1964
    jge player_at_15f0
    xor eax, eax
    mov ax, word ptr [_StaticSound + 34]
    call D3PlayFX_
player_at_15f0:
    mov ax, word ptr [esi + 0x21]
    mov dword ptr [esp + 0x120], eax
    movsx eax, di
    movsx edx, word ptr [eax*2 + _nPlayerViewSect]
    mov dx, word ptr [edx*2 + _SectFlag]
    mov dword ptr [esp + 0xec], edx
    mov edx, dword ptr [esi]
    mov dword ptr [esp + 0x88], edx
    mov edx, dword ptr [esi + 4]
    shl eax, 5
    mov dword ptr [esp + 0xc8], edx
    mov edx, dword ptr [eax + _sPlayerInput]
    mov eax, dword ptr [eax + _sPlayerInput + 4]
    shl eax, 2
    shl edx, 2
    sar eax, 2
    sar edx, 2
    mov dword ptr [esp + 0xdc], eax
    movsx eax, word ptr [esi + 0x1d]
    mov dword ptr [esp + 0x90], edx
    mov edx, eax
    shl edx, 2
    sar edx, 2
    mov dword ptr [esp + 0xbc], edx
    {noimm8s} cmp eax, 0x2000
    jle player_at_1671
    {noimm8s} mov word ptr [esi + 0x1d], 0x2000
player_at_1671:
    movsx eax, di
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 8], 0
    je player_at_16af
    mov eax, dword ptr [esp + 0x90]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [esp + 0x90], eax
    mov eax, dword ptr [esp + 0xdc]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [esp + 0xdc], eax
player_at_16af:
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0xc4], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [esp + 0xd0], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [esp + 0x80], eax
    mov ax, word ptr [esi + 0x21]
    mov dword ptr [esp + 0x114], eax
    mov eax, dword ptr [esp + 0xec]
    xor al, al
    and ah, 0x20
    cwde
    test eax, eax
    {noimm8s} mov dword ptr [esp + 0x8c], 0xffffec00
    mov ax, word ptr [esi + 0x1d]
    mov dword ptr [esp + 0x130], eax
    cmp word ptr [_bSlipMode], 0
    je player_at_175a
    mov eax, dword ptr [esp + 0x90]
    mov edx, dword ptr [esi]
    xor ecx, ecx
    mov ebx, dword ptr [esi + 4]
    mov dword ptr [esp + 0xd4], ecx
    sar eax, 0xe
    mov ecx, dword ptr [esi + 8]
    add edx, eax
    mov eax, dword ptr [esp + 0xdc]
    mov dword ptr [esi], edx
    sar eax, 0xe
    mov edx, dword ptr [esi]
    add ebx, eax
    movsx eax, word ptr [esp + 0x150]
    mov dword ptr [esi + 4], ebx
    call setsprite_
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov dword ptr [esi + 8], eax
    jmp player_at_17b9
player_at_175a:
    push 0
    mov edx, dword ptr [esp + 0x90]
    push edx
    movsx eax, word ptr [esp + 0x158]
    mov ecx, dword ptr [esp + 0xc4]
    {noimm8s} push 0x1400
    mov ebx, dword ptr [esp + 0xe8]
    mov edx, dword ptr [esp + 0x9c]
    call movesprite_
    push 0
    mov ebx, dword ptr [esp + 0x90]
    mov dword ptr [esp + 0xd8], eax
    lea ecx, [esi + 0x21]
    push ebx
    movsx eax, byte ptr [esi + 0x10]
    {noimm8s} push 0x1400
    lea ebx, [esi + 8]
    shl eax, 2
    lea edx, [esi + 4]
    push eax
    mov eax, esi
    call pushmove_
player_at_17b9:
    movsx ebx, word ptr [esi + 0x21]
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [esi]
    call inside_
    test eax, eax
    jne player_at_1807
    movsx edx, word ptr [esp + 0x114]
    movsx eax, word ptr [esp + 0x150]
    call mychangespritesect_
    mov eax, dword ptr [esp + 0xc4]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0xd0]
    mov dx, word ptr [esi + 0x1d]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 0x130]
    cmp ax, dx
    jge player_at_1807
    mov word ptr [esi + 0x1d], ax
player_at_1807:
    mov ax, word ptr [_bTouchFloor]
    mov dword ptr [esp + 0x144], eax
    movsx eax, word ptr [esi + 0x21]
    mov bx, word ptr [eax*2 + _SectFlag]
    mov eax, ebx
    xor al, bl
    and ah, 0x20
    mov dword ptr [esp + 0x100], eax
    test ax, ax
    je player_at_1864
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
player_at_1864:
    movsx eax, bx
    test ah, 0x80
    {disp32} je player_at_193c
    cmp word ptr [esp + 0x144], 0
    {disp32} je player_at_193c
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jle player_at_1895
    call FinishLevel_
    {disp32} jmp player_at_37c0
player_at_1895:
    movsx eax, word ptr [esp + 0x150]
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
    {disp32} jge player_at_37c0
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
    jne player_at_192b
    mov esi, ebx
    add esi, 0x2e
    mov word ptr [eax + _nDestVertPan], si
    {disp32} jmp player_at_37c0
player_at_192b:
    mov ecx, ebx
    add ecx, 0xb
    mov word ptr [eax + _nDestVertPan], cx
    {disp32} jmp player_at_37c0
player_at_193c:
    {noimm8s} test dword ptr [esp + 0xd4], 0x3c000
    {disp32} je player_at_1c16
    cmp word ptr [esp + 0x144], 0
    {disp32} je player_at_1a58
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
    mov dword ptr [ebx*4 + _nYDamage], eax
    cmp ebx, dword ptr [_nLocalPlayer]
    jne player_at_19b4
    movsx eax, word ptr [esp + 0x130]
    test eax, eax
    jns player_at_19a3
    neg eax
player_at_19a3:
    {noimm8s} cmp eax, 0x200
    jle player_at_19b4
    {noimm8s} mov word ptr [ebx*2 + _nDestVertPan], 0x5c
player_at_19b4:
    movsx eax, word ptr [esp + 0x130]
    {noimm8s} cmp eax, 0x1964
    {disp32} jl player_at_1a58
    movsx ecx, word ptr [esp + 0x150]
    {noimm8s} sub eax, 0x1964
    mov dx, word ptr [esi + 0x19]
    mov bx, word ptr [esi + 0x1b]
    sar dx, 2
    sar bx, 2
    mov word ptr [esi + 0x19], dx
    sar eax, 7
    mov word ptr [esi + 0x1b], bx
    lea ebx, [eax + 0xa]
    {noimm8s} mov edx, 0xffffffff
    mov eax, ecx
    call DamageEnemy_
    movsx eax, di
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    jg player_at_1a43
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
    jmp player_at_1a58
player_at_1a43:
    mov ax, word ptr [_StaticSound + 54]
    or ah, 0x20
    {noimm8s} and eax, 0xffff
    mov edx, ecx
    call D3PlayFX_
player_at_1a58:
    mov eax, dword ptr [esp + 0xd4]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x4000
    {disp32} jb player_at_1c16
    jbe player_at_1a7d
    {noimm8s} cmp eax, 0x8000
    je player_at_1a89
    {disp32} jmp player_at_1c16
player_at_1a7d:
    mov ebx, dword ptr [esp + 0xd4]
    and bh, 0x3f
    jmp player_at_1aa0
player_at_1a89:
    mov ebx, dword ptr [esp + 0xd4]
    {noimm8s} and ebx, 0x3fff
    shl ebx, 5
    mov bx, word ptr [ebx + _wall + 10]
player_at_1aa0:
    test bx, bx
    {disp32} jl player_at_1c16
    movsx eax, bx
    mov dword ptr [esp + 0xa4], eax
    mov edx, eax
    shl eax, 3
    add eax, edx
    movsx eax, word ptr [edx + eax*4 + _sector + 33]
    cmp eax, 0x2d
    {disp32} jne player_at_1c16
    cmp word ptr [esp + 0x144], 0
    {disp32} je player_at_1c16
    mov eax, dword ptr [esp + 0xd4]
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
    jns player_at_1b04
    neg eax
player_at_1b04:
    {noimm8s} cmp eax, 0x100
    {disp32} jg player_at_1c16
    movsx edx, di
    lea eax, [edx + edx]
    mov dword ptr [esp + 0xcc], eax
    shl edx, 5
    mov word ptr [eax + _nPlayerPushSect], bx
    mov eax, dword ptr [edx + _sPlayerInput]
    mov dword ptr [esp + 0x74], eax
    mov eax, dword ptr [edx + _sPlayerInput + 4]
    lea ecx, [esp + 0x70]
    mov dword ptr [esp + 0x70], eax
    mov edx, eax
    mov eax, dword ptr [esp + 0x74]
    lea ebx, [esp + 0x74]
    call GetMyAngle_
    movsx edx, ax
    mov eax, dword ptr [esp + 0xa4]
    call MoveSector_
    mov eax, dword ptr [esp + 0xcc]
    movsx eax, word ptr [eax + _nPlayerPushSound]
    cmp eax, -1
    jle player_at_1ba3
    mov eax, dword ptr [esp + 0xc4]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0xd0]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 0x80]
    movsx edx, word ptr [esp + 0x114]
    mov dword ptr [esi + 8], eax
    movsx eax, word ptr [esp + 0x150]
    call mychangespritesect_
    jmp player_at_1be6
player_at_1ba3:
    mov eax, dword ptr [esp + 0xcc]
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
player_at_1be6:
    push 0
    mov edx, dword ptr [esp + 0x90]
    push edx
    movsx eax, word ptr [esp + 0x158]
    mov ecx, dword ptr [esp + 0xc4]
    {noimm8s} push 0x1400
    mov ebx, dword ptr [esp + 0x7c]
    mov edx, dword ptr [esp + 0x80]
    call movesprite_
    jmp player_at_1c5e
player_at_1c16:
    movsx edx, di
    add edx, edx
    movsx eax, word ptr [edx + _nPlayerPushSound]
    cmp eax, -1
    jle player_at_1c5e
    movsx edx, word ptr [edx + _nPlayerPushSect]
    cmp edx, -1
    jle player_at_1c51
    mov eax, edx
    shl eax, 3
    add eax, edx
    movsx eax, word ptr [edx + eax*4 + _sector + 35]
    shl eax, 4
    movsx eax, word ptr [eax + _sBlockInfo + 12]
    call StopSpriteSound_
player_at_1c51:
    movsx eax, di
    {noimm8s} mov word ptr [eax*2 + _nPlayerPushSound], 0xffff
player_at_1c5e:
    cmp word ptr [_bPlayerPan], 0
    jne player_at_1cb2
    cmp word ptr [_bLockPan], 0
    jne player_at_1cb2
    mov edx, dword ptr [esp + 0x80]
    mov ebx, dword ptr [esi + 8]
    sub edx, ebx
    mov eax, edx
    sar edx, 0x1f
    shl edx, 5
    {load} sbb eax, edx
    sar eax, 5
    add eax, 0x5c
    test ax, ax
    jge player_at_1c97
    xor eax, eax
    jmp player_at_1ca7
player_at_1c97:
    movsx edx, ax
    {noimm8s} cmp edx, 0xb7
    jle player_at_1ca7
    {noimm8s} mov eax, 0xb7
player_at_1ca7:
    movsx edx, di
    mov word ptr [edx*2 + _nDestVertPan], ax
player_at_1cb2:
    mov ecx, dword ptr [esp + 0x88]
    mov eax, dword ptr [esi]
    mov edx, dword ptr [esp + 0xc8]
    sub ecx, eax
    mov eax, dword ptr [esi + 4]
    sub edx, eax
    mov dword ptr [esp + 0xc8], edx
    mov edx, ecx
    imul edx, ecx
    mov eax, dword ptr [esp + 0xc8]
    imul eax, eax
    add eax, edx
    mov dword ptr [esp + 0x88], ecx
    call ksqrt_
    movsx edx, di
    mov ebx, eax
    mov eax, edx
    mov dword ptr [edx*4 + _totalvel], ebx
    movsx ecx, word ptr [edx*2 + _eyelevel]
    mov bx, word ptr [esi + 0x21]
    mov edx, dword ptr [esi + 8]
    mov dword ptr [esp + 0x12c], ebx
    add ecx, edx
    add ecx, dword ptr [eax*4 + _nQuake]
player_at_1d1a:
    movsx eax, word ptr [esp + 0x12c]
    imul edx, eax, 0x25
    cmp ecx, dword ptr [edx + _sector + 12]
    jge player_at_1d49
    shl eax, 2
    cmp dword ptr [eax + _SectAbove], -1
    jle player_at_1d49
    mov ax, word ptr [eax + _SectAbove]
    mov dword ptr [esp + 0x12c], eax
    jmp player_at_1d1a
player_at_1d49:
    cmp word ptr [esp + 0x100], 0
    {disp32} je player_at_1e82
    mov eax, dword ptr [esp + 0x12c]
    mov dx, word ptr [esi + 0x21]
    cmp ax, dx
    {disp32} je player_at_1e82
    mov eax, dword ptr [esp + 0xd4]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jne player_at_1e82
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0xb4], eax
    mov eax, dword ptr [esi + 4]
    movsx ebx, word ptr [esp + 0x12c]
    mov dword ptr [esp + 0xb0], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [esp + 0x148], edx
    mov dword ptr [esp + 0xb8], eax
    movsx eax, word ptr [esp + 0x150]
    mov edx, ebx
    mov dword ptr [esp + 0xd8], eax
    call mychangespritesect_
    mov eax, dword ptr [esp + 0xc4]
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
    mov ebx, dword ptr [esp + 0x98]
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov edx, dword ptr [esp + 0x9c]
    add eax, ebx
    mov ebx, dword ptr [esp + 0xe8]
    mov dword ptr [esp + 0xb8], eax
    mov dword ptr [esi + 8], eax
    mov eax, dword ptr [esp + 0xe4]
    call movesprite_
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    jne player_at_1e5f
    movsx edx, word ptr [esp + 0x148]
    mov eax, dword ptr [esp + 0xd8]
    call mychangespritesect_
    mov eax, dword ptr [esp + 0xb4]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0xb0]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 0xb8]
    mov dword ptr [esi + 8], eax
    jmp player_at_1e82
player_at_1e5f:
    mov eax, dword ptr [esp + 0xac]
    {noimm8s} sub eax, 0x100
    mov dword ptr [esi + 8], eax
    xor eax, eax
    mov edx, dword ptr [esp + 0xd8]
    mov ax, word ptr [_StaticSound + 84]
    call D3PlayFX_
player_at_1e82:
    movsx edx, di
    mov ebx, dword ptr [esp + 0x12c]
    mov word ptr [edx*2 + _nPlayerViewSect], bx
    mov ecx, dword ptr [esp + 0xc4]
    mov ebx, dword ptr [esi]
    sub ebx, ecx
    mov dword ptr [edx*4 + _nPlayerDX], ebx
    mov ecx, dword ptr [esp + 0xd0]
    mov ebx, dword ptr [esi + 4]
    sub ebx, ecx
    movsx eax, word ptr [esp + 0x12c]
    mov dword ptr [edx*4 + _nPlayerDY], ebx
    mov bx, word ptr [eax*2 + _SectFlag]
    mov eax, edx
    xor bl, bl
    shl eax, 5
    and bh, 0x20
    mov ax, word ptr [eax + _sPlayerInput + 10]
    {noimm8s} and eax, 0xffff
    mov dword ptr [esp + 0xa0], eax
    mov eax, edx
    mov cl, byte ptr [esp + 0xa0]
    shl eax, 6
    test cl, 0x40
    je player_at_1f4a
    cmp word ptr [eax + _PlayerList + 12], 0
    jge player_at_1f11
    xor edx, edx
    mov word ptr [eax + _PlayerList + 12], dx
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1189
    jmp player_at_1f1f
player_at_1f11:
    {noimm8s} mov word ptr [eax + _PlayerList + 12], 0xffff
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1193
player_at_1f1f:
    movsx edx, di
    push edx
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 1196
    lea eax, [esp + 0x14]
    push eax
    call sprintf_
    add esp, 0x10
    lea eax, [esp + 8]
    push eax
    {noimm8s} push 0x96
    call StatusMessage_
    add esp, 8
    jmp player_at_1fad
player_at_1f4a:
    test cl, 0x20
    je player_at_1f5e
    mov eax, edx
    call FillWeapons_
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 1224
    jmp player_at_1fa0
player_at_1f5e:
    test cl, 0x80
    je player_at_1f89
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 1257
    {noimm8s} mov ecx, 0xffff
    {noimm8s} push 0x96
    mov word ptr [eax + _PlayerList + 20], cx
    call StatusMessage_
    add esp, 0xc
    call RefreshStatus_
    jmp player_at_1fad
player_at_1f89:
    test byte ptr [esp + 0xa1], 1
    je player_at_1fad
    mov eax, edx
    call FillItems_
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 1280
player_at_1fa0:
    {noimm8s} push 0x96
    call StatusMessage_
    add esp, 0xc
player_at_1fad:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jle player_at_3121
    mov cx, word ptr [eax + _PlayerList + 18]
    test cx, cx
    jle player_at_1fed
    mov edx, ecx
    dec edx
    mov word ptr [eax + _PlayerList + 18], dx
    movsx eax, dx
    {noimm8s} cmp eax, 0x96
    jne player_at_1fed
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 1311
    call PlayAlert_
player_at_1fed:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 12], 0
    {disp32} jne player_at_2137
    lea edx, [ecx + ecx]
    dec word ptr [edx + _nBreathTimer]
    cmp word ptr [edx + _nBreathTimer], 0
    {disp32} jg player_at_2137
    {noimm8s} mov word ptr [edx + _nBreathTimer], 0x5a
    test bx, bx
    {disp32} je player_at_211a
    cmp word ptr [eax + _PlayerList + 18], 0
    jle player_at_2082
    cmp ecx, dword ptr [_nLocalPlayer]
    jne player_at_204b
    {noimm8s} mov eax, 0x84
    xor edx, edx
    call BuildStatusAnim_
player_at_204b:
    xor eax, eax
    mov word ptr [_airpages], ax
    mov ax, word ptr [_StaticSound + 60]
    movsx edx, word ptr [esp + 0x150]
    or ah, 0x10
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    movsx eax, di
    shl eax, 6
    {noimm8s} mov word ptr [eax + _PlayerList + 14], 0x64
    {disp32} jmp player_at_210b
player_at_2082:
    mov dx, word ptr [eax + _PlayerList + 14]
    sub edx, 0x19
    mov word ptr [eax + _PlayerList + 14], dx
    test dx, dx
    jle player_at_20aa
    xor eax, eax
    movsx edx, word ptr [esp + 0x150]
    mov ax, word ptr [_StaticSound + 50]
    jmp player_at_2106
player_at_20aa:
    shl edx, 2
    add word ptr [eax + _PlayerList], dx
    cmp word ptr [eax + _PlayerList], 0
    jg player_at_20d0
    xor edx, edx
    mov word ptr [eax + _PlayerList], dx
    mov eax, ecx
    xor edx, edx
    call StartDeathSeq_
player_at_20d0:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    jne player_at_20e7
    {noimm8s} mov eax, 0xffffffff
    call SetHealthFrame_
player_at_20e7:
    movsx eax, di
    shl eax, 6
    xor ecx, ecx
    mov word ptr [eax + _PlayerList + 14], cx
    xor eax, eax
    movsx edx, word ptr [esp + 0x150]
    mov ax, word ptr [_StaticSound + 38]
player_at_2106:
    call D3PlayFX_
player_at_210b:
    movsx eax, di
    call DoBubbles_
    call SetAirFrame_
    jmp player_at_2137
player_at_211a:
    cmp ecx, dword ptr [_nLocalPlayer]
    jne player_at_212e
    {noimm8s} mov eax, 0x84
    xor edx, edx
    call BuildStatusAnim_
player_at_212e:
    xor ecx, ecx
    mov word ptr [_airpages], cx
player_at_2137:
    test bx, bx
    je player_at_2167
    movsx ebx, di
    lea eax, [ebx + ebx]
    cmp word ptr [eax + _nPlayerTorch], 0
    {disp32} jle player_at_2263
    xor ecx, ecx
    xor edx, edx
    mov word ptr [eax + _nPlayerTorch], cx
    mov eax, ebx
    call SetTorch_
    {disp32} jmp player_at_2263
player_at_2167:
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 0x19
    jle player_at_21c5
    movsx ebx, word ptr [esi + 0x21]
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    add eax, ebx
    mov edx, dword ptr [esi + 8]
    cmp edx, dword ptr [eax + _sector + 16]
    jle player_at_21c5
    cmp dword ptr [ebx*4 + _SectDepth], 0
    je player_at_21c5
    lea eax, [ebx + ebx]
    cmp word ptr [eax + _SectSpeed], 0
    jne player_at_21c5
    cmp word ptr [eax + _SectDamage], 0
    jne player_at_21c5
    xor eax, eax
    movsx edx, word ptr [esp + 0x150]
    mov ax, word ptr [_StaticSound + 84]
    call D3PlayFX_
player_at_21c5:
    mov eax, dword ptr [esp + 0xec]
    xor al, al
    and ah, 0x20
    cwde
    test eax, eax
    je player_at_220a
    movsx eax, di
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 14]
    cmp eax, 0x32
    jge player_at_21fd
    xor eax, eax
    movsx edx, word ptr [esp + 0x150]
    mov ax, word ptr [_StaticSound + 28]
    call D3PlayFX_
player_at_21fd:
    movsx eax, di
    {noimm8s} mov word ptr [eax*2 + _nBreathTimer], 1
player_at_220a:
    movsx edx, di
    lea eax, [edx + edx]
    mov bx, word ptr [eax + _nBreathTimer]
    dec ebx
    mov word ptr [eax + _nBreathTimer], bx
    test bx, bx
    jg player_at_2243
    {noimm8s} mov word ptr [eax + _nBreathTimer], 0x5a
    mov ebx, dword ptr [_nLocalPlayer]
    cmp edx, ebx
    jne player_at_2243
    {noimm8s} mov eax, 0x84
    xor edx, ebx
    call BuildStatusAnim_
player_at_2243:
    movsx eax, di
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 14]
    cmp edx, 0x64
    jge player_at_2263
    {noimm8s} mov word ptr [eax + _PlayerList + 14], 0x64
    call SetAirFrame_
player_at_2263:
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jle player_at_22c0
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
    je player_at_22ab
    movsx edx, bx
    movsx eax, word ptr [eax + _nPlayerFloorSprite]
    call mychangespritesect_
player_at_22ab:
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov dword ptr [ecx + 8], eax
player_at_22c0:
    movsx eax, di
    shl eax, 6
    xor ecx, ecx
    movsx eax, word ptr [eax + _PlayerList]
    mov word ptr [esp + 0x13c], cx
    {noimm8s} cmp eax, 0x320
    jl player_at_22e8
    {noimm8s} mov word ptr [esp + 0x13c], 2
player_at_22e8:
    movsx eax, di
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 22]
    {noimm8s} cmp eax, 0x3e8
    jl player_at_2304
    or byte ptr [esp + 0x13c], 1
player_at_2304:
    push 2
    {noimm8s} push 0x400
    lea eax, [esp + 0x74]
    push eax
    lea eax, [esp + 0xec]
    push eax
    lea eax, [esp + 0xf4]
    push eax
    lea eax, [esp + 0x12c]
    movsx ecx, word ptr [esi + 0x21]
    push eax
    movsx eax, word ptr [esi + 0x17]
    mov ebx, dword ptr [esi + 8]
    push eax
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [esi]
    call neartag_
    {noimm8s} push 0x300
    movsx eax, word ptr [esp + 0x140]
    movsx ecx, word ptr [esi + 0x21]
    push eax
    lea eax, [esp + 0xf0]
    mov ebx, dword ptr [esi + 8]
    push eax
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [esi]
    call feebtag_
    mov edx, dword ptr [esp + 0xe8]
    test dx, dx
    {disp32} jl player_at_2b4f
    movsx ecx, dx
    imul eax, ecx, 0x2b
    movsx edx, word ptr [eax + _sprite + 35]
    {noimm8s} cmp edx, 0x384
    {disp32} jl player_at_2b4f
    {noimm8s} mov ebx, 0x10
    xor edx, edx
    mov dword ptr [esp + 0xf0], ebx
    mov dword ptr [esp + 0xf8], edx
    mov dx, word ptr [eax + _sprite + 35]
    {noimm8s} mov ebx, 9
    {noimm8s} sub edx, 0x384
    mov dword ptr [esp + 0x14c], ebx
    mov dword ptr [esp + 0x108], edx
    sub edx, 6
    {noimm8s} mov ebx, 0xffffffff
    mov dword ptr [esp + 0x11c], edx
    cmp dx, 0x36
    {disp32} ja player_at_2423
    xor edx, edx
    mov dx, word ptr [esp + 0x11c]
    jmp dword ptr cs:[edx*4 + player_dispatch_1214]
player_at_23ee:
    movsx eax, word ptr [esp + 0xe8]
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 1
player_at_23fe:
    movsx ebx, word ptr [eax + _sprite + 39]
player_at_2405:
    movsx eax, di
    call AddAmmo_
    test ax, ax
    {disp32} je player_at_2b4f
    mov ax, word ptr [_StaticSound + 138]
    mov dword ptr [esp + 0x14c], eax
player_at_2423:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    {disp32} jle player_at_2ab0
    mov eax, dword ptr [esp + 0x108]
    {noimm8s} cmp ax, 0x19
    jb player_at_2450
    {disp32} jbe player_at_2ab0
    {noimm8s} cmp ax, 0x32
    {disp32} je player_at_2ab0
player_at_2450:
    movsx eax, word ptr [esp + 0xe8]
    call StartRegenerate_
    {disp32} jmp player_at_2aca
player_at_2462:
    movsx eax, word ptr [esp + 0xe8]
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 3
    jmp player_at_23fe
player_at_2474:
    movsx ebx, word ptr [esp + 0xe8]
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 2
    movsx eax, di
    movsx ebx, word ptr [ebx + _sprite + 39]
    call AddAmmo_
    test ax, ax
    {disp32} je player_at_2b4f
    mov ax, word ptr [_StaticSound + 138]
    mov dword ptr [esp + 0x14c], eax
    movsx eax, di
    call CheckClip_
    {disp32} jmp player_at_2423
player_at_24b6:
    {noimm8s} mov ebx, 1
    movsx ecx, di
    {noimm8s} mov edx, 4
    mov eax, ecx
    call AddAmmo_
    test ax, ax
    {disp32} je player_at_2b4f
    mov ax, word ptr [_StaticSound + 138]
    mov dword ptr [esp + 0x14c], eax
    lea eax, [ecx + ecx]
    mov dx, word ptr [eax + _nPlayerWeapons]
    test dl, 0x10
    {disp32} jne player_at_2423
    mov bh, byte ptr [eax + _nPlayerWeapons]
    or bh, 0x10
    {noimm8s} mov edx, 4
    mov byte ptr [eax + _nPlayerWeapons], bh
    mov eax, ecx
    call SetNewWeaponIfBetter_
    {disp32} jmp player_at_2423
player_at_2513:
    call GrabMap_
    {disp32} jmp player_at_2423
player_at_251d:
    movsx eax, word ptr [esp + 0xe8]
    imul eax, eax, 0x2b
    cmp word ptr [eax + _sprite + 39], 0
    {disp32} je player_at_2b4f
    {noimm8s} mov ebx, 0x14
    {noimm8s} mov edx, 0x28
    mov dword ptr [esp + 0x14c], ebx
player_at_2547:
    {noimm8s} mov ebx, 1
    jmp player_at_255a
player_at_254e:
    {noimm8s} mov edx, 0xa0
    jmp player_at_2547
player_at_2555:
    {noimm8s} mov edx, 0xffffff38
player_at_255a:
    test dx, dx
    jle player_at_2573
    mov eax, dword ptr [esp + 0x13c]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    {disp32} jne player_at_2b4f
player_at_2573:
    movsx eax, di
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 12], 0
    je player_at_2588
    test dx, dx
    jle player_at_25d0
player_at_2588:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    add word ptr [eax + _PlayerList], dx
    movsx edx, word ptr [eax + _PlayerList]
    {noimm8s} cmp edx, 0x320
    jle player_at_25b1
    {noimm8s} mov word ptr [eax + _PlayerList], 0x320
    jmp player_at_25d0
player_at_25b1:
    cmp word ptr [eax + _PlayerList], 0
    jge player_at_25d0
    {noimm8s} mov eax, 0xffffffff
    xor edx, edx
    mov dword ptr [esp + 0x14c], eax
    mov eax, ecx
    call StartDeathSeq_
player_at_25d0:
    mov ecx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, ecx
    jne player_at_25e5
    movsx eax, bx
    call SetHealthFrame_
player_at_25e5:
    movsx eax, word ptr [esp + 0x108]
    cmp eax, 0xc
    jne player_at_2623
    movsx ebx, word ptr [esp + 0xe8]
    imul eax, ebx, 0x2b
    xor edx, edx
    mov cx, word ptr [eax + _sprite + 21]
    mov word ptr [eax + _sprite + 39], dx
    inc ecx
    xor edx, edx
    mov word ptr [eax + _sprite + 21], cx
    mov eax, ebx
    call changespritestat_
    {disp32} jmp player_at_2aca
player_at_2623:
    cmp eax, 0xe
    jne player_at_2650
    mov eax, dword ptr [esp + 0xf0]
    {noimm8s} mov ecx, 0x16
    mov dword ptr [esp + 0xf8], eax
    xor eax, eax
    mov dword ptr [esp + 0x14c], ecx
    mov dword ptr [esp + 0xf0], eax
    {disp32} jmp player_at_2423
player_at_2650:
    {noimm8s} mov dword ptr [esp + 0x14c], 0x15
    {disp32} jmp player_at_2423
player_at_2660:
    movsx eax, di
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList + 14]
    add edx, 0xa
    mov word ptr [eax + _PlayerList + 14], dx
    movsx edx, dx
    cmp edx, 0x64
    jle player_at_2688
    {noimm8s} mov word ptr [eax + _PlayerList + 14], 0x64
player_at_2688:
    call SetAirFrame_
    movsx eax, di
    movsx eax, word ptr [eax*2 + _nBreathTimer]
    cmp eax, 0x59
    jge player_at_26b2
    xor eax, eax
    movsx edx, word ptr [esp + 0x150]
    mov ax, word ptr [_StaticSound + 26]
    call D3PlayFX_
player_at_26b2:
    movsx eax, di
    {noimm8s} mov word ptr [eax*2 + _nBreathTimer], 0x5a
    {disp32} jmp player_at_2b4f
player_at_26c4:
    xor eax, eax
    jmp player_at_26e9
player_at_26c8:
    {noimm8s} mov eax, 1
    jmp player_at_26e9
player_at_26cf:
    {noimm8s} mov eax, 3
    jmp player_at_26e9
player_at_26d6:
    {noimm8s} mov eax, 4
    jmp player_at_26e9
player_at_26dd:
    {noimm8s} mov eax, 2
    jmp player_at_26e9
player_at_26e4:
    {noimm8s} mov eax, 5
player_at_26e9:
    movsx edx, ax
    movsx eax, di
    call GrabItem_
    test ax, ax
    {disp32} je player_at_2b4f
    {disp32} jmp player_at_2423
player_at_2702:
    movsx edx, di
    lea eax, [edx + edx]
    mov dword ptr [esp + 0x14c], ebx
    movsx ebx, word ptr [eax + _nPlayerLives]
    cmp ebx, 5
    {disp32} jge player_at_2b4f
    mov bx, word ptr [eax + _nPlayerLives]
    inc ebx
    mov word ptr [eax + _nPlayerLives], bx
    mov eax, ebx
    mov ebx, dword ptr [_nLocalPlayer]
    cmp edx, ebx
    jne player_at_274a
    dec eax
    add eax, eax
    {noimm8s} add eax, 0x92
    xor edx, ebx
    cwde
    call BuildStatusAnim_
player_at_274a:
    {noimm8s} mov ecx, 0x20
    mov dword ptr [esp + 0xf0], ecx
    mov dword ptr [esp + 0xf8], ecx
    {disp32} jmp player_at_2423
player_at_2762:
    xor ecx, ecx
    xor ebx, ebx
player_at_2766:
    mov word ptr [esp + 0xf4], cx
    jmp player_at_27c4
player_at_2770:
    {noimm8s} mov word ptr [esp + 0xf4], 1
    {noimm8s} mov ebx, 6
    jmp player_at_27c4
player_at_2781:
    {noimm8s} mov edx, 2
    {noimm8s} mov ebx, 0x18
    mov word ptr [esp + 0xf4], dx
    jmp player_at_27c4
player_at_2795:
    {noimm8s} mov eax, 3
    {noimm8s} mov ebx, 0x64
    mov word ptr [esp + 0xf4], ax
    jmp player_at_27c4
player_at_27a9:
    {noimm8s} mov ecx, 5
    {noimm8s} mov ebx, 0x14
    jmp player_at_2766
player_at_27b5:
    {noimm8s} mov word ptr [esp + 0xf4], 6
    {noimm8s} mov ebx, 2
player_at_27c4:
    mov cl, byte ptr [esp + 0xf4]
    {noimm8s} mov eax, 1
    shl eax, cl
    movsx ecx, di
    mov dword ptr [esp + 0xfc], eax
    lea eax, [ecx + ecx]
    mov dword ptr [esp + 0xa8], eax
    mov edx, dword ptr [esp + 0xa8]
    xor eax, eax
    mov ax, word ptr [edx + _nPlayerWeapons]
    mov dword ptr [esp + 0x84], eax
    movsx eax, word ptr [esp + 0xfc]
    test dword ptr [esp + 0x84], eax
    jne player_at_2865
    movsx eax, word ptr [esp + 0xf4]
    mov dword ptr [esp + 0x84], eax
    mov edx, eax
    mov eax, ecx
    call SetNewWeaponIfBetter_
    mov edx, dword ptr [esp + 0xa8]
    mov eax, dword ptr [esp + 0xfc]
    or word ptr [edx + _nPlayerWeapons], ax
    mov edx, dword ptr [esp + 0x84]
    movsx ebx, bx
    shl edx, 6
    mov eax, ecx
    movsx edx, word ptr [edx + _WeaponInfo + 26]
    call AddAmmo_
    mov ax, word ptr [_StaticSound + 144]
    mov dword ptr [esp + 0x14c], eax
    jmp player_at_288d
player_at_2865:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jle player_at_288d
    movsx eax, word ptr [esp + 0xf4]
    shl eax, 6
    movsx ebx, bx
    movsx edx, word ptr [eax + _WeaponInfo + 26]
    mov eax, ecx
    call AddAmmo_
player_at_288d:
    movsx eax, word ptr [esp + 0xf4]
    cmp eax, 2
    jne player_at_28a2
    movsx eax, di
    call CheckClip_
player_at_28a2:
    movsx eax, word ptr [esp + 0x108]
    cmp eax, 0x32
    {disp32} jle player_at_2423
    movsx eax, word ptr [esp + 0xe8]
    imul edx, eax, 0x2b
    {noimm8s} mov word ptr [edx + _sprite + 12], 0x8000
    call DestroyItemAnim_
    {disp32} jmp player_at_2aca
player_at_28d1:
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 5
    {disp32} jmp player_at_2405
player_at_28e0:
    {noimm8s} mov edx, 6
    {disp32} jmp player_at_23fe
player_at_28ea:
    xor eax, eax
    jmp player_at_2901
player_at_28ee:
    {noimm8s} mov eax, 1
    jmp player_at_2901
player_at_28f5:
    {noimm8s} mov eax, 2
    jmp player_at_2901
player_at_28fc:
    {noimm8s} mov eax, 3
player_at_2901:
    {noimm8s} mov dword ptr [esp + 0x14c], 0xffffffff
    test ax, ax
    je player_at_291e
    {noimm8s} mov edx, 0x1000
    mov cl, al
    shl edx, cl
    mov ecx, edx
    jmp player_at_2923
player_at_291e:
    {noimm8s} mov ecx, 0x1000
player_at_2923:
    movsx edx, di
    mov dword ptr [esp + 0x78], edx
    shl edx, 6
    mov dx, word ptr [edx + _PlayerList + 20]
    {noimm8s} and edx, 0xffff
    mov dword ptr [esp + 0x84], edx
    xor edx, edx
    mov ebx, dword ptr [esp + 0x84]
    mov dx, cx
    test edx, ebx
    {disp32} jne player_at_2b4f
    mov edx, dword ptr [esp + 0x78]
    mov ebx, dword ptr [_nLocalPlayer]
    cmp edx, ebx
    jne player_at_2972
    add eax, eax
    {noimm8s} add eax, 0x24
    xor edx, ebx
    cwde
    call BuildStatusAnim_
player_at_2972:
    movsx eax, di
    shl eax, 6
    or word ptr [eax + _PlayerList + 20], cx
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    {disp32} jg player_at_2aca
    {disp32} jmp player_at_2423
player_at_2994:
    movsx eax, di
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 22]
    {noimm8s} cmp eax, 0x3e8
    {disp32} jge player_at_2b4f
player_at_29ac:
    movsx eax, di
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 22]
    {noimm8s} cmp edx, 0x3e8
    {disp32} jge player_at_2b4f
    mov cx, word ptr [eax + _PlayerList + 22]
    mov dx, word ptr [_StaticSound + 134]
    add ecx, 0x64
    mov dword ptr [esp + 0x14c], edx
    movsx edx, cx
    mov word ptr [eax + _PlayerList + 22], cx
    {noimm8s} cmp edx, 0x3e8
    jl player_at_29f8
    {noimm8s} mov word ptr [eax + _PlayerList + 22], 0x3e8
player_at_29f8:
    mov ecx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, ecx
    {disp32} jne player_at_2423
    call SetMagicFrame_
    {disp32} jmp player_at_2423
player_at_2a13:
    mov ebx, dword ptr [_nLocalPlayer]
    movsx edx, di
    cmp edx, ebx
    jne player_at_2a57
    mov ax, word ptr [eax + _sprite + 31]
    movsx edx, ax
    inc word ptr [edx*8 + _AnimList]
    xor ebx, ebx
    mov word ptr [edx*8 + _AnimList + 2], bx
    mov bl, byte ptr [edx + _AnimFlags]
    and bl, 0xef
    mov eax, ecx
    mov byte ptr [edx + _AnimFlags], bl
    {noimm8s} mov edx, 0x383
    call changespritestat_
player_at_2a57:
    movsx eax, word ptr [esi + 0x17]
    mov ecx, dword ptr [esi + 8]
    mov ebx, dword ptr [esi + 4]
    push eax
    movsx eax, word ptr [esi + 0x21]
    mov edx, dword ptr [esi]
    push eax
    movsx eax, di
    call SetSavePoint_
    {disp32} jmp player_at_2b4f
player_at_2a76:
    cmp word ptr [_bInDemo], 0
    je player_at_2a8c
    {noimm8s} mov eax, 0x20
    call KB_Addch_
    jmp player_at_2a91
player_at_2a8c:
    call FinishLevel_
player_at_2a91:
    movsx eax, word ptr [esp + 0xe8]
    call DestroyItemAnim_
    movsx eax, word ptr [esp + 0xe8]
    call mydeletesprite_
    {disp32} jmp player_at_2b4f
player_at_2ab0:
    movsx eax, word ptr [esp + 0xe8]
    call DestroyItemAnim_
    movsx eax, word ptr [esp + 0xe8]
    call mydeletesprite_
player_at_2aca:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    {disp32} jne player_at_2b4f
    movsx edx, word ptr [esp + 0x108]
    movsx edx, word ptr [edx*2 + _nItemText]
    cmp edx, -1
    jle player_at_2b1a
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    jne player_at_2b1a
    movsx eax, word ptr [_nItemTextIndex]
    add eax, edx
    mov ebx, dword ptr [eax*4 + _gString]
    push ebx
    {noimm8s} push 0x190
    call StatusMessage_
    add esp, 8
player_at_2b1a:
    movsx edx, word ptr [esp + 0xf0]
    movsx eax, word ptr [esp + 0xf8]
    xor ebx, ebx
    call TintPalette_
    movsx eax, word ptr [esp + 0x14c]
    cmp eax, -1
    jle player_at_2b4f
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [esp + 0x14c]
    call PlayLocalSound_
player_at_2b4f:
    cmp word ptr [esp + 0x144], 0
    je player_at_2b8b
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    cmp word ptr [eax + _sector + 31], 0
    jle player_at_2b8b
    mov ax, word ptr [eax + _sector + 31]
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x50000
    cwde
    call SignalRun_
player_at_2b8b:
    mov eax, dword ptr [esp + 0x120]
    cmp ax, word ptr [esi + 0x21]
    je player_at_2bf6
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov cx, word ptr [eax + _sector + 31]
    test cx, cx
    jle player_at_2bc5
    mov eax, ecx
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x70000
    cwde
    call SignalRun_
player_at_2bc5:
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    cmp word ptr [eax + _sector + 31], 0
    jle player_at_2bf6
    mov ax, word ptr [eax + _sector + 31]
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x60000
    cwde
    call SignalRun_
player_at_2bf6:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 8], 0
    {disp32} jne player_at_2f11
    test byte ptr [esp + 0xa0], 4
    {disp32} je player_at_2c8a
    mov eax, edx
    call ClearSpaceBar_
    mov ebx, dword ptr [esp + 0xe4]
    test bx, bx
    jl player_at_2c4e
    movsx eax, bx
    shl eax, 5
    mov cx, word ptr [eax + _wall + 26]
    test cx, cx
    jle player_at_2c4e
    mov eax, ecx
    dec eax
    {noimm8s} or edx, 0x40000
    cwde
    call SignalRun_
player_at_2c4e:
    mov eax, dword ptr [esp + 0x118]
    test ax, ax
    jl player_at_2c8a
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    cmp word ptr [eax + _sector + 31], 0
    jle player_at_2c8a
    mov ax, word ptr [eax + _sector + 31]
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x40000
    cwde
    call SignalRun_
player_at_2c8a:
    mov eax, dword ptr [esp + 0xa0]
    xor ah, ah
    and al, 8
    mov dword ptr [esp + 0x110], eax
    test ax, ax
    je player_at_2cab
    movsx eax, di
    call FireWeapon_
    jmp player_at_2cb3
player_at_2cab:
    movsx eax, di
    call StopFiringWeapon_
player_at_2cb3:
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
    jle player_at_2ce6
    {noimm8s} mov dword ptr [esp + 0x104], 1
player_at_2ce6:
    mov al, byte ptr [esp + 0xa0]
    test al, 1
    je player_at_2d4f
    cmp word ptr [esp + 0x100], 0
    je player_at_2d13
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov word ptr [esi + 0x1d], 0xf800
    mov dword ptr [esp + 0x128], ebx
    {disp32} jmp player_at_2eca
player_at_2d13:
    cmp word ptr [esp + 0x144], 0
    {disp32} je player_at_2eca
    movsx eax, word ptr [esp + 0x124]
    cmp eax, 6
    jl player_at_2d38
    cmp eax, 8
    {disp32} jle player_at_2eca
player_at_2d38:
    {noimm8s} mov edx, 3
    {noimm8s} mov word ptr [esi + 0x1d], 0xf200
    mov dword ptr [esp + 0x128], edx
    {disp32} jmp player_at_2eca
player_at_2d4f:
    test al, 0x10
    {disp32} je player_at_2dcc
    cmp word ptr [esp + 0x100], 0
    jne player_at_2db5
    movsx eax, di
    add eax, eax
    movsx edx, word ptr [eax + _eyelevel]
    {noimm8s} cmp edx, 0xffffdf80
    jge player_at_2d88
    {noimm8s} mov ebx, 0xffffdf80
    sub ebx, edx
    sar ebx, 1
    add edx, ebx
    mov word ptr [eax + _eyelevel], dx
player_at_2d88:
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 1
    jge player_at_2da5
    {noimm8s} mov dword ptr [esp + 0x128], 6
    {disp32} jmp player_at_2eca
player_at_2da5:
    {noimm8s} mov dword ptr [esp + 0x128], 7
    {disp32} jmp player_at_2eca
player_at_2db5:
    {noimm8s} mov eax, 0xa
    {noimm8s} mov word ptr [esi + 0x1d], 0x800
    mov dword ptr [esp + 0x128], eax
    {disp32} jmp player_at_2eca
player_at_2dcc:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jle player_at_2e8a
    movsx ebx, word ptr [esp + 0x124]
    movsx ebx, word ptr [ebx*2 + _nActionEyeLevel]
    mov dword ptr [esp + 0x84], ebx
    mov ecx, dword ptr [esp + 0x84]
    movsx ebx, word ptr [edx*2 + _eyelevel]
    sub ecx, ebx
    mov eax, edx
    sar ecx, 1
    shl eax, 2
    add ebx, ecx
    mov ecx, dword ptr [esp + 0x100]
    mov word ptr [edx*2 + _eyelevel], bx
    test cx, cx
    je player_at_2e4a
    cmp dword ptr [eax + _totalvel], 1
    jle player_at_2e3d
    {noimm8s} mov dword ptr [esp + 0x128], 0xa
    jmp player_at_2e8a
player_at_2e3d:
    {noimm8s} mov dword ptr [esp + 0x128], 9
    jmp player_at_2e8a
player_at_2e4a:
    cmp word ptr [esp + 0x104], 0
    {disp32} jne player_at_2d88
    mov edx, dword ptr [eax + _totalvel]
    cmp edx, 1
    jle player_at_2e83
    cmp edx, 0x1e
    jle player_at_2e76
    {noimm8s} mov dword ptr [esp + 0x128], 1
    jmp player_at_2e8a
player_at_2e76:
    {noimm8s} mov dword ptr [esp + 0x128], 2
    jmp player_at_2e8a
player_at_2e83:
    mov dword ptr [esp + 0x128], ecx
player_at_2e8a:
    cmp word ptr [esp + 0x110], 0
    je player_at_2eca
    cmp word ptr [esp + 0x100], 0
    je player_at_2ead
    {noimm8s} mov dword ptr [esp + 0x128], 0xb
    jmp player_at_2eca
player_at_2ead:
    movsx eax, word ptr [esp + 0x128]
    cmp eax, 2
    je player_at_2eca
    cmp eax, 1
    je player_at_2eca
    {noimm8s} mov dword ptr [esp + 0x128], 5
player_at_2eca:
    mov eax, dword ptr [esp + 0xa0]
    sar eax, 0xd
    and eax, 0xf
    mov dword ptr [esp + 0x7c], eax
    {disp32} je player_at_2f54
    mov ecx, dword ptr [esp + 0x7c]
    {noimm8s} mov edx, 1
    dec ecx
    movsx eax, di
    mov dword ptr [esp + 0x7c], ecx
    xor ebx, ebx
    mov cl, byte ptr [esp + 0x7c]
    mov bx, word ptr [eax*2 + _nPlayerWeapons]
    shl edx, cl
    test ebx, edx
    je player_at_2f54
    mov edx, dword ptr [esp + 0x7c]
    call SetNewWeapon_
    jmp player_at_2f54
player_at_2f11:
    test byte ptr [esp + 0xa0], 8
    je player_at_2f22
    mov eax, edx
    call FireWeapon_
player_at_2f22:
    movsx eax, word ptr [esp + 0x124]
    cmp eax, 0xf
    je player_at_2f54
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 1
    jle player_at_2f49
    {noimm8s} mov dword ptr [esp + 0x128], 0xe
    jmp player_at_2f54
player_at_2f49:
    {noimm8s} mov dword ptr [esp + 0x128], 0xd
player_at_2f54:
    mov eax, dword ptr [esp + 0x128]
    mov ecx, dword ptr [esp + 0x124]
    cmp ax, cx
    je player_at_2f93
    movsx eax, cx
    cmp eax, 4
    je player_at_2f93
    movsx eax, di
    mov edx, dword ptr [esp + 0x128]
    shl eax, 6
    mov dword ptr [esp + 0x124], edx
    mov word ptr [eax + _PlayerList + 4], dx
    xor edx, edx
    mov word ptr [eax + _PlayerList + 2], dx
player_at_2f93:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    {disp32} jne player_at_3239
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 0xc
    test dl, 1
    je player_at_2fff
    xor ecx, ecx
    mov word ptr [_bLockPan], cx
player_at_2fbb:
    movsx eax, di
    add eax, eax
    xor edx, edx
    mov dx, word ptr [eax + _nVertPan]
    {noimm8s} cmp edx, 0xb4
    jge player_at_2fdb
    add edx, 4
player_at_2fd4:
    mov word ptr [eax + _nVertPan], dx
player_at_2fdb:
    movsx eax, di
    {noimm8s} mov ebx, 1
    mov dx, word ptr [eax*2 + _nVertPan]
    mov word ptr [_bPlayerPan], bx
    mov word ptr [eax*2 + _nDestVertPan], dx
    {disp32} jmp player_at_3093
player_at_2fff:
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 0xd
    test dl, 1
    je player_at_302d
    xor eax, eax
    mov word ptr [_bLockPan], ax
player_at_3015:
    movsx eax, di
    add eax, eax
    xor edx, edx
    mov dx, word ptr [eax + _nVertPan]
    cmp edx, 4
    jle player_at_2fdb
    sub edx, 4
    jmp player_at_2fd4
player_at_302d:
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 0xe
    test dl, 1
    je player_at_3062
    xor edx, edx
    {noimm8s} mov ebx, 0x5c
    mov word ptr [_bLockPan], dx
    mov word ptr [_bPlayerPan], dx
    mov word ptr [eax*2 + _nVertPan], bx
    mov word ptr [eax*2 + _nDestVertPan], bx
    jmp player_at_3093
player_at_3062:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0xf
    test al, 1
    je player_at_307c
    {noimm8s} mov word ptr [_bLockPan], 1
    {disp32} jmp player_at_2fbb
player_at_307c:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x10
    test al, 1
    je player_at_3093
    {noimm8s} mov word ptr [_bLockPan], 1
    jmp player_at_3015
player_at_3093:
    movsx eax, di
    cmp dword ptr [eax*4 + _totalvel], 0x14
    jle player_at_30a9
    xor ecx, ecx
    mov word ptr [_bPlayerPan], cx
player_at_30a9:
    movsx eax, di
    mov cx, word ptr [eax*2 + _nDestVertPan]
    sub cx, word ptr [eax*2 + _nVertPan]
    {disp32} je player_at_3239
    movsx edx, cx
    mov eax, edx
    sar edx, 0x1f
    shl edx, 2
    {load} sbb eax, edx
    sar eax, 2
    test eax, eax
    jne player_at_30e9
    test cx, cx
    jge player_at_30e2
    {noimm8s} mov ecx, 0xffffffff
    jmp player_at_3111
player_at_30e2:
    {noimm8s} mov ecx, 1
    jmp player_at_3111
player_at_30e9:
    mov eax, ecx
    cwd
    shl dx, 2
    {load} sbb ax, dx
    sar ax, 2
    mov ecx, eax
    cwde
    cmp eax, 4
    jle player_at_3107
    {noimm8s} mov ecx, 4
    jmp player_at_3111
player_at_3107:
    cmp eax, -4
    jge player_at_3111
    {noimm8s} mov ecx, 0xfffffffc
player_at_3111:
    movsx eax, di
    add word ptr [eax*2 + _nVertPan], cx
    {disp32} jmp player_at_3239
player_at_3121:
    test byte ptr [esp + 0xa0], 4
    {disp32} je player_at_3239
    mov eax, edx
    call ClearSpaceBar_
    movsx eax, word ptr [esp + 0x124]
    cmp eax, 0x10
    {disp32} jl player_at_3239
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_315e
    call StopAllSounds_
    call StopLocalSound_
    call GrabPalette_
player_at_315e:
    movsx edx, di
    mov eax, edx
    shl edx, 6
    mov bx, word ptr [eax*2 + _nPlayerOldWeapon]
    mov word ptr [edx + _PlayerList + 50], bx
    cmp word ptr [eax*2 + _nPlayerLives], 0
    {disp32} je player_at_320a
    cmp dword ptr [_nNetTime], 0
    {disp32} je player_at_320a
    movsx eax, word ptr [esp + 0x124]
    cmp eax, 0x14
    je player_at_31ce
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
player_at_31ce:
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
    mov dword ptr [esp + 0x138], eax
    {noimm8s} add esi, OFFSET FLAT:_sprite
    {noimm8s} add ebp, OFFSET FLAT:_sprite
    jmp player_at_3239
player_at_320a:
    call CDplaying_
    test eax, eax
    je player_at_3218
    call fadecdaudio_
player_at_3218:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jne player_at_322b
    call DoFailedFinalScene_
    jmp player_at_3230
player_at_322b:
    call DoGameOverScene_
player_at_3230:
    {noimm8s} mov word ptr [_levelnew], 0x64
player_at_3239:
    mov ecx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, ecx
    jne player_at_325a
    mov ax, word ptr [ecx*2 + _nPlayerViewSect]
    mov word ptr [_nLocalEyeSect], ax
    cwde
    call CheckAmbience_
player_at_325a:
    movsx ecx, di
    shl ecx, 6
    movsx edx, word ptr [esp + 0x124]
    movsx eax, word ptr [ecx + _PlayerList + 16]
    mov bx, word ptr [edx*4 + _ActionSeq]
    mov ax, word ptr [eax*2 + _SeqOffsets]
    add eax, ebx
    movsx edx, ax
    lea eax, [edx + edx]
    mov dword ptr [esp + 0xc0], eax
    movsx eax, word ptr [esp + 0x150]
    movsx ebx, word ptr [ecx + _PlayerList + 2]
    call MoveSequence_
    mov ax, word ptr [ecx + _PlayerList + 2]
    mov edx, dword ptr [esp + 0xc0]
    inc eax
    mov bx, word ptr [edx + _SeqSize]
    mov word ptr [ecx + _PlayerList + 2], ax
    cmp ax, bx
    {disp32} jl player_at_33e5
    xor eax, eax
    mov word ptr [ecx + _PlayerList + 2], ax
    mov ax, word ptr [ecx + _PlayerList + 4]
    {noimm8s} cmp ax, 0x11
    jb player_at_32f1
    jbe player_at_332b
    {noimm8s} cmp ax, 0x13
    {disp32} jb player_at_33e5
    jbe player_at_3339
    {disp32} jmp player_at_33e5
player_at_32f1:
    {noimm8s} cmp ax, 4
    jb player_at_3304
    jbe player_at_331d
    {noimm8s} cmp ax, 0x10
    je player_at_334b
    {disp32} jmp player_at_33e5
player_at_3304:
    {noimm8s} cmp ax, 3
    {disp32} jne player_at_33e5
    mov eax, ebx
    dec eax
    mov word ptr [ecx + _PlayerList + 2], ax
    {disp32} jmp player_at_33e5
player_at_331d:
    xor eax, eax
    mov word ptr [ecx + _PlayerList + 4], ax
    {disp32} jmp player_at_33e5
player_at_332b:
    {noimm8s} mov word ptr [ecx + _PlayerList + 4], 0x12
    {disp32} jmp player_at_33e5
player_at_3339:
    or byte ptr [esi + 0xd], 0x80
    {noimm8s} mov word ptr [ecx + _PlayerList + 4], 0x14
    {disp32} jmp player_at_33e5
player_at_334b:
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
    jge player_at_3379
    lea ecx, [edx + 0x100]
    mov dword ptr [esi + 8], ecx
player_at_3379:
    {noimm8s} mov eax, 5
    call RandomSize_
    test eax, eax
    jne player_at_33e5
    lea eax, [esp + 0x140]
    lea ecx, [esp + 0x94]
    lea ebx, [esp + 0x98]
    lea edx, [esp + 0x9c]
    push eax
    movsx eax, di
    call WheresMyMouth_
    {noimm8s} push 0x80
    push 0x4b
    movsx eax, word ptr [esp + 0x148]
    push eax
    mov eax, dword ptr [esi + 8]
    {noimm8s} add eax, 0xf00
    mov ecx, dword ptr [esp + 0xa8]
    push eax
    mov eax, dword ptr [esp + 0xa8]
    {noimm8s} mov edx, 0x47
    push eax
    xor ebx, ebx
    {noimm8s} mov eax, 0xffffffff
    call BuildAnim_
player_at_33e5:
    mov edx, dword ptr [_nLocalPlayer]
    movsx eax, di
    cmp eax, edx
    jne player_at_341d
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
player_at_341d:
    movsx ecx, di
    mov eax, ecx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jne player_at_3512
    lea eax, [ecx + ecx]
    xor ebx, ebx
    movsx edx, word ptr [eax + _eyelevel]
    mov dword ptr [ecx*4 + _nYDamage], ebx
    mov dword ptr [ecx*4 + _nXDamage], ebx
    {noimm8s} cmp edx, 0xfffff500
    {disp32} jge player_at_34fd
    xor edx, edx
    mov dx, word ptr [eax + _nVertPan]
    cmp edx, 0x5c
    jge player_at_3492
    mov dx, word ptr [eax + _dVertPan]
    mov cx, word ptr [eax + _eyelevel]
    shl edx, 8
    {noimm8s} mov ebx, 0x5b
    sub ecx, edx
    mov word ptr [eax + _nVertPan], bx
    mov word ptr [eax + _eyelevel], cx
    {disp32} jmp player_at_3512
player_at_3492:
    mov dx, word ptr [eax + _dVertPan]
    mov bx, word ptr [eax + _nVertPan]
    add ebx, edx
    xor edx, edx
    mov dx, bx
    mov word ptr [eax + _nVertPan], bx
    {noimm8s} cmp edx, 0xc8
    jl player_at_34c1
    {noimm8s} mov word ptr [eax + _nVertPan], 0xc7
    jmp player_at_34f0
player_at_34c1:
    cmp edx, 0x5c
    jg player_at_34f0
    movsx edx, word ptr [esi + 0x21]
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    jne player_at_34f0
    movsx edx, word ptr [eax + _nDeathType]
    add edx, 8
    mov eax, ecx
    call SetNewWeapon_
player_at_34f0:
    movsx eax, di
    dec word ptr [eax*2 + _dVertPan]
    jmp player_at_3512
player_at_34fd:
    {noimm8s} mov ebx, 0xfffff500
    xor ecx, ecx
    mov word ptr [eax + _eyelevel], bx
    mov word ptr [eax + _dVertPan], cx
player_at_3512:
    mov eax, dword ptr [esi]
    {disp8} mov dword ptr [ebp], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [ebp + 4], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [ebp + 8], eax
    movsx eax, word ptr [esi + 0x21]
    cmp dword ptr [eax*4 + _SectAbove], -1
    jle player_at_355a
    mov ax, word ptr [esi + 0x17]
    mov word ptr [ebp + 0x17], ax
    movsx eax, word ptr [esi + 0x21]
    movsx edx, word ptr [eax*4 + _SectAbove]
    movsx eax, word ptr [esp + 0x138]
    call mychangespritesect_
    {noimm8s} mov word ptr [ebp + 0xc], 0x101
    jmp player_at_3560
player_at_355a:
    {noimm8s} mov word ptr [ebp + 0xc], 0x8000
player_at_3560:
    movsx eax, di
    call MoveWeapons_
    {disp32} jmp player_at_37c0
player_at_356d:
    cmp word ptr [eax + _PlayerList], 0
    {disp32} jle player_at_37c0
    mov eax, edx
    call CheckRadialDamage_
    mov dword ptr [esp], eax
    test eax, eax
    {disp32} je player_at_37c0
    mov ax, word ptr [_nRadialOwner]
    mov dword ptr [esp + 0x134], eax
    jmp player_at_35ad
player_at_359c:
    cmp dword ptr [esp], 0
    {disp32} je player_at_37c0
    mov dword ptr [esp + 0x134], ebx
player_at_35ad:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    {disp32} je player_at_37c0
    cmp word ptr [eax + _PlayerList + 12], 0
    jne player_at_35f8
    mov ebx, dword ptr [esp]
    sub word ptr [eax + _PlayerList], bx
    cmp edx, dword ptr [_nLocalPlayer]
    jne player_at_35f8
    mov eax, dword ptr [esp]
    xor ebx, ebx
    xor edx, edx
    sar eax, 2
    call TintPalette_
    {noimm8s} mov eax, 0xffffffff
    call SetHealthFrame_
player_at_35f8:
    movsx eax, di
    mov edx, eax
    shl edx, 6
    cmp word ptr [edx + _PlayerList], 0
    {disp32} jg player_at_36af
    movsx ebx, word ptr [esp + 0x134]
    imul edx, ebx, 0x2b
    movsx edx, word ptr [edx + _sprite + 35]
    cmp edx, 0x64
    jne player_at_3641
    mov eax, ebx
    call GetPlayerFromSprite_
    cmp ax, di
    jne player_at_3636
    movsx eax, di
    jmp player_at_364c
player_at_3636:
    cwde
    inc word ptr [eax*2 + _nPlayerScore]
    jmp player_at_3654
player_at_3641:
    cmp word ptr [esp + 0x134], 0
    jge player_at_3654
player_at_364c:
    dec word ptr [eax*2 + _nPlayerScore]
player_at_3654:
    {noimm8s} cmp ecx, 0xa0000
    jne player_at_36a8
    {noimm8s} mov dword ptr [esp + 0x7c], 0x7a
player_at_3664:
    movsx edx, word ptr [esp + 0x7c]
    {noimm8s} mov eax, 0x19
    xor ebx, ebx
    call GetSeqPicnum_
    movsx edx, ax
    movsx eax, word ptr [esp + 0x150]
    call BuildCreatureChunk_
    mov edx, dword ptr [esp + 0x7c]
    inc edx
    mov dword ptr [esp + 0x7c], edx
    {noimm8s} cmp edx, 0x83
    jle player_at_3664
    {noimm8s} mov edx, 1
    movsx eax, di
player_at_369e:
    call StartDeathSeq_
    {disp32} jmp player_at_37c0
player_at_36a8:
    movsx eax, di
    xor edx, edx
    jmp player_at_369e
player_at_36af:
    cmp dword ptr [esp], 0x28
    jg player_at_36c6
    mov eax, dword ptr [_totalmoves]
    and eax, 0xf
    cmp eax, 2
    {disp32} jge player_at_37c0
player_at_36c6:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    mov cx, word ptr [eax + _PlayerList + 12]
    test cx, cx
    {disp32} jne player_at_37c0
    movsx edx, word ptr [esi + 0x21]
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    je player_at_3720
    movsx edx, word ptr [esp + 0x124]
    cmp edx, 0xc
    {disp32} je player_at_37c0
    {noimm8s} mov edx, 0xc
    mov word ptr [eax + _PlayerList + 2], cx
    mov word ptr [eax + _PlayerList + 4], dx
    {disp32} jmp player_at_37c0
player_at_3720:
    movsx edx, word ptr [esp + 0x124]
    cmp edx, 4
    {disp32} je player_at_37c0
    {noimm8s} mov esi, 4
    mov word ptr [eax + _PlayerList + 2], cx
    mov word ptr [eax + _PlayerList + 4], si
    {noimm8s} mov eax, 2
    call RandomSize_
    test eax, eax
    jne player_at_37c0
    cmp ebx, dword ptr [_nLocalPlayer]
    jne player_at_37c0
    movsx eax, word ptr [esp + 0x134]
    cmp eax, -1
    jle player_at_37c0
    xor eax, eax
    movsx edx, word ptr [esp + 0x138]
    mov ax, word ptr [_StaticSound + 104]
    call D3PlayFX_
    jmp player_at_37c0
player_at_377e:
    movsx ebx, word ptr [eax + _PlayerList + 16]
    movsx edx, word ptr [esp + 0x124]
    mov bx, word ptr [ebx*2 + _SeqOffsets]
    mov cx, word ptr [edx*4 + _ActionSeq]
    mov esi, ebx
    movsx ebx, word ptr [eax + _PlayerList + 2]
    add esi, ecx
    movsx eax, word ptr [esp + 0x10c]
    movsx ecx, word ptr [edx*4 + _ActionSeq + 2]
    movsx edx, si
    call PlotSequence_
player_at_37c0:
    {noimm8s} add esp, 0x154
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
