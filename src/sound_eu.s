# Reconstructed sound.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
SoundCardActive_:
    cmp dword ptr [_dig], 0
    setne al
    {noimm8s} and eax, 0xff
    ret
CreateDistTable_:
    push ebx
    push edx
    {noimm8s} mov eax, 0x104
    xor edx, edx
sound_at_0019:
    {noimm8s} cmp eax, 0xff00
    jle sound_at_002b
    {noimm8s} mov word ptr [edx + _nDistTable], 0xff
    jmp sound_at_003d
sound_at_002b:
    mov ebx, eax
    imul eax, eax
    sar ebx, 8
    mov word ptr [edx + _nDistTable], bx
    sar eax, 8
sound_at_003d:
    add edx, 2
    {noimm8s} cmp edx, 0x200
    jne sound_at_0019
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
sound_at_0068:
    mov edx, dword ptr [_dig]
    push edx
    mov word ptr [esi + _sActiveSound + 44], di
    add esi, 0x40
    call _AIL_allocate_sample_handle
    inc edi
    add esp, 4
    mov dword ptr [esi + _pMusicBuf + 44950], eax
    cmp edi, 8
    jl sound_at_0068
    mov ebx, dword ptr [_dig]
    push ebx
    mov dword ptr [_nActiveSounds], edi
    call _AIL_allocate_sample_handle
    add esp, 4
    mov dword ptr [_handle], eax
    {disp32} jmp sound_at_0858
InitFX_:
    push ebx
    push ecx
    push edx
    call _AIL_startup
    cmp word ptr [_bNoSound], 0
    je sound_at_00ca
    xor ecx, ecx
    mov dword ptr [_dig], ecx
    pop edx
    pop ecx
    pop ebx
    ret
sound_at_00ca:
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
    jne sound_at_0131
    {noimm8s} push OFFSET FLAT:__nullarea + 4075
    call DebugOut_
    add esp, 4
    {noimm8s} push OFFSET FLAT:__nullarea + 4107
    call printf_
    add esp, 4
    {noimm8s} push OFFSET FLAT:_AIL_error
    {noimm8s} push OFFSET FLAT:__nullarea + 4139
    call DebugOut_
    add esp, 8
    pop edx
    pop ecx
    pop ebx
    ret
sound_at_0131:
    call InitSoundInfo_
    xor edx, edx
    {noimm8s} mov ebx, 0x1c2
    mov dword ptr [_nTotalSoundBytes], edx
    mov dword ptr [_nSoundCount], edx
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
    je sound_at_0179
    xor edx, edx
    mov dword ptr [_mdi], edx
    pop edx
    pop ecx
    pop ebx
    ret
sound_at_0179:
    call _AIL_install_MDI_INI
    mov dword ptr [_mdi], eax
    test eax, eax
    jne sound_at_018e
    {noimm8s} push OFFSET FLAT:__nullarea + 4150
    jmp sound_at_01a5
sound_at_018e:
    push eax
    call _AIL_allocate_sequence_handle
    add esp, 4
    mov dword ptr [_S], eax
    test eax, eax
    jne sound_at_01ad
    {noimm8s} push OFFSET FLAT:__nullarea + 4175
sound_at_01a5:
    call printf_
    add esp, 4
sound_at_01ad:
    pop edx
    pop ecx
    pop ebx
    ret
UnInitMusic_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_mdi], 0
    je sound_at_01cc
    mov ebx, dword ptr [_S]
    push ebx
    call _AIL_end_sequence
    add esp, 4
sound_at_01cc:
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
    jne sound_at_0205
sound_at_01fe:
    xor eax, eax
    {disp32} jmp sound_at_0857
sound_at_0205:
    mov ebx, dword ptr [_S]
    push ebx
    call _AIL_end_sequence
    add esp, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 4194
    mov eax, edi
    call fopen_
    mov esi, eax
    test eax, eax
    jne sound_at_0247
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 4197
    {noimm8s} push OFFSET FLAT:_message_text
    {noimm8s} mov ebx, 0x3e8
    call sprintf_
    add esp, 0xc
    mov word ptr [_message_timer], bx
    jmp sound_at_01fe
sound_at_0247:
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 0xafc8
    mov ecx, eax
    {noimm8s} mov eax, OFFSET FLAT:_pMusicBuf
    call fread_
    {noimm8s} cmp eax, 0xafc8
    jne sound_at_028e
    {noimm8s} push OFFSET FLAT:__nullarea + 4229
    {noimm8s} push OFFSET FLAT:_message_text
    {noimm8s} mov edx, 0x3e8
    call sprintf_
    add esp, 8
    mov eax, esi
    mov word ptr [_message_timer], dx
    call fclose_
    {disp32} jmp sound_at_01fe
sound_at_028e:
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
    {disp32} jmp sound_at_0857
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
    jne sound_at_030b
    xor eax, eax
    {disp32} jmp sound_at_0470
sound_at_030b:
    {noimm8s} mov ecx, OFFSET FLAT:_szSoundName
    xor ebp, ebp
    jmp sound_at_0331
sound_at_0314:
    {noimm8s} mov ebx, 8
    mov edx, edi
    mov eax, ecx
    call _strnicmp_
    test eax, eax
    jne sound_at_032d
    mov eax, ebp
    {disp32} jmp sound_at_0470
sound_at_032d:
    add ecx, 8
    inc ebp
sound_at_0331:
    cmp ebp, dword ptr [_nSoundCount]
    jl sound_at_0314
    {noimm8s} cmp ebp, 0xc8
    jl sound_at_034e
    {noimm8s} push OFFSET FLAT:__nullarea + 4291
    call bail2dos_
    add esp, 4
sound_at_034e:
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
sound_at_0387:
    movsx ecx, byte ptr [eax]
    cmp ecx, 0x20
    jne sound_at_039b
    mov ecx, esp
    cmp eax, ecx
    je sound_at_039b
    mov byte ptr [eax], 0
    dec eax
    jmp sound_at_0387
sound_at_039b:
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 4344
    mov edi, esp
    {noimm8s} mov edx, 1
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
sound_at_03b0:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je sound_at_03c8
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne sound_at_03b0
sound_at_03c8:
    pop edi
    mov eax, esp
    call kopen4load_
    mov edi, ebp
    mov esi, eax
    shl edi, 2
    cmp eax, -1
    je sound_at_043e
    call kfilelength_
    {noimm8s} mov ebx, OFFSET FLAT:_SoundBuf
    mov ecx, eax
    mov dword ptr [esp + 0x20], eax
    add ebx, edi
    mov edx, eax
    mov eax, ebx
    call allocache_
    cmp dword ptr [edi + _SoundBuf], 0
    jne sound_at_0414
    push ecx
    push ebx
    lea eax, [esp + 8]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 4349
    call bail2dos_
    add esp, 0x10
sound_at_0414:
    mov ebx, dword ptr [esp + 0x20]
    mov eax, esi
    mov edx, dword ptr [ebp*4 + _SoundBuf]
    call kread_
    cmp eax, dword ptr [esp + 0x20]
    je sound_at_045a
    mov eax, esp
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 4396
    call bail2dos_
    add esp, 8
    jmp sound_at_045a
sound_at_043e:
    mov eax, esp
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 4417
    xor ecx, ecx
    call bail2dos_
    add esp, 8
    mov eax, esi
    mov dword ptr [edi + _SoundBuf], ecx
    jmp sound_at_0470
sound_at_045a:
    mov eax, esi
    call kclose_
    mov ebx, dword ptr [_nSoundCount]
    inc ebx
    mov eax, ebp
    mov dword ptr [_nSoundCount], ebx
sound_at_0470:
    add esp, 0x24
    {disp32} jmp sound_at_0857
FreeSounds_:
    push ebx
    push edx
    xor edx, edx
    jmp sound_at_048b
sound_at_047e:
    mov eax, dword ptr [eax*4 + _SoundBuf]
    call _nfree_
    inc edx
sound_at_048b:
    mov ebx, dword ptr [_nSoundCount]
    movsx eax, dx
    cmp eax, ebx
    jl sound_at_047e
    pop edx
    pop ebx
    ret
LoadFX_:
    push ebx
    push ecx
    push edx
    push esi
    cmp dword ptr [_dig], 0
    je sound_at_04e6
    xor ecx, ecx
    xor edx, edx
    xor ebx, ebx
sound_at_04ae:
    mov eax, dword ptr [ebx + _SoundFiles]
    call LoadSound_
    mov word ptr [edx + _StaticSound], ax
    test ax, ax
    jge sound_at_04da
    mov esi, dword ptr [ebx + _SoundFiles]
    push esi
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 4445
    call bail2dos_
    add esp, 0xc
sound_at_04da:
    add edx, 2
    inc ecx
    add ebx, 4
    cmp ecx, 0x50
    jl sound_at_04ae
sound_at_04e6:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
GetSpriteSoundPitch_:
    push ecx
    test ax, ax
    jl sound_at_0515
    cwde
    mov ax, word ptr [eax*2 + _SectFlag]
    movsx ecx, word ptr [_nLocalSectFlags]
    {noimm8s} and eax, 0xffff
    xor eax, ecx
    test ah, 0x20
    je sound_at_0515
    sar dword ptr [edx], 1
    {noimm8s} sub dword ptr [ebx], 0x4b0
sound_at_0515:
    pop ecx
    ret
BendAmbientSound_:
    push ebx
    push ecx
    push edx
    mov dx, word ptr [_nAmbientChannel]
    test dx, dx
    jl sound_at_054b
    movsx eax, dx
    movsx edx, word ptr [_nDronePitch]
    shl eax, 6
    {noimm8s} add edx, 0x2af8
    {noimm8s} add eax, OFFSET FLAT:_sActiveSound
    push edx
    mov edx, dword ptr [eax + 0xe]
    push edx
    call _AIL_set_sample_playback_rate
    add esp, 8
sound_at_054b:
    pop edx
    pop ecx
    pop ebx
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
    {disp32} je sound_at_0610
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
    jge sound_at_05c9
    push ebp
    mov ecx, dword ptr [ecx + _sector + 16]
    mov ax, word ptr [ebx + _SectSound]
    mov esi, dword ptr [edx + 4]
    or ah, 0x40
    mov edx, dword ptr [edx]
    {noimm8s} and eax, 0xffff
    mov ebx, esi
    call PlayFXAtXYZ_
    {disp32} jmp sound_at_0857
sound_at_05c9:
    cwde
    shl eax, 6
    {noimm8s} add eax, OFFSET FLAT:_sActiveSound
    cmp si, di
    jne sound_at_05fd
    movsx edx, word ptr [_PlayerList + 6]
    imul edx, edx, 0x2b
    {noimm8s} add edx, OFFSET FLAT:_sprite
    mov ebx, dword ptr [edx]
    mov dword ptr [eax + 0x1e], ebx
    mov ebx, dword ptr [edx + 4]
    mov dword ptr [eax + 0x22], ebx
    mov edx, dword ptr [edx + 8]
sound_at_05f5:
    mov dword ptr [eax + 0x26], edx
    {disp32} jmp sound_at_0857
sound_at_05fd:
    mov ebx, dword ptr [edx]
    mov dword ptr [eax + 0x1e], ebx
    mov edx, dword ptr [edx + 4]
    mov dword ptr [eax + 0x22], edx
    mov edx, dword ptr [ecx + _sector + 16]
    jmp sound_at_05f5
sound_at_0610:
    movsx eax, word ptr [_nAmbientChannel]
    cmp eax, -1
    {disp32} je sound_at_0857
    shl eax, 6
    mov edx, dword ptr [eax + _sActiveSound + 14]
    push edx
    call _AIL_end_sample
    {noimm8s} mov edx, 0xffffffff
    add esp, 4
    mov word ptr [_nAmbientChannel], dx
    {disp32} jmp sound_at_0857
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
    {disp32} je sound_at_0858
    {noimm8s} mov esi, OFFSET FLAT:_sActiveSound
    {noimm8s} mov edi, 1
    add esi, 0x40
sound_at_0675:
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne sound_at_0694
    push 0
    mov ecx, dword ptr [esi + 0xe]
    push ecx
    call _AIL_set_sample_volume
    add esp, 8
sound_at_0694:
    inc edi
    add esi, 0x40
    cmp edi, 8
    jl sound_at_0675
    {disp32} jmp sound_at_0858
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
sound_at_06de:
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
    {disp32} jl sound_at_06de
    {disp32} jmp sound_at_0854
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
    jle sound_at_07de
    {noimm8s} mov dword ptr [_nNextFreq], 0x7d00
sound_at_07de:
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
    jl sound_at_080f
    {noimm8s} mov eax, 0xdc
sound_at_080f:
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
sound_at_084f:
    call _AIL_start_sample
sound_at_0854:
    add esp, 4
sound_at_0857:
    pop ebp
sound_at_0858:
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
sound_at_087d:
    mov eax, edx
    inc edx
    call StartSwirly_
    cmp edx, 4
    jle sound_at_087d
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
sound_at_08b9:
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    mov ebp, esi
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    je sound_at_08d3
    mov eax, edi
    call StartSwirly_
sound_at_08d3:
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
    jle sound_at_08b9
    {disp32} jmp sound_at_0854
UpdateSounds_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x24
    cmp dword ptr [_dig], 0
    {disp32} je sound_at_0470
    cmp word ptr [_nFreeze], 0
    {disp32} jne sound_at_0470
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
    jle sound_at_09ae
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
    jmp sound_at_09c6
sound_at_09ae:
    mov eax, dword ptr [_initx]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [_inity]
    mov dword ptr [esp + 0x10], eax
    mov ax, word ptr [_inita]
sound_at_09c6:
    mov dword ptr [esp + 0x18], eax
    {noimm8s} mov esi, OFFSET FLAT:_sActiveSound
    {noimm8s} mov ebp, 1
    {disp32} jmp sound_at_0ba7
sound_at_09d9:
    mov eax, dword ptr [esi + 0xe]
    push eax
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    {disp32} jne sound_at_0ba6
    mov ax, word ptr [esi]
    mov dword ptr [esp + 0x20], eax
    test ax, ax
    jge sound_at_0a0e
    mov ecx, dword ptr [esp + 0x14]
    mov edi, dword ptr [esi + 0x1e]
    mov eax, dword ptr [esi + 0x22]
    sub ecx, edi
    mov edi, dword ptr [esp + 0x10]
    sub edi, eax
    jmp sound_at_0a2e
sound_at_0a0e:
    movsx edi, ax
    imul edi, edi, 0x2b
    mov ecx, dword ptr [esp + 0x14]
    mov eax, dword ptr [esp + 0x10]
    mov edx, dword ptr [edi + _sprite]
    mov ebx, dword ptr [edi + _sprite + 4]
    mov edi, eax
    sub ecx, edx
    sub edi, ebx
sound_at_0a2e:
    sar ecx, 8
    sar edi, 8
    mov eax, ecx
    or eax, edi
    jne sound_at_0a3e
    xor eax, eax
    jmp sound_at_0a5e
sound_at_0a3e:
    movsx eax, word ptr [esp + 0x18]
    mov edx, edi
    mov dword ptr [esp + 8], eax
    mov eax, ecx
    {noimm8s} mov ebx, 0x400
    call GetMyAngle_
    mov edx, dword ptr [esp + 8]
    call AngleDelta_
sound_at_0a5e:
    mov dword ptr [esp + 0x1c], eax
    mov edx, edi
    mov eax, ecx
    call GetDistFromDXDY_
    {noimm8s} cmp eax, 0xff
    jl sound_at_0a9e
    mov ebx, dword ptr [esi + 0xe]
    push ebx
    call _AIL_end_sample
    mov ax, word ptr [esi + 0xa]
    xor al, al
    and ah, 0x40
    cwde
    add esp, 4
    test eax, eax
    {disp32} je sound_at_0470
    {noimm8s} mov word ptr [_nAmbientChannel], 0xffff
    {disp32} jmp sound_at_0470
sound_at_0a9e:
    add eax, eax
    {noimm8s} and eax, 0x7ff
    movsx edx, word ptr [eax*2 + _sintable]
    movsx eax, word ptr [_gFXVolume]
    sar edx, 6
    add eax, 0xa
    sub eax, edx
    mov dword ptr [esp + 4], eax
    test eax, eax
    jge sound_at_0acc
    xor edi, edi
    mov dword ptr [esp + 4], edi
    jmp sound_at_0adb
sound_at_0acc:
    {noimm8s} cmp eax, 0xff
    jle sound_at_0adb
    {noimm8s} mov dword ptr [esp + 4], 0xff
sound_at_0adb:
    mov eax, dword ptr [esi + 0x16]
    mov edx, dword ptr [esp + 0x20]
    mov dword ptr [esp], eax
    test dx, dx
    jl sound_at_0b11
    cmp dx, word ptr [_nLocalSpr]
    jne sound_at_0b02
    mov eax, dword ptr [_nLocalPlayer]
    mov ax, word ptr [eax*2 + _nPlayerViewSect]
    jmp sound_at_0b15
sound_at_0b02:
    movsx eax, dx
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 33]
    jmp sound_at_0b15
sound_at_0b11:
    mov ax, word ptr [esi + 0x2a]
sound_at_0b15:
    mov ebx, esp
    lea edx, [esp + 4]
    cwde
    call GetSpriteSoundPitch_
    mov eax, dword ptr [esp]
    cmp eax, dword ptr [esi + 0x12]
    je sound_at_0b2c
    mov dword ptr [esi + 0x12], eax
sound_at_0b2c:
    mov ebx, dword ptr [esp + 4]
    movsx eax, word ptr [esi + 4]
    cmp eax, ebx
    jne sound_at_0b42
    mov eax, dword ptr [esp + 0x1c]
    cmp ax, word ptr [esi + 6]
    je sound_at_0ba6
sound_at_0b42:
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
    jge sound_at_0b96
    {noimm8s} push 0x1b58
    mov edx, dword ptr [esi + 0xe]
    push edx
    call _AIL_set_sample_playback_rate
    add esp, 8
sound_at_0b96:
    mov eax, dword ptr [esp + 4]
    mov word ptr [esi + 4], ax
    mov eax, dword ptr [esp + 0x1c]
    mov word ptr [esi + 6], ax
sound_at_0ba6:
    inc ebp
sound_at_0ba7:
    add esi, 0x40
    cmp ebp, 8
    {disp32} jl sound_at_09d9
    cmp word ptr [_nFreeze], 0
    {disp32} jne sound_at_0470
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    {disp32} je sound_at_0470
    mov si, word ptr [_nCreepyTimer]
    dec esi
    mov word ptr [_nCreepyTimer], si
    test si, si
    {disp32} jg sound_at_0470
    cmp word ptr [_nCreaturesLeft], 0
    {disp32} jle sound_at_0c9e
    mov eax, dword ptr [_nLocalPlayer]
    movsx eax, word ptr [eax*2 + _nPlayerViewSect]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    {disp32} jne sound_at_0c9e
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
    je sound_at_0c5b
    neg edx
sound_at_0c5b:
    mov eax, dword ptr [_totalmoves]
    add eax, 0x20
    mov bl, byte ptr [_totalmoves]
    and eax, 0x3f
    test bl, 2
    je sound_at_0c73
    neg eax
sound_at_0c73:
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
sound_at_0c9e:
    {noimm8s} mov word ptr [_nCreepyTimer], 0x1c2
    {disp32} jmp sound_at_0470
LocalSoundPlaying_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_dig], 0
    je sound_at_0cdf
    movsx eax, word ptr [_nLocalChan]
    shl eax, 6
    mov ebx, dword ptr [eax + _sActiveSound + 14]
    push ebx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne sound_at_0cdf
    {noimm8s} mov eax, 1
    pop edx
    pop ecx
    pop ebx
    ret
sound_at_0cdf:
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
GetLocalSound_:
    call LocalSoundPlaying_
    test ax, ax
    jne sound_at_0cf5
    {noimm8s} mov eax, 0xffffffff
    ret
sound_at_0cf5:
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
    je sound_at_0d39
    movsx eax, word ptr [_gFXVolume]
    sar eax, 1
    push eax
    movsx eax, word ptr [_nLocalChan]
    shl eax, 6
    mov ebx, dword ptr [eax + _sActiveSound + 14]
    push ebx
    call _AIL_set_sample_volume
    add esp, 8
sound_at_0d39:
    pop edx
    pop ecx
    pop ebx
    ret
StopLocalSound_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_dig], 0
    je sound_at_0d84
    mov ax, word ptr [_nLocalChan]
    cmp ax, word ptr [_nAmbientChannel]
    jne sound_at_0d61
    {noimm8s} mov word ptr [_nAmbientChannel], 0xffff
sound_at_0d61:
    call LocalSoundPlaying_
    test ax, ax
    je sound_at_0d84
    movsx eax, word ptr [_nLocalChan]
    shl eax, 6
    mov ebx, dword ptr [eax + _sActiveSound + 14]
    push ebx
    call _AIL_end_sample
    add esp, 4
sound_at_0d84:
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
    {disp32} je sound_at_0857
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
    jne sound_at_0e0b
    push 0
    mov eax, dword ptr [_handle]
    push eax
    call _AIL_set_sample_loop_count
    add esp, 8
sound_at_0e0b:
    mov edx, dword ptr [_handle]
    push edx
    {disp32} jmp sound_at_084f
PlayLocalSound_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    push eax
    mov edi, edx
    cmp dword ptr [_dig], 0
    {disp32} je sound_at_0ef5
    mov ax, word ptr [_nAmbientChannel]
    cmp ax, word ptr [_nLocalChan]
    jne sound_at_0e44
    {noimm8s} mov word ptr [_nAmbientChannel], 0xffff
sound_at_0e44:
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
    je sound_at_0eb5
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
sound_at_0eb5:
    xor eax, eax
    mov ax, word ptr [esp]
    mov eax, dword ptr [eax*4 + _SoundBuf]
    mov al, byte ptr [eax + 0x1a]
    movsx eax, al
    cmp eax, 6
    jne sound_at_0edb
    push 0
    mov ecx, dword ptr [esi + 0xe]
    push ecx
    call _AIL_set_sample_loop_count
    add esp, 8
sound_at_0edb:
    mov edi, dword ptr [esi + 0xe]
    push edi
    call _AIL_start_sample
    add esp, 4
    mov eax, dword ptr [esp]
    mov word ptr [esi + 2], ax
    xor eax, eax
    call SetLocalChan_
sound_at_0ef5:
    add esp, 4
sound_at_0ef8:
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
    jmp sound_at_0f19
PlayLogoSound_:
    push edx
    xor eax, eax
    {noimm8s} mov edx, 0x1b58
sound_at_0f13:
    mov ax, word ptr [_StaticSound + 56]
sound_at_0f19:
    call PlayLocalSound_
    pop edx
    ret
PlayGameOverSound_:
    push edx
    xor eax, eax
    xor edx, edx
    jmp sound_at_0f13
sound_at_0f27:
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
sound_at_0f75:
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
    jne sound_at_0fa2
    xor eax, eax
    jmp sound_at_0fbe
sound_at_0fa2:
    {noimm8s} mov ebx, 0x400
    mov edx, esi
    mov eax, edi
    movsx ebp, word ptr [_inita]
    call GetMyAngle_
    mov edx, ebp
    call AngleDelta_
sound_at_0fbe:
    mov dword ptr [esp + 0x28], eax
    mov edx, esi
    mov eax, edi
    call GetDistFromDXDY_
    {noimm8s} cmp eax, 0xff
    jl sound_at_0fe9
sound_at_0fd2:
    movsx eax, word ptr [esp]
    cmp eax, -1
    {disp32} jle sound_at_138b
    call StopSpriteSound_
    {disp32} jmp sound_at_138b
sound_at_0fe9:
    cmp word ptr [esp + 0x24], 0
    jne sound_at_1023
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
    jle sound_at_0fd2
    {noimm8s} cmp eax, 0xff
    jle sound_at_102b
sound_at_1023:
    {noimm8s} mov dword ptr [esp + 0x10], 0xff
sound_at_102b:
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
    jne sound_at_10a5
    cmp word ptr [esp + 0x2c], 0
    je sound_at_10af
sound_at_10a5:
    {noimm8s} mov dword ptr [esp + 0x20], 0x3e8
    jmp sound_at_10cd
sound_at_10af:
    movsx eax, word ptr [esp]
    cmp eax, -1
    je sound_at_10c7
    test cx, cx
    je sound_at_10c7
    {noimm8s} mov dword ptr [esp + 0x20], 0x7d0
    jmp sound_at_10cd
sound_at_10c7:
    xor eax, eax
    mov dword ptr [esp + 0x20], eax
sound_at_10cd:
    {noimm8s} mov esi, OFFSET FLAT:_sActiveSound
    {noimm8s} mov ebp, 1
    {disp32} jmp sound_at_1173
sound_at_10dc:
    mov eax, dword ptr [esi + 0xe]
    push eax
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    je sound_at_10f4
    mov edi, esi
    {disp32} jmp sound_at_1172
sound_at_10f4:
    mov eax, dword ptr [esp + 0x20]
    mov cx, word ptr [esi + 0xc]
    cmp ax, cx
    {disp32} jl sound_at_1172
    mov edx, dword ptr [esp + 0x14]
    cmp edx, dword ptr [esi + 0x1a]
    jle sound_at_1120
    cmp cx, word ptr [esp + 0x20]
    jg sound_at_1120
    mov eax, dword ptr [esi + 0x1a]
    mov dword ptr [esp + 0x18], esi
    mov dword ptr [esp + 0x14], eax
sound_at_1120:
    cmp word ptr [esp + 0x38], 0
    jne sound_at_1172
    mov ecx, dword ptr [esp + 4]
    cmp cx, word ptr [esi + 2]
    jne sound_at_1156
    cmp word ptr [esp + 0x3c], 0
    jne sound_at_1146
    mov eax, dword ptr [esp]
    cmp ax, word ptr [esi]
    {disp32} je sound_at_138b
sound_at_1146:
    mov eax, dword ptr [esp + 0x20]
    cmp ax, word ptr [esi + 0xc]
    jl sound_at_1172
    mov dword ptr [esp + 8], esi
    jmp sound_at_1172
sound_at_1156:
    mov eax, dword ptr [esp]
    cmp ax, word ptr [esi]
    jne sound_at_1172
    cmp word ptr [esp + 0x3c], 0
    jne sound_at_116e
    mov eax, ecx
    cmp ax, word ptr [esi + 2]
    je sound_at_1172
sound_at_116e:
    mov edi, esi
    jmp sound_at_117f
sound_at_1172:
    inc ebp
sound_at_1173:
    add esi, 0x40
    cmp ebp, 8
    {disp32} jl sound_at_10dc
sound_at_117f:
    test edi, edi
    jne sound_at_119d
    mov ebx, dword ptr [esp + 8]
    test ebx, ebx
    je sound_at_118f
    mov edi, ebx
    jmp sound_at_119d
sound_at_118f:
    mov ecx, dword ptr [esp + 0x18]
    test ecx, ecx
    {disp32} je sound_at_138b
    mov edi, ecx
sound_at_119d:
    mov esi, dword ptr [edi + 0xe]
    push esi
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne sound_at_11d3
    mov ebp, dword ptr [edi + 0xe]
    push ebp
    call _AIL_end_sample
    mov si, word ptr [_nAmbientChannel]
    mov ax, word ptr [edi + 0x2c]
    add esp, 4
    cmp ax, si
    jne sound_at_11d3
    {noimm8s} mov word ptr [_nAmbientChannel], 0xffff
sound_at_11d3:
    mov edx, dword ptr [esp + 0x30]
    test dx, dx
    je sound_at_11f6
    {noimm8s} mov eax, 1
    movsx ecx, dx
    shl eax, cl
    mov edx, dword ptr [_totalmoves]
    dec eax
    and eax, edx
    neg eax
    shl eax, 4
    jmp sound_at_11f8
sound_at_11f6:
    xor eax, eax
sound_at_11f8:
    mov dword ptr [esp + 0xc], eax
    test edi, edi
    {disp32} je sound_at_138b
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [edi + 0x16], eax
    mov eax, dword ptr [esp + 0x10]
    mov ebx, dword ptr [esp]
    mov word ptr [edi + 8], ax
    test bx, bx
    jge sound_at_1235
    mov eax, dword ptr [_soundx]
    mov dword ptr [edi + 0x1e], eax
    mov eax, dword ptr [_soundy]
    mov dword ptr [edi + 0x22], eax
    mov ax, word ptr [_soundsect]
    mov word ptr [edi + 0x2a], ax
sound_at_1235:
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
    jne sound_at_1313
    push 0
    mov ebx, dword ptr [edi + 0xe]
    push ebx
    call _AIL_set_sample_loop_count
    add esp, 8
sound_at_1313:
    cmp dword ptr [esp + 0xc], 0
    je sound_at_133d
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
sound_at_133d:
    mov ebx, dword ptr [edi + 0xe]
    push ebx
    call _AIL_start_sample
    add esp, 4
    cmp word ptr [esp + 0x2c], 0
    je sound_at_135b
    mov ax, word ptr [edi + 0x2c]
    mov word ptr [_nAmbientChannel], ax
sound_at_135b:
    mov eax, dword ptr [esp]
    cmp ax, word ptr [_nLocalSpr]
    je sound_at_1385
    cwde
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    je sound_at_1385
    {noimm8s} mov word ptr [_nCreepyTimer], 0x1c2
sound_at_1385:
    movsx eax, word ptr [edi + 0x2c]
    jmp sound_at_1390
sound_at_138b:
    {noimm8s} mov eax, 0xffffffff
sound_at_1390:
    add esp, 0x40
    {disp32} jmp sound_at_0ef8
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
    jle sound_at_13ed
    mov ebx, dword ptr [esp + 8]
    xor bl, bl
    and bh, 0x40
    movsx ebx, bx
    test ebx, ebx
    je sound_at_13ed
    shl eax, 6
    {noimm8s} mov word ptr [eax + _sActiveSound + 12], 0x7d0
sound_at_13ed:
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
    {disp32} je sound_at_138b
    mov eax, dword ptr [_nLocalPlayer]
    movsx eax, word ptr [eax*2 + _nPlayerViewSect]
    mov ax, word ptr [eax*2 + _SectFlag]
    mov edx, dword ptr [esp]
    mov word ptr [_nLocalSectFlags], ax
    test dx, dx
    {disp32} jge sound_at_0f27
    xor ecx, ecx
    mov dword ptr [esp + 0x24], ecx
    {disp32} jmp sound_at_0f75
StopSpriteSound_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, eax
    cmp dword ptr [_dig], 0
    {disp32} je sound_at_0858
    xor esi, esi
sound_at_145a:
    mov ebx, dword ptr [esi + _sActiveSound + 14]
    push ebx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne sound_at_148b
    cmp di, word ptr [esi + _sActiveSound]
    jne sound_at_148b
    mov ecx, dword ptr [esi + _sActiveSound + 14]
    push ecx
    call _AIL_end_sample
    add esp, 4
    {disp32} jmp sound_at_0858
sound_at_148b:
    add esi, 0x40
    {noimm8s} cmp esi, 0x200
    jl sound_at_145a
    {disp32} jmp sound_at_0858
StopAllSounds_:
    push ebx
    push ecx
    push edx
    push esi
    cmp dword ptr [_dig], 0
    je sound_at_14df
    {noimm8s} mov esi, 1
    jmp sound_at_14c2
sound_at_14af:
    shl eax, 6
    mov ebx, dword ptr [eax + _sActiveSound + 14]
    push ebx
    inc esi
    call _AIL_end_sample
    add esp, 4
sound_at_14c2:
    movsx eax, si
    cmp eax, 8
    jl sound_at_14af
    xor edx, edx
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [_nSoundsPlaying], dx
    mov word ptr [_nAmbientChannel], bx
sound_at_14df:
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
    je sound_at_1523
    movsx eax, word ptr [_gMusicVolume]
    push 0
    sar eax, 1
    push eax
    mov ebx, dword ptr [_S]
    push ebx
    call _AIL_set_sequence_volume
    add esp, 0xc
sound_at_1523:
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
