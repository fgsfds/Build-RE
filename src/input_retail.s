# Reconstructed retail input module; Watcom register calling convention.
.intel_syntax noprefix
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
# Stack entries have a 32-byte stride; preserve Watcom register arguments.
PushInput_:
    push ebx
    push ecx
    push esi
    push edi
    mov ebx, edx
    movsx edx, dx
    add edx, edx
    cmp word ptr [edx + _bStackNode], 0
    jne input_at_006d
    movsx edi, word ptr [_nInputStack]
    shl edi, 5
    {noimm8s} mov ecx, 0x15
    sub edi, 0xb
    mov esi, eax
    {noimm8s} add edi, OFFSET FLAT:_sInputStack
    or bl, 0x20
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    {noimm8s} mov esi, 1
    mov di, word ptr [_nInputStack]
    movsx eax, word ptr [_nInputStack]
    add edi, esi
    mov word ptr [eax*2 + _nTypeStack], bx
    mov word ptr [edx + _bStackNode], si
    mov word ptr [_nInputStack], di
input_at_006d:
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
PopInput_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov dx, word ptr [_nInputStack]
    test dx, dx
    jne input_at_008a
    {noimm8s} mov eax, 0xffffffff
    jmp input_at_00e4
input_at_008a:
    mov ebx, edx
    dec ebx
    movsx esi, bx
    shl esi, 5
    {noimm8s} mov ecx, 0x15
    sub esi, 0xb
    mov edi, eax
    {noimm8s} add esi, OFFSET FLAT:_sInputStack
    mov word ptr [_nInputStack], bx
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    movsx eax, word ptr [_nInputStack]
    xor ecx, ecx
    mov dx, word ptr [eax*2 + _nTypeStack]
    mov word ptr [eax*2 + _nTypeStack], cx
    mov eax, edx
    xor ah, dh
    and al, 0xf
    cwde
    mov word ptr [eax*2 + _bStackNode], cx
    mov eax, edx
input_at_00e4:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
InitInput_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x10
    {noimm8s} mov eax, OFFSET FLAT:_nTypeStack
    xor edx, edx
    call memset_
    {noimm8s} mov ebx, 0x10
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_bStackNode
    mov word ptr [_nInputStack], dx
    xor edx, edx
    call memset_
    {noimm8s} mov dword ptr [_pStackPtr], _sInputStack
    pop edx
    pop ebx
    ret
ClearSpaceBar_:
    cwde
    shl eax, 5
    and byte ptr [eax + _sPlayerInput + 10], 0xfb
    {noimm8s} mov eax, 0xb
    jmp CONTROL_ClearButton_
GetLocalInput_:
    push ebx
    push ecx
    push edx
    push esi
    {noimm8s} mov ebx, 6
    {noimm8s} mov eax, 0x18
    {noimm8s} mov edx, 0xfffffff8
    jmp input_at_0171
input_at_014e:
    cmp eax, 0x1f
    jle input_at_015d
    mov esi, dword ptr [_CONTROL_ButtonState2]
    mov cl, dl
    jmp input_at_0165
input_at_015d:
    mov esi, dword ptr [_CONTROL_ButtonState1]
    mov cl, al
input_at_0165:
    shr esi, cl
    mov ecx, esi
    and ecx, 1
    jne input_at_0175
    dec eax
    dec edx
    dec ebx
input_at_0171:
    test ebx, ebx
    jge input_at_014e
input_at_0175:
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList]
    inc ebx
    test dx, dx
    je input_at_01c3
    mov edx, dword ptr [_CONTROL_ButtonState1]
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr edx, 0xa
    shr eax, 9
    and edx, 1
    and eax, 1
    shl edx, 3
    shl eax, 4
    or eax, edx
    mov edx, dword ptr [_CONTROL_ButtonState1]
    shr edx, 8
    and edx, 1
    shl ebx, 0xd
    or eax, edx
    or eax, ebx
    mov dword ptr [_lLocalButtons], eax
    jmp input_at_01cb
input_at_01c3:
    xor edx, edx
    mov dword ptr [_lLocalButtons], edx
input_at_01cb:
    mov eax, dword ptr [_CONTROL_ButtonState1]
    shr eax, 0xb
    and eax, 1
    mov ebx, dword ptr [_lLocalButtons]
    shl eax, 2
    or ebx, eax
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    {noimm8s} mov edx, 0x20
    {noimm8s} add eax, OFFSET FLAT:_sPlayerInput
    mov dword ptr [_lLocalButtons], ebx
    call ExecRecord_
    pop esi
    pop edx
    pop ecx
    pop ebx
GetModemInput_:
    ret
BackupInput_:
    push ecx
    push esi
    push edi
    mov esi, dword ptr [_nLocalPlayer]
    {noimm8s} mov ecx, 0x20
    shl esi, 5
    {noimm8s} mov edi, OFFSET FLAT:_sLastInput
    {noimm8s} add esi, OFFSET FLAT:_sPlayerInput
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    pop edi
    pop esi
    pop ecx
    ret
SendInput_:
    push ebx
    push ecx
    push edx
    push esi
    movsx esi, ax
    mov eax, esi
    shl eax, 6
    mov ebx, dword ptr [_nLocalPlayer]
    mov ax, word ptr [eax + _PlayerList + 10]
    shl ebx, 5
    cwde
    {noimm8s} add ebx, OFFSET FLAT:_sPlayerInput
    cmp eax, -4
    jne input_at_02b9
    cmp dword ptr [_nNetMoves], 0
    jne input_at_02ab
    mov ax, word ptr [_levelnew]
    mov word ptr [_sSync], ax
    mov eax, dword ptr [_nNetTime]
    mov edx, eax
    {noimm8s} mov ebx, 0x708
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov ecx, 8
    {noimm8s} mov ebx, OFFSET FLAT:_sSync
    mov word ptr [_sSync + 2], ax
    xor eax, eax
    {noimm8s} mov edx, 0x60
    call time_
    mov dword ptr [_lStartupTime], eax
    mov dword ptr [_sSync + 4], eax
    mov eax, esi
    jmp input_at_02b4
input_at_02ab:
    {noimm8s} mov ecx, 0x20
    mov eax, esi
    mov edx, ecx
input_at_02b4:
    call SendToNode_
input_at_02b9:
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
    jmp input_at_02f4
input_at_02c9:
    movsx eax, word ptr [ecx + _PlayerList + 10]
    cmp eax, -3
    je input_at_02ed
    mov ax, word ptr [edx + _bStatus]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    jne input_at_02ed
    movsx eax, bx
    call SendInput_
input_at_02ed:
    add ecx, 0x40
    add edx, 2
    inc ebx
input_at_02f4:
    movsx eax, word ptr [_nTotalPlayers]
    cmp ebx, eax
    jl input_at_02c9
    pop edx
    pop ecx
    pop ebx
    ret
LogoffPlayer_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edx, dword ptr [_nLocalPlayer]
    movsx esi, ax
    cmp esi, edx
    je input_at_00e4
    mov ecx, esi
    shl ecx, 6
    movsx eax, word ptr [ecx + _PlayerList + 10]
    cmp eax, -1
    je input_at_00e4
    mov edi, esi
    shl edi, 5
    {noimm8s} mov ebx, 0x20
    {noimm8s} add edi, OFFSET FLAT:_sPlayerInput
    xor edx, edx
    mov eax, edi
    call memset_
    movsx edx, word ptr [esi*2 + _nDoppleSprite]
    imul edx, edx, 0x2b
    movsx eax, word ptr [esi*2 + _nPlayerFloorSprite]
    imul eax, eax, 0x2b
    {noimm8s} mov ebx, 0xffff8000
    mov word ptr [edx + _sprite + 12], bx
    mov word ptr [eax + _sprite + 12], bx
    movsx eax, word ptr [ecx + _PlayerList + 6]
    imul eax, eax, 0x2b
    push esi
    {noimm8s} push OFFSET FLAT:INPUT_LOGOFF_MESSAGE
    mov word ptr [eax + _sprite + 12], bx
    {noimm8s} mov eax, 0xffffffff
    {noimm8s} push 0x96
    mov word ptr [ecx + _PlayerList + 10], ax
    call StatusMessage_
    add esp, 0xc
    mov eax, edi
    call ClearPlayerInput_
    dec dword ptr [_nNetPlayerCount]
    jmp input_at_00e4
UpdateInputs_:
    push ebx
    push edx
    push esi
    mov ax, word ptr [_moveframes]
    mov edx, dword ptr [_nNetPlayerCount]
    mov word ptr [_nNetMoveFrames], ax
    test edx, edx
    je input_at_03f9
    cmp word ptr [_bSerialPlay], 0
    je input_at_03dc
    call UpdateSerialInputs_
    jmp input_at_03e1
input_at_03dc:
    call UpdateNetInputs_
input_at_03e1:
    mov ebx, dword ptr [_nNetMoves]
    inc ebx
    mov dword ptr [_nNetMoves], ebx
    jne input_at_03f9
    lea esi, [ebx + 1]
    mov dword ptr [_nNetMoves], esi
input_at_03f9:
    pop esi
    pop edx
    pop ebx
faketimerhandler_:
    ret
ClearAllKeys_:
    call KB_ClearKeysDown_
    jmp KB_FlushKeyboardQueue_
# Deadlines use the 120 Hz clock and original signed comparisons.
WaitNoKey_:
    push ebx
    push ecx
    push edi
    push edx
    cwde
    mov edx, eax
    shl edx, 4
    sub edx, eax
    {noimm8s} mov ebx, 0xffffffff
    shl edx, 3
    mov ecx, dword ptr [_totalclock]
    mov edi, dword ptr [esp]
    add edx, ecx
input_at_0426:
    cmp edx, dword ptr [_totalclock]
    jle input_at_0437
    test edi, edi
    je input_at_0426
    call dword ptr [esp]
    jmp input_at_0426
input_at_0437:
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
    {noimm8s} mov esi, 0xffffffff
    shl eax, 3
    mov ebx, dword ptr [_totalclock]
    add ebx, eax
input_at_0460:
    cmp ebx, dword ptr [_totalclock]
    jg input_at_0470
    movsx eax, dx
    cmp eax, -1
    jne input_at_0490
input_at_0470:
    xor eax, eax
input_at_0472:
    cmp byte ptr [eax + _KB_KeyDown], 0
    je input_at_0488
    xor ch, ch
    mov byte ptr [eax + _KB_KeyDown], ch
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
input_at_0488:
    inc eax
    cmp eax, 0x6a
    jl input_at_0472
    jmp input_at_0460
input_at_0490:
    mov eax, esi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
