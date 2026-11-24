# Reconstructed init.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
USRHOOKS_GetMem_:
    push ebx
    mov ebx, eax
    mov eax, edx
    call _nmalloc_
    test eax, eax
    jne init_at_0015
    {noimm8s} mov eax, 0xffffffff
    pop ebx
    ret
init_at_0015:
    mov dword ptr [ebx], eax
    xor eax, eax
    pop ebx
    ret
USRHOOKS_FreeMem_:
    test eax, eax
    jne init_at_0025
    {noimm8s} mov eax, 0xffffffff
    ret
init_at_0025:
    call _nfree_
    xor eax, eax
    ret
DeleteAllSprites_:
    push ebx
    push edx
    xor ebx, ebx
    jmp init_at_0053
init_at_0033:
    mov ax, word ptr [eax*2 + _headspritestat]
init_at_003b:
    cwde
    cmp eax, -1
    je init_at_0052
    mov dx, word ptr [eax*2 + _nextspritestat]
    call mydeletesprite_
    mov eax, edx
    jmp init_at_003b
init_at_0052:
    inc ebx
init_at_0053:
    movsx eax, bx
    {noimm8s} cmp eax, 0x400
    jl init_at_0033
    pop edx
    pop ebx
    ret
testforblank_:
    push ebx
    push ecx
    mov ebx, edx
    movsx edx, ax
    {noimm8s} cmp edx, 0x353
    jl init_at_00a1
    {noimm8s} cmp edx, 0x359
    jg init_at_00a1
    movsx eax, bx
    shl eax, 5
    mov ebx, dword ptr [eax + _wall + 4]
    push ebx
    mov ecx, dword ptr [eax + _wall]
    push ecx
    movsx eax, word ptr [_levelnum]
    push eax
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 612
    call DebugOut_
    add esp, 0x14
init_at_00a1:
    pop ecx
    pop ebx
    ret
ClearSectorsUsed_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x80
    {noimm8s} mov eax, OFFSET FLAT:_cSectorUsed
    xor edx, edx
    call memset_
    pop edx
    pop ebx
    ret
precachesect_:
    push ebx
    push ecx
    push esi
    push edi
    sub esp, 0xc
    mov ecx, eax
    mov dword ptr [esp + 8], edx
    movsx ebx, ax
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    {noimm8s} mov edi, OFFSET FLAT:_sector
    add eax, ebx
    add edi, eax
    movsx eax, word ptr [edi + 4]
    call loadtile_
    movsx eax, word ptr [edi + 6]
    mov dl, 1
    call loadtile_
    mov eax, ebx
    and cl, 7
    sar eax, 3
    shl dl, cl
    mov dh, byte ptr [eax + _cSectorUsed]
    or dh, dl
    xor ebx, ebx
    mov byte ptr [eax + _cSectorUsed], dh
    xor esi, esi
    mov bx, word ptr [edi]
    mov eax, dword ptr [esp + 8]
    shl ebx, 5
    inc eax
    {noimm8s} add ebx, OFFSET FLAT:_wall
    mov dword ptr [esp + 4], eax
    jmp init_at_018a
init_at_0124:
    movsx eax, word ptr [ebx + 0xe]
    call loadtile_
    mov dx, word ptr [ebx + 0x10]
    test dx, dx
    jle init_at_013e
    movsx eax, dx
    call loadtile_
init_at_013e:
    movsx eax, word ptr [esp + 8]
    cmp eax, 0x1e
    jge init_at_0186
    mov cx, word ptr [ebx + 0xa]
    movsx eax, cx
    cmp eax, -1
    jle init_at_0186
    mov edx, eax
    sar edx, 3
    mov dl, byte ptr [edx + _cSectorUsed]
    {noimm8s} and edx, 0xff
    xor ch, ch
    mov dword ptr [esp], edx
    and cl, 7
    {noimm8s} mov edx, 1
    movsx ecx, cx
    shl edx, cl
    test dword ptr [esp], edx
    jne init_at_0186
    movsx edx, word ptr [esp + 4]
    call precachesect_
init_at_0186:
    inc esi
    add ebx, 0x20
init_at_018a:
    xor eax, eax
    mov ax, word ptr [edi + 2]
    cmp esi, eax
    jl init_at_0124
    add esp, 0xc
    pop edi
    pop esi
    pop ecx
    pop ebx
BuildWallCenters_:
    ret
myprecache_:
    {disp32} jmp precache_
LoadLevel_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0x5c
    push eax
    movsx edx, ax
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 656
    lea eax, [esp + 0x5c]
    push eax
    lea esi, [esp + 0x60]
    call sprintf_
    add esp, 0xc
    xor ah, ah
    lea edi, [esp + 4]
    mov byte ptr [esp + 4], ah
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
init_at_01d7:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je init_at_01ef
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne init_at_01d7
init_at_01ef:
    pop edi
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 662
    lea edi, [esp + 4]
    xor ebx, ebx
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
init_at_0204:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je init_at_021c
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne init_at_0204
init_at_021c:
    pop edi
    call StopAllSounds_
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [_nCreaturesLeft], bx
    mov word ptr [_nFreeze], bx
    mov word ptr [_nSpiritSprite], cx
    call InitLion_
    call InitRexs_
    call InitSets_
    call InitQueens_
    call InitRoachs_
    call InitWasps_
    call InitRats_
    call InitBullets_
    call InitWeapons_
    call InitGrenades_
    call InitAnims_
    call InitSnakes_
    call InitFishes_
    call InitLights_
    call InitMap_
    call InitBubbles_
    call InitObjects_
    call InitLava_
    call InitPushBlocks_
    call InitAnubis_
    call InitSpider_
    call InitMummy_
    call InitScorp_
    call InitPlayer_
    call InitItems_
    call InitInput_
    cmp edx, 0x14
    jne init_at_02c8
    call InitEnergyTile_
init_at_02c8:
    movsx eax, word ptr [esp]
    cmp eax, 0xf
    jle init_at_02fe
    {noimm8s} mov ecx, 0x23
    {noimm8s} mov esi, 0x17
    {noimm8s} mov edi, 0x33
    mov word ptr [_nSwitchSound], cx
    mov word ptr [_nStoneSound], si
    mov word ptr [_nElevSound], di
    mov word ptr [_nStopSound], cx
    jmp init_at_0327
init_at_02fe:
    {noimm8s} mov edi, 0x21
    {noimm8s} mov eax, 0x17
    {noimm8s} mov ebx, 0x42
    mov word ptr [_nSwitchSound], di
    mov word ptr [_nStoneSound], ax
    mov word ptr [_nElevSound], ax
    mov word ptr [_nStopSound], bx
init_at_0327:
    mov eax, dword ptr [esp]
    xor al, al
    and ah, 4
    cwde
    test eax, eax
    je init_at_034f
    mov eax, dword ptr [esp]
    xor ah, 4
    cwde
    call loadgame_
    test ax, ax
    je init_at_034f
init_at_0345:
    {noimm8s} mov eax, 1
    {disp32} jmp init_at_0489
init_at_034f:
    mov eax, dword ptr [esp]
    xor al, al
    and ah, 8
    cwde
    test eax, eax
    je init_at_036d
    mov eax, dword ptr [esp]
    xor ah, 8
    cwde
    call savegame_
    test ax, ax
    jne init_at_0345
init_at_036d:
    cmp word ptr [esp], 0
    {disp32} jl init_at_0487
    {noimm8s} push OFFSET FLAT:_initsect
    {noimm8s} mov ecx, OFFSET FLAT:_initz
    {noimm8s} mov ebx, OFFSET FLAT:_inity
    {noimm8s} push OFFSET FLAT:_inita
    {noimm8s} mov edx, OFFSET FLAT:_initx
    lea eax, [esp + 0xc]
    call loadboard_
    cmp eax, -1
    {disp32} je init_at_0487
    {noimm8s} mov ebx, 0xffffffff
    xor eax, eax
init_at_03aa:
    add eax, 0x40
    mov word ptr [eax + _szPlayerName + 78], bx
    {noimm8s} cmp eax, 0x200
    jne init_at_03aa
    mov dl, 2
    {noimm8s} mov ebx, 0x800
    lea esi, [esp + 0x54]
    xor ecx, ecx
    lea edi, [esp + 4]
    mov word ptr [_pskyoff], cx
    mov word ptr [_pskyoff + 2], cx
    mov word ptr [_pskyoff + 4], cx
    mov word ptr [_pskyoff + 6], cx
    mov byte ptr [_parallaxtype], dl
    mov dword ptr [_visibility], ebx
    {noimm8s} mov edx, 0x100
    xor ecx, ecx
    mov dword ptr [_parallaxyoffs], edx
    {noimm8s} mov edx, 2
    mov dword ptr [_flash], ecx
    mov word ptr [_pskybits], dx
    call precache_
    call LoadObjects_
    mov eax, dword ptr [esp]
    xor dh, dh
    mov word ptr [_levelnum], ax
    mov byte ptr [esp + 4], dh
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
init_at_0435:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je init_at_044d
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne init_at_0435
init_at_044d:
    pop edi
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 667
    lea edi, [esp + 4]
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
init_at_0460:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je init_at_0478
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne init_at_0460
init_at_0478:
    pop edi
    lea eax, [esp + 4]
    call LoadSong_
    {disp32} jmp init_at_0345
init_at_0487:
    xor eax, eax
init_at_0489:
    add esp, 0x60
init_at_048c:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ResetEngine_:
    push ebx
    push edx
    {noimm8s} sub esp, 0x300
    {noimm8s} mov ebx, 0x300
    mov eax, esp
    xor edx, edx
    call memset_
    mov eax, esp
    call MySetPalette_
    {noimm8s} mov eax, OFFSET FLAT:_kenpal
    call SetOverscan_
    {noimm8s} mov eax, 0xffffffff
    xor edx, edx
    call EraseScreen_
    call resettiming_
    mov dword ptr [_totalclock], edx
    mov eax, dword ptr [_totalclock]
    mov dword ptr [_ototalclock], eax
    mov dword ptr [_localclock], eax
    mov dword ptr [_numframes], edx
    {noimm8s} add esp, 0x300
    pop edx
    pop ebx
    ret
InstallEngine_:
    push ebx
    push edx
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 672
    call initgroupfile_
    movsx eax, word ptr [_nScreenWidth]
    {noimm8s} cmp eax, 0x140
    jg init_at_0516
    movsx eax, word ptr [_nScreenHeight]
    {noimm8s} cmp eax, 0xc8
    jle init_at_051a
init_at_0516:
    mov al, 1
    jmp init_at_051c
init_at_051a:
    xor al, al
init_at_051c:
    movsx ebx, word ptr [_nScreenHeight]
    movsx edx, word ptr [_nScreenWidth]
    movsx eax, al
    call initengine_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 682
    call loadpics_
    call LoadPaletteLookups_
    call MyLoadPalette_
    pop edx
    pop ebx
    ret
RemoveEngine_:
    call uninitengine_
    {disp32} jmp uninitgroupfile_
SetBelow_:
    cwde
    movsx edx, dx
    mov dword ptr [eax*4 + _SectBelow], edx
    ret
SetAbove_:
    cwde
    movsx edx, dx
    mov dword ptr [eax*4 + _SectAbove], edx
    ret
SnapSectors_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x2c
    push eax
    push edx
    push ebx
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    movsx ebx, word ptr [esp + 4]
    add edx, eax
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    add eax, ebx
    mov bx, word ptr [edx]
    {noimm8s} add eax, OFFSET FLAT:_sector
    mov dword ptr [esp + 0x24], ebx
    mov cx, word ptr [eax]
    mov dx, word ptr [edx + 2]
    mov dword ptr [esp + 0x28], ecx
    mov dword ptr [esp + 0x2c], edx
    mov ax, word ptr [eax + 2]
    xor edx, edx
    mov dword ptr [esp + 0x30], eax
    mov dword ptr [esp + 0x1c], edx
    {disp32} jmp init_at_06ad
init_at_05ca:
    mov edx, dword ptr [esp + 0x28]
    movsx eax, word ptr [esp + 0x24]
    {noimm8s} mov esi, 0x7ffffff
    shl eax, 5
    xor ebp, ebp
    mov ebx, dword ptr [eax + _wall]
    mov edi, esi
    mov dword ptr [esp + 0x20], ebx
    mov eax, dword ptr [eax + _wall + 4]
    xor ebx, ebx
    mov dword ptr [esp + 0x18], eax
    mov dword ptr [esp + 0x34], ebx
    jmp init_at_0671
init_at_05fb:
    movsx eax, dx
    shl eax, 5
    mov ecx, dword ptr [esp + 0x20]
    sub ecx, dword ptr [eax + _wall]
    mov ebx, dword ptr [esp + 0x18]
    sub ebx, dword ptr [eax + _wall + 4]
    mov eax, ecx
    test eax, eax
    jns init_at_061d
    neg eax
init_at_061d:
    mov dword ptr [esp + 0x10], eax
    mov eax, ebx
    test eax, eax
    jns init_at_0629
    neg eax
init_at_0629:
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 0x10]
    add eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x10], eax
    mov eax, esi
    test eax, eax
    jns init_at_0641
    neg eax
init_at_0641:
    mov dword ptr [esp + 0xc], eax
    mov eax, edi
    test eax, eax
    jns init_at_064d
    neg eax
init_at_064d:
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esp + 0xc]
    add eax, dword ptr [esp + 0x14]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esp + 0x10]
    cmp eax, dword ptr [esp + 0x14]
    jge init_at_066f
    mov dword ptr [esp + 0x34], edx
    mov esi, ecx
    mov edi, ebx
init_at_066f:
    inc ebp
    inc edx
init_at_0671:
    movsx eax, word ptr [esp + 0x30]
    cmp ebp, eax
    jl init_at_05fb
    movsx ecx, word ptr [esp + 0x34]
    mov eax, ecx
    shl eax, 5
    mov ebx, dword ptr [eax + _wall + 4]
    mov edx, dword ptr [eax + _wall]
    mov eax, ecx
    mov ecx, dword ptr [esp + 0x1c]
    inc ecx
    add ebx, edi
    mov dword ptr [esp + 0x1c], ecx
    mov ecx, dword ptr [esp + 0x24]
    add edx, esi
    inc ecx
    call dragpoint_
    mov dword ptr [esp + 0x24], ecx
init_at_06ad:
    movsx eax, word ptr [esp + 0x2c]
    cmp eax, dword ptr [esp + 0x1c]
    {disp32} jg init_at_05ca
    cmp word ptr [esp], 0
    je init_at_06f1
    movsx edx, word ptr [esp + 8]
    mov ebx, edx
    shl ebx, 3
    add ebx, edx
    shl ebx, 2
    add ebx, edx
    movsx edx, word ptr [esp + 4]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov edx, dword ptr [ebx + _sector + 16]
    mov dword ptr [eax + _sector + 12], edx
init_at_06f1:
    movsx eax, word ptr [esp + 8]
    mov dx, word ptr [eax*2 + _SectFlag]
    xor dl, dl
    and dh, 0x10
    {noimm8s} and edx, 0xffff
    je init_at_0715
    movsx edx, word ptr [esp + 4]
    call SnapBobs_
init_at_0715:
    add esp, 0x38
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
InitSectFlag_:
    push ebx
    push ecx
    push edx
    push esi
    {noimm8s} mov edx, 0xffffffff
    xor ebx, ebx
    jmp init_at_0771
init_at_072a:
    {noimm8s} mov ecx, 0xffffffff
    inc ebx
    xor esi, esi
    mov word ptr [eax*2 + _SectSoundSect], dx
    mov word ptr [eax*2 + _SectSound], dx
    mov dword ptr [eax*4 + _SectAbove], ecx
    mov dword ptr [eax*4 + _SectBelow], ecx
    xor ecx, ecx
    mov dword ptr [eax*4 + _SectDepth], esi
    mov word ptr [eax*2 + _SectFlag], cx
    mov word ptr [eax*2 + _SectSpeed], cx
    mov word ptr [eax*2 + _SectDamage], cx
init_at_0771:
    movsx eax, bx
    {noimm8s} cmp eax, 0x400
    jl init_at_072a
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
sprite_tag_case_values:
    # Descending sprite-tag case IDs consumed by REPNE SCASW.
    .short 938, 937, 57, 56, 55, 54, 52, 51, 50, 47, 46, 45, 44, 43, 42, 41, 40, 39, 38, 37, 36, 35, 34, 33, 32, 29, 28, 27, 19, 18, 17, 16, 15, 14, 10, 9, 2, 1, 0
init_dispatch_07ce:
    .long init_at_0e93
init_dispatch_07d2:
    .long init_at_0a1b
init_dispatch_07d6:
    .long init_at_0a31
init_dispatch_07da:
    .long init_at_0a58
init_dispatch_07de:
    .long init_at_0a79
init_dispatch_07e2:
    .long init_at_0a86
init_dispatch_07e6:
    .long init_at_0ab0
init_dispatch_07ea:
    .long init_at_0ac5
init_dispatch_07ee:
    .long init_at_0acf
init_dispatch_07f2:
    .long init_at_0ade
init_dispatch_07f6:
    .long init_at_0b4a
init_dispatch_07fa:
    .long init_at_0b13
init_dispatch_07fe:
    .long init_at_0b36
init_dispatch_0802:
    .long init_at_0b4a
init_dispatch_0806:
    .long init_at_0b81
init_dispatch_080a:
    .long init_at_0b8b
init_dispatch_080e:
    .long init_at_0b97
init_dispatch_0812:
    .long init_at_0bb4
init_dispatch_0816:
    .long init_at_0bd4
init_dispatch_081a:
    .long init_at_0c0d
init_dispatch_081e:
    .long init_at_0c17
init_dispatch_0822:
    .long init_at_0c46
init_dispatch_0826:
    .long init_at_0c6f
init_dispatch_082a:
    .long init_at_0c95
init_dispatch_082e:
    .long init_at_0cba
init_dispatch_0832:
    .long init_at_0cde
init_dispatch_0836:
    .long init_at_0d04
init_dispatch_083a:
    .long init_at_0d25
init_dispatch_083e:
    .long init_at_0d49
init_dispatch_0842:
    .long init_at_0d6d
init_dispatch_0846:
    .long init_at_0d92
init_dispatch_084a:
    .long init_at_0db7
init_dispatch_084e:
    .long init_at_0ddc
init_dispatch_0852:
    .long init_at_0df3
init_dispatch_0856:
    .long init_at_0e0a
init_dispatch_085a:
    .long init_at_0e20
init_dispatch_085e:
    .long init_at_0e24
init_dispatch_0862:
    .long init_at_0e45
init_dispatch_0866:
    .long init_at_0e67
init_dispatch_086a:
    .long init_at_0e7d
ProcessSpriteTag_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov ecx, edx
    {noimm8s} mov ebp, 0x3e8
    xor eax, eax
    xor edi, edi
    mov ax, dx
    mov di, bx
    mov dword ptr [esp], eax
    mov edx, edi
    mov eax, edi
    sar edx, 0x1f
    idiv ebp
    mov eax, edx
    call AllocChannel_
    mov edx, dword ptr [esp]
    mov ebp, eax
    cmp edx, 6
    {disp32} jl init_at_0987
    cmp edx, 0x3c
    {disp32} jg init_at_0987
    cmp cx, 0x10
    jb init_at_08ef
    {disp32} jbe init_at_0bcc
    cmp cx, 0x1b
    jb init_at_08e9
    {disp32} jbe init_at_0947
    cmp cx, 0x26
    {disp32} jb init_at_0955
    {disp32} jbe init_at_0953
    cmp cx, 0x3b
init_at_08de:
    {disp32} je init_at_0939
    {disp32} jmp init_at_0955
init_at_08e9:
    cmp cx, 0x19
    jmp init_at_08de
init_at_08ef:
    cmp cx, 0xc
    jb init_at_0905
    jbe init_at_0924
    cmp cx, 0xd
    jbe init_at_092b
    cmp cx, 0xe
    je init_at_0932
    jmp init_at_0955
init_at_0905:
    cmp cx, 8
    jne init_at_0955
    {noimm8s} mov ebx, 3
    mov edx, edi
    mov eax, edi
    sar edx, 0x1f
    idiv ebx
    mov edi, eax
    shl edi, 2
    sub edi, eax
    mov ebx, edi
    jmp init_at_0955
init_at_0924:
    {noimm8s} mov ebx, 0x28
    jmp init_at_0955
init_at_092b:
    {noimm8s} mov ebx, 0xa0
    jmp init_at_0955
init_at_0932:
    {noimm8s} mov ebx, 0xff38
    jmp init_at_0955
init_at_0939:
    cmp dword ptr [_nNetPlayerCount], 0
    je init_at_0955
    {disp32} jmp init_at_0bcc
init_at_0947:
    {noimm8s} mov ebx, 1
    {noimm8s} mov ecx, 9
    jmp init_at_0955
init_at_0953:
    inc ebx
    dec ebx
init_at_0955:
    imul edi, esi, 0x2b
    {noimm8s} add ecx, 0x384
    movsx esi, si
    movsx edx, cx
    mov eax, esi
    mov word ptr [edi + _sprite + 39], bx
    call changespritestat_
    {noimm8s} and word ptr [edi + _sprite + 12], 0xfefe
    mov eax, esi
    call BuildItemAnim_
    {disp32} jmp init_at_0e9b
init_at_0987:
    xor eax, eax
    mov ax, cx
    {noimm8s} cmp eax, 0x384
    jl init_at_09ad
    {noimm8s} cmp eax, 0x3b5
    jg init_at_09ad
    movsx ebx, bx
    movsx edx, cx
    movsx eax, si
    call ProcessTrailSprite_
    {disp32} jmp init_at_0e9b
init_at_09ad:
    mov eax, dword ptr [esp]
    mov edx, eax
    {noimm8s} mov edi, 0x3e8
    sar edx, 0x1f
    idiv edi
    mov dword ptr [esp + 4], eax
    test eax, eax
    jne init_at_09cc
    {noimm8s} mov dword ptr [esp + 4], 1
init_at_09cc:
    xor edx, edx
    mov dx, cx
    {noimm8s} mov ecx, 0x3e8
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    cmp word ptr [_bNoCreatures], 0
    je init_at_09f5
    cmp edx, 0x64
    jl init_at_09f5
    cmp edx, 0x76
    {disp32} jle init_at_0bcc
init_at_09f5:
    lea eax, [edx - 0x3d]
    {noimm8s} cmp eax, 0x3aa
    {disp32} ja init_at_0e93
    {noimm8s} mov ecx, 0x28
    {noimm8s} mov edi, OFFSET FLAT:sprite_tag_case_values
    repne
    scasw ax, word ptr es:[edi]
    imul eax, esi, 0x2b
    jmp dword ptr cs:[ecx*4 + init_dispatch_07ce]
init_at_0a1b:
    mov word ptr [_nSpiritSprite], si
    imul esi, esi, 0x2b
    or byte ptr [esi + _sprite + 13], 0x80
    {disp32} jmp init_at_0e9b
init_at_0a31:
    mov ax, word ptr [_nNetStartSprites]
    cwde
    mov word ptr [eax*2 + _nNetStartSprite], si
    imul esi, esi, 0x2b
    {noimm8s} mov word ptr [esi + _sprite + 12], 0x8000
    inc word ptr [_nNetStartSprites]
    {disp32} jmp init_at_0e9b
init_at_0a58:
    movsx eax, si
    imul esi, esi, 0x2b
    {noimm8s} mov edx, 0x195
    {noimm8s} mov ebx, 0xffff8000
    call changespritestat_
    mov word ptr [esi + _sprite + 12], bx
    {disp32} jmp init_at_0e9b
init_at_0a79:
    movsx eax, si
    call BuildDrip_
    {disp32} jmp init_at_0e9b
init_at_0a86:
    movsx eax, word ptr [esp + 4]
    movsx edx, bx
    movsx ecx, si
    mov ebx, eax
    mov eax, ecx
    call BuildFireBall_
init_at_0a9a:
    movsx ebx, word ptr [ebp*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    {disp32} jmp init_at_0e9b
init_at_0ab0:
    {noimm8s} mov edx, 1
init_at_0ab5:
    movsx ebx, bx
    movsx eax, si
init_at_0abb:
    call BuildObject_
    {disp32} jmp init_at_0e9b
init_at_0ac5:
    movsx ebx, bx
    movsx eax, si
    xor edx, edx
    jmp init_at_0abb
init_at_0acf:
    movsx edx, word ptr [esp + 4]
    movsx eax, si
    call BuildArrow_
    jmp init_at_0a9a
init_at_0ade:
    {noimm8s} mov ebx, 1
    movsx edx, word ptr [esp + 4]
    movsx eax, si
    call AddFlow_
    imul eax, esi, 0x2b
    movsx edi, word ptr [eax + _sprite + 33]
    mov bh, byte ptr [edi*2 + _SectFlag + 1]
    or bh, 8
    movsx eax, si
    mov byte ptr [edi*2 + _SectFlag + 1], bh
    {disp32} jmp init_at_0e96
init_at_0b13:
    imul eax, esi, 0x2b
    movsx edi, word ptr [eax + _sprite + 33]
    mov bl, byte ptr [edi*2 + _SectFlag + 1]
    or bl, 0x20
    movsx eax, si
    mov byte ptr [edi*2 + _SectFlag + 1], bl
    {disp32} jmp init_at_0e96
init_at_0b36:
    movsx edx, word ptr [esp + 4]
    movsx eax, si
    xor ebx, ebx
    call AddFlow_
    {disp32} jmp init_at_0bcc
init_at_0b4a:
    imul eax, esi, 0x2b
    mov edx, dword ptr [esp + 4]
    movsx edi, word ptr [eax + _sprite + 33]
    mov ax, word ptr [eax + _sprite + 23]
    mov word ptr [edi*2 + _SectSpeed], dx
    mov dx, word ptr [edi*2 + _SectFlag]
    or edx, eax
    movsx eax, si
    mov word ptr [edi*2 + _SectFlag], dx
    {disp32} jmp init_at_0e96
init_at_0b81:
    {noimm8s} mov edx, 3
    {disp32} jmp init_at_0ab5
init_at_0b8b:
    mov eax, esi
    call BuildBubbleMachine_
    {disp32} jmp init_at_0e9b
init_at_0b97:
    xor eax, eax
    mov ax, bx
    mov edx, eax
    imul eax, esi, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    shl edx, 8
    mov dword ptr [eax*4 + _SectDepth], edx
    jmp init_at_0bcc
init_at_0bb4:
    imul eax, esi, 0x2b
    xor edx, edx
init_at_0bb9:
    movsx ecx, bx
    mov ebx, edx
    mov edx, ecx
    movsx eax, word ptr [eax + _sprite + 33]
    call AddSectorBob_
init_at_0bcc:
    movsx eax, si
    {disp32} jmp init_at_0e96
init_at_0bd4:
    shr bx, 2
    test bx, bx
    jne init_at_0be2
    {noimm8s} mov ebx, 1
init_at_0be2:
    imul eax, esi, 0x2b
    movsx edi, word ptr [eax + _sprite + 33]
    mov dh, byte ptr [edi*2 + _SectFlag + 1]
    movsx eax, si
    or dh, 0x40
    mov word ptr [edi*2 + _SectDamage], bx
    mov byte ptr [edi*2 + _SectFlag + 1], dh
    {disp32} jmp init_at_0e96
init_at_0c0d:
    imul eax, esi, 0x2b
    {noimm8s} mov edx, 1
    jmp init_at_0bb9
init_at_0c17:
    imul eax, esi, 0x2b
    movsx edx, bx
    movsx eax, word ptr [eax + _sprite + 33]
    call SetBelow_
    imul eax, esi, 0x2b
    {noimm8s} mov edx, 1
    movsx ecx, bx
    mov ebx, edx
    mov edx, ecx
    movsx eax, word ptr [eax + _sprite + 33]
    call SnapSectors_
    jmp init_at_0bcc
init_at_0c46:
    imul eax, esi, 0x2b
    movsx edx, bx
    movsx eax, word ptr [eax + _sprite + 33]
    call SetAbove_
    imul eax, esi, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    or byte ptr [eax*2 + _SectFlag + 1], 0x20
    {disp32} jmp init_at_0bcc
init_at_0c6f:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    xor eax, eax
    push eax
    xor ecx, ecx
    push eax
    xor ebx, ebx
    xor edx, edx
    push eax
    movsx eax, si
init_at_0c8b:
    call BuildAnubis_
    {disp32} jmp init_at_0e9b
init_at_0c95:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    xor eax, eax
    xor ecx, ecx
    push eax
    xor ebx, ebx
    xor edx, edx
    push eax
    movsx eax, si
    call BuildMummy_
    {disp32} jmp init_at_0e9b
init_at_0cba:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    push 0
    mov eax, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call BuildLion_
    {disp32} jmp init_at_0e9b
init_at_0cde:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    push 0
    push 0
    mov edx, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor eax, eax
init_at_0cfa:
    call BuildRoach_
    {disp32} jmp init_at_0e9b
init_at_0d04:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    push 0
    push 0
    {noimm8s} mov eax, 1
    mov edx, esi
    push 0
    xor ecx, ecx
    xor ebx, ebx
    jmp init_at_0cfa
init_at_0d25:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    push 0
    mov eax, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call BuildSpider_
    {disp32} jmp init_at_0e9b
init_at_0d49:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    push 0
    mov eax, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call BuildFish_
    {disp32} jmp init_at_0e9b
init_at_0d6d:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    push ebp
    push 0
    mov eax, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call BuildRex_
    {disp32} jmp init_at_0e9b
init_at_0d92:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    push ebp
    push 0
    mov eax, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call BuildLava_
    {disp32} jmp init_at_0e9b
init_at_0db7:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    push ebp
    push 0
    mov eax, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call BuildSet_
    {disp32} jmp init_at_0e9b
init_at_0ddc:
    push ebp
    push 0
    mov eax, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call BuildScorp_
    {disp32} jmp init_at_0e9b
init_at_0df3:
    push ebp
    push 0
    mov eax, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call BuildQueen_
    {disp32} jmp init_at_0e9b
init_at_0e0a:
    push 0
init_at_0e0c:
    mov eax, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call BuildRat_
    {disp32} jmp init_at_0e9b
init_at_0e20:
    push -1
    jmp init_at_0e0c
init_at_0e24:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    push 0
    mov eax, esi
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call BuildWasp_
    jmp init_at_0e9b
init_at_0e45:
    cmp word ptr [_bNoCreatures], 0
    {disp32} jne init_at_0bcc
    push 1
    push 0
    movsx eax, si
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    {disp32} jmp init_at_0c8b
init_at_0e67:
    movsx edx, word ptr [esp + 4]
    movsx eax, word ptr [eax + _sprite + 33]
    call AddGlow_
    {disp32} jmp init_at_0bcc
init_at_0e7d:
    movsx edx, word ptr [esp + 4]
    movsx eax, word ptr [eax + _sprite + 33]
    call AddFlicker_
    {disp32} jmp init_at_0bcc
init_at_0e93:
    movsx eax, si
init_at_0e96:
    call mydeletesprite_
init_at_0e9b:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ExamineSprites_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    xor edx, edx
    xor esi, esi
    xor ecx, ecx
    mov word ptr [_nNetStartSprites], dx
    mov word ptr [_nCurStartSprite], dx
init_at_0ebc:
    mov di, word ptr [ecx + _sprite + 35]
    test di, di
    jne init_at_0f13
    movsx eax, di
    {noimm8s} cmp eax, 0x400
    jge init_at_0f09
    mov ax, word ptr [ecx + _sprite + 37]
    test ax, ax
    je init_at_0f09
    mov edx, eax
    xor ebx, ebx
    mov ax, word ptr [ecx + _sprite + 39]
    mov word ptr [ecx + _sprite + 37], di
    mov bx, ax
    mov word ptr [ecx + _sprite + 39], di
    {noimm8s} and edx, 0xffff
    mov eax, esi
    call ProcessSpriteTag_
    jmp init_at_0f13
init_at_0f09:
    movsx eax, si
    xor edx, edx
    call changespritestat_
init_at_0f13:
    inc esi
    add ecx, 0x2b
    {noimm8s} cmp esi, 0x1000
    jl init_at_0ebc
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} je init_at_048c
    movsx eax, word ptr [_initsect]
    xor edx, edx
    call insertsprite_
    mov edx, eax
    cwde
    imul eax, eax, 0x2b
    mov ebx, dword ptr [_initx]
    {noimm8s} mov ecx, 0xffff8000
    mov dword ptr [eax + _sprite], ebx
    mov word ptr [eax + _sprite + 12], cx
    mov ebx, dword ptr [_inity]
    mov dword ptr [eax + _sprite + 4], ebx
    mov ebx, dword ptr [_initz]
    mov dword ptr [eax + _sprite + 8], ebx
    mov ax, word ptr [_nNetStartSprites]
    movsx ebx, ax
    inc eax
    mov word ptr [ebx*2 + _nNetStartSprite], dx
    mov word ptr [_nNetStartSprites], ax
    {disp32} jmp init_at_048c
LoadObjects_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    call InitRun_
    call InitChan_
    call InitLink_
    call InitPoint_
    call InitSlide_
    call InitSwitch_
    call InitElev_
    call InitWallFace_
    call InitTimeSlot_
    call InitSectFlag_
    xor ecx, ecx
    jmp init_at_102b
init_at_0fc8:
    movsx eax, cx
    imul eax, eax, 0x25
    xor esi, esi
    mov dx, word ptr [eax + _sector + 33]
    mov word ptr [eax + _sector + 33], si
    mov bx, word ptr [eax + _sector + 31]
    mov word ptr [eax + _sector + 31], si
    {noimm8s} mov word ptr [eax + _sector + 35], 0xffff
    test dx, dx
    jne init_at_0fff
    test bx, bx
    je init_at_102a
init_at_0fff:
    call HeadRun_
    movsx esi, cx
    mov edi, eax
    imul eax, esi, 0x25
    inc edi
    mov word ptr [eax + _sector + 31], di
    mov word ptr [eax + _sector + 33], bx
    movsx eax, dx
    movsx edx, bx
    mov ebx, eax
    mov eax, esi
    call ProcessSectorTag_
init_at_102a:
    inc ecx
init_at_102b:
    cmp cx, word ptr [_numsectors]
    jl init_at_0fc8
    xor ecx, ecx
    jmp init_at_108b
init_at_1038:
    movsx eax, cx
    shl eax, 5
    {noimm8s} mov word ptr [eax + _wall + 30], 0xffff
    xor ebx, ebx
    mov si, word ptr [eax + _wall + 26]
    mov dx, word ptr [eax + _wall + 28]
    mov word ptr [eax + _wall + 26], bx
    test dx, dx
    jne init_at_1068
    test si, si
    je init_at_108a
init_at_1068:
    call HeadRun_
    mov edi, eax
    movsx eax, cx
    mov ebx, eax
    shl ebx, 5
    inc edi
    mov word ptr [ebx + _wall + 26], di
    movsx ebx, dx
    movsx edx, si
    call ProcessWallTag_
init_at_108a:
    inc ecx
init_at_108b:
    cmp cx, word ptr [_numwalls]
    jl init_at_1038
    call ExamineSprites_
    call PostProcess_
    call InitRa_
    call InitChunks_
    xor ecx, ecx
    jmp init_at_10bd
init_at_10ac:
    mov eax, ebx
    xor edx, edx
    call ChangeChannel_
    mov eax, ebx
    inc ecx
    call ReadyChannel_
init_at_10bd:
    movsx ebx, cx
    {noimm8s} cmp ebx, 0x1000
    jl init_at_10ac
    mov eax, dword ptr [_initx]
    mov dword ptr [_nCamerax], eax
    mov eax, dword ptr [_inity]
    mov dword ptr [_nCameray], eax
    mov eax, dword ptr [_initz]
    mov dword ptr [_nCameraz], eax
    {disp32} jmp init_at_048c
myloadconfig_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 695
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 698
    call fopen_
    mov esi, eax
    mov edi, eax
    test eax, eax
    jne init_at_114e
    {noimm8s} mov eax, 0xc8
    {noimm8s} mov ecx, 2
    {noimm8s} mov edx, 8
    xor ebx, ebx
    mov word ptr [_gFXVolume], ax
    mov word ptr [_nGamma], cx
    mov word ptr [_gMusicVolume], ax
    movsx eax, byte ptr [_nGamma]
    mov word ptr [_bFullScreen], bx
    call mysetbrightness_
    {noimm8s} mov eax, 0xffffffff
    mov dword ptr [_lMouseSens], edx
    {disp32} jmp init_at_048c
init_at_114e:
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 2
    mov ecx, eax
    {noimm8s} mov eax, OFFSET FLAT:_gFXVolume
    call fread_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, OFFSET FLAT:_gMusicVolume
    mov ecx, esi
    call fread_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, OFFSET FLAT:_screensize
    mov ecx, esi
    call fread_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, OFFSET FLAT:_bFullScreen
    mov ecx, esi
    call fread_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, OFFSET FLAT:_nGamma
    mov ecx, esi
    call fread_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 4
    {noimm8s} mov eax, OFFSET FLAT:_lMouseSens
    mov ecx, esi
    call fread_
    cmp word ptr [_bHiRes], 0
    je init_at_11ec
    mov bx, word ptr [_screensize]
    add ebx, ebx
    mov word ptr [_screensize], bx
init_at_11ec:
    mov ax, word ptr [_screensize]
    mov cx, word ptr [_nScreenWidth]
    cmp ax, cx
    jg init_at_1211
    mov eax, dword ptr [_xdim]
    movsx esi, word ptr [_screensize]
    sar eax, 2
    cmp esi, eax
    jge init_at_1218
init_at_1211:
    mov word ptr [_screensize], cx
init_at_1218:
    mov eax, edi
    call fclose_
    movsx eax, word ptr [_gFXVolume]
    {noimm8s} cmp eax, 0xff
    jle init_at_1236
    {noimm8s} mov word ptr [_gFXVolume], 0x7d
init_at_1236:
    movsx eax, word ptr [_gMusicVolume]
    {noimm8s} cmp eax, 0xff
    jle init_at_124d
    {noimm8s} mov word ptr [_gMusicVolume], 0x7d
init_at_124d:
    {noimm8s} mov eax, 1
    {disp32} jmp init_at_048c
mysaveconfig_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 706
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 698
    call fopen_
    mov edi, eax
    mov esi, eax
    test eax, eax
    jne init_at_1280
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp init_at_132d
init_at_1280:
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 2
    mov ecx, eax
    {noimm8s} mov eax, OFFSET FLAT:_gFXVolume
    call fwrite_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, OFFSET FLAT:_gMusicVolume
    mov ecx, edi
    call fwrite_
    mov ax, word ptr [_screensize]
    mov dx, word ptr [_bHiRes]
    mov dword ptr [esp], eax
    test dx, dx
    je init_at_12cc
    cwd
    {load} sub ax, dx
    sar ax, 1
    mov dword ptr [esp], eax
init_at_12cc:
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 2
    mov eax, esp
    mov ecx, esi
    call fwrite_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, OFFSET FLAT:_bFullScreen
    mov ecx, esi
    call fwrite_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, OFFSET FLAT:_nGamma
    mov ecx, esi
    call fwrite_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 4
    {noimm8s} mov eax, OFFSET FLAT:_lMouseSens
    mov ecx, esi
    call fwrite_
    mov eax, esi
    call fclose_
    {noimm8s} mov eax, 1
init_at_132d:
    add esp, 4
    {disp32} jmp init_at_048c
ps_module_end:
