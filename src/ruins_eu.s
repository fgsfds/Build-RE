# Reconstructed ruins.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
DebugOut_:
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
    add esp, 4
    mov eax, esp
    push eax
    call printf_
    add esp, 4
    call StopCD_
    cmp word ptr [_bSerialPlay], 0
    je ruins_at_0070
    cmp word ptr [_bModemPlay], 0
    je ruins_at_006b
    call HangUp_
ruins_at_006b:
    call UnInitSerial_
ruins_at_0070:
    call uninittimer_
    call KB_Shutdown_
    call RemoveEngine_
    call UnInitNet_
    call UnInitFX_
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
    jne ruins_at_00d1
    cmp word ptr [_bInMove], 0
    jne ruins_at_00d1
    mov ecx, dword ptr [_moveframes]
    cmp ecx, 4
    jge ruins_at_00d1
    lea esi, [ecx + 1]
    mov dword ptr [_moveframes], esi
ruins_at_00d1:
    call PlayerInterruptKeys_
    mov bx, word ptr [_debugfp + 4]
    inc ebx
    movsx eax, bx
    mov word ptr [_debugfp + 4], bx
    cmp eax, 0x78
    jne ruins_at_011e
    mov ax, word ptr [_fps]
    xor ecx, ecx
    mov di, word ptr [_nCDTrackLength]
    mov word ptr [_debugfp + 4], cx
    mov word ptr [_lastfps], ax
    mov word ptr [_fps], cx
    test di, di
    jle ruins_at_011e
    mov eax, edi
    dec eax
    mov word ptr [_nCDTrackLength], ax
ruins_at_011e:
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
    jmp ruins_at_0168
ruins_at_0144:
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
ruins_at_0168:
    movsx eax, word ptr [esp]
    cmp esi, eax
    jl ruins_at_0144
    mov eax, edi
ruins_at_0172:
    add esp, 4
    {disp32} jmp ruins_at_0cfc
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
    {disp32} jmp ruins_at_0cfc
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
    {disp8} lea eax, [eax]
ruins_dispatch_022c:
    .long ruins_at_02a6
ruins_dispatch_0230:
    .long ruins_at_038a
ruins_dispatch_0234:
    .long ruins_at_02e2
ruins_dispatch_0238:
    .long ruins_at_0316
ruins_dispatch_023c:
    .long ruins_at_0377
ruins_dispatch_0240:
    .long ruins_at_0320
ruins_dispatch_0244:
    .long ruins_at_0334
ruins_dispatch_0248:
    .long ruins_at_02bf
ruins_dispatch_024c:
    .long ruins_at_02ec
ruins_dispatch_0250:
    .long ruins_at_032a
ruins_dispatch_0254:
    .long ruins_at_0300
DoPassword_:
    push ebx
    push edx
    mov edx, eax
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} jne ruins_at_038a
    movsx eax, word ptr [_nFirstPassInfo]
    movsx ebx, dx
    add eax, ebx
    mov eax, dword ptr [eax*4 + _gString]
    cmp byte ptr [eax], 0
    je ruins_at_028f
    push eax
    {noimm8s} push 0x2ee
    call StatusMessage_
    add esp, 8
ruins_at_028f:
    cmp dx, 0xa
    {disp32} ja ruins_at_038a
    xor eax, eax
    mov ax, dx
    jmp dword ptr cs:[eax*4 + ruins_dispatch_022c]
ruins_at_02a6:
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} jne ruins_at_038a
    {noimm8s} mov word ptr [_bHolly], 1
    pop edx
    pop ebx
    ret
ruins_at_02bf:
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} jne ruins_at_038a
    cmp word ptr [_bSnakeCam], 0
    sete al
    xor ah, dh
    mov word ptr [_bSnakeCam], ax
    pop edx
    pop ebx
    ret
ruins_at_02e2:
    or byte ptr [_lLocalCodes], 0x20
    pop edx
    pop ebx
    ret
ruins_at_02ec:
    {noimm8s} mov ebx, 1
    call GrabMap_
    mov word ptr [_bShowTowers], bx
    pop edx
    pop ebx
    ret
ruins_at_0300:
    cmp word ptr [_bCoordinates], 0
    sete al
    xor ah, ah
    mov word ptr [_bCoordinates], ax
    pop edx
    pop ebx
    ret
ruins_at_0316:
    or byte ptr [_lLocalCodes], 0x40
    pop edx
    pop ebx
    ret
ruins_at_0320:
    or byte ptr [_lLocalCodes], 0x80
    pop edx
    pop ebx
    ret
ruins_at_032a:
    or byte ptr [_lLocalCodes + 1], 1
    pop edx
    pop ebx
    ret
ruins_at_0334:
    cmp dword ptr [_nNetPlayerCount], 0
    jne ruins_at_038a
    cmp word ptr [_bSlipMode], 0
    sete al
    xor ah, dh
    mov word ptr [_bSlipMode], ax
    test ax, ax
    je ruins_at_035c
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 4
    jmp ruins_at_0361
ruins_at_035c:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 7
ruins_at_0361:
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 11
    {noimm8s} push 0x12c
    call StatusMessage_
    add esp, 0xc
    pop edx
    pop ebx
    ret
ruins_at_0377:
    cmp word ptr [_bDoFlashes], 0
    sete al
    xor ah, dh
    mov word ptr [_bDoFlashes], ax
ruins_at_038a:
    pop edx
    pop ebx
    ret
mysetbrightness_:
    push edx
    movsx eax, al
    {noimm8s} mov edx, 0x800
    shl eax, 9
    sub edx, eax
    mov dword ptr [_visibility], edx
    pop edx
    ret
    nop
ruins_dispatch_03a4:
    .long ruins_at_081c
ruins_dispatch_03a8:
    .long ruins_at_085f
ruins_dispatch_03ac:
    .long ruins_at_089f
ruins_dispatch_03b0:
    .long ruins_at_08df
ruins_dispatch_03b4:
    .long ruins_at_091f
ruins_dispatch_03b8:
    .long ruins_at_095f
ruins_dispatch_03bc:
    .long ruins_at_09a0
ruins_dispatch_03c0:
    .long ruins_at_09da
ruins_dispatch_03c4:
    .long ruins_at_0a14
ruins_dispatch_03c8:
    .long ruins_at_0a4e
ruins_dispatch_03cc:
    .long ruins_at_0a8a
ruins_dispatch_03d0:
    .long ruins_at_0ac1
ruins_dispatch_03d4:
    .long ruins_at_0b00
ruins_dispatch_03d8:
    .long ruins_at_0b3a
CheckKeys_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 1
    test al, 1
    {disp32} je ruins_at_046b
    cmp word ptr [_bHiRes], 0
    je ruins_at_0405
    {noimm8s} mov eax, 0x20
    jmp ruins_at_040a
ruins_at_0405:
    {noimm8s} mov eax, 0x10
ruins_at_040a:
    movsx edx, word ptr [_screensize]
    cmp edx, dword ptr [_xdim]
    jne ruins_at_0433
    cmp word ptr [_bFullScreen], 0
    jne ruins_at_0461
    {noimm8s} mov word ptr [_bFullScreen], 1
    call UnMaskStatus_
    jmp ruins_at_0461
ruins_at_0433:
    mov bx, word ptr [_screensize]
    add ebx, eax
    mov ecx, dword ptr [_xdim]
    movsx eax, bx
    mov word ptr [_screensize], bx
    cmp eax, ecx
    jle ruins_at_045c
    mov ax, word ptr [_xdim]
    mov word ptr [_screensize], ax
ruins_at_045c:
    call UpdateScreenSize_
ruins_at_0461:
    {noimm8s} mov eax, 0x21
    call CONTROL_ClearButton_
ruins_at_046b:
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 5
    test al, 1
    je ruins_at_0491
    mov ebp, dword ptr [_lMouseSens]
    cmp ebp, 0x40
    jge ruins_at_048a
    lea eax, [ebp + 1]
    mov dword ptr [_lMouseSens], eax
ruins_at_048a:
    {noimm8s} mov eax, 0x25
    jmp ruins_at_04b6
ruins_at_0491:
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 6
    test al, 1
    je ruins_at_04d4
    mov esi, dword ptr [_lMouseSens]
    cmp esi, 1
    jl ruins_at_04b1
    lea edi, [esi - 1]
    mov dword ptr [_lMouseSens], edi
ruins_at_04b1:
    {noimm8s} mov eax, 0x26
ruins_at_04b6:
    call CONTROL_ClearButton_
    mov edx, dword ptr [_lMouseSens]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 24
    {noimm8s} push 0x1f4
    call StatusMessage_
    add esp, 0xc
ruins_at_04d4:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x1e
    test al, 1
    je ruins_at_0515
    mov di, word ptr [_nGamma]
    inc edi
    movsx eax, di
    mov word ptr [_nGamma], di
    cmp eax, 4
    jle ruins_at_04ff
    xor eax, eax
    mov word ptr [_nGamma], ax
ruins_at_04ff:
    movsx eax, byte ptr [_nGamma]
    call mysetbrightness_
    {noimm8s} mov eax, 0x1e
    call CONTROL_ClearButton_
ruins_at_0515:
    test byte ptr [_CONTROL_ButtonState2], 1
    je ruins_at_057a
    cmp word ptr [_bHiRes], 0
    je ruins_at_052f
    {noimm8s} mov eax, 0x20
    jmp ruins_at_0534
ruins_at_052f:
    {noimm8s} mov eax, 0x10
ruins_at_0534:
    cmp word ptr [_bFullScreen], 0
    je ruins_at_0549
    xor esi, esi
    mov word ptr [_bFullScreen], si
    jmp ruins_at_056b
ruins_at_0549:
    movsx edx, word ptr [_screensize]
    movsx ebx, ax
    sub edx, ebx
    mov ebx, edx
    mov edx, dword ptr [_xdim]
    sar edx, 2
    cmp ebx, edx
    jle ruins_at_056b
    sub word ptr [_screensize], ax
ruins_at_056b:
    call UpdateScreenSize_
    {noimm8s} mov eax, 0x20
    call CONTROL_ClearButton_
ruins_at_057a:
    cmp byte ptr [_KB_KeyDown + 47], 0
    je ruins_at_05ac
    cmp byte ptr [_KB_KeyDown + 56], 0
    je ruins_at_05ac
    xor bh, bh
    mov byte ptr [_KB_KeyDown + 47], bh
    mov eax, dword ptr [_versionstr]
    push eax
    {noimm8s} push 0x12c
    call StatusMessage_
    add esp, 8
    {disp32} jmp ruins_at_0cf8
ruins_at_05ac:
    mov bl, byte ptr [_KB_KeyDown + 46]
    test bl, bl
    je ruins_at_05f3
    cmp byte ptr [_KB_KeyDown + 56], 0
    je ruins_at_05e6
    cmp word ptr [_nFreeze], 0
    jne ruins_at_05e6
    cmp word ptr [_bCamera], 0
    sete al
    xor ah, ah
    mov word ptr [_bCamera], ax
    test ax, ax
    je ruins_at_05e6
    call GrabPalette_
ruins_at_05e6:
    xor bl, bl
    mov byte ptr [_KB_KeyDown + 46], bl
    {disp32} jmp ruins_at_0cf8
ruins_at_05f3:
    cmp byte ptr [_KB_KeyDown + 89], 0
    {disp32} je ruins_at_0683
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} jne ruins_at_0cf8
    cmp word ptr [_bPause], 0
    je ruins_at_062d
    xor edi, edi
    xor dl, dl
    mov word ptr [_bPause], di
    mov byte ptr [_KB_KeyDown + 89], dl
    {disp32} jmp ruins_at_0cf8
ruins_at_062d:
    {noimm8s} mov esi, 1
    mov edi, esp
    mov word ptr [_bPause], si
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 52
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    call NoClip_
    mov eax, esp
    call MyGetStringWidth_
    movsx edx, ax
    {noimm8s} mov eax, 0x140
    sub eax, edx
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov ebx, esp
    xor ecx, ecx
    {noimm8s} mov esi, 0x64
    cwde
    mov edx, esi
    call myprintext_
    call Clip_
    call nextpage_
    {disp32} jmp ruins_at_0cf8
ruins_at_0683:
    cmp word ptr [_bInDemo], 0
    {disp32} jne ruins_at_0cf8
    call KB_KeyWaiting_
    test eax, eax
    {disp32} je ruins_at_0cf8
    call KB_Getch_
    mov dx, word ptr [_bHolly]
    mov byte ptr [esp + 0x14], al
    test dx, dx
    {disp32} je ruins_at_0c35
    test al, al
    jne ruins_at_06c5
    call KB_Getch_
    {disp32} jmp ruins_at_0c35
ruins_at_06c5:
    movsx edx, al
    cmp edx, 0xd
    {disp32} jne ruins_at_0bdf
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 59
    {noimm8s} mov eax, OFFSET FLAT:_sHollyStr
    call strtok_
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 61
    mov ebx, eax
    call strcmp_
    test eax, eax
    jne ruins_at_0755
    movsx esi, word ptr [_PlayerList + 6]
    imul esi, esi, 0x2b
    {noimm8s} mov eax, OFFSET FLAT:_sprite
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 66
    add esi, eax
    xor eax, eax
    call strtok_
    call atoi_
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 66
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
    {disp32} jmp ruins_at_0bd5
ruins_at_0755:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 68
    mov eax, ebx
    call strcmp_
    test eax, eax
    jne ruins_at_077f
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 59
    call strtok_
    call atoi_
    mov word ptr [_levelnew], ax
    {disp32} jmp ruins_at_0bd5
ruins_at_077f:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 74
    mov eax, ebx
    call strcmp_
    test eax, eax
    jne ruins_at_07c0
    mov ecx, eax
    xor ebx, ebx
    shl ecx, 3
ruins_at_0796:
    cmp word ptr [ecx + _channel + 4], 0
    sete al
    xor ah, ah
    add ecx, 8
    movsx edx, ax
    movsx eax, bx
    inc ebx
    call ChangeChannel_
    {noimm8s} cmp ebx, 0x1000
    {disp32} jge ruins_at_0bd5
    jmp ruins_at_0796
ruins_at_07c0:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 80
    mov eax, ebx
    call strcmp_
    test eax, eax
    jne ruins_at_07da
    call FinishLevel_
    {disp32} jmp ruins_at_0bd5
ruins_at_07da:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 85
    mov eax, ebx
    call strcmp_
    test eax, eax
    {disp32} jne ruins_at_0b70
    mov ebx, dword ptr [_nNetPlayerCount]
    test ebx, ebx
    {disp32} jne ruins_at_0bd5
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 59
    call strtok_
    call atoi_
    cmp eax, 0xd
    {disp32} ja ruins_at_0bd5
    jmp dword ptr cs:[eax*4 + ruins_dispatch_03a4]
ruins_at_081c:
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
    {disp32} jmp ruins_at_0bd5
ruins_at_085f:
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
    {disp32} jmp ruins_at_0bd5
ruins_at_089f:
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
    {disp32} jmp ruins_at_0bd5
ruins_at_08df:
    movsx eax, word ptr [_inita]
    push eax
    movsx eax, word ptr [_initsect]
    mov edi, dword ptr [_initz]
    push eax
    mov eax, dword ptr [_nLocalPlayer]
    mov ebx, dword ptr [_inity]
    mov edx, dword ptr [_initx]
    movsx ecx, word ptr [eax*2 + _eyelevel]
    {noimm8s} mov eax, 0xffffffff
    add ecx, edi
    call BuildFish_
    {disp32} jmp ruins_at_0bd5
ruins_at_091f:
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
    {disp32} jmp ruins_at_0bd5
ruins_at_095f:
    push ebx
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
    {disp32} jmp ruins_at_0bd5
ruins_at_09a0:
    movsx eax, word ptr [_inita]
    push ebx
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
    {disp32} jmp ruins_at_0bd5
ruins_at_09da:
    movsx eax, word ptr [_inita]
    push ebx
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
    {disp32} jmp ruins_at_0bd5
ruins_at_0a14:
    movsx eax, word ptr [_inita]
    push ebx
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
    {disp32} jmp ruins_at_0bd5
ruins_at_0a4e:
    movsx eax, word ptr [_inita]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ecx, dword ptr [_inity]
    push edx
    mov esi, dword ptr [edx + eax*4 + _sector + 16]
    mov ebx, dword ptr [_initx]
    push esi
    {noimm8s} mov edx, 0xffffffff
    xor eax, eax
ruins_at_0a80:
    call BuildRoach_
    {disp32} jmp ruins_at_0bd5
ruins_at_0a8a:
    movsx eax, word ptr [_inita]
    movsx edx, word ptr [_initsect]
    push eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [_initx]
    push edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    {noimm8s} mov edx, 0xffffffff
    push ecx
    {noimm8s} mov eax, 1
    mov ecx, dword ptr [_inity]
    jmp ruins_at_0a80
ruins_at_0ac1:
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
    {disp32} jmp ruins_at_0bd5
ruins_at_0b00:
    movsx eax, word ptr [_inita]
    push ebx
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
    {disp32} jmp ruins_at_0bd5
ruins_at_0b3a:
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
    jmp ruins_at_0bd5
ruins_at_0b70:
    {noimm8s} mov edi, OFFSET FLAT:_sHollyStr
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    jne ruins_at_0b9d
    {noimm8s} push OFFSET FLAT:__nullarea + 59
    xor ebx, ebx
    push 1
    mov word ptr [_bHolly], bx
    call StatusMessage_
    add esp, 8
    jmp ruins_at_0bd5
ruins_at_0b9d:
    xor ebx, ebx
    jmp ruins_at_0bca
ruins_at_0ba1:
    movsx edx, word ptr [_nFirstPassword]
    add edx, ebx
    {noimm8s} mov eax, OFFSET FLAT:_sHollyStr
    mov edx, dword ptr [edx*4 + _gString]
    call strcmp_
    test eax, eax
    jne ruins_at_0bc9
    movsx eax, bx
    call DoPassword_
    jmp ruins_at_0bd5
ruins_at_0bc9:
    inc ebx
ruins_at_0bca:
    movsx eax, word ptr [_nPasswordCount]
    cmp ebx, eax
    jl ruins_at_0ba1
ruins_at_0bd5:
    xor cl, cl
    mov byte ptr [_sHollyStr], cl
    jmp ruins_at_0c35
ruins_at_0bdf:
    cmp edx, 8
    jne ruins_at_0c0e
    {noimm8s} mov edi, OFFSET FLAT:_sHollyStr
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    je ruins_at_0c35
    {noimm8s} mov edi, OFFSET FLAT:_sHollyStr
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov byte ptr [ecx + _worktile + 41127], bl
    jmp ruins_at_0c35
ruins_at_0c0e:
    {noimm8s} mov edi, OFFSET FLAT:_sHollyStr
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    cmp ecx, 0x27
    jae ruins_at_0c35
    mov eax, edx
    call _toupper_
    mov byte ptr [ecx + _sHollyStr], al
    mov byte ptr [ecx + _sHollyStr + 1], bl
ruins_at_0c35:
    mov al, byte ptr [esp + 0x14]
    inc al
    {noimm8s} and eax, 0xff
    movsx eax, byte ptr [eax + __IsTable]
    test al, 0xc0
    {disp32} je ruins_at_0cf8
    movsx eax, byte ptr [esp + 0x14]
    call _toupper_
    movsx ebx, word ptr [_nCodeMin]
    mov byte ptr [esp + 0x14], al
    mov ecx, ebx
    mov edx, ebx
    shl ecx, 2
    dec edx
    {disp32} jmp ruins_at_0cd9
ruins_at_0c71:
    movsx eax, word ptr [_nCodeIndex]
    mov esi, dword ptr [ecx + _gString]
    mov al, byte ptr [esi + eax]
    mov ah, byte ptr [esp + 0x14]
    cmp al, ah
    jne ruins_at_0cbe
    mov di, word ptr [_nCodeIndex]
    inc edi
    mov word ptr [_nCodeMin], bx
    movsx eax, di
    mov word ptr [_nCodeIndex], di
    cmp byte ptr [esi + eax], 0
    jne ruins_at_0ce4
    sub bx, word ptr [_nFirstPassword]
    movsx eax, bx
    call DoPassword_
    call ResetPassword_
    jmp ruins_at_0ce4
ruins_at_0cbe:
    jge ruins_at_0ccb
    mov eax, ebx
    inc eax
    mov word ptr [_nCodeMin], ax
    jmp ruins_at_0cd4
ruins_at_0ccb:
    jle ruins_at_0cd4
    mov word ptr [_nCodeMax], dx
ruins_at_0cd4:
    add ecx, 4
    inc edx
    inc ebx
ruins_at_0cd9:
    movsx eax, word ptr [_nCodeMax]
    cmp ebx, eax
    jle ruins_at_0c71
ruins_at_0ce4:
    mov ax, word ptr [_nCodeMin]
    cmp ax, word ptr [_nCodeMax]
    jle ruins_at_0cf8
    call ResetPassword_
ruins_at_0cf8:
    add esp, 0x18
ruins_at_0cfb:
    pop ebp
ruins_at_0cfc:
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
    call playCDtrack_
    xor eax, eax
    xor edx, edx
    call FadeOut_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 94
    mov dword ptr [esp + 4], edx
    call FindGString_
    mov esi, eax
ruins_at_0d33:
    movsx eax, si
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 102
    mov eax, dword ptr [eax*4 + _gString]
    call strcmp_
    test eax, eax
    {disp32} je ruins_at_0e39
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    mov ebx, esi
ruins_at_0d5d:
    movsx edi, si
    mov edi, dword ptr [edi*4 + _gString]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    test ecx, ecx
    je ruins_at_0d78
    inc esi
    jmp ruins_at_0d5d
ruins_at_0d78:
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
    mov dword ptr [esp + 8], edx
    jmp ruins_at_0de3
ruins_at_0da1:
    movsx eax, word ptr [esp + 8]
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
    mov ebx, dword ptr [esp + 8]
    add edi, 4
    add ebx, 0xa
    inc ebp
    mov dword ptr [esp + 8], ebx
ruins_at_0de3:
    movsx eax, si
    cmp ebp, eax
    jl ruins_at_0da1
    call nextpage_
    inc esi
    call FadeIn_
    mov edx, dword ptr [_totalclock]
    {noimm8s} add edx, 0x258
ruins_at_0e01:
    cmp edx, dword ptr [_totalclock]
    jle ruins_at_0e2d
    cmp byte ptr [_KB_KeyDown + 88], 0
    je ruins_at_0e01
    mov ecx, dword ptr [esp + 4]
    inc ecx
    xor bl, bl
    mov dword ptr [esp + 4], ecx
    mov byte ptr [_KB_KeyDown + 88], bl
    movsx eax, cx
    cmp eax, 5
    jg ruins_at_0e57
    jmp ruins_at_0e01
ruins_at_0e2d:
    xor eax, eax
    call FadeOut_
    {disp32} jmp ruins_at_0d33
ruins_at_0e39:
    call CDplaying_
    test eax, eax
    je ruins_at_0e52
    call KB_KeyWaiting_
    test eax, eax
    je ruins_at_0e39
    call KB_Getch_
    jmp ruins_at_0e39
ruins_at_0e52:
    call Clip_
ruins_at_0e57:
    add esp, 0xc
    {disp32} jmp ruins_at_0cfb
FinishLevel_:
    push ebx
    push edx
    push esi
    push edi
    mov ax, word ptr [_levelnum]
    cmp ax, word ptr [_nBestLevel]
    jle ruins_at_0e79
    dec eax
    mov word ptr [_nBestLevel], ax
ruins_at_0e79:
    mov ax, word ptr [_levelnum]
    inc eax
    xor ebx, ebx
    mov word ptr [_levelnew], ax
    call StopAllSounds_
    movsx eax, word ptr [_levelnum]
    mov word ptr [_bCamera], bx
    mov word ptr [_bMapMode], bx
    cmp eax, 0x14
    je ruins_at_0ef9
    {noimm8s} mov eax, 4
    call EraseScreen_
    {noimm8s} mov eax, 1
    call SetLocalChan_
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 118]
    call PlayLocalSound_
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
ruins_at_0ef9:
    {noimm8s} mov eax, 1
    call FadeOut_
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    mov si, word ptr [_levelnum]
    test si, si
    jne ruins_at_0f33
    {noimm8s} mov edx, 0x64
    mov word ptr [_nPlayerLives], si
    mov word ptr [_levelnew], dx
    pop edi
    pop esi
    pop edx
    pop ebx
    ret
ruins_at_0f33:
    movsx eax, si
    call DoAfterCinemaScene_
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jne ruins_at_0f55
    xor edi, edi
    call DoCredits_
    mov word ptr [_nPlayerLives], di
ruins_at_0f55:
    pop edi
    pop esi
ruins_at_0f57:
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
    jne ruins_at_0fdf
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
ruins_at_0fdf:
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
    movsx ebx, word ptr [_headspritestat + 814]
ruins_at_1064:
    cmp ebx, -1
    {disp32} je ruins_at_0f57
    xor eax, eax
    movsx edx, bx
    mov ax, word ptr [_StaticSound + 148]
    call PlayFX2_
    movsx ebx, word ptr [ebx*2 + _nextspritestat]
    jmp ruins_at_1064
DoRedAlert_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push eax
    test ax, ax
    je ruins_at_10aa
    {noimm8s} mov ebx, 0x45
    {noimm8s} mov ecx, 0x1e
    mov word ptr [_nAlarmTicks], bx
    mov word ptr [_nRedTicks], cx
ruins_at_10aa:
    movsx edi, word ptr [_headspritestat + 810]
ruins_at_10b1:
    cmp edi, -1
    {disp32} je ruins_at_0172
    cmp word ptr [esp], 0
    je ruins_at_110e
    imul esi, edi, 0x2b
    movsx eax, word ptr [esi + _sprite + 33]
    mov ecx, dword ptr [esi + _sprite + 8]
    mov ebx, dword ptr [esi + _sprite + 4]
    push eax
    xor eax, eax
    mov edx, dword ptr [esi + _sprite]
    mov ax, word ptr [_StaticSound + 146]
    call PlayFXAtXYZ_
    {noimm8s} push 0xc0
    mov ecx, dword ptr [esi + _sprite + 8]
    mov ebx, dword ptr [esi + _sprite + 4]
    mov edx, dword ptr [esi + _sprite]
    movsx eax, word ptr [esi + _sprite + 33]
    call AddFlash_
ruins_at_110e:
    movsx edi, word ptr [edi*2 + _nextspritestat]
    jmp ruins_at_10b1
LockEnergyTiles_:
    push edx
    mov byte ptr [_loadtilelockmode], 1
    {noimm8s} mov eax, 0xe13
    call loadtile_
    {noimm8s} mov eax, 0xe14
    call loadtile_
    {noimm8s} mov eax, 0xe15
    xor dl, dl
    call loadtile_
    mov byte ptr [_loadtilelockmode], dl
    pop edx
    ret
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
    je ruins_at_11a3
    mov word ptr [_nClockVal], si
    call DoClockBeep_
ruins_at_11a3:
    test esi, esi
    je ruins_at_1201
    mov edi, esi
    and edi, 0xf
    movsx edx, word ptr [edi*2 + _tilesizy + 7212]
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov ecx, 0x20
    movsx edx, word ptr [edi*2 + _tilesizx + 7212]
    sub ecx, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov ebx, ebp
    {noimm8s} add edi, 0xe16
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
    jmp ruins_at_11a3
ruins_at_1201:
    call DoEnergyTile_
    {disp32} jmp ruins_at_0cfb
    nop
ruins_dispatch_120c:
    .long ruins_at_13ae
ruins_dispatch_1210:
    .long ruins_at_13ae
ruins_dispatch_1214:
    .long ruins_at_13ae
ruins_dispatch_1218:
    .long ruins_at_13ae
ruins_dispatch_121c:
    .long ruins_at_239d
ruins_dispatch_1220:
    .long ruins_at_1882
ruins_dispatch_1224:
    .long ruins_at_2180
ruins_dispatch_1228:
    .long ruins_at_21b0
main_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov ebp, eax
    mov dword ptr [esp], edx
    xor edx, edx
    {noimm8s} mov esi, 1
    mov dword ptr [esp + 4], edx
    mov word ptr [_levelnew], si
    mov word ptr [_wConsoleNode], dx
    mov edi, esi
    {disp32} jmp ruins_at_1537
ruins_at_1259:
    mov ecx, dword ptr [esp]
    mov ecx, dword ptr [ecx + eax*4]
    movsx eax, byte ptr [ecx]
    cmp eax, 0x2f
    {disp32} jne ruins_at_1536
    inc ecx
    mov eax, ecx
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 106
    call _strlwr_
    mov eax, ecx
    call strcmp_
    test eax, eax
    jne ruins_at_1291
    {noimm8s} mov word ptr [_bNoCreatures], 1
    {disp32} jmp ruins_at_1536
ruins_at_1291:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 118
    mov eax, ecx
    call strcmp_
    test eax, eax
    jne ruins_at_12af
    {noimm8s} mov word ptr [_bNoSound], 1
    {disp32} jmp ruins_at_1536
ruins_at_12af:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 126
    mov eax, ecx
    call strcmp_
    test eax, eax
    jne ruins_at_1301
    cmp word ptr [_bPlayback], 0
    {disp32} jne ruins_at_1536
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 133
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 137
    call fopen_
    mov dword ptr [_vcrfp], eax
    test eax, eax
    jne ruins_at_12f3
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 146
ruins_at_12ea:
    push eax
    add esp, 4
    {disp32} jmp ruins_at_1536
ruins_at_12f3:
    {noimm8s} mov word ptr [_bRecord], 1
    {disp32} jmp ruins_at_1536
ruins_at_1301:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 182
    mov eax, ecx
    call strcmp_
    test eax, eax
    jne ruins_at_1351
    cmp word ptr [_bRecord], 0
    {disp32} jne ruins_at_1536
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 191
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 137
    call fopen_
    mov dword ptr [_vcrfp], eax
    test eax, eax
    jne ruins_at_133e
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 194
    jmp ruins_at_12ea
ruins_at_133e:
    {noimm8s} mov ebx, 1
    xor esi, esi
    mov word ptr [_bPlayback], bx
    {disp32} jmp ruins_at_1536
ruins_at_1351:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 239
    mov eax, ecx
    call strncmp_
    test eax, eax
    jne ruins_at_13cd
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 1
    {noimm8s} mov esi, 2
    add ecx, 4
    mov word ptr [_bSerialPlay], bx
    mov dword ptr [_nNetPlayerCount], edx
    mov word ptr [_nTotalPlayers], si
    mov bh, byte ptr [ecx]
    xor esi, esi
    test bh, bh
    je ruins_at_13ae
    movsx ax, bh
    sub eax, 0x31
    {noimm8s} cmp ax, 3
    ja ruins_at_13ae
    {noimm8s} and eax, 0xffff
    jmp dword ptr cs:[eax*4 + ruins_dispatch_120c]
ruins_at_13ae:
    cmp word ptr [_forcelevel], 0
ruins_at_13b6:
    {disp32} jge ruins_at_1536
    mov ax, word ptr [_levelnew]
    mov word ptr [_forcelevel], ax
    {disp32} jmp ruins_at_1536
ruins_at_13cd:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 244
    mov eax, ecx
    call strcmp_
    test eax, eax
    jne ruins_at_1415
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
    jmp ruins_at_13b6
ruins_at_1415:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 250
    mov eax, ecx
    call _stricmp_
    test eax, eax
    jne ruins_at_1451
    {noimm8s} mov esi, 0xffffffff
    mov ax, word ptr [_levelnew]
    mov dword ptr [_nNetPlayerCount], esi
    xor esi, esi
    mov word ptr [_forcelevel], ax
    mov word ptr [_bModemPlay], si
    mov word ptr [_bSerialPlay], si
    {disp32} jmp ruins_at_1536
ruins_at_1451:
    movsx eax, byte ptr [ecx]
    call _tolower_
    cmp eax, 0x68
    jb ruins_at_1475
    jbe ruins_at_147f
    cmp eax, 0x73
    {disp32} jb ruins_at_14fa
    jbe ruins_at_1489
    cmp eax, 0x74
    je ruins_at_149c
    {disp32} jmp ruins_at_14fa
ruins_at_1475:
    cmp eax, 0x63
    je ruins_at_14cb
    {disp32} jmp ruins_at_14fa
ruins_at_147f:
    call SetHiRes_
    {disp32} jmp ruins_at_1536
ruins_at_1489:
    lea eax, [ecx + 1]
    call atoi_
    mov word ptr [_socket], ax
    {disp32} jmp ruins_at_1536
ruins_at_149c:
    lea eax, [ecx + 1]
    call atoi_
    mov dword ptr [_nNetTime], eax
    test eax, eax
    jg ruins_at_14ba
    xor ecx, ecx
ruins_at_14af:
    mov dword ptr [_nNetTime], ecx
    {disp32} jmp ruins_at_1536
ruins_at_14ba:
    mov ecx, eax
    shl ecx, 3
    sub ecx, eax
    shl ecx, 5
    add ecx, eax
    shl ecx, 3
    jmp ruins_at_14af
ruins_at_14cb:
    inc ecx
    movsx eax, byte ptr [ecx]
    cmp eax, 0x64
    jne ruins_at_1536
    inc ecx
    movsx eax, byte ptr [ecx]
    cmp eax, 0x6f
    jne ruins_at_1536
    inc ecx
    movsx eax, byte ptr [ecx]
    cmp eax, 0x66
    jne ruins_at_1536
    inc ecx
    movsx eax, byte ptr [ecx]
    cmp eax, 0x66
    jne ruins_at_1536
    {noimm8s} mov word ptr [_bNoCDCheck], 1
    jmp ruins_at_1536
ruins_at_14fa:
    mov al, byte ptr [ecx]
    inc al
    {noimm8s} and eax, 0xff
    mov al, byte ptr [eax + __IsTable]
    and al, 0x20
    movsx eax, al
    test eax, eax
    je ruins_at_1536
    mov eax, ecx
    call atoi_
    mov word ptr [_levelnew], ax
    mov word ptr [_forcelevel], ax
    cwde
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 258
    xor esi, esi
    call printf_
    add esp, 8
ruins_at_1536:
    inc edi
ruins_at_1537:
    movsx eax, di
    cmp eax, ebp
    {disp32} jl ruins_at_1259
    cmp dword ptr [_nNetPlayerCount], 0
    je ruins_at_1560
    movsx eax, word ptr [_forcelevel]
    cmp eax, -1
    jne ruins_at_1560
    {noimm8s} mov word ptr [_forcelevel], 1
ruins_at_1560:
    xor ecx, ecx
ruins_at_1562:
    lea eax, [ecx - 1]
    jmp ruins_at_1578
ruins_at_1567:
    mov ebx, dword ptr [ecx*4 + _gString]
    cmp ebx, dword ptr [eax*4 + _gString]
    je ruins_at_157c
    dec eax
ruins_at_1578:
    test eax, eax
    jge ruins_at_1567
ruins_at_157c:
    test eax, eax
    jge ruins_at_15ba
    xor edi, edi
    jmp ruins_at_158c
ruins_at_1584:
    mov bl, byte ptr [eax]
    xor bl, 0xff
    inc edi
    mov byte ptr [eax], bl
ruins_at_158c:
    mov edx, ecx
    shl edx, 2
    mov ebx, dword ptr [edx + _gString]
    lea eax, [ebx + edi]
    cmp byte ptr [eax], 0
    jne ruins_at_1584
    mov eax, ebx
    call _strupr_
    mov eax, dword ptr [edx + _gString]
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 282
    call strcmp_
    test eax, eax
    je ruins_at_15bd
ruins_at_15ba:
    inc ecx
    jmp ruins_at_1562
ruins_at_15bd:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 286
    call FindGString_
    mov word ptr [_nItemTextIndex], ax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 292
    call FindGString_
    mov word ptr [_nFirstPassword], ax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 302
    call FindGString_
    mov word ptr [_nFirstPassInfo], ax
    xor eax, eax
    mov word ptr [_nPasswordCount], ax
    jmp ruins_at_15fe
ruins_at_15f7:
    inc word ptr [_nPasswordCount]
ruins_at_15fe:
    movsx edi, word ptr [_nFirstPassword]
    movsx edx, word ptr [_nPasswordCount]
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
    jne ruins_at_15f7
    call ResetPassword_
    call initcdaudio_
    mov word ptr [_nCDTracks], ax
    xor eax, eax
    call GetCurPal_
    call LoadConfig_
    cmp dword ptr [_nNetPlayerCount], -1
    jne ruins_at_166d
    movsx eax, word ptr [_nCfgNetPlayers]
    dec eax
    mov dword ptr [_nNetPlayerCount], eax
    mov dx, word ptr [_nTotalPlayers]
    mov ax, word ptr [_nNetPlayerCount]
    add edx, eax
    mov word ptr [_nTotalPlayers], dx
ruins_at_166d:
    call InitFX_
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} je ruins_at_170d
    call InitInput_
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
    jne ruins_at_16b8
    {noimm8s} mov dword ptr [_nNetTime], 0xffffffff
ruins_at_16b8:
    cmp word ptr [_bSerialPlay], 0
    jne ruins_at_170d
    movsx edx, word ptr [_nTotalPlayers]
    movsx eax, word ptr [_socket]
    call InitNet_
    test ax, ax
    jne ruins_at_16fb
    call AbortNetworkPlay_
    {noimm8s} push OFFSET FLAT:__nullarea + 311
    add esp, 4
    {noimm8s} push OFFSET FLAT:__nullarea + 311
    call printf_
    add esp, 4
    {noimm8s} mov eax, 0x3c
    jmp ruins_at_1708
ruins_at_16fb:
    {noimm8s} push OFFSET FLAT:__nullarea + 333
    add esp, 4
    {noimm8s} mov eax, 0x1e
ruins_at_1708:
    call WaitTicks_
ruins_at_170d:
    xor eax, eax
    call FadeOut_
    call InstallEngine_
    call KB_Startup_
    call SetupInput_
    call InitView_
    call myloadconfig_
    call LoadFX_
    movsx eax, word ptr [_gMusicVolume]
    call setCDaudiovolume_
    call LoadSequences_
    call InitStatus_
    call inittimer_
    xor eax, eax
    jmp ruins_at_175f
ruins_at_1751:
    {noimm8s} mov ebx, 3
    inc eax
    mov word ptr [edx*2 + _nPlayerLives], bx
ruins_at_175f:
    movsx edx, ax
    cmp edx, 8
    jl ruins_at_1751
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
    je ruins_at_17bc
    call InitSerial_
    test eax, eax
    jne ruins_at_17bc
    {noimm8s} push OFFSET FLAT:__nullarea + 357
    call bail2dos_
    add esp, 4
ruins_at_17bc:
    test si, si
    je ruins_at_17d9
ruins_at_17c1:
    cmp word ptr [esp + 4], 0
    jne ruins_at_17d9
    {noimm8s} mov edi, 1
    call DoTitle_
    mov dword ptr [esp + 4], edi
    jmp ruins_at_17c1
ruins_at_17d9:
    movsx eax, word ptr [_forcelevel]
    cmp eax, -1
    jle ruins_at_17f6
    mov ax, word ptr [_forcelevel]
    mov word ptr [_levelnew], ax
    {disp32} jmp ruins_at_1882
ruins_at_17f6:
    cmp word ptr [_bPlayback], 0
    {disp32} jne ruins_at_1882
ruins_at_1804:
    {noimm8s} mov edi, 0xffffffff
    xor eax, eax
    mov word ptr [_SavePosition], di
    call Menu_
    mov dword ptr [esp + 8], eax
    test ax, ax
    jl ruins_at_1836
    {disp32} jle ruins_at_239d
    {noimm8s} cmp ax, 3
    jl ruins_at_1882
    jle ruins_at_183d
    {noimm8s} cmp ax, 9
    je ruins_at_1848
    jmp ruins_at_1882
ruins_at_1836:
    cmp ax, di
    je ruins_at_1804
    jmp ruins_at_1882
ruins_at_183d:
    xor ebx, ebx
    mov word ptr [_forcelevel], bx
    jmp ruins_at_18a6
ruins_at_1848:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 191
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 375
    call fopen_
    mov dword ptr [_vcrfp], eax
    test eax, eax
    je ruins_at_1804
    xor eax, eax
    call InitRandom_
    {noimm8s} mov eax, 1
    mov word ptr [_bInDemo], ax
    mov word ptr [_bPlayback], ax
    call KB_FlushKeyboardQueue_
    call KB_ClearKeysDown_
ruins_at_1882:
    {noimm8s} mov ebx, 1
    mov ecx, dword ptr [_nNetPlayerCount]
    mov word ptr [_levelnew], bx
    mov word ptr [_levelnum], bx
    test ecx, ecx
    jne ruins_at_18a6
    xor eax, eax
    call FadeOut_
ruins_at_18a6:
    xor esi, esi
    xor edx, edx
    mov word ptr [_bCamera], si
    call ClearCinemaSeen_
    {noimm8s} mov eax, 0xffffffff
    mov word ptr [_PlayerCount], si
    mov word ptr [_lastlevel], ax
    jmp ruins_at_191c
ruins_at_18ca:
    call GrabPlayer_
    mov ebx, eax
    test ax, ax
    jge ruins_at_18e3
    {noimm8s} push OFFSET FLAT:__nullarea + 384
    call bail2dos_
    add esp, 4
ruins_at_18e3:
    movsx ebx, bx
    mov eax, ebx
    call InitPlayerInventory_
    mov eax, ebx
    mov bx, word ptr [_wConsoleNode]
    shl eax, 6
    cmp dx, bx
    jne ruins_at_1909
    {noimm8s} mov word ptr [eax + _PlayerList + 10], 0xfffd
    jmp ruins_at_191b
ruins_at_1909:
    cmp dword ptr [_nNetPlayerCount], 0
    je ruins_at_191b
    {noimm8s} mov word ptr [eax + _PlayerList + 10], 0xfffc
ruins_at_191b:
    inc edx
ruins_at_191c:
    cmp dx, word ptr [_nTotalPlayers]
    jl ruins_at_18ca
    xor esi, esi
    mov cx, word ptr [_bPlayback]
    mov dword ptr [_nNetMoves], esi
    test cx, cx
    je ruins_at_195d
    mov eax, dword ptr [_vcrfp]
    call GameLoad2_
    movsx ax, byte ptr [_GameStats]
    mov word ptr [_levelnew], ax
    mov word ptr [_levelnum], ax
    mov word ptr [_forcelevel], ax
ruins_at_195d:
    movsx eax, word ptr [_forcelevel]
    cmp eax, -1
    jle ruins_at_19b3
    mov ax, word ptr [_forcelevel]
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [_levelnew], ax
    call UpdateInputs_
    mov si, word ptr [_bRecord]
    mov word ptr [_forcelevel], cx
    test si, si
    {disp32} je ruins_at_1ad3
    cmp word ptr [_bInDemo], 0
    {disp32} jne ruins_at_1ad3
    mov eax, dword ptr [_vcrfp]
    call GameSave2_
    {disp32} jmp ruins_at_1ad3
ruins_at_19b3:
    call UpdateInputs_
    {noimm8s} mov edi, 1
    movsx eax, word ptr [esp + 8]
    mov dword ptr [_nNetMoves], edi
    cmp eax, 2
    jne ruins_at_19fb
    {noimm8s} mov esi, 1
    movsx eax, word ptr [_SavePosition]
    mov word ptr [_levelnew], si
    mov word ptr [_levelnum], si
    call GameLoad_
    mov word ptr [_levelnew], ax
    {noimm8s} mov word ptr [_lastlevel], 0xffff
ruins_at_19fb:
    cmp word ptr [_bRecord], 0
    je ruins_at_1a19
    cmp word ptr [_bInDemo], 0
    jne ruins_at_1a19
    mov eax, dword ptr [_vcrfp]
    call GameSave2_
ruins_at_1a19:
    mov ax, word ptr [_levelnew]
    dec eax
    mov word ptr [_nBestLevel], ax
ruins_at_1a26:
    mov eax, dword ptr [_nLocalPlayer]
    cmp word ptr [eax*2 + _nPlayerLives], 0
    {disp32} jle ruins_at_1804
    movsx eax, word ptr [_levelnew]
    cmp eax, 0x63
    {disp32} jg ruins_at_239d
    cmp word ptr [_bInDemo], 0
    jne ruins_at_1a7f
    mov dx, word ptr [_levelnew]
    cmp dx, word ptr [_nBestLevel]
    jle ruins_at_1a7f
    test dx, dx
    je ruins_at_1a7f
    cmp eax, 0x14
    jg ruins_at_1a7f
    movsx eax, word ptr [_SavePosition]
    cmp eax, -1
    jle ruins_at_1a7f
    call GameSave_
ruins_at_1a7f:
    cmp dword ptr [_nNetPlayerCount], 0
    jne ruins_at_1abe
    cmp word ptr [_bPlayback], 0
    jne ruins_at_1abe
    mov ax, word ptr [_levelnew]
    test ax, ax
    jle ruins_at_1abe
    movsx edx, ax
    cmp edx, 0x14
    jg ruins_at_1abe
    movsx ebx, word ptr [_nBestLevel]
    movsx eax, word ptr [_levelnum]
    call showmap_
    mov word ptr [_levelnew], ax
ruins_at_1abe:
    mov ax, word ptr [_levelnew]
    cmp ax, word ptr [_nBestLevel]
    jle ruins_at_1ad3
    mov word ptr [_nBestLevel], ax
ruins_at_1ad3:
    movsx eax, word ptr [_levelnew]
    cmp eax, -1
    {disp32} je ruins_at_1bbb
    call CDplaying_
    test eax, eax
    je ruins_at_1af1
    call fadecdaudio_
ruins_at_1af1:
    call CheckCD_
    cmp word ptr [_bNoCDCheck], 0
    jne ruins_at_1b4d
ruins_at_1b00:
    call checkcdrom_
    test ax, ax
    jne ruins_at_1b4d
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    {noimm8s} push OFFSET FLAT:__nullarea + 411
    {noimm8s} push OFFSET FLAT:__nullarea + 426
    push 0
    push 2
    call Query_
    add esp, 0x10
    call KB_ClearKeysDown_
    call KB_Getch_
    movsx eax, al
    cmp eax, 0x1b
    jne ruins_at_1b00
    {noimm8s} push OFFSET FLAT:__nullarea + 447
    call bail2dos_
    add esp, 4
    jmp ruins_at_1b00
ruins_at_1b4d:
    movsx eax, word ptr [_levelnew]
    cmp eax, 0x14
    jne ruins_at_1b87
    {noimm8s} mov edi, 0x13c68
    {noimm8s} mov esi, 0x1e
    mov dword ptr [_lCountDown], edi
    xor edi, edi
    mov word ptr [_nAlarmTicks], si
    mov word ptr [_nRedTicks], di
    mov word ptr [_nClockVal], di
    mov word ptr [_nEnergyTowers], di
ruins_at_1b87:
    movsx eax, word ptr [_levelnew]
    call LoadLevel_
    test ax, ax
    jne ruins_at_1bad
    movsx eax, word ptr [_levelnew]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 456
    add esp, 8
    {disp32} jmp ruins_at_239d
ruins_at_1bad:
    {noimm8s} mov word ptr [_levelnew], 0xffff
    {disp32} jmp ruins_at_1ad3
ruins_at_1bbb:
    cmp dword ptr [_nNetPlayerCount], 0
    jne ruins_at_1bf8
    mov ax, word ptr [_lastlevel]
    cmp ax, word ptr [_levelnum]
    jne ruins_at_1bf8
    {noimm8s} push OFFSET FLAT:_inita
    {noimm8s} mov ecx, OFFSET FLAT:_initz
    {noimm8s} mov ebx, OFFSET FLAT:_inity
    {noimm8s} mov edx, OFFSET FLAT:_initx
    {noimm8s} push OFFSET FLAT:_initsect
    movsx eax, word ptr [_nLocalPlayer]
    call RestoreSavePoint_
ruins_at_1bf8:
    mov ax, word ptr [_levelnum]
    xor edi, edi
    mov word ptr [_lastlevel], ax
    jmp ruins_at_1c43
ruins_at_1c08:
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
ruins_at_1c43:
    cmp di, word ptr [_nTotalPlayers]
    jl ruins_at_1c08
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
    je ruins_at_1cd0
    call ClearSerialInbuf_
ruins_at_1cd0:
    movsx eax, byte ptr [_nGamma]
    call mysetbrightness_
    mov edi, dword ptr [_totalclock]
ruins_at_1ce2:
    cmp word ptr [_levelnew], 0
    {disp32} jge ruins_at_1a26
    cmp word ptr [_nCDTrackLength], 0
    jne ruins_at_1d47
    cmp word ptr [_nFreeze], 0
    jne ruins_at_1d47
    cmp dword ptr [_nNetPlayerCount], 0
    jne ruins_at_1d47
    mov ax, word ptr [_levelnum]
    test ax, ax
    je ruins_at_1d19
    dec eax
ruins_at_1d19:
    movsx edx, ax
    {noimm8s} mov ebx, 8
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    add edx, 0xb
    movsx eax, dx
    call playCDtrack_
    mov word ptr [_nCDTrackLength], ax
    test ax, ax
    jne ruins_at_1d47
    {noimm8s} mov word ptr [_nCDTrackLength], 0xffff
ruins_at_1d47:
    call SetView1_
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jne ruins_at_1d67
    call LockEnergyTiles_
    call DoEnergyTile_
    call DrawClock_
ruins_at_1d67:
    call DrawView_
    call UpdateMap_
    cmp word ptr [_bMapMode], 0
    je ruins_at_1de1
    cmp word ptr [_bHiRes], 0
    je ruins_at_1ddc
    mov ax, word ptr [_nViewBottom]
    mov dx, word ptr [_nMaskY]
    cmp ax, dx
    jle ruins_at_1ddc
    movsx ebx, word ptr [_nViewRight]
    movsx eax, word ptr [_nViewLeft]
    movsx ecx, dx
    movsx edx, word ptr [_nViewTop]
    call setview_
    call DrawMap_
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call setview_
    jmp ruins_at_1de1
ruins_at_1ddc:
    call DrawMap_
ruins_at_1de1:
    call nextpage_
    call CONTROL_GetButtonInput_
    call CheckKeys_
    {noimm8s} mov ebx, 1
    call UpdateSounds_
    mov word ptr [_bInMove], bx
    mov edx, dword ptr [_totalclock]
    sub edx, edi
    mov eax, edx
    sar edx, 0x1f
    shl edx, 2
    {load} sbb eax, edx
    sar eax, 2
    mov dword ptr [_moveframes], eax
    cmp eax, 4
    jle ruins_at_1e2a
    {noimm8s} mov dword ptr [_moveframes], 4
ruins_at_1e2a:
    cmp dword ptr [_moveframes], 0
    je ruins_at_1e39
    mov edi, dword ptr [_totalclock]
ruins_at_1e39:
    cmp word ptr [_bPlayback], 0
    je ruins_at_1ea8
    cmp word ptr [_bInDemo], 0
    je ruins_at_1e56
    call KB_KeyWaiting_
    test eax, eax
    jne ruins_at_1e64
ruins_at_1e56:
    call ReadPlaybackInputs_
    test ax, ax
    {disp32} jne ruins_at_1f3a
ruins_at_1e64:
    call KB_Getch_
    cbw
    test ax, ax
    {disp32} je ruins_at_1f3a
    call KB_FlushKeyboardQueue_
    call KB_ClearKeysDown_
    xor ecx, ecx
    mov esi, dword ptr [_vcrfp]
    mov word ptr [_bPlayback], cx
    mov word ptr [_bInDemo], cx
    test esi, esi
    {disp32} je ruins_at_1804
    mov eax, esi
    call fclose_
    {disp32} jmp ruins_at_1804
ruins_at_1ea8:
    movsx eax, word ptr [_bRecord]
    or eax, dword ptr [_moveframes]
    {disp32} je ruins_at_1f3a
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
    mov ax, word ptr [_nPlayerDAng]
    mov word ptr [ecx + _sPlayerInput + 8], ax
    mov ax, word ptr [_besttarget]
    mov edx, eax
    mov word ptr [ecx + _sPlayerInput + 12], ax
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 4
    mov word ptr [eax + _Ra + 8], dx
    mov eax, dword ptr [_nLocalPlayer]
    xor ebp, ebp
    mov al, byte ptr [eax*2 + _nVertPan]
    mov dword ptr [_lLocalCodes], ebp
    mov byte ptr [ecx + _sPlayerInput + 14], al
ruins_at_1f3a:
    cmp word ptr [_bRecord], 0
    je ruins_at_1f53
    cmp word ptr [_bInDemo], 0
    jne ruins_at_1f53
    call WritePlaybackInputs_
ruins_at_1f53:
    cmp dword ptr [_nNetPlayerCount], 0
    je ruins_at_1f84
    cmp dword ptr [_moveframes], 0
    je ruins_at_1f78
    call UpdateInputs_
    movsx eax, word ptr [_nNetMoveFrames]
    mov dword ptr [_moveframes], eax
    jmp ruins_at_1fb6
ruins_at_1f78:
    movsx eax, word ptr [_nFreeze]
    cmp eax, 3
    jmp ruins_at_1fb6
ruins_at_1f84:
    cmp word ptr [_bPause], 0
    je ruins_at_1fb6
ruins_at_1f8e:
    call ClearAllKeys_
    {noimm8s} mov eax, 0xffffffff
    call WaitAnyKey_
    cwde
    cmp eax, 0x59
    je ruins_at_1fac
    xor ebx, ebx
    mov word ptr [_bPause], bx
ruins_at_1fac:
    cmp word ptr [_bPause], 0
    jne ruins_at_1f8e
ruins_at_1fb6:
    mov eax, dword ptr [_moveframes]
    shl eax, 2
    add esi, eax
ruins_at_1fc0:
    cmp dword ptr [_moveframes], 0
    {disp32} je ruins_at_2111
    cmp word ptr [_levelnew], 0
    {disp32} jge ruins_at_2111
    call FixPalette_
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    {disp32} jne ruins_at_2084
    mov ebp, dword ptr [_lCountDown]
    test ebp, ebp
    jg ruins_at_202a
    xor eax, eax
    jmp ruins_at_2009
ruins_at_1ffe:
    inc eax
    xor ebx, ebx
    mov word ptr [eax*2 + _nPlayerWeapons + 14], bx
ruins_at_2009:
    movsx edx, word ptr [_nTotalPlayers]
    cmp eax, edx
    jl ruins_at_1ffe
    {noimm8s} mov ebx, 0x64
    call DoFailedFinalScene_
    mov word ptr [_levelnew], bx
    {disp32} jmp ruins_at_2111
ruins_at_202a:
    lea eax, [ebp - 1]
    mov dword ptr [_lCountDown], eax
    call DrawClock_
    mov dx, word ptr [_nRedTicks]
    test dx, dx
    je ruins_at_2059
    mov ebx, edx
    dec ebx
    mov word ptr [_nRedTicks], bx
    test bx, bx
    jg ruins_at_2059
    xor eax, eax
    call DoRedAlert_
ruins_at_2059:
    mov ax, word ptr [_nAlarmTicks]
    mov dx, word ptr [_nButtonColor]
    dec eax
    dec edx
    mov word ptr [_nAlarmTicks], ax
    mov word ptr [_nButtonColor], dx
    test ax, ax
    jg ruins_at_2084
    {noimm8s} mov eax, 1
    call DoRedAlert_
ruins_at_2084:
    call MoveThings_
    mov eax, dword ptr [_nLocalPlayer]
    cmp dword ptr [eax*4 + _totalvel], 0
    jne ruins_at_20a2
    xor eax, eax
    mov word ptr [_bobangle], ax
    jmp ruins_at_20b1
ruins_at_20a2:
    add word ptr [_bobangle], 0x38
    and byte ptr [_bobangle + 1], 7
ruins_at_20b1:
    mov ebx, dword ptr [_totalmoves]
    mov ecx, dword ptr [_moveframes]
    mov ebp, dword ptr [_nNetTime]
    inc ebx
    dec ecx
    mov dword ptr [_totalmoves], ebx
    mov dword ptr [_moveframes], ecx
    test ebp, ebp
    jle ruins_at_20f4
    lea edx, [ebp - 1]
    mov dword ptr [_nNetTime], edx
    test edx, edx
    {disp32} jne ruins_at_1fc0
    {noimm8s} mov word ptr [_nFreeze], 3
    {disp32} jmp ruins_at_1fc0
ruins_at_20f4:
    {disp32} jne ruins_at_1fc0
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0xb
    test al, 1
    {disp32} je ruins_at_1fc0
    {noimm8s} mov eax, 0xb
    jmp ruins_at_2156
ruins_at_2111:
    cmp word ptr [_bInDemo], 0
    je ruins_at_2129
ruins_at_211b:
    cmp esi, dword ptr [_totalclock]
    jg ruins_at_211b
    mov esi, dword ptr [_totalclock]
ruins_at_2129:
    xor eax, eax
    mov dx, word ptr [_bInDemo]
    mov word ptr [_bInMove], ax
    test dx, dx
    {disp32} jne ruins_at_236f
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x1f
    test al, 1
    {disp32} je ruins_at_21fc
    {noimm8s} mov eax, 0x1f
ruins_at_2156:
    call CONTROL_ClearButton_
    {noimm8s} mov eax, 1
    call Menu_
    mov dword ptr [esp + 8], eax
    {noimm8s} cmp ax, 3
    {disp32} ja ruins_at_21f2
    {noimm8s} and eax, 0xffff
    jmp dword ptr cs:[eax*4 + ruins_dispatch_121c]
ruins_at_2180:
    movsx eax, word ptr [_SavePosition]
    {noimm8s} mov esi, 0xffffffff
    call GameLoad_
    mov word ptr [_levelnew], ax
    mov word ptr [_levelnum], ax
    dec eax
    mov word ptr [_lastlevel], si
    mov word ptr [_nBestLevel], ax
    {disp32} jmp ruins_at_1a7f
ruins_at_21b0:
    cmp word ptr [_levelnum], 0
    je ruins_at_21dd
    push 0x1b
    push 0x4e
    push 0xd
    push 0x59
    {noimm8s} push OFFSET FLAT:__nullarea + 480
    {noimm8s} push OFFSET FLAT:__nullarea + 484
    push 4
    push 2
    call Query_
    add esp, 0x20
    test ax, ax
    jne ruins_at_21f2
ruins_at_21dd:
    xor ebx, ebx
    mov word ptr [_levelnew], bx
    mov word ptr [_levelnum], bx
    {disp32} jmp ruins_at_18a6
ruins_at_21f2:
    call RefreshStatus_
    {disp32} jmp ruins_at_22f8
ruins_at_21fc:
    cmp byte ptr [_KB_KeyDown + 105], 0
    je ruins_at_221e
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 503
    xor edx, edx
    call screencapture_
    xor dh, dh
    mov byte ptr [_KB_KeyDown + 105], dh
    {disp32} jmp ruins_at_22f8
ruins_at_221e:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x1b
    test al, 1
    je ruins_at_225a
    {noimm8s} mov eax, 0x1b
    call CONTROL_ClearButton_
    cmp word ptr [_nFreeze], 0
    {disp32} jne ruins_at_22f8
    cmp word ptr [_bMapMode], 0
    sete al
    xor ah, ah
    mov word ptr [_bMapMode], ax
    {disp32} jmp ruins_at_22f8
ruins_at_225a:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x1d
    test al, 1
    je ruins_at_22a9
    mov eax, dword ptr [_ldMapZoom]
    mov edx, dword ptr [_lMapZoom]
    sub edx, eax
    mov dword ptr [_lMapZoom], edx
    cmp edx, 0x20
    jle ruins_at_229d
    cmp eax, 0x10
    jle ruins_at_2291
    lea edx, [eax - 2]
    mov dword ptr [_ldMapZoom], edx
    {disp32} jmp ruins_at_22f8
ruins_at_2291:
    {noimm8s} mov dword ptr [_ldMapZoom], 0x10
    jmp ruins_at_22f8
ruins_at_229d:
    {noimm8s} mov dword ptr [_lMapZoom], 0x20
    jmp ruins_at_22f8
ruins_at_22a9:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0x1c
    test al, 1
    je ruins_at_22f8
    mov eax, dword ptr [_ldMapZoom]
    mov ebp, dword ptr [_lMapZoom]
    add ebp, eax
    mov dword ptr [_lMapZoom], ebp
    {noimm8s} cmp ebp, 0x500
    jge ruins_at_22ee
    {noimm8s} cmp eax, 0x80
    jge ruins_at_22e2
    lea ebp, [eax + 2]
    mov dword ptr [_ldMapZoom], ebp
    jmp ruins_at_22f8
ruins_at_22e2:
    {noimm8s} mov dword ptr [_ldMapZoom], 0x80
    jmp ruins_at_22f8
ruins_at_22ee:
    {noimm8s} mov dword ptr [_lMapZoom], 0x500
ruins_at_22f8:
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    jle ruins_at_236a
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 3
    test al, 1
    je ruins_at_232e
    movsx eax, word ptr [_nLocalPlayer]
    call SetPrevItem_
    {noimm8s} mov eax, 0x23
ruins_at_2327:
    call CONTROL_ClearButton_
    jmp ruins_at_236f
ruins_at_232e:
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 4
    test al, 1
    je ruins_at_234d
    movsx eax, word ptr [_nLocalPlayer]
    call SetNextItem_
    {noimm8s} mov eax, 0x24
    jmp ruins_at_2327
ruins_at_234d:
    mov eax, dword ptr [_CONTROL_ButtonState2]
    shr eax, 2
    test al, 1
    je ruins_at_236f
    mov eax, dword ptr [_nLocalPlayer]
    call UseCurItem_
    {noimm8s} mov eax, 0x22
    jmp ruins_at_2327
ruins_at_236a:
    call SetAirFrame_
ruins_at_236f:
    movsx eax, word ptr [_record_mode]
    cmp eax, 3
    jne ruins_at_2391
    mov eax, dword ptr [_movefifopos]
    cmp eax, dword ptr [_movefifoend]
    jne ruins_at_2391
    xor ebx, ebx
    mov word ptr [_levelnew], bx
ruins_at_2391:
    inc word ptr [_fps]
    {disp32} jmp ruins_at_1ce2
ruins_at_239d:
    cmp word ptr [_bRecord], 0
    je ruins_at_23b1
    mov eax, dword ptr [_vcrfp]
    call fclose_
ruins_at_23b1:
    call FadeSong_
    call CDplaying_
    test eax, eax
    je ruins_at_23c4
    call fadecdaudio_
ruins_at_23c4:
    call StopAllSounds_
    call StopLocalSound_
    call mysaveconfig_
    cmp word ptr [_bSerialPlay], 0
    je ruins_at_23f6
    cmp dword ptr [_nNetPlayerCount], 0
    je ruins_at_2404
    {noimm8s} mov word ptr [_bSendBye], 1
    call UpdateSerialInputs_
    jmp ruins_at_2404
ruins_at_23f6:
    cmp dword ptr [_nNetPlayerCount], 0
    je ruins_at_2404
    call SendGoodbye_
ruins_at_2404:
    {noimm8s} push OFFSET FLAT:__nullarea + 516
    call bail2dos_
    add esp, 4
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
mychangespritesect_:
    push ebx
    mov ebx, eax
    call DoKenTest_
    movsx edx, dx
    movsx eax, bx
    call changespritesect_
    call DoKenTest_
    pop ebx
    ret
mydeletesprite_:
    push edx
    mov edx, eax
    test ax, ax
    jl ruins_at_2444
    cwde
    {noimm8s} cmp eax, 0x1000
    jle ruins_at_2455
ruins_at_2444:
    movsx eax, dx
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 518
    call bail2dos_
    add esp, 8
ruins_at_2455:
    movsx eax, dx
    call deletesprite_
    cmp dx, word ptr [_besttarget]
    jne ruins_at_246f
    {noimm8s} mov word ptr [_besttarget], 0xffff
ruins_at_246f:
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
    jl ruins_at_25b9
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
ruins_at_25b9:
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
    push 0
    {noimm8s} mov ebx, 0xd28
    xor ecx, ecx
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
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 564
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
    call playCDtrack_
    call nextpage_
    call FadeIn_
    call WaitVBL_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 573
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
    mov dword ptr [ebp - 8], edx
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
    jne ruins_at_276e
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 122]
    call PlayLocalSound_
    jmp ruins_at_2773
ruins_at_276e:
    call PlayGameOverSound_
ruins_at_2773:
    mov eax, dword ptr [_totalclock]
    {noimm8s} mov esi, 0x82
    mov dword ptr [ebp - 0x18], eax
    mov dword ptr [ebp - 0x10], eax
    xor ebx, ebx
    movsx eax, word ptr [ebp - 0x38]
    mov edx, dword ptr [ebp - 0x18]
    mov dword ptr [ebp - 0xc], ebx
    add edx, eax
    mov dword ptr [ebp - 4], ebx
    mov dword ptr [ebp - 0x18], edx
ruins_at_2797:
    call LocalSoundPlaying_
    test ax, ax
    {disp32} je ruins_at_28e8
    call DoPlasma_
    push 0
    movsx ebx, word ptr [ebp - 8]
    {noimm8s} mov edx, 0x64
    push 3
    {noimm8s} mov eax, 0xa0
    xor ecx, ecx
    call overwritesprite_
    mov ax, word ptr [_nScreenHeight]
    sub eax, 0x18
    cwde
    mov dword ptr [ebp - 0x14], eax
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
    mov edx, dword ptr [ebp - 0x14]
    cwde
    mov ebx, edi
    call myprintext_
    mov ax, word ptr [_nScreenHeight]
    sub eax, 0x10
    cwde
    mov dword ptr [ebp - 0x14], eax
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
    mov edx, dword ptr [ebp - 0x14]
    sub eax, ebx
    mov ebx, dword ptr [ebp - 0x1c]
    cwde
    call myprintext_
    mov eax, dword ptr [_totalclock]
    cmp eax, dword ptr [ebp - 0x18]
    jle ruins_at_2873
    mov eax, dword ptr [ebp - 0xc]
    inc eax
    mov dword ptr [ebp - 0xc], eax
    cwde
    mov edx, dword ptr [ebp - 0x10]
    movsx eax, word ptr [ebp + eax*2 - 0x38]
    add edx, eax
    mov dword ptr [ebp - 0x18], edx
    cmp word ptr [ebp - 4], 0
    sete al
    xor ah, ah
    mov dword ptr [ebp - 4], eax
ruins_at_2873:
    mov ebx, dword ptr [ebp - 4]
    {noimm8s} mov eax, 0xd6d
    test bx, bx
    je ruins_at_2897
    movsx edx, si
    {noimm8s} cmp edx, 0x87
    jge ruins_at_2890
    add esi, 5
    jmp ruins_at_28ac
ruins_at_2890:
    {noimm8s} mov eax, 0xdff
    jmp ruins_at_28ac
ruins_at_2897:
    movsx edx, si
    {noimm8s} cmp edx, 0x82
    jle ruins_at_28a7
    sub esi, 2
    jmp ruins_at_28ac
ruins_at_28a7:
    {noimm8s} mov esi, 0x82
ruins_at_28ac:
    push 0
    movsx ebx, ax
    xor ecx, ecx
    push 3
    {noimm8s} cmp ebx, 0xdff
    jne ruins_at_28c4
    {noimm8s} mov edx, 0x83
    jmp ruins_at_28d4
ruins_at_28c4:
    movsx edx, si
    {noimm8s} cmp edx, 0x87
    jle ruins_at_28d4
    {noimm8s} mov edx, 0x87
ruins_at_28d4:
    {noimm8s} mov eax, 0xa1
    call overwritesprite_
    call nextpage_
    {disp32} jmp ruins_at_2797
ruins_at_28e8:
    {noimm8s} mov edx, OFFSET FLAT:KeyFn1_
    {noimm8s} mov eax, 1
    call WaitNoKey_
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call setview_
    mov esp, ebp
    {disp32} jmp ruins_at_0cfb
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
ruins_at_2957:
    movsx ebx, si
    cmp ebx, 2
    jge ruins_at_299a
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
    jmp ruins_at_2957
ruins_at_299a:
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
    je ruins_at_2a2c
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
ruins_at_2a2c:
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
    jmp ruins_at_2ad6
ruins_at_2aae:
    movsx ebx, word ptr [esp + 4]
    add dword ptr [esp], ebx
    xor ebx, ebx
    jmp ruins_at_2acb
ruins_at_2aba:
    xor ecx, ecx
    mov cl, byte ptr [eax]
    {noimm8s} cmp ecx, 0xff
    je ruins_at_2ac8
    mov byte ptr [edx], cl
ruins_at_2ac8:
    inc edx
    inc eax
    inc ebx
ruins_at_2acb:
    movsx ecx, si
    cmp ebx, ecx
    jl ruins_at_2aba
    mov edx, dword ptr [esp]
    inc edi
ruins_at_2ad6:
    movsx ebx, word ptr [ebp + _tilesizx]
    cmp edi, ebx
    jl ruins_at_2aae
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
    mov ebp, edx
    mov edi, ebx
    cmp eax, 0x20
    jne ruins_at_2aff
    {noimm8s} mov eax, 4
    pop ebp
    pop edi
    pop esi
    ret
ruins_at_2aff:
    call _toupper_
    sub eax, 0x20
    xor edx, edx
    movsx ebx, ax
    {noimm8s} mov eax, 0x45
    call GetSeqPicnum_
    movsx esi, ax
    mov ebx, edi
    add esi, 0x66
    mov edx, ebp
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
    jl ruins_at_2ba8
    {noimm8s} cmp eax, 0xc8
    jge ruins_at_2ba8
    {noimm8s} mov edx, 2
    mov esi, ebx
    mov word ptr [esp + 0xc], dx
ruins_at_2b57:
    movsx ax, byte ptr [esi]
    test ax, ax
    je ruins_at_2ba8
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
    jmp ruins_at_2b57
ruins_at_2ba8:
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
    jne ruins_at_2bc3
    mov bx, word ptr [_overscanindex]
ruins_at_2bc3:
    xor edx, edx
    jmp ruins_at_2bd5
ruins_at_2bc7:
    movsx eax, bx
    call clearview_
    call nextpage_
    inc edx
ruins_at_2bd5:
    cmp edx, dword ptr [_numpages]
    jl ruins_at_2bc7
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
    jmp ruins_at_2c2c
ruins_at_2c07:
    mov eax, dword ptr [ebx]
    mov dword ptr [esp + edx], eax
    call _strupr_
    mov eax, dword ptr [esp + edx]
    call MyGetStringWidth_
    movsx ecx, ax
    movsx eax, di
    add ebx, 4
    cmp ecx, eax
    jle ruins_at_2c28
    mov edi, ecx
ruins_at_2c28:
    add edx, 4
    inc esi
ruins_at_2c2c:
    movsx eax, word ptr [esp + 0x94]
    cmp esi, eax
    jl ruins_at_2c07
    xor esi, esi
    jmp ruins_at_2c46
ruins_at_2c3c:
    inc esi
    mov al, byte ptr [ebx]
    add ebx, 4
    mov byte ptr [esp + esi + 0x4f], al
ruins_at_2c46:
    movsx eax, word ptr [esp + 0x98]
    cmp esi, eax
    jl ruins_at_2c3c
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
    je ruins_at_2cb8
    mov edx, dword ptr [esp + 0x64]
    mov ebx, dword ptr [esp + 0x70]
    add eax, eax
    add ebp, ebp
    add edx, edx
    add ebx, ebx
    mov dword ptr [esp + 0x64], edx
    mov dword ptr [esp + 0x70], ebx
ruins_at_2cb8:
    mov edi, dword ptr [esp + 0x64]
    shl ebp, 0xc
    shl eax, 0xc
    xor esi, esi
    mov dword ptr [esp + 0x6c], eax
    shl edi, 0xc
    jmp ruins_at_2cf4
ruins_at_2ccd:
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
ruins_at_2cf4:
    movsx eax, word ptr [esp + 0x70]
    cmp esi, eax
    jl ruins_at_2ccd
    mov eax, dword ptr [esp + 0x68]
    xor esi, esi
    add eax, 5
    xor edi, edi
    mov dword ptr [esp + 0x64], eax
    jmp ruins_at_2d4a
ruins_at_2d0e:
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
ruins_at_2d4a:
    movsx eax, word ptr [esp + 0x94]
    cmp esi, eax
    jl ruins_at_2d0e
    mov ecx, dword ptr [esp + 0x74]
    call nextpage_
    test cx, cx
    je ruins_at_2d69
    call Clip_
ruins_at_2d69:
    mov esi, dword ptr [esp + 0x98]
    xor edx, edx
    test si, si
    je ruins_at_2db5
    call KB_FlushKeyboardQueue_
    xor ebx, ebx
ruins_at_2d7e:
    call KB_Getch_
    movsx eax, al
    call _toupper_
    mov esi, ebx
    mov edx, eax
    jmp ruins_at_2da7
ruins_at_2d91:
    movsx ax, byte ptr [esp + esi + 0x50]
    cmp dx, ax
    je ruins_at_2da2
    cmp bl, byte ptr [esp + esi + 0x50]
    jne ruins_at_2da6
ruins_at_2da2:
    mov edx, esi
    jmp ruins_at_2db5
ruins_at_2da6:
    inc esi
ruins_at_2da7:
    movsx eax, word ptr [esp + 0x98]
    cmp esi, eax
    jl ruins_at_2d91
    jmp ruins_at_2d7e
ruins_at_2db5:
    call RefreshStatus_
    call ClearAllKeys_
    mov ax, word ptr [_numpages]
    mov word ptr [_bgpages], ax
    mov eax, edx
    add esp, 0x78
    {disp32} jmp ruins_at_0cfb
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
ruins_at_2e19:
    cmp word ptr [eax + _sprite + 35], 0
    je ruins_at_2e2a
    or byte ptr [eax + _sprite + 13], 0x80
ruins_at_2e2a:
    add eax, 0x2b
    {noimm8s} cmp eax, 0x2b000
    jne ruins_at_2e19
    xor ebx, ebx
    mov dword ptr [esp + 0x14], ebx
    mov al, byte ptr [esp + 0x14]
    mov ecx, dword ptr [_waloff + 2368]
    sub al, 0x30
    xor ebp, ebp
    mov byte ptr [esp + 0x1c], al
ruins_at_2e4c:
    mov al, byte ptr [esp + 0x1c]
    xor ebx, ebx
    mov byte ptr [esp + 0x20], al
    mov al, bl
    sub al, 0x35
    mov edi, ebp
    mov byte ptr [esp + 0x18], al
ruins_at_2e60:
    xor eax, eax
    mov al, byte ptr [ecx]
    {noimm8s} cmp eax, 0xff
    {disp32} je ruins_at_2f1d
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
    jle ruins_at_2ee9
    neg dl
    mov byte ptr [eax + _destvelx], dl
ruins_at_2ee9:
    {noimm8s} mov eax, 2
    call RandomSize_
    mov dl, al
    mov eax, dword ptr [_nPixels]
    inc dl
    mov si, word ptr [eax*2 + _cury]
    mov byte ptr [eax + _destvely], dl
    test si, si
    jle ruins_at_2f17
    neg dl
    mov byte ptr [eax + _destvely], dl
ruins_at_2f17:
    inc dword ptr [_nPixels]
ruins_at_2f1d:
    mov al, byte ptr [esp + 0x18]
    inc ecx
    inc al
    inc ebx
    mov byte ptr [esp + 0x18], al
    cmp ebx, 0x6a
    {disp32} jl ruins_at_2e60
    mov ah, byte ptr [esp + 0x1c]
    mov edi, dword ptr [esp + 0x14]
    add ebp, 0x6a
    inc ah
    inc edi
    mov byte ptr [esp + 0x1c], ah
    mov dword ptr [esp + 0x14], edi
    cmp edi, 0x61
    {disp32} jl ruins_at_2e4c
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
    jne ruins_at_2fec
    {noimm8s} mov eax, 3
    jmp ruins_at_2ff1
ruins_at_2fec:
    {noimm8s} mov eax, 7
ruins_at_2ff1:
    call playCDtrack_
    mov word ptr [_nCDTrackLength], ax
    cmp word ptr [_nCDTrackLength], 0
    sete al
    xor ah, ah
    mov word ptr [_bSubTitles], ax
    call StartSwirlies_
    movsx eax, word ptr [_levelnum]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 583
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
    {disp32} jmp ruins_at_0cfb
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
    jmp ruins_at_30e4
ruins_at_30cd:
    movsx ecx, byte ptr [eax + _wall + 18]
    cmp ecx, 0x28
    jge ruins_at_30df
    inc byte ptr [eax + _wall + 18]
ruins_at_30df:
    inc edx
    add eax, 0x20
    inc ebx
ruins_at_30e4:
    cmp edx, esi
    jl ruins_at_30cd
    movsx edx, di
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    movsx edx, byte ptr [eax + _sector + 21]
    cmp edx, 0x28
    jge ruins_at_3109
    inc byte ptr [eax + _sector + 21]
ruins_at_3109:
    movsx edx, di
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    movsx edx, byte ptr [eax + _sector + 20]
    cmp edx, 0x28
    {disp32} jge ruins_at_0cfc
    inc byte ptr [eax + _sector + 20]
    {disp32} jmp ruins_at_0cfc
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
ruins_at_314f:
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
    jl ruins_at_314f
    {disp32} jmp ruins_at_0cfb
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
    jge ruins_at_31d1
    {noimm8s} mov ebx, 0xa0a8
    {noimm8s} mov edx, 0xff
    {noimm8s} mov eax, OFFSET FLAT:_worktile
    call memset_
    {disp32} jmp ruins_at_3408
ruins_at_31d1:
    cmp eax, 5
    {disp32} jne ruins_at_3408
    mov eax, dword ptr [_lNextStateChange]
    cmp eax, dword ptr [_totalclock]
    {disp32} jg ruins_at_3286
    cmp word ptr [_nPupData], 0
    jne ruins_at_3224
    cmp word ptr [_bSubTitles], 0
    {disp32} jne ruins_at_3286
    call CDplaying_
    test eax, eax
    {disp32} jne ruins_at_3286
    mov ax, word ptr [_levelnum]
    inc eax
    mov word ptr [_levelnew], ax
    call fadecdaudio_
    jmp ruins_at_3286
ruins_at_3224:
    mov bx, word ptr [_nPupData]
    mov eax, dword ptr [_pPupData]
    sub ebx, 2
    mov dx, word ptr [eax]
    add eax, 2
    mov word ptr [_nPupData], bx
    mov dword ptr [_pPupData], eax
    test bx, bx
    jg ruins_at_325c
    xor edi, edi
    mov word ptr [_nTalkTime], di
    mov word ptr [_nPupData], di
    jmp ruins_at_3286
ruins_at_325c:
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
ruins_at_3286:
    mov bx, word ptr [_headfd + 6]
    dec ebx
    mov word ptr [_headfd + 6], bx
    test bx, bx
    jg ruins_at_32bc
    call RandomBit_
    add eax, eax
    mov word ptr [_headfd + 8], ax
    {noimm8s} mov eax, 5
    call RandomSize_
    {noimm8s} add eax, 4
    mov word ptr [_headfd + 6], ax
ruins_at_32bc:
    mov si, word ptr [_headfd + 10]
    dec esi
    {noimm8s} mov ebx, 0x250
    movsx eax, si
    mov word ptr [_headfd + 10], si
    cmp eax, 3
    jge ruins_at_32f7
    {noimm8s} mov ebx, 0x251
    test si, si
    jg ruins_at_32f7
    {noimm8s} mov eax, 6
    call RandomSize_
    {noimm8s} add eax, 4
    mov word ptr [_headfd + 10], ax
ruins_at_32f7:
    add bx, word ptr [_headfd + 8]
    movsx ebx, bx
    mov eax, ebx
    {noimm8s} mov edx, OFFSET FLAT:_worktile + 10441
    call loadtile_
    mov ebp, dword ptr [ebx*4 + _waloff]
    xor ebx, ebx
ruins_at_3316:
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
    jl ruins_at_3316
    cmp word ptr [_nTalkTime], 0
    je ruins_at_335d
    movsx eax, word ptr [_nMouthTile]
    cmp eax, 2
    jge ruins_at_3372
    inc word ptr [_nMouthTile]
    jmp ruins_at_3372
ruins_at_335d:
    mov di, word ptr [_nMouthTile]
    test di, di
    je ruins_at_3372
    mov eax, edi
    dec eax
    mov word ptr [_nMouthTile], ax
ruins_at_3372:
    mov bx, word ptr [_nMouthTile]
    test bx, bx
    {disp32} je ruins_at_33fe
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
    jmp ruins_at_33fa
ruins_at_33d7:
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
ruins_at_33fa:
    test ebx, ebx
    jg ruins_at_33d7
ruins_at_33fe:
    {noimm8s} mov ebx, 1
    {disp32} jmp ruins_at_389b
ruins_at_3408:
    mov ax, word ptr [_totalclock]
    sub ax, word ptr [_nHeadTimeStart]
    imul eax, eax, 0xf
    mov ecx, dword ptr [_nPixels]
    mov word ptr [_nPixelsToShow], ax
    cwde
    cmp eax, ecx
    jle ruins_at_3435
    mov ax, word ptr [_nPixels]
    mov word ptr [_nPixelsToShow], ax
ruins_at_3435:
    movsx eax, word ptr [_nHeadStage]
    cmp eax, 3
    {disp32} jge ruins_at_386f
    call UpdateSwirlies_
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    movsx edx, byte ptr [eax + _sprite + 14]
    cmp edx, -0x7f
    jle ruins_at_3466
    dec byte ptr [eax + _sprite + 14]
ruins_at_3466:
    mov di, word ptr [_headfd + 4]
    dec edi
    mov word ptr [_headfd + 4], di
    test di, di
    jge ruins_at_349c
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    {noimm8s} mov edx, 5
    call DimSector_
    mov word ptr [_headfd + 4], dx
ruins_at_349c:
    mov bx, word ptr [_nHeadStage]
    test bx, bx
    {disp32} jne ruins_at_3641
    mov eax, dword ptr [_totalclock]
    sub eax, dword ptr [_nHeadTimeStart]
    {noimm8s} cmp eax, 0x1e0
    jle ruins_at_34d6
    {noimm8s} mov word ptr [_nHeadStage], 1
    mov eax, dword ptr [_totalclock]
    {noimm8s} add eax, 0x1e0
    mov dword ptr [_nHeadTimeStart], eax
ruins_at_34d6:
    xor edx, edx
    xor ecx, ecx
    {noimm8s} mov ebp, 2
    {disp32} jmp ruins_at_35f4
ruins_at_34e4:
    mov al, byte ptr [edx + _vely]
    inc al
    mov byte ptr [edx + _vely], al
    cmp al, bh
    jl ruins_at_3509
    mov eax, ebp
    call RandomSize_
    inc al
    mov bl, al
    neg bl
    mov byte ptr [edx + _destvely], bl
ruins_at_3509:
    mov bl, byte ptr [edx + _destvelx]
    test bl, bl
    jge ruins_at_3536
    mov bh, byte ptr [edx + _velx]
    dec bh
    mov byte ptr [edx + _velx], bh
    cmp bh, bl
    jg ruins_at_355b
    mov eax, ebp
    call RandomSize_
    inc al
    mov byte ptr [edx + _destvelx], al
    jmp ruins_at_355b
ruins_at_3536:
    mov bh, byte ptr [edx + _velx]
    inc bh
    mov byte ptr [edx + _velx], bh
    cmp bh, bl
    jl ruins_at_355b
    mov eax, ebp
    call RandomSize_
    inc al
    mov bl, al
    neg bl
    mov byte ptr [edx + _destvelx], bl
ruins_at_355b:
    movsx eax, word ptr [ecx + _cury]
    movsx esi, byte ptr [edx + _vely]
    sar eax, 8
    add esi, eax
    cmp esi, 0x6a
    jl ruins_at_357f
    xor bh, bh
    xor esi, esi
    mov byte ptr [edx + _vely], bh
    jmp ruins_at_358e
ruins_at_357f:
    cmp esi, -0x69
    jge ruins_at_358e
    xor bl, bl
    xor esi, esi
    mov byte ptr [edx + _vely], bl
ruins_at_358e:
    movsx eax, word ptr [ecx + _curx]
    movsx ebx, byte ptr [edx + _velx]
    sar eax, 8
    add ebx, eax
    cmp ebx, 0x61
    jl ruins_at_35b2
    xor ah, ah
    xor ebx, ebx
    mov byte ptr [edx + _velx], ah
    jmp ruins_at_35c1
ruins_at_35b2:
    cmp ebx, -0x60
    jge ruins_at_35c1
    xor al, al
    xor ebx, ebx
    mov byte ptr [edx + _velx], al
ruins_at_35c1:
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
ruins_at_35f4:
    movsx eax, word ptr [_nPixelsToShow]
    cmp edx, eax
    {disp32} jge ruins_at_33fe
    mov bh, byte ptr [edx + _destvely]
    test bh, bh
    {disp32} jge ruins_at_34e4
    mov bh, byte ptr [edx + _vely]
    dec bh
    mov ah, byte ptr [edx + _destvely]
    mov byte ptr [edx + _vely], bh
    cmp bh, ah
    {disp32} jg ruins_at_3509
    mov eax, ebp
    call RandomSize_
    inc al
    mov byte ptr [edx + _destvely], al
    {disp32} jmp ruins_at_3509
ruins_at_3641:
    movsx eax, bx
    cmp eax, 1
    {disp32} jne ruins_at_33fe
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    xor edx, edx
    mov cx, word ptr [_nSpiritRepeatX]
    mov dl, byte ptr [eax + _sprite + 17]
    cmp dx, cx
    jle ruins_at_368f
    mov dh, dl
    sub dh, 2
    mov byte ptr [eax + _sprite + 17], dh
    xor edx, edx
    mov dl, byte ptr [eax + _sprite + 17]
    cmp dx, cx
    jge ruins_at_368f
    mov dl, byte ptr [_nSpiritRepeatX]
    mov byte ptr [eax + _sprite + 17], dl
ruins_at_368f:
    movsx eax, word ptr [_nSpiritSprite]
    imul eax, eax, 0x2b
    xor edx, edx
    mov di, word ptr [_nSpiritRepeatY]
    mov dl, byte ptr [eax + _sprite + 18]
    cmp dx, di
    jle ruins_at_36cd
    mov bl, dl
    sub bl, 2
    xor edx, edx
    mov dl, bl
    mov byte ptr [eax + _sprite + 18], bl
    cmp dx, di
    jge ruins_at_36cd
    mov dl, byte ptr [_nSpiritRepeatY]
    mov byte ptr [eax + _sprite + 18], dl
ruins_at_36cd:
    xor esi, esi
    xor ebx, ebx
    xor edx, edx
    {disp32} jmp ruins_at_37af
ruins_at_36d8:
    movsx eax, byte ptr [ebx + _origx]
    movsx ecx, word ptr [edx + _curx]
    shl eax, 8
    sub eax, ecx
    mov ecx, eax
    je ruins_at_3710
    test eax, eax
    jns ruins_at_36f5
    neg eax
ruins_at_36f5:
    cmp eax, 8
    jge ruins_at_3710
    movsx ax, byte ptr [ebx + _origx]
    shl eax, 8
    xor ecx, ecx
    mov word ptr [edx + _curx], ax
    jmp ruins_at_3713
ruins_at_3710:
    sar ecx, 3
ruins_at_3713:
    movsx ebp, byte ptr [ebx + _origy]
    movsx eax, word ptr [edx + _cury]
    shl ebp, 8
    sub ebp, eax
    mov dword ptr [esp], ebp
    je ruins_at_3751
    mov eax, ebp
    test eax, eax
    jns ruins_at_3733
    neg eax
ruins_at_3733:
    cmp eax, 8
    jge ruins_at_3751
    movsx ax, byte ptr [ebx + _origy]
    shl eax, 8
    mov word ptr [edx + _cury], ax
    xor eax, eax
    mov dword ptr [esp], eax
    jmp ruins_at_3755
ruins_at_3751:
    sar dword ptr [esp], 3
ruins_at_3755:
    mov eax, dword ptr [esp]
    or eax, ecx
    je ruins_at_3780
    mov di, word ptr [edx + _curx]
    mov eax, dword ptr [esp]
    add edi, ecx
    mov cx, word ptr [edx + _cury]
    inc esi
    add ecx, eax
    mov word ptr [edx + _curx], di
    mov word ptr [edx + _cury], cx
ruins_at_3780:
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
ruins_at_37af:
    cmp ebx, dword ptr [_nPixels]
    {disp32} jl ruins_at_36d8
    mov eax, dword ptr [_totalclock]
    sub eax, dword ptr [_lHeadStartClock]
    {noimm8s} cmp eax, 0x258
    jle ruins_at_37d7
    {noimm8s} mov eax, 0x24e
    call CopyHeadToWorkTile_
ruins_at_37d7:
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
    {disp32} jge ruins_at_33fe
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
    {disp32} jmp ruins_at_33fe
ruins_at_386f:
    call FixPalette_
    cmp word ptr [_nPalDiff], 0
    jne ruins_at_3899
    mov si, word ptr [_nHeadStage]
    {noimm8s} mov ecx, 2
    inc esi
    mov word ptr [_nFreeze], cx
    mov word ptr [_nHeadStage], si
ruins_at_3899:
    xor ebx, ebx
ruins_at_389b:
    mov eax, ebx
    add esp, 4
    {disp32} jmp ruins_at_0cfb
MessageBox_:
    push 0
    {noimm8s} push OFFSET FLAT:__nullarea + 593
    push eax
    push 1
    push 2
    call Query_
    add esp, 0x14
    {disp32} jmp RefreshBackground_
ps_module_end:
