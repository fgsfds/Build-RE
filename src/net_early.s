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
    {noimm8s} mov edi, OFFSET FLAT:__nullarea + 13404
    {noimm8s} mov ebp, OFFSET FLAT:__nullarea + 13406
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
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13409
    inc esi
    call MonoOut_
    cmp esi, 8
    jl net_at_0017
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
    {noimm8s} push OFFSET FLAT:__nullarea + 13411
    inc edx
    inc ebx
    call DebugOut_
    add esp, 8
    cmp edx, 0x20
    jne net_at_0068
    {noimm8s} push OFFSET FLAT:__nullarea + 13409
    call DebugOut_
    xor edx, edx
    add esp, 4
    jmp net_at_0068
net_at_009e:
    {noimm8s} push OFFSET FLAT:__nullarea + 13409
    call DebugOut_
    add esp, 4
    pop ecx
    pop ebx
    ret
SendACK_:
    push ebx
    push ecx
    sub esp, 0x64
    mov ebx, eax
    {noimm8s} mov ecx, 4
    movsx eax, dx
    {noimm8s} mov edx, 0x80
    mov dword ptr [esp], eax
    movsx eax, bx
    mov ebx, esp
    call SendToNode_
    add esp, 0x64
    pop ecx
    pop ebx
    ret
SendNAK_:
    push ebx
    push ecx
    push edx
    sub esp, 0x64
    {noimm8s} mov ecx, 1
    mov ebx, esp
    {noimm8s} mov edx, 0x50
    cwde
net_at_00e8:
    call SendToNode_
net_at_00ed:
    add esp, 0x64
    pop edx
    pop ecx
    pop ebx
    ret
SendGoodbye_:
    push ebx
    push ecx
    push edx
    sub esp, 0x64
    cwde
    mov edx, eax
    shl edx, 6
    movsx edx, word ptr [edx + _PlayerList + 10]
    cmp edx, -4
    jne net_at_00ed
    {noimm8s} mov ecx, 1
    mov ebx, esp
    {noimm8s} mov edx, 0x30
    jmp net_at_00e8
GetChecksum_:
    push ebx
    push ecx
    push esi
    xor ebx, ebx
net_at_011f:
    dec edx
    cmp dx, -1
    je net_at_0136
    mov ecx, edx
    movzx si, byte ptr [eax]
    and cl, 7
    shl esi, cl
    inc eax
    xor ebx, esi
    jmp net_at_011f
net_at_0136:
    mov eax, ebx
    pop esi
    pop ecx
    pop ebx
    ret
AbortNetworkPlay_:
    push ebx
    push edx
    push esi
    push edi
    {noimm8s} mov edi, 0xffffffff
    xor ebx, ebx
    xor edx, edx
    jmp net_at_016a
net_at_014b:
    movsx eax, word ptr [edx + _PlayerList + 10]
    cmp eax, -4
    jne net_at_0166
    movsx eax, bx
    call LogoffPlayer_
    mov word ptr [edx + _PlayerList + 10], di
net_at_0166:
    add edx, 0x40
    inc ebx
net_at_016a:
    movsx eax, word ptr [_nTotalPlayers]
    cmp ebx, eax
    jl net_at_014b
    xor edx, edx
    {noimm8s} mov eax, 0x1f4
    mov dword ptr [_nNetPlayerCount], edx
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 13416
    call StatusMessage_
    cmp word ptr [_bSerialPlay], 0
    je net_at_01b7
    call Close_Serial_
    xor ebx, ebx
    {noimm8s} mov esi, 1
    mov word ptr [_bModemPlay], bx
    mov word ptr [_bSerialPlay], bx
    mov word ptr [_nTotalPlayers], si
net_at_01b7:
    pop edi
    pop esi
    pop edx
    pop ebx
    ret
SendToNode_:
    push esi
    push edi
    push ebp
    sub esp, 0x34
    push eax
    push edx
    mov ebp, ebx
    mov dword ptr [esp + 0x34], ecx
    mov al, byte ptr [esp]
    xor edx, edx
    mov ah, byte ptr [_wConsoleNode]
    mov dword ptr [esp + 0x38], edx
    add al, ah
    movsx edx, cx
    mov byte ptr [esp + 0x2c], al
    mov byte ptr [esp + 0x2d], al
    mov eax, ebx
    mov word ptr [esp + 0x2e], cx
    call GetChecksum_
    mov bx, word ptr [_bSerialPlay]
    mov word ptr [esp + 0x30], ax
    test bx, bx
    {disp32} jne net_at_027f
    lea edi, [esp + 8]
    movsx ecx, cx
    mov esi, ebp
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
net_at_0220:
    movsx eax, word ptr [esp + 0x34]
    push eax
    xor eax, eax
    mov al, byte ptr [esp + 0x30]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 13438
    call DebugOut_
    add esp, 0xc
    xor eax, eax
    mov ax, word ptr [esp + 4]
    push eax
    push 0x20
    lea eax, [esp + 0x10]
    push eax
    push 0xa
    lea eax, [esp + 0x38]
    push eax
    call _hmiNETNOWSendData
    add esp, 0x14
    mov ecx, dword ptr [esp + 0x38]
    inc ecx
    movsx edx, cx
    mov dword ptr [esp + 0x38], ecx
    {noimm8s} cmp edx, 0x3e8
    jle net_at_0278
    call AbortNetworkPlay_
    xor eax, eax
    {disp32} jmp net_at_02f3
net_at_0278:
    test ax, ax
    je net_at_0220
    jmp net_at_02b7
net_at_027f:
    lea ecx, [esp + 0x28]
    xor esi, esi
net_at_0285:
    movsx eax, byte ptr [ecx]
    call CharToBuff_
    inc esi
    inc ecx
    cmp esi, 0xa
    jb net_at_0285
    call SendBuff_
    mov ecx, ebp
    xor edx, edx
    jmp net_at_02a9
net_at_029f:
    movsx eax, byte ptr [ecx]
    call CharToBuff_
    inc edx
    inc ecx
net_at_02a9:
    movsx eax, word ptr [esp + 0x34]
    cmp edx, eax
    jl net_at_029f
    call SendBuff_
net_at_02b7:
    mov eax, dword ptr [esp + 4]
    mov word ptr [_nLastNode], ax
    mov eax, dword ptr [esp]
    {noimm8s} mov edi, OFFSET FLAT:_cLastData
    mov word ptr [_nLastType], ax
    mov eax, dword ptr [esp + 0x34]
    mov esi, ebp
    movsx ecx, ax
    mov word ptr [_nLastSize], ax
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    {noimm8s} mov eax, 1
net_at_02f3:
    add esp, 0x3c
    pop ebp
    pop edi
    pop esi
    ret
GetHeader_:
    push ecx
    push edi
    sub esp, 4
    mov ecx, eax
    cmp word ptr [_bSerialPlay], 0
    jne net_at_0321
    xor eax, eax
    push ebx
    mov ax, dx
    push eax
    push ecx
    call _hmiNETNOWGetHeader
    add esp, 0xc
    mov word ptr [esp], ax
    jmp net_at_0353
net_at_0321:
    movsx ebx, dx
    call CharsInBuffer_
    cmp eax, ebx
    jl net_at_034d
net_at_032d:
    dec edx
    cmp dx, -1
    je net_at_0345
    call Serial_Read_
    mov word ptr [esp], ax
    mov al, byte ptr [esp]
    mov byte ptr [ecx], al
    inc ecx
    jmp net_at_032d
net_at_0345:
    {noimm8s} mov word ptr [esp], 1
    jmp net_at_0353
net_at_034d:
    xor edi, edi
    mov word ptr [esp], di
net_at_0353:
    mov eax, dword ptr [esp]
    add esp, 4
    pop edi
    pop ecx
    ret
ClearBlock_:
    call Serial_Read_
    test eax, eax
    jne ClearBlock_
    ret
GetBlock_:
    push ecx
    push esi
    push edi
    sub esp, 4
    cmp word ptr [_bSerialPlay], 0
    jne net_at_0392
    {noimm8s} and ebx, 0xffff
    push ebx
    push edx
    push eax
    {noimm8s} mov edi, 1
    call _hmiNETNOWGetBlock
    add esp, 0xc
    mov word ptr [esp], di
    jmp net_at_03c4
net_at_0392:
    movsx ecx, bx
    call CharsInBuffer_
    cmp eax, ecx
    jl net_at_03be
net_at_039e:
    dec ebx
    cmp bx, -1
    je net_at_03b6
    call Serial_Read_
    mov word ptr [esp], ax
    mov al, byte ptr [esp]
    mov byte ptr [edx], al
    inc edx
    jmp net_at_039e
net_at_03b6:
    {noimm8s} mov word ptr [esp], 1
    jmp net_at_03c4
net_at_03be:
    xor esi, esi
    mov word ptr [esp], si
net_at_03c4:
    mov eax, dword ptr [esp]
    add esp, 4
    pop edi
    pop esi
    pop ecx
    ret
DoTimeoutQuery_:
    {noimm8s} push OFFSET FLAT:__nullarea + 13491
    {noimm8s} push OFFSET FLAT:__nullarea + 13522
    push 0
    push 2
    call Query_
    add esp, 0x10
    {disp32} jmp RefreshBackground_
GetPacket_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov esi, eax
    movsx eax, word ptr [_nTotalPlayers]
    cmp eax, 1
    {disp32} jle net_at_04e0
    xor edx, edx
    mov dword ptr [esp + 0x14], edx
    {noimm8s} mov ebp, 0xa
    {disp32} jmp net_at_04cd
net_at_0413:
    mov edi, dword ptr [_totalclock]
    add edi, 0x78
net_at_041c:
    lea ebx, [esp + 0xc]
    mov eax, esp
    mov edx, ebp
    call GetHeader_
    test ax, ax
    jne net_at_047e
    cmp byte ptr [_KB_KeyDown + 1], 0
    je net_at_0450
    movsx eax, word ptr [_nLastNode + 2]
    cmp eax, 5
    jl net_at_0450
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 1], dl
    {disp32} jmp net_at_04db
net_at_0450:
    cmp edi, dword ptr [_totalclock]
    jge net_at_041c
    mov cx, word ptr [_nLastNode + 2]
    inc ecx
    movsx eax, cx
    mov word ptr [_nLastNode + 2], cx
    cmp eax, 5
    jne net_at_0474
    call DoTimeoutQuery_
net_at_0474:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp net_at_05c7
net_at_047e:
    xor eax, eax
    mov al, byte ptr [esp + 4]
    xor ebx, ebx
    mov dword ptr [esp + 0x10], eax
    xor eax, eax
    mov ecx, dword ptr [esp + 0x10]
    mov al, byte ptr [esp + 5]
    mov word ptr [_nLastNode + 2], bx
    cmp ax, cx
    je net_at_04b8
    cmp word ptr [_bSerialPlay], 0
    je net_at_04b1
    call ClearBlock_
    jmp net_at_04cd
net_at_04b1:
    call _hmiNETNOWPostListen
    jmp net_at_04cd
net_at_04b8:
    xor ch, ch
    mov di, word ptr [_nTotalPlayers]
    and cl, 0xf
    cmp cx, di
    jl net_at_04ea
net_at_04c9:
    inc dword ptr [esp + 0x14]
net_at_04cd:
    movsx eax, word ptr [esp + 0x14]
    cmp eax, 0x32
    {disp32} jle net_at_0413
net_at_04db:
    call AbortNetworkPlay_
net_at_04e0:
    {noimm8s} mov eax, 0xfffffffe
    {disp32} jmp net_at_05c7
net_at_04ea:
    xor ah, bh
    and al, 0xf0
    mov dword ptr [esp + 0x10], eax
    mov edi, dword ptr [_totalclock]
    add edi, 0x78
net_at_04fb:
    movsx ebx, word ptr [esp + 6]
    mov eax, dword ptr [esp + 0xc]
    mov edx, esi
    call GetBlock_
    test ax, ax
    jne net_at_0522
    cmp edi, dword ptr [_totalclock]
    jge net_at_04fb
    movsx eax, cx
    call SendNAK_
    jmp net_at_04fb
net_at_0522:
    movsx edx, word ptr [esp + 6]
    mov eax, esi
    call GetChecksum_
    xor edx, edx
    cwde
    mov dx, word ptr [esp + 8]
    cmp eax, edx
    jne net_at_0548
    xor eax, edx
    mov ax, word ptr [esp + 6]
    {noimm8s} cmp eax, 0x1f4
    jle net_at_055e
net_at_0548:
    mov ebx, dword ptr [esp + 0x14]
    movsx eax, cx
    inc ebx
    call SendNAK_
    mov dword ptr [esp + 0x14], ebx
    {disp32} jmp net_at_04cd
net_at_055e:
    cmp word ptr [esp + 0x10], 0
    jne net_at_0575
    xor eax, eax
    mov al, byte ptr [esp + 4]
    cmp eax, 2
    {disp32} jne net_at_04c9
net_at_0575:
    movsx eax, word ptr [esp + 0x10]
    cmp eax, 0x50
    jne net_at_05ac
    {noimm8s} mov ebx, OFFSET FLAT:_cLastData
    movsx ecx, word ptr [_nLastSize]
    movsx edx, word ptr [_nLastType]
    movsx eax, word ptr [_nLastNode]
    call SendToNode_
    test ax, ax
    {disp32} je net_at_04e0
    {disp32} jmp net_at_04c9
net_at_05ac:
    {noimm8s} cmp eax, 0x80
    jne net_at_05c1
    mov ebx, dword ptr [_nNetMoves]
    cmp ebx, dword ptr [esi]
    {disp32} ja net_at_04cd
net_at_05c1:
    mov eax, dword ptr [esp + 0x10]
    or eax, ecx
net_at_05c7:
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
UnInitNet_:
    push ebx
    push ecx
    push edx
    cmp word ptr [_bNetInitted], 0
    je net_at_0603
    xor edx, edx
    jmp net_at_05ea
net_at_05e1:
    movsx eax, dx
    call SendGoodbye_
    inc edx
net_at_05ea:
    movsx eax, word ptr [_nTotalPlayers]
    cmp edx, eax
    jl net_at_05e1
    call _hmiNETNOWUnInitSystem
    xor ebx, ebx
    mov word ptr [_bNetInitted], bx
net_at_0603:
    pop edx
    pop ecx
    pop ebx
    ret
InitNet_:
    push ebx
    push ecx
    xor eax, eax
    mov ax, dx
    push eax
    mov word ptr [_nNodes], dx
    call _hmiNETNOWInitSystem
    add esp, 4
    test eax, eax
    je net_at_0630
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 13544
    call bail2dos_
    add esp, 8
net_at_0630:
    {noimm8s} push OFFSET FLAT:__nullarea + 13604
    call DebugOut_
    add esp, 4
    call _hmiNETNOWGetNetworkType
    {noimm8s} cmp ax, 4
    jb net_at_0663
    jbe net_at_0652
    {noimm8s} cmp ax, 5
    je net_at_0659
    jmp net_at_0663
net_at_0652:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13635
    jmp net_at_065e
net_at_0659:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13675
net_at_065e:
    call MonoOut_
net_at_0663:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13719
    movsx edx, word ptr [_nNodes]
    call MonoOut_
    xor eax, eax
    mov ax, word ptr [_nNodes]
    push eax
    call _hmiNETNOWFindNodes
    add esp, 4
    test eax, eax
    jne net_at_06a5
    call AbortNetworkPlay_
    call _hmiNETNOWUnInitSystem
    {noimm8s} push OFFSET FLAT:__nullarea + 13784
    call DebugOut_
    add esp, 4
    xor eax, eax
    pop ecx
    pop ebx
    ret
net_at_06a5:
    {noimm8s} push OFFSET FLAT:__nullarea + 13752
    call DebugOut_
    add esp, 4
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 13832
    call MonoOut_
    call _hmiNETNOWGetConsoleNode
    {noimm8s} mov edx, 1
    mov word ptr [_wConsoleNode], ax
    cwde
    mov word ptr [_bNetInitted], dx
    mov dword ptr [_nLocalPlayer], eax
    mov eax, edx
    pop ecx
    pop ebx
    ret
ps_module_end:
