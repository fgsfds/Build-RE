# Reconstructed stream.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
serve_sample_:
    push esi
    push edi
    push ebp
    sub esp, 8
    push eax
    push edx
    mov ebp, ebx
    push eax
    mov dword ptr [esp + 0xc], ebx
    call _AIL_sample_buffer_ready
    add esp, 4
    mov dword ptr [esp + 0xc], eax
    cmp eax, -1
    {disp32} je stream_at_00c5
    mov ecx, dword ptr [esp]
    shl eax, 2
    mov ebx, dword ptr [_lSoundBytesUsed]
    add ecx, eax
    cmp ebx, dword ptr [_lSoundBytesRead]
    jne stream_at_0047
    mov ebx, ebp
    mov eax, dword ptr [ecx]
    xor edx, edx
    call memset_
    jmp stream_at_008c
stream_at_0047:
    mov esi, dword ptr [_bankbuf]
    add esi, dword ptr [_banktail]
    mov edi, dword ptr [ecx]
    mov ecx, ebp
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    mov eax, dword ptr [_banktail]
    add eax, ebp
    mov dword ptr [_banktail], eax
    {noimm8s} cmp eax, 0x5622
    jl stream_at_0086
    lea ebx, [eax - 0x5622]
    mov dword ptr [_banktail], ebx
stream_at_0086:
    add dword ptr [_lSoundBytesUsed], ebp
stream_at_008c:
    mov eax, dword ptr [esp + 0xc]
    mov edi, dword ptr [esp]
    shl eax, 2
    mov esi, dword ptr [esp + 8]
    add eax, edi
    push esi
    mov ebp, dword ptr [eax]
    push ebp
    mov eax, dword ptr [esp + 0x14]
    push eax
    mov edx, dword ptr [esp + 0x10]
    push edx
    call _AIL_load_sample_buffer
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, 1
    add esp, 0x10
    mov word ptr [_bReadFrame], dx
    jmp stream_at_00c7
stream_at_00c5:
    xor eax, eax
stream_at_00c7:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 4
stream_dispatch_00d0:
    .long stream_at_0166
stream_dispatch_00d4:
    .long stream_at_0287
stream_dispatch_00d8:
    .long stream_at_01aa
stream_dispatch_00dc:
    .long stream_at_032b
ReadFrame_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x318
    mov esi, eax
    mov edx, dword ptr [_nFrames]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 15296
    call DebugOut_
    xor edx, edx
    mov ebx, dword ptr [_nFrames]
    add esp, 8
    inc ebx
    mov word ptr [_bReadFrame], dx
    mov dword ptr [_nFrames], ebx
    {noimm8s} mov ebp, 1
stream_at_011d:
    lea eax, [esp + 0x30c]
    mov ecx, esi
    mov ebx, ebp
    mov edx, ebp
    call fread_
    test eax, eax
    {disp32} je stream_at_0330
    {noimm8s} mov ebx, 4
    lea eax, [esp + 0x300]
    mov ecx, esi
    mov edx, ebp
    call fread_
    mov al, byte ptr [esp + 0x30c]
    dec al
    cmp al, 3
    ja stream_at_011d
    {noimm8s} and eax, 0xff
    jmp dword ptr cs:[eax*4 + stream_dispatch_00d0]
stream_at_0166:
    {noimm8s} mov ebx, 0x300
    mov eax, esp
    mov ecx, esi
    mov edx, ebp
    call fread_
    lea eax, [esp + 0x314]
    mov ecx, esi
    mov ebx, ebp
    mov edx, ebp
    call fread_
    mov eax, esp
    {noimm8s} mov ebx, 4
    call MySetPalette_
    movsx edx, word ptr [_overscanindex]
    mov eax, dword ptr [_CurFrame]
    call memset_
    {disp32} jmp stream_at_011d
stream_at_01aa:
    mov ecx, dword ptr [esp + 0x300]
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 15317
    call DebugOut_
    add esp, 8
    mov eax, dword ptr [esp + 0x300]
    mov edi, dword ptr [_CurFrame]
    test eax, eax
    {disp32} je stream_at_011d
    {noimm8s} mov ebx, 2
    lea eax, [esp + 0x304]
    mov ecx, esi
    mov edx, ebp
    call fread_
    mov edx, dword ptr [esp + 0x300]
    sub edx, eax
    xor eax, eax
    mov ax, word ptr [esp + 0x304]
    {noimm8s} imul eax, eax, 0xc8
    mov dword ptr [esp + 0x300], edx
    add edi, eax
stream_at_020b:
    cmp dword ptr [esp + 0x300], 0
    {disp32} jle stream_at_011d
    lea eax, [esp + 0x310]
    mov ecx, esi
    mov ebx, ebp
    mov edx, ebp
    call fread_
    lea eax, [esp + 0x308]
    mov ecx, esi
    mov ebx, ebp
    mov edx, ebp
    call fread_
    xor eax, eax
    mov edx, dword ptr [esp + 0x300]
    mov al, byte ptr [esp + 0x310]
    sub edx, 2
    add edi, eax
    mov ah, byte ptr [esp + 0x308]
    mov dword ptr [esp + 0x300], edx
    test ah, ah
    je stream_at_020b
    mov ecx, esi
    xor ebx, ebx
    mov edx, ebp
    mov bl, ah
    mov eax, edi
    call fread_
    mov ebx, dword ptr [esp + 0x300]
    sub ebx, eax
    add edi, eax
    mov dword ptr [esp + 0x300], ebx
    jmp stream_at_020b
stream_at_0287:
    mov ebx, dword ptr [esp + 0x300]
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 15349
    call DebugOut_
    mov eax, dword ptr [_lSoundBytesRead]
    sub eax, dword ptr [_lSoundBytesUsed]
    add esp, 8
    {noimm8s} cmp eax, 0x5622
    jl stream_at_02d0
    {noimm8s} push OFFSET FLAT:__nullarea + 15381
    call DebugOut_
    mov ebx, ebp
    add esp, 4
    mov eax, esi
    mov edx, dword ptr [esp + 0x300]
    call fseek_
    {disp32} jmp stream_at_011d
stream_at_02d0:
    mov ebx, dword ptr [esp + 0x300]
    mov eax, dword ptr [_bankbuf]
    mov edi, dword ptr [_bankptr]
    mov ecx, esi
    mov edx, ebp
    add eax, edi
    call fread_
    mov edx, dword ptr [_lSoundBytesRead]
    mov ebx, dword ptr [_bankptr]
    add edx, eax
    add ebx, dword ptr [esp + 0x300]
    mov dword ptr [_lSoundBytesRead], edx
    mov dword ptr [_bankptr], ebx
    {noimm8s} cmp ebx, 0x5622
    {disp32} jl stream_at_011d
    lea edi, [ebx - 0x5622]
    mov dword ptr [_bankptr], edi
    {disp32} jmp stream_at_011d
stream_at_032b:
    {noimm8s} mov eax, 1
stream_at_0330:
    {noimm8s} add esp, 0x318
stream_at_0336:
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
PlayMovie_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0xe0
    mov edx, eax
    {noimm8s} mov ebx, 1
    mov cx, word ptr [_bNoCDCheck]
    mov dword ptr [esp + 0xdc], ebx
    test cx, cx
    je stream_at_0378
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15398
    lea eax, [esp + 8]
    push eax
    call sprintf_
    add esp, 0xc
    jmp stream_at_039e
stream_at_0378:
    call GetCDDriveLetter_
    mov ecx, eax
    test eax, eax
    {disp32} je stream_at_05c0
    push edx
    movsx eax, al
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15407
    lea eax, [esp + 0xc]
    push eax
    call sprintf_
    add esp, 0x10
stream_at_039e:
    {noimm8s} mov eax, 0x2fc
    call loadtile_
    mov eax, dword ptr [_waloff + 3056]
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 15414
    mov dword ptr [_CurFrame], eax
    mov eax, esp
    call fopen_
    mov ebp, eax
    test eax, eax
    jne stream_at_03d9
    mov eax, esp
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15417
    call DebugOut_
    add esp, 8
    {disp32} jmp stream_at_05c0
stream_at_03d9:
    {noimm8s} mov ebx, 0x20
    {noimm8s} mov edx, 1
    mov ecx, eax
    {noimm8s} mov eax, OFFSET FLAT:_lh
    call fread_
    {noimm8s} mov edx, 0x89d
    mov eax, edx
    mov dword ptr [esp + 0xd8], edx
    call _nmalloc_
    mov dword ptr [esp + 0xc8], eax
    mov eax, edx
    mov ebx, edx
    call _nmalloc_
    mov dword ptr [esp + 0xcc], eax
    xor edx, edx
    mov eax, dword ptr [esp + 0xc8]
    call memset_
    {noimm8s} mov ebx, 0x89d
    mov eax, dword ptr [esp + 0xcc]
    xor edx, edx
    call memset_
    {noimm8s} mov eax, 0x5622
    call _nmalloc_
    mov ecx, dword ptr [_dig]
    xor ebx, ebx
    push ecx
    mov dword ptr [_bankbuf], eax
    mov dword ptr [_bankptr], ebx
    call _AIL_allocate_sample_handle
    add esp, 4
    push eax
    mov edi, eax
    mov dword ptr [esp + 0xd8], eax
    call _AIL_init_sample
    add esp, 4
    push 0
    push 0
    push edi
    call _AIL_set_sample_type
    add esp, 0xc
    {noimm8s} push 0x5622
    push edi
    call _AIL_set_sample_playback_rate
    add esp, 8
    {noimm8s} push 0xfa
    push edi
    call _AIL_set_sample_volume
    add esp, 8
    call KB_FlushKeyboardQueue_
    mov esi, dword ptr [esp + 0xdc]
    call KB_ClearKeysDown_
    test si, si
    je stream_at_04b6
    call StartFadeIn_
stream_at_04b6:
    mov eax, ebp
    {noimm8s} mov esi, 0x600
    call ReadFrame_
    xor edi, edi
    test eax, eax
    {disp32} je stream_at_0583
stream_at_04cc:
    call KB_KeyWaiting_
    test eax, eax
    {disp32} jne stream_at_0583
    lea eax, [esp + 0xd0]
    mov ebx, dword ptr [esp + 0xd8]
    lea edx, [esp + 0xc8]
    push eax
    mov ecx, ebp
    mov eax, dword ptr [esp + 0xd8]
    call serve_sample_
    test eax, eax
    je stream_at_04cc
    {noimm8s} cmp edi, 0x10000
    jge stream_at_050f
    {noimm8s} add edi, 0x800
stream_at_050f:
    test si, si
    je stream_at_0523
    add esi, 0x10
    movsx eax, si
    {noimm8s} cmp eax, 0x800
    jne stream_at_0523
    xor esi, esi
stream_at_0523:
    movsx eax, word ptr [_nScreenHeight]
    dec eax
    push eax
    movsx eax, word ptr [_nScreenWidth]
    dec eax
    push eax
    push 0
    push 0
    push 2
    push 1
    {noimm8s} mov edx, 0x640000
    push 0
    movsx ecx, si
    {noimm8s} push 0x2fc
    mov ebx, edi
    {noimm8s} mov eax, 0xa00000
    call rotatesprite_
    cmp word ptr [esp + 0xdc], 0
    je stream_at_056f
    call DoFadeIn_
    mov dword ptr [esp + 0xdc], eax
stream_at_056f:
    call nextpage_
    mov eax, ebp
    call ReadFrame_
    test eax, eax
    {disp32} jne stream_at_04cc
stream_at_0583:
    call KB_KeyWaiting_
    test eax, eax
    je stream_at_0591
    call KB_Getch_
stream_at_0591:
    mov esi, dword ptr [esp + 0xd4]
    push esi
    call _AIL_release_sample_handle
    add esp, 4
    mov eax, dword ptr [esp + 0xc8]
    call _nfree_
    mov eax, dword ptr [esp + 0xcc]
    call _nfree_
    mov eax, ebp
    call fclose_
stream_at_05c0:
    {noimm8s} add esp, 0xe0
    {disp32} jmp stream_at_0336
ps_module_end:
