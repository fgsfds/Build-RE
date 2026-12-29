# Reconstructed sequence.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
precacheanims_:
    push ebx
    push edx
    xor ebx, ebx
    xor edx, edx
    jmp sequence_at_0018
sequence_at_0008:
    movsx eax, word ptr [edx + _ChunkPict]
    call loadtile_
    add edx, 2
    inc ebx
sequence_at_0018:
    movsx eax, word ptr [_chunks]
    cmp ebx, eax
    jl sequence_at_0008
    pop edx
    pop ebx
    ret
ReadSequence_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} sub esp, 0x1b0
    mov ebx, eax
    xor ah, ah
    mov edx, ebx
    mov byte ptr [esp + 0xc8], ah
    lea eax, [esp + 0xc8]
    call strcat_
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 2892
    lea eax, [esp + 0xc8]
    call strcat_
    {noimm8s} mov edx, 1
    lea eax, [esp + 0xc8]
    call kopen4load_
    mov ecx, eax
    test eax, eax
    {disp32} je sequence_at_0519
    {noimm8s} mov ebx, 2
    lea edx, [esp + 0x1ac]
    call kread_
    mov edx, dword ptr [esp + 0x1ac]
    {noimm8s} cmp dx, 0x4849
    {disp32} jb sequence_at_0512
    jbe sequence_at_00a6
    {noimm8s} cmp dx, 0x5344
    {disp32} jne sequence_at_0512
sequence_at_00a6:
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_centerx
    mov eax, ecx
    call kread_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_centery
    mov eax, ecx
    call kread_
    {noimm8s} mov ebx, 2
    lea edx, [esp + 0x1a8]
    mov eax, ecx
    call kread_
    mov edi, dword ptr [esp + 0x1a8]
    test di, di
    {disp32} jle sequence_at_04f9
    movsx eax, word ptr [_sequences]
    movsx edx, di
    add edx, eax
    {noimm8s} cmp edx, 0x1000
    {disp32} jge sequence_at_04f9
    {noimm8s} mov edx, OFFSET FLAT:_SeqBase
    movsx ebx, di
    add eax, eax
    add ebx, ebx
    add edx, eax
    mov eax, ecx
    call kread_
    movsx ebx, word ptr [esp + 0x1a8]
    movsx edx, word ptr [_sequences]
    mov eax, ecx
    add edx, edx
    add ebx, ebx
    {noimm8s} add edx, OFFSET FLAT:_SeqSize
    call kread_
    movsx ebx, word ptr [esp + 0x1a8]
    movsx eax, word ptr [_sequences]
    {noimm8s} mov edx, OFFSET FLAT:_SeqFlag
    add eax, eax
    add ebx, ebx
    add edx, eax
    mov eax, ecx
    call kread_
    xor edx, edx
    jmp sequence_at_0183
sequence_at_015d:
    movsx eax, word ptr [_sequences]
    movsx ebx, dx
    add eax, ebx
    mov bx, word ptr [_frames]
    mov si, word ptr [eax*2 + _SeqBase]
    add esi, ebx
    inc edx
    mov word ptr [eax*2 + _SeqBase], si
sequence_at_0183:
    cmp dx, word ptr [esp + 0x1a8]
    jl sequence_at_015d
    {noimm8s} mov ebx, 2
    lea edx, [esp + 0x194]
    mov eax, ecx
    mov di, word ptr [_frames]
    call kread_
    mov esi, dword ptr [esp + 0x194]
    test si, si
    {disp32} jle sequence_at_04e0
    movsx eax, word ptr [_frames]
    movsx edx, si
    add edx, eax
    {noimm8s} cmp edx, 0x4650
    {disp32} jge sequence_at_04e0
    {noimm8s} mov edx, OFFSET FLAT:_FrameBase
    movsx ebx, si
    add eax, eax
    add ebx, ebx
    add edx, eax
    mov eax, ecx
    call kread_
    movsx ebx, word ptr [esp + 0x194]
    movsx eax, word ptr [_frames]
    {noimm8s} mov edx, OFFSET FLAT:_FrameSize
    add eax, eax
    add ebx, ebx
    add edx, eax
    mov eax, ecx
    call kread_
    movsx ebx, word ptr [esp + 0x194]
    movsx eax, word ptr [_frames]
    {noimm8s} mov edx, OFFSET FLAT:_FrameFlag
    add eax, eax
    add ebx, ebx
    add edx, eax
    mov eax, ecx
    call kread_
    movsx ebx, word ptr [esp + 0x194]
    movsx eax, word ptr [_frames]
    {noimm8s} mov edx, 0xff
    add eax, eax
    add ebx, ebx
    {noimm8s} add eax, OFFSET FLAT:_FrameSound
    call memset_
    xor edx, edx
    jmp sequence_at_0272
sequence_at_024c:
    movsx ebx, word ptr [_frames]
    movsx eax, dx
    add eax, ebx
    mov bx, word ptr [_chunks]
    mov si, word ptr [eax*2 + _FrameBase]
    add esi, ebx
    inc edx
    mov word ptr [eax*2 + _FrameBase], si
sequence_at_0272:
    cmp dx, word ptr [esp + 0x194]
    jl sequence_at_024c
    {noimm8s} mov ebx, 2
    lea edx, [esp + 0x190]
    mov eax, ecx
    call kread_
    mov edx, dword ptr [esp + 0x190]
    test dx, dx
    {disp32} jl sequence_at_04ba
    movsx eax, word ptr [_chunks]
    movsx edx, dx
    add edx, eax
    {noimm8s} cmp edx, 0x5208
    {disp32} jge sequence_at_04ba
    movsx ebx, word ptr [esp + 0x190]
    {noimm8s} mov edx, OFFSET FLAT:_ChunkXpos
    add eax, eax
    add ebx, ebx
    add edx, eax
    mov eax, ecx
    call kread_
    movsx ebx, word ptr [esp + 0x190]
    movsx edx, word ptr [_chunks]
    mov eax, ecx
    add edx, edx
    add ebx, ebx
    {noimm8s} add edx, OFFSET FLAT:_ChunkYpos
    call kread_
    movsx ebx, word ptr [esp + 0x190]
    movsx eax, word ptr [_chunks]
    {noimm8s} mov edx, OFFSET FLAT:_ChunkPict
    add eax, eax
    add ebx, ebx
    add edx, eax
    mov eax, ecx
    call kread_
    movsx ebx, word ptr [esp + 0x190]
    movsx eax, word ptr [_chunks]
    {noimm8s} mov edx, OFFSET FLAT:_ChunkFlag
    add eax, eax
    add ebx, ebx
    add edx, eax
    mov eax, ecx
    call kread_
    xor edx, edx
    jmp sequence_at_0376
sequence_at_0337:
    movsx eax, word ptr [_chunks]
    movsx ebx, dx
    add eax, ebx
    mov bx, word ptr [_centerx]
    mov si, word ptr [eax*2 + _ChunkXpos]
    sub esi, ebx
    mov bx, word ptr [_centery]
    mov word ptr [eax*2 + _ChunkXpos], si
    mov si, word ptr [eax*2 + _ChunkYpos]
    sub esi, ebx
    inc edx
    mov word ptr [eax*2 + _ChunkYpos], si
sequence_at_0376:
    cmp dx, word ptr [esp + 0x190]
    jl sequence_at_0337
    mov eax, dword ptr [esp + 0x1a8]
    mov dx, word ptr [_sequences]
    mov bx, word ptr [_frames]
    add edx, eax
    mov eax, dword ptr [esp + 0x194]
    mov si, word ptr [_chunks]
    add ebx, eax
    add esi, dword ptr [esp + 0x190]
    movsx eax, bx
    mov word ptr [_sequences], dx
    mov word ptr [eax*2 + _FrameBase], si
    movsx eax, dx
    mov word ptr [_frames], bx
    mov word ptr [eax*2 + _SeqBase], bx
    movsx eax, word ptr [esp + 0x1ac]
    mov word ptr [_chunks], si
    {noimm8s} cmp eax, 0x5344
    {disp32} jne sequence_at_04a7
    {noimm8s} mov ebx, 2
    lea edx, [esp + 0x1a4]
    mov eax, ecx
    call kread_
    xor esi, esi
    jmp sequence_at_041a
sequence_at_0403:
    movsx eax, si
    imul eax, eax, 0xa
    mov edx, esp
    {noimm8s} mov ebx, 8
    add edx, eax
    mov eax, ecx
    inc esi
    call kread_
sequence_at_041a:
    cmp si, word ptr [esp + 0x1a4]
    jl sequence_at_0403
    {noimm8s} mov ebx, 2
    lea edx, [esp + 0x1a0]
    mov eax, ecx
    call kread_
    xor esi, esi
    jmp sequence_at_049d
sequence_at_043b:
    {noimm8s} mov ebx, 2
    lea edx, [esp + 0x19c]
    mov eax, ecx
    call kread_
    {noimm8s} mov ebx, 2
    lea edx, [esp + 0x198]
    mov eax, ecx
    call kread_
    mov eax, dword ptr [esp + 0x198]
    and ah, 1
    cwde
    imul edx, eax, 0xa
    mov eax, esp
    mov ebx, dword ptr [esp + 0x198]
    add eax, edx
    {noimm8s} and ebx, 0xfffffe00
    call LoadSound_
    movsx edx, di
    or ebx, eax
    movsx eax, word ptr [esp + 0x19c]
    add eax, edx
    inc esi
    mov word ptr [eax*2 + _FrameSound], bx
sequence_at_049d:
    cmp si, word ptr [esp + 0x1a0]
    jl sequence_at_043b
sequence_at_04a7:
    mov eax, ecx
    call kclose_
    mov eax, dword ptr [esp + 0x1a8]
    {disp32} jmp sequence_at_0530
sequence_at_04ba:
    cmp word ptr [esp + 0x190], 0
    jge sequence_at_04d4
    {noimm8s} push OFFSET FLAT:__nullarea + 2897
sequence_at_04ca:
    call printf_
sequence_at_04cf:
    add esp, 4
    jmp sequence_at_0527
sequence_at_04d4:
    {noimm8s} push OFFSET FLAT:__nullarea + 2919
sequence_at_04d9:
    call bail2dos_
    jmp sequence_at_04cf
sequence_at_04e0:
    cmp word ptr [esp + 0x194], 0
    jge sequence_at_04f2
    {noimm8s} push OFFSET FLAT:__nullarea + 2969
    jmp sequence_at_04ca
sequence_at_04f2:
    {noimm8s} push OFFSET FLAT:__nullarea + 2991
    jmp sequence_at_04d9
sequence_at_04f9:
    cmp word ptr [esp + 0x1a8], 0
    jge sequence_at_050b
    {noimm8s} push OFFSET FLAT:__nullarea + 3041
    jmp sequence_at_04ca
sequence_at_050b:
    {noimm8s} push OFFSET FLAT:__nullarea + 3066
    jmp sequence_at_04d9
sequence_at_0512:
    {noimm8s} push OFFSET FLAT:__nullarea + 3116
    jmp sequence_at_04ca
sequence_at_0519:
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 3147
    call printf_
    add esp, 8
sequence_at_0527:
    mov eax, ecx
    call kclose_
    xor eax, eax
sequence_at_0530:
    {noimm8s} add esp, 0x1b0
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
GetFirstSeqPicnum_:
    cwde
    movsx eax, word ptr [eax*2 + _SeqOffsets]
    movsx eax, word ptr [eax*2 + _SeqBase]
sequence_at_054d:
    mov ax, word ptr [eax*2 + _FrameBase]
    cwde
    mov ax, word ptr [eax*2 + _ChunkPict]
    ret
LoadSequences_:
    push ebx
    push ecx
    push edx
    push esi
    xor ebx, ebx
    jmp sequence_at_05a0
sequence_at_0567:
    mov edx, eax
    mov cx, word ptr [_sequences]
    shl edx, 2
    mov word ptr [eax*2 + _SeqOffsets], cx
    mov eax, dword ptr [edx + _SeqNames]
    call ReadSequence_
    test ax, ax
    jne sequence_at_059f
    mov ecx, dword ptr [edx + _SeqNames]
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 3169
    call printf_
    add esp, 8
sequence_at_059f:
    inc ebx
sequence_at_05a0:
    movsx eax, bx
    cmp eax, 0x4e
    jl sequence_at_0567
    {noimm8s} mov eax, 0x20
    call GetFirstSeqPicnum_
    mov word ptr [_nShadowPic], ax
    cwde
    mov ax, word ptr [eax*2 + _tilesizx]
    mov word ptr [_nShadowWidth], ax
    {noimm8s} mov eax, 0x26
    call GetFirstSeqPicnum_
    cwde
    mov ax, word ptr [eax*2 + _tilesizy]
    mov word ptr [_nFlameHeight], ax
    {noimm8s} mov eax, 0x3a
    call GetFirstSeqPicnum_
    mov word ptr [_nBackgroundPic], ax
    mov ax, word ptr [_SeqOffsets + 8]
    {noimm8s} add eax, 3
    cwde
    mov dx, word ptr [eax*2 + _SeqBase]
    mov ax, word ptr [eax*2 + _SeqSize]
    mov word ptr [_nPilotLightBase], dx
    mov word ptr [_nPilotLightCount], ax
    xor edx, edx
    {noimm8s} mov eax, 0x45
    mov word ptr [_nPilotLightFrame], dx
    call GetFirstSeqPicnum_
    movsx ecx, word ptr [_SeqOffsets + 138]
    mov word ptr [_nFontFirstChar], ax
    mov cx, word ptr [ecx*2 + _SeqSize]
    xor eax, eax
    jmp sequence_at_0666
sequence_at_0645:
    movsx edx, word ptr [_nFontFirstChar]
    movsx ebx, ax
    add edx, ebx
    mov esi, dword ptr [edx*4 + _picanm]
    {noimm8s} and esi, 0xff0000ff
    inc eax
    mov dword ptr [edx*4 + _picanm], esi
sequence_at_0666:
    cmp ax, cx
    jl sequence_at_0645
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
SpriteSequence_:
    push ecx
    push esi
    push edi
    push ebp
    mov ecx, eax
    mov esi, edx
    mov edi, ebx
    movsx ebx, ax
    imul ebx, ebx, 0x2b
    mov eax, dword ptr [_inity]
    sub eax, dword ptr [ebx + _tsprite + 4]
    mov ebp, dword ptr [ebx + _tsprite]
    mov edx, eax
    mov eax, dword ptr [_initx]
    sub eax, ebp
    call GetMyAngle_
    cwde
    movsx edx, word ptr [ebx + _tsprite + 23]
    sub edx, eax
    lea eax, [edx + 0x80]
    {noimm8s} and eax, 0x7ff
    sar eax, 8
    movsx edx, si
    cwde
    lea esi, [eax + edx]
    movsx edx, di
    movsx esi, word ptr [esi*2 + _SeqBase]
    add esi, edx
    add esi, esi
    mov si, word ptr [esi + _FrameBase]
    movsx eax, si
    add eax, eax
    mov dx, word ptr [eax + _ChunkFlag]
    xor dh, dh
    and dl, 1
    movsx edx, dx
    test edx, edx
    je sequence_at_0701
    mov al, byte ptr [eax + _ChunkXpos]
    mov byte ptr [ebx + _tsprite + 19], al
    or byte ptr [ebx + _tsprite + 12], 4
    jmp sequence_at_070f
sequence_at_0701:
    mov al, byte ptr [eax + _ChunkXpos]
    neg al
    mov byte ptr [ebx + _tsprite + 19], al
sequence_at_070f:
    movsx ebx, cx
    imul ebx, ebx, 0x2b
    movsx eax, si
    mov dl, byte ptr [eax*2 + _ChunkYpos]
    neg dl
    mov byte ptr [ebx + _tsprite + 20], dl
    mov dx, word ptr [eax*2 + _ChunkPict]
    mov eax, edx
    mov word ptr [ebx + _tsprite + 21], dx
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
DrawStatusSequence_:
    push ecx
    push esi
    push edi
    push ebx
    cwde
    movsx edi, dx
    movsx ebx, word ptr [eax*2 + _SeqBase]
    add edi, ebx
    add edi, edi
    mov si, word ptr [edi + _FrameBase]
    mov di, word ptr [edi + _FrameSize]
sequence_at_075f:
    dec edi
    test di, di
    {disp32} jl sequence_at_0811
    movsx edx, si
    {noimm8s} mov eax, 1
    movsx ebx, word ptr [edx*2 + _ChunkXpos]
    movsx ecx, word ptr [edx*2 + _ChunkYpos]
    {noimm8s} add ebx, 0xa0
    add ecx, 0x64
    mov dx, word ptr [edx*2 + _ChunkFlag]
    mov dword ptr [_laststatusx], ebx
    xor dh, dh
    movsx ebx, word ptr [esp]
    and dl, 1
    add ecx, ebx
    movsx edx, dx
    mov dword ptr [_laststatusy], ecx
    test edx, edx
    je sequence_at_07b5
    {noimm8s} mov eax, 9
sequence_at_07b5:
    movsx edx, si
    mov dx, word ptr [edx*2 + _ChunkFlag]
    xor dh, dh
    and dl, 2
    movsx edx, dx
    test edx, edx
    je sequence_at_07ce
    or al, 0x10
sequence_at_07ce:
    movsx edx, si
    mov dx, word ptr [edx*2 + _ChunkPict]
    mov word ptr [_laststatustile], dx
    cmp word ptr [_bHiRes], 0
    je sequence_at_07ec
    or al, 2
sequence_at_07ec:
    push 0
    movsx ebx, word ptr [_laststatustile]
    mov edx, dword ptr [_laststatusy]
    movsx eax, al
    xor ecx, ecx
    push eax
    mov eax, dword ptr [_laststatusx]
    inc esi
    call overwritesprite_
    {disp32} jmp sequence_at_075f
sequence_at_0811:
    add esp, 4
    pop edi
    pop esi
    pop ecx
    ret
DrawSequenceT_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    cwde
    movsx edi, dx
    movsx eax, word ptr [eax*2 + _SeqBase]
    add edi, eax
    mov si, word ptr [edi*2 + _FrameBase]
    mov di, word ptr [edi*2 + _FrameSize]
sequence_at_083e:
    dec edi
    test di, di
    {disp32} jl sequence_at_08bd
    movsx eax, si
    movsx ebx, word ptr [eax*2 + _ChunkXpos]
    mov ax, word ptr [eax*2 + _ChunkFlag]
    xor ah, ah
    {noimm8s} mov edx, 5
    and al, 1
    {noimm8s} add ebx, 0xa0
    cwde
    mov dword ptr [esp], ebx
    test eax, eax
    je sequence_at_0877
    {noimm8s} mov edx, 0xd
sequence_at_0877:
    movsx eax, si
    movsx ebp, word ptr [eax*2 + _ChunkYpos]
    mov ax, word ptr [eax*2 + _ChunkFlag]
    xor ah, ah
    and al, 2
    cwde
    add ebp, 0x64
    test eax, eax
    je sequence_at_0899
    or dl, 0x10
sequence_at_0899:
    push 0
    movsx eax, si
    movsx ebx, dl
    xor ecx, ecx
    push ebx
    mov ax, word ptr [eax*2 + _ChunkPict]
    mov edx, ebp
    movsx ebx, ax
    mov eax, dword ptr [esp + 8]
    inc esi
    call overwritesprite_
    jmp sequence_at_083e
sequence_at_08bd:
    add esp, 4
sequence_at_08c0:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
GetFrameFlag_:
    cwde
    movsx edx, dx
    movsx eax, word ptr [eax*2 + _SeqBase]
    add eax, edx
    mov ax, word ptr [eax*2 + _FrameFlag]
    ret
DrawPilotLightSeq_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    push eax
    push edx
    mov eax, dword ptr [_nLocalPlayer]
    movsx eax, word ptr [eax*2 + _nPlayerViewSect]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    {disp32} jne sequence_at_09c3
    mov ax, word ptr [_nPilotLightFrame]
    add ax, word ptr [_nPilotLightBase]
    movsx edi, ax
    mov si, word ptr [edi*2 + _FrameBase]
    mov di, word ptr [edi*2 + _FrameSize]
sequence_at_092c:
    dec edi
    test di, di
    {disp32} jl sequence_at_09c3
    {noimm8s} mov ebx, 2
    movsx edx, word ptr [esp + 4]
    movsx eax, si
    {noimm8s} add edx, 0xa0
    movsx ecx, word ptr [eax*2 + _ChunkXpos]
    mov word ptr [esp + 8], bx
    lea ebx, [edx + ecx]
    movsx ecx, word ptr [esp]
    movsx edx, word ptr [eax*2 + _ChunkYpos]
    add ecx, 0x64
    add edx, ecx
    mov ecx, dword ptr [_windowy2]
    push ecx
    mov ebp, dword ptr [_windowx2]
    push ebp
    mov ecx, dword ptr [_windowy1]
    push ecx
    mov ebp, dword ptr [_windowx1]
    push ebp
    movsx ecx, byte ptr [esp + 0x18]
    push ecx
    push 1
    mov ax, word ptr [eax*2 + _ChunkPict]
    push -0x7f
    cwde
    push eax
    mov ax, word ptr [_nPlayerDAng]
    neg eax
    shl eax, 3
    and ah, 7
    shl edx, 0x10
    movsx ecx, ax
    mov eax, ebx
    {noimm8s} mov ebx, 0x10000
    shl eax, 0x10
    inc esi
    call rotatesprite_
    {disp32} jmp sequence_at_092c
sequence_at_09c3:
    add esp, 0xc
    {disp32} jmp sequence_at_08c0
DrawGunSequence_:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push ebx
    push ecx
    cwde
    add dx, word ptr [eax*2 + _SeqBase]
    movsx eax, dx
    mov si, word ptr [eax*2 + _FrameBase]
    mov di, word ptr [eax*2 + _FrameSize]
    mov ax, word ptr [eax*2 + _FrameFlag]
    mov dword ptr [esp + 0xc], eax
    xor ah, ah
    and al, 4
    mov dword ptr [esp + 0x10], eax
sequence_at_0a03:
    dec edi
    test di, di
    {disp32} jl sequence_at_0abf
    movsx edx, si
    movsx ebx, word ptr [edx*2 + _ChunkXpos]
    mov dx, word ptr [edx*2 + _ChunkFlag]
    xor dh, dh
    {noimm8s} mov eax, 3
    and dl, 1
    {noimm8s} add ebx, 0xa0
    movsx edx, dx
    mov dword ptr [esp + 8], ebx
    test edx, edx
    je sequence_at_0a40
    {noimm8s} mov eax, 0xb
sequence_at_0a40:
    movsx edx, si
    movsx ebx, word ptr [edx*2 + _ChunkYpos]
    mov dx, word ptr [edx*2 + _ChunkFlag]
    xor dh, dh
    and dl, 2
    movsx edx, dx
    lea ebp, [ebx + 0x64]
    test edx, edx
    je sequence_at_0a64
    or al, 0x10
sequence_at_0a64:
    movsx edx, si
    mov bx, word ptr [edx*2 + _ChunkPict]
    movsx edx, word ptr [esp + 0x10]
    test edx, edx
    je sequence_at_0a7d
    mov byte ptr [esp + 0x24], 0x9c
sequence_at_0a7d:
    mov edx, dword ptr [_nLocalPlayer]
    cmp word ptr [edx*2 + _nPlayerInvisible], 0
    je sequence_at_0a90
    or al, 4
sequence_at_0a90:
    movsx edx, byte ptr [esp + 0x28]
    movsx ecx, byte ptr [esp + 0x24]
    movsx eax, al
    push edx
    movsx edx, word ptr [esp + 4]
    push eax
    movsx eax, word ptr [esp + 0xc]
    add edx, ebp
    mov ebp, dword ptr [esp + 0x10]
    movsx ebx, bx
    add eax, ebp
    inc esi
    call overwritesprite_
    {disp32} jmp sequence_at_0a03
sequence_at_0abf:
    mov eax, dword ptr [esp + 0xc]
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 8
FillSequence_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    cwde
    movsx edi, dx
    movsx eax, word ptr [eax*2 + _SeqBase]
    add edi, eax
    mov si, word ptr [edi*2 + _FrameBase]
    mov di, word ptr [edi*2 + _FrameSize]
sequence_at_0af2:
    dec edi
    test di, di
    {disp32} jl sequence_at_08bd
    movsx eax, si
    movsx ebx, word ptr [eax*2 + _ChunkXpos]
    mov ax, word ptr [eax*2 + _ChunkFlag]
    xor ah, ah
    {noimm8s} mov edx, 1
    and al, 1
    {noimm8s} add ebx, 0xa0
    cwde
    mov dword ptr [esp], ebx
    test eax, eax
    je sequence_at_0b2b
    {noimm8s} mov edx, 9
sequence_at_0b2b:
    movsx eax, si
    movsx ebp, word ptr [eax*2 + _ChunkYpos]
    mov ax, word ptr [eax*2 + _ChunkFlag]
    xor ah, ah
    and al, 2
    cwde
    add ebp, 0x64
    test eax, eax
    je sequence_at_0b4d
    or dl, 0x10
sequence_at_0b4d:
    push 0
    {noimm8s} mov ecx, 0xffffffc1
    movsx ebx, dl
    movsx eax, si
    push ebx
    mov ax, word ptr [eax*2 + _ChunkPict]
    mov edx, ebp
    movsx ebx, ax
    mov eax, dword ptr [esp + 8]
    inc esi
    call overwritesprite_
    {disp32} jmp sequence_at_0af2
GetFrameSound_:
    cwde
    movsx edx, dx
    movsx eax, word ptr [eax*2 + _SeqBase]
    add eax, edx
    mov ax, word ptr [eax*2 + _FrameSound]
    ret
MoveSequence_:
    push ecx
    mov ecx, eax
    movsx eax, dx
    movsx edx, bx
    movsx eax, word ptr [eax*2 + _SeqBase]
    add eax, edx
    mov ax, word ptr [eax*2 + _FrameSound]
    movsx edx, ax
    cmp edx, -1
    je sequence_at_0bd1
    movsx edx, cx
    cmp edx, -1
    jle sequence_at_0bc5
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    pop ecx
    ret
sequence_at_0bc5:
    {noimm8s} and eax, 0xffff
    xor edx, edx
    call PlayLocalSound_
sequence_at_0bd1:
    pop ecx
    ret
GetSeqPicnum2_:
    cwde
    add dx, word ptr [eax*2 + _SeqBase]
    movsx eax, dx
    {disp32} jmp sequence_at_054d
GetSeqPicnum_:
    cwde
    add dx, word ptr [eax*2 + _SeqOffsets]
    movsx eax, dx
    add bx, word ptr [eax*2 + _SeqBase]
    movsx eax, bx
    {disp32} jmp sequence_at_054d
PlotArrowSequence_:
    push ecx
    push esi
    push edi
    sub esp, 0x10
    mov esi, eax
    mov dword ptr [esp + 4], edx
    mov ecx, ebx
    movsx ebx, ax
    imul ebx, ebx, 0x2b
    mov eax, dword ptr [_nCameray]
    sub eax, dword ptr [ebx + _tsprite + 4]
    mov edi, dword ptr [ebx + _tsprite]
    mov edx, eax
    mov eax, dword ptr [_nCamerax]
    sub eax, edi
    call GetMyAngle_
    movsx edx, word ptr [ebx + _tsprite + 23]
    cwde
    {noimm8s} add edx, 0x200
    sub edx, eax
    lea eax, [edx + 0x80]
    {noimm8s} and eax, 0x7ff
    sar eax, 8
    movsx edx, word ptr [esp + 4]
    mov edi, eax
    cwde
    add eax, edx
    add cx, word ptr [eax*2 + _SeqBase]
    movsx eax, cx
    and edi, 3
    mov dx, word ptr [eax*2 + _FrameBase]
    mov ax, word ptr [eax*2 + _FrameSize]
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp], eax
    mov al, byte ptr [ebx + _tsprite + 14]
    mov dx, word ptr [ebx + _tsprite + 12]
    mov byte ptr [esp + 0xc], al
    movsx eax, di
    or dl, 0x80
    test eax, eax
    je sequence_at_0ca0
    or dl, 0x18
    jmp sequence_at_0ca3
sequence_at_0ca0:
    and dl, 0xe7
sequence_at_0ca3:
    movsx eax, cx
    mov ax, word ptr [eax*2 + _FrameFlag]
    xor ah, ah
    and al, 4
    cwde
    test eax, eax
    je sequence_at_0cbc
    sub byte ptr [esp + 0xc], 0x64
sequence_at_0cbc:
    movsx eax, si
    imul eax, eax, 0x2b
    mov word ptr [eax + _tsprite + 12], dx
    mov dl, byte ptr [esp + 0xc]
    movsx ebx, word ptr [esp + 8]
    mov byte ptr [eax + _tsprite + 14], dl
    mov edx, dword ptr [esp]
    add ebx, ebx
    mov word ptr [eax + _tsprite + 35], dx
    mov dx, word ptr [ebx + _ChunkFlag]
    xor dh, dh
    and dl, 1
    movsx edx, dx
    mov cx, word ptr [ebx + _ChunkPict]
    test edx, edx
    je sequence_at_0d13
    mov dl, byte ptr [ebx + _ChunkXpos]
    mov byte ptr [eax + _tsprite + 19], dl
    or byte ptr [eax + _tsprite + 12], 4
    jmp sequence_at_0d21
sequence_at_0d13:
    mov dl, byte ptr [ebx + _ChunkXpos]
    neg dl
    mov byte ptr [eax + _tsprite + 19], dl
sequence_at_0d21:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    movsx eax, word ptr [esp + 8]
    mov dl, byte ptr [eax*2 + _ChunkYpos]
    neg dl
    mov ax, word ptr [eax*2 + _ChunkPict]
    mov byte ptr [ebx + _tsprite + 20], dl
    mov word ptr [ebx + _tsprite + 21], ax
    mov eax, ecx
    add esp, 0x10
    pop edi
    pop esi
    pop ecx
    ret
PlotSequence_:
    push esi
    push edi
    push ebp
    sub esp, 0x10
    push eax
    mov edi, edx
    mov esi, ecx
    movsx ecx, ax
    imul ecx, ecx, 0x2b
    mov eax, dword ptr [_nCameray]
    sub eax, dword ptr [ecx + _tsprite + 4]
    mov ebp, dword ptr [ecx + _tsprite]
    mov edx, eax
    mov eax, dword ptr [_nCamerax]
    sub eax, ebp
    call GetMyAngle_
    mov edx, esi
    xor dh, dh
    and dl, 1
    movsx edx, dx
    test edx, edx
    je sequence_at_0d95
    xor edx, edx
    jmp sequence_at_0daf
sequence_at_0d95:
    cwde
    movsx edx, word ptr [ecx + _tsprite + 23]
    sub edx, eax
    lea eax, [edx + 0x80]
    {noimm8s} and eax, 0x7ff
    sar eax, 8
    mov edx, eax
sequence_at_0daf:
    movsx eax, di
    movsx edx, dx
    mov cx, word ptr [eax*2 + _SeqBase]
    add eax, edx
    mov dx, word ptr [eax*2 + _SeqBase]
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    mov al, byte ptr [eax + _tsprite + 14]
    add ecx, ebx
    mov byte ptr [esp + 0x10], al
    movsx eax, cx
    mov ax, word ptr [eax*2 + _FrameFlag]
    add ebx, edx
    xor ah, ah
    movsx edi, bx
    and al, 4
    mov bx, word ptr [edi*2 + _FrameBase]
    cwde
    mov di, word ptr [edi*2 + _FrameSize]
    test eax, eax
    je sequence_at_0e08
    sub byte ptr [esp + 0x10], 0x64
sequence_at_0e08:
    movsx eax, bx
    mov ax, word ptr [eax*2 + _ChunkPict]
    {noimm8s} and esi, 0x100
    mov dword ptr [esp + 8], eax
    movsx eax, si
    test eax, eax
    je sequence_at_0e2b
    {noimm8s} mov edx, 0xfffffffd
    jmp sequence_at_0e30
sequence_at_0e2b:
    {noimm8s} mov edx, 0x64
sequence_at_0e30:
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    mov esi, edi
    inc esi
    mov ecx, dword ptr [_spritesortcnt]
    add esi, edx
    inc edx
    mov ax, word ptr [eax + _tsprite + 31]
    mov dword ptr [esp + 0xc], edx
    mov dword ptr [esp + 4], eax
    imul eax, ecx, 0x2b
sequence_at_0e55:
    mov ecx, dword ptr [esp + 0xc]
    dec esi
    dec edi
    cmp si, cx
    {disp32} jl sequence_at_0f71
    movsx edx, word ptr [esp]
    imul edx, edx, 0x2b
    mov ecx, dword ptr [edx + _tsprite]
    mov dword ptr [eax + _tsprite], ecx
    mov ecx, dword ptr [edx + _tsprite + 4]
    mov dword ptr [eax + _tsprite + 4], ecx
    mov ecx, dword ptr [edx + _tsprite + 8]
    mov dword ptr [eax + _tsprite + 8], ecx
    mov cl, byte ptr [esp + 0x10]
    mov byte ptr [eax + _tsprite + 14], cl
    mov cl, byte ptr [edx + _tsprite + 15]
    mov byte ptr [eax + _tsprite + 15], cl
    mov cl, byte ptr [edx + _tsprite + 17]
    mov byte ptr [eax + _tsprite + 17], cl
    mov cl, byte ptr [edx + _tsprite + 18]
    mov byte ptr [eax + _tsprite + 18], cl
    mov cx, word ptr [edx + _tsprite + 23]
    mov word ptr [eax + _tsprite + 23], cx
    mov cx, word ptr [edx + _tsprite + 31]
    mov word ptr [eax + _tsprite + 31], cx
    mov cx, word ptr [edx + _tsprite + 33]
    mov word ptr [eax + _tsprite + 33], cx
    mov dx, word ptr [edx + _tsprite + 12]
    or dl, 0x80
    mov word ptr [eax + _tsprite + 12], dx
    movsx edx, bx
    add edx, edx
    mov cx, word ptr [edx + _ChunkFlag]
    xor ch, ch
    and cl, 1
    movsx ecx, cx
    mov word ptr [eax + _tsprite + 35], si
    test ecx, ecx
    je sequence_at_0f2c
    mov dl, byte ptr [edx + _ChunkXpos]
    mov byte ptr [eax + _tsprite + 19], dl
    or byte ptr [eax + _tsprite + 12], 4
    jmp sequence_at_0f3a
sequence_at_0f2c:
    mov dl, byte ptr [edx + _ChunkXpos]
    neg dl
    mov byte ptr [eax + _tsprite + 19], dl
sequence_at_0f3a:
    movsx edx, bx
    mov cl, byte ptr [edx*2 + _ChunkYpos]
    add eax, 0x2b
    neg cl
    inc ebx
    mov byte ptr [eax + _wall + 262121], cl
    mov ecx, dword ptr [_spritesortcnt]
    mov dx, word ptr [edx*2 + _ChunkPict]
    inc ecx
    mov word ptr [eax + _wall + 262122], dx
    mov dword ptr [_spritesortcnt], ecx
    {disp32} jmp sequence_at_0e55
sequence_at_0f71:
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _tsprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} je sequence_at_107a
    movsx eax, word ptr [esp + 4]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    cmp eax, 0x64
    jne sequence_at_0fae
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} jne sequence_at_107a
sequence_at_0fae:
    movsx ecx, word ptr [esp]
    imul ecx, ecx, 0x2b
    movsx edx, word ptr [ecx + _tsprite + 33]
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov edi, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, dword ptr [_nLocalPlayer]
    mov ebp, dword ptr [_initz]
    movsx eax, word ptr [eax*2 + _eyelevel]
    add eax, ebp
    cmp edi, eax
    {disp32} jle sequence_at_106f
    mov ax, word ptr [_nShadowPic]
    mov word ptr [ecx + _tsprite + 21], ax
    movsx eax, word ptr [esp + 8]
    movsx edx, word ptr [eax*2 + _tilesizx]
    shl edx, 5
    movsx ebx, word ptr [_nShadowWidth]
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov edx, eax
    mov ebx, dword ptr [ecx + _tsprite + 8]
    mov eax, edi
    sub eax, ebx
    movsx edx, dx
    sar eax, 0xa
    sub edx, eax
    movsx eax, dx
    cmp eax, 1
    jge sequence_at_1033
    {noimm8s} mov edx, 1
sequence_at_1033:
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    {noimm8s} mov ebx, 0x22
    inc edi
    mov word ptr [eax + _tsprite + 12], bx
    mov dword ptr [eax + _tsprite + 8], edi
    mov byte ptr [eax + _tsprite + 18], dl
    {noimm8s} mov ecx, 0xfffffffd
    mov byte ptr [eax + _tsprite + 17], dl
    mov word ptr [eax + _tsprite + 35], cx
    xor dl, dl
    mov byte ptr [eax + _tsprite + 15], dl
    jmp sequence_at_108a
sequence_at_106f:
    {noimm8s} mov word ptr [ecx + _tsprite + 31], 0xffff
    jmp sequence_at_108a
sequence_at_107a:
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _tsprite + 31], 0xffff
sequence_at_108a:
    mov eax, dword ptr [esp + 8]
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ps_module_end:
