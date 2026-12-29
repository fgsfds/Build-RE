# Reconstructed status.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
BuildStatusAnim_:
    push ebx
    push ecx
    push esi
    push edi
    mov esi, eax
    mov ebx, edx
    mov dx, word ptr [_nAnimsFree]
    test dx, dx
    jg status_at_001e
    {noimm8s} mov eax, 0xffffffff
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
status_at_001e:
    mov ecx, edx
    dec ecx
    movsx eax, cx
    mov word ptr [_nAnimsFree], cx
    mov al, byte ptr [eax + _StatusAnimsFree]
    {noimm8s} and eax, 0xff
    mov byte ptr [eax*8 + _StatusAnim + 6], 0xff
    mov cl, byte ptr [_nLastAnim]
    mov di, word ptr [_nLastAnim]
    mov byte ptr [eax*8 + _StatusAnim + 7], cl
    test di, di
    jl status_at_0063
    movsx edx, di
    mov byte ptr [edx*8 + _StatusAnim + 6], al
    jmp status_at_0069
status_at_0063:
    mov word ptr [_nFirstAnim], ax
status_at_0069:
    mov word ptr [_nLastAnim], ax
    xor ecx, ecx
    mov word ptr [eax*8 + _StatusAnim], si
    mov si, word ptr [_numpages]
    mov word ptr [eax*8 + _StatusAnim + 2], cx
    mov byte ptr [eax + _StatusAnimFlags], bl
    mov word ptr [eax*8 + _StatusAnim + 4], si
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
RefreshStatus_:
    push ebx
    push ecx
    push edx
    push esi
    mov ebx, dword ptr [_nLocalPlayer]
    mov bx, word ptr [ebx*2 + _nPlayerLives]
    test bx, bx
    jl status_at_00ba
    movsx eax, bx
    cmp eax, 5
    jle status_at_00ce
status_at_00ba:
    mov edx, dword ptr [_nLocalPlayer]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 14400
    call bail2dos_
    add esp, 8
status_at_00ce:
    add ebx, ebx
    {noimm8s} add ebx, 0x91
    xor edx, edx
    movsx eax, bx
    call BuildStatusAnim_
    mov ecx, dword ptr [_nLocalPlayer]
    shl ecx, 6
    mov cx, word ptr [ecx + _PlayerList + 20]
    xor ebx, ebx
    mov esi, ebx
    add esi, ebx
    {noimm8s} and ecx, 0xffff
    add esi, 0x25
status_at_00ff:
    test ch, 0x10
    je status_at_010e
    movsx eax, si
    xor edx, edx
    call BuildStatusAnim_
status_at_010e:
    sar ecx, 1
    inc ebx
    add esi, 2
    cmp ebx, 4
    jl status_at_00ff
    mov ax, word ptr [_numpages]
    mov edx, dword ptr [_nLocalPlayer]
    mov word ptr [_barpages], ax
    movsx edx, word ptr [edx*2 + _nPlayerItem]
    mov eax, dword ptr [_nLocalPlayer]
    call SetPlayerItem_
    xor eax, eax
    call SetHealthFrame_
    call SetMagicFrame_
    call SetAirFrame_
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
InitStatus_:
    push ebx
    push ecx
    push edx
    mov ax, word ptr [_SeqOffsets + 52]
    xor ebx, ebx
    movsx edx, ax
    mov word ptr [_nStatusSeqOffset], ax
    mov ax, word ptr [edx*2 + _SeqSize + 2]
    {noimm8s} mov edx, 1
    mov word ptr [_nHealthFrames], ax
    {noimm8s} mov eax, 0x1a
    call GetSeqPicnum_
    movsx ebx, word ptr [_nStatusSeqOffset]
    mov dx, word ptr [ebx*2 + _SeqSize + 258]
    mov word ptr [_nMagicFrames], dx
    xor edx, edx
    mov word ptr [_nHealthFrame], dx
    mov word ptr [_nMagicFrame], dx
    mov word ptr [_nHealthLevel], dx
    mov word ptr [_nMagicLevel], dx
    movsx edx, ax
    mov ax, word ptr [edx*2 + _tilesizy]
    mov word ptr [_nMeterRange], ax
    movsx ecx, ax
    {noimm8s} mov eax, 0x3e8
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    mov dword ptr [_magicperline], eax
    {noimm8s} mov eax, 0x320
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    mov dword ptr [_healthperline], eax
    movsx edx, word ptr [ebx*2 + _SeqSize + 266]
    {noimm8s} mov eax, 0x64
    mov dword ptr [_nAirFrames], edx
    mov ebx, edx
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov ecx, 6
    mov dword ptr [_airperline], eax
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_nDigit
    mov dword ptr [_nCounter], edx
    mov dword ptr [_nCounterDest], edx
    call __STOSB
    xor eax, eax
    call SetCounter_
    xor eax, eax
    xor edx, edx
    call SetHealthFrame_
    call SetMagicFrame_
status_at_0241:
    mov byte ptr [edx + _StatusAnimsFree], dl
    inc edx
    cmp edx, 0x32
    jl status_at_0241
    {noimm8s} mov eax, 0xffffffff
    mov word ptr [_nLastAnim], ax
    mov word ptr [_nFirstAnim], ax
    mov word ptr [_nItemSeq], ax
    mov ax, word ptr [_nScreenWidth]
    mov word ptr [_nAnimsFree], dx
    {noimm8s} {load} sub eax, 0x140
    xor ecx, ecx
    mov word ptr [_statusx], ax
    mov ax, word ptr [_nScreenHeight]
    mov word ptr [_textpages], cx
    {noimm8s} {load} sub eax, 0xc8
    mov word ptr [_message_timer], cx
    mov word ptr [_statusy], ax
    pop edx
    pop ecx
    pop ebx
    ret
MoveStatusAnims_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    mov ax, word ptr [_nFirstAnim]
status_at_02b1:
    mov dword ptr [esp], eax
    movsx esi, word ptr [esp]
    cmp esi, -1
    {disp32} je status_at_0338
    mov ecx, esi
    shl ecx, 3
    mov ax, word ptr [_nStatusSeqOffset]
    add ax, word ptr [ecx + _StatusAnim]
    movsx ebx, word ptr [ecx + _StatusAnim + 2]
    movsx edi, ax
    {noimm8s} mov eax, 0xffffffff
    mov edx, edi
    call MoveSequence_
    mov bx, word ptr [ecx + _StatusAnim + 2]
    lea eax, [edi + edi]
    inc ebx
    mov di, word ptr [eax + _SeqSize]
    mov word ptr [ecx + _StatusAnim + 2], bx
    cmp bx, di
    jl status_at_0326
    mov bl, byte ptr [esi + _StatusAnimFlags]
    and bl, 0x10
    {noimm8s} and ebx, 0xff
    je status_at_031c
    xor eax, eax
    jmp status_at_031f
status_at_031c:
    mov eax, edi
    dec eax
status_at_031f:
    mov word ptr [ecx + _StatusAnim + 2], ax
status_at_0326:
    movsx eax, word ptr [esp]
    movsx ax, byte ptr [eax*8 + _StatusAnim + 6]
    {disp32} jmp status_at_02b1
status_at_0338:
    add esp, 4
    {disp32} jmp status_at_0bdf
DestroyStatusAnim_:
    push ebx
    push ecx
    push edx
    movsx ebx, ax
    movsx dx, byte ptr [ebx*8 + _StatusAnim + 6]
    movsx bx, byte ptr [ebx*8 + _StatusAnim + 7]
    test bx, bx
    jl status_at_0367
    movsx ecx, bx
    mov byte ptr [ecx*8 + _StatusAnim + 6], dl
status_at_0367:
    test dx, dx
    jl status_at_0376
    movsx ecx, dx
    mov byte ptr [ecx*8 + _StatusAnim + 7], bl
status_at_0376:
    cmp ax, word ptr [_nFirstAnim]
    jne status_at_0386
    mov word ptr [_nFirstAnim], dx
status_at_0386:
    cmp ax, word ptr [_nLastAnim]
    jne status_at_0396
    mov word ptr [_nLastAnim], bx
status_at_0396:
    mov dx, word ptr [_nAnimsFree]
    movsx ebx, dx
    inc edx
    mov byte ptr [ebx + _StatusAnimsFree], al
    mov word ptr [_nAnimsFree], dx
    pop edx
    pop ecx
    pop ebx
    ret
DrawStatusAnims_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    mov ax, word ptr [_nFirstAnim]
status_at_03c0:
    movsx esi, ax
    cmp esi, -1
    {disp32} je status_at_0338
    mov ecx, esi
    shl ecx, 3
    movsx ax, byte ptr [ecx + _StatusAnim + 6]
    mov dx, word ptr [ecx + _StatusAnim]
    mov dword ptr [esp], eax
    mov ax, word ptr [_nStatusSeqOffset]
    add eax, edx
    xor ebx, ebx
    movsx edi, ax
    movsx edx, word ptr [ecx + _StatusAnim + 2]
    mov eax, edi
    call DrawStatusSequence_
    movsx edx, word ptr [edi*2 + _SeqSize]
    movsx eax, word ptr [ecx + _StatusAnim + 2]
    dec edx
    cmp eax, edx
    jl status_at_043d
    mov al, byte ptr [esi + _StatusAnimFlags]
    xor edx, edx
    and al, 0x10
    mov dl, al
    test edx, edx
    jne status_at_043d
    mov bx, word ptr [ecx + _StatusAnim + 4]
    dec ebx
    mov word ptr [ecx + _StatusAnim + 4], bx
    test bx, bx
    jg status_at_043d
    mov eax, esi
    call DestroyStatusAnim_
status_at_043d:
    mov eax, dword ptr [esp]
    {disp32} jmp status_at_03c0
SetMagicFrame_:
    push ebx
    push ecx
    push edx
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 22]
    {noimm8s} mov eax, 0x3e8
    sub eax, edx
    mov edx, eax
    mov ebx, dword ptr [_magicperline]
    sar edx, 0x1f
    idiv ebx
    mov dx, word ptr [_nMeterRange]
    mov word ptr [_nMagicLevel], ax
    cmp ax, dx
    jl status_at_0486
    mov eax, edx
    dec eax
    mov word ptr [_nMagicLevel], ax
status_at_0486:
    cmp word ptr [_nMagicLevel], 0
    jge status_at_0499
    xor ecx, ecx
    mov word ptr [_nMagicLevel], cx
status_at_0499:
    call SetItemSeq_
    pop edx
    pop ecx
    pop ebx
    ret
SetHealthFrame_:
    push ebx
    push ecx
    push edx
    push esi
    mov ebx, eax
    mov edx, dword ptr [_nLocalPlayer]
    shl edx, 6
    {noimm8s} mov eax, 0x320
    movsx edx, word ptr [edx + _PlayerList]
    sub eax, edx
    mov edx, eax
    mov ecx, dword ptr [_healthperline]
    sar edx, 0x1f
    idiv ecx
    mov dx, word ptr [_nMeterRange]
    mov word ptr [_nHealthLevel], ax
    cmp ax, dx
    jl status_at_04e7
    mov eax, edx
    dec eax
    mov word ptr [_nHealthLevel], ax
status_at_04e7:
    cmp word ptr [_nHealthLevel], 0
    jge status_at_04fa
    xor esi, esi
    mov word ptr [_nHealthLevel], si
status_at_04fa:
    test bx, bx
    jge status_at_050b
    {noimm8s} mov eax, 4
    xor edx, edx
    call BuildStatusAnim_
status_at_050b:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
SetAirFrame_:
    push ebx
    push ecx
    push edx
    mov edx, dword ptr [_nLocalPlayer]
    shl edx, 6
    movsx edx, word ptr [edx + _PlayerList + 14]
    mov ebx, dword ptr [_airperline]
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov ecx, dword ptr [_nAirFrames]
    mov word ptr [_airframe], ax
    cwde
    cmp eax, ecx
    jl status_at_0550
    mov ax, word ptr [_nAirFrames]
    dec eax
    mov word ptr [_airframe], ax
    jmp status_at_0563
status_at_0550:
    cmp word ptr [_airframe], 0
    jge status_at_0563
    xor ebx, ebx
    mov word ptr [_airframe], bx
status_at_0563:
    mov ax, word ptr [_numpages]
    mov word ptr [_airpages], ax
    pop edx
    pop ecx
    pop ebx
    ret
SetCounter_:
    push edx
    movsx edx, ax
    {noimm8s} cmp edx, 0x3e7
    jle status_at_0586
    {noimm8s} mov eax, 0x3e7
    jmp status_at_058d
status_at_0586:
    test ax, ax
    jge status_at_058d
    xor eax, eax
status_at_058d:
    cwde
    mov dword ptr [_nCounterDest], eax
    pop edx
    ret
SetCounterImmediate_:
    cwde
    call SetCounter_
    mov eax, dword ptr [_nCounterDest]
    mov dword ptr [_nCounter], eax
SetCounterDigits_:
    push ebx
    push edx
    mov eax, dword ptr [_nCounter]
    mov edx, eax
    {noimm8s} mov ebx, 0x64
    sar edx, 0x1f
    idiv ebx
    mov edx, eax
    {noimm8s} mov ebx, 0xa
    sar edx, 0x1f
    idiv ebx
    mov eax, edx
    shl edx, 2
    sub edx, eax
    mov eax, dword ptr [_nCounter]
    mov word ptr [_nDigit + 4], dx
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    mov eax, edx
    shl edx, 2
    sub edx, eax
    mov eax, dword ptr [_nCounter]
    mov word ptr [_nDigit + 2], dx
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    mov eax, edx
    shl edx, 2
    sub edx, eax
    mov ax, word ptr [_numpages]
    mov word ptr [_nDigit], dx
    mov word ptr [_ammopages], ax
    pop edx
    pop ebx
    ret
status_at_061c:
    xor esi, esi
    mov word ptr [_nItemAltSeq], si
status_at_0625:
    mov ax, word ptr [_nItemAltSeq]
    add ebx, eax
    xor eax, eax
    movsx edx, word ptr [_nStatusSeqOffset]
    mov word ptr [_nItemFrame], ax
    movsx eax, bx
    add eax, edx
    mov ax, word ptr [eax*2 + _SeqSize]
    mov word ptr [_nItemSeq], bx
    mov word ptr [_nItemFrames], ax
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
SetItemSeq_:
    mov eax, dword ptr [_nLocalPlayer]
    mov ax, word ptr [eax*2 + _nPlayerItem]
    test ax, ax
    jl status_at_06af
    cwde
    movsx eax, word ptr [eax*2 + _nItemSeqOffset]
SetItemSeq2_:
    push ebx
    push ecx
    push edx
    push esi
    mov ebx, eax
    mov eax, dword ptr [_nLocalPlayer]
    movsx edx, word ptr [eax*2 + _nPlayerItem]
    shl eax, 6
    mov cx, word ptr [edx*2 + _nItemMagic]
    cmp cx, word ptr [eax + _PlayerList + 22]
    {disp32} jle status_at_061c
    {noimm8s} mov word ptr [_nItemAltSeq], 2
    {disp32} jmp status_at_0625
status_at_06af:
    {noimm8s} mov word ptr [_nItemSeq], 0xffff
    ret
SetPlayerItem_:
    push ebx
    push ecx
    movsx ebx, ax
    mov ecx, dword ptr [_nLocalPlayer]
    mov word ptr [ebx*2 + _nPlayerItem], dx
    cmp ebx, ecx
    jne status_at_06fa
    call SetItemSeq_
    test dx, dx
    jl status_at_06fa
    mov eax, ecx
    movsx ebx, dx
    shl eax, 6
    movsx ax, byte ptr [ebx + eax + _PlayerList + 24]
    add eax, eax
    {noimm8s} add eax, 0x9c
    xor edx, edx
    cwde
    call BuildStatusAnim_
status_at_06fa:
    pop ecx
    pop ebx
    ret
SetNextItem_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    cwde
    {noimm8s} mov edx, 6
    mov ax, word ptr [eax*2 + _nPlayerItem]
status_at_0711:
    inc eax
    movsx ebx, ax
    cmp ebx, 6
    jne status_at_071c
    xor eax, eax
status_at_071c:
    movsx ecx, si
    movsx ebx, ax
    shl ecx, 6
    cmp byte ptr [ecx + ebx + _PlayerList + 24], 0
    jne status_at_0735
    dec edx
    test dx, dx
    jg status_at_0711
status_at_0735:
    test dx, dx
    jle status_at_0745
    movsx edx, ax
    movsx eax, si
    call SetPlayerItem_
status_at_0745:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
SetPrevItem_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    cwde
    mov ax, word ptr [eax*2 + _nPlayerItem]
    movsx edx, ax
    cmp edx, -1
    je status_at_079a
    {noimm8s} mov edx, 6
status_at_0766:
    dec eax
    test ax, ax
    jge status_at_0771
    {noimm8s} mov eax, 5
status_at_0771:
    movsx ecx, si
    movsx ebx, ax
    shl ecx, 6
    cmp byte ptr [ecx + ebx + _PlayerList + 24], 0
    jne status_at_078a
    dec edx
    test dx, dx
    jg status_at_0766
status_at_078a:
    test dx, dx
    jle status_at_079a
    movsx edx, ax
    movsx eax, si
    call SetPlayerItem_
status_at_079a:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
MoveStatus_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov dx, word ptr [_nItemSeq]
    test dx, dx
    {disp32} jl status_at_085c
    mov bx, word ptr [_nItemFrame]
    inc ebx
    mov cx, word ptr [_nItemFrames]
    mov word ptr [_nItemFrame], bx
    cmp bx, cx
    {disp32} jl status_at_085c
    movsx eax, dx
    cmp eax, 0x43
    jne status_at_07e5
    call SetItemSeq_
    {disp32} jmp status_at_085c
status_at_07e5:
    mov ax, word ptr [_nItemAltSeq]
    mov esi, edx
    sub esi, eax
    mov word ptr [_nItemSeq], si
    test ax, ax
    jne status_at_080f
    test byte ptr [_totalmoves], 0x1f
    jne status_at_080f
    {noimm8s} mov word ptr [_nItemAltSeq], 1
    jmp status_at_0823
status_at_080f:
    movsx eax, word ptr [_nItemAltSeq]
    cmp eax, 2
    jge status_at_0823
    xor eax, eax
    mov word ptr [_nItemAltSeq], ax
status_at_0823:
    mov ax, word ptr [_nItemAltSeq]
    mov bx, word ptr [_nItemSeq]
    add ebx, eax
    movsx eax, word ptr [_nStatusSeqOffset]
    movsx edx, bx
    xor ecx, ecx
    add eax, edx
    mov word ptr [_nItemFrame], cx
    mov ax, word ptr [eax*2 + _SeqSize]
    mov word ptr [_nItemSeq], bx
    mov word ptr [_nItemFrames], ax
status_at_085c:
    mov si, word ptr [_message_timer]
    test si, si
    je status_at_089d
    mov edi, esi
    sub edi, 4
    mov word ptr [_message_timer], di
    test di, di
    jg status_at_089d
    mov ax, word ptr [_screensize]
    cmp ax, word ptr [_nScreenWidth]
    jge status_at_0894
    mov ax, word ptr [_numpages]
    mov word ptr [_textpages], ax
status_at_0894:
    xor ebx, ebx
    mov word ptr [_message_timer], bx
status_at_089d:
    call MoveStatusAnims_
    mov eax, dword ptr [_nCounter]
    mov edx, dword ptr [_nCounterDest]
    cmp eax, edx
    {disp32} je status_at_0a16
    mov si, word ptr [_ammodelay]
    dec esi
    mov word ptr [_ammodelay], si
    test si, si
    {disp32} jg status_at_0bdf
    mov ebx, dword ptr [_nCounter]
    mov ax, word ptr [_numpages]
    sub edx, ebx
    mov word ptr [_ammopages], ax
    mov eax, edx
    sar edx, 1
    add edx, ebx
    test eax, eax
    jle status_at_093d
    cmp eax, 0x1e
    jle status_at_0900
status_at_08f0:
    mov dword ptr [_nCounter], edx
    call SetCounterDigits_
    {disp32} jmp status_at_0bdf
status_at_0900:
    xor edx, edx
    jmp status_at_0933
status_at_0904:
    add eax, eax
    mov di, word ptr [eax + _nDigit]
    inc edi
    movsx ebx, di
    mov word ptr [eax + _nDigit], di
    cmp ebx, 0x1b
    {disp32} jle status_at_0981
    cmp ebx, 0x1e
    jl status_at_0932
    mov ebx, edi
    sub ebx, 0x1e
    mov word ptr [eax + _nDigit], bx
status_at_0932:
    inc edx
status_at_0933:
    movsx eax, dx
    cmp eax, 3
    jl status_at_0904
    jmp status_at_0981
status_at_093d:
    cmp eax, -0x1e
    jl status_at_08f0
    xor edx, edx
    jmp status_at_0979
status_at_0946:
    add eax, eax
    mov bx, word ptr [eax + _nDigit]
    dec ebx
    mov word ptr [eax + _nDigit], bx
    test bx, bx
    jge status_at_0968
    mov esi, ebx
    add esi, 0x1e
    mov word ptr [eax + _nDigit], si
status_at_0968:
    movsx eax, dx
    movsx eax, word ptr [eax*2 + _nDigit]
    cmp eax, 0x1b
    jl status_at_0981
    inc edx
status_at_0979:
    movsx eax, dx
    cmp eax, 3
    jl status_at_0946
status_at_0981:
    movsx ebx, word ptr [_nDigit]
    {noimm8s} mov ecx, 3
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv ecx
    test edx, edx
    jne status_at_09db
    movsx edx, word ptr [_nDigit + 4]
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    imul esi, eax, 0x64
    movsx edx, word ptr [_nDigit + 2]
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov edx, eax
    shl eax, 2
    add eax, edx
    add eax, eax
    mov edx, ebx
    lea ecx, [esi + eax]
    sar edx, 0x1f
    {noimm8s} mov esi, 3
    mov eax, ebx
    idiv esi
    add ecx, eax
    mov dword ptr [_nCounter], ecx
status_at_09db:
    mov eax, dword ptr [_nCounterDest]
    sub eax, dword ptr [_nCounter]
    {noimm8s} mov edx, 4
    test eax, eax
    jns status_at_09f1
    neg eax
status_at_09f1:
    sar eax, 1
    sub edx, eax
    movsx eax, dx
    mov word ptr [_ammodelay], dx
    cmp eax, 1
    {disp32} jge status_at_0bdf
    {noimm8s} mov word ptr [_ammodelay], 1
    {disp32} jmp status_at_0bdf
status_at_0a16:
    {noimm8s} mov ecx, 3
    mov ax, word ptr [_numpages]
    mov dword ptr [_nCounter], edx
    mov word ptr [_ammopages], ax
    mov word ptr [_ammodelay], cx
    {disp32} jmp status_at_0bdf
UnMaskStatus_:
    push ebx
    push edx
    mov bx, word ptr [_nScreenHeight]
    xor eax, eax
    jmp status_at_0a52
status_at_0a46:
    movsx edx, ax
    inc eax
    mov word ptr [edx*2 + _startdmost], bx
status_at_0a52:
    cmp ax, word ptr [_nScreenWidth]
    jl status_at_0a46
    pop edx
    pop ebx
    ret
MaskStatus_:
    push ebx
    push ecx
    push edx
    xor edx, edx
    jmp status_at_0a85
status_at_0a65:
    movsx eax, dx
    add eax, eax
    mov bx, word ptr [eax + _startdmost]
    mov cx, word ptr [eax + _statusmask]
    cmp bx, cx
    jle status_at_0a84
    mov word ptr [eax + _startdmost], cx
status_at_0a84:
    inc edx
status_at_0a85:
    cmp dx, word ptr [_nScreenWidth]
    jl status_at_0a65
    pop edx
    pop ecx
    pop ebx
    ret
LoadStatus_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x80c
    xor edx, edx
    mov dword ptr [esp + 0x800], edx
    jmp status_at_0ac9
status_at_0aa9:
    mov esi, dword ptr [esp + 0x800]
    movsx ebx, ax
    inc esi
    mov ax, word ptr [_nScreenHeight]
    mov dword ptr [esp + 0x800], esi
    mov word ptr [ebx*2 + _statusmask], ax
status_at_0ac9:
    mov eax, dword ptr [esp + 0x800]
    cmp ax, word ptr [_nScreenWidth]
    jl status_at_0aa9
    mov ax, word ptr [_nScreenHeight]
    {noimm8s} mov edx, 1
    mov word ptr [_nMaskY], ax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14436
    call kopen4load_
    mov ecx, eax
    test eax, eax
    {disp32} je status_at_0bd8
    {noimm8s} mov ebx, 2
    lea edx, [esp + 0x804]
    call kread_
    movsx eax, word ptr [esp + 0x804]
    {noimm8s} mov ebx, 2
    shr eax, 1
    lea edx, [esp + 0x800]
    mov dword ptr [esp + 0x808], eax
    mov eax, ecx
    xor edi, edi
    call kread_
    movsx ebx, word ptr [esp + 0x804]
    mov edx, esp
    mov eax, ecx
    xor esi, esi
    call kread_
    mov eax, ecx
    xor ecx, ecx
    call kclose_
    mov dword ptr [esp + 0x800], ecx
    {noimm8s} mov ecx, OFFSET FLAT:_statusmask
    jmp status_at_0bcc
status_at_0b5f:
    movsx ebp, word ptr [_nScreenHeight]
    movsx ebx, word ptr [esp + esi]
    imul ebx, ebp
    mov eax, ebx
    mov edx, ebx
    {noimm8s} mov ebx, 0xc8
    sar edx, 0x1f
    idiv ebx
    mov ebx, ebp
    sub ebx, eax
    mov ax, word ptr [_nScreenHeight]
    sub eax, ebx
    mov word ptr [ecx], ax
    mov ax, word ptr [_bHiRes]
    add ecx, 2
    test ax, ax
    je status_at_0ba6
    mov ax, word ptr [_nScreenHeight]
    sub eax, ebx
    mov word ptr [ecx], ax
    add ecx, 2
status_at_0ba6:
    movsx ebp, word ptr [_nScreenHeight]
    movsx eax, word ptr [_nMaskY]
    sub ebp, ebx
    cmp ebp, eax
    jge status_at_0bc8
    mov ax, word ptr [_nScreenHeight]
    sub eax, ebx
    mov word ptr [_nMaskY], ax
status_at_0bc8:
    add esi, 2
    inc edi
status_at_0bcc:
    movsx eax, word ptr [esp + 0x808]
    cmp edi, eax
    jl status_at_0b5f
status_at_0bd8:
    {noimm8s} add esp, 0x80c
status_at_0bde:
    pop ebp
status_at_0bdf:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
StatusMessage_:
    push ebx
    push edx
    sub esp, 4
    mov ebx, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0x14]
    mov word ptr [_message_timer], bx
    lea ebx, [esp + 0x18]
    {noimm8s} mov eax, OFFSET FLAT:_message_text
    mov dword ptr [esp], ebx
    mov ebx, esp
    call vsprintf_
    xor edx, edx
    mov bx, word ptr [_screensize]
    mov dword ptr [esp], edx
    cmp bx, word ptr [_nScreenWidth]
    jge status_at_0c2f
    mov bx, word ptr [_numpages]
    mov word ptr [_textpages], bx
status_at_0c2f:
    add esp, 4
    pop edx
    pop ebx
    ret
DrawStatus_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x64
    cmp word ptr [_bFullScreen], 0
    {disp32} jne status_at_0ea9
    cmp dword ptr [_nNetTime], 0
    {disp32} je status_at_0ea9
    cmp word ptr [_bHiRes], 0
    je status_at_0c68
    call NoClip_
status_at_0c68:
    cmp word ptr [_barpages], 0
    jle status_at_0c89
    movsx eax, word ptr [_nStatusSeqOffset]
    xor ebx, ebx
    xor edx, edx
    call DrawStatusSequence_
    dec word ptr [_barpages]
status_at_0c89:
    mov ax, word ptr [_nStatusSeqOffset]
    xor ebx, ebx
    {noimm8s} add eax, 0x80
    xor edx, edx
    cwde
    call DrawStatusSequence_
    mov ax, word ptr [_nStatusSeqOffset]
    xor ebx, ebx
    {noimm8s} add eax, 0x7f
    xor edx, edx
    cwde
    call DrawStatusSequence_
    mov ax, word ptr [_nStatusSeqOffset]
    movsx ebx, word ptr [_nHealthLevel]
    inc eax
    movsx edx, word ptr [_nHealthFrame]
    cwde
    call DrawStatusSequence_
    mov ax, word ptr [_nStatusSeqOffset]
    movsx ebx, word ptr [_nMagicLevel]
    {noimm8s} add eax, 0x81
    movsx edx, word ptr [_nMagicFrame]
    cwde
    call DrawStatusSequence_
    mov di, word ptr [_nHealthFrame]
    inc edi
    mov dx, word ptr [_nHealthFrames]
    mov word ptr [_nHealthFrame], di
    cmp di, dx
    jl status_at_0d11
    xor ebx, ebx
    mov word ptr [_nHealthFrame], bx
status_at_0d11:
    mov cx, word ptr [_nMagicFrame]
    inc ecx
    mov si, word ptr [_nMagicFrames]
    mov word ptr [_nMagicFrame], cx
    cmp cx, si
    jl status_at_0d35
    xor edi, edi
    mov word ptr [_nMagicFrame], di
status_at_0d35:
    mov ax, word ptr [_nStatusSeqOffset]
    xor ebx, ebx
    {noimm8s} add eax, 0x7d
    xor edx, edx
    cwde
    call DrawStatusSequence_
    mov ax, word ptr [_nStatusSeqOffset]
    xor ebx, ebx
    {noimm8s} add eax, 0x82
    xor edx, edx
    cwde
    call DrawStatusSequence_
    mov ax, word ptr [_nStatusSeqOffset]
    xor ebx, ebx
    {noimm8s} add eax, 0x83
    xor edx, edx
    cwde
    call DrawStatusSequence_
    cmp word ptr [_nItemSeq], 0
    jl status_at_0d9a
    mov ax, word ptr [_nStatusSeqOffset]
    add ax, word ptr [_nItemSeq]
    movsx edx, word ptr [_nItemFrame]
    cwde
    xor ebx, ebx
    call DrawStatusSequence_
status_at_0d9a:
    call DrawStatusAnims_
    cmp word ptr [_airpages], 0
    je status_at_0dca
    mov ax, word ptr [_nStatusSeqOffset]
    movsx edx, word ptr [_airframe]
    {noimm8s} add eax, 0x85
    xor ebx, ebx
    cwde
    call DrawStatusSequence_
    dec word ptr [_airpages]
status_at_0dca:
    movsx eax, word ptr [_inita]
    {noimm8s} add eax, 0x80
    {noimm8s} and eax, 0x7ff
    sar eax, 8
    movsx edx, ax
    mov ax, word ptr [_nStatusSeqOffset]
    {noimm8s} add eax, 0x23
    xor ebx, ebx
    cwde
    call DrawStatusSequence_
    cmp word ptr [_bCoordinates], 0
    je status_at_0e37
    {noimm8s} push 0xff
    {noimm8s} mov ebx, 0xa
    lea edx, [esp + 0x4c]
    movsx eax, word ptr [_lastfps]
    {noimm8s} mov ecx, 0x9f
    call _itoa_
    movsx esi, word ptr [_nScreenWidth]
    movsx edx, word ptr [_nViewTop]
    sub esi, 0x14
    mov ebx, eax
    mov eax, esi
    call printext_
status_at_0e37:
    mov ax, word ptr [_ammopages]
    test ax, ax
    je status_at_0e9a
    movsx edx, word ptr [_nDigit + 4]
    mov ebx, eax
    mov ax, word ptr [_nStatusSeqOffset]
    dec ebx
    {noimm8s} add eax, 0x2c
    mov word ptr [_ammopages], bx
    cwde
    xor ebx, ebx
    call DrawStatusSequence_
    mov ax, word ptr [_nStatusSeqOffset]
    movsx edx, word ptr [_nDigit + 2]
    {noimm8s} add eax, 0x2d
    xor ebx, ebx
    cwde
    call DrawStatusSequence_
    mov ax, word ptr [_nStatusSeqOffset]
    movsx edx, word ptr [_nDigit]
    {noimm8s} add eax, 0x2e
    xor ebx, ebx
    cwde
    call DrawStatusSequence_
status_at_0e9a:
    cmp word ptr [_bHiRes], 0
    je status_at_0ea9
    call Clip_
status_at_0ea9:
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} je status_at_10d4
    call NoClip_
    movsx eax, word ptr [_nTotalPlayers]
    lea ebx, [eax + 1]
    {noimm8s} mov eax, 0x140
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov ebx, 0x78
    mov dword ptr [esp + 0x58], eax
    movsx ebp, ax
    mov eax, dword ptr [_totalclock]
    mov edx, dword ptr [_totalclock]
    sar edx, 0x1f
    idiv ebx
    test al, 1
    je status_at_0efb
    {noimm8s} mov dword ptr [esp + 0x5c], 0xffffff9c
    jmp status_at_0f03
status_at_0efb:
    {noimm8s} mov dword ptr [esp + 0x5c], 0x7f
status_at_0f03:
    xor ecx, ecx
    mov dword ptr [esp + 0x54], ecx
    mov eax, dword ptr [esp + 0x54]
    xor edi, edi
    {noimm8s} add eax, 0xe09
    xor esi, esi
    mov dword ptr [esp + 0x60], eax
    {disp32} jmp status_at_0fed
status_at_0f1f:
    mov ax, word ptr [esi + _nItemSeqOffset + 14]
    mov bx, word ptr [esi + _nPlayerScore]
    cmp ax, bx
    je status_at_0f49
    mov word ptr [esi + _nItemSeqOffset + 14], bx
    mov eax, dword ptr [_totalclock]
    add eax, 0x1e
    mov dword ptr [edi + _nItemSeqOffset + 30], eax
    jmp status_at_0f63
status_at_0f49:
    mov eax, dword ptr [edi + _nItemSeqOffset + 30]
    test eax, eax
    je status_at_0f63
    cmp eax, dword ptr [_totalclock]
    jg status_at_0f63
    xor ebx, ebx
    mov dword ptr [edi + _nItemSeqOffset + 30], ebx
status_at_0f63:
    push 0
    movsx ebx, word ptr [esp + 0x64]
    {noimm8s} mov edx, 7
    push 3
    mov eax, ebp
    xor ecx, ecx
    call overwritesprite_
    mov eax, dword ptr [esp + 0x54]
    cmp eax, dword ptr [_nLocalPlayer]
    je status_at_0f8d
    {noimm8s} mov ebx, 0xffffff9c
    jmp status_at_0f91
status_at_0f8d:
    mov ebx, dword ptr [esp + 0x5c]
status_at_0f91:
    movsx eax, word ptr [esi + _nPlayerScore]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 14447
    lea eax, [esp + 0x3c]
    push eax
    movsx ecx, bx
    call sprintf_
    add esp, 0xc
    lea eax, [esp + 0x34]
    mov edx, ebp
    call MyGetStringWidth_
    sar eax, 1
    add edi, 4
    sub edx, eax
    lea ebx, [esp + 0x34]
    movsx eax, dx
    {noimm8s} mov edx, 4
    add esi, 2
    call myprintext_
    movsx eax, word ptr [esp + 0x58]
    mov ecx, dword ptr [esp + 0x60]
    add ebp, eax
    mov eax, dword ptr [esp + 0x54]
    inc ecx
    inc eax
    mov dword ptr [esp + 0x60], ecx
    mov dword ptr [esp + 0x54], eax
status_at_0fed:
    mov edx, dword ptr [esp + 0x54]
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, edx
    {disp32} jg status_at_0f1f
    mov ebx, dword ptr [_nNetTime]
    test ebx, ebx
    {disp32} jl status_at_10cf
    {disp32} je status_at_1093
    lea esi, [ebx + 0x1d]
    {noimm8s} mov ebx, 0x1e
    mov edx, esi
    mov eax, esi
    sar edx, 0x1f
    idiv ebx
    mov edx, eax
    {noimm8s} mov ebx, 0x3c
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov ebx, 0x708
    push edx
    mov edx, esi
    mov eax, esi
    sar edx, 0x1f
    idiv ebx
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 14450
    lea eax, [esp + 0x40]
    push eax
    mov dword ptr [_nNetTime], esi
    call sprintf_
    movsx ebx, word ptr [_nViewTop]
    mov ax, word ptr [_bHiRes]
    add esp, 0x10
    test ax, ax
    je status_at_1078
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov ebx, eax
status_at_1078:
    cmp word ptr [_nViewTop], 0
    jle status_at_1087
    add ebx, 0xf
    jmp status_at_108a
status_at_1087:
    add ebx, 0x14
status_at_108a:
    sub dword ptr [_nNetTime], 0x1d
    jmp status_at_10a5
status_at_1093:
    lea edi, [esp + 0x34]
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 14458
    {noimm8s} mov ebx, 0x64
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
status_at_10a5:
    lea eax, [esp + 0x34]
    {noimm8s} mov edx, 0x140
    call MyGetStringWidth_
    sub edx, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx esi, bx
    xor ecx, ecx
    lea ebx, [esp + 0x34]
    cwde
    mov edx, esi
    call myprintext_
status_at_10cf:
    call Clip_
status_at_10d4:
    cmp word ptr [_bCoordinates], 0
    {disp32} je status_at_1178
    movsx edx, word ptr [_nViewLeft]
    movsx eax, word ptr [_nViewRight]
    add eax, edx
    sar eax, 1
    mov ebx, eax
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    movsx esi, word ptr [eax + _PlayerList + 6]
    imul esi, esi, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_sprite
    mov edx, dword ptr [esi]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 14468
    lea eax, [esp + 8]
    {noimm8s} mov ecx, 0x9f
    push eax
    movsx edi, bx
    lea ebx, [esp + 0xc]
    call sprintf_
    add esp, 0xc
    movsx edx, word ptr [_nViewTop]
    {noimm8s} push 0xff
    mov eax, edi
    inc edx
    call printext_
    mov ebx, dword ptr [esi + 4]
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 14473
    lea eax, [esp + 8]
    push eax
    {noimm8s} mov ecx, 0x9f
    lea ebx, [esp + 0xc]
    call sprintf_
    add esp, 0xc
    movsx edx, word ptr [_nViewTop]
    {noimm8s} push 0xff
    mov eax, edi
    add edx, 0xa
    call printext_
status_at_1178:
    cmp word ptr [_bHolly], 0
    je status_at_11aa
    {noimm8s} push OFFSET FLAT:_sHollyStr
    {noimm8s} push OFFSET FLAT:__nullarea + 14478
    {noimm8s} push OFFSET FLAT:_message_text
    call sprintf_
    add esp, 0xc
    {noimm8s} mov ecx, 0x9f
    {noimm8s} mov ebx, OFFSET FLAT:_message_text
    {noimm8s} push 0xff
    jmp status_at_11de
status_at_11aa:
    cmp word ptr [_nSnakeCam], 0
    jl status_at_11c5
    {noimm8s} push 0xff
    {noimm8s} mov ecx, 0x9f
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 14488
    jmp status_at_11de
status_at_11c5:
    cmp word ptr [_message_timer], 0
    je status_at_11e7
    {noimm8s} push 0xff
    {noimm8s} mov ecx, 0x9f
    {noimm8s} mov ebx, OFFSET FLAT:_message_text
status_at_11de:
    xor edx, edx
    xor eax, eax
    call printext_
status_at_11e7:
    add esp, 0x64
    {disp32} jmp status_at_0bde
ps_module_end:
