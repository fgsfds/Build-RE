# Reconstructed view.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitView_:
    mov ax, word ptr [_xdim]
    mov word ptr [_screensize], ax
    ret
analyzesprites_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x30
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    mov ax, word ptr [eax + _PlayerList + 6]
    {noimm8s} mov ebx, 0x14
    mov dword ptr [esp + 0x2c], eax
    cwde
    mov dword ptr [esp + 0x10], ebx
    imul ebx, eax, 0x2b
    {noimm8s} mov dword ptr [esp + 0x1c], 0x7530
    {noimm8s} mov edx, 0xffffffff
    {noimm8s} add ebx, OFFSET FLAT:_sprite
    mov word ptr [_besttarget], dx
    mov edx, dword ptr [ebx]
    mov di, word ptr [_spritesortcnt]
    mov dword ptr [esp], edx
    mov edx, dword ptr [ebx + 4]
    call GetSpriteHeight_
    mov dword ptr [esp + 0x14], edx
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov edx, dword ptr [ebx + 8]
    sub edx, eax
    mov ax, word ptr [ebx + 0x21]
    mov cx, word ptr [ebx + 0x17]
    mov dword ptr [esp + 0x20], eax
    {noimm8s} mov eax, 0x800
    sub eax, ecx
    and ah, 7
    mov dword ptr [esp + 0x24], eax
    movsx eax, di
    dec eax
    imul eax, eax, 0x2b
    {noimm8s} mov ebp, OFFSET FLAT:_tsprite
    add ebp, eax
    mov eax, dword ptr [esp + 0x24]
    mov dword ptr [esp + 0xc], edx
    mov dword ptr [esp + 0x28], eax
view_at_00aa:
    dec edi
    test di, di
    {disp32} jl view_at_01fe
    mov si, word ptr [ebp + 0x1f]
    movsx eax, si
    imul eax, eax, 0x2b
    {noimm8s} mov ebx, OFFSET FLAT:_sprite
    add ebx, eax
    cmp word ptr [ebx + 0x23], 0
    {disp32} jle view_at_01f6
    mov ax, word ptr [ebx + 0x25]
    movsx edx, di
    dec eax
    {noimm8s} or edx, 0x90000
    cwde
    call SignalRun_
    movsx eax, word ptr [ebx + 0x23]
    {noimm8s} cmp eax, 0x96
    {disp32} jge view_at_01f6
    mov ax, word ptr [ebx + 0xc]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} je view_at_01f6
    cmp si, word ptr [esp + 0x2c]
    {disp32} je view_at_01f6
    mov eax, dword ptr [esp]
    mov ecx, dword ptr [ebx]
    mov edx, dword ptr [esp + 0x14]
    sub ecx, eax
    mov eax, dword ptr [ebx + 4]
    sub eax, edx
    mov dword ptr [esp + 0x18], eax
    movsx eax, word ptr [esp + 0x24]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    mov edx, ecx
    movsx eax, word ptr [eax*2 + _sintable]
    imul edx, eax
    mov dword ptr [esp + 8], edx
    movsx edx, word ptr [esp + 0x28]
    movsx edx, word ptr [edx*2 + _sintable]
    mov dword ptr [esp + 4], edx
    mov edx, dword ptr [esp + 0x18]
    imul edx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 8]
    sub ebx, edx
    imul eax, dword ptr [esp + 0x18]
    imul ecx, dword ptr [esp + 4]
    sar ebx, 0xe
    lea edx, [eax + ecx]
    mov eax, ebx
    sar edx, 0xe
    test eax, eax
    jns view_at_017f
    neg eax
view_at_017f:
    mov ebx, eax
    mov ecx, eax
    test eax, eax
    {disp32} je view_at_01f6
    mov eax, edx
    test eax, eax
    jns view_at_0193
    neg eax
view_at_0193:
    shl eax, 5
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    mov edx, eax
    {noimm8s} cmp ebx, 0x3e8
    jge view_at_01c3
    cmp ebx, dword ptr [esp + 0x1c]
    jge view_at_01c3
    cmp edx, 0xa
    jge view_at_01c3
    mov word ptr [_besttarget], si
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp + 0x1c], ebx
    jmp view_at_01f6
view_at_01c3:
    {noimm8s} cmp ecx, 0x7530
    jge view_at_01f6
    mov eax, dword ptr [esp + 0x10]
    sub eax, edx
    cmp eax, 3
    jg view_at_01e7
    cmp ecx, dword ptr [esp + 0x1c]
    jge view_at_01f6
    test eax, eax
    jns view_at_01e2
    neg eax
view_at_01e2:
    cmp eax, 5
    jge view_at_01f6
view_at_01e7:
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp + 0x1c], ecx
    mov word ptr [_besttarget], si
view_at_01f6:
    sub ebp, 0x2b
    {disp32} jmp view_at_00aa
view_at_01fe:
    movsx eax, word ptr [_besttarget]
    cmp eax, -1
    je view_at_025a
    imul edx, eax, 0x2b
    {noimm8s} mov esi, 0x1c2
    {noimm8s} add edx, OFFSET FLAT:_sprite
    mov word ptr [_nCreepyTimer], si
    movsx ebx, word ptr [edx + 0x21]
    push ebx
    call GetSpriteHeight_
    mov ebx, dword ptr [edx + 8]
    sub ebx, eax
    mov ecx, dword ptr [edx + 4]
    push ebx
    mov esi, dword ptr [edx]
    mov edx, dword ptr [esp + 0x1c]
    push ecx
    mov eax, dword ptr [esp + 0xc]
    mov ebx, dword ptr [esp + 0x18]
    push esi
    movsx ecx, word ptr [esp + 0x30]
    call cansee_
    test ax, ax
    jne view_at_025a
    {noimm8s} mov word ptr [_besttarget], 0xffff
view_at_025a:
    add esp, 0x30
view_at_025d:
    pop ebp
view_at_025e:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ResetView_:
    push ebx
    push edx
    {noimm8s} sub esp, 0x300
    {noimm8s} mov ebx, 0x300
    mov eax, esp
    xor edx, edx
    call memset_
    mov eax, esp
    call MySetPalette_
    xor eax, eax
    call EraseScreen_
    call setgamemode_
    mov eax, esp
    call MySetPalette_
    movsx eax, word ptr [_overscanindex]
    call DoOverscanSet_
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    {noimm8s} mov eax, OFFSET FLAT:_kenpal
    call MySetPalette_
    call LoadStatus_
    mov ax, word ptr [_numpages]
    mov word ptr [_screenpage], ax
    {noimm8s} add esp, 0x300
    pop edx
    pop ebx
    ret
SetView1_:
    push ebx
    push edx
    mov dx, word ptr [_screenpage]
    test dx, dx
    jle view_at_02e8
    mov ebx, edx
    dec ebx
    mov word ptr [_screenpage], bx
view_at_02e8:
    pop edx
    pop ebx
SetView2_:
    ret
FlushMessageLine_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    movsx ebx, word ptr [_nBackgroundPic]
    xor edi, edi
    mov bx, word ptr [ebx*2 + _tilesizx]
    xor esi, esi
    mov dword ptr [esp], ebx
    jmp view_at_0339
view_at_030b:
    push 0
    {noimm8s} mov ecx, 0xffffffe0
    mov bx, word ptr [_nBackgroundPic]
    mov eax, esi
    xor edx, edx
    add ebx, edi
    push 0
    movsx ebx, bx
    call overwritesprite_
    test di, di
    sete bl
    xor bh, bh
    mov edi, ebx
    movsx ebx, word ptr [esp]
    add esi, ebx
view_at_0339:
    movsx ebx, word ptr [_nScreenWidth]
    cmp esi, ebx
    jl view_at_030b
    add esp, 4
    {disp32} jmp view_at_025e
RefreshBackground_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 8
    movsx ebx, word ptr [_nBackgroundPic]
    movsx ecx, word ptr [_nScreenHeight]
    xor edi, edi
    xor edx, edx
    mov ax, word ptr [ebx*2 + _tilesizx]
    dec ecx
    mov dword ptr [esp + 4], eax
    mov ax, word ptr [ebx*2 + _tilesizy]
    movsx ebx, word ptr [_nScreenWidth]
    mov dword ptr [esp], eax
    dec ebx
    xor eax, eax
    xor ebp, ebp
    call setview_
    call MaskStatus_
    jmp view_at_03db
view_at_0397:
    xor esi, esi
    jmp view_at_03ca
view_at_039b:
    push 0
    {noimm8s} mov ecx, 0xffffffe0
    mov bx, word ptr [_nBackgroundPic]
    mov edx, ebp
    mov eax, esi
    add ebx, edi
    push 0
    movsx ebx, bx
    call overwritesprite_
    test di, di
    sete bl
    movzx di, bl
    movsx ebx, word ptr [esp + 4]
    add esi, ebx
view_at_03ca:
    movsx ebx, word ptr [_nScreenWidth]
    cmp esi, ebx
    jl view_at_039b
    movsx ebx, word ptr [esp]
    add ebp, ebx
view_at_03db:
    movsx ebx, word ptr [_nScreenHeight]
    cmp ebp, ebx
    jl view_at_0397
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call setview_
    add esp, 8
    {disp32} jmp view_at_025d
PushScreenSettings_:
    mov ax, word ptr [_nViewLeft]
    mov word ptr [_nOldViewLeft], ax
    mov ax, word ptr [_nViewRight]
    mov word ptr [_nOldViewRight], ax
    mov ax, word ptr [_nViewTop]
    mov word ptr [_nOldViewTop], ax
    mov ax, word ptr [_nViewBottom]
    mov word ptr [_nOldViewBottom], ax
    mov ax, word ptr [_bFullScreen]
    mov word ptr [_bOldFullScreen], ax
    ret
PopScreenSettings_:
    mov ax, word ptr [_nOldViewLeft]
    mov word ptr [_nViewLeft], ax
    mov ax, word ptr [_nOldViewRight]
    mov word ptr [_nViewRight], ax
    mov ax, word ptr [_nOldViewTop]
    mov word ptr [_nViewTop], ax
    mov ax, word ptr [_nOldViewBottom]
    mov word ptr [_nViewBottom], ax
    mov ax, word ptr [_bOldFullScreen]
    mov word ptr [_bFullScreen], ax
    ret
MySetView_:
    push esi
    push edi
    mov edi, eax
    mov esi, edx
    cmp word ptr [_bFullScreen], 0
    jne view_at_049e
    call MaskStatus_
view_at_049e:
    mov word ptr [_nViewLeft], di
    mov word ptr [_nViewTop], si
    mov word ptr [_nViewRight], bx
    mov edx, esi
    mov eax, edi
    mov word ptr [_nViewBottom], cx
    call setview_
    mov bx, word ptr [_numpages]
    mov word ptr [_nViewy], si
    mov word ptr [_barpages], bx
    mov word ptr [_bgpages], bx
    pop edi
    pop esi
    ret
TestLava_:
    push ebx
    push ecx
    push edx
    push edi
    push ebp
    mov edi, eax
    cmp dword ptr [_spritesortcnt], 0
    jne view_at_04f9
    {noimm8s} mov ebx, 5
    jmp view_at_0500
view_at_04f9:
    mov bx, word ptr [_spritesortcnt]
view_at_0500:
    xor ecx, ecx
    xor edx, edx
    jmp view_at_0531
view_at_0506:
    mov ax, word ptr [edx + _tsprite + 21]
    cwde
    {noimm8s} cmp eax, 0xa5b
    jne view_at_052d
    mov ebp, dword ptr [eax*4 + _waloff]
    push ebp
    push eax
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 724
    inc ebx
    call printf_
    add esp, 0x10
view_at_052d:
    add edx, 0x2b
    inc ecx
view_at_0531:
    movsx eax, bx
    cmp ecx, eax
    jl view_at_0506
    pop ebp
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
DrawView_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0x10
    cmp word ptr [_bgpages], 0
    jle view_at_055e
    call RefreshBackground_
    dec word ptr [_bgpages]
    jmp view_at_0579
view_at_055e:
    mov bx, word ptr [_textpages]
    test bx, bx
    jle view_at_0579
    mov ecx, ebx
    dec ecx
    mov word ptr [_textpages], cx
    call FlushMessageLine_
view_at_0579:
    cmp word ptr [_bFullScreen], 0
    jne view_at_0588
    call MaskStatus_
view_at_0588:
    movsx eax, word ptr [_bobangle]
    add eax, eax
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 3
    mov dword ptr [_zbob], eax
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 6]
    imul eax, eax, 0x2b
    {noimm8s} mov edx, OFFSET FLAT:_sprite
    add edx, eax
    mov ax, word ptr [_nSnakeCam]
    test ax, ax
    jge view_at_0601
    mov eax, dword ptr [edx]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [edx + 4]
    mov dword ptr [esp], eax
    mov eax, dword ptr [_nLocalPlayer]
    mov ecx, dword ptr [edx + 8]
    movsx ebx, word ptr [eax*2 + _eyelevel]
    add ecx, ebx
    mov dword ptr [esp + 8], ecx
    mov ax, word ptr [eax*2 + _nPlayerViewSect]
    mov cx, word ptr [edx + 0x17]
    mov dword ptr [esp + 0xc], eax
    {disp32} jmp view_at_0680
view_at_0601:
    movsx ebx, ax
    shl ebx, 5
    {noimm8s} add ebx, OFFSET FLAT:_SnakeList
    movsx eax, word ptr [ebx + 2]
    imul eax, eax, 0x2b
    {noimm8s} mov edx, OFFSET FLAT:_sprite
    add edx, eax
    mov eax, dword ptr [edx]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [edx + 4]
    mov dword ptr [esp], eax
    mov eax, dword ptr [edx + 8]
    mov dword ptr [esp + 8], eax
    mov ax, word ptr [edx + 0x21]
    mov cx, word ptr [edx + 0x17]
    mov dword ptr [esp + 0xc], eax
    call SetGreenPal_
    call UnmaskStatus_
    mov ax, word ptr [ebx]
    mov word ptr [_enemy], ax
    cwde
    cmp eax, -1
    jle view_at_0677
    test byte ptr [_totalmoves], 1
    jne view_at_0677
    imul eax, eax, 0x2b
    movsx dx, byte ptr [eax + _sprite + 15]
    mov word ptr [_nEnemyPal], dx
    mov byte ptr [eax + _sprite + 15], 5
    jmp view_at_0680
view_at_0677:
    {noimm8s} mov word ptr [_nEnemyPal], 0xffff
view_at_0680:
    mov bx, word ptr [_bCamera]
    mov word ptr [_nCameraa], cx
    test bx, bx
    {disp32} je view_at_070f
    cmp word ptr [_nFreeze], 0
    jne view_at_070f
    mov ax, word ptr [_inita]
    and ah, 7
    cwde
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, edx
    shl eax, 5
    sub eax, edx
    push 1
    shl eax, 2
    push 0
    add eax, edx
    push 0
    shl eax, 4
    push 4
    neg eax
    push eax
    movsx eax, word ptr [_inita]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx edx, word ptr [eax*2 + _sintable]
    mov eax, edx
    shl eax, 5
    sub eax, edx
    shl eax, 2
    add eax, edx
    shl eax, 4
    lea ecx, [esp + 0x20]
    neg eax
    lea ebx, [esp + 0x1c]
    push eax
    lea edx, [esp + 0x18]
    lea eax, [esp + 0x1c]
    call clipmove_
    jmp view_at_0760
view_at_070f:
    cmp word ptr [_nSnakeCam], 0
    jge view_at_0760
    mov eax, dword ptr [_nLocalPlayer]
    mov ecx, dword ptr [esp + 8]
    mov edx, dword ptr [eax*4 + _nQuake]
    add ecx, edx
    mov dword ptr [_viewz], ecx
    sar edx, 7
    {noimm8s} mov ecx, 0x1f
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov di, word ptr [_nCameraa]
    mov ebx, dword ptr [_nLocalPlayer]
    add edi, edx
    mov bx, word ptr [ebx*2 + _nVertPan]
    mov word ptr [_nCameraa], di
    jmp view_at_076e
view_at_0760:
    mov eax, dword ptr [esp + 8]
    {noimm8s} mov ebx, 0x5c
    mov dword ptr [_viewz], eax
view_at_076e:
    mov eax, dword ptr [esp + 4]
    mov dword ptr [_nCamerax], eax
    mov eax, dword ptr [esp]
    mov dword ptr [_nCameray], eax
    mov eax, dword ptr [esp + 8]
    movsx edx, word ptr [esp + 0xc]
    mov dword ptr [_nCameraz], eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov edx, dword ptr [eax + _sector + 12]
    mov ecx, dword ptr [_viewz]
    {noimm8s} add edx, 0x100
    cmp edx, ecx
    jle view_at_07b7
    mov dword ptr [_viewz], edx
    jmp view_at_07cb
view_at_07b7:
    mov eax, dword ptr [eax + _sector + 16]
    {noimm8s} sub eax, 0x100
    cmp eax, ecx
    jge view_at_07cb
    mov dword ptr [_viewz], eax
view_at_07cb:
    movsx eax, word ptr [_nFreeze]
    mov word ptr [_nCamerapan], bx
    cmp eax, 2
    je view_at_07e3
    cmp eax, 1
    jne view_at_080c
view_at_07e3:
    {noimm8s} mov eax, 0xffffffff
    movsx ecx, word ptr [_nScreenHeight]
    movsx ebx, word ptr [_nScreenWidth]
    xor edx, edx
    mov word ptr [_nSnakeCam], ax
    dec ecx
    dec ebx
    xor eax, eax
    call setview_
    call UnmaskStatus_
view_at_080c:
    movsx eax, word ptr [_nFreeze]
    cmp eax, 3
    {disp32} je view_at_09ca
    movsx eax, word ptr [esp + 0xc]
    movsx ecx, word ptr [_nCameraa]
    push eax
    movsx eax, word ptr [_nCamerapan]
    mov ebx, dword ptr [_viewz]
    push eax
    mov edx, dword ptr [_nCameray]
    mov eax, dword ptr [_nCamerax]
    call drawrooms_
    call analyzesprites_
    call drawmasks_
    cmp word ptr [_nFreeze], 0
    {disp32} je view_at_0981
    {noimm8s} mov esi, 0xffffffff
    mov dx, word ptr [_PlayerList + 6]
    movsx eax, word ptr [_nFreeze]
    mov word ptr [_nSnakeCam], si
    cmp eax, 2
    {disp32} jne view_at_09db
    movsx eax, word ptr [_nHeadStage]
    cmp eax, 4
    {disp32} jne view_at_0914
    {noimm8s} mov word ptr [_nHeadStage], 5
    movsx eax, dx
    imul eax, eax, 0x2b
    mov ch, byte ptr [eax + _sprite + 13]
    or ch, 0x80
    movsx edx, word ptr [eax + _sprite + 23]
    mov byte ptr [eax + _sprite + 13], ch
    movsx eax, word ptr [_nCameraa]
    sub eax, edx
    mov edx, eax
    test eax, eax
    jns view_at_08c8
    neg eax
view_at_08c8:
    cmp eax, 0xa
    jle view_at_08e4
    movsx eax, word ptr [_inita]
    sar edx, 3
    sub eax, edx
    mov word ptr [_inita], ax
    {disp32} jmp view_at_09e3
view_at_08e4:
    cmp word ptr [_bSubTitles], 0
    {disp32} je view_at_09db
    mov ax, word ptr [_levelnum]
    {noimm8s} cmp ax, 1
    jne view_at_090d
    {noimm8s} mov eax, 1
view_at_0903:
    call ReadyCinemaText_
    {disp32} jmp view_at_09db
view_at_090d:
    {noimm8s} mov eax, 5
    jmp view_at_0903
view_at_0914:
    cmp word ptr [_bSubTitles], 0
    je view_at_0928
    call AdvanceCinemaText_
    test ax, ax
    je view_at_0943
view_at_0928:
    cmp byte ptr [_KB_KeyDown + 1], 0
    jne view_at_0943
    cmp byte ptr [_KB_KeyDown + 28], 0
    jne view_at_0943
    cmp byte ptr [_KB_KeyDown + 57], 0
    je view_at_095e
view_at_0943:
    mov ax, word ptr [_levelnum]
    inc eax
    mov word ptr [_levelnew], ax
    call CDplaying_
    test eax, eax
    je view_at_095e
    call fadecdaudio_
view_at_095e:
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call setview_
    jmp view_at_09db
view_at_0981:
    cmp word ptr [_nSnakeCam], 0
    jge view_at_0992
    call DrawWeapons_
    jmp view_at_09d6
view_at_0992:
    call RestoreGreenPal_
    movsx eax, word ptr [_nEnemyPal]
    cmp eax, -1
    jle view_at_09b9
    movsx eax, word ptr [_enemy]
    imul eax, eax, 0x2b
    mov dl, byte ptr [_nEnemyPal]
    mov byte ptr [eax + _sprite + 15], dl
view_at_09b9:
    cmp word ptr [_bFullScreen], 0
    jne view_at_09db
    call MaskStatus_
    jmp view_at_09db
view_at_09ca:
    movsx eax, word ptr [_overscanindex]
    call clearview_
view_at_09d6:
    call DrawStatus_
view_at_09db:
    xor edi, edi
    mov dword ptr [_flash], edi
view_at_09e3:
    add esp, 0x10
    {disp32} jmp view_at_025e
NoClip_:
    push ebx
    push ecx
    push edx
    movsx ecx, word ptr [_nScreenHeight]
    movsx ebx, word ptr [_nScreenWidth]
    xor edx, edx
    xor eax, eax
    dec ecx
    dec ebx
    call setview_
    xor edx, edx
    mov word ptr [_bClip], dx
    pop edx
    pop ecx
    pop ebx
    ret
Clip_:
    push ebx
    push ecx
    push edx
    movsx ecx, word ptr [_nViewBottom]
    movsx ebx, word ptr [_nViewRight]
    movsx edx, word ptr [_nViewTop]
    movsx eax, word ptr [_nViewLeft]
    call setview_
    cmp word ptr [_bFullScreen], 0
    jne view_at_0a47
    call MaskStatus_
view_at_0a47:
    {noimm8s} mov word ptr [_bClip], 1
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
