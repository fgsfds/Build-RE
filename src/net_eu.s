# Reconstructed net.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
DumpRecData_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} mov ebx, OFFSET FLAT:_RecData
    xor esi, esi
    {noimm8s} mov edi, OFFSET FLAT:__nullarea + 12796
    {noimm8s} mov ebp, OFFSET FLAT:__nullarea + 12798
net_at_0017:
    xor ecx, ecx
net_at_0019:
    xor edx, edx
    mov dl, byte ptr [ebx]
    cmp edx, 0x30
    jne net_at_002b
    {noimm8s} mov word ptr [_bDone], 1
net_at_002b:
    xor edx, edx
    mov dl, byte ptr [ebx]
    {noimm8s} cmp edx, 0xff
    jne net_at_003b
    mov eax, edi
    jmp net_at_003d
net_at_003b:
    mov eax, ebp
net_at_003d:
    call MonoOut_
    inc ecx
    inc ebx
    cmp ecx, 0x40
    jl net_at_0019
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 12801
    inc esi
    call MonoOut_
    cmp esi, 8
    jl net_at_0017
net_at_0059:
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
DumpHexData_:
    push ebx
    push ecx
    mov ebx, eax
    mov ecx, edx
    xor edx, edx
net_at_0068:
    dec ecx
    cmp cx, -1
    je net_at_009e
    xor eax, eax
    mov al, byte ptr [ebx]
    {noimm8s} and eax, 0xff
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 12803
    inc edx
    inc ebx
    call DebugOut_
    add esp, 8
    cmp edx, 0x20
    jne net_at_0068
    {noimm8s} push OFFSET FLAT:__nullarea + 12801
    call DebugOut_
    xor edx, edx
    add esp, 4
    jmp net_at_0068
net_at_009e:
    {noimm8s} push OFFSET FLAT:__nullarea + 12801
    call DebugOut_
    add esp, 4
    pop ecx
    pop ebx
    ret
SendACK_:
    push ebx
    push ecx
    sub esp, 0x64
    {noimm8s} mov ecx, 4
    mov ebx, esp
    mov dword ptr [esp], edx
    cwde
    {noimm8s} mov edx, 0x80
    call SendToNode_
    add esp, 0x64
    pop ecx
    pop ebx
    ret
SendGoodbye_:
    {noimm8s} mov word ptr [_bSendBye], 1
    {disp32} jmp UpdateInputs_
GetChecksum_:
    push ebx
    push ecx
    push esi
    xor esi, esi
net_at_00e1:
    dec edx
    cmp dx, -1
    je net_at_00fb
    xor ebx, ebx
    mov ecx, edx
    mov bl, byte ptr [eax]
    and cl, 7
    or bl, 1
    shl ebx, cl
    inc eax
    xor esi, ebx
    jmp net_at_00e1
net_at_00fb:
    mov eax, esi
    pop esi
    pop ecx
    pop ebx
    ret
AbortNetworkPlay_:
    push ebx
    push ecx
    push edx
    push edi
    xor ebx, ebx
    xor edx, edx
    jmp net_at_0137
net_at_010b:
    cmp ebx, dword ptr [_nLocalPlayer]
    je net_at_0133
    movsx eax, word ptr [edx + _PlayerList + 10]
    cmp eax, -4
    jne net_at_0133
    movsx eax, bx
    {noimm8s} mov ecx, 0xffffffff
    call LogoffPlayer_
    mov word ptr [edx + _PlayerList + 10], cx
net_at_0133:
    add edx, 0x40
    inc ebx
net_at_0137:
    movsx eax, word ptr [_nTotalPlayers]
    cmp ebx, eax
    jl net_at_010b
    {noimm8s} push OFFSET FLAT:__nullarea + 12808
    xor edx, edx
    {noimm8s} push 0x1f4
    mov dword ptr [_nNetPlayerCount], edx
    call StatusMessage_
    mov dx, word ptr [_bSerialPlay]
    add esp, 8
    test dx, dx
    je net_at_0180
    cmp word ptr [_bModemPlay], 0
    je net_at_0177
    call HangUp_
net_at_0177:
    {noimm8s} mov word ptr [_nTotalPlayers], 1
net_at_0180:
    cmp word ptr [_bFirstNetMove], 0
    je net_at_019e
    {noimm8s} mov edi, 1
    xor eax, eax
    mov word ptr [_levelnew], di
    mov word ptr [_bFirstNetMove], ax
net_at_019e:
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
ClearPlayerInput_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    {noimm8s} mov ebx, 0x20
    xor edx, edx
    call memset_
    mov byte ptr [ecx + 0xf], 0xff
    {noimm8s} mov word ptr [ecx + 0xc], 0xffff
    pop edx
    pop ecx
    pop ebx
    ret
HandleBigPacket_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    mov edx, dword ptr [_nNetMoves]
    mov dword ptr [esp + 8], eax
    xor ebx, ebx
    xor ebp, ebp
    mov dword ptr [esp], edx
    mov dword ptr [esp + 4], ebx
    mov dword ptr [esp + 0xc], ebx
    {noimm8s} mov edx, OFFSET FLAT:_sPlayerInput
    {disp32} jmp net_at_02bb
net_at_01ee:
    {noimm8s} mov ecx, 0x15
    mov esi, dword ptr [esp + 8]
    mov edi, edx
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    xor ah, ah
    mov ecx, dword ptr [esp + 0xc]
    mov al, byte ptr [edx + 0xe]
    mov edi, dword ptr [esp + 8]
    mov word ptr [ecx + _nVertPan], ax
    mov ecx, dword ptr [esp + 4]
    mov ax, word ptr [edx + 0xc]
    add edi, 0x15
    mov word ptr [ecx + _Ra + 8], ax
    movsx eax, word ptr [ebp + _PlayerList + 10]
    mov dword ptr [esp + 8], edi
    cmp eax, -1
    je net_at_029e
    mov eax, dword ptr [edx + 0x10]
    cmp eax, -0x10
    jbe net_at_029b
    cmp eax, -1
    jne net_at_029e
    cmp ebx, dword ptr [_nLocalPlayer]
    je net_at_029e
    movsx eax, bx
    call LogoffPlayer_
    movsx eax, word ptr [_nHostNode]
    cmp ebx, eax
    jne net_at_029e
    mov edi, dword ptr [_nLocalPlayer]
net_at_026d:
    movsx eax, word ptr [_nHostNode]
    cmp eax, edi
    je net_at_029e
    mov cx, word ptr [_nHostNode]
    inc ecx
    movsx eax, cx
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 10]
    mov word ptr [_nHostNode], cx
    cmp eax, -1
    jne net_at_029e
    jmp net_at_026d
net_at_029b:
    mov dword ptr [esp], eax
net_at_029e:
    mov eax, dword ptr [esp + 4]
    mov ecx, dword ptr [esp + 0xc]
    add ebp, 0x40
    inc ebx
    add edx, 0x20
    add eax, 0x10
    add ecx, 2
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 0xc], ecx
net_at_02bb:
    movsx eax, word ptr [_nTotalPlayers]
    cmp ebx, eax
    {disp32} jl net_at_01ee
    mov eax, dword ptr [esp]
    add esp, 0x10
    {disp32} jmp net_at_0059
ResetCommTimeout_:
    push edx
    mov eax, dword ptr [_totalclock]
    xor edx, edx
    mov dword ptr [_lCommStartTime], eax
    mov word ptr [_nPacketProbs], dx
    pop edx
    ret
DoHostTimeoutQuery_:
    push ebx
    push edx
    sub esp, 0x64
    mov ebx, dword ptr [_nNetMoves]
    {noimm8s} mov edx, 0x708
    test ebx, ebx
    ja net_at_0304
    {noimm8s} mov edx, 0xe10
net_at_0304:
    mov eax, dword ptr [_totalclock]
    sub eax, dword ptr [_lCommStartTime]
    sub edx, eax
    {noimm8s} mov ebx, 0x78
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 12830
    mov edx, eax
    lea eax, [esp + 8]
    push eax
    call sprintf_
    add esp, 0xc
    {noimm8s} push OFFSET FLAT:__nullarea + 12864
net_at_0337:
    lea eax, [esp + 4]
    push eax
    push 0
    push 2
    call Query_
    add esp, 0x10
    call RefreshBackground_
    test edx, edx
    setg al
    {noimm8s} and eax, 0xff
    add esp, 0x64
    pop edx
    pop ebx
    ret
DoTimeoutQuery_:
    push ebx
    push edx
    sub esp, 0x64
    mov ebx, dword ptr [_nNetMoves]
    {noimm8s} mov edx, 0x960
    test ebx, ebx
    ja net_at_0376
    {noimm8s} mov edx, 0x12c0
net_at_0376:
    mov eax, dword ptr [_totalclock]
    sub eax, dword ptr [_lCommStartTime]
    sub edx, eax
    {noimm8s} mov ebx, 0x78
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 12895
    mov edx, eax
    lea eax, [esp + 8]
    push eax
    call sprintf_
    add esp, 0xc
    {noimm8s} push OFFSET FLAT:__nullarea + 12931
    jmp net_at_0337
IncrementPacketProbs_:
    push edx
    mov dx, word ptr [_nPacketProbs]
    inc edx
    movsx eax, dx
    mov word ptr [_nPacketProbs], dx
    cmp eax, 0xa
    jl net_at_03e0
    movsx eax, word ptr [_nHostNode]
    cmp eax, dword ptr [_nLocalPlayer]
    jne net_at_03d9
    call DoHostTimeoutQuery_
    pop edx
    ret
net_at_03d9:
    call DoTimeoutQuery_
    pop edx
    ret
net_at_03e0:
    {noimm8s} mov eax, 1
    pop edx
    ret
UpdateNetInputs_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0xf4
    xor edx, edx
    mov dword ptr [esp + 0xf0], edx
    {noimm8s} mov edi, 0xa8
    {noimm8s} mov ebp, 0x15
    xor esi, esi
net_at_0408:
    call ResetCommTimeout_
    cmp esi, dword ptr [_nNetPlayerCount]
    {disp32} je net_at_0a8f
    mov eax, dword ptr [_nLocalPlayer]
    mov edx, dword ptr [_nNetMoves]
    shl eax, 5
    {noimm8s} mov ebx, 0x10
    mov dword ptr [eax + _sPlayerInput + 16], edx
    lea eax, [esp + 0xd0]
    mov edx, esi
    call memset_
    cmp si, word ptr [_bSendBye]
    je net_at_045b
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    {noimm8s} mov dword ptr [eax + _sPlayerInput + 16], 0xffffffff
net_at_045b:
    movsx eax, word ptr [_nHostNode]
    cmp eax, dword ptr [_nLocalPlayer]
    {disp32} jne net_at_0952
    mov ebp, esp
    xor esi, esi
    {noimm8s} mov ecx, OFFSET FLAT:_sPlayerInput
    mov dword ptr [esp + 0xe0], esi
    jmp net_at_04a1
net_at_0480:
    cmp esi, dword ptr [_nLocalPlayer]
    je net_at_048f
    mov eax, ecx
    call ClearPlayerInput_
net_at_048f:
    mov eax, dword ptr [esp + 0xe0]
    inc eax
    add ecx, 0x20
    mov dword ptr [esp + 0xe0], eax
net_at_04a1:
    mov esi, dword ptr [esp + 0xe0]
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, esi
    jg net_at_0480
    movsx edx, word ptr [_nHostNode]
    mov eax, edx
    {noimm8s} mov esi, OFFSET FLAT:_sPlayerInput
    shl eax, 5
    mov bl, byte ptr [_nNetMoveFrames]
    add esi, eax
    mov byte ptr [eax + _sPlayerInput + 20], bl
    mov eax, edx
    shl eax, 2
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov ecx, 0x15
    lea edi, [eax + ebp]
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    cmp word ptr [_bFirstNetMove], 0
    {disp32} je net_at_0589
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    mov edx, dword ptr [eax + _sPlayerInput + 4]
    mov dword ptr [esp + 0xe4], edx
    movsx edx, word ptr [_levelnew]
    mov ebx, dword ptr [eax + _sPlayerInput]
    mov dword ptr [eax + _sPlayerInput], edx
    mov edx, dword ptr [_nNetTime]
    mov dword ptr [eax + _sPlayerInput + 4], edx
    movsx edx, word ptr [_nHostNode]
    mov eax, edx
    shl eax, 2
    {noimm8s} mov ecx, 0x15
    add eax, edx
    mov esi, edx
    shl eax, 2
    shl esi, 5
    add eax, edx
    {noimm8s} add esi, OFFSET FLAT:_sPlayerInput
    lea edi, [eax + ebp]
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    mov edx, dword ptr [esp + 0xe4]
    mov dword ptr [eax + _sPlayerInput], ebx
    mov dword ptr [eax + _sPlayerInput + 4], edx
net_at_0589:
    call IncrementPacketProbs_
    lea eax, [esp + 0xa8]
    call PopInput_
    movsx ecx, ax
    cmp ecx, -1
    {disp32} jne net_at_0686
    {noimm8s} mov edx, 0x15
    lea eax, [esp + 0xa8]
    call MyGetPacket_
    movsx ecx, ax
    cmp ecx, -2
    {disp32} je net_at_0a8f
    cmp ecx, -1
    {disp32} jne net_at_0686
    mov eax, dword ptr [_lCommStartTime]
    {noimm8s} add eax, 0x708
    cmp eax, dword ptr [_totalclock]
    {disp32} jge net_at_0758
    {noimm8s} mov ebx, OFFSET FLAT:_sPlayerInput
    xor esi, esi
    mov edx, ebp
    mov dword ptr [esp + 0xe0], esi
    jmp net_at_0666
net_at_05f4:
    cmp edi, dword ptr [_nLocalPlayer]
    je net_at_0651
    movsx eax, word ptr [esp + 0xec]
    cmp word ptr [esp + eax*2 + 0xd0], 0
    jne net_at_0651
    mov eax, dword ptr [esp + 0xe0]
    {noimm8s} mov esi, 0xffffffff
    {noimm8s} mov ecx, 0x15
    shl eax, 5
    mov edi, edx
    mov dword ptr [eax + _sPlayerInput + 16], esi
    mov esi, ebx
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    movsx eax, word ptr [esp + 0xe0]
    call LogoffPlayer_
    inc dword ptr [esp + 0xf0]
net_at_0651:
    mov edi, dword ptr [esp + 0xe0]
    add edx, 0x15
    inc edi
    add ebx, 0x20
    mov dword ptr [esp + 0xe0], edi
net_at_0666:
    mov edi, dword ptr [esp + 0xe0]
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, edi
    {disp32} jg net_at_05f4
    call ResetCommTimeout_
    {disp32} jmp net_at_0758
net_at_0686:
    xor ch, ch
    and cl, 0xf
    movsx ebx, cx
    mov eax, ebx
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 10]
    mov dword ptr [esp + 0xec], ecx
    cmp eax, -1
    jne net_at_06b0
net_at_06a6:
    call IncrementPacketProbs_
    {disp32} jmp net_at_0758
net_at_06b0:
    cmp word ptr [esp + ebx*2 + 0xd0], 0
    jne net_at_06a6
    imul edx, ebx, 0x15
    {noimm8s} mov ecx, 0x15
    add edx, ebp
    lea esi, [esp + 0xa8]
    mov edi, edx
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    mov ecx, dword ptr [edx + 0x10]
    cmp ecx, -0x10
    ja net_at_0719
    mov esi, dword ptr [_nNetMoves]
    cmp ecx, esi
    jae net_at_0706
    push ebx
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 12962
    call bail2dos_
    add esp, 0xc
    call IncrementPacketProbs_
    jmp net_at_0719
net_at_0706:
    jbe net_at_0719
    push ebx
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 13006
    call DebugOut_
    add esp, 0xc
    jmp net_at_06a6
net_at_0719:
    movsx eax, word ptr [esp + 0xec]
    mov edx, eax
    shl edx, 6
    movsx edx, word ptr [edx + _PlayerList + 10]
    cmp edx, -1
    je net_at_0758
    {noimm8s} mov ebx, 1
    mov esi, dword ptr [esp + 0xf0]
    xor ecx, ecx
    mov word ptr [esp + eax*2 + 0xd0], bx
    add esi, ebx
    mov word ptr [_nPacketProbs], cx
    mov dword ptr [esp + 0xf0], esi
net_at_0758:
    movsx eax, word ptr [esp + 0xf0]
    cmp eax, dword ptr [_nNetPlayerCount]
    {disp32} jl net_at_0589
    xor ebx, ebx
    xor esi, esi
    mov dword ptr [esp + 0xe0], ebx
    jmp net_at_07b8
net_at_0779:
    cmp ecx, dword ptr [_nLocalPlayer]
    je net_at_07a6
    movsx eax, word ptr [esi + _PlayerList + 10]
    cmp eax, -1
    je net_at_07a6
    movsx eax, word ptr [esp + 0xe0]
    {noimm8s} mov ecx, 0xa8
    mov ebx, esp
    {noimm8s} mov edx, 0x20
    call SendToNode_
net_at_07a6:
    mov ebp, dword ptr [esp + 0xe0]
    inc ebp
    add esi, 0x40
    mov dword ptr [esp + 0xe0], ebp
net_at_07b8:
    mov ecx, dword ptr [esp + 0xe0]
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, ecx
    jg net_at_0779
    call ResetCommTimeout_
    {noimm8s} mov ebx, 0x10
    xor edx, edx
    lea eax, [esp + 0xc0]
    mov dword ptr [esp + 0xe8], edx
    xor edx, edx
    call memset_
    mov eax, dword ptr [_nLocalPlayer]
    {noimm8s} mov word ptr [esp + eax*2 + 0xc0], 1
    {noimm8s} mov ebp, 0x20
net_at_07ff:
    {noimm8s} mov edx, 0x15
    lea eax, [esp + 0xa8]
    call MyGetPacket_
    movsx ecx, ax
    cmp ecx, -2
    {disp32} je net_at_0a8f
    cmp ecx, -1
    jne net_at_088b
    xor ecx, ecx
    xor edi, edi
    xor esi, esi
    jmp net_at_086c
net_at_0829:
    cmp edx, dword ptr [_nLocalPlayer]
    je net_at_085e
    movsx eax, word ptr [edi + _PlayerList + 10]
    cmp eax, -1
    je net_at_085e
    cmp word ptr [esp + esi + 0xc0], 0
    jne net_at_085e
    movsx eax, word ptr [esp + 0xe0]
    {noimm8s} mov ecx, 0xa8
    mov ebx, esp
    mov edx, ebp
    call SendToNode_
net_at_085e:
    mov ecx, dword ptr [esp + 0xe0]
    add edi, 0x40
    inc ecx
    add esi, 2
net_at_086c:
    mov dword ptr [esp + 0xe0], ecx
    mov edx, dword ptr [esp + 0xe0]
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, edx
    {disp32} jle net_at_0932
    jmp net_at_0829
net_at_088b:
    mov edx, ecx
    xor dh, ch
    xor ch, ch
    and cl, 0xf0
    movsx eax, cx
    and dl, 0xf
    {noimm8s} cmp eax, 0x80
    je net_at_0905
    call IncrementPacketProbs_
    cmp word ptr [_bSendBye], 0
    {disp32} jne net_at_0932
    mov eax, dword ptr [esp + 0xb8]
    cmp eax, dword ptr [_nNetMoves]
    ja net_at_08d9
    {noimm8s} mov ecx, 0xa8
    {noimm8s} mov ebx, OFFSET FLAT:_cLastData
    movsx eax, dx
    mov edx, ebp
net_at_08d2:
    call SendToNode_
    jmp net_at_0932
net_at_08d9:
    movsx esi, dx
    lea eax, [esp + 0xa8]
    mov edx, esi
    call PushInput_
    cmp word ptr [esp + esi*2 + 0xc0], 0
    jne net_at_0932
    {noimm8s} mov ecx, 0xa8
    {noimm8s} mov ebx, OFFSET FLAT:_cLastData
    mov edx, ebp
    mov eax, esi
    jmp net_at_08d2
net_at_0905:
    movsx eax, dx
    add eax, eax
    cmp word ptr [esp + eax + 0xc0], 0
    jne net_at_0932
    {noimm8s} mov esi, 1
    mov edi, dword ptr [esp + 0xe8]
    add edi, esi
    mov word ptr [esp + eax + 0xc0], si
    mov dword ptr [esp + 0xe8], edi
net_at_0932:
    movsx eax, word ptr [esp + 0xe8]
    cmp eax, dword ptr [_nNetPlayerCount]
    {disp32} jl net_at_07ff
    mov eax, esp
    call HandleBigPacket_
    {disp32} jmp net_at_0a62
net_at_0952:
    call GetExtraPackets_
net_at_0957:
    {noimm8s} mov edx, 0x20
    mov ebx, dword ptr [_nLocalPlayer]
    movsx eax, word ptr [_nHostNode]
    shl ebx, 5
    mov ecx, ebp
    {noimm8s} add ebx, OFFSET FLAT:_sPlayerInput
    call SendToNode_
    test ax, ax
    jne net_at_098b
    {noimm8s} push OFFSET FLAT:__nullarea + 13053
    call bail2dos_
    add esp, 4
net_at_098b:
    mov eax, esp
    mov edx, edi
    call MyGetPacket_
    movsx ecx, ax
    cmp ecx, -2
    {disp32} je net_at_0a8f
    test ecx, ecx
    jl net_at_09e1
    mov eax, esp
    mov dx, word ptr [_nHostNode]
    call HandleBigPacket_
    mov ecx, dword ptr [_nNetMoves]
    cmp eax, ecx
    jae net_at_09ca
    movsx ebx, dx
    mov edx, eax
    mov eax, ebx
    call SendACK_
    jmp net_at_0957
net_at_09ca:
    je net_at_0a20
    jbe net_at_0957
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 13095
    call DebugOut_
    add esp, 8
    {disp32} jmp net_at_0957
net_at_09e1:
    mov eax, dword ptr [_lCommStartTime]
    {noimm8s} add eax, 0x960
    cmp eax, dword ptr [_totalclock]
    {disp32} jge net_at_0957
    movsx eax, word ptr [_nHostNode]
    call LogoffPlayer_
    call ResetCommTimeout_
    movsx eax, word ptr [_nHostNode]
    cmp eax, dword ptr [_nLocalPlayer]
    {disp32} je net_at_0408
    {disp32} jmp net_at_0957
net_at_0a20:
    movsx eax, dx
    mov edx, ecx
    call SendACK_
    xor ecx, ecx
    mov si, word ptr [_bFirstNetMove]
    mov word ptr [_nPacketProbs], cx
    test si, si
    je net_at_0a62
    movsx eax, word ptr [_nHostNode]
    shl eax, 5
    mov dx, word ptr [eax + _sPlayerInput]
    mov eax, dword ptr [eax + _sPlayerInput + 4]
    mov word ptr [_levelnew], dx
    mov dword ptr [_nNetTime], eax
net_at_0a62:
    movsx eax, word ptr [_nHostNode]
    shl eax, 5
    mov al, byte ptr [eax + _sPlayerInput + 20]
    xor ah, ah
    mov cx, word ptr [_bFirstNetMove]
    mov word ptr [_nNetMoveFrames], ax
    test cx, cx
    je net_at_0a8f
    xor esi, esi
    mov word ptr [_bFirstNetMove], si
net_at_0a8f:
    {noimm8s} add esp, 0xf4
    {disp32} jmp net_at_0059
SendToNode_:
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x214
    push eax
    push edx
    mov ebp, ebx
    mov dword ptr [esp + 0x214], ecx
    mov al, byte ptr [esp]
    lea edi, [esp + 8]
    mov word ptr [esp + 0x20e], cx
    mov esi, ebx
    xor edx, edx
    mov ah, byte ptr [_wConsoleNode]
    mov dword ptr [esp + 0x218], edx
    add al, ah
    movsx edx, cx
    mov byte ptr [esp + 0x20c], al
    mov byte ptr [esp + 0x20d], al
    mov eax, ebx
    movsx ecx, cx
    call GetChecksum_
    mov word ptr [esp + 0x210], ax
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
net_at_0b03:
    xor eax, eax
    mov ax, word ptr [esp + 4]
    push eax
    xor eax, eax
    mov ax, word ptr [esp + 0x218]
    push eax
    lea eax, [esp + 0x10]
    push eax
    push 0xa
    lea eax, [esp + 0x218]
    push eax
    call _hmiNETNOWSendData
    add esp, 0x14
    mov ebx, dword ptr [esp + 0x218]
    inc ebx
    movsx edx, bx
    mov dword ptr [esp + 0x218], ebx
    {noimm8s} cmp edx, 0x3e8
    jle net_at_0b50
    call AbortNetworkPlay_
    xor eax, eax
    jmp net_at_0ba2
net_at_0b50:
    test ax, ax
    je net_at_0b03
    mov eax, dword ptr [esp + 4]
    mov word ptr [_nLastNode], ax
    mov eax, dword ptr [esp]
    mov word ptr [_nLastType], ax
    mov eax, dword ptr [esp + 0x214]
    mov word ptr [_nLastSize], ax
    movsx eax, word ptr [esp]
    cmp eax, 0x20
    jne net_at_0b9d
    movsx ecx, word ptr [esp + 0x214]
    {noimm8s} mov edi, OFFSET FLAT:_cLastData
    mov esi, ebp
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
net_at_0b9d:
    {noimm8s} mov eax, 1
net_at_0ba2:
    {noimm8s} add esp, 0x21c
    pop ebp
    pop edi
    pop esi
    ret
GetHeader_:
    push ecx
    push ebx
    xor ebx, ebx
    mov bx, dx
    push ebx
    push eax
    call _hmiNETNOWGetHeader
    add esp, 0xc
    pop ecx
    ret
GetBlock_:
    push ecx
    {noimm8s} and ebx, 0xffff
    push ebx
    push edx
    push eax
    call _hmiNETNOWGetBlock
    {noimm8s} mov eax, 1
    add esp, 0xc
    pop ecx
    ret
MyGetPacket_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov ecx, eax
    mov dword ptr [esp + 0x10], edx
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    {disp32} jle net_at_0cf9
    {noimm8s} mov ebp, 0xa
    {disp32} jmp net_at_0cc6
net_at_0c00:
    lea ebx, [esp + 0xc]
    mov eax, esp
    mov edx, ebp
    call GetHeader_
    test ax, ax
    jne net_at_0c4c
    cmp byte ptr [_KB_KeyDown + 1], 0
    je net_at_0c34
    movsx eax, word ptr [_nPacketProbs]
    cmp eax, 0xa
    jl net_at_0c34
    xor bl, bl
    mov byte ptr [_KB_KeyDown + 1], bl
    {disp32} jmp net_at_0cf4
net_at_0c34:
    cmp esi, dword ptr [_totalclock]
    jge net_at_0c00
    call IncrementPacketProbs_
    test eax, eax
    jne net_at_0c66
    call AbortNetworkPlay_
    jmp net_at_0c66
net_at_0c4c:
    xor eax, eax
    movsx edx, word ptr [esp + 0x10]
    mov ax, word ptr [esp + 6]
    cmp eax, edx
    jle net_at_0c70
net_at_0c5c:
    call _hmiNETNOWPostListen
net_at_0c61:
    call IncrementPacketProbs_
net_at_0c66:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp net_at_0d6e
net_at_0c70:
    xor eax, eax
    movzx di, byte ptr [esp + 4]
    mov al, byte ptr [esp + 5]
    cmp di, ax
    jne net_at_0c5c
    xor ah, ah
    and al, 0xf
    mov dx, word ptr [_nTotalPlayers]
    mov dword ptr [esp + 0x14], eax
    cmp ax, dx
    jge net_at_0c61
    {noimm8s} and edi, 0xf0
    mov esi, dword ptr [_totalclock]
    add esi, 0x78
net_at_0ca4:
    movsx ebx, word ptr [esp + 6]
    mov eax, dword ptr [esp + 0xc]
    mov edx, ecx
    call GetBlock_
    test ax, ax
    jne net_at_0d00
    cmp esi, dword ptr [_totalclock]
    jge net_at_0ca4
net_at_0cc1:
    call IncrementPacketProbs_
net_at_0cc6:
    mov esi, dword ptr [_totalclock]
    add esi, 0x1e
    cmp byte ptr [_KB_KeyDown + 1], 0
    {disp32} je net_at_0c00
    movsx eax, word ptr [_nPacketProbs]
    cmp eax, 0xa
    {disp32} jl net_at_0c00
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 1], dl
net_at_0cf4:
    call AbortNetworkPlay_
net_at_0cf9:
    {noimm8s} mov eax, 0xfffffffe
    jmp net_at_0d6e
net_at_0d00:
    movsx edx, word ptr [esp + 6]
    mov eax, ecx
    call GetChecksum_
    xor edx, edx
    cwde
    mov dx, word ptr [esp + 8]
    cmp eax, edx
    {disp32} jne net_at_0c61
    xor eax, edx
    mov ax, word ptr [esp + 6]
    {noimm8s} cmp eax, 0x1f4
    {disp32} jg net_at_0c61
    test di, di
    jne net_at_0d50
    cmp dword ptr [_nNetMoves], 1
    ja net_at_0cc1
    xor eax, eax
    mov al, byte ptr [esp + 4]
    cmp eax, 2
    {disp32} je net_at_0cc6
    {disp32} jmp net_at_0cc1
net_at_0d50:
    movsx eax, di
    {noimm8s} cmp eax, 0x80
    jne net_at_0d68
    mov ebx, dword ptr [_nNetMoves]
    cmp ebx, dword ptr [ecx]
    {disp32} ja net_at_0cc1
net_at_0d68:
    mov eax, dword ptr [esp + 0x14]
    or eax, edi
net_at_0d6e:
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
GetExtraPackets_:
    push ebx
    push ecx
    push edx
    sub esp, 0x10
net_at_0d7d:
    lea ebx, [esp + 0xc]
    {noimm8s} mov edx, 0xa
    mov eax, esp
    call GetHeader_
    test ax, ax
    je net_at_0d99
    call _hmiNETNOWPostListen
    jmp net_at_0d7d
net_at_0d99:
    add esp, 0x10
    pop edx
    pop ecx
    pop ebx
    ret
UnInitNet_:
    push ebx
    push ecx
    push edx
    cmp word ptr [_bNetInitted], 0
    je net_at_0dbb
    call _hmiNETNOWUnInitSystem
    xor ebx, ebx
    mov word ptr [_bNetInitted], bx
net_at_0dbb:
    pop edx
    pop ecx
    pop ebx
    ret
InitNet_:
    push ebx
    push ecx
    movsx eax, dx
    mov word ptr [_nNodes], dx
    cmp eax, 1
    {disp32} je net_at_0e96
    xor eax, eax
    mov ax, dx
    push eax
    call _hmiNETNOWInitSystem
    add esp, 4
    test eax, eax
    je net_at_0df4
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 13140
    call bail2dos_
    add esp, 8
net_at_0df4:
    {noimm8s} push OFFSET FLAT:__nullarea + 13200
    call DebugOut_
    add esp, 4
    call _hmiNETNOWGetNetworkType
    {noimm8s} cmp ax, 4
    jb net_at_0e27
    jbe net_at_0e16
    {noimm8s} cmp ax, 5
    je net_at_0e1d
    jmp net_at_0e27
net_at_0e16:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13231
    jmp net_at_0e22
net_at_0e1d:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13271
net_at_0e22:
    call MonoOut_
net_at_0e27:
    movsx eax, word ptr [_nNodes]
    dec eax
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 13315
    call printf_
    xor eax, eax
    add esp, 8
    mov ax, word ptr [_nNodes]
    push eax
    call _hmiNETNOWFindNodes
    add esp, 4
    test eax, eax
    jne net_at_0e6e
    call AbortNetworkPlay_
    call _hmiNETNOWUnInitSystem
    {noimm8s} push OFFSET FLAT:__nullarea + 13387
    call DebugOut_
    add esp, 4
    xor eax, eax
    pop ecx
    pop ebx
    ret
net_at_0e6e:
    {noimm8s} push OFFSET FLAT:__nullarea + 13355
    call DebugOut_
    add esp, 4
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13435
    call MonoOut_
    call _hmiNETNOWGetConsoleNode
    mov word ptr [_wConsoleNode], ax
    cwde
    mov dword ptr [_nLocalPlayer], eax
net_at_0e96:
    {noimm8s} mov edx, 1
    xor ebx, ebx
    mov word ptr [_bNetInitted], dx
    mov word ptr [_nHostNode], bx
    mov word ptr [_bFirstNetMove], dx
    mov eax, edx
    pop ecx
    pop ebx
    ret
ps_module_end:
