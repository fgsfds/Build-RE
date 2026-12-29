; September 24 DOS input module, reconstructed from named Watcom routines. Watcom register calling convention.
; External code/data addresses are supplied as symbolic build bindings.
bits 32
cpu 386
org CODE_ORG

; Push/pop the per-node input stack. Entries have a 32-byte stride.
PushInput_:
    push ecx
    push esi
    push edi
    sub esp, 4
    mov esi, edx
    mov dword [esp], ebx
    movsx ecx, dx
    add ecx, ecx
    cmp word [ecx + _bStackNode], 0
    jne short input_at_0068
    movsx edi, word [_nInputStack]
    shl edi, 5
    mov ebx, strict dword 0x20
    add edi, strict dword _sInputStack
    mov edx, eax
    mov eax, edi
    call memcpy_
    mov ebx, dword [esp]
    movsx eax, word [_nInputStack]
    or esi, ebx
    mov di, word [_nInputStack]
    mov word [nosplit eax*2 + _nTypeStack], si
    mov esi, strict dword 1
    add edi, esi
    mov word [ecx + _bStackNode], si
    mov word [_nInputStack], di
input_at_0068:
    add esp, 4
    pop edi
    pop esi
    pop ecx
    ret
PopInput_:
    push ebx
    push ecx
    push edx
    mov dx, word [_nInputStack]
    test dx, dx
    jne short input_at_0087
    mov eax, strict dword 0xffffffff
    pop edx
    pop ecx
    pop ebx
    ret
input_at_0087:
    mov ebx, edx
    dec ebx
    movsx edx, bx
    mov word [_nInputStack], bx
    shl edx, 5
    mov ebx, strict dword 0x20
    add edx, strict dword _sInputStack
    call memcpy_
    movsx eax, word [_nInputStack]
    xor ecx, ecx
    mov dx, word [nosplit eax*2 + _nTypeStack]
    mov word [nosplit eax*2 + _nTypeStack], cx
    mov eax, edx
    xor ah, dh
    and al, 0xf
    cwde
    mov word [nosplit eax*2 + _bStackNode], cx
    mov eax, edx
    pop edx
    pop ecx
    pop ebx
    ret
InitInput_:
    push ebx
    push edx
    mov ebx, strict dword 0x20
    mov eax, strict dword _nTypeStack
    xor edx, edx
    call memset_
    mov ebx, strict dword 0x20
    xor edx, edx
    mov eax, strict dword _bStackNode
    mov word [_nInputStack], dx
    xor edx, edx
    call memset_
    pop edx
    pop ebx
    ret
ClearSpaceBar_:
    cwde
    shl eax, 5
    xor byte [eax + _sPlayerInput + 10], 4
    mov eax, strict dword 0xb
    jmp near CONTROL_ClearButton_
GetLocalInput_:
    push ebx
    push ecx
    push edx
    push esi
    mov ebx, strict dword 6
    mov eax, strict dword 0x18
    mov edx, strict dword 0xfffffff8
    jmp short input_at_0152
input_at_012f:
    cmp eax, 0x1f
    jle short input_at_013e
    mov esi, dword [_CONTROL_ButtonState2]
    mov cl, dl
    jmp short input_at_0146
input_at_013e:
    mov esi, dword [_CONTROL_ButtonState1]
    mov cl, al
input_at_0146:
    shr esi, cl
    mov ecx, esi
    and ecx, 1
    jne short input_at_0156
    dec eax
    dec edx
    dec ebx
input_at_0152:
    test ebx, ebx
    jge short input_at_012f
input_at_0156:
    mov eax, dword [_nLocalPlayer]
    shl eax, 6
    mov dx, word [eax + _PlayerList]
    inc ebx
    test dx, dx
    je short input_at_01a4
    mov edx, dword [_CONTROL_ButtonState1]
    mov eax, dword [_CONTROL_ButtonState1]
    shr edx, 0xa
    shr eax, 9
    and edx, 1
    and eax, 1
    shl edx, 3
    shl eax, 4
    or eax, edx
    mov edx, dword [_CONTROL_ButtonState1]
    shr edx, 8
    and edx, 1
    shl ebx, 0xd
    or eax, edx
    or eax, ebx
    mov dword [_lLocalButtons], eax
    jmp short input_at_01ac
input_at_01a4:
    xor edx, edx
    mov dword [_lLocalButtons], edx
input_at_01ac:
    mov eax, dword [_CONTROL_ButtonState1]
    shr eax, 0xb
    and eax, 1
    mov ebx, dword [_lLocalButtons]
    shl eax, 2
    or ebx, eax
    mov eax, dword [_nLocalPlayer]
    shl eax, 5
    mov edx, strict dword 0x20
    add eax, strict dword _sPlayerInput
    mov dword [_lLocalButtons], ebx
    call ExecRecord_
    pop esi
    pop edx
    pop ecx
    pop ebx
GetModemInput_:
    ret
SyncUp_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, strict dword 0x220
    mov eax, strict dword __nullarea + 4296
    call MonoOut_
    xor esi, esi
    xor edi, edi
    xor ebp, ebp
    jmp short input_at_024b
input_at_0202:
    movsx eax, word [ebp + _PlayerList + 10]
    cmp eax, -4
    jne short input_at_023a
    mov eax, strict dword __nullarea + 4308
    mov ecx, strict dword 1
    mov edx, esi
    mov ebx, esp
    call MonoOut_
    mov edx, strict dword 0x40
    movsx eax, si
    call SendToNode_
    xor ebx, ebx
    mov word [esp + edi + 0x200], bx
    jmp short input_at_0244
input_at_023a:
    mov word [esp + edi + 0x200], strict word 1
input_at_0244:
    add edi, 2
    add ebp, 0x40
    inc esi
input_at_024b:
    movsx eax, word [_nTotalPlayers]
    cmp esi, eax
    jl short input_at_0202
    mov esi, dword [_nNetPlayerCount]
    mov eax, strict dword __nullarea + 4337
    mov edx, esi
    call MonoOut_
input_at_0268:
    test esi, esi
    je short input_at_02c8
    mov edx, strict dword 0x200
    mov eax, esp
    call GetPacket_
    mov ebx, eax
    xor bh, ah
    xor ah, ah
    and al, 0xf0
    cwde
    and bl, 0xf
    cmp eax, 0x40
    jne short input_at_02b5
    movsx edi, bx
    mov eax, strict dword __nullarea + 4383
    mov edx, edi
    add edi, edi
    call MonoOut_
    cmp word [esp + edi + 0x200], 0
    jne short input_at_0268
    mov eax, strict dword 1
    dec esi
    mov word [esp + edi + 0x200], ax
    jmp short input_at_0268
input_at_02b5:
    call kbhit_
    test eax, eax
    je short input_at_0268
    call getch_
    cmp eax, 0x1b
    jne short input_at_0268
input_at_02c8:
    add esp, strict dword 0x220
input_at_02ce:
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
BackupInput_:
    push ebx
    push edx
    mov edx, dword [_nLocalPlayer]
    mov ebx, strict dword 0x20
    shl edx, 5
    mov eax, strict dword _sLastInput
    add edx, strict dword _sPlayerInput
    call memcpy_
    pop edx
    pop ebx
    ret
SendInput_:
    push ebx
    push ecx
    push edx
    push esi
    movsx esi, ax
    mov eax, esi
    shl eax, 6
    mov ebx, dword [_nLocalPlayer]
    mov ax, word [eax + _PlayerList + 10]
    shl ebx, 5
    cwde
    add ebx, strict dword _sPlayerInput
    cmp eax, -4
    jne short input_at_037e
    cmp dword [_nNetMoves], 0
    jne short input_at_0370
    mov ax, word [_levelnew]
    mov word [_sSync], ax
    mov eax, dword [_nNetTime]
    mov edx, eax
    mov ebx, strict dword 0x708
    sar edx, 0x1f
    idiv ebx
    mov ecx, strict dword 8
    mov ebx, strict dword _sSync
    mov word [_sSync + 2], ax
    xor eax, eax
    mov edx, strict dword 0x60
    call time_
    mov dword [_lStartupTime], eax
    mov dword [_sSync + 4], eax
    mov eax, esi
    jmp short input_at_0379
input_at_0370:
    mov ecx, strict dword 0x20
    mov eax, esi
    mov edx, ecx
input_at_0379:
    call SendToNode_
input_at_037e:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
SendToUnAckd_:
    push ebx
    push ecx
    push edx
    xor ebx, ebx
    xor ecx, ecx
    xor edx, edx
    jmp short input_at_03b9
input_at_038e:
    movsx eax, word [ecx + _PlayerList + 10]
    cmp eax, -3
    je short input_at_03b2
    mov ax, word [edx + _bStatus]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    jne short input_at_03b2
    movsx eax, bx
    call SendInput_
input_at_03b2:
    add ecx, 0x40
    add edx, 2
    inc ebx
input_at_03b9:
    movsx eax, word [_nTotalPlayers]
    cmp ebx, eax
    jl short input_at_038e
    pop edx
    pop ecx
    pop ebx
    ret
LogoffPlayer_:
    push ebx
    push ecx
    push edx
    push esi
    movsx ecx, ax
    mov eax, ecx
    mov ebx, strict dword 0x20
    shl eax, 5
    xor edx, edx
    add eax, strict dword _sPlayerInput
    call memset_
    movsx edx, word [nosplit ecx*2 + _nDoppleSprite]
    imul edx, edx, 0x2b
    movsx eax, word [nosplit ecx*2 + _nPlayerFloorSprite]
    imul eax, eax, 0x2b
    mov ebx, strict dword 0xffff8000
    mov word [edx + _sprite + 12], bx
    mov word [eax + _sprite + 12], bx
    mov eax, ecx
    shl eax, 6
    movsx edx, word [eax + _PlayerList + 6]
    imul edx, edx, 0x2b
    push ecx
    push strict dword __nullarea + 4415
    mov esi, strict dword 0xffffffff
    push strict dword 0x96
    mov word [eax + _PlayerList + 10], si
    mov word [edx + _sprite + 12], bx
    call StatusMessage_
    mov edx, dword [_nNetPlayerCount]
    dec edx
    add esp, 0xc
    mov dword [_nNetPlayerCount], edx
    pop esi
    pop edx
    pop ecx
    pop ebx
faketimerhandler_:
    ret
UpdateInputs_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, strict dword 0xe0
    mov di, word [_bSerialPlay]
    xor edx, edx
    xor esi, esi
    mov dword [esp + 0xdc], edx
    mov dword [esp + 0xcc], edx
    mov dword [esp + 0xc8], edx
    test di, di
    je short input_at_0490
    call UpdateSerialInputs_
    jmp near input_at_084b
input_at_0490:
    mov ebx, strict dword 0x20
    mov eax, strict dword _bStatus
    xor edx, edx
    mov ecx, dword [_nLocalPlayer]
    call memset_
    mov ax, word [_nInputStack]
    shl ecx, 5
    mov dword [esp + 0xd8], eax
    mov eax, dword [_nNetMoves]
    add ecx, strict dword _sPlayerInput
    mov edi, eax
    mov dword [ecx + 0x10], eax
    test eax, eax
    ja short input_at_04d4
    cmp dword [_nLocalPlayer], 0
    jne short input_at_04ee
input_at_04d4:
    call SendToUnAckd_
    cmp dword [_nNetMoves], 0
    jne near input_at_0565
    mov ax, word [_nNetPlayerCount]
    jmp short input_at_04fc
input_at_04ee:
    mov ax, word [_nNetPlayerCount]
    mov dword [esp + 0xc8], eax
    dec eax
input_at_04fc:
    mov dword [esp + 0xdc], eax
    jmp short input_at_0565
input_at_0505:
    cmp edx, dword [_nLocalPlayer]
    je short input_at_0551
    mov ax, word [esi + _bStatus]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    jne short input_at_0551
    movsx eax, word [esp + 0xcc]
    push eax
    push strict dword __nullarea + 4443
    mov ebx, strict dword 0xffffffff
    push strict dword 0x1f4
    mov word [ecx + _PlayerList + 10], bx
    call StatusMessage_
    mov ebp, dword [_nNetPlayerCount]
    dec ebp
    add esp, 0xc
    mov dword [_nNetPlayerCount], ebp
input_at_0551:
    add esi, 2
    add ecx, 0x40
    inc edx
input_at_0558:
    movsx eax, word [_nTotalPlayers]
    cmp edx, eax
    jl short input_at_0505
input_at_0563:
    xor esi, esi
input_at_0565:
    movsx eax, word [esp + 0xdc]
    mov ebp, dword [_nNetPlayerCount]
    cmp eax, ebp
    jl short input_at_0587
    movsx eax, word [esp + 0xc8]
    cmp eax, ebp
    jge near input_at_0845
input_at_0587:
    movsx eax, si
    cmp eax, 0xa
    jle short input_at_0597
    xor edx, edx
    xor esi, esi
    xor ecx, ecx
    jmp short input_at_0558
input_at_0597:
    mov ebx, strict dword 0xc8
    mov eax, esp
    xor edx, edx
    call memset_
    mov eax, dword [esp + 0xd8]
    test ax, ax
    jle short input_at_05c7
    mov edx, eax
    mov eax, esp
    dec edx
    call PopInput_
    mov dword [esp + 0xd8], edx
    movsx ecx, ax
    jmp short input_at_05f5
input_at_05c7:
    mov edx, strict dword 0xc8
    mov eax, esp
    call GetPacket_
    movsx ecx, ax
    cmp ecx, -2
    je near input_at_084b
    cmp ecx, -1
    jne short input_at_05f5
    cmp dword [_nNetMoves], 0
    jbe short input_at_05ee
    inc esi
input_at_05ee:
    call SendToUnAckd_
    jmp short input_at_0587
input_at_05f5:
    mov eax, ecx
    xor ah, ch
    and al, 0xf
    mov dword [esp + 0xd4], eax
    mov eax, ecx
    xor ah, ch
    movsx ecx, word [esp + 0xd4]
    mov edx, ecx
    shl edx, 6
    movsx edx, word [edx + _PlayerList + 10]
    and al, 0xf0
    cmp edx, -1
    je near input_at_0565
    cmp ax, strict word 0x50
    jb short input_at_0650
    jbe near input_at_0565
    cmp ax, strict word 0x60
    jb near input_at_0828
    jbe near input_at_078a
    cmp ax, strict word 0x80
    je near input_at_07d0
    jmp near input_at_0828
input_at_0650:
    cmp ax, strict word 0x20
    jb near input_at_0828
    jbe short input_at_066b
    cmp ax, strict word 0x30
    je near input_at_077e
    jmp near input_at_0828
input_at_066b:
    mov ebp, esp
    mov edx, dword [esp + 0x10]
    mov ebx, ecx
    mov dword [esp + 0xd0], edx
    shl ebx, 5
    cmp di, dx
    je near input_at_070a
    jge short input_at_06d1
    movsx edx, di
    movsx ebx, word [esp + 0x10]
    inc edx
    cmp ebx, edx
    jle short input_at_06a2
    mov eax, ecx
    inc esi
    call SendNAK_
    jmp near input_at_0587
input_at_06a2:
    cmp word [esp + 0xd8], 0
    jne near input_at_0587
    movsx ebx, ax
    mov edx, ecx
    mov eax, esp
    call PushInput_
    movsx edx, word [esp + 0xd0]
    mov eax, ecx
    call SendACK_
    jmp near input_at_0587
input_at_06d1:
    jle short input_at_06e4
    movsx edx, dx
    mov eax, ecx
    call SendACK_
    xor esi, esi
    jmp near input_at_0587
input_at_06e4:
    mov eax, dword [_nLocalPlayer]
    mov esi, dword [ebx + _sPlayerInput + 16]
    shl eax, 5
    push esi
    mov edx, dword [eax + _sPlayerInput + 16]
    push edx
    push ecx
    push strict dword __nullarea + 4484
    call bail2dos_
    add esp, 0x10
    jmp short input_at_0727
input_at_070a:
    movsx edx, dx
    mov eax, ecx
    call SendACK_
    mov eax, strict dword _sPlayerInput
    mov edx, esp
    add eax, ebx
    mov ebx, strict dword 0x20
    call memcpy_
input_at_0727:
    xor bh, bh
    movsx eax, word [esp + 0xd4]
    mov bl, byte [ebp + 0xe]
    mov word [nosplit eax*2 + _nVertPan], bx
    shl eax, 4
    mov dx, word [ebp + 0xc]
    mov word [eax + _Ra + 8], dx
input_at_074a:
    movsx eax, word [esp + 0xd4]
    add eax, eax
    mov dx, word [eax + _bStatus]
    xor dh, dh
    and dl, 1
    movsx edx, dx
    test edx, edx
    jne near input_at_0563
    or byte [eax + _bStatus], 1
    inc dword [esp + 0xdc]
    jmp near input_at_0563
input_at_077e:
    mov eax, ecx
    call LogoffPlayer_
    jmp near input_at_0563
input_at_078a:
    cmp dword [_nNetMoves], 0
    jne short input_at_07c2
    mov eax, dword [esp]
    mov word [_forcelevel], ax
    mov word [_levelnew], ax
    movsx eax, word [esp + 2]
    imul eax, eax, strict dword 0x708
    mov dword [_nNetTime], eax
    test eax, eax
    jne short input_at_074a
    mov dword [_nNetTime], strict dword 0xffffffff
    jmp short input_at_074a
input_at_07c2:
    mov eax, ecx
    xor edx, edx
    call SendACK_
    jmp near input_at_0565
input_at_07d0:
    mov eax, dword [esp]
    cmp eax, dword [_nNetMoves]
    jae short input_at_07ef
    push eax
    push ecx
    push strict dword __nullarea + 4555
    call DebugOut_
    add esp, 0xc
    jmp near input_at_0565
input_at_07ef:
    add ecx, ecx
    mov ax, word [ecx + _bStatus]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    jne near input_at_0565
    mov ebx, dword [esp + 0xc8]
    mov ah, byte [ecx + _bStatus]
    inc ebx
    or ah, 2
    mov dword [esp + 0xc8], ebx
    mov byte [ecx + _bStatus], ah
    jmp near input_at_0565
input_at_0828:
    movsx edx, ax
    movsx eax, word [esp + 0xd4]
    or edx, eax
    mov eax, strict dword __nullarea + 4612
    inc esi
    call MonoOut_
    jmp near input_at_0565
input_at_0845:
    inc dword [_nNetMoves]
input_at_084b:
    add esp, strict dword 0xe0
    jmp near input_at_02ce
ClearAllKeys_:
    call KB_ClearKeysDown_
    jmp near KB_FlushKeyboardQueue_
; Deadline waits use the original 120 ticks/second clock and signed tests.
WaitNoKey_:
    push ebx
    push ecx
    push edi
    push edx
    cwde
    mov edx, eax
    shl edx, 4
    sub edx, eax
    mov ebx, strict dword 0xffffffff
    shl edx, 3
    mov ecx, dword [_totalclock]
    mov edi, dword [esp]
    add edx, ecx
input_at_087f:
    cmp edx, dword [_totalclock]
    jle short input_at_0890
    test edi, edi
    je short input_at_087f
    call dword [esp]
    jmp short input_at_087f
input_at_0890:
    mov eax, ebx
    add esp, 4
    pop edi
    pop ecx
    pop ebx
    ret
WaitAnyKey_:
    push ebx
    push ecx
    push edx
    push esi
    mov edx, eax
    movsx ebx, ax
    mov eax, ebx
    shl eax, 4
    sub eax, ebx
    mov esi, strict dword 0xffffffff
    shl eax, 3
    mov ebx, dword [_totalclock]
    add ebx, eax
input_at_08b9:
    cmp ebx, dword [_totalclock]
    jg short input_at_08c9
    movsx eax, dx
    cmp eax, -1
    jne short input_at_08e9
input_at_08c9:
    xor eax, eax
input_at_08cb:
    cmp byte [eax + _KB_KeyDown], 0
    je short input_at_08e1
    xor ch, ch
    mov byte [eax + _KB_KeyDown], ch
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
input_at_08e1:
    inc eax
    cmp eax, 0x6a
    jl short input_at_08cb
    jmp short input_at_08b9
input_at_08e9:
    mov eax, esi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
