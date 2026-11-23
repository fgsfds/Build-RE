# Reconstructed ruins.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
DebugOut_:
    push ebx
    push ecx
    push edx
    {noimm8s} sub esp, 0xcc
    cmp dword ptr [_nCfgNetPlayers + 2], 0
    jne ruins_at_003c
    mov ebx, dword ptr [_nLocalPlayer]
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 4
    lea eax, [esp + 8]
    push eax
    call sprintf_
    add esp, 0xc
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13
    mov eax, esp
    call fopen_
    mov dword ptr [_nCfgNetPlayers + 2], eax
ruins_at_003c:
    lea eax, [esp + 0xe0]
    lea ebx, [esp + 0xc8]
    mov edx, dword ptr [esp + 0xdc]
    mov dword ptr [esp + 0xc8], eax
    mov eax, dword ptr [_nCfgNetPlayers + 2]
    call vfprintf_
    lea eax, [esp + 0xe0]
    lea ebx, [esp + 0xc8]
    mov edx, dword ptr [esp + 0xdc]
    mov dword ptr [esp + 0xc8], eax
    mov eax, esp
    xor ecx, ecx
    call vsprintf_
    mov eax, esp
    mov dword ptr [esp + 0xc8], ecx
    call MonoOut_
    {noimm8s} add esp, 0xcc
    pop edx
    pop ecx
    pop ebx
    ret
bail2dos_:
    push ebx
    push edx
    {noimm8s} sub esp, 0x104
    {noimm8s} mov eax, 3
    lea ebx, [esp + 0x100]
    int 0x10
    lea eax, [esp + 0x114]
    mov edx, dword ptr [esp + 0x110]
    mov dword ptr [esp + 0x100], eax
    mov eax, esp
    call vsprintf_
    mov eax, esp
    xor edx, edx
    push eax
    mov dword ptr [esp + 0x104], edx
    call printf_
    add esp, 4
    call uninittimer_
    call UnInitFX_
    call KB_Shutdown_
    call RemoveEngine_
    cmp word ptr [_bSerialPlay], 0
    je ruins_at_0119
    cmp word ptr [_bModemPlay], 0
    je ruins_at_0112
    call HangUp_
ruins_at_0112:
    call UnInitSerial_
    jmp ruins_at_011e
ruins_at_0119:
    call UnInitNet_
ruins_at_011e:
    xor eax, eax
    call exit_
    {noimm8s} add esp, 0x104
    pop edx
    pop ebx
    ret
timerhandler_:
    push ebx
    push ecx
    push esi
    push edi
    mov eax, dword ptr [_totalclock]
    inc dword ptr [_totalclock]
    mov ebx, dword ptr [_totalclock]
    test bl, 3
    jne ruins_at_0166
    cmp word ptr [_bInMove], 0
    jne ruins_at_0166
    mov ecx, dword ptr [_moveframes]
    cmp ecx, 8
    jge ruins_at_0166
    lea esi, [ecx + 1]
    mov dword ptr [_moveframes], esi
ruins_at_0166:
    call PlayerInterruptKeys_
    mov bx, word ptr [_nCfgNetPlayers + 6]
    inc ebx
    movsx eax, bx
    mov word ptr [_nCfgNetPlayers + 6], bx
    cmp eax, 0x78
    jne ruins_at_01b3
    mov ax, word ptr [_fps]
    xor ecx, ecx
    mov di, word ptr [_nCDTrackLength]
    mov word ptr [_nCfgNetPlayers + 6], cx
    mov word ptr [_lastfps], ax
    mov word ptr [_fps], cx
    test di, di
    jle ruins_at_01b3
    mov eax, edi
    dec eax
    mov word ptr [_nCDTrackLength], ax
ruins_at_01b3:
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
MyGetStringWidth_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    mov ebx, eax
    mov edi, eax
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    xor esi, esi
    mov dword ptr [esp], ecx
    xor edi, edi
    mov ecx, ebx
    jmp ruins_at_01fd
ruins_at_01d9:
    movsx ax, byte ptr [ecx]
    sub eax, 0x20
    xor edx, edx
    movsx ebx, ax
    {noimm8s} mov eax, 0x45
    call GetSeqPicnum_
    cwde
    mov ax, word ptr [eax*2 + _tilesizx]
    inc esi
    inc eax
    inc ecx
    add edi, eax
ruins_at_01fd:
    movsx eax, word ptr [esp]
    cmp esi, eax
    jl ruins_at_01d9
    mov eax, edi
ruins_at_0207:
    add esp, 4
    {disp32} jmp ruins_at_0c2e
GetStringWidth_:
    push ecx
    push edi
    mov edi, eax
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov eax, ecx
    shl eax, 3
    pop edi
    pop ecx
    ret
UpdateScreenSize_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    movsx edx, word ptr [_screensize]
    mov esi, dword ptr [_ydim]
    mov ebx, edx
    imul edx, esi
    mov eax, dword ptr [_xdim]
    sar eax, 1
    sar ebx, 1
    mov edi, dword ptr [_xdim]
    sub eax, ebx
    mov bx, word ptr [_screensize]
    mov ecx, eax
    add ebx, eax
    mov eax, edx
    sar edx, 0x1f
    idiv edi
    mov edx, eax
    sar esi, 1
    sar edx, 1
    sub esi, edx
    movsx edx, si
    add eax, edx
    dec ebx
    dec eax
    movsx ebx, bx
    movsx esi, ax
    movsx eax, cx
    mov ecx, esi
    call MySetView_
    mov ax, word ptr [_numpages]
    mov word ptr [_screenpage], ax
    call RefreshStatus_
    {disp32} jmp ruins_at_0c2e
ResetPassword_:
    push ebx
    push edx
    mov ax, word ptr [_nFirstPassword]
    mov dx, word ptr [_nPasswordCount]
    mov word ptr [_nCodeMin], ax
    add eax, edx
    xor ebx, ebx
    dec eax
    mov word ptr [_nCodeIndex], bx
    mov word ptr [_nCodeMax], ax
    pop edx
    pop ebx
    ret
    {load} mov eax, eax
ruins_dispatch_02c0:
    .long ruins_at_032d
ruins_dispatch_02c4:
    .long ruins_at_0405
ruins_dispatch_02c8:
    .long ruins_at_0369
ruins_dispatch_02cc:
    .long ruins_at_0391
ruins_dispatch_02d0:
    .long ruins_at_03f2
ruins_dispatch_02d4:
    .long ruins_at_039b
ruins_dispatch_02d8:
    .long ruins_at_03af
ruins_dispatch_02dc:
    .long ruins_at_0346
ruins_dispatch_02e0:
    .long ruins_at_0373
ruins_dispatch_02e4:
    .long ruins_at_03a5
ruins_dispatch_02e8:
    .long ruins_at_037b
DoPassword_:
    push ebx
    push edx
    mov edx, eax
    movsx eax, word ptr [_nFirstPassInfo]
    movsx ebx, dx
    add eax, ebx
    mov eax, dword ptr [eax*4 + _gString]
    cmp byte ptr [eax], 0
    je ruins_at_0316
    push eax
    {noimm8s} push 0x2ee
    call StatusMessage_
    add esp, 8
ruins_at_0316:
    cmp dx, 0xa
    {disp32} ja ruins_at_0405
    xor eax, eax
    mov ax, dx
    jmp dword ptr cs:[eax*4 + ruins_dispatch_02c0]
ruins_at_032d:
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} jne ruins_at_0405
    {noimm8s} mov word ptr [_bHolly], 1
    pop edx
    pop ebx
    ret
ruins_at_0346:
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} jne ruins_at_0405
    cmp word ptr [_bSnakeCam], 0
    sete al
    xor ah, ah
    mov word ptr [_bSnakeCam], ax
    pop edx
    pop ebx
    ret
ruins_at_0369:
    or byte ptr [_lLocalCodes], 0x20
    pop edx
    pop ebx
    ret
ruins_at_0373:
    call GrabMap_
    pop edx
    pop ebx
    ret
ruins_at_037b:
    cmp word ptr [_bCoordinates], 0
    sete al
    xor ah, ah
    mov word ptr [_bCoordinates], ax
    pop edx
    pop ebx
    ret
ruins_at_0391:
    or byte ptr [_lLocalCodes], 0x40
    pop edx
    pop ebx
    ret
ruins_at_039b:
    or byte ptr [_lLocalCodes], 0x80
    pop edx
    pop ebx
    ret
ruins_at_03a5:
    or byte ptr [_lLocalCodes + 1], 1
    pop edx
    pop ebx
    ret
ruins_at_03af:
    cmp dword ptr [_nNetPlayerCount], 0
    jne ruins_at_0405
    cmp word ptr [_bSlipMode], 0
    sete al
    xor ah, dh
    mov word ptr [_bSlipMode], ax
    test ax, ax
    je ruins_at_03d7
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 16
    jmp ruins_at_03dc
ruins_at_03d7:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 19
ruins_at_03dc:
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 23
    {noimm8s} push 0x12c
    call StatusMessage_
    add esp, 0xc
    pop edx
    pop ebx
    ret
ruins_at_03f2:
    cmp word ptr [_bDoFlashes], 0
    sete al
    xor ah, dh
    mov word ptr [_bDoFlashes], ax
ruins_at_0405:
    pop edx
    pop ebx
    ret
ruins_dispatch_0408:
    .long ruins_at_0760
ruins_dispatch_040c:
    .long ruins_at_07a3
ruins_dispatch_0410:
    .long ruins_at_07e3
ruins_dispatch_0414:
    .long ruins_at_0823
ruins_dispatch_0418:
    .long ruins_at_0862
ruins_dispatch_041c:
    .long ruins_at_08a2
ruins_dispatch_0420:
    .long ruins_at_08e3
ruins_dispatch_0424:
    .long ruins_at_091d
ruins_dispatch_0428:
    .long ruins_at_0957
ruins_dispatch_042c:
    .long ruins_at_0991
ruins_dispatch_0430:
    .long ruins_at_09cd
ruins_dispatch_0434:
    .long ruins_at_0a04
ruins_dispatch_0438:
    .long ruins_at_0a43
ruins_dispatch_043c:
    .long ruins_at_0a7d
CheckKeys_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 3
    test al, 1
    {disp32} je ruins_at_04d0
    cmp word ptr [_bHiRes], 0
    je ruins_at_046a
    {noimm8s} mov eax, 0x20
    jmp ruins_at_046f
ruins_at_046a:
    {noimm8s} mov eax, 0x10
ruins_at_046f:
    movsx edx, word ptr [_screensize]
    cmp edx, dword ptr [_xdim]
    jne ruins_at_0498
    cmp word ptr [_bFullScreen], 0
    jne ruins_at_04c6
    {noimm8s} mov word ptr [_bFullScreen], 1
    call UnmaskStatus_
    jmp ruins_at_04c6
ruins_at_0498:
    mov bx, word ptr [_screensize]
    add ebx, eax
    mov ecx, dword ptr [_xdim]
    movsx eax, bx
    mov word ptr [_screensize], bx
    cmp eax, ecx
    jle ruins_at_04c1
    mov ax, word ptr [_xdim]
    mov word ptr [_screensize], ax
ruins_at_04c1:
    call UpdateScreenSize_
ruins_at_04c6:
    {noimm8s} mov eax, 0x23
    call CONTROL_ClearButton_
ruins_at_04d0:
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 2
    test al, 1
    je ruins_at_0538
    cmp word ptr [_bHiRes], 0
    je ruins_at_04ed
    {noimm8s} mov eax, 0x20
    jmp ruins_at_04f2
ruins_at_04ed:
    {noimm8s} mov eax, 0x10
ruins_at_04f2:
    cmp word ptr [_bFullScreen], 0
    je ruins_at_0507
    xor ecx, ecx
    mov word ptr [_bFullScreen], cx
    jmp ruins_at_0529
ruins_at_0507:
    movsx edx, word ptr [_screensize]
    movsx ebx, ax
    sub edx, ebx
    mov ebx, edx
    mov edx, dword ptr [_xdim]
    sar edx, 2
    cmp ebx, edx
    jle ruins_at_0529
    sub word ptr [_screensize], ax
ruins_at_0529:
    call UpdateScreenSize_
    {noimm8s} mov eax, 0x22
    call CONTROL_ClearButton_
ruins_at_0538:
    cmp byte ptr [_KB_KeyDown + 47], 0
    je ruins_at_056b
    cmp byte ptr [_KB_KeyDown + 56], 0
    je ruins_at_056b
    xor dh, dh
    mov byte ptr [_KB_KeyDown + 47], dh
    mov edx, dword ptr [_versionstr]
    push edx
    {noimm8s} push 0x12c
    call StatusMessage_
    add esp, 8
    {disp32} jmp ruins_at_0c2a
ruins_at_056b:
    cmp byte ptr [_KB_KeyDown + 46], 0
    je ruins_at_05b1
    cmp byte ptr [_KB_KeyDown + 56], 0
    je ruins_at_05a4
    cmp word ptr [_nFreeze], 0
    jne ruins_at_05a4
    cmp word ptr [_bCamera], 0
    sete al
    xor ah, ah
    mov word ptr [_bCamera], ax
    test ax, ax
    je ruins_at_05a4
    call GrabPalette_
ruins_at_05a4:
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 46], dl
    {disp32} jmp ruins_at_0c2a
ruins_at_05b1:
    cmp byte ptr [_KB_KeyDown + 89], 0
    je ruins_at_05c8
    {noimm8s} mov word ptr [_bPause], 1
    {disp32} jmp ruins_at_0c2a
ruins_at_05c8:
    cmp word ptr [_bInDemo], 0
    {disp32} jne ruins_at_0c2a
    call KB_KeyWaiting_
    test eax, eax
    {disp32} je ruins_at_0c2a
    call KB_Getch_
    mov di, word ptr [_bHolly]
    mov byte ptr [esp], al
    test di, di
    {disp32} je ruins_at_0b7d
    test al, al
    jne ruins_at_0609
    call KB_Getch_
    {disp32} jmp ruins_at_0b7d
ruins_at_0609:
    movsx edx, al
    cmp edx, 0xd
    {disp32} jne ruins_at_0b23
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 36
    {noimm8s} mov eax, OFFSET FLAT:_sHollyStr
    call strtok_
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 38
    mov ebx, eax
    call strcmp_
    test eax, eax
    jne ruins_at_0699
    movsx esi, word ptr [_PlayerList + 6]
    imul esi, esi, 0x2b
    {noimm8s} mov eax, OFFSET FLAT:_sprite
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 43
    add esi, eax
    xor eax, eax
    call strtok_
    call atoi_
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 43
    mov dword ptr [esi], eax
    xor eax, eax
    call strtok_
    call atoi_
    mov dword ptr [esi + 4], eax
    mov ebx, eax
    mov ecx, dword ptr [esi + 8]
    mov edx, dword ptr [esi]
    movsx eax, word ptr [_PlayerList + 6]
    call setsprite_
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov dword ptr [esi + 8], eax
    {disp32} jmp ruins_at_0b19
ruins_at_0699:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 45
    mov eax, ebx
    call strcmp_
    test eax, eax
    jne ruins_at_06c3
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 36
    call strtok_
    call atoi_
    mov word ptr [_levelnew], ax
    {disp32} jmp ruins_at_0b19
ruins_at_06c3:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 51
    mov eax, ebx
    call strcmp_
    test eax, eax
    jne ruins_at_0704
    mov ecx, eax
    xor ebx, ebx
    shl ecx, 3
ruins_at_06da:
    mov si, word ptr [ecx + _channel + 4]
    xor edx, edx
    test si, si
    sete al
    add ecx, 8
    mov dl, al
    mov eax, ebx
    inc ebx
    call ChangeChannel_
    {noimm8s} cmp ebx, 0x1000
    {disp32} jge ruins_at_0b19
    jmp ruins_at_06da
ruins_at_0704:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 57
    mov eax, ebx
    call strcmp_
    test eax, eax
    jne ruins_at_071e
    call FinishLevel_
    {disp32} jmp ruins_at_0b19
ruins_at_071e:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 62
    mov eax, ebx
    call strcmp_
    test eax, eax
    {disp32} jne ruins_at_0ab3
    mov esi, dword ptr [_nNetPlayerCount]
    test esi, esi
    {disp32} jne ruins_at_0b19
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 36
    call strtok_
    call atoi_
    cmp eax, 0xd
    {disp32} ja ruins_at_0b19
    jmp dword ptr cs:[eax*4 + ruins_dispatch_0408]
ruins_at_0760:
    xor eax, eax
    push eax
    movsx eax, word ptr [_inita]
    push eax
    movsx eax, word ptr [_initsect]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    call BuildAnubis_
    {disp32} jmp ruins_at_0b19
ruins_at_07a3:
    movsx eax, word ptr [_inita]
    push eax
    movsx eax, word ptr [_initsect]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    call BuildSpider_
    {disp32} jmp ruins_at_0b19
ruins_at_07e3:
    movsx eax, word ptr [_inita]
    push eax
    movsx eax, word ptr [_initsect]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    call BuildMummy_
    {disp32} jmp ruins_at_0b19
ruins_at_0823:
    movsx eax, word ptr [_inita]
    push eax
    movsx eax, word ptr [_initsect]
    push eax
    mov eax, dword ptr [_nLocalPlayer]
    mov ebx, dword ptr [_inity]
    movsx ecx, word ptr [eax*2 + _eyelevel]
    mov eax, dword ptr [_initz]
    mov edx, dword ptr [_initx]
    add ecx, eax
    {noimm8s} mov eax, 0xffffffff
    call BuildFish_
    {disp32} jmp ruins_at_0b19
ruins_at_0862:
    movsx eax, word ptr [_inita]
    push eax
    movsx eax, word ptr [_initsect]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    call BuildLion_
    {disp32} jmp ruins_at_0b19
ruins_at_08a2:
    push esi
    movsx eax, word ptr [_inita]
    push eax
    movsx eax, word ptr [_initsect]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    call BuildLava_
    {disp32} jmp ruins_at_0b19
ruins_at_08e3:
    movsx eax, word ptr [_inita]
    push esi
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    push edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    call BuildRex_
    {disp32} jmp ruins_at_0b19
ruins_at_091d:
    movsx eax, word ptr [_inita]
    push esi
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    push edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    call BuildSet_
    {disp32} jmp ruins_at_0b19
ruins_at_0957:
    movsx eax, word ptr [_inita]
    push esi
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    push edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    call BuildQueen_
    {disp32} jmp ruins_at_0b19
ruins_at_0991:
    movsx eax, word ptr [_inita]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ecx, dword ptr [_inity]
    push edx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov ebx, dword ptr [_initx]
    push ebp
    {noimm8s} mov edx, 0xffffffff
    xor eax, eax
ruins_at_09c3:
    call BuildRoach_
    {disp32} jmp ruins_at_0b19
ruins_at_09cd:
    movsx eax, word ptr [_inita]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ecx, dword ptr [_inity]
    push edx
    mov edi, dword ptr [edx + eax*4 + _sector + 16]
    mov ebx, dword ptr [_initx]
    push edi
    {noimm8s} mov edx, 0xffffffff
    {noimm8s} mov eax, 1
    jmp ruins_at_09c3
ruins_at_0a04:
    movsx eax, word ptr [_inita]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    push edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    {noimm8s} sub ecx, 0x6400
    call BuildWasp_
    {disp32} jmp ruins_at_0b19
ruins_at_0a43:
    movsx eax, word ptr [_inita]
    push esi
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    push edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    call BuildScorp_
    {disp32} jmp ruins_at_0b19
ruins_at_0a7d:
    movsx eax, word ptr [_inita]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_inity]
    push edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov eax, 0xffffffff
    mov edx, dword ptr [_initx]
    call BuildRat_
    jmp ruins_at_0b19
ruins_at_0ab3:
    {noimm8s} mov edi, OFFSET FLAT:_sHollyStr
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    jne ruins_at_0adf
    {noimm8s} push OFFSET FLAT:__nullarea + 36
    xor eax, eax
    push 1
    mov word ptr [_bHolly], ax
    call StatusMessage_
    add esp, 8
    jmp ruins_at_0b19
ruins_at_0adf:
    xor ebx, ebx
    jmp ruins_at_0b0e
ruins_at_0ae3:
    movsx edx, word ptr [_nFirstPassword]
    add edx, ebx
    shl edx, 2
    {noimm8s} mov eax, OFFSET FLAT:_sHollyStr
    mov edx, dword ptr [edx + _gString]
    call strcmp_
    test eax, eax
    jne ruins_at_0b0d
    movsx eax, bx
    call DoPassword_
    jmp ruins_at_0b19
ruins_at_0b0d:
    inc ebx
ruins_at_0b0e:
    movsx eax, word ptr [_nPasswordCount]
    cmp ebx, eax
    jl ruins_at_0ae3
ruins_at_0b19:
    xor bl, bl
    mov byte ptr [_sHollyStr], bl
    jmp ruins_at_0b7d
ruins_at_0b23:
    cmp edx, 8
    jne ruins_at_0b54
    {noimm8s} mov edi, OFFSET FLAT:_sHollyStr
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    je ruins_at_0b7d
    {noimm8s} mov edi, OFFSET FLAT:_sHollyStr
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    xor al, al
    mov byte ptr [ecx + _worktile + 41127], al
    jmp ruins_at_0b7d
ruins_at_0b54:
    {noimm8s} mov edi, OFFSET FLAT:_sHollyStr
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    cmp ecx, 0x27
    jae ruins_at_0b7d
    mov eax, edx
    call _toupper_
    xor bh, bh
    mov byte ptr [ecx + _sHollyStr], al
    mov byte ptr [ecx + _sHollyStr + 1], bh
ruins_at_0b7d:
    movsx edx, byte ptr [esp]
    mov eax, edx
    call isalpha_
    test eax, eax
    {disp32} je ruins_at_0c2a
    mov eax, edx
    call _toupper_
    movsx ebx, word ptr [_nCodeMin]
    mov ch, al
    mov eax, ebx
    mov edx, ebx
    shl eax, 2
    dec edx
    jmp ruins_at_0c0b
ruins_at_0baa:
    movsx esi, word ptr [_nCodeIndex]
    mov edi, dword ptr [eax + _gString]
    mov cl, byte ptr [edi + esi]
    cmp ch, cl
    jne ruins_at_0bef
    mov ax, word ptr [_nCodeIndex]
    inc eax
    mov word ptr [_nCodeIndex], ax
    cwde
    mov word ptr [_nCodeMin], bx
    cmp byte ptr [edi + eax], 0
    jne ruins_at_0c16
    sub bx, word ptr [_nFirstPassword]
    movsx eax, bx
    call DoPassword_
    call ResetPassword_
    jmp ruins_at_0c16
ruins_at_0bef:
    jle ruins_at_0bfd
    mov esi, ebx
    inc esi
    mov word ptr [_nCodeMin], si
    jmp ruins_at_0c06
ruins_at_0bfd:
    jge ruins_at_0c06
    mov word ptr [_nCodeMax], dx
ruins_at_0c06:
    add eax, 4
    inc edx
    inc ebx
ruins_at_0c0b:
    movsx esi, word ptr [_nCodeMax]
    cmp ebx, esi
    jle ruins_at_0baa
ruins_at_0c16:
    mov ax, word ptr [_nCodeMin]
    cmp ax, word ptr [_nCodeMax]
    jle ruins_at_0c2a
    call ResetPassword_
ruins_at_0c2a:
    add esp, 4
ruins_at_0c2d:
    pop ebp
ruins_at_0c2e:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
DoCredits_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    call NoClip_
    {noimm8s} mov eax, 0x13
    call playcdtrack_
    xor eax, eax
    xor edx, edx
    call FadeOut_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 71
    mov dword ptr [esp + 8], edx
    call FindGString_
    mov esi, eax
ruins_at_0c65:
    movsx eax, si
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 79
    mov eax, dword ptr [eax*4 + _gString]
    call strcmp_
    test eax, eax
    {disp32} je ruins_at_0d6b
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    mov ebx, esi
ruins_at_0c8f:
    movsx edi, si
    mov edi, dword ptr [edi*4 + _gString]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    je ruins_at_0caa
    inc esi
    jmp ruins_at_0c8f
ruins_at_0caa:
    mov eax, esi
    sub eax, ebx
    dec eax
    imul eax, eax, 0xa
    movsx edx, ax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx ebp, bx
    {noimm8s} mov edx, 0x64
    mov edi, ebp
    sub edx, eax
    shl edi, 2
    mov dword ptr [esp + 4], edx
    jmp ruins_at_0d15
ruins_at_0cd3:
    movsx eax, word ptr [esp + 4]
    mov ebx, dword ptr [edi + _gString]
    mov dword ptr [esp], eax
    mov eax, ebx
    call MyGetStringWidth_
    movsx edx, ax
    {noimm8s} mov eax, 0x140
    sub eax, edx
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    xor ecx, ecx
    mov edx, dword ptr [esp]
    cwde
    call myprintext_
    mov ecx, dword ptr [esp + 4]
    add edi, 4
    add ecx, 0xa
    inc ebp
    mov dword ptr [esp + 4], ecx
ruins_at_0d15:
    movsx eax, si
    cmp ebp, eax
    jl ruins_at_0cd3
    call nextpage_
    inc esi
    call FadeIn_
    mov edx, dword ptr [_totalclock]
    {noimm8s} add edx, 0x258
ruins_at_0d33:
    cmp edx, dword ptr [_totalclock]
    jle ruins_at_0d5f
    cmp byte ptr [_KB_KeyDown + 88], 0
    je ruins_at_0d33
    mov edi, dword ptr [esp + 8]
    inc edi
    xor bh, bh
    mov dword ptr [esp + 8], edi
    mov byte ptr [_KB_KeyDown + 88], bh
    movsx eax, di
    cmp eax, 5
    jg ruins_at_0d9d
    jmp ruins_at_0d33
ruins_at_0d5f:
    xor eax, eax
    call FadeOut_
    {disp32} jmp ruins_at_0c65
ruins_at_0d6b:
    call CDplaying_
    test eax, eax
    je ruins_at_0d98
    cmp byte ptr [_KB_KeyDown + 88], 0
    je ruins_at_0d6b
    mov ebx, dword ptr [esp + 8]
    inc ebx
    xor dl, dl
    mov dword ptr [esp + 8], ebx
    mov byte ptr [_KB_KeyDown + 88], dl
    movsx eax, bx
    cmp eax, 5
    jg ruins_at_0d9d
    jmp ruins_at_0d6b
ruins_at_0d98:
    call Clip_
ruins_at_0d9d:
    add esp, 0xc
    {disp32} jmp ruins_at_0c2d
FinishLevel_:
    push ebx
    push edx
    push esi
    push edi
    mov ax, word ptr [_levelnum]
    cmp ax, word ptr [_nBestLevel]
    jle ruins_at_0dbf
    dec eax
    mov word ptr [_nBestLevel], ax
ruins_at_0dbf:
    mov ax, word ptr [_levelnum]
    inc eax
    xor ebx, ebx
    mov word ptr [_levelnew], ax
    call StopAllSounds_
    {noimm8s} mov eax, 4
    mov word ptr [_bCamera], bx
    mov word ptr [_bMapMode], bx
    call EraseScreen_
    {noimm8s} mov eax, 1
    call SetLocalChan_
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jne ruins_at_0e08
    call DoFailedFinalScene_
    jmp ruins_at_0e17
ruins_at_0e08:
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 118]
    call PlayLocalSound_
ruins_at_0e17:
    xor eax, eax
    call SetLocalChan_
    call nextpage_
    {noimm8s} mov eax, 0xc
    call WaitTicks_
    call WaitVBL_
    call RefreshBackground_
    call RefreshStatus_
    call DrawView_
    call nextpage_
    {noimm8s} mov eax, 1
    call FadeOut_
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    mov si, word ptr [_levelnum]
    test si, si
    jne ruins_at_0e74
    mov word ptr [_nPlayerLives], si
    pop edi
    pop esi
    pop edx
    pop ebx
    ret
ruins_at_0e74:
    movsx eax, si
    call DoAfterCinemaScene_
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jne ruins_at_0e99
    {noimm8s} mov edi, 0x64
    call DoCredits_
    mov word ptr [_levelnew], di
ruins_at_0e99:
    pop edi
    pop esi
ruins_at_0e9b:
    pop edx
    pop ebx
    ret
WritePlaybackInputs_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_moveframes
    mov ecx, dword ptr [_vcrfp]
    call fwrite_
    {noimm8s} mov ebx, 0x20
    mov eax, dword ptr [_nLocalPlayer]
    {noimm8s} mov edx, 1
    shl eax, 5
    mov ecx, dword ptr [_vcrfp]
    {noimm8s} add eax, OFFSET FLAT:_sPlayerInput
    call fwrite_
    pop edx
    pop ecx
    pop ebx
    ret
ReadPlaybackInputs_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_moveframes
    mov ecx, dword ptr [_vcrfp]
    call fread_
    test eax, eax
    jne ruins_at_0f23
    mov eax, dword ptr [_vcrfp]
    xor edx, edx
    call fclose_
    mov dword ptr [_vcrfp], edx
    xor edx, edx
    xor eax, eax
    mov word ptr [_bPlayback], dx
    pop edx
    pop ecx
    pop ebx
    ret
ruins_at_0f23:
    {noimm8s} mov ebx, 0x20
    mov eax, dword ptr [_nLocalPlayer]
    {noimm8s} mov edx, 1
    shl eax, 5
    mov ecx, dword ptr [_vcrfp]
    {noimm8s} add eax, OFFSET FLAT:_sPlayerInput
    call fread_
    mov eax, dword ptr [_nLocalPlayer]
    mov edx, dword ptr [_nLocalPlayer]
    shl eax, 5
    shl edx, 4
    mov cx, word ptr [eax + _sPlayerInput + 12]
    {noimm8s} mov eax, 1
    mov word ptr [_besttarget], cx
    mov word ptr [edx + _Ra + 8], cx
    pop edx
    pop ecx
    pop ebx
    ret
SetHiRes_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov edx, 0x280
    {noimm8s} mov ebx, 0x190
    {noimm8s} mov ecx, 1
    mov word ptr [_nScreenWidth], dx
    mov word ptr [_nScreenHeight], bx
    mov word ptr [_bHiRes], cx
    pop edx
    pop ecx
    pop ebx
    ret
DoClockBeep_:
    push ebx
    push edx
    movsx ebx, word ptr [_headspritestat + 810]
ruins_at_0fa8:
    cmp ebx, -1
    {disp32} je ruins_at_0e9b
    movsx eax, word ptr [_StaticSound + 148]
    mov edx, ebx
    call PlayFX2_
    movsx ebx, word ptr [ebx*2 + _nextspritestat]
    jmp ruins_at_0fa8
DoRedAlert_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push eax
    test ax, ax
    je ruins_at_0fec
    {noimm8s} mov ebx, 0x45
    {noimm8s} mov ecx, 0x1e
    mov word ptr [_nAlarmTicks], bx
    mov word ptr [_nRedTicks], cx
ruins_at_0fec:
    movsx edi, word ptr [_headspritestat + 810]
ruins_at_0ff3:
    cmp edi, -1
    {disp32} je ruins_at_0207
    cmp word ptr [esp], 0
    je ruins_at_1050
    imul esi, edi, 0x2b
    movsx eax, word ptr [esi + _sprite + 33]
    mov ecx, dword ptr [esi + _sprite + 8]
    mov ebx, dword ptr [esi + _sprite + 4]
    push eax
    xor eax, eax
    mov edx, dword ptr [esi + _sprite]
    mov ax, word ptr [_StaticSound + 146]
    call PlayFXAtXYZ_
    {noimm8s} push 0x80
    mov ecx, dword ptr [esi + _sprite + 8]
    mov ebx, dword ptr [esi + _sprite + 4]
    mov edx, dword ptr [esi + _sprite]
    movsx eax, word ptr [esi + _sprite + 33]
    call AddFlash_
ruins_at_1050:
    movsx edi, word ptr [edi*2 + _nextspritestat]
    jmp ruins_at_0ff3
DrawClock_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} mov eax, 0xe13
    call loadtile_
    cmp word ptr [_nRedTicks], 0
    {noimm8s} mov edx, 0xff
    {noimm8s} mov ebx, 0x1000
    mov eax, dword ptr [_waloff + 14412]
    call memset_
    mov eax, dword ptr [_lCountDown]
    mov edx, eax
    {noimm8s} mov ebx, 0x1e
    sar edx, 0x1f
    idiv ebx
    mov esi, eax
    movsx eax, word ptr [_nClockVal]
    {noimm8s} mov ebp, 0x31
    cmp esi, eax
    je ruins_at_10b5
    mov word ptr [_nClockVal], si
    call DoClockBeep_
ruins_at_10b5:
    test esi, esi
    je ruins_at_1113
    mov edi, esi
    and edi, 0xf
    movsx edx, word ptr [edi*2 + _tilesizy + 7210]
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov ecx, 0x20
    movsx edx, word ptr [edi*2 + _tilesizx + 7210]
    sub ecx, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov ebx, ebp
    {noimm8s} add edi, 0xe15
    {noimm8s} mov edx, 0xe13
    sub ebx, eax
    mov eax, edi
    call CopyTileToBitmap_
    mov edx, esi
    mov eax, esi
    sar edx, 0x1f
    shl edx, 4
    {load} sbb eax, edx
    sar eax, 4
    sub ebp, 0xf
    mov esi, eax
    jmp ruins_at_10b5
ruins_at_1113:
    call DoEnergyTile_
    {disp32} jmp ruins_at_0c2d
    {disp8} lea eax, [eax]
ruins_dispatch_1120:
    .long ruins_at_12c5
ruins_dispatch_1124:
    .long ruins_at_12c5
ruins_dispatch_1128:
    .long ruins_at_12c5
ruins_dispatch_112c:
    .long ruins_at_12c5
ruins_dispatch_1130:
    .long ruins_at_21bf
ruins_dispatch_1134:
    .long ruins_at_178f
ruins_dispatch_1138:
    .long ruins_at_1fab
ruins_dispatch_113c:
    .long ruins_at_1fdb
main_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    push eax
    mov ebp, edx
    xor edx, edx
    {noimm8s} mov esi, 1
    mov dword ptr [esp + 4], edx
    mov word ptr [_levelnew], si
    mov word ptr [_wConsoleNode], dx
    mov edi, esi
    {disp32} jmp ruins_at_1442
ruins_at_116b:
    {disp8} mov ecx, dword ptr [ebp + eax*4]
    movsx eax, byte ptr [ecx]
    cmp eax, 0x2f
    {disp32} jne ruins_at_1441
    inc ecx
    mov eax, ecx
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 83
    call _strlwr_
    mov eax, ecx
    call strcmp_
    test eax, eax
    jne ruins_at_11a1
    {noimm8s} mov word ptr [_bNoCreatures], 1
    {disp32} jmp ruins_at_1441
ruins_at_11a1:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 95
    mov eax, ecx
    call strcmp_
    test eax, eax
    jne ruins_at_11bf
    {noimm8s} mov word ptr [_bNoSound], 1
    {disp32} jmp ruins_at_1441
ruins_at_11bf:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 103
    mov eax, ecx
    call strcmp_
    test eax, eax
    jne ruins_at_1216
    cmp word ptr [_bPlayback], 0
    {disp32} jne ruins_at_1441
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 110
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 114
    call fopen_
    mov dword ptr [_vcrfp], eax
    test eax, eax
    jne ruins_at_1208
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 123
ruins_at_11fa:
    push eax
    call printf_
    add esp, 4
    {disp32} jmp ruins_at_1441
ruins_at_1208:
    {noimm8s} mov word ptr [_bRecord], 1
    {disp32} jmp ruins_at_1441
ruins_at_1216:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 159
    mov eax, ecx
    call strcmp_
    test eax, eax
    jne ruins_at_1266
    cmp word ptr [_bRecord], 0
    {disp32} jne ruins_at_1441
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 168
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 114
    call fopen_
    mov dword ptr [_vcrfp], eax
    test eax, eax
    jne ruins_at_1253
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 171
    jmp ruins_at_11fa
ruins_at_1253:
    {noimm8s} mov ebx, 1
    xor esi, esi
    mov word ptr [_bPlayback], bx
    {disp32} jmp ruins_at_1441
ruins_at_1266:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 216
    mov eax, ecx
    call strncmp_
    test eax, eax
    jne ruins_at_12e4
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 1
    {noimm8s} mov esi, 2
    add ecx, 4
    mov word ptr [_bSerialPlay], bx
    mov dword ptr [_nNetPlayerCount], edx
    mov word ptr [_nTotalPlayers], si
    mov dh, byte ptr [ecx]
    xor esi, esi
    test dh, dh
    je ruins_at_12c5
    movsx ax, dh
    sub eax, 0x30
    sub eax, ebx
    {noimm8s} cmp ax, 3
    ja ruins_at_12c5
    {noimm8s} and eax, 0xffff
    jmp dword ptr cs:[eax*4 + ruins_dispatch_1120]
ruins_at_12c5:
    cmp word ptr [_forcelevel], 0
ruins_at_12cd:
    {disp32} jge ruins_at_1441
    mov ax, word ptr [_levelnew]
    mov word ptr [_forcelevel], ax
    {disp32} jmp ruins_at_1441
ruins_at_12e4:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 221
    mov eax, ecx
    call strcmp_
    test eax, eax
    jne ruins_at_132c
    {noimm8s} mov ecx, 1
    {noimm8s} mov eax, 1
    mov dx, word ptr [_forcelevel]
    mov word ptr [_bModemPlay], cx
    mov esi, ecx
    mov word ptr [_bSerialPlay], cx
    mov dword ptr [_nNetPlayerCount], eax
    {noimm8s} mov eax, 2
    xor esi, ecx
    mov word ptr [_nTotalPlayers], ax
    test dx, dx
    jmp ruins_at_12cd
ruins_at_132c:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 227
    mov eax, ecx
    call _stricmp_
    test eax, eax
    jne ruins_at_1368
    {noimm8s} mov esi, 0xffffffff
    mov ax, word ptr [_levelnew]
    mov dword ptr [_nNetPlayerCount], esi
    xor esi, esi
    mov word ptr [_forcelevel], ax
    mov word ptr [_bModemPlay], si
    mov word ptr [_bSerialPlay], si
    {disp32} jmp ruins_at_1441
ruins_at_1368:
    movsx eax, byte ptr [ecx]
    call _tolower_
    cmp eax, 0x68
    jb ruins_at_138c
    jbe ruins_at_1396
    cmp eax, 0x73
    {disp32} jb ruins_at_1411
    jbe ruins_at_13a0
    cmp eax, 0x74
    je ruins_at_13b3
    {disp32} jmp ruins_at_1411
ruins_at_138c:
    cmp eax, 0x63
    je ruins_at_13e2
    {disp32} jmp ruins_at_1411
ruins_at_1396:
    call SetHiRes_
    {disp32} jmp ruins_at_1441
ruins_at_13a0:
    lea eax, [ecx + 1]
    call atoi_
    mov word ptr [_socket], ax
    {disp32} jmp ruins_at_1441
ruins_at_13b3:
    lea eax, [ecx + 1]
    call atoi_
    mov dword ptr [_nNetTime], eax
    test eax, eax
    jg ruins_at_13d1
    xor ecx, ecx
ruins_at_13c6:
    mov dword ptr [_nNetTime], ecx
    {disp32} jmp ruins_at_1441
ruins_at_13d1:
    mov ecx, eax
    shl ecx, 3
    sub ecx, eax
    shl ecx, 5
    add ecx, eax
    shl ecx, 3
    jmp ruins_at_13c6
ruins_at_13e2:
    inc ecx
    movsx eax, byte ptr [ecx]
    cmp eax, 0x64
    jne ruins_at_1441
    inc ecx
    movsx eax, byte ptr [ecx]
    cmp eax, 0x6f
    jne ruins_at_1441
    inc ecx
    movsx eax, byte ptr [ecx]
    cmp eax, 0x66
    jne ruins_at_1441
    inc ecx
    movsx eax, byte ptr [ecx]
    cmp eax, 0x66
    jne ruins_at_1441
    {noimm8s} mov word ptr [_bNoCDCheck], 1
    jmp ruins_at_1441
ruins_at_1411:
    movsx eax, byte ptr [ecx]
    call isdigit_
    test eax, eax
    je ruins_at_1441
    mov eax, ecx
    call atoi_
    mov word ptr [_levelnew], ax
    mov word ptr [_forcelevel], ax
    cwde
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 235
    xor esi, esi
    call printf_
    add esp, 8
ruins_at_1441:
    inc edi
ruins_at_1442:
    mov edx, dword ptr [esp]
    movsx eax, di
    cmp eax, edx
    {disp32} jl ruins_at_116b
    cmp dword ptr [_nNetPlayerCount], 0
    je ruins_at_146e
    movsx eax, word ptr [_forcelevel]
    cmp eax, -1
    jne ruins_at_146e
    {noimm8s} mov word ptr [_forcelevel], 1
ruins_at_146e:
    xor ecx, ecx
ruins_at_1470:
    lea eax, [ecx - 1]
    jmp ruins_at_1486
ruins_at_1475:
    mov edx, dword ptr [ecx*4 + _gString]
    cmp edx, dword ptr [eax*4 + _gString]
    je ruins_at_148a
    dec eax
ruins_at_1486:
    test eax, eax
    jge ruins_at_1475
ruins_at_148a:
    test eax, eax
    jge ruins_at_14c8
    xor ebx, ebx
    jmp ruins_at_149a
ruins_at_1492:
    mov dl, byte ptr [eax]
    xor dl, 0xff
    inc ebx
    mov byte ptr [eax], dl
ruins_at_149a:
    mov edx, ecx
    shl edx, 2
    mov edi, dword ptr [edx + _gString]
    lea eax, [edi + ebx]
    cmp byte ptr [eax], 0
    jne ruins_at_1492
    mov eax, edi
    call _strupr_
    mov eax, dword ptr [edx + _gString]
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 259
    call strcmp_
    test eax, eax
    je ruins_at_14cb
ruins_at_14c8:
    inc ecx
    jmp ruins_at_1470
ruins_at_14cb:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 263
    call FindGString_
    mov word ptr [_nItemTextIndex], ax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 269
    call FindGString_
    mov word ptr [_nFirstPassword], ax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 279
    call FindGString_
    mov word ptr [_nFirstPassInfo], ax
    xor eax, eax
    mov word ptr [_nPasswordCount], ax
    jmp ruins_at_150c
ruins_at_1505:
    inc word ptr [_nPasswordCount]
ruins_at_150c:
    movsx edx, word ptr [_nFirstPassword]
    movsx edi, word ptr [_nPasswordCount]
    add edi, edx
    shl edi, 2
    mov edi, dword ptr [edi + _gString]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    jne ruins_at_1505
    call ResetPassword_
    call initcdaudio_
    mov word ptr [_nCDTracks], ax
    xor eax, eax
    call GetCurPal_
    call LoadConfig_
    cmp dword ptr [_nNetPlayerCount], -1
    jne ruins_at_157b
    movsx eax, word ptr [_nCfgNetPlayers]
    dec eax
    mov dword ptr [_nNetPlayerCount], eax
    mov dx, word ptr [_nTotalPlayers]
    mov ax, word ptr [_nNetPlayerCount]
    add edx, eax
    mov word ptr [_nTotalPlayers], dx
ruins_at_157b:
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} je ruins_at_161b
    mov ax, word ptr [_nStartLevel]
    mov word ptr [_forcelevel], ax
    mov eax, dword ptr [_nTimeLimit]
    mov ecx, eax
    shl ecx, 3
    sub ecx, eax
    shl ecx, 5
    add ecx, eax
    shl ecx, 3
    mov dword ptr [_nNetTime], ecx
    test ecx, ecx
    jne ruins_at_15bc
    {noimm8s} mov dword ptr [_nNetTime], 0xffffffff
ruins_at_15bc:
    cmp word ptr [_bSerialPlay], 0
    jne ruins_at_161b
    movsx edx, word ptr [_nTotalPlayers]
    movsx eax, word ptr [_socket]
    call InitNet_
    test ax, ax
    jne ruins_at_1604
    call AbortNetworkPlay_
    {noimm8s} push OFFSET FLAT:__nullarea + 288
    call DebugOut_
    add esp, 4
    {noimm8s} push OFFSET FLAT:__nullarea + 288
    call printf_
    add esp, 4
    {noimm8s} mov eax, 0x3c
    jmp ruins_at_1616
ruins_at_1604:
    {noimm8s} push OFFSET FLAT:__nullarea + 310
    call DebugOut_
    add esp, 4
    {noimm8s} mov eax, 0x1e
ruins_at_1616:
    call WaitTicks_
ruins_at_161b:
    xor eax, eax
    call FadeOut_
    call InstallEngine_
    call KB_Startup_
    call SetupInput_
    call InitView_
    call myloadconfig_
    call InitFX_
    movsx eax, word ptr [_gMusicVolume]
    call setCDaudiovolume_
    call LoadSequences_
    call InitStatus_
    call inittimer_
    xor eax, eax
    jmp ruins_at_166d
ruins_at_165f:
    {noimm8s} mov ebx, 3
    inc eax
    mov word ptr [edx*2 + _nPlayerLives], bx
ruins_at_166d:
    movsx edx, ax
    cmp edx, 0x10
    jl ruins_at_165f
    xor ecx, ecx
    mov word ptr [_nBestLevel], cx
    call UpdateScreenSize_
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    call ResetEngine_
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    call ResetView_
    call GrabPalette_
    cmp word ptr [_bSerialPlay], 0
    je ruins_at_16ca
    call InitSerial_
    test eax, eax
    jne ruins_at_16ca
    {noimm8s} push OFFSET FLAT:__nullarea + 334
    call bail2dos_
    add esp, 4
ruins_at_16ca:
    test si, si
    je ruins_at_16e6
ruins_at_16cf:
    cmp word ptr [esp + 4], 0
    jne ruins_at_16e6
    call DoTitle_
    {noimm8s} mov dword ptr [esp + 4], 1
    jmp ruins_at_16cf
ruins_at_16e6:
    movsx eax, word ptr [_forcelevel]
    cmp eax, -1
    jle ruins_at_1703
    mov ax, word ptr [_forcelevel]
    mov word ptr [_levelnew], ax
    {disp32} jmp ruins_at_178f
ruins_at_1703:
    cmp word ptr [_bPlayback], 0
    {disp32} jne ruins_at_178f
ruins_at_1711:
    {noimm8s} mov edi, 0xffffffff
    xor eax, eax
    mov word ptr [_SavePosition], di
    call Menu_
    mov dword ptr [esp + 8], eax
    test ax, ax
    jl ruins_at_1743
    {disp32} jle ruins_at_21bf
    {noimm8s} cmp ax, 3
    jl ruins_at_178f
    jle ruins_at_174a
    {noimm8s} cmp ax, 9
    je ruins_at_1755
    jmp ruins_at_178f
ruins_at_1743:
    cmp ax, di
    je ruins_at_1711
    jmp ruins_at_178f
ruins_at_174a:
    xor ebx, ebx
    mov word ptr [_forcelevel], bx
    jmp ruins_at_17b3
ruins_at_1755:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 168
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 352
    call fopen_
    mov dword ptr [_vcrfp], eax
    test eax, eax
    je ruins_at_1711
    xor eax, eax
    call InitRandom_
    {noimm8s} mov eax, 1
    mov word ptr [_bInDemo], ax
    mov word ptr [_bPlayback], ax
    call KB_FlushKeyboardQueue_
    call KB_ClearKeysDown_
ruins_at_178f:
    {noimm8s} mov ebx, 1
    mov ecx, dword ptr [_nNetPlayerCount]
    mov word ptr [_levelnew], bx
    mov word ptr [_levelnum], bx
    test ecx, ecx
    jne ruins_at_17b3
    xor eax, eax
    call FadeOut_
ruins_at_17b3:
    xor esi, esi
    xor edx, edx
    mov word ptr [_bCamera], si
    call ClearCinemaSeen_
    {noimm8s} mov eax, 0xffffffff
    mov word ptr [_PlayerCount], si
    mov word ptr [_lastlevel], ax
    jmp ruins_at_1829
ruins_at_17d7:
    call GrabPlayer_
    mov ebx, eax
    test ax, ax
    jge ruins_at_17f0
    {noimm8s} push OFFSET FLAT:__nullarea + 361
    call bail2dos_
    add esp, 4
ruins_at_17f0:
    movsx ecx, bx
    mov eax, ecx
    call InitPlayerInventory_
    mov eax, ecx
    mov cx, word ptr [_wConsoleNode]
    shl eax, 6
    cmp dx, cx
    jne ruins_at_1816
    {noimm8s} mov word ptr [eax + _PlayerList + 10], 0xfffd
    jmp ruins_at_1828
ruins_at_1816:
    cmp dword ptr [_nNetPlayerCount], 0
    je ruins_at_1828
    {noimm8s} mov word ptr [eax + _PlayerList + 10], 0xfffc
ruins_at_1828:
    inc edx
ruins_at_1829:
    cmp dx, word ptr [_nTotalPlayers]
    jl ruins_at_17d7
    xor esi, esi
    mov cx, word ptr [_bPlayback]
    mov dword ptr [_nNetMoves], esi
    test cx, cx
    je ruins_at_186a
    mov eax, dword ptr [_vcrfp]
    call GameLoad2_
    movsx ax, byte ptr [_GameStats]
    mov word ptr [_levelnew], ax
    mov word ptr [_levelnum], ax
    mov word ptr [_forcelevel], ax
ruins_at_186a:
    movsx eax, word ptr [_forcelevel]
    cmp eax, -1
    jle ruins_at_18c0
    mov ax, word ptr [_forcelevel]
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [_levelnew], ax
    call UpdateInputs_
    mov si, word ptr [_bRecord]
    mov word ptr [_forcelevel], cx
    test si, si
    {disp32} je ruins_at_19e1
    cmp word ptr [_bInDemo], 0
    {disp32} jne ruins_at_19e1
    mov eax, dword ptr [_vcrfp]
    call GameSave2_
    {disp32} jmp ruins_at_19e1
ruins_at_18c0:
    call UpdateInputs_
    {noimm8s} mov edi, 1
    movsx eax, word ptr [esp + 8]
    mov dword ptr [_nNetMoves], edi
    cmp eax, 2
    jne ruins_at_1908
    {noimm8s} mov esi, 1
    movsx eax, word ptr [_SavePosition]
    mov word ptr [_levelnew], si
    mov word ptr [_levelnum], si
    call GameLoad_
    mov word ptr [_levelnew], ax
    {noimm8s} mov word ptr [_lastlevel], 0xffff
ruins_at_1908:
    cmp word ptr [_bRecord], 0
    je ruins_at_1926
    cmp word ptr [_bInDemo], 0
    jne ruins_at_1926
    mov eax, dword ptr [_vcrfp]
    call GameSave2_
ruins_at_1926:
    mov ax, word ptr [_levelnew]
    dec eax
    mov word ptr [_nBestLevel], ax
ruins_at_1933:
    mov eax, dword ptr [_nLocalPlayer]
    cmp word ptr [eax*2 + _nPlayerLives], 0
    {disp32} jle ruins_at_1711
    movsx eax, word ptr [_levelnew]
    cmp eax, 0x63
    {disp32} jg ruins_at_21bf
    cmp word ptr [_bInDemo], 0
    jne ruins_at_198c
    mov dx, word ptr [_levelnew]
    cmp dx, word ptr [_nBestLevel]
    jle ruins_at_198c
    test dx, dx
    je ruins_at_198c
    cmp eax, 0x14
    jg ruins_at_198c
    movsx eax, word ptr [_SavePosition]
    cmp eax, -1
    jle ruins_at_198c
    call GameSave_
ruins_at_198c:
    cmp dword ptr [_nNetPlayerCount], 0
    jne ruins_at_19cc
    cmp word ptr [_bPlayback], 0
    jne ruins_at_19cc
    mov cx, word ptr [_levelnew]
    test cx, cx
    jle ruins_at_19cc
    movsx edx, cx
    cmp edx, 0x14
    jg ruins_at_19cc
    movsx ebx, word ptr [_nBestLevel]
    movsx eax, word ptr [_levelnum]
    call showmap_
    mov word ptr [_levelnew], ax
ruins_at_19cc:
    mov ax, word ptr [_levelnew]
    cmp ax, word ptr [_nBestLevel]
    jle ruins_at_19e1
    mov word ptr [_nBestLevel], ax
ruins_at_19e1:
    movsx eax, word ptr [_levelnew]
    cmp eax, -1
    {disp32} je ruins_at_1a6f
    call CDplaying_
    test eax, eax
    je ruins_at_19ff
    call fadecdaudio_
ruins_at_19ff:
    call CheckCD_
    movsx eax, word ptr [_levelnew]
    cmp eax, 0x14
    jne ruins_at_1a36
    {noimm8s} mov eax, 0x6978
    {noimm8s} mov ecx, 0x1e
    xor esi, esi
    mov dword ptr [_lCountDown], eax
    mov word ptr [_nAlarmTicks], cx
    mov word ptr [_nRedTicks], si
    mov word ptr [_nClockVal], si
ruins_at_1a36:
    movsx eax, word ptr [_levelnew]
    call LoadLevel_
    test ax, ax
    jne ruins_at_1a61
    movsx eax, word ptr [_levelnew]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 388
    call DebugOut_
    add esp, 8
    {disp32} jmp ruins_at_21bf
ruins_at_1a61:
    {noimm8s} mov word ptr [_levelnew], 0xffff
    {disp32} jmp ruins_at_19e1
ruins_at_1a6f:
    cmp dword ptr [_nNetPlayerCount], 0
    jne ruins_at_1aac
    mov ax, word ptr [_lastlevel]
    cmp ax, word ptr [_levelnum]
    jne ruins_at_1aac
    {noimm8s} push OFFSET FLAT:_inita
    {noimm8s} mov ecx, OFFSET FLAT:_initz
    {noimm8s} mov ebx, OFFSET FLAT:_inity
    {noimm8s} mov edx, OFFSET FLAT:_initx
    {noimm8s} push OFFSET FLAT:_initsect
    movsx eax, word ptr [_nLocalPlayer]
    call RestoreSavePoint_
ruins_at_1aac:
    mov ax, word ptr [_levelnum]
    xor edi, edi
    mov word ptr [_lastlevel], ax
    jmp ruins_at_1af7
ruins_at_1abc:
    movsx eax, word ptr [_inita]
    mov ecx, dword ptr [_initz]
    mov ebx, dword ptr [_inity]
    push eax
    movsx eax, word ptr [_initsect]
    movsx esi, di
    push eax
    mov edx, dword ptr [_initx]
    mov eax, esi
    call SetSavePoint_
    mov eax, esi
    call RestartPlayer_
    mov eax, esi
    inc edi
    call InitPlayerKeys_
ruins_at_1af7:
    cmp di, word ptr [_nTotalPlayers]
    jl ruins_at_1abc
    call UpdateScreenSize_
    xor ecx, ecx
    xor edx, edx
    mov word ptr [_fps], cx
    mov word ptr [_lastfps], cx
    call InitStatus_
    call ResetView_
    call ResetEngine_
    xor eax, eax
    xor edi, edi
    mov dword ptr [_totalmoves], eax
    call GrabPalette_
    call ResetMoveFifo_
    mov dword ptr [_moveframes], edx
    mov word ptr [_bInMove], di
    mov esi, dword ptr [_totalclock]
    mov eax, dword ptr [_movefifoend]
    mov dword ptr [_nPlayerDAng], edx
    mov dword ptr [_lPlayerYVel], edx
    mov dword ptr [_movefifopos], eax
    xor eax, eax
    mov dword ptr [_lPlayerXVel], edx
    mov word ptr [_nCDTrackLength], ax
    call RefreshStatus_
    cmp word ptr [_bSerialPlay], 0
    je ruins_at_1b84
    call ClearSerialInbuf_
ruins_at_1b84:
    cmp word ptr [_levelnew], 0
    {disp32} jge ruins_at_1933
    cmp word ptr [_nCDTrackLength], 0
    jne ruins_at_1be4
    cmp word ptr [_nFreeze], 0
    jne ruins_at_1be4
    mov di, word ptr [_levelnum]
    test di, di
    jne ruins_at_1bb6
    xor eax, eax
    jmp ruins_at_1bb9
ruins_at_1bb6:
    mov eax, edi
    dec eax
ruins_at_1bb9:
    movsx edx, ax
    {noimm8s} mov ebx, 8
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    lea eax, [edx + 0xb]
    call playcdtrack_
    mov word ptr [_nCDTrackLength], ax
    test ax, ax
    jne ruins_at_1be4
    {noimm8s} mov word ptr [_nCDTrackLength], 0xffff
ruins_at_1be4:
    call SetView1_
    call DrawView_
    call UpdateMap_
    cmp word ptr [_bMapMode], 0
    je ruins_at_1c63
    cmp word ptr [_bHiRes], 0
    je ruins_at_1c5e
    mov ax, word ptr [_nViewBottom]
    mov cx, word ptr [_nMaskY]
    cmp ax, cx
    jle ruins_at_1c5e
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    movsx ecx, cx
    call setview_
    call DrawMap_
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call setview_
    jmp ruins_at_1c63
ruins_at_1c5e:
    call DrawMap_
ruins_at_1c63:
    call nextpage_
    call CONTROL_GetButtonInput_
    call CheckKeys_
    call UpdateSounds_
    call FixPalette_
    {noimm8s} mov edi, 1
    mov ax, word ptr [_bPlayback]
    mov word ptr [_bInMove], di
    test ax, ax
    je ruins_at_1cf8
    cmp word ptr [_bInDemo], 0
    je ruins_at_1ca6
    call KB_KeyWaiting_
    test eax, eax
    jne ruins_at_1cb4
ruins_at_1ca6:
    call ReadPlaybackInputs_
    test ax, ax
    {disp32} jne ruins_at_1d89
ruins_at_1cb4:
    call KB_Getch_
    cbw
    test ax, ax
    {disp32} je ruins_at_1d89
    call KB_FlushKeyboardQueue_
    call KB_ClearKeysDown_
    xor ecx, ecx
    mov ebp, dword ptr [_vcrfp]
    mov word ptr [_bPlayback], cx
    mov word ptr [_bInDemo], cx
    test ebp, ebp
    {disp32} je ruins_at_1711
    mov eax, ebp
    call fclose_
    {disp32} jmp ruins_at_1711
ruins_at_1cf8:
    movsx eax, word ptr [_bRecord]
    or eax, dword ptr [_moveframes]
    {disp32} je ruins_at_1d89
    call GetLocalInput_
    mov ecx, dword ptr [_nLocalPlayer]
    shl ecx, 5
    mov eax, dword ptr [_lPlayerXVel]
    mov dword ptr [ecx + _sPlayerInput], eax
    mov eax, dword ptr [_lPlayerYVel]
    mov dx, word ptr [_lLocalCodes]
    mov dword ptr [ecx + _sPlayerInput + 4], eax
    mov ax, word ptr [_lLocalButtons]
    or eax, edx
    mov word ptr [ecx + _sPlayerInput + 10], ax
    xor eax, eax
    mov dword ptr [_lLocalCodes], eax
    mov ax, word ptr [_nPlayerDAng]
    mov word ptr [ecx + _sPlayerInput + 8], ax
    mov ax, word ptr [_besttarget]
    mov edx, eax
    mov word ptr [ecx + _sPlayerInput + 12], ax
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 4
    mov word ptr [eax + _Ra + 8], dx
    mov eax, dword ptr [_nLocalPlayer]
    mov al, byte ptr [eax*2 + _nVertPan]
    mov byte ptr [ecx + _sPlayerInput + 14], al
ruins_at_1d89:
    cmp word ptr [_bRecord], 0
    je ruins_at_1da2
    cmp word ptr [_bInDemo], 0
    jne ruins_at_1da2
    call WritePlaybackInputs_
ruins_at_1da2:
    cmp dword ptr [_nNetPlayerCount], 0
    je ruins_at_1dd1
    cmp dword ptr [_moveframes], 0
    je ruins_at_1dc5
    {noimm8s} mov dword ptr [_moveframes], 1
    call UpdateInputs_
    jmp ruins_at_1df9
ruins_at_1dc5:
    movsx eax, word ptr [_nFreeze]
    cmp eax, 3
    jmp ruins_at_1df9
ruins_at_1dd1:
    cmp word ptr [_bPause], 0
    je ruins_at_1df9
    call ClearAllKeys_
    {noimm8s} mov eax, 0xffffffff
    call WaitAnyKey_
    cwde
    cmp eax, 0x59
    je ruins_at_1df9
    xor edx, edx
    mov word ptr [_bPause], dx
ruins_at_1df9:
    mov eax, dword ptr [_moveframes]
    shl eax, 2
    add esi, eax
ruins_at_1e03:
    mov ebp, dword ptr [_moveframes]
    test ebp, ebp
    {disp32} je ruins_at_1f3c
    cmp word ptr [_levelnew], 0
    {disp32} jge ruins_at_1f3c
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    {disp32} jne ruins_at_1ec9
    mov eax, dword ptr [_lCountDown]
    test eax, eax
    jg ruins_at_1e5c
    xor eax, eax
    jmp ruins_at_1e47
ruins_at_1e3c:
    inc eax
    xor ebx, ebx
    mov word ptr [eax*2 + _nPlayerWeapons + 30], bx
ruins_at_1e47:
    movsx edx, word ptr [_nTotalPlayers]
    cmp eax, edx
    jl ruins_at_1e3c
    call FinishLevel_
    {disp32} jmp ruins_at_1f3c
ruins_at_1e5c:
    mov edx, eax
    sub edx, ebp
    mov dword ptr [_lCountDown], edx
    call DrawClock_
    mov cx, word ptr [_nRedTicks]
    test cx, cx
    je ruins_at_1e94
    mov ax, word ptr [_moveframes]
    mov edi, ecx
    sub edi, eax
    mov word ptr [_nRedTicks], di
    test di, di
    jg ruins_at_1e94
    xor eax, eax
    call DoRedAlert_
ruins_at_1e94:
    mov ax, word ptr [_moveframes]
    mov dx, word ptr [_nAlarmTicks]
    mov bx, word ptr [_nButtonColor]
    sub edx, eax
    sub ebx, eax
    mov word ptr [_nAlarmTicks], dx
    mov word ptr [_nButtonColor], bx
    test dx, dx
    jg ruins_at_1ec9
    {noimm8s} mov eax, 1
    call DoRedAlert_
ruins_at_1ec9:
    call MoveThings_
    mov eax, dword ptr [_nLocalPlayer]
    cmp dword ptr [eax*4 + _totalvel], 0
    jne ruins_at_1ee7
    xor eax, eax
    mov word ptr [_bobangle], ax
    jmp ruins_at_1ef6
ruins_at_1ee7:
    add word ptr [_bobangle], 0x38
    and byte ptr [_bobangle + 1], 7
ruins_at_1ef6:
    mov ecx, dword ptr [_totalmoves]
    mov edi, dword ptr [_moveframes]
    mov ebp, dword ptr [_nNetTime]
    inc ecx
    dec edi
    mov dword ptr [_totalmoves], ecx
    mov dword ptr [_moveframes], edi
    test ebp, ebp
    {disp32} jle ruins_at_1e03
    lea eax, [ebp - 1]
    mov dword ptr [_nNetTime], eax
    test eax, eax
    {disp32} jne ruins_at_1e03
    {noimm8s} mov word ptr [_nFreeze], 3
    {disp32} jmp ruins_at_1e03
ruins_at_1f3c:
    cmp word ptr [_bInDemo], 0
    je ruins_at_1f54
ruins_at_1f46:
    cmp esi, dword ptr [_totalclock]
    jg ruins_at_1f46
    mov esi, dword ptr [_totalclock]
ruins_at_1f54:
    xor ecx, ecx
    mov di, word ptr [_bInDemo]
    mov word ptr [_bInMove], cx
    test di, di
    {disp32} jne ruins_at_2191
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 1
    test al, 1
    {disp32} je ruins_at_2027
    {noimm8s} mov eax, 0x21
    call CONTROL_ClearButton_
    {noimm8s} mov eax, 1
    call Menu_
    mov dword ptr [esp + 8], eax
    {noimm8s} cmp ax, 3
    {disp32} ja ruins_at_201d
    {noimm8s} and eax, 0xffff
    jmp dword ptr cs:[eax*4 + ruins_dispatch_1130]
ruins_at_1fab:
    movsx eax, word ptr [_SavePosition]
    {noimm8s} mov edx, 0xffffffff
    call GameLoad_
    mov word ptr [_levelnew], ax
    mov word ptr [_levelnum], ax
    dec eax
    mov word ptr [_lastlevel], dx
    mov word ptr [_nBestLevel], ax
    {disp32} jmp ruins_at_198c
ruins_at_1fdb:
    cmp word ptr [_levelnum], 0
    je ruins_at_2008
    push 0x1b
    push 0x4e
    push 0xd
    push 0x59
    {noimm8s} push OFFSET FLAT:__nullarea + 412
    {noimm8s} push OFFSET FLAT:__nullarea + 416
    push 4
    push 2
    call Query_
    add esp, 0x20
    test ax, ax
    jne ruins_at_201d
ruins_at_2008:
    xor esi, esi
    mov word ptr [_levelnew], si
    mov word ptr [_levelnum], si
    {disp32} jmp ruins_at_17b3
ruins_at_201d:
    call RefreshStatus_
    {disp32} jmp ruins_at_211a
ruins_at_2027:
    cmp byte ptr [_KB_KeyDown + 105], 0
    je ruins_at_2049
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 435
    xor edx, edx
    call screencapture_
    xor dh, dh
    mov byte ptr [_KB_KeyDown + 105], dh
    {disp32} jmp ruins_at_211a
ruins_at_2049:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x1d
    test al, 1
    je ruins_at_2085
    {noimm8s} mov eax, 0x1d
    call CONTROL_ClearButton_
    cmp word ptr [_nFreeze], 0
    {disp32} jne ruins_at_211a
    cmp word ptr [_bMapMode], 0
    sete al
    xor ah, ah
    mov word ptr [_bMapMode], ax
    {disp32} jmp ruins_at_211a
ruins_at_2085:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x1f
    test al, 1
    je ruins_at_20d1
    mov eax, dword ptr [_ldMapZoom]
    mov ecx, dword ptr [_lMapZoom]
    sub ecx, eax
    mov dword ptr [_lMapZoom], ecx
    cmp ecx, 0x20
    jle ruins_at_20c5
    cmp eax, 0x10
    jle ruins_at_20b9
    lea ebx, [eax - 2]
ruins_at_20b1:
    mov dword ptr [_ldMapZoom], ebx
    jmp ruins_at_211a
ruins_at_20b9:
    {noimm8s} mov dword ptr [_ldMapZoom], 0x10
    jmp ruins_at_211a
ruins_at_20c5:
    {noimm8s} mov dword ptr [_lMapZoom], 0x20
    jmp ruins_at_211a
ruins_at_20d1:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x1e
    test al, 1
    je ruins_at_211a
    mov eax, dword ptr [_ldMapZoom]
    mov ecx, dword ptr [_lMapZoom]
    add ecx, eax
    mov dword ptr [_lMapZoom], ecx
    {noimm8s} cmp ecx, 0x500
    jge ruins_at_2110
    {noimm8s} cmp eax, 0x80
    jge ruins_at_2104
    lea ebx, [eax + 2]
    jmp ruins_at_20b1
ruins_at_2104:
    {noimm8s} mov dword ptr [_ldMapZoom], 0x80
    jmp ruins_at_211a
ruins_at_2110:
    {noimm8s} mov dword ptr [_lMapZoom], 0x500
ruins_at_211a:
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    jle ruins_at_218c
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 5
    test al, 1
    je ruins_at_2150
    movsx eax, word ptr [_nLocalPlayer]
    call SetPrevItem_
    {noimm8s} mov eax, 0x25
ruins_at_2149:
    call CONTROL_ClearButton_
    jmp ruins_at_2191
ruins_at_2150:
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 6
    test al, 1
    je ruins_at_216f
    movsx eax, word ptr [_nLocalPlayer]
    call SetNextItem_
    {noimm8s} mov eax, 0x26
    jmp ruins_at_2149
ruins_at_216f:
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 4
    test al, 1
    je ruins_at_2191
    mov eax, dword ptr [_nLocalPlayer]
    call UseCurItem_
    {noimm8s} mov eax, 0x24
    jmp ruins_at_2149
ruins_at_218c:
    call SetAirFrame_
ruins_at_2191:
    movsx eax, word ptr [_record_mode]
    cmp eax, 3
    jne ruins_at_21b3
    mov eax, dword ptr [_movefifopos]
    cmp eax, dword ptr [_movefifoend]
    jne ruins_at_21b3
    xor edi, edi
    mov word ptr [_levelnew], di
ruins_at_21b3:
    inc word ptr [_fps]
    {disp32} jmp ruins_at_1b84
ruins_at_21bf:
    cmp word ptr [_bRecord], 0
    je ruins_at_21d3
    mov eax, dword ptr [_vcrfp]
    call fclose_
ruins_at_21d3:
    cmp word ptr [_bSerialPlay], 0
    je ruins_at_21e7
    {noimm8s} mov eax, 3
    call SendSerialMove_
ruins_at_21e7:
    call FadeSong_
    call CDplaying_
    test eax, eax
    je ruins_at_21fa
    call fadecdaudio_
ruins_at_21fa:
    call StopAllSounds_
    call StopLocalSound_
    call uninittimer_
    call UnInitFX_
    call mysaveconfig_
    call KB_Shutdown_
    call RemoveEngine_
    call UnInitNet_
    {noimm8s} mov eax, 3
    int 0x10
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
mychangespritesect_:
    movsx edx, dx
    cwde
    {disp32} jmp changespritesect_
mydeletesprite_:
    push edx
    mov edx, eax
    test ax, ax
    jl ruins_at_224b
    cwde
    {noimm8s} cmp eax, 0x1000
    jle ruins_at_225c
ruins_at_224b:
    movsx eax, dx
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 448
    call bail2dos_
    add esp, 8
ruins_at_225c:
    movsx eax, dx
    call deletesprite_
    cmp dx, word ptr [_besttarget]
    jne ruins_at_2276
    {noimm8s} mov word ptr [_besttarget], 0xffff
ruins_at_2276:
    pop edx
    ret
DoEndTitle_:
    push ebx
    push ecx
    push edx
    push esi
    {noimm8s} mov eax, 0x3b
    xor ebx, ebx
    xor edx, edx
    call GetSeqPicnum_
    movsx ecx, word ptr [_nScreenHeight]
    movsx ebx, word ptr [_nScreenWidth]
    mov esi, eax
    xor edx, edx
    dec ecx
    dec ebx
    xor eax, eax
    call setview_
    call BlackOut_
    push 0
    movsx ebx, si
    xor ecx, ecx
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    call nextpage_
    call FadeIn_
    call PlayGameOverSound_
    call ClearAllKeys_
    {noimm8s} mov eax, 0x3c
    call WaitAnyKey_
    xor eax, eax
    call FadeOut_
    call nextpage_
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call setview_
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
KeyFn1_:
    push ebx
    push ecx
    push edx
    call DoPlasma_
    push 0
    {noimm8s} mov ebx, 0xdfe
    {noimm8s} mov edx, 0x64
    push 3
    {noimm8s} mov eax, 0xa0
    xor ecx, ecx
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd6d
    {noimm8s} mov edx, 0x82
    push 3
    {noimm8s} mov eax, 0xa1
    xor ecx, ecx
    call overwritesprite_
    call nextpage_
    pop edx
    pop ecx
    pop ebx
    ret
DoGameOverScene_:
    push ebx
    push ecx
    push edx
    xor eax, eax
    call FadeOut_
    call ClearAllKeys_
    {noimm8s} mov eax, 0x10
    call LoadCinemaPalette_
    test eax, eax
    jl ruins_at_23c0
    {noimm8s} mov eax, OFFSET FLAT:_cinemapal
    call SetOverscan_
    call NoClip_
    push 0
    {noimm8s} mov ebx, 0xe07
    xor ecx, ecx
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    call Clip_
    call nextpage_
    call CinemaFadeIn_
    call PlayGameOverSound_
    {noimm8s} mov eax, 3
    call WaitAnyKey_
    xor eax, eax
    call FadeOut_
    {noimm8s} mov eax, OFFSET FLAT:_kenpal
    call SetOverscan_
ruins_at_23c0:
    pop edx
    pop ecx
    pop ebx
    ret
DoTitle_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, esp
    sub esp, 0x38
    {noimm8s} mov ecx, 6
    lea edi, [ebp - 0x38]
    {noimm8s} mov esi, OFFSET FLAT:___begtext + 13
    xor edx, edx
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    xor eax, eax
    movsx ecx, word ptr [_nScreenHeight]
    movsx ebx, word ptr [_nScreenWidth]
    dec ecx
    dec ebx
    call setview_
    call BlackOut_
    {noimm8s} mov ebx, 4
    {noimm8s} mov eax, 0x3b
    xor edx, edx
    call GetSeqPicnum_
    xor ecx, ecx
    push 0
    movsx ebx, ax
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    call nextpage_
    call FadeIn_
    call ClearAllKeys_
    {noimm8s} mov eax, 2
    call WaitAnyKey_
    xor eax, eax
    xor ebx, ebx
    call FadeOut_
    {noimm8s} mov eax, OFFSET FLAT:_kenpal
    xor edx, edx
    call SetOverscan_
    {noimm8s} mov eax, 0x3b
    xor ecx, ecx
    call GetSeqPicnum_
    push 0
    movsx ebx, ax
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    call nextpage_
    call FadeIn_
    call PlayLogoSound_
    {noimm8s} mov eax, 2
    call WaitAnyKey_
    xor eax, eax
    call FadeOut_
    call ClearAllKeys_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 494
    call PlayMovie_
    xor eax, eax
    call FadeOut_
    {noimm8s} mov eax, OFFSET FLAT:_kenpal
    call SetOverscan_
    call GrabPalette_
    {noimm8s} mov eax, 1
    call SetLocalChan_
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 118]
    call PlayLocalSound_
    xor eax, eax
    call SetLocalChan_
    {noimm8s} mov eax, 4
    call EraseScreen_
    {noimm8s} mov eax, 0x13
    call playcdtrack_
    call nextpage_
    call FadeIn_
    call WaitVBL_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 503
    call FindGString_
    movsx edi, ax
    inc eax
    cwde
    {noimm8s} mov ebx, 0xdfe
    {noimm8s} mov edx, 0xdfe
    mov eax, dword ptr [eax*4 + _gString]
    mov edi, dword ptr [edi*4 + _gString]
    mov dword ptr [ebp - 0x1c], eax
    call DoPlasma_
    push 0
    xor ecx, ecx
    mov dword ptr [ebp - 0xc], edx
    push 3
    {noimm8s} mov edx, 0x64
    {noimm8s} mov eax, 0xa0
    call overwritesprite_
    push 0
    {noimm8s} mov ebx, 0xd6d
    {noimm8s} mov edx, 0x82
    push 3
    {noimm8s} mov eax, 0xa1
    xor ecx, ecx
    call overwritesprite_
    call nextpage_
    {noimm8s} mov edx, OFFSET FLAT:KeyFn1_
    {noimm8s} mov eax, 2
    call WaitNoKey_
    xor eax, eax
    call time_
    test al, 0xf
    jne ruins_at_2584
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 122]
    call PlayLocalSound_
    jmp ruins_at_2589
ruins_at_2584:
    call PlayGameOverSound_
ruins_at_2589:
    mov eax, dword ptr [_totalclock]
    {noimm8s} mov esi, 0x82
    mov dword ptr [ebp - 0x14], eax
    mov dword ptr [ebp - 0x10], eax
    xor ebx, ebx
    movsx eax, word ptr [ebp - 0x38]
    mov edx, dword ptr [ebp - 0x14]
    mov dword ptr [ebp - 8], ebx
    add edx, eax
    mov dword ptr [ebp - 4], ebx
    mov dword ptr [ebp - 0x14], edx
ruins_at_25ad:
    call LocalSoundPlaying_
    test ax, ax
    {disp32} je ruins_at_26fe
    call DoPlasma_
    push 0
    movsx ebx, word ptr [ebp - 0xc]
    {noimm8s} mov edx, 0x64
    push 3
    {noimm8s} mov eax, 0xa0
    xor ecx, ecx
    call overwritesprite_
    mov ax, word ptr [_nScreenHeight]
    sub eax, 0x18
    cwde
    mov dword ptr [ebp - 0x18], eax
    mov eax, edi
    call MyGetStringWidth_
    movsx edx, ax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx edx, word ptr [_nScreenWidth]
    mov ebx, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    xor ecx, ecx
    sub eax, ebx
    mov edx, dword ptr [ebp - 0x18]
    cwde
    mov ebx, edi
    call myprintext_
    mov ax, word ptr [_nScreenHeight]
    sub eax, 0x10
    cwde
    mov dword ptr [ebp - 0x18], eax
    mov eax, dword ptr [ebp - 0x1c]
    call MyGetStringWidth_
    movsx edx, ax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx edx, word ptr [_nScreenWidth]
    mov ebx, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    xor ecx, ecx
    mov edx, dword ptr [ebp - 0x18]
    sub eax, ebx
    mov ebx, dword ptr [ebp - 0x1c]
    cwde
    call myprintext_
    mov eax, dword ptr [_totalclock]
    cmp eax, dword ptr [ebp - 0x14]
    jle ruins_at_2689
    mov eax, dword ptr [ebp - 8]
    inc eax
    mov dword ptr [ebp - 8], eax
    cwde
    mov edx, dword ptr [ebp - 0x10]
    movsx eax, word ptr [ebp + eax*2 - 0x38]
    add edx, eax
    mov dword ptr [ebp - 0x14], edx
    cmp word ptr [ebp - 4], 0
    sete al
    xor ah, ah
    mov dword ptr [ebp - 4], eax
ruins_at_2689:
    mov ebx, dword ptr [ebp - 4]
    {noimm8s} mov eax, 0xd6d
    test bx, bx
    je ruins_at_26ad
    movsx edx, si
    {noimm8s} cmp edx, 0x87
    jge ruins_at_26a6
    add esi, 5
    jmp ruins_at_26c2
ruins_at_26a6:
    {noimm8s} mov eax, 0xdff
    jmp ruins_at_26c2
ruins_at_26ad:
    movsx edx, si
    {noimm8s} cmp edx, 0x82
    jle ruins_at_26bd
    sub esi, 2
    jmp ruins_at_26c2
ruins_at_26bd:
    {noimm8s} mov esi, 0x82
ruins_at_26c2:
    push 0
    movsx ebx, ax
    xor ecx, ecx
    push 3
    {noimm8s} cmp ebx, 0xdff
    jne ruins_at_26da
    {noimm8s} mov edx, 0x83
    jmp ruins_at_26ea
ruins_at_26da:
    movsx edx, si
    {noimm8s} cmp edx, 0x87
    jle ruins_at_26ea
    {noimm8s} mov edx, 0x87
ruins_at_26ea:
    {noimm8s} mov eax, 0xa1
    call overwritesprite_
    call nextpage_
    {disp32} jmp ruins_at_25ad
ruins_at_26fe:
    {noimm8s} mov edx, OFFSET FLAT:KeyFn1_
    {noimm8s} mov eax, 1
    call WaitNoKey_
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call setview_
    mov esp, ebp
    {disp32} jmp ruins_at_0c2d
DoHelp_:
    push ebx
    push ecx
    push edx
    push esi
    movsx ecx, word ptr [_nScreenHeight]
    movsx ebx, word ptr [_nScreenWidth]
    xor edx, edx
    xor eax, eax
    dec ecx
    dec ebx
    call setview_
    call BlackOut_
    {noimm8s} mov eax, 8
    call LoadCinemaPalette_
    {noimm8s} mov eax, OFFSET FLAT:_cinemapal
    xor esi, esi
    call MySetPalette_
ruins_at_276d:
    movsx ebx, si
    cmp ebx, 2
    jge ruins_at_27b0
    mov eax, esi
    inc eax
    xor edx, edx
    movsx ebx, ax
    {noimm8s} mov eax, 0x3b
    xor ecx, ecx
    call GetSeqPicnum_
    push 0
    movsx ebx, ax
    push 2
    xor edx, edx
    xor eax, eax
    call overwritesprite_
    call nextpage_
    call ClearAllKeys_
    {noimm8s} mov eax, 0x14
    inc esi
    call WaitAnyKey_
    jmp ruins_at_276d
ruins_at_27b0:
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    call BlackOut_
    call RestorePalette_
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call MySetView_
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
MyLine_:
    push esi
    push edi
    sub esp, 4
    push eax
    mov esi, edx
    mov dword ptr [esp + 4], ebx
    mov edi, ecx
    cmp word ptr [_bHiRes], 0
    je ruins_at_2842
    mov ecx, dword ptr [esp + 4]
    mov ebx, eax
    add esi, esi
    add edi, edi
    movsx edx, si
    add ebx, eax
    add ecx, ecx
    movsx eax, word ptr [esp + 0x14]
    mov dword ptr [esp], ebx
    mov dword ptr [esp + 4], ecx
    shl edx, 0xc
    inc esi
    movsx ebx, word ptr [esp + 4]
    push eax
    movsx ecx, di
    movsx eax, word ptr [esp + 4]
    shl ecx, 0xc
    shl ebx, 0xc
    shl eax, 0xc
    inc edi
    call drawline256_
ruins_at_2842:
    movsx eax, word ptr [esp + 0x14]
    movsx ebx, word ptr [esp + 4]
    movsx ecx, di
    movsx edx, si
    push eax
    shl ecx, 0xc
    shl ebx, 0xc
    movsx eax, word ptr [esp + 4]
    shl edx, 0xc
    shl eax, 0xc
    call drawline256_
    add esp, 8
    pop edi
    pop esi
    {noimm8s} ret 4
CopyTileToBitmap_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov edi, ebx
    movsx eax, word ptr [edx*2 + _tilesizy]
    imul edi, eax
    mov ebx, edx
    movsx eax, si
    mov edx, dword ptr [edx*4 + _waloff]
    call loadtile_
    add edx, edi
    mov eax, esi
    mov bx, word ptr [ebx*2 + _tilesizy]
    add edx, ecx
    xor edi, edi
    mov dword ptr [esp + 4], ebx
    mov ebx, esi
    mov dword ptr [esp], edx
    add ebx, ebx
    mov eax, dword ptr [eax*4 + _waloff]
    mov ebp, ebx
    mov si, word ptr [ebx + _tilesizy]
    jmp ruins_at_28ec
ruins_at_28c4:
    movsx ebx, word ptr [esp + 4]
    add dword ptr [esp], ebx
    xor ebx, ebx
    jmp ruins_at_28e1
ruins_at_28d0:
    xor ecx, ecx
    mov cl, byte ptr [eax]
    {noimm8s} cmp ecx, 0xff
    je ruins_at_28de
    mov byte ptr [edx], cl
ruins_at_28de:
    inc edx
    inc eax
    inc ebx
ruins_at_28e1:
    movsx ecx, si
    cmp ebx, ecx
    jl ruins_at_28d0
    mov edx, dword ptr [esp]
    inc edi
ruins_at_28ec:
    movsx ebx, word ptr [ebp + _tilesizx]
    cmp edi, ebx
    jl ruins_at_28c4
    add esp, 8
    pop ebp
    pop edi
    pop esi
    ret
CopyCharToBitmap_:
    push esi
    push edi
    push ebp
    mov esi, eax
    mov edi, edx
    mov ebp, ebx
    call _toupper_
    sub eax, 0x20
    xor edx, edx
    movsx ebx, ax
    {noimm8s} mov eax, 0x45
    call GetSeqPicnum_
    movsx esi, ax
    mov ebx, ebp
    mov edx, edi
    mov eax, esi
    call CopyTileToBitmap_
    movsx eax, word ptr [esi*2 + _tilesizx]
    inc eax
    pop ebp
    pop edi
    pop esi
    ret
myprintext_:
    push esi
    push edi
    sub esp, 4
    push eax
    push edx
    push ecx
    movsx eax, dx
    cmp eax, -0xf
    jl ruins_at_29ad
    {noimm8s} cmp eax, 0xc8
    jge ruins_at_29ad
    {noimm8s} mov edx, 2
    mov esi, ebx
    mov word ptr [esp + 0xc], dx
ruins_at_295c:
    movsx ax, byte ptr [esi]
    test ax, ax
    je ruins_at_29ad
    sub eax, 0x20
    xor edx, edx
    movsx ebx, ax
    {noimm8s} mov eax, 0x45
    movsx ecx, byte ptr [esp]
    call GetSeqPicnum_
    push 0
    movsx edx, byte ptr [esp + 0x10]
    movsx edi, ax
    movsx eax, word ptr [esp + 0xc]
    push edx
    mov ebx, edi
    movsx edx, word ptr [esp + 0xc]
    call overwritesprite_
    mov ax, word ptr [edi*2 + _tilesizx]
    mov ebx, dword ptr [esp + 8]
    inc eax
    add ebx, eax
    inc esi
    mov dword ptr [esp + 8], ebx
    jmp ruins_at_295c
ruins_at_29ad:
    mov eax, dword ptr [esp + 8]
    add esp, 0x10
    pop edi
    pop esi
    ret
EraseScreen_:
    push ebx
    push edx
    mov ebx, eax
    cwde
    cmp eax, -1
    jne ruins_at_29c8
    mov bx, word ptr [_overscanindex]
ruins_at_29c8:
    xor edx, edx
    jmp ruins_at_29da
ruins_at_29cc:
    movsx eax, bx
    call clearview_
    call nextpage_
    inc edx
ruins_at_29da:
    cmp edx, dword ptr [_numpages]
    jl ruins_at_29cc
    pop edx
    pop ebx
    ret
Query_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x78
    lea ebx, [esp + 0x9c]
    mov ax, word ptr [_bClip]
    xor edi, edi
    xor esi, esi
    xor edx, edx
    mov dword ptr [esp + 0x74], eax
    call NoClip_
    jmp ruins_at_2a31
ruins_at_2a0c:
    mov eax, dword ptr [ebx]
    mov dword ptr [esp + edx], eax
    call _strupr_
    mov eax, dword ptr [esp + edx]
    call MyGetStringWidth_
    movsx ecx, ax
    movsx eax, di
    add ebx, 4
    cmp ecx, eax
    jle ruins_at_2a2d
    mov edi, ecx
ruins_at_2a2d:
    add edx, 4
    inc esi
ruins_at_2a31:
    movsx eax, word ptr [esp + 0x94]
    cmp esi, eax
    jl ruins_at_2a0c
    xor esi, esi
    jmp ruins_at_2a4b
ruins_at_2a41:
    inc esi
    mov al, byte ptr [ebx]
    add ebx, 4
    mov byte ptr [esp + esi + 0x4f], al
ruins_at_2a4b:
    movsx eax, word ptr [esp + 0x98]
    cmp esi, eax
    jl ruins_at_2a41
    mov eax, dword ptr [esp + 0x94]
    inc eax
    imul eax, eax, 0xa
    mov dword ptr [esp + 0x70], eax
    movsx edx, ax
    {noimm8s} mov eax, 0xc8
    sub eax, edx
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    add edi, 0x1e
    movsx ebp, di
    {noimm8s} mov edx, 0x140
    mov dword ptr [esp + 0x64], eax
    sub edx, ebp
    mov dword ptr [esp + 0x68], eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dx, word ptr [_bHiRes]
    add ebp, eax
    test dx, dx
    je ruins_at_2abd
    mov edx, dword ptr [esp + 0x64]
    mov ebx, dword ptr [esp + 0x70]
    add eax, eax
    add ebp, ebp
    add edx, edx
    add ebx, ebx
    mov dword ptr [esp + 0x64], edx
    mov dword ptr [esp + 0x70], ebx
ruins_at_2abd:
    mov edi, dword ptr [esp + 0x64]
    shl ebp, 0xc
    shl eax, 0xc
    xor esi, esi
    mov dword ptr [esp + 0x6c], eax
    shl edi, 0xc
    jmp ruins_at_2af9
ruins_at_2ad2:
    movsx eax, word ptr [_overscanindex]
    mov ecx, edi
    mov ebx, ebp
    push eax
    mov edx, edi
    mov eax, dword ptr [esp + 0x70]
    call drawline256_
    mov ebx, dword ptr [esp + 0x64]
    inc esi
    inc ebx
    {noimm8s} add edi, 0x1000
    mov dword ptr [esp + 0x64], ebx
ruins_at_2af9:
    movsx eax, word ptr [esp + 0x70]
    cmp esi, eax
    jl ruins_at_2ad2
    mov eax, dword ptr [esp + 0x68]
    xor esi, esi
    add eax, 5
    xor edi, edi
    mov dword ptr [esp + 0x64], eax
    jmp ruins_at_2b4f
ruins_at_2b13:
    mov eax, dword ptr [esp + edi]
    {noimm8s} mov edx, 0x140
    call MyGetStringWidth_
    movsx ecx, ax
    sub edx, ecx
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx ebp, word ptr [esp + 0x64]
    mov ebx, dword ptr [esp + edi]
    xor ecx, ecx
    cwde
    mov edx, ebp
    call myprintext_
    mov ecx, dword ptr [esp + 0x64]
    add edi, 4
    add ecx, 0xa
    inc esi
    mov dword ptr [esp + 0x64], ecx
ruins_at_2b4f:
    movsx eax, word ptr [esp + 0x94]
    cmp esi, eax
    jl ruins_at_2b13
    mov ecx, dword ptr [esp + 0x74]
    call nextpage_
    test cx, cx
    je ruins_at_2b6e
    call Clip_
ruins_at_2b6e:
    mov esi, dword ptr [esp + 0x98]
    xor edx, edx
    test si, si
    je ruins_at_2bba
    call KB_FlushKeyboardQueue_
    xor ebx, ebx
ruins_at_2b83:
    call KB_Getch_
    movsx eax, al
    call _toupper_
    mov esi, ebx
    mov edx, eax
    jmp ruins_at_2bac
ruins_at_2b96:
    movsx ax, byte ptr [esp + esi + 0x50]
    cmp dx, ax
    je ruins_at_2ba7
    cmp bl, byte ptr [esp + esi + 0x50]
    jne ruins_at_2bab
ruins_at_2ba7:
    mov edx, esi
    jmp ruins_at_2bba
ruins_at_2bab:
    inc esi
ruins_at_2bac:
    movsx eax, word ptr [esp + 0x98]
    cmp esi, eax
    jl ruins_at_2b96
    jmp ruins_at_2b83
ruins_at_2bba:
    call RefreshStatus_
    call ClearAllKeys_
    mov ax, word ptr [_numpages]
    mov word ptr [_bgpages], ax
    mov eax, edx
    add esp, 0x78
    {disp32} jmp ruins_at_0c2d
InitSpiritHead_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x24
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    xor edx, edx
    mov dword ptr [_nPixels], edx
    xor edx, edx
    mov dl, byte ptr [eax + _sprite + 17]
    mov word ptr [_nSpiritRepeatX], dx
    mov al, byte ptr [eax + _sprite + 18]
    xor ah, ah
    mov word ptr [_nSpiritRepeatY], ax
    {noimm8s} mov eax, 0x250
    call loadtile_
    xor eax, eax
ruins_at_2c1e:
    cmp word ptr [eax + _sprite + 35], 0
    je ruins_at_2c2f
    or byte ptr [eax + _sprite + 13], 0x80
ruins_at_2c2f:
    add eax, 0x2b
    {noimm8s} cmp eax, 0x2b000
    jne ruins_at_2c1e
    xor ebx, ebx
    mov dword ptr [esp + 0x14], ebx
    mov al, byte ptr [esp + 0x14]
    mov ecx, dword ptr [_waloff + 2368]
    sub al, 0x30
    xor ebp, ebp
    mov byte ptr [esp + 0x1c], al
ruins_at_2c51:
    mov al, byte ptr [esp + 0x1c]
    xor ebx, ebx
    mov byte ptr [esp + 0x20], al
    mov al, bl
    sub al, 0x35
    mov edi, ebp
    mov byte ptr [esp + 0x18], al
ruins_at_2c65:
    xor eax, eax
    mov al, byte ptr [ecx]
    {noimm8s} cmp eax, 0xff
    {disp32} je ruins_at_2d22
    mov esi, dword ptr [_waloff + 2360]
    add esi, edi
    mov eax, dword ptr [_nPixels]
    mov dl, byte ptr [esi + ebx]
    mov byte ptr [eax + _pixelval], dl
    mov dl, byte ptr [esp + 0x20]
    mov byte ptr [eax + _origx], dl
    mov dl, byte ptr [esp + 0x18]
    xor esi, esi
    mov byte ptr [eax + _origy], dl
    mov edx, eax
    mov word ptr [eax*2 + _curx], si
    xor dh, ah
    mov word ptr [eax*2 + _cury], si
    mov byte ptr [eax + _vely], dh
    mov byte ptr [eax + _velx], dh
    {noimm8s} mov eax, 2
    call RandomSize_
    mov dl, al
    mov eax, dword ptr [_nPixels]
    inc dl
    mov si, word ptr [eax*2 + _curx]
    mov byte ptr [eax + _destvelx], dl
    test si, si
    jle ruins_at_2cee
    neg dl
    mov byte ptr [eax + _destvelx], dl
ruins_at_2cee:
    {noimm8s} mov eax, 2
    call RandomSize_
    mov dl, al
    mov eax, dword ptr [_nPixels]
    inc dl
    mov si, word ptr [eax*2 + _cury]
    mov byte ptr [eax + _destvely], dl
    test si, si
    jle ruins_at_2d1c
    neg dl
    mov byte ptr [eax + _destvely], dl
ruins_at_2d1c:
    inc dword ptr [_nPixels]
ruins_at_2d22:
    mov al, byte ptr [esp + 0x18]
    inc ecx
    inc al
    inc ebx
    mov byte ptr [esp + 0x18], al
    cmp ebx, 0x6a
    {disp32} jl ruins_at_2c65
    mov ah, byte ptr [esp + 0x1c]
    mov edi, dword ptr [esp + 0x14]
    add ebp, 0x6a
    inc ah
    inc edi
    mov byte ptr [esp + 0x1c], ah
    mov dword ptr [esp + 0x14], edi
    cmp edi, 0x61
    {disp32} jl ruins_at_2c51
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    {noimm8s} mov dword ptr [_waloff + 2364], OFFSET FLAT:_worktile
    mov dl, 0x8c
    {noimm8s} mov ebx, 0xc2
    mov byte ptr [eax + _sprite + 18], dl
    {noimm8s} mov ecx, 0xd4
    mov byte ptr [eax + _sprite + 17], dl
    {noimm8s} mov edx, 0x24f
    xor edi, edi
    mov word ptr [eax + _sprite + 21], dx
    mov word ptr [_nHeadStage], di
    mov dh, byte ptr [eax + _sprite + 13]
    mov word ptr [_tilesizx + 1182], bx
    and dh, 0x7f
    mov word ptr [_tilesizy + 1182], cx
    mov byte ptr [eax + _sprite + 13], dh
    mov eax, dword ptr [_totalclock]
    {noimm8s} mov ebx, 0xa0a8
    {noimm8s} mov edx, 0xff
    mov dword ptr [_nHeadTimeStart], eax
    {noimm8s} mov eax, OFFSET FLAT:_worktile
    call memset_
    mov word ptr [_nPixelsToShow], di
    call fadecdaudio_
    mov ax, word ptr [_levelnum]
    {noimm8s} cmp ax, 1
    jne ruins_at_2df1
    {noimm8s} mov eax, 3
    jmp ruins_at_2df6
ruins_at_2df1:
    {noimm8s} mov eax, 7
ruins_at_2df6:
    call playcdtrack_
    mov word ptr [_nCDTrackLength], ax
    cmp word ptr [_nCDTrackLength], 0
    sete al
    xor ah, ah
    mov word ptr [_bSubTitles], ax
    call StartSwirlies_
    movsx eax, word ptr [_levelnum]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 513
    lea eax, [esp + 8]
    push eax
    call sprintf_
    add esp, 0xc
    mov eax, dword ptr [_totalclock]
    {noimm8s} mov edx, 0x200
    {noimm8s} mov ebx, 0x258
    mov dword ptr [_lNextStateChange], eax
    mov dword ptr [_lHeadStartClock], eax
    mov eax, esp
    {noimm8s} mov ecx, 0xffffffff
    call kopen4load_
    {noimm8s} mov edx, OFFSET FLAT:_cPupData
    mov dword ptr [_headfd], eax
    call kread_
    {noimm8s} mov ebx, OFFSET FLAT:_cPupData
    mov word ptr [_nPupData], ax
    xor edx, edx
    mov eax, dword ptr [_headfd]
    mov dword ptr [_pPupData], ebx
    call kclose_
    {noimm8s} mov eax, 1
    mov dword ptr [_headfd], ecx
    mov word ptr [_nMouthTile], dx
    mov word ptr [_nTalkTime], ax
    add esp, 0x24
    {disp32} jmp ruins_at_0c2d
DimSector_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, eax
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    xor ebx, ebx
    xor esi, esi
    mov bx, word ptr [edx + eax*4 + _sector]
    mov si, word ptr [edx + eax*4 + _sector + 2]
    mov eax, ebx
    xor edx, edx
    shl eax, 5
    jmp ruins_at_2ee9
ruins_at_2ed2:
    movsx ecx, byte ptr [eax + _wall + 18]
    cmp ecx, 0x28
    jge ruins_at_2ee4
    inc byte ptr [eax + _wall + 18]
ruins_at_2ee4:
    inc edx
    add eax, 0x20
    inc ebx
ruins_at_2ee9:
    cmp edx, esi
    jl ruins_at_2ed2
    movsx edx, di
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    movsx edx, byte ptr [eax + _sector + 21]
    cmp edx, 0x28
    jge ruins_at_2f0e
    inc byte ptr [eax + _sector + 21]
ruins_at_2f0e:
    movsx edx, di
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    movsx edx, byte ptr [eax + _sector + 20]
    cmp edx, 0x28
    {disp32} jge ruins_at_0c2e
    inc byte ptr [eax + _sector + 20]
    {disp32} jmp ruins_at_0c2e
CopyHeadToWorkTile_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebx, eax
    cwde
    {noimm8s} mov edx, OFFSET FLAT:_worktile + 10441
    call loadtile_
    xor ebp, ebp
    mov ebx, dword ptr [ebx*4 + _waloff]
ruins_at_2f54:
    {noimm8s} mov ecx, 0x6a
    mov esi, ebx
    mov edi, edx
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    inc ebp
    {noimm8s} add edx, 0xd4
    add ebx, 0x6a
    cmp ebp, 0x61
    jl ruins_at_2f54
    {disp32} jmp ruins_at_0c2d
DoSpiritHead_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    xor ebx, ebx
    movsx edx, word ptr [_nDestVertPan]
    mov bx, word ptr [_nVertPan]
    sub edx, ebx
    mov eax, edx
    sar edx, 0x1f
    shl edx, 2
    {load} sbb eax, edx
    sar eax, 2
    add eax, ebx
    mov word ptr [_nVertPan], ax
    movsx eax, word ptr [_nHeadStage]
    cmp eax, 2
    jge ruins_at_2fd6
    {noimm8s} mov ebx, 0xa0a8
    {noimm8s} mov edx, 0xff
    {noimm8s} mov eax, OFFSET FLAT:_worktile
    call memset_
    {disp32} jmp ruins_at_320d
ruins_at_2fd6:
    cmp eax, 5
    {disp32} jne ruins_at_320d
    mov eax, dword ptr [_lNextStateChange]
    cmp eax, dword ptr [_totalclock]
    {disp32} jg ruins_at_308b
    cmp word ptr [_nPupData], 0
    jne ruins_at_3029
    cmp word ptr [_bSubTitles], 0
    {disp32} jne ruins_at_308b
    call CDplaying_
    test eax, eax
    {disp32} jne ruins_at_308b
    mov ax, word ptr [_levelnum]
    inc eax
    mov word ptr [_levelnew], ax
    call fadecdaudio_
    jmp ruins_at_308b
ruins_at_3029:
    mov bx, word ptr [_nPupData]
    mov eax, dword ptr [_pPupData]
    sub ebx, 2
    mov dx, word ptr [eax]
    add eax, 2
    mov word ptr [_nPupData], bx
    mov dword ptr [_pPupData], eax
    test bx, bx
    jg ruins_at_3061
    xor edi, edi
    mov word ptr [_nTalkTime], di
    mov word ptr [_nPupData], di
    jmp ruins_at_308b
ruins_at_3061:
    xor eax, eax
    mov ebx, dword ptr [_lHeadStartClock]
    mov ax, dx
    add eax, ebx
    sub eax, 0xa
    mov si, word ptr [_nTalkTime]
    mov dword ptr [_lNextStateChange], eax
    test si, si
    sete al
    xor ah, ah
    mov word ptr [_nTalkTime], ax
ruins_at_308b:
    mov bx, word ptr [_headfd + 6]
    dec ebx
    mov word ptr [_headfd + 6], bx
    test bx, bx
    jg ruins_at_30c1
    call RandomBit_
    add eax, eax
    mov word ptr [_headfd + 8], ax
    {noimm8s} mov eax, 5
    call RandomSize_
    {noimm8s} add eax, 4
    mov word ptr [_headfd + 6], ax
ruins_at_30c1:
    mov si, word ptr [_headfd + 10]
    dec esi
    {noimm8s} mov ebx, 0x250
    movsx eax, si
    mov word ptr [_headfd + 10], si
    cmp eax, 3
    jge ruins_at_30fc
    {noimm8s} mov ebx, 0x251
    test si, si
    jg ruins_at_30fc
    {noimm8s} mov eax, 6
    call RandomSize_
    {noimm8s} add eax, 4
    mov word ptr [_headfd + 10], ax
ruins_at_30fc:
    add bx, word ptr [_headfd + 8]
    movsx ebx, bx
    mov eax, ebx
    {noimm8s} mov edx, OFFSET FLAT:_worktile + 10441
    call loadtile_
    mov ebp, dword ptr [ebx*4 + _waloff]
    xor ebx, ebx
ruins_at_311b:
    {noimm8s} mov ecx, 0x6a
    mov esi, ebp
    mov edi, edx
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    inc ebx
    {noimm8s} add edx, 0xd4
    add ebp, 0x6a
    cmp ebx, 0x61
    jl ruins_at_311b
    cmp word ptr [_nTalkTime], 0
    je ruins_at_3162
    movsx eax, word ptr [_nMouthTile]
    cmp eax, 2
    jge ruins_at_3177
    inc word ptr [_nMouthTile]
    jmp ruins_at_3177
ruins_at_3162:
    mov di, word ptr [_nMouthTile]
    test di, di
    je ruins_at_3177
    mov eax, edi
    dec eax
    mov word ptr [_nMouthTile], ax
ruins_at_3177:
    mov bx, word ptr [_nMouthTile]
    test bx, bx
    {disp32} je ruins_at_3203
    mov eax, ebx
    {noimm8s} add eax, 0x256
    movsx ecx, ax
    mov eax, ecx
    call loadtile_
    movsx ebx, word ptr [ecx*2 + _tilesizx]
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov edx, 0x61
    sub edx, eax
    {noimm8s} imul eax, edx, 0xd4
    {noimm8s} mov ebp, OFFSET FLAT:_worktile
    {noimm8s} mov edx, 0x9f
    add ebp, eax
    movsx eax, word ptr [ecx*2 + _tilesizy]
    sub edx, eax
    mov dword ptr [esp], eax
    add ebp, edx
    mov edx, dword ptr [ecx*4 + _waloff]
    jmp ruins_at_31ff
ruins_at_31dc:
    mov ecx, dword ptr [esp]
    mov esi, edx
    mov edi, ebp
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    dec ebx
    mov edi, dword ptr [esp]
    {noimm8s} add ebp, 0xd4
    add edx, edi
ruins_at_31ff:
    test ebx, ebx
    jg ruins_at_31dc
ruins_at_3203:
    {noimm8s} mov ebx, 1
    {disp32} jmp ruins_at_36a0
ruins_at_320d:
    mov ax, word ptr [_totalclock]
    sub ax, word ptr [_nHeadTimeStart]
    imul eax, eax, 0xf
    mov ecx, dword ptr [_nPixels]
    mov word ptr [_nPixelsToShow], ax
    cwde
    cmp eax, ecx
    jle ruins_at_323a
    mov ax, word ptr [_nPixels]
    mov word ptr [_nPixelsToShow], ax
ruins_at_323a:
    movsx eax, word ptr [_nHeadStage]
    cmp eax, 3
    {disp32} jge ruins_at_3674
    call UpdateSwirlies_
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    movsx edx, byte ptr [eax + _sprite + 14]
    cmp edx, -0x7f
    jle ruins_at_326b
    dec byte ptr [eax + _sprite + 14]
ruins_at_326b:
    mov di, word ptr [_headfd + 4]
    dec edi
    mov word ptr [_headfd + 4], di
    test di, di
    jge ruins_at_32a1
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    {noimm8s} mov edx, 5
    call DimSector_
    mov word ptr [_headfd + 4], dx
ruins_at_32a1:
    mov bx, word ptr [_nHeadStage]
    test bx, bx
    {disp32} jne ruins_at_3446
    mov eax, dword ptr [_totalclock]
    sub eax, dword ptr [_nHeadTimeStart]
    {noimm8s} cmp eax, 0x1e0
    jle ruins_at_32db
    {noimm8s} mov word ptr [_nHeadStage], 1
    mov eax, dword ptr [_totalclock]
    {noimm8s} add eax, 0x1e0
    mov dword ptr [_nHeadTimeStart], eax
ruins_at_32db:
    xor edx, edx
    xor ecx, ecx
    {noimm8s} mov ebp, 2
    {disp32} jmp ruins_at_33f9
ruins_at_32e9:
    mov al, byte ptr [edx + _vely]
    inc al
    mov byte ptr [edx + _vely], al
    cmp al, bh
    jl ruins_at_330e
    mov eax, ebp
    call RandomSize_
    inc al
    mov bl, al
    neg bl
    mov byte ptr [edx + _destvely], bl
ruins_at_330e:
    mov bl, byte ptr [edx + _destvelx]
    test bl, bl
    jge ruins_at_333b
    mov bh, byte ptr [edx + _velx]
    dec bh
    mov byte ptr [edx + _velx], bh
    cmp bh, bl
    jg ruins_at_3360
    mov eax, ebp
    call RandomSize_
    inc al
    mov byte ptr [edx + _destvelx], al
    jmp ruins_at_3360
ruins_at_333b:
    mov bh, byte ptr [edx + _velx]
    inc bh
    mov byte ptr [edx + _velx], bh
    cmp bh, bl
    jl ruins_at_3360
    mov eax, ebp
    call RandomSize_
    inc al
    mov bl, al
    neg bl
    mov byte ptr [edx + _destvelx], bl
ruins_at_3360:
    movsx eax, word ptr [ecx + _cury]
    movsx esi, byte ptr [edx + _vely]
    sar eax, 8
    add esi, eax
    cmp esi, 0x6a
    jl ruins_at_3384
    xor bh, bh
    xor esi, esi
    mov byte ptr [edx + _vely], bh
    jmp ruins_at_3393
ruins_at_3384:
    cmp esi, -0x69
    jge ruins_at_3393
    xor bl, bl
    xor esi, esi
    mov byte ptr [edx + _vely], bl
ruins_at_3393:
    movsx eax, word ptr [ecx + _curx]
    movsx ebx, byte ptr [edx + _velx]
    sar eax, 8
    add ebx, eax
    cmp ebx, 0x61
    jl ruins_at_33b7
    xor ah, ah
    xor ebx, ebx
    mov byte ptr [edx + _velx], ah
    jmp ruins_at_33c6
ruins_at_33b7:
    cmp ebx, -0x60
    jge ruins_at_33c6
    xor al, al
    xor ebx, ebx
    mov byte ptr [edx + _velx], al
ruins_at_33c6:
    mov eax, ebx
    shl eax, 8
    mov word ptr [ecx + _curx], ax
    mov eax, esi
    shl eax, 8
    mov word ptr [ecx + _cury], ax
    lea eax, [ebx + 0x61]
    {noimm8s} imul eax, eax, 0xd4
    add ecx, 2
    add esi, eax
    mov al, byte ptr [edx + _pixelval]
    inc edx
    mov byte ptr [esi + _worktile + 106], al
ruins_at_33f9:
    movsx eax, word ptr [_nPixelsToShow]
    cmp edx, eax
    {disp32} jge ruins_at_3203
    mov bh, byte ptr [edx + _destvely]
    test bh, bh
    {disp32} jge ruins_at_32e9
    mov bh, byte ptr [edx + _vely]
    dec bh
    mov ah, byte ptr [edx + _destvely]
    mov byte ptr [edx + _vely], bh
    cmp bh, ah
    {disp32} jg ruins_at_330e
    mov eax, ebp
    call RandomSize_
    inc al
    mov byte ptr [edx + _destvely], al
    {disp32} jmp ruins_at_330e
ruins_at_3446:
    movsx eax, bx
    cmp eax, 1
    {disp32} jne ruins_at_3203
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    xor edx, edx
    mov cx, word ptr [_nSpiritRepeatX]
    mov dl, byte ptr [eax + _sprite + 17]
    cmp dx, cx
    jle ruins_at_3494
    mov dh, dl
    sub dh, 2
    mov byte ptr [eax + _sprite + 17], dh
    xor edx, edx
    mov dl, byte ptr [eax + _sprite + 17]
    cmp dx, cx
    jge ruins_at_3494
    mov dl, byte ptr [_nSpiritRepeatX]
    mov byte ptr [eax + _sprite + 17], dl
ruins_at_3494:
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    xor edx, edx
    mov di, word ptr [_nSpiritRepeatY]
    mov dl, byte ptr [eax + _sprite + 18]
    cmp dx, di
    jle ruins_at_34d2
    mov bl, dl
    sub bl, 2
    xor edx, edx
    mov dl, bl
    mov byte ptr [eax + _sprite + 18], bl
    cmp dx, di
    jge ruins_at_34d2
    mov dl, byte ptr [_nSpiritRepeatY]
    mov byte ptr [eax + _sprite + 18], dl
ruins_at_34d2:
    xor esi, esi
    xor ebx, ebx
    xor edx, edx
    {disp32} jmp ruins_at_35b4
ruins_at_34dd:
    movsx eax, byte ptr [ebx + _origx]
    movsx ecx, word ptr [edx + _curx]
    shl eax, 8
    sub eax, ecx
    mov ecx, eax
    je ruins_at_3515
    test eax, eax
    jns ruins_at_34fa
    neg eax
ruins_at_34fa:
    cmp eax, 8
    jge ruins_at_3515
    movsx ax, byte ptr [ebx + _origx]
    shl eax, 8
    xor ecx, ecx
    mov word ptr [edx + _curx], ax
    jmp ruins_at_3518
ruins_at_3515:
    sar ecx, 3
ruins_at_3518:
    movsx ebp, byte ptr [ebx + _origy]
    movsx eax, word ptr [edx + _cury]
    shl ebp, 8
    sub ebp, eax
    mov dword ptr [esp], ebp
    je ruins_at_3556
    mov eax, ebp
    test eax, eax
    jns ruins_at_3538
    neg eax
ruins_at_3538:
    cmp eax, 8
    jge ruins_at_3556
    movsx ax, byte ptr [ebx + _origy]
    shl eax, 8
    mov word ptr [edx + _cury], ax
    xor eax, eax
    mov dword ptr [esp], eax
    jmp ruins_at_355a
ruins_at_3556:
    sar dword ptr [esp], 3
ruins_at_355a:
    mov eax, dword ptr [esp]
    or eax, ecx
    je ruins_at_3585
    mov di, word ptr [edx + _curx]
    mov eax, dword ptr [esp]
    add edi, ecx
    mov cx, word ptr [edx + _cury]
    inc esi
    add ecx, eax
    mov word ptr [edx + _curx], di
    mov word ptr [edx + _cury], cx
ruins_at_3585:
    movsx eax, word ptr [edx + _curx]
    sar eax, 8
    add eax, 0x61
    {noimm8s} imul ecx, eax, 0xd4
    movsx eax, word ptr [edx + _cury]
    sar eax, 8
    add edx, 2
    add ecx, eax
    mov al, byte ptr [ebx + _pixelval]
    inc ebx
    mov byte ptr [ecx + _worktile + 106], al
ruins_at_35b4:
    cmp ebx, dword ptr [_nPixels]
    {disp32} jl ruins_at_34dd
    mov eax, dword ptr [_totalclock]
    sub eax, dword ptr [_lHeadStartClock]
    {noimm8s} cmp eax, 0x258
    jle ruins_at_35dc
    {noimm8s} mov eax, 0x24e
    call CopyHeadToWorkTile_
ruins_at_35dc:
    mov edx, dword ptr [_nPixels]
    mov eax, edx
    shl eax, 4
    sub eax, edx
    mov edx, eax
    sar edx, 0x1f
    shl edx, 4
    {load} sbb eax, edx
    sar eax, 4
    cmp esi, eax
    {disp32} jge ruins_at_3203
    call SoundBigEntrance_
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    {noimm8s} mov edx, 0x14
    movsx eax, word ptr [eax + _sprite + 33]
    call AddGlow_
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    {noimm8s} push 0x80
    mov ecx, dword ptr [eax + _sprite + 8]
    mov ebx, dword ptr [eax + _sprite + 4]
    mov edx, dword ptr [eax + _sprite]
    movsx eax, word ptr [eax + _sprite + 33]
    call AddFlash_
    {noimm8s} mov ebx, 0x3f
    {noimm8s} mov ecx, 3
    mov edx, ebx
    mov eax, ebx
    mov word ptr [_nHeadStage], cx
    call TintPalette_
    {noimm8s} mov eax, 0x250
    call CopyHeadToWorkTile_
    {disp32} jmp ruins_at_3203
ruins_at_3674:
    call FixPalette_
    cmp word ptr [_nPalDiff], 0
    jne ruins_at_369e
    mov si, word ptr [_nHeadStage]
    {noimm8s} mov ecx, 2
    inc esi
    mov word ptr [_nFreeze], cx
    mov word ptr [_nHeadStage], si
ruins_at_369e:
    xor ebx, ebx
ruins_at_36a0:
    mov eax, ebx
    {disp32} jmp ruins_at_0c2a
MessageBox_:
    push 0
    {noimm8s} push OFFSET FLAT:__nullarea + 523
    push eax
    push 1
    push 2
    call Query_
    add esp, 0x14
    {disp32} jmp RefreshBackground_
ps_module_end:
