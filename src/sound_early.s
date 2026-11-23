# Reconstructed sound.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
CreateDistTable_:
    push ebx
    push edx
    {noimm8s} mov eax, 0x104
    xor edx, edx
sound_at_0009:
    {noimm8s} cmp eax, 0xff00
    jle sound_at_001b
    {noimm8s} mov word ptr [edx + _nDistTable], 0xff
    jmp sound_at_002d
sound_at_001b:
    mov ebx, eax
    imul eax, eax
    sar ebx, 8
    mov word ptr [edx + _nDistTable], bx
    sar eax, 8
sound_at_002d:
    add edx, 2
    {noimm8s} cmp edx, 0x200
    jne sound_at_0009
    pop edx
    pop ebx
    ret
InitSoundInfo_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} mov ebx, 0x200
    {noimm8s} mov edx, 0xff
    {noimm8s} mov eax, OFFSET FLAT:_sActiveSound
    call memset_
    xor edi, edi
    xor esi, esi
sound_at_0058:
    mov edx, dword ptr [_dig]
    push edx
    mov word ptr [esi + _sActiveSound + 44], di
    add esi, 0x40
    call _AIL_allocate_sample_handle
    inc edi
    add esp, 4
    mov dword ptr [esi + _pMusicBuf + 44950], eax
    cmp edi, 8
    jl sound_at_0058
    mov ebx, dword ptr [_dig]
    push ebx
    mov dword ptr [_nActiveSounds], edi
    call _AIL_allocate_sample_handle
    add esp, 4
    mov dword ptr [_handle], eax
    {disp32} jmp sound_at_0804
InitFX_:
    push ebx
    push ecx
    push edx
    call _AIL_startup
    cmp word ptr [_bNoSound], 0
    je sound_at_00ba
    xor ecx, ecx
    mov dword ptr [_dig], ecx
    pop edx
    pop ecx
    pop ebx
    ret
sound_at_00ba:
    call CreateDistTable_
    push 1
    push 1
    call _AIL_set_preference
    add esp, 8
    push 0
    push 8
    call _AIL_set_preference
    add esp, 8
    push 1
    push 7
    call _AIL_set_preference
    add esp, 8
    call _AIL_install_DIG_INI
    mov dword ptr [_dig], eax
    test eax, eax
    jne sound_at_0102
    {noimm8s} push OFFSET FLAT:__nullarea + 3925
    call printf_
    add esp, 4
    pop edx
    pop ecx
    pop ebx
    ret
sound_at_0102:
    call InitSoundInfo_
    xor edx, edx
    {noimm8s} mov ebx, 0x1c2
    mov dword ptr [_nTotalSoundBytes], edx
    mov dword ptr [_nSoundCount], edx
    call LoadStaticSounds_
    mov word ptr [_nCreepyTimer], bx
    pop edx
    pop ecx
    pop ebx
    ret
UnInitFX_:
    push ebx
    push ecx
    push edx
    call _AIL_shutdown
    pop edx
    pop ecx
    pop ebx
    ret
InitMusic_:
    push ebx
    push ecx
    push edx
    cmp word ptr [_bNoSound], 0
    je sound_at_014f
    xor edx, edx
    mov dword ptr [_mdi], edx
    pop edx
    pop ecx
    pop ebx
    ret
sound_at_014f:
    call _AIL_install_MDI_INI
    mov dword ptr [_mdi], eax
    test eax, eax
    jne sound_at_0164
    {noimm8s} push OFFSET FLAT:__nullarea + 3957
    jmp sound_at_017b
sound_at_0164:
    push eax
    call _AIL_allocate_sequence_handle
    add esp, 4
    mov dword ptr [_S], eax
    test eax, eax
    jne sound_at_0183
    {noimm8s} push OFFSET FLAT:__nullarea + 3982
sound_at_017b:
    call printf_
    add esp, 4
sound_at_0183:
    pop edx
    pop ecx
    pop ebx
    ret
UnInitMusic_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_mdi], 0
    je sound_at_01a2
    mov ebx, dword ptr [_S]
    push ebx
    call _AIL_end_sequence
    add esp, 4
sound_at_01a2:
    pop edx
    pop ecx
    pop ebx
    ret
FadeSong_:
    push ebx
    push ecx
    push edx
    {noimm8s} push 0x3e8
    push 0
    mov edx, dword ptr [_S]
    push edx
    call _AIL_set_sequence_volume
    add esp, 0xc
    pop edx
    pop ecx
    pop ebx
    ret
LoadSong_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov edi, eax
    cmp dword ptr [_mdi], 0
    jne sound_at_01db
sound_at_01d4:
    xor eax, eax
    {disp32} jmp sound_at_0803
sound_at_01db:
    mov ebx, dword ptr [_S]
    push ebx
    call _AIL_end_sequence
    add esp, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 4001
    mov eax, edi
    call fopen_
    mov esi, eax
    test eax, eax
    jne sound_at_021d
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 4004
    {noimm8s} push OFFSET FLAT:_message_text
    {noimm8s} mov ebx, 0x3e8
    call sprintf_
    add esp, 0xc
    mov word ptr [_message_timer], bx
    jmp sound_at_01d4
sound_at_021d:
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 0xafc8
    mov ecx, eax
    {noimm8s} mov eax, OFFSET FLAT:_pMusicBuf
    call fread_
    {noimm8s} cmp eax, 0xafc8
    jne sound_at_0264
    {noimm8s} push OFFSET FLAT:__nullarea + 4036
    {noimm8s} push OFFSET FLAT:_message_text
    {noimm8s} mov edx, 0x3e8
    call sprintf_
    add esp, 8
    mov eax, esi
    mov word ptr [_message_timer], dx
    call fclose_
    {disp32} jmp sound_at_01d4
sound_at_0264:
    mov eax, esi
    call fclose_
    push 0
    {noimm8s} push OFFSET FLAT:_pMusicBuf
    mov ecx, dword ptr [_S]
    push ecx
    call _AIL_init_sequence
    add esp, 0xc
    mov esi, dword ptr [_S]
    push esi
    call _AIL_start_sequence
    add esp, 4
    push 0
    mov edi, dword ptr [_S]
    push edi
    call _AIL_set_sequence_loop_count
    add esp, 8
    movsx eax, word ptr [_gMusicVolume]
    push 0
    sar eax, 1
    push eax
    mov ebp, dword ptr [_S]
    push ebp
    call _AIL_set_sequence_volume
    {noimm8s} mov eax, 1
    add esp, 0xc
    {disp32} jmp sound_at_0803
LoadSound_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x24
    mov edi, eax
    cmp dword ptr [_dig], 0
    jne sound_at_02e1
    xor eax, eax
    {disp32} jmp sound_at_0454
sound_at_02e1:
    {noimm8s} mov ecx, OFFSET FLAT:_szSoundName
    xor ebp, ebp
    jmp sound_at_0307
sound_at_02ea:
    {noimm8s} mov ebx, 8
    mov edx, edi
    mov eax, ecx
    call strnicmp_
    test eax, eax
    jne sound_at_0303
    mov eax, ebp
    {disp32} jmp sound_at_0454
sound_at_0303:
    add ecx, 8
    inc ebp
sound_at_0307:
    cmp ebp, dword ptr [_nSoundCount]
    jl sound_at_02ea
    {noimm8s} cmp ebp, 0xc8
    jl sound_at_0324
    {noimm8s} push OFFSET FLAT:__nullarea + 4098
    call bail2dos_
    add esp, 4
sound_at_0324:
    mov eax, ebp
    {noimm8s} mov ebx, 8
    shl eax, 3
    mov edx, edi
    {noimm8s} add eax, OFFSET FLAT:_szSoundName
    call strncpy_
    {noimm8s} mov ebx, 8
    xor ah, ah
    mov edx, edi
    mov byte ptr [esp], ah
    mov eax, esp
    mov edi, esp
    call strncat_
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov eax, esp
    add eax, ecx
sound_at_035d:
    movsx ecx, byte ptr [eax]
    cmp ecx, 0x20
    jne sound_at_0371
    mov ecx, esp
    cmp eax, ecx
    je sound_at_0371
    mov byte ptr [eax], 0
    dec eax
    jmp sound_at_035d
sound_at_0371:
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 4151
    mov edi, esp
    {noimm8s} mov edx, 1
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
sound_at_0386:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je sound_at_039e
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne sound_at_0386
sound_at_039e:
    pop edi
    mov eax, esp
    call kopen4load_
    mov edi, ebp
    mov esi, eax
    shl edi, 2
    cmp eax, -1
    je sound_at_0422
    call kfilelength_
    {noimm8s} mov ebx, OFFSET FLAT:_SoundBuf
    mov ecx, eax
    mov dword ptr [esp + 0x20], eax
    add ebx, edi
    mov edx, eax
    mov eax, ebx
    call allocache_
    cmp dword ptr [edi + _SoundBuf], 0
    jne sound_at_03f1
    push ecx
    push ebx
    lea eax, [esp + 8]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 4156
    call printf_
    add esp, 0x10
    xor eax, eax
    call exit_
sound_at_03f1:
    mov ebx, dword ptr [esp + 0x20]
    mov eax, esi
    mov edx, dword ptr [ebp*4 + _SoundBuf]
    call kread_
    cmp eax, dword ptr [esp + 0x20]
    je sound_at_043e
    mov eax, esp
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 4203
    call printf_
    add esp, 8
    xor eax, eax
    call exit_
    jmp sound_at_043e
sound_at_0422:
    mov eax, esp
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 4224
    xor ecx, ecx
    call bail2dos_
    add esp, 8
    mov eax, esi
    mov dword ptr [edi + _SoundBuf], ecx
    jmp sound_at_0454
sound_at_043e:
    mov eax, esi
    call kclose_
    mov ebx, dword ptr [_nSoundCount]
    inc ebx
    mov eax, ebp
    mov dword ptr [_nSoundCount], ebx
sound_at_0454:
    add esp, 0x24
    {disp32} jmp sound_at_0803
FreeSounds_:
    push ebx
    push edx
    xor edx, edx
    jmp sound_at_046f
sound_at_0462:
    mov eax, dword ptr [eax*4 + _SoundBuf]
    call _nfree_
    inc edx
sound_at_046f:
    mov ebx, dword ptr [_nSoundCount]
    movsx eax, dx
    cmp eax, ebx
    jl sound_at_0462
    pop edx
    pop ebx
    ret
LoadStaticSounds_:
    push ebx
    push ecx
    push edx
    push esi
    cmp dword ptr [_dig], 0
    je sound_at_04ca
    xor ecx, ecx
    xor edx, edx
    xor ebx, ebx
sound_at_0492:
    mov eax, dword ptr [ebx + _SoundFiles]
    call LoadSound_
    mov word ptr [edx + _StaticSound], ax
    test ax, ax
    jge sound_at_04be
    mov esi, dword ptr [ebx + _SoundFiles]
    push esi
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 4252
    call bail2dos_
    add esp, 0xc
sound_at_04be:
    add edx, 2
    inc ecx
    add ebx, 4
    cmp ecx, 0x4c
    jl sound_at_0492
sound_at_04ca:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
GetSpriteSoundPitch_:
    push ecx
    test ax, ax
    jl sound_at_04f9
    cwde
    mov ax, word ptr [eax*2 + _SectFlag]
    movsx ecx, word ptr [_nLocalSectFlags]
    {noimm8s} and eax, 0xffff
    xor eax, ecx
    test ah, 0x20
    je sound_at_04f9
    sar dword ptr [edx], 1
    {noimm8s} sub dword ptr [ebx], 0x4b0
sound_at_04f9:
    pop ecx
    ret
CheckAmbience_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov esi, eax
    movsx ebp, ax
    {disp8} lea ebx, [ebp + ebp]
    movsx eax, word ptr [ebx + _SectSound]
    cmp eax, -1
    {disp32} je sound_at_05bc
    mov di, word ptr [ebx + _SectSoundSect]
    movsx edx, di
    mov ecx, edx
    shl ecx, 3
    add ecx, edx
    shl ecx, 2
    add ecx, edx
    xor eax, eax
    mov ax, word ptr [ecx + _sector]
    {noimm8s} mov edx, OFFSET FLAT:_wall
    shl eax, 5
    add edx, eax
    mov ax, word ptr [_nAmbientChannel]
    test ax, ax
    jge sound_at_0575
    push ebp
    mov ecx, dword ptr [ecx + _sector + 16]
    mov ax, word ptr [ebx + _SectSound]
    mov esi, dword ptr [edx + 4]
    or ah, 0x40
    mov edx, dword ptr [edx]
    {noimm8s} and eax, 0xffff
    mov ebx, esi
    call PlayFXAtXYZ_
    {disp32} jmp sound_at_0803
sound_at_0575:
    cwde
    shl eax, 6
    {noimm8s} add eax, OFFSET FLAT:_sActiveSound
    cmp si, di
    jne sound_at_05a9
    movsx edx, word ptr [_PlayerList + 6]
    imul edx, edx, 0x2b
    {noimm8s} add edx, OFFSET FLAT:_sprite
    mov ebx, dword ptr [edx]
    mov dword ptr [eax + 0x1e], ebx
    mov ebx, dword ptr [edx + 4]
    mov dword ptr [eax + 0x22], ebx
    mov edx, dword ptr [edx + 8]
sound_at_05a1:
    mov dword ptr [eax + 0x26], edx
    {disp32} jmp sound_at_0803
sound_at_05a9:
    mov ebx, dword ptr [edx]
    mov dword ptr [eax + 0x1e], ebx
    mov edx, dword ptr [edx + 4]
    mov dword ptr [eax + 0x22], edx
    mov edx, dword ptr [ecx + _sector + 16]
    jmp sound_at_05a1
sound_at_05bc:
    movsx eax, word ptr [_nAmbientChannel]
    cmp eax, -1
    {disp32} je sound_at_0803
    shl eax, 6
    mov edx, dword ptr [eax + _sActiveSound + 14]
    push edx
    call _AIL_end_sample
    {noimm8s} mov edx, 0xffffffff
    add esp, 4
    mov word ptr [_nAmbientChannel], dx
    {disp32} jmp sound_at_0803
GetDistFromDXDY_:
    imul eax, eax
    imul edx, edx
    add edx, eax
    mov eax, edx
    sar eax, 3
    sar edx, 5
    sub eax, edx
    ret
MuteSounds_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    cmp dword ptr [_dig], 0
    {disp32} je sound_at_0804
    {noimm8s} mov esi, OFFSET FLAT:_sActiveSound
    {noimm8s} mov edi, 1
    add esi, 0x40
sound_at_0621:
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne sound_at_0640
    push 0
    mov ecx, dword ptr [esi + 0xe]
    push ecx
    call _AIL_set_sample_volume
    add esp, 8
sound_at_0640:
    inc edi
    add esi, 0x40
    cmp edi, 8
    jl sound_at_0621
    {disp32} jmp sound_at_0804
SetChanPan_:
    push ebx
    push ecx
    shl eax, 6
    push edx
    mov edx, dword ptr [eax + _sActiveSound + 14]
    push edx
    call _AIL_set_sample_pan
    add esp, 8
    pop ecx
    pop ebx
    ret
SoundBigEntrance_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    xor edi, edi
    call StopAllSounds_
    mov eax, edi
    shl eax, 9
    {noimm8s} {load} sub eax, 0x4b0
    {noimm8s} mov esi, OFFSET FLAT:_sActiveSound
    mov word ptr [esp], ax
sound_at_068a:
    mov edx, dword ptr [esi + 0xe]
    push edx
    call _AIL_init_sample
    add esp, 4
    movsx eax, word ptr [esp]
    mov dword ptr [esi + 0x16], eax
    {noimm8s} add eax, 0x2af8
    push eax
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    call _AIL_set_sample_playback_rate
    add esp, 8
    push -1
    mov ecx, dword ptr [_SoundBuf + 48]
    push ecx
    mov ebp, dword ptr [esi + 0xe]
    push ebp
    call _AIL_set_sample_file
    add esp, 0xc
    {noimm8s} push 0xc8
    mov eax, dword ptr [esi + 0xe]
    push eax
    call _AIL_set_sample_volume
    mov eax, edi
    and eax, 1
    imul eax, eax, 0x7f
    {noimm8s} mov edx, 0x3f
    add esp, 8
    sub edx, eax
    push edx
    mov edx, dword ptr [esi + 0xe]
    push edx
    call _AIL_set_sample_pan
    add esp, 8
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    call _AIL_start_sample
    add esp, 4
    mov ah, byte ptr [esp + 1]
    add esi, 0x40
    add ah, 2
    inc edi
    mov byte ptr [esp + 1], ah
    cmp edi, 4
    {disp32} jl sound_at_068a
    {disp32} jmp sound_at_0800
StartSwirly_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} mov esi, OFFSET FLAT:_sActiveSound
    shl eax, 6
    add esi, eax
    mov ah, byte ptr [esi + 7]
    mov edx, dword ptr [esi + 0xe]
    and ah, 7
    push edx
    mov byte ptr [esi + 7], ah
    call _AIL_init_sample
    add esp, 4
    {noimm8s} mov eax, 9
    call RandomSize_
    mov di, word ptr [_nNextFreq]
    sub edi, eax
    movsx eax, di
    mov dword ptr [esi + 0x16], eax
    {noimm8s} mov eax, 0xa
    call RandomSize_
    mov edx, eax
    shl eax, 2
    sub eax, edx
    {noimm8s} mov edx, 0x61a8
    add eax, eax
    sub edx, eax
    mov dword ptr [_nNextFreq], edx
    {noimm8s} cmp edx, 0x7d00
    jle sound_at_078a
    {noimm8s} mov dword ptr [_nNextFreq], 0x7d00
sound_at_078a:
    movsx eax, word ptr [_StaticSound + 134]
    push -1
    mov ebp, dword ptr [eax*4 + _SoundBuf]
    push ebp
    mov eax, dword ptr [esi + 0xe]
    push eax
    call _AIL_set_sample_file
    movsx eax, word ptr [_nSwirlyFrames]
    inc eax
    add esp, 0xc
    {noimm8s} cmp eax, 0xdc
    jl sound_at_07bb
    {noimm8s} mov eax, 0xdc
sound_at_07bb:
    push eax
    mov edx, dword ptr [esi + 0xe]
    push edx
    call _AIL_set_sample_volume
    add esp, 8
    movsx eax, di
    push eax
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    call _AIL_set_sample_playback_rate
    add esp, 8
    push 1
    mov ecx, dword ptr [esi + 0xe]
    push ecx
    call _AIL_set_sample_loop_count
    add esp, 8
    movsx eax, word ptr [esi + 6]
    push eax
    mov edi, dword ptr [esi + 0xe]
    push edi
    call _AIL_set_sample_pan
    add esp, 8
    mov ebp, dword ptr [esi + 0xe]
    push ebp
sound_at_07fb:
    call _AIL_start_sample
sound_at_0800:
    add esp, 4
sound_at_0803:
    pop ebp
sound_at_0804:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
StartSwirlies_:
    push edx
    {noimm8s} mov edx, 0x4a38
    call StopAllSounds_
    mov dword ptr [_nNextFreq], edx
    xor edx, edx
    mov word ptr [_nSwirlyFrames], dx
    {noimm8s} mov edx, 1
sound_at_0829:
    mov eax, edx
    inc edx
    call StartSwirly_
    cmp edx, 4
    jle sound_at_0829
    pop edx
    ret
UpdateSwirlies_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov dx, word ptr [_nSwirlyFrames]
    {noimm8s} mov edi, 1
    inc edx
    {noimm8s} mov esi, OFFSET FLAT:_sActiveSound
    mov word ptr [_nSwirlyFrames], dx
    {noimm8s} mov edx, 5
    add esi, 0x40
    mov dword ptr [esp], edx
sound_at_0865:
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    mov ebp, esi
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    je sound_at_087f
    mov eax, edi
    call StartSwirly_
sound_at_087f:
    mov cl, byte ptr [esp]
    mov eax, dword ptr [_totalclock]
    shl eax, cl
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 8
    add eax, 0x40
    push eax
    mov ecx, dword ptr [ebp + 0xe]
    push ecx
    mov word ptr [ebp + 6], ax
    call _AIL_set_sample_pan
    add esp, 8
    mov ebp, dword ptr [esp]
    add esi, 0x40
    inc ebp
    inc edi
    mov dword ptr [esp], ebp
    cmp edi, 4
    jle sound_at_0865
    {disp32} jmp sound_at_0800
UpdateSounds_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x24
    cmp dword ptr [_dig], 0
    {disp32} je sound_at_0454
    cmp word ptr [_nFreeze], 0
    {disp32} jne sound_at_0454
    mov eax, dword ptr [_nLocalPlayer]
    movsx eax, word ptr [eax*2 + _nPlayerViewSect]
    mov ax, word ptr [eax*2 + _SectFlag]
    mov word ptr [_nLocalSectFlags], ax
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 6]
    imul eax, eax, 0x2b
    xor ebx, ebx
    {noimm8s} mov edx, OFFSET FLAT:_sprite
    mov word ptr [_nSoundsPlaying], bx
    add edx, eax
    movsx eax, word ptr [_nSnakeCam]
    mov dword ptr [esp + 0xc], edx
    cmp eax, -1
    jle sound_at_095a
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:_SnakeList
    movsx eax, word ptr [eax + 2]
    imul eax, eax, 0x2b
    {noimm8s} add eax, OFFSET FLAT:_sprite
    mov edx, dword ptr [eax]
    mov dword ptr [esp + 0x14], edx
    mov edx, dword ptr [eax + 4]
    mov ax, word ptr [eax + 0x17]
    mov dword ptr [esp + 0x10], edx
    jmp sound_at_0972
sound_at_095a:
    mov eax, dword ptr [_initx]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [_inity]
    mov dword ptr [esp + 0x10], eax
    mov ax, word ptr [_inita]
sound_at_0972:
    mov dword ptr [esp + 0x18], eax
    {noimm8s} mov esi, OFFSET FLAT:_sActiveSound
    {noimm8s} mov ebp, 1
    {disp32} jmp sound_at_0b53
sound_at_0985:
    mov eax, dword ptr [esi + 0xe]
    push eax
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    {disp32} jne sound_at_0b52
    mov ax, word ptr [esi]
    mov dword ptr [esp + 0x20], eax
    test ax, ax
    jge sound_at_09ba
    mov ecx, dword ptr [esp + 0x14]
    mov edi, dword ptr [esi + 0x1e]
    mov eax, dword ptr [esi + 0x22]
    sub ecx, edi
    mov edi, dword ptr [esp + 0x10]
    sub edi, eax
    jmp sound_at_09da
sound_at_09ba:
    movsx edi, ax
    imul edi, edi, 0x2b
    mov ecx, dword ptr [esp + 0x14]
    mov eax, dword ptr [esp + 0x10]
    mov edx, dword ptr [edi + _sprite]
    mov ebx, dword ptr [edi + _sprite + 4]
    mov edi, eax
    sub ecx, edx
    sub edi, ebx
sound_at_09da:
    sar ecx, 8
    sar edi, 8
    mov eax, ecx
    or eax, edi
    jne sound_at_09ea
    xor eax, eax
    jmp sound_at_0a0a
sound_at_09ea:
    movsx eax, word ptr [esp + 0x18]
    mov edx, edi
    mov dword ptr [esp + 8], eax
    mov eax, ecx
    {noimm8s} mov ebx, 0x400
    call GetMyAngle_
    mov edx, dword ptr [esp + 8]
    call AngleDelta_
sound_at_0a0a:
    mov dword ptr [esp + 0x1c], eax
    mov edx, edi
    mov eax, ecx
    call GetDistFromDXDY_
    {noimm8s} cmp eax, 0xff
    jl sound_at_0a4a
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    call _AIL_end_sample
    mov ax, word ptr [esi + 0xa]
    xor al, al
    and ah, 0x40
    cwde
    add esp, 4
    test eax, eax
    {disp32} je sound_at_0454
    {noimm8s} mov word ptr [_nAmbientChannel], 0xffff
    {disp32} jmp sound_at_0454
sound_at_0a4a:
    add eax, eax
    {noimm8s} and eax, 0x7ff
    movsx edx, word ptr [eax*2 + _sintable]
    movsx eax, word ptr [_gFXVolume]
    sar edx, 6
    add eax, 0xa
    sub eax, edx
    mov dword ptr [esp + 4], eax
    test eax, eax
    jge sound_at_0a78
    xor edi, edi
    mov dword ptr [esp + 4], edi
    jmp sound_at_0a87
sound_at_0a78:
    {noimm8s} cmp eax, 0xff
    jle sound_at_0a87
    {noimm8s} mov dword ptr [esp + 4], 0xff
sound_at_0a87:
    mov eax, dword ptr [esi + 0x16]
    mov edx, dword ptr [esp + 0x20]
    mov dword ptr [esp], eax
    test dx, dx
    jl sound_at_0abd
    cmp dx, word ptr [_nLocalSpr]
    jne sound_at_0aae
    mov eax, dword ptr [_nLocalPlayer]
    mov ax, word ptr [eax*2 + _nPlayerViewSect]
    jmp sound_at_0ac1
sound_at_0aae:
    movsx eax, dx
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 33]
    jmp sound_at_0ac1
sound_at_0abd:
    mov ax, word ptr [esi + 0x2a]
sound_at_0ac1:
    mov ebx, esp
    lea edx, [esp + 4]
    cwde
    call GetSpriteSoundPitch_
    mov eax, dword ptr [esp]
    cmp eax, dword ptr [esi + 0x12]
    je sound_at_0ad8
    mov dword ptr [esi + 0x12], eax
sound_at_0ad8:
    mov ebx, dword ptr [esp + 4]
    movsx eax, word ptr [esi + 4]
    cmp eax, ebx
    jne sound_at_0aee
    mov eax, dword ptr [esp + 0x1c]
    cmp ax, word ptr [esi + 6]
    je sound_at_0b52
sound_at_0aee:
    movsx eax, word ptr [esp + 0x1c]
    {noimm8s} add eax, 0x3ff
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 8
    lea edi, [eax + 0x3f]
    mov eax, dword ptr [esp + 4]
    sar eax, 1
    push eax
    mov ecx, dword ptr [esi + 0xe]
    push ecx
    call _AIL_set_sample_volume
    add esp, 8
    push edi
    mov edi, dword ptr [esi + 0xe]
    push edi
    call _AIL_set_sample_pan
    add esp, 8
    cmp dword ptr [esp], 0
    jge sound_at_0b42
    {noimm8s} push 0x1b58
    mov edx, dword ptr [esi + 0xe]
    push edx
    call _AIL_set_sample_playback_rate
    add esp, 8
sound_at_0b42:
    mov eax, dword ptr [esp + 4]
    mov word ptr [esi + 4], ax
    mov eax, dword ptr [esp + 0x1c]
    mov word ptr [esi + 6], ax
sound_at_0b52:
    inc ebp
sound_at_0b53:
    add esi, 0x40
    cmp ebp, 8
    {disp32} jl sound_at_0985
    cmp word ptr [_nFreeze], 0
    {disp32} jne sound_at_0454
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    {disp32} je sound_at_0454
    mov si, word ptr [_nCreepyTimer]
    dec esi
    mov word ptr [_nCreepyTimer], si
    test si, si
    {disp32} jg sound_at_0454
    cmp word ptr [_nCreaturesLeft], 0
    {disp32} jle sound_at_0c4a
    mov eax, dword ptr [_nLocalPlayer]
    movsx eax, word ptr [eax*2 + _nPlayerViewSect]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    {disp32} jne sound_at_0c4a
    mov ax, word ptr [_SeqOffsets + 130]
    movsx ebx, ax
    mov eax, dword ptr [_totalmoves]
    mov edx, eax
    movsx ecx, word ptr [ebx*2 + _SeqSize]
    sar edx, 0x1f
    idiv ecx
    mov eax, ebx
    call GetFrameSound_
    mov edx, dword ptr [_totalmoves]
    mov esi, eax
    add edx, 0x20
    mov ah, byte ptr [_totalmoves]
    and edx, 0x1f
    test ah, 1
    je sound_at_0c07
    neg edx
sound_at_0c07:
    mov eax, dword ptr [_totalmoves]
    add eax, 0x20
    mov bl, byte ptr [_totalmoves]
    and eax, 0x3f
    test bl, 2
    je sound_at_0c1f
    neg eax
sound_at_0c1f:
    mov ebx, dword ptr [esp + 0xc]
    movsx ebx, word ptr [ebx + 0x21]
    push ebx
    mov ebx, dword ptr [esp + 0x10]
    mov ebx, dword ptr [ebx + 4]
    mov ecx, dword ptr [esp + 0x10]
    add ebx, eax
    mov eax, dword ptr [esp + 0x10]
    mov ecx, dword ptr [ecx + 8]
    mov edi, dword ptr [eax]
    xor eax, eax
    add edx, edi
    mov ax, si
    call PlayFXAtXYZ_
sound_at_0c4a:
    {noimm8s} mov word ptr [_nCreepyTimer], 0x1c2
    {disp32} jmp sound_at_0454
LocalSoundPlaying_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_dig], 0
    je sound_at_0c8b
    movsx eax, word ptr [_nLocalChan]
    shl eax, 6
    mov ebx, dword ptr [eax + _sActiveSound + 14]
    push ebx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne sound_at_0c8b
    {noimm8s} mov eax, 1
    pop edx
    pop ecx
    pop ebx
    ret
sound_at_0c8b:
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
GetLocalSound_:
    call LocalSoundPlaying_
    test ax, ax
    jne sound_at_0ca1
    {noimm8s} mov eax, 0xffffffff
    ret
sound_at_0ca1:
    movsx eax, word ptr [_nLocalChan]
    shl eax, 6
    mov ax, word ptr [eax + _sActiveSound + 2]
    and ah, 1
    ret
UpdateLocalSound_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_dig], 0
    je sound_at_0ce5
    movsx eax, word ptr [_gFXVolume]
    sar eax, 1
    push eax
    movsx eax, word ptr [_nLocalChan]
    shl eax, 6
    mov ebx, dword ptr [eax + _sActiveSound + 14]
    push ebx
    call _AIL_set_sample_volume
    add esp, 8
sound_at_0ce5:
    pop edx
    pop ecx
    pop ebx
    ret
StopLocalSound_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_dig], 0
    je sound_at_0d18
    call LocalSoundPlaying_
    test ax, ax
    je sound_at_0d18
    movsx eax, word ptr [_nLocalChan]
    shl eax, 6
    mov ebx, dword ptr [eax + _sActiveSound + 14]
    push ebx
    call _AIL_end_sample
    add esp, 4
sound_at_0d18:
    pop edx
    pop ecx
    pop ebx
    ret
SetLocalChan_:
    mov word ptr [_nLocalChan], ax
    ret
PlaySound_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov esi, eax
    cmp dword ptr [_dig], 0
    {disp32} je sound_at_0803
    mov ebx, dword ptr [_handle]
    push ebx
    call _AIL_init_sample
    add esp, 4
    push -1
    {noimm8s} and esi, 0xffff
    mov ecx, dword ptr [esi*4 + _SoundBuf]
    push ecx
    mov edi, dword ptr [_handle]
    push edi
    call _AIL_set_sample_file
    movsx eax, word ptr [_gFXVolume]
    add esp, 0xc
    sar eax, 1
    push eax
    mov ebp, dword ptr [_handle]
    push ebp
    call _AIL_set_sample_volume
    mov esi, dword ptr [esi*4 + _SoundBuf]
    movsx eax, byte ptr [esi + 0x1a]
    add esp, 8
    cmp eax, 6
    jne sound_at_0d9f
    push 0
    mov eax, dword ptr [_handle]
    push eax
    call _AIL_set_sample_loop_count
    add esp, 8
sound_at_0d9f:
    mov edx, dword ptr [_handle]
    push edx
    {disp32} jmp sound_at_07fb
PlayLocalSound_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    push eax
    mov edi, edx
    cmp dword ptr [_dig], 0
    {disp32} je sound_at_0e71
    movsx esi, word ptr [_nLocalChan]
    shl esi, 6
    {noimm8s} add esi, OFFSET FLAT:_sActiveSound
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    call _AIL_init_sample
    add esp, 4
    xor eax, eax
    mov ax, word ptr [esp]
    push -1
    mov ecx, dword ptr [eax*4 + _SoundBuf]
    push ecx
    mov ebp, dword ptr [esi + 0xe]
    push ebp
    call _AIL_set_sample_file
    movsx eax, word ptr [_gFXVolume]
    add esp, 0xc
    sar eax, 1
    push eax
    mov eax, dword ptr [esi + 0xe]
    push eax
    call _AIL_set_sample_volume
    add esp, 8
    test di, di
    je sound_at_0e31
    mov edx, dword ptr [esi + 0xe]
    push edx
    call _AIL_sample_playback_rate
    add edi, eax
    add esp, 4
    movsx eax, di
    push eax
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    call _AIL_set_sample_playback_rate
    add esp, 8
sound_at_0e31:
    xor eax, eax
    mov ax, word ptr [esp]
    mov eax, dword ptr [eax*4 + _SoundBuf]
    mov al, byte ptr [eax + 0x1a]
    movsx eax, al
    cmp eax, 6
    jne sound_at_0e57
    push 0
    mov ecx, dword ptr [esi + 0xe]
    push ecx
    call _AIL_set_sample_loop_count
    add esp, 8
sound_at_0e57:
    mov edi, dword ptr [esi + 0xe]
    push edi
    call _AIL_start_sample
    add esp, 4
    mov eax, dword ptr [esp]
    mov word ptr [esi + 2], ax
    xor eax, eax
    call SetLocalChan_
sound_at_0e71:
    add esp, 4
sound_at_0e74:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
PlayTitleSound_:
    push edx
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 20]
    jmp sound_at_0e95
PlayLogoSound_:
    push edx
    xor eax, eax
    {noimm8s} mov edx, 0x1b58
sound_at_0e8f:
    mov ax, word ptr [_StaticSound + 56]
sound_at_0e95:
    call PlayLocalSound_
    pop edx
    ret
PlayGameOverSound_:
    push edx
    xor eax, eax
    xor edx, edx
    jmp sound_at_0e8f
sound_at_0ea3:
    mov eax, edx
    xor al, dl
    and ah, 0x20
    mov dword ptr [esp + 0x24], eax
    and byte ptr [esp + 1], 0xf
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    mov ecx, edx
    xor cl, dl
    mov edx, dword ptr [eax + _sprite]
    mov dword ptr [_soundx], edx
    mov edx, dword ptr [eax + _sprite + 4]
    and ch, 0x40
    mov dword ptr [_soundy], edx
    mov edx, dword ptr [eax + _sprite + 8]
    movsx eax, word ptr [eax + _sprite + 33]
    mov dword ptr [_soundz], edx
    mov dword ptr [_soundsect], eax
sound_at_0ef1:
    mov edi, dword ptr [_initx]
    mov eax, dword ptr [_inity]
    mov esi, dword ptr [_soundy]
    mov ebx, dword ptr [_soundx]
    sub eax, esi
    sub edi, ebx
    mov esi, eax
    sar edi, 8
    sar esi, 8
    mov eax, edi
    or eax, esi
    jne sound_at_0f1e
    xor eax, eax
    jmp sound_at_0f3a
sound_at_0f1e:
    {noimm8s} mov ebx, 0x400
    mov edx, esi
    mov eax, edi
    movsx ebp, word ptr [_inita]
    call GetMyAngle_
    mov edx, ebp
    call AngleDelta_
sound_at_0f3a:
    mov dword ptr [esp + 0x28], eax
    mov edx, esi
    mov eax, edi
    call GetDistFromDXDY_
    {noimm8s} cmp eax, 0xff
    jl sound_at_0f65
sound_at_0f4e:
    movsx eax, word ptr [esp]
    cmp eax, -1
    {disp32} jle sound_at_1307
    call StopSpriteSound_
    {disp32} jmp sound_at_1307
sound_at_0f65:
    cmp word ptr [esp + 0x24], 0
    jne sound_at_0f9f
    lea edx, [eax + eax]
    {noimm8s} and edx, 0x7ff
    movsx eax, word ptr [_gFXVolume]
    movsx edx, word ptr [edx*2 + _sintable]
    add eax, 0xa
    sar edx, 6
    sub eax, edx
    sub eax, 0xa
    mov dword ptr [esp + 0x10], eax
    test eax, eax
    jle sound_at_0f4e
    {noimm8s} cmp eax, 0xff
    jle sound_at_0fa7
sound_at_0f9f:
    {noimm8s} mov dword ptr [esp + 0x10], 0xff
sound_at_0fa7:
    mov eax, dword ptr [esp + 4]
    xor al, al
    and ah, 0xfe
    mov dword ptr [esp + 0x34], eax
    mov eax, dword ptr [esp + 4]
    xor al, al
    and ah, 0x20
    mov dword ptr [esp + 0x3c], eax
    mov eax, dword ptr [esp + 4]
    xor al, al
    and ah, 0x10
    mov dword ptr [esp + 0x38], eax
    mov eax, dword ptr [esp + 4]
    xor al, al
    and ah, 0x40
    mov dword ptr [esp + 0x2c], eax
    mov eax, dword ptr [esp + 4]
    xor al, al
    and ah, 0xe
    mov dl, byte ptr [esp + 5]
    {noimm8s} mov ebx, 0x7fffffff
    {noimm8s} and eax, 0xffff
    xor esi, esi
    xor edi, edi
    sar eax, 9
    and dl, 1
    mov dword ptr [esp + 0x14], ebx
    mov dword ptr [esp + 0x18], esi
    mov dword ptr [esp + 8], esi
    mov ebx, dword ptr [esp + 0x38]
    mov dword ptr [esp + 0x30], eax
    mov byte ptr [esp + 5], dl
    test bx, bx
    jne sound_at_1021
    cmp word ptr [esp + 0x2c], 0
    je sound_at_102b
sound_at_1021:
    {noimm8s} mov dword ptr [esp + 0x20], 0x3e8
    jmp sound_at_1049
sound_at_102b:
    movsx eax, word ptr [esp]
    cmp eax, -1
    je sound_at_1043
    test cx, cx
    je sound_at_1043
    {noimm8s} mov dword ptr [esp + 0x20], 0x7d0
    jmp sound_at_1049
sound_at_1043:
    xor eax, eax
    mov dword ptr [esp + 0x20], eax
sound_at_1049:
    {noimm8s} mov esi, OFFSET FLAT:_sActiveSound
    {noimm8s} mov ebp, 1
    {disp32} jmp sound_at_10ef
sound_at_1058:
    mov eax, dword ptr [esi + 0xe]
    push eax
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    je sound_at_1070
    mov edi, esi
    {disp32} jmp sound_at_10ee
sound_at_1070:
    mov eax, dword ptr [esp + 0x20]
    mov cx, word ptr [esi + 0xc]
    cmp ax, cx
    {disp32} jl sound_at_10ee
    mov edx, dword ptr [esp + 0x14]
    cmp edx, dword ptr [esi + 0x1a]
    jle sound_at_109c
    cmp cx, word ptr [esp + 0x20]
    jg sound_at_109c
    mov eax, dword ptr [esi + 0x1a]
    mov dword ptr [esp + 0x18], esi
    mov dword ptr [esp + 0x14], eax
sound_at_109c:
    cmp word ptr [esp + 0x38], 0
    jne sound_at_10ee
    mov ecx, dword ptr [esp + 4]
    cmp cx, word ptr [esi + 2]
    jne sound_at_10d2
    cmp word ptr [esp + 0x3c], 0
    jne sound_at_10c2
    mov eax, dword ptr [esp]
    cmp ax, word ptr [esi]
    {disp32} je sound_at_1307
sound_at_10c2:
    mov eax, dword ptr [esp + 0x20]
    cmp ax, word ptr [esi + 0xc]
    jl sound_at_10ee
    mov dword ptr [esp + 8], esi
    jmp sound_at_10ee
sound_at_10d2:
    mov eax, dword ptr [esp]
    cmp ax, word ptr [esi]
    jne sound_at_10ee
    cmp word ptr [esp + 0x3c], 0
    jne sound_at_10ea
    mov eax, ecx
    cmp ax, word ptr [esi + 2]
    je sound_at_10ee
sound_at_10ea:
    mov edi, esi
    jmp sound_at_10fb
sound_at_10ee:
    inc ebp
sound_at_10ef:
    add esi, 0x40
    cmp ebp, 8
    {disp32} jl sound_at_1058
sound_at_10fb:
    test edi, edi
    jne sound_at_1119
    mov ebx, dword ptr [esp + 8]
    test ebx, ebx
    je sound_at_110b
    mov edi, ebx
    jmp sound_at_1119
sound_at_110b:
    mov ecx, dword ptr [esp + 0x18]
    test ecx, ecx
    {disp32} je sound_at_1307
    mov edi, ecx
sound_at_1119:
    mov esi, dword ptr [edi + 0xe]
    push esi
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne sound_at_114f
    mov ebp, dword ptr [edi + 0xe]
    push ebp
    call _AIL_end_sample
    mov si, word ptr [_nAmbientChannel]
    mov ax, word ptr [edi + 0x2c]
    add esp, 4
    cmp ax, si
    jne sound_at_114f
    {noimm8s} mov word ptr [_nAmbientChannel], 0xffff
sound_at_114f:
    mov edx, dword ptr [esp + 0x30]
    test dx, dx
    je sound_at_1172
    {noimm8s} mov eax, 1
    movsx ecx, dx
    shl eax, cl
    mov edx, dword ptr [_totalmoves]
    dec eax
    and eax, edx
    neg eax
    shl eax, 4
    jmp sound_at_1174
sound_at_1172:
    xor eax, eax
sound_at_1174:
    mov dword ptr [esp + 0xc], eax
    test edi, edi
    {disp32} je sound_at_1307
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [edi + 0x16], eax
    mov eax, dword ptr [esp + 0x10]
    mov ebx, dword ptr [esp]
    mov word ptr [edi + 8], ax
    test bx, bx
    jge sound_at_11b1
    mov eax, dword ptr [_soundx]
    mov dword ptr [edi + 0x1e], eax
    mov eax, dword ptr [_soundy]
    mov dword ptr [edi + 0x22], eax
    mov ax, word ptr [_soundsect]
    mov word ptr [edi + 0x2a], ax
sound_at_11b1:
    lea ebx, [esp + 0xc]
    lea edx, [esp + 0x10]
    movsx eax, word ptr [_soundsect]
    call GetSpriteSoundPitch_
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [edi + 0x12], eax
    mov eax, dword ptr [esp + 0x10]
    mov word ptr [edi + 4], ax
    mov eax, dword ptr [esp + 0x28]
    mov word ptr [edi + 6], ax
    mov eax, dword ptr [esp]
    mov word ptr [edi], ax
    mov eax, dword ptr [esp + 4]
    mov word ptr [edi + 2], ax
    mov eax, dword ptr [_totalclock]
    mov dword ptr [edi + 0x1a], eax
    mov eax, dword ptr [esp + 0x20]
    mov word ptr [edi + 0xc], ax
    mov eax, dword ptr [esp + 0x34]
    mov word ptr [edi + 0xa], ax
    movsx eax, word ptr [esp + 0x28]
    {noimm8s} add eax, 0x3ff
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [edi + 0xe]
    sar eax, 8
    push ebx
    add eax, 0x3f
    xor esi, esi
    mov dword ptr [esp + 0x20], eax
    call _AIL_init_sample
    add esp, 4
    mov si, word ptr [esp + 4]
    push -1
    mov ecx, dword ptr [esi*4 + _SoundBuf]
    push ecx
    mov ebp, dword ptr [edi + 0xe]
    push ebp
    call _AIL_set_sample_file
    add esp, 0xc
    movsx eax, word ptr [esp + 0x1c]
    push eax
    mov eax, dword ptr [edi + 0xe]
    push eax
    call _AIL_set_sample_pan
    add esp, 8
    mov eax, dword ptr [esp + 0x10]
    sar eax, 1
    push eax
    mov edx, dword ptr [edi + 0xe]
    push edx
    call _AIL_set_sample_volume
    mov eax, dword ptr [esi*4 + _SoundBuf]
    movsx eax, byte ptr [eax + 0x1a]
    add esp, 8
    cmp eax, 6
    jne sound_at_128f
    push 0
    mov ebx, dword ptr [edi + 0xe]
    push ebx
    call _AIL_set_sample_loop_count
    add esp, 8
sound_at_128f:
    cmp dword ptr [esp + 0xc], 0
    je sound_at_12b9
    mov esi, dword ptr [edi + 0xe]
    push esi
    call _AIL_sample_playback_rate
    add esp, 4
    mov ebp, dword ptr [esp + 0xc]
    add ebp, eax
    mov dword ptr [esp + 0xc], ebp
    push ebp
    mov edx, dword ptr [edi + 0xe]
    push edx
    call _AIL_set_sample_playback_rate
    add esp, 8
sound_at_12b9:
    mov ebx, dword ptr [edi + 0xe]
    push ebx
    call _AIL_start_sample
    add esp, 4
    cmp word ptr [esp + 0x2c], 0
    je sound_at_12d7
    mov ax, word ptr [edi + 0x2c]
    mov word ptr [_nAmbientChannel], ax
sound_at_12d7:
    mov eax, dword ptr [esp]
    cmp ax, word ptr [_nLocalSpr]
    je sound_at_1301
    cwde
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    je sound_at_1301
    {noimm8s} mov word ptr [_nCreepyTimer], 0x1c2
sound_at_1301:
    movsx eax, word ptr [edi + 0x2c]
    jmp sound_at_130c
sound_at_1307:
    {noimm8s} mov eax, 0xffffffff
sound_at_130c:
    add esp, 0x40
    {disp32} jmp sound_at_0e74
PlayFXAtXYZ_:
    push esi
    mov esi, eax
    mov eax, dword ptr [esp + 8]
    and ah, 0x3f
    mov dword ptr [_soundx], edx
    cwde
    mov dword ptr [_soundy], ebx
    mov dword ptr [_soundsect], eax
    xor eax, eax
    {noimm8s} mov edx, 0xffffffff
    mov ax, si
    mov dword ptr [_soundz], ecx
    call PlayFX2_
    mov edx, eax
    cwde
    cmp eax, -1
    jle sound_at_1369
    mov ebx, dword ptr [esp + 8]
    xor bl, bl
    and bh, 0x40
    movsx ebx, bx
    test ebx, ebx
    je sound_at_1369
    shl eax, 6
    {noimm8s} mov word ptr [eax + _sActiveSound + 12], 0x7d0
sound_at_1369:
    mov eax, edx
    pop esi
    {noimm8s} ret 4
D3PlayFX_:
    movsx edx, dx
    {noimm8s} and eax, 0xffff
PlayFX2_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x38
    push eax
    push edx
    cmp dword ptr [_dig], 0
    {disp32} je sound_at_1307
    mov eax, dword ptr [_nLocalPlayer]
    movsx eax, word ptr [eax*2 + _nPlayerViewSect]
    mov ax, word ptr [eax*2 + _SectFlag]
    mov edx, dword ptr [esp]
    mov word ptr [_nLocalSectFlags], ax
    test dx, dx
    {disp32} jge sound_at_0ea3
    xor ecx, ecx
    mov dword ptr [esp + 0x24], ecx
    {disp32} jmp sound_at_0ef1
StopSpriteSound_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, eax
    cmp dword ptr [_dig], 0
    {disp32} je sound_at_0804
    xor esi, esi
sound_at_13d6:
    mov ebx, dword ptr [esi + _sActiveSound + 14]
    push ebx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne sound_at_1407
    cmp di, word ptr [esi + _sActiveSound]
    jne sound_at_1407
    mov ecx, dword ptr [esi + _sActiveSound + 14]
    push ecx
    call _AIL_end_sample
    add esp, 4
    {disp32} jmp sound_at_0804
sound_at_1407:
    add esi, 0x40
    {noimm8s} cmp esi, 0x200
    jl sound_at_13d6
    {disp32} jmp sound_at_0804
StopAllSounds_:
    push ebx
    push ecx
    push edx
    push esi
    cmp dword ptr [_dig], 0
    je sound_at_145b
    {noimm8s} mov esi, 1
    jmp sound_at_143e
sound_at_142b:
    shl eax, 6
    mov ebx, dword ptr [eax + _sActiveSound + 14]
    push ebx
    inc esi
    call _AIL_end_sample
    add esp, 4
sound_at_143e:
    movsx eax, si
    cmp eax, 8
    jl sound_at_142b
    xor edx, edx
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [_nSoundsPlaying], dx
    mov word ptr [_nAmbientChannel], bx
sound_at_145b:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
Lock_:
    push ebx
    push ecx
    push edx
    call _AIL_lock
    pop edx
    pop ecx
    pop ebx
    ret
UnLock_:
    push ebx
    push ecx
    push edx
    call _AIL_unlock
    pop edx
    pop ecx
    pop ebx
    ret
SetMusicVolume_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_mdi], -1
    je sound_at_149f
    movsx eax, word ptr [_gMusicVolume]
    push 0
    sar eax, 1
    push eax
    mov ebx, dword ptr [_S]
    push ebx
    call _AIL_set_sequence_volume
    add esp, 0xc
sound_at_149f:
    pop edx
    pop ecx
    pop ebx
    ret
GetChunkhdr_:
    push ebx
    push ecx
    push esi
    mov esi, edx
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 8
    mov ecx, eax
    mov eax, esi
    call fread_
    cmp eax, 1
    sete al
    {noimm8s} and eax, 0xff
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
