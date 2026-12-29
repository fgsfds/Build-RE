# Reconstructed runlist.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
GrabRun_:
    push ebx
    push ecx
    push edx
    mov dx, word ptr [_RunCount]
    test dx, dx
    jle runlist_at_0019
    movsx eax, dx
    {noimm8s} cmp eax, 0x6400
    jle runlist_at_002f
runlist_at_0019:
    {noimm8s} mov ecx, 0x7a
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1454
    xor eax, eax
    call __assert_
runlist_at_002f:
    mov bx, word ptr [_RunCount]
    dec ebx
    movsx eax, bx
    mov word ptr [_RunCount], bx
    mov ax, word ptr [eax*2 + _RunFree]
    pop edx
    pop ecx
    pop ebx
    ret
FreeRun_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    mov dx, word ptr [_RunCount]
    test dx, dx
    jl runlist_at_0069
    movsx eax, dx
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_007f
runlist_at_0069:
    {noimm8s} mov ecx, 0x87
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1486
    xor eax, eax
    call __assert_
runlist_at_007f:
    test si, si
    jl runlist_at_008e
    movsx eax, si
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_00a4
runlist_at_008e:
    {noimm8s} mov ecx, 0x88
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1517
    xor eax, eax
    call __assert_
runlist_at_00a4:
    mov ax, word ptr [_RunCount]
    movsx edx, ax
    inc eax
    mov word ptr [edx*2 + _RunFree], si
    movsx edx, si
    mov word ptr [_RunCount], ax
    {noimm8s} mov eax, OFFSET FLAT:_RunData
    shl edx, 3
    add eax, edx
    {noimm8s} mov word ptr [eax + 6], 0xffff
    {noimm8s} mov dword ptr [eax], 0xffffffff
    mov dx, word ptr [eax + 6]
    mov word ptr [eax + 4], dx
    {noimm8s} mov eax, 1
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
HeadRun_:
    push ebx
    push edx
    call GrabRun_
    mov edx, eax
    cwde
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [eax*8 + _RunData + 4], bx
    mov word ptr [eax*8 + _RunData + 6], bx
    mov eax, edx
    pop edx
    pop ebx
    ret
InitRun_:
    push ebx
    push ecx
    push edx
    push esi
    {noimm8s} mov edx, 0x6400
    {noimm8s} mov ecx, 0xffffffff
    xor ebx, ebx
    mov word ptr [_RunCount], dx
    mov word ptr [_nStackCount], bx
    {noimm8s} mov ebx, 0xffffffff
    xor edx, edx
    jmp runlist_at_0152
runlist_at_0132:
    mov dword ptr [eax*8 + _RunData], ebx
    mov word ptr [eax*8 + _RunData + 6], cx
    mov word ptr [eax*2 + _RunFree], dx
    mov word ptr [eax*8 + _RunData + 4], cx
    inc edx
runlist_at_0152:
    movsx eax, dx
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_0132
    call HeadRun_
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [_RunChain], ax
    mov word ptr [_NewRun], ax
    xor eax, eax
    jmp runlist_at_0181
runlist_at_0176:
    shl edx, 6
    inc eax
    mov word ptr [edx + _PlayerList + 62], si
runlist_at_0181:
    movsx edx, ax
    cmp edx, 8
    jl runlist_at_0176
    {noimm8s} mov word ptr [_nRadialSpr], 0xffff
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
UnlinkRun_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    test ax, ax
    jl runlist_at_01aa
    cwde
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_01c0
runlist_at_01aa:
    {noimm8s} mov ecx, 0xda
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1538
    xor eax, eax
    call __assert_
runlist_at_01c0:
    movsx eax, si
    shl eax, 3
    mov dx, word ptr [_RunChain]
    {noimm8s} add eax, OFFSET FLAT:_RunData
    cmp si, dx
    jne runlist_at_01e3
    mov ax, word ptr [eax + 4]
    mov word ptr [_RunChain], ax
    jmp runlist_at_0213
runlist_at_01e3:
    mov bx, word ptr [eax + 6]
    test bx, bx
    jl runlist_at_01fb
    movsx edx, bx
    mov bx, word ptr [eax + 4]
    mov word ptr [edx*8 + _RunData + 4], bx
runlist_at_01fb:
    mov cx, word ptr [eax + 4]
    test cx, cx
    jl runlist_at_0213
    movsx edx, cx
    mov ax, word ptr [eax + 6]
    mov word ptr [edx*8 + _RunData + 6], ax
runlist_at_0213:
    mov eax, esi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
InsertRun_:
    push ebx
    push ecx
    push esi
    push edi
    mov edi, eax
    mov esi, edx
    test ax, ax
    jl runlist_at_022f
    cwde
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_0245
runlist_at_022f:
    {noimm8s} mov ecx, 0xf0
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1567
    xor eax, eax
    call __assert_
runlist_at_0245:
    test si, si
    jl runlist_at_0254
    movsx eax, si
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_026a
runlist_at_0254:
    {noimm8s} mov ecx, 0xf1
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1538
    xor eax, eax
    call __assert_
runlist_at_026a:
    movsx eax, si
    shl eax, 3
    movsx edx, di
    {noimm8s} add eax, OFFSET FLAT:_RunData
    shl edx, 3
    mov word ptr [eax + 6], di
    mov bx, word ptr [edx + _RunData + 4]
    mov word ptr [eax + 4], bx
    test bx, bx
    jl runlist_at_029a
    movsx eax, bx
    mov word ptr [eax*8 + _RunData + 6], si
runlist_at_029a:
    movsx eax, di
    mov word ptr [eax*8 + _RunData + 4], si
    mov eax, esi
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
AddRunRec_:
    push ebx
    push ecx
    push esi
    mov esi, eax
    mov ecx, edx
    call GrabRun_
    mov ebx, eax
    movsx edx, ax
    movsx eax, si
    mov dword ptr [edx*8 + _RunData], ecx
    call InsertRun_
    mov eax, ebx
    pop esi
    pop ecx
    pop ebx
    ret
DoSubRunRec_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    test ax, ax
    jl runlist_at_02e8
    movsx edx, ax
    {noimm8s} cmp edx, 0x6400
    jl runlist_at_02fe
runlist_at_02e8:
    {noimm8s} mov ecx, 0x11e
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1596
    xor eax, eax
    call __assert_
runlist_at_02fe:
    movsx edx, si
    mov eax, edx
    call UnlinkRun_
    mov eax, edx
    call FreeRun_
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
CleanRunRecs_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ax, word ptr [_RunChain]
    mov esi, eax
    test ax, ax
    jl runlist_at_034f
    cwde
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_0344
    {noimm8s} mov ecx, 0x13e
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1623
    xor eax, eax
    call __assert_
runlist_at_0344:
    movsx esi, si
    mov si, word ptr [esi*8 + _RunData + 4]
runlist_at_034f:
    mov edi, esi
    test si, si
    {disp32} jl runlist_at_07bd
    movsx eax, si
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_037a
    {noimm8s} mov ecx, 0x144
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1637
    xor eax, eax
    call __assert_
runlist_at_037a:
    movsx edx, di
    mov eax, dword ptr [edx*8 + _RunData]
    sar eax, 0x10
    mov si, word ptr [edx*8 + _RunData + 4]
    test eax, eax
    jge runlist_at_034f
    mov eax, edx
    call DoSubRunRec_
    jmp runlist_at_034f
SubRunRec_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    test ax, ax
    jl runlist_at_03af
    cwde
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_03c5
runlist_at_03af:
    {noimm8s} mov ecx, 0x166
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1596
    xor eax, eax
    call __assert_
runlist_at_03c5:
    mov edx, dword ptr [_totalmoves]
    movsx eax, si
    neg edx
    mov dword ptr [eax*8 + _RunData], edx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
SendMessageToRunRec_:
    push ecx
    push esi
    push edi
    push ebp
    push eax
    mov edi, edx
    mov ebp, ebx
    cwde
    mov esi, dword ptr [eax*8 + _RunData]
    sar esi, 0x10
    test si, si
    jl runlist_at_0434
    jl runlist_at_0401
    movsx eax, si
    {noimm8s} cmp eax, 0x260000
    jle runlist_at_0417
runlist_at_0401:
    {noimm8s} mov ecx, 0x178
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1651
    xor eax, eax
    call __assert_
runlist_at_0417:
    movsx eax, si
    {noimm8s} cmp eax, 0x260000
    jg runlist_at_0434
    movsx ebx, word ptr [esp]
    mov ecx, eax
    mov edx, ebp
    shl ecx, 2
    mov eax, edi
    call dword ptr [ecx + _funclist]
runlist_at_0434:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ExplodeSignalRun_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov si, word ptr [_RunChain]
    test si, si
    jl runlist_at_0478
    movsx eax, si
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_046d
    {noimm8s} mov ecx, 0x193
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1623
    xor eax, eax
    call __assert_
runlist_at_046d:
    movsx esi, si
    mov si, word ptr [esi*8 + _RunData + 4]
runlist_at_0478:
    mov edi, esi
    test si, si
    {disp32} jl runlist_at_07bd
    movsx eax, si
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_04a3
    {noimm8s} mov ecx, 0x199
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1637
    xor eax, eax
    call __assert_
runlist_at_04a3:
    movsx ecx, di
    mov edx, dword ptr [ecx*8 + _RunData]
    mov si, word ptr [ecx*8 + _RunData + 4]
    test edx, edx
    jl runlist_at_0478
    {noimm8s} mov edx, 0xa0000
    mov eax, ecx
    xor ebx, ebx
    call SendMessageToRunRec_
    jmp runlist_at_0478
PushMoveRun_:
    push ebx
    push edx
    mov ebx, eax
    movsx edx, word ptr [_nStackCount]
    {noimm8s} cmp edx, 0xc8
    jge runlist_at_04f3
    mov ax, word ptr [_nStackCount]
    movsx edx, ax
    inc eax
    mov dword ptr [edx*4 + _sRunStack], ebx
    mov word ptr [_nStackCount], ax
runlist_at_04f3:
    pop edx
    pop ebx
    ret
PopMoveRun_:
    push ebx
    cmp word ptr [_nStackCount], 0
    jg runlist_at_050e
    {noimm8s} push OFFSET FLAT:__nullarea + 1677
    call bail2dos_
    add esp, 4
runlist_at_050e:
    mov bx, word ptr [_nStackCount]
    dec ebx
    movsx eax, bx
    mov word ptr [_nStackCount], bx
    mov eax, dword ptr [eax*4 + _sRunStack]
    pop ebx
    ret
SignalRun_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov edi, edx
    mov dx, word ptr [_RunChain]
    mov esi, eax
    cmp ax, dx
    jne runlist_at_0557
    cmp word ptr [_nStackCount + 2], 0
    je runlist_at_0557
    mov eax, edi
    call PushMoveRun_
    {disp32} jmp runlist_at_0603
runlist_at_0557:
    {noimm8s} mov ebp, OFFSET FLAT:__nullarea + 1444
runlist_at_055c:
    {noimm8s} mov word ptr [_nStackCount + 2], 1
    test si, si
    jl runlist_at_0592
    movsx eax, si
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_0587
    {noimm8s} mov ecx, 0x1d9
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1623
    mov ebx, ebp
    xor eax, eax
    call __assert_
runlist_at_0587:
    movsx esi, si
    mov si, word ptr [esi*8 + _RunData + 4]
runlist_at_0592:
    mov dword ptr [esp], esi
    test si, si
    jl runlist_at_05db
    movsx eax, si
    {noimm8s} cmp eax, 0x6400
    jl runlist_at_05b7
    {noimm8s} mov ecx, 0x1df
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1637
    mov ebx, ebp
    xor eax, eax
    call __assert_
runlist_at_05b7:
    movsx ecx, word ptr [esp]
    mov edx, dword ptr [ecx*8 + _RunData]
    mov si, word ptr [ecx*8 + _RunData + 4]
    test edx, edx
    jl runlist_at_0592
    mov edx, edi
    mov eax, ecx
    xor ebx, ebx
    call SendMessageToRunRec_
    jmp runlist_at_0592
runlist_at_05db:
    xor esi, esi
    mov di, word ptr [_nStackCount]
    mov word ptr [_nStackCount + 2], si
    test di, di
    je runlist_at_0603
    call PopMoveRun_
    mov si, word ptr [_RunChain]
    mov edi, eax
    {disp32} jmp runlist_at_055c
runlist_at_0603:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
InitChan_:
    push ebx
    push ecx
    push edx
    push edi
    {noimm8s} mov edx, 0xffffffff
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [_ChannelList], dx
    mov ebx, edx
    mov word ptr [_ChannelLast], dx
    xor ebx, edx
    jmp runlist_at_0656
runlist_at_062e:
    mov word ptr [edx*8 + _channel + 4], cx
    call HeadRun_
    mov word ptr [edx*8 + _channel], ax
    xor edi, edi
    mov word ptr [edx*8 + _channel + 2], cx
    inc ebx
    mov word ptr [edx*8 + _channel + 6], di
runlist_at_0656:
    movsx edx, bx
    {noimm8s} cmp edx, 0x1000
    jl runlist_at_062e
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
ChangeChannel_:
    push ebx
    push ecx
    mov ebx, eax
    cwde
    shl eax, 3
    cmp word ptr [eax + _channel + 2], 0
    jge runlist_at_068d
    mov cx, word ptr [_ChannelList]
    mov word ptr [_ChannelList], bx
    mov word ptr [eax + _channel + 2], cx
runlist_at_068d:
    movsx eax, bx
    mov word ptr [eax*8 + _channel + 4], dx
    or byte ptr [eax*8 + _channel + 6], 2
    pop ecx
    pop ebx
    ret
ReadyChannel_:
    push ebx
    push edx
    mov edx, eax
    cwde
    shl eax, 3
    cmp word ptr [eax + _channel + 2], 0
    jge runlist_at_06ca
    mov bx, word ptr [_ChannelList]
    mov word ptr [_ChannelList], dx
    mov word ptr [eax + _channel + 2], bx
runlist_at_06ca:
    movsx eax, dx
    or byte ptr [eax*8 + _channel + 6], 1
    pop edx
    pop ebx
    ret
ProcessChannels_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    xor ebp, ebp
runlist_at_06e3:
    {noimm8s} mov edi, 0xffffffff
    mov esi, edi
runlist_at_06ea:
    mov dx, word ptr [_ChannelList]
    test dx, dx
    {disp32} jl runlist_at_07a6
    movsx eax, dx
    {noimm8s} mov ebx, OFFSET FLAT:_channel
    shl eax, 3
    add ebx, eax
    mov ax, word ptr [ebx + 2]
    mov cx, word ptr [ebx + 6]
    mov dword ptr [esp], eax
    mov eax, ecx
    xor ah, ch
    and al, 2
    cwde
    test eax, eax
    je runlist_at_073a
    mov eax, ecx
    xor al, 2
    mov word ptr [ebx + 6], ax
    movsx edx, word ptr [_ChannelList]
    movsx eax, word ptr [ebx]
    {noimm8s} or edx, 0x10000
    call SignalRun_
runlist_at_073a:
    xor ch, ch
    and cl, 1
    movsx eax, cx
    test eax, eax
    je runlist_at_0757
    xor byte ptr [ebx + 6], 1
    {noimm8s} mov edx, 0x30000
    movsx eax, word ptr [ebx]
    call SignalRun_
runlist_at_0757:
    cmp word ptr [ebx + 6], 0
    jne runlist_at_0771
    movsx eax, word ptr [_ChannelList]
    {noimm8s} mov word ptr [eax*8 + _channel + 2], 0xffff
    jmp runlist_at_0798
runlist_at_0771:
    movsx eax, si
    cmp eax, -1
    jne runlist_at_0784
    mov si, word ptr [_ChannelList]
    mov edi, esi
    jmp runlist_at_0798
runlist_at_0784:
    mov dx, word ptr [_ChannelList]
    movsx eax, di
    mov edi, edx
    mov word ptr [eax*8 + _channel + 2], dx
runlist_at_0798:
    mov eax, dword ptr [esp]
    mov word ptr [_ChannelList], ax
    {disp32} jmp runlist_at_06ea
runlist_at_07a6:
    movsx eax, si
    mov word ptr [_ChannelList], si
    cmp eax, -1
    {disp32} jne runlist_at_06e3
    add esp, 4
runlist_at_07bc:
    pop ebp
runlist_at_07bd:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
FindChannel_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    xor edx, edx
    xor eax, eax
runlist_at_07cc:
    movsx ebx, word ptr [eax + _channel + 4]
    cmp ebx, -1
    jne runlist_at_07e5
    mov word ptr [eax + _channel + 4], cx
    mov eax, edx
    pop edx
    pop ecx
    pop ebx
    ret
runlist_at_07e5:
    add eax, 8
    inc edx
    {noimm8s} cmp eax, 0x8000
    jl runlist_at_07cc
    {noimm8s} mov eax, 0xffffffff
    pop edx
    pop ecx
    pop ebx
    ret
AllocChannel_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    test eax, eax
    je runlist_at_0822
    xor edx, edx
    xor eax, eax
runlist_at_0806:
    movsx ebx, word ptr [eax + _channel + 4]
    cmp ebx, ecx
    jne runlist_at_0817
    mov eax, edx
    pop edx
    pop ecx
    pop ebx
    ret
runlist_at_0817:
    add eax, 8
    inc edx
    {noimm8s} cmp eax, 0x8000
    jl runlist_at_0806
runlist_at_0822:
    mov eax, ecx
    call FindChannel_
    pop edx
    pop ecx
    pop ebx
    ret
ExecObjects_:
    push edx
    call ProcessChannels_
    {noimm8s} mov edx, 0x20000
    movsx eax, word ptr [_RunChain]
    call SignalRun_
    pop edx
    ret
    {load} mov eax, eax
runlist_dispatch_0848:
    .long runlist_at_0a4c
runlist_dispatch_084c:
    .long runlist_at_0b3b
runlist_dispatch_0850:
    .long runlist_at_235d
runlist_dispatch_0854:
    .long runlist_at_235d
runlist_dispatch_0858:
    .long runlist_at_0c29
runlist_dispatch_085c:
    .long runlist_at_0c6e
runlist_dispatch_0860:
    .long runlist_at_0d34
runlist_dispatch_0864:
    .long runlist_at_0e15
runlist_dispatch_0868:
    .long runlist_at_0e92
runlist_dispatch_086c:
    .long runlist_at_0f30
runlist_dispatch_0870:
    .long runlist_at_1014
runlist_dispatch_0874:
    .long runlist_at_1036
runlist_dispatch_0878:
    .long runlist_at_10bc
runlist_dispatch_087c:
    .long runlist_at_1014
runlist_dispatch_0880:
    .long runlist_at_114c
runlist_dispatch_0884:
    .long runlist_at_1193
runlist_dispatch_0888:
    .long runlist_at_1252
runlist_dispatch_088c:
    .long runlist_at_12b1
runlist_dispatch_0890:
    .long runlist_at_235d
runlist_dispatch_0894:
    .long runlist_at_235d
runlist_dispatch_0898:
    .long runlist_at_1402
runlist_dispatch_089c:
    .long runlist_at_235d
runlist_dispatch_08a0:
    .long runlist_at_21e5
runlist_dispatch_08a4:
    .long runlist_at_141c
runlist_dispatch_08a8:
    .long runlist_at_1496
runlist_dispatch_08ac:
    .long runlist_at_1532
runlist_dispatch_08b0:
    .long runlist_at_15ce
runlist_dispatch_08b4:
    .long runlist_at_166a
runlist_dispatch_08b8:
    .long runlist_at_235d
runlist_dispatch_08bc:
    .long runlist_at_235d
runlist_dispatch_08c0:
    .long runlist_at_1706
runlist_dispatch_08c4:
    .long runlist_at_1781
runlist_dispatch_08c8:
    .long runlist_at_17d5
runlist_dispatch_08cc:
    .long runlist_at_1846
runlist_dispatch_08d0:
    .long runlist_at_18c1
runlist_dispatch_08d4:
    .long runlist_at_18c1
runlist_dispatch_08d8:
    .long runlist_at_18f0
runlist_dispatch_08dc:
    .long runlist_at_1014
runlist_dispatch_08e0:
    .long runlist_at_1922
runlist_dispatch_08e4:
    .long runlist_at_1976
runlist_dispatch_08e8:
    .long runlist_at_19a1
runlist_dispatch_08ec:
    .long runlist_at_19b9
runlist_dispatch_08f0:
    .long runlist_at_19d1
runlist_dispatch_08f4:
    .long runlist_at_19e9
runlist_dispatch_08f8:
    .long runlist_at_1a01
runlist_dispatch_08fc:
    .long runlist_at_235d
runlist_dispatch_0900:
    .long runlist_at_235d
runlist_dispatch_0904:
    .long runlist_at_1a0e
runlist_dispatch_0908:
    .long runlist_at_1a50
runlist_dispatch_090c:
    .long runlist_at_227e
runlist_dispatch_0910:
    .long runlist_at_1aa7
runlist_dispatch_0914:
    .long runlist_at_1b70
runlist_dispatch_0918:
    .long runlist_at_1c64
runlist_dispatch_091c:
    .long runlist_at_1d36
runlist_dispatch_0920:
    .long runlist_at_1db7
runlist_dispatch_0924:
    .long runlist_at_1e40
runlist_dispatch_0928:
    .long runlist_at_1e90
runlist_dispatch_092c:
    .long runlist_at_1eec
runlist_dispatch_0930:
    .long runlist_at_1f75
runlist_dispatch_0934:
    .long runlist_at_235d
runlist_dispatch_0938:
    .long runlist_at_2020
runlist_dispatch_093c:
    .long runlist_at_20ce
runlist_dispatch_0940:
    .long runlist_at_1f1e
runlist_dispatch_0944:
    .long runlist_at_2158
runlist_dispatch_0948:
    .long runlist_at_235d
runlist_dispatch_094c:
    .long runlist_at_235d
runlist_dispatch_0950:
    .long runlist_at_235d
runlist_dispatch_0954:
    .long runlist_at_21ac
runlist_dispatch_0958:
    .long runlist_at_235d
runlist_dispatch_095c:
    .long runlist_at_22b8
runlist_dispatch_0960:
    .long runlist_at_22b8
runlist_dispatch_0964:
    .long runlist_at_235d
runlist_dispatch_0968:
    .long runlist_at_235d
runlist_dispatch_096c:
    .long runlist_at_235d
runlist_dispatch_0970:
    .long runlist_at_2183
runlist_dispatch_0974:
    .long runlist_at_235d
runlist_dispatch_0978:
    .long runlist_at_235d
runlist_dispatch_097c:
    .long runlist_at_235d
runlist_dispatch_0980:
    .long runlist_at_235d
runlist_dispatch_0984:
    .long runlist_at_2355
runlist_dispatch_0988:
    .long runlist_at_235d
runlist_dispatch_098c:
    .long runlist_at_235d
runlist_dispatch_0990:
    .long runlist_at_235d
runlist_dispatch_0994:
    .long runlist_at_235d
runlist_dispatch_0998:
    .long runlist_at_235d
ProcessSectorTag_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x5c
    mov esi, eax
    mov ecx, edx
    {noimm8s} mov edi, 0x3e8
    movzx ebp, bx
    mov dword ptr [esp + 0x44], edx
    mov edx, ebp
    mov eax, ebp
    sar edx, 0x1f
    idiv edi
    movsx eax, dx
    call AllocChannel_
    {noimm8s} mov edx, 0x3e8
    mov edi, eax
    mov dword ptr [esp + 0x40], edx
    mov eax, ebp
    mov edx, ebp
    mov ebp, dword ptr [esp + 0x40]
    sar edx, 0x1f
    idiv ebp
    {noimm8s} mov ebp, 0x3e8
    shl eax, 0xc
    movsx edx, cx
    mov dword ptr [esp + 0x48], eax
    mov eax, edx
    sar edx, 0x1f
    idiv ebp
    mov dword ptr [esp + 0x54], eax
    test ax, ax
    jne runlist_at_0a03
    {noimm8s} mov dword ptr [esp + 0x54], 1
runlist_at_0a03:
    shl dword ptr [esp + 0x54], 2
    movsx edx, word ptr [esp + 0x44]
    {noimm8s} mov ebp, 0x3e8
    mov eax, edx
    sar edx, 0x1f
    idiv ebp
    mov eax, edx
    dec eax
    mov dword ptr [esp + 0x44], edx
    {noimm8s} cmp ax, 0x54
    {disp32} ja runlist_at_235d
    xor edx, edx
    mov dx, ax
    imul eax, dword ptr [esp + 0x54], 0x64
    mov ebp, esi
    shl ebp, 3
    add ebp, esi
    shl ebp, 2
    add ebp, esi
    mov dword ptr [esp + 0x58], eax
    jmp dword ptr cs:[edx*4 + runlist_dispatch_0848]
runlist_at_0a4c:
    mov eax, esi
    {noimm8s} mov ecx, 0xffffffff
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 12]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 12]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ecx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    push ebp
    {noimm8s} mov eax, 2
    mov edx, dword ptr [esp + 0x5c]
    push eax
    imul eax, edx, 0x64
    cwde
    push eax
    imul eax, edx, 0x64
    cwde
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    xor eax, eax
    push eax
    call BuildElevC_
    mov edx, eax
    movsx eax, di
    add esp, 0x24
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    {noimm8s} mov eax, 1
    push eax
    movsx ebx, si
    push eax
    movsx ecx, word ptr [esp + 0x50]
    call BuildLink_
    add esp, 8
    movsx edx, ax
    movsx eax, di
    call BuildSwPressSector_
    mov edx, eax
    movsx eax, di
runlist_at_0af5:
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
    push eax
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} mov ebx, 0x3c
runlist_at_0b16:
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    movsx eax, di
    call BuildSwPause_
runlist_at_0b29:
    mov edx, eax
    movsx eax, di
runlist_at_0b2e:
    movsx eax, word ptr [eax*8 + _channel]
    {disp32} jmp runlist_at_1d2c
runlist_at_0b3b:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebp
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
    push ebx
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    {noimm8s} mov eax, 1
    push eax
    movsx ebx, si
    push eax
    movsx ecx, word ptr [esp + 0x50]
    call BuildLink_
    add esp, 8
    movsx edx, ax
    movsx eax, di
    call BuildSwPressSector_
    mov edx, eax
    movsx eax, di
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
    push eax
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} mov ebx, 0x3c
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    movsx eax, di
    call BuildSwPause_
runlist_at_0c19:
    movsx ebx, di
runlist_at_0c1c:
    movsx ebx, word ptr [ebx*8 + _channel]
    {disp32} jmp runlist_at_1d28
runlist_at_0c29:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    {noimm8s} mov ecx, 0xffffffff
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    mov ebx, ecx
    inc edx
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
runlist_at_0c57:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    push ecx
    {disp32} jmp runlist_at_0e56
runlist_at_0c6e:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    {noimm8s} mov ecx, 0xffffffff
    {noimm8s} mov ebx, 1
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    push ebp
    push ecx
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} push 0x190
    {noimm8s} push 0x190
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    {noimm8s} mov eax, 1
    push eax
    push eax
    {noimm8s} mov eax, 2
    push eax
    movsx ebx, si
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    movsx eax, di
    call BuildSwStepOn_
    mov edx, eax
    movsx eax, di
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    mov eax, esi
    shl eax, 3
    add eax, esi
    mov dword ptr [esi + eax*4 + _sector + 16], ecx
    {disp32} jmp runlist_at_235d
runlist_at_0d34:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    push ecx
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    {noimm8s} mov eax, 1
    push eax
    push eax
    movsx ebx, si
    call BuildLink_
    add esp, 8
    movsx edx, ax
    movsx eax, di
    call BuildSwStepOn_
    mov edx, eax
    movsx eax, di
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
    push eax
    {noimm8s} mov eax, 2
    {noimm8s} mov ecx, 8
    push eax
    movsx ebx, si
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    movsx eax, di
    call BuildSwNotOnPause_
    {disp32} jmp runlist_at_0c19
runlist_at_0e15:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    add edx, ecx
runlist_at_0e31:
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ecx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    push ebp
runlist_at_0e56:
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
runlist_at_0e6e:
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    {disp32} jmp runlist_at_0b2e
runlist_at_0e92:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebp
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    push ebx
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    movsx ebx, di
    call BuildElevF_
    add esp, 0x20
    movsx ebx, word ptr [ebx*8 + _channel]
    mov edx, eax
    mov eax, ebx
runlist_at_0f12:
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
    push eax
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} mov ebx, 0x96
    {disp32} jmp runlist_at_0b16
runlist_at_0f30:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    {noimm8s} mov ecx, 0xffffffff
    {noimm8s} mov ebx, 1
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    push ecx
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
runlist_at_0f8a:
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    {noimm8s} mov eax, 1
    push eax
    push eax
    movsx ebx, si
    call BuildLink_
    add esp, 8
    movsx edx, ax
    movsx eax, di
    call BuildSwStepOn_
    mov edx, eax
    movsx eax, di
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
    push eax
    {noimm8s} mov eax, 2
    {noimm8s} mov ecx, 8
    push eax
    movsx ebx, si
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    movsx eax, di
    call BuildSwNotOnPause_
    {disp32} jmp runlist_at_0b29
runlist_at_1014:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    {noimm8s} mov ecx, 0xffffffff
    {noimm8s} mov ebx, 1
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    {disp32} jmp runlist_at_0e31
runlist_at_1036:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    {noimm8s} mov ecx, 0xffffffff
    {noimm8s} mov ebx, 1
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebp
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    push ebx
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    {disp32} jmp runlist_at_0f12
runlist_at_10bc:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    push ecx
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 1
    {disp32} jmp runlist_at_1233
runlist_at_114c:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    {noimm8s} mov ecx, 0xffffffff
    {noimm8s} mov ebx, 1
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebp
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    push ebx
    {disp32} jmp runlist_at_0e56
runlist_at_1193:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    sub eax, 8
    push eax
    mov eax, esi
    shl eax, 3
    add eax, esi
    mov ecx, dword ptr [edx + eax*4 + _sector + 12]
    push ecx
    {noimm8s} mov eax, 2
    mov ecx, dword ptr [esp + 0x5c]
    push eax
    imul eax, ecx, 0x64
    cwde
    push eax
    {noimm8s} mov eax, 0xc8
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    xor eax, eax
    push eax
    movsx ebx, di
    call BuildElevC_
    add esp, 0x24
    movsx ebx, word ptr [ebx*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    {noimm8s} mov eax, 1
    push eax
    push eax
    movsx ebx, si
    call BuildLink_
    add esp, 8
    movsx edx, ax
    movsx eax, di
    call BuildSwStepOn_
    mov edx, eax
    movsx eax, di
runlist_at_121e:
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
runlist_at_1233:
    push eax
    {noimm8s} mov eax, 2
    push eax
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    movsx eax, di
    call BuildSwReady_
    {disp32} jmp runlist_at_0b29
runlist_at_1252:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    sub eax, 8
    push eax
    mov eax, esi
    shl eax, 3
    add eax, esi
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
    push ebx
    {noimm8s} mov eax, 2
    mov ebx, dword ptr [esp + 0x5c]
    push eax
    imul eax, ebx, 0x64
    cwde
    push eax
    {noimm8s} mov eax, 0xc8
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    xor eax, eax
    push eax
    call BuildElevC_
    mov edx, eax
    movsx eax, di
    add esp, 0x24
    {disp32} jmp runlist_at_121e
runlist_at_12b1:
    mov ebx, esi
    mov eax, esi
    shl ebx, 3
    shl eax, 3
    add ebx, esi
    add eax, esi
    shl ebx, 2
    shl eax, 2
    add ebx, esi
    add eax, esi
    mov edx, dword ptr [ebx + _sector + 16]
    mov ecx, dword ptr [eax + _sector + 12]
    sub edx, ecx
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov ebx, eax
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebp, dword ptr [edx + eax*4 + _sector + 12]
    mov eax, esi
    shl eax, 3
    add ebx, ebp
    add eax, esi
    push ebx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    push ebx
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    {noimm8s} push 0xc8
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    mov ebx, esi
    call AddRunRec_
    mov eax, esi
    shl ebx, 3
    shl eax, 3
    add ebx, esi
    add eax, esi
    shl ebx, 2
    shl eax, 2
    add ebx, esi
    add eax, esi
    mov edx, dword ptr [ebx + _sector + 16]
    mov ecx, dword ptr [eax + _sector + 12]
    sub edx, ecx
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov ebx, eax
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov eax, dword ptr [edx + eax*4 + _sector + 12]
    add eax, ebx
    sub eax, 8
    push eax
    mov eax, esi
    shl eax, 3
    add eax, esi
    mov ebp, dword ptr [edx + eax*4 + _sector + 12]
    push ebp
    {noimm8s} mov eax, 2
    mov edx, dword ptr [esp + 0x5c]
    push eax
    imul eax, edx, 0x64
    cwde
    push eax
    {noimm8s} mov eax, 0xc8
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    xor eax, eax
    push eax
    movsx ebx, di
    call BuildElevC_
    add esp, 0x24
    movsx ebx, word ptr [ebx*8 + _channel]
    mov edx, eax
    mov eax, ebx
runlist_at_13db:
    call AddRunRec_
    {noimm8s} mov eax, 1
    push eax
    push eax
    movsx ebx, si
    call BuildLink_
    add esp, 8
runlist_at_13f2:
    movsx edx, ax
    movsx eax, di
    call BuildSwStepOn_
    {disp32} jmp runlist_at_0b29
runlist_at_1402:
    {noimm8s} mov eax, 1
    push eax
    push eax
    {noimm8s} mov eax, 2
    push eax
    movsx ebx, si
    call BuildLink_
    add esp, 0xc
    jmp runlist_at_13f2
runlist_at_141c:
    mov eax, esi
    {noimm8s} mov ecx, 0xffffffff
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 12]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    push ecx
    {noimm8s} mov eax, 2
    mov edx, dword ptr [esp + 0x5c]
    push eax
    imul eax, edx, 0x64
    cwde
    push eax
    imul eax, edx, 0x64
    cwde
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    xor eax, eax
    push eax
    call BuildElevC_
    mov edx, eax
    movsx eax, di
    add esp, 0x24
    {disp32} jmp runlist_at_0af5
runlist_at_1496:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ecx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    push ebp
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
    push eax
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} mov ebx, 0x12c
    {disp32} jmp runlist_at_0b16
runlist_at_1532:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebp
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    push ebx
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
    push eax
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} mov ebx, 0x1c2
    {disp32} jmp runlist_at_0b16
runlist_at_15ce:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    push ecx
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
    push eax
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} mov ebx, 0x258
    {disp32} jmp runlist_at_0b16
runlist_at_166a:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ecx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    push ebp
    {noimm8s} mov eax, 2
    push eax
    movsx eax, word ptr [esp + 0x60]
    imul eax, eax, 0x64
    push eax
    movsx eax, word ptr [esp + 0x64]
    imul eax, eax, 0x64
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
    push eax
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} mov ebx, 0x384
    {disp32} jmp runlist_at_0b16
runlist_at_1706:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebp
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    push ebx
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} push 0x7fff
    {noimm8s} push 0x7fff
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    {disp32} jmp runlist_at_13db
runlist_at_1781:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    push ecx
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} push 0x7fff
    {noimm8s} push 0x7fff
    {disp32} jmp runlist_at_0e6e
runlist_at_17d5:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    push ecx
    shl eax, 3
    {noimm8s} mov ecx, 0xffffffff
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 12]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebp, dword ptr [edx + eax*4 + _sector + 12]
    push ebp
    {noimm8s} mov eax, 2
    mov ebx, dword ptr [esp + 0x5c]
    push eax
    imul eax, ebx, 0x64
    cwde
    push eax
    imul eax, ebx, 0x64
    cwde
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    {noimm8s} mov eax, 0x14
    push eax
    movsx edx, di
    {disp32} jmp runlist_at_1e86
runlist_at_1846:
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    {noimm8s} mov ecx, 0xffffffff
    add eax, esi
    mov ebx, ecx
    push ebp
    mov edx, dword ptr [edx + eax*4 + _sector + 12]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
    push ebx
    {noimm8s} mov eax, 2
    mov ecx, dword ptr [esp + 0x5c]
    push eax
    imul eax, ecx, 0x64
    cwde
    push eax
    imul eax, ecx, 0x64
    cwde
    push eax
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    {noimm8s} mov eax, 0x1c
    push eax
    call BuildElevC_
    mov edx, eax
    movsx eax, di
    add esp, 0x24
    {disp32} jmp runlist_at_0b2e
runlist_at_18c1:
    mov bx, word ptr [_nEnergyTowers]
    movsx edx, word ptr [esp + 0x44]
    inc ebx
    mov eax, esi
    mov word ptr [_nEnergyTowers], bx
    call BuildEnergyBlock_
    cmp edx, 0x24
    {disp32} jne runlist_at_235d
    mov word ptr [_nFinaleSpr], ax
    {disp32} jmp runlist_at_235d
runlist_at_18f0:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    {disp32} jmp runlist_at_0c57
runlist_at_1922:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebp
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    push ebx
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} push 0x7fff
    {noimm8s} push 0x7fff
    {disp32} jmp runlist_at_0f8a
runlist_at_1976:
    xor edx, edx
    mov dx, bx
    {noimm8s} mov ebx, 0x3e8
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov edi, 2
runlist_at_198c:
    movsx ebx, dx
    movsx eax, si
    movsx edx, cx
    mov ecx, edi
    call AddMovingSector_
    {disp32} jmp runlist_at_235d
runlist_at_19a1:
    xor edx, edx
    mov dx, bx
    {noimm8s} mov ebx, 0x3e8
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov edi, 0x12
    jmp runlist_at_198c
runlist_at_19b9:
    xor edx, edx
    mov dx, bx
    {noimm8s} mov ebx, 0x3e8
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov edi, 0x3a
    jmp runlist_at_198c
runlist_at_19d1:
    xor edx, edx
    mov dx, bx
    {noimm8s} mov ebx, 0x3e8
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov edi, 0x7a
    jmp runlist_at_198c
runlist_at_19e9:
    xor edx, edx
    mov dx, bx
    {noimm8s} mov ebx, 0x3e8
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov edi, 0x5a
    jmp runlist_at_198c
runlist_at_1a01:
    movsx eax, si
    call CreatePushBlock_
    {disp32} jmp runlist_at_235d
runlist_at_1a0e:
    {noimm8s} mov ecx, 1
    {noimm8s} mov ebx, 0xffffffff
    movsx esi, si
    mov edx, dword ptr [ebp + _sector + 12]
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
    push ebx
    mov ecx, dword ptr [ebp + _sector + 12]
    push ecx
    push 2
    movsx eax, word ptr [esp + 0x64]
    push eax
    {noimm8s} push 0xc8
    {disp32} jmp runlist_at_1e76
runlist_at_1a50:
    {noimm8s} mov ecx, 0xffffffff
    movsx esi, si
    mov edx, dword ptr [ebp + _sector + 12]
    mov ebx, ecx
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 12]
    push ecx
    mov eax, dword ptr [ebp + _sector + 12]
    push eax
    push 2
    movsx eax, word ptr [esp + 0x64]
    push eax
    {noimm8s} push 0xc8
    mov eax, esi
    call FindWallSprites_
    cwde
    push eax
    push esi
    movsx ebx, di
    push ebx
    push 0
    call BuildElevC_
    add esp, 0x24
    {disp32} jmp runlist_at_0c1c
runlist_at_1aa7:
    mov edx, dword ptr [ebp + _sector + 16]
    mov ebx, dword ptr [ebp + _sector + 12]
    sub edx, ebx
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    add eax, ebx
    push eax
    mov eax, dword ptr [ebp + _sector + 16]
    push eax
    movsx eax, word ptr [esp + 0x5c]
    imul eax, eax, 0x64
    push 2
    push eax
    movsx ebx, si
    {noimm8s} push 0xc8
    mov eax, ebx
    call FindWallSprites_
    cwde
    push eax
    push ebx
    movsx edi, di
    push edi
    call BuildElevF_
    add esp, 0x20
    movsx ecx, word ptr [edi*8 + _channel]
    mov edx, eax
    mov eax, ecx
    call AddRunRec_
    mov edx, dword ptr [ebp + _sector + 16]
    mov ecx, dword ptr [ebp + _sector + 12]
    sub edx, ecx
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    add eax, ecx
    sub eax, 8
    push eax
    push ecx
    push 2
    movsx eax, word ptr [esp + 0x64]
    push eax
    {noimm8s} push 0xc8
    mov eax, ebx
    call FindWallSprites_
    cwde
    push eax
    push ebx
    push edi
    push 0
    call BuildElevC_
    add esp, 0x24
    movsx ebx, word ptr [edi*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    push 0
    push 1
    push 2
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    mov eax, edi
    call BuildSwReady_
    {disp32} jmp runlist_at_1d20
runlist_at_1b70:
    mov ebx, dword ptr [ebp + _sector + 16]
    mov ecx, dword ptr [ebp + _sector + 12]
    mov edx, ebx
    sub edx, ecx
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    push ebx
    add eax, ecx
    push eax
    movsx eax, word ptr [esp + 0x5c]
    imul eax, eax, 0x64
    push 2
    push eax
    movsx ebx, si
    push eax
    mov eax, ebx
    call FindWallSprites_
    cwde
    push eax
    movsx edi, di
    push ebx
    mov esi, edi
    push edi
    shl esi, 3
    call BuildElevF_
    add esp, 0x20
    movsx ecx, word ptr [esi + _channel]
    mov edx, eax
    mov eax, ecx
    call AddRunRec_
    mov ecx, dword ptr [ebp + _sector + 12]
    mov edx, dword ptr [ebp + _sector + 16]
    sub edx, ecx
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    push ecx
    add eax, ecx
    push eax
    push 2
    movsx eax, word ptr [esp + 0x64]
    push eax
    push eax
    mov eax, ebx
    call FindWallSprites_
    cwde
    push eax
    push ebx
    push edi
    push 0
    call BuildElevC_
    add esp, 0x24
    movsx ecx, word ptr [esi + _channel]
    mov edx, eax
    mov eax, ecx
    call AddRunRec_
    push 1
    push 1
    movsx ecx, word ptr [esp + 0x50]
    call BuildLink_
    add esp, 8
    movsx edx, ax
    mov eax, edi
    call BuildSwPressSector_
    movsx ebx, word ptr [esi + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    push 0
    push -1
    push 2
    {noimm8s} mov ebx, 0x3c
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    mov eax, edi
    call BuildSwPause_
    movsx ebx, word ptr [esi + _channel]
    {disp32} jmp runlist_at_1d28
runlist_at_1c64:
    mov eax, dword ptr [ebp + _sector + 16]
    mov ebx, dword ptr [ebp + _sector + 12]
    push eax
    sub eax, ebx
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    add eax, ebx
    push eax
    push 2
    movsx ecx, word ptr [esp + 0x64]
    push ecx
    movsx ebx, si
    push ecx
    mov eax, ebx
    call FindWallSprites_
    cwde
    push eax
    push ebx
    movsx edi, di
    push edi
    push 0
    call BuildElevC_
    add esp, 0x24
    movsx edx, word ptr [edi*8 + _channel]
    mov dword ptr [esp + 0x40], edx
    mov edx, eax
    mov eax, dword ptr [esp + 0x40]
    call AddRunRec_
    mov eax, dword ptr [ebp + _sector + 12]
    mov edx, dword ptr [ebp + _sector + 16]
    sub edx, eax
    push eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    add eax, dword ptr [ebp + _sector + 12]
    push eax
    push 2
    push ecx
    push ecx
    mov eax, ebx
    call FindWallSprites_
    cwde
    push eax
    push ebx
    push edi
    push 0
    call BuildElevC_
    add esp, 0x24
    movsx ebx, word ptr [edi*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    push 0
    push -1
    push 2
    {noimm8s} mov ebx, 0x96
runlist_at_1d0e:
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    mov eax, edi
    call BuildSwPause_
runlist_at_1d20:
    movsx ebx, word ptr [edi*8 + _channel]
runlist_at_1d28:
    mov edx, eax
    mov eax, ebx
runlist_at_1d2c:
    call AddRunRec_
    {disp32} jmp runlist_at_235d
runlist_at_1d36:
    {noimm8s} mov ecx, 0xffffffff
    movsx esi, si
    mov edx, dword ptr [ebp + _sector + 12]
    mov ebx, ecx
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
    push ebx
    mov ecx, dword ptr [ebp + _sector + 16]
    push ecx
    push 2
    movsx eax, word ptr [esp + 0x64]
    push eax
    push eax
    mov eax, esi
    call FindWallSprites_
    cwde
    push eax
    push esi
    movsx edi, di
    push edi
    push 0
    call BuildElevC_
    add esp, 0x24
    movsx ebx, word ptr [edi*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    push 1
    push 1
    movsx ecx, word ptr [esp + 0x50]
    mov ebx, esi
    call BuildLink_
    add esp, 8
    movsx edx, ax
    mov eax, edi
    call BuildSwPressSector_
    {disp32} jmp runlist_at_1d20
runlist_at_1db7:
    {noimm8s} mov ecx, 0xffffffff
    movsx esi, si
    mov edx, dword ptr [ebp + _sector + 12]
    mov ebx, ecx
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
    push ebx
    mov ecx, dword ptr [ebp + _sector + 16]
    push ecx
    push 2
    movsx eax, word ptr [esp + 0x64]
    push eax
    push eax
    mov eax, esi
    call FindWallSprites_
    cwde
    push eax
    push esi
    movsx ebp, di
    push ebp
    push 0
    call BuildElevC_
    add esp, 0x24
    movsx ebx, word ptr [ebp*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    push 1
    push 1
    movsx ecx, word ptr [esp + 0x50]
    mov ebx, esi
    call BuildLink_
    add esp, 8
    movsx edx, ax
    mov eax, ebp
    call BuildSwPressSector_
runlist_at_1e33:
    movsx ebx, word ptr [ebp*8 + _channel]
    {disp32} jmp runlist_at_1d28
runlist_at_1e40:
    {noimm8s} mov ecx, 0xffffffff
    movsx esi, si
    mov edx, dword ptr [ebp + _sector + 12]
    mov ebx, ecx
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
    push ebx
    mov ecx, dword ptr [ebp + _sector + 16]
    push ecx
    push 2
    movsx eax, word ptr [esp + 0x64]
runlist_at_1e74:
    push eax
    push eax
runlist_at_1e76:
    mov eax, esi
    call FindWallSprites_
    cwde
    push eax
    push esi
runlist_at_1e80:
    movsx edx, di
    push edx
    push 0
runlist_at_1e86:
    call BuildElevC_
    add esp, 0x24
    jmp runlist_at_1edf
runlist_at_1e90:
    {noimm8s} mov ecx, 1
    movsx esi, si
    mov edx, dword ptr [ebp + _sector + 16]
    mov ebx, ecx
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, word ptr [esp + 0x54]
    imul eax, eax, 0x64
    push ebx
    mov ecx, dword ptr [ebp + _sector + 12]
runlist_at_1ec4:
    push ecx
    push 2
    push eax
    push eax
runlist_at_1ec9:
    mov eax, esi
    call FindWallSprites_
    cwde
    push eax
    push esi
    movsx edx, di
    push edx
    call BuildElevF_
    add esp, 0x20
runlist_at_1edf:
    movsx ebx, word ptr [edx*8 + _channel]
    {disp32} jmp runlist_at_1d28
runlist_at_1eec:
    movsx ecx, word ptr [esp + 0x48]
    push 1
    movsx ebx, si
    push 1
    movsx ebp, di
    call BuildLink_
    add esp, 8
    movsx edx, ax
    mov eax, ebp
    call BuildSwPressSector_
    movsx ebx, word ptr [ebp*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
runlist_at_1f1e:
    movsx eax, word ptr [esp + 0x44]
    cmp eax, 0x3f
    jne runlist_at_1f2f
    mov word ptr [_nEnergyChan], di
runlist_at_1f2f:
    mov ebp, esi
    shl ebp, 3
    add ebp, esi
    {noimm8s} mov ecx, 0xffffffff
    shl ebp, 2
    mov ebx, ecx
    add ebp, esi
    movsx esi, si
    mov edx, dword ptr [ebp + _sector + 12]
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
    imul eax, dword ptr [esp + 0x54], 0x64
    push ebx
    mov ecx, dword ptr [ebp + _sector + 16]
    push ecx
    push 2
    cwde
    {disp32} jmp runlist_at_1e74
runlist_at_1f75:
    {noimm8s} mov ecx, 1
    movsx esi, si
    mov edx, dword ptr [ebp + _sector + 16]
    mov ebx, ecx
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, word ptr [esp + 0x54]
    imul eax, eax, 0x64
    push ebx
    mov ecx, dword ptr [ebp + _sector + 16]
    push ecx
    push 2
    push eax
    push eax
    mov eax, esi
    call FindWallSprites_
    cwde
    push eax
    push esi
    movsx ebp, di
    push ebp
    call BuildElevF_
    add esp, 0x20
    movsx ebx, word ptr [ebp*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    push 1
    push 1
    mov ebx, esi
    call BuildLink_
    add esp, 8
    movsx edx, ax
    mov eax, ebp
    call BuildSwStepOn_
    movsx ebx, word ptr [ebp*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    push 1
    push 1
    {noimm8s} mov ecx, 0x3c
    mov ebx, esi
    call BuildLink_
    add esp, 8
    movsx edx, ax
    mov eax, ebp
    call BuildSwNotOnPause_
    {disp32} jmp runlist_at_1e33
runlist_at_2020:
    mov eax, dword ptr [ebp + _sector + 16]
    mov dword ptr [esp + 0x20], eax
    {noimm8s} mov eax, 1
    mov ebx, esi
    mov dword ptr [esp + 0x50], eax
runlist_at_2035:
    movsx edx, bx
    imul edx, edx, 0x25
    {noimm8s} mov ecx, 0xffffffff
    movsx eax, si
    {noimm8s} mov ebx, 1
    mov edx, dword ptr [edx + _sector + 16]
    call nextsectorneighborz_
    mov ebx, eax
    test ax, ax
    jl runlist_at_2078
    movsx edx, word ptr [esp + 0x50]
    cmp edx, 8
    jge runlist_at_2078
    cwde
    imul eax, eax, 0x25
    mov eax, dword ptr [eax + _sector + 16]
    mov dword ptr [esp + edx*4 + 0x20], eax
    inc dword ptr [esp + 0x50]
    jmp runlist_at_2035
runlist_at_2078:
    mov ecx, dword ptr [esp + 0x3c]
    push ecx
    mov ebp, dword ptr [esp + 0x3c]
    push ebp
    mov eax, dword ptr [esp + 0x3c]
    push eax
    mov edx, dword ptr [esp + 0x3c]
    push edx
    mov ebx, dword ptr [esp + 0x3c]
    push ebx
    mov ecx, dword ptr [esp + 0x3c]
    push ecx
    mov ebp, dword ptr [esp + 0x3c]
    push ebp
    mov eax, dword ptr [esp + 0x3c]
    push eax
    movsx eax, word ptr [esp + 0x70]
runlist_at_20a5:
    push eax
    movsx eax, word ptr [esp + 0x78]
    imul eax, eax, 0x64
    push eax
    movsx edx, si
    push eax
    mov eax, edx
    call FindWallSprites_
    cwde
    push eax
    push edx
    movsx edx, di
    push edx
    call BuildElevF_
    add esp, 0x38
    {disp32} jmp runlist_at_1edf
runlist_at_20ce:
    {noimm8s} mov ecx, 1
    mov eax, dword ptr [ebp + _sector + 16]
    mov ebx, esi
    mov dword ptr [esp], eax
    mov dword ptr [esp + 0x4c], ecx
runlist_at_20e2:
    movsx eax, bx
    imul eax, eax, 0x25
    {noimm8s} mov ecx, 1
    mov ebx, ecx
    mov edx, dword ptr [eax + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov ebx, eax
    test ax, ax
    jl runlist_at_2126
    movsx edx, word ptr [esp + 0x4c]
    cmp edx, 8
    jge runlist_at_2126
    cwde
    imul eax, eax, 0x25
    mov ecx, dword ptr [esp + 0x4c]
    inc ecx
    mov eax, dword ptr [eax + _sector + 16]
    mov dword ptr [esp + 0x4c], ecx
    mov dword ptr [esp + edx*4], eax
    jmp runlist_at_20e2
runlist_at_2126:
    mov eax, dword ptr [esp + 0x1c]
    push eax
    mov edx, dword ptr [esp + 0x1c]
    push edx
    mov ebx, dword ptr [esp + 0x1c]
    push ebx
    mov ecx, dword ptr [esp + 0x1c]
    push ecx
    mov ebp, dword ptr [esp + 0x1c]
    push ebp
    mov eax, dword ptr [esp + 0x1c]
    push eax
    mov edx, dword ptr [esp + 0x1c]
    push edx
    mov ebx, dword ptr [esp + 0x1c]
    push ebx
    movsx eax, word ptr [esp + 0x6c]
    {disp32} jmp runlist_at_20a5
runlist_at_2158:
    push 0
    push 0
    movsx ebx, si
    push 2
    movsx ecx, di
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    mov eax, ecx
    call BuildSwStepOn_
    movsx ebx, word ptr [ecx*8 + _channel]
    {disp32} jmp runlist_at_1d28
runlist_at_2183:
    mov eax, dword ptr [ebp + _sector + 16]
    push eax
    mov edx, dword ptr [ebp + _sector + 12]
    push edx
    push 2
    movsx eax, word ptr [esp + 0x64]
    push eax
    movsx edx, si
    push eax
    mov eax, edx
    call FindWallSprites_
    cwde
    push eax
    push edx
    {disp32} jmp runlist_at_1e80
runlist_at_21ac:
    {noimm8s} mov ecx, 1
    movsx esi, si
    mov edx, dword ptr [ebp + _sector + 16]
    mov ebx, ecx
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, word ptr [esp + 0x54]
    imul eax, eax, 0x64
    push ebx
    mov ecx, dword ptr [ebp + _sector + 16]
    {disp32} jmp runlist_at_1ec4
runlist_at_21e5:
    mov eax, esi
    {noimm8s} mov ecx, 1
    shl eax, 3
    mov edx, esi
    add eax, esi
    mov ebx, ecx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    movsx eax, si
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov eax, esi
    shl eax, 3
    mov edx, esi
    add eax, esi
    push ebp
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    push ebx
    {noimm8s} mov eax, 2
    push eax
    {noimm8s} push 0xc8
    {noimm8s} push 0x7fff
    movsx eax, si
    call FindWallSprites_
    cwde
    push eax
    movsx eax, si
    push eax
    movsx eax, di
    push eax
    call BuildElevF_
    mov edx, eax
    movsx eax, di
    add esp, 0x20
    movsx eax, word ptr [eax*8 + _channel]
    mov ecx, dword ptr [esp + 0x54]
    call AddRunRec_
    imul eax, ecx, 0x3c
    movsx ebx, ax
    xor eax, eax
    push eax
    {noimm8s} mov eax, 0xffffffff
    push eax
    {noimm8s} mov eax, 2
    push eax
    {disp32} jmp runlist_at_0b16
runlist_at_227e:
    {noimm8s} mov ecx, 1
    mov eax, dword ptr [ebp + _sector + 16]
    movsx esi, si
    push eax
    mov edx, eax
    mov ebx, ecx
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 16]
    push ebx
    push 2
    {noimm8s} push 0xc8
    {noimm8s} push 0x7fff
    {disp32} jmp runlist_at_1ec9
runlist_at_22b8:
    {noimm8s} mov ecx, 0xffffffff
    movsx esi, si
    mov edx, dword ptr [ebp + _sector + 12]
    mov ebx, ecx
    mov eax, esi
    call nextsectorneighborz_
    mov edx, eax
    shl eax, 3
    add eax, edx
    mov ebx, dword ptr [edx + eax*4 + _sector + 12]
    push ebx
    mov ecx, dword ptr [ebp + _sector + 16]
    push ecx
    push 2
    movsx eax, word ptr [esp + 0x64]
    push eax
    push eax
    mov eax, esi
    call FindWallSprites_
    cwde
    push eax
    push esi
    movsx edi, di
    push edi
    push 0
    call BuildElevC_
    add esp, 0x24
    movsx ebx, word ptr [edi*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    push 1
    push 1
    movsx ecx, word ptr [esp + 0x50]
    mov ebx, esi
    call BuildLink_
    add esp, 8
    movsx edx, ax
    mov eax, edi
    call BuildSwPressSector_
    movsx ebx, word ptr [edi*8 + _channel]
    mov edx, eax
    mov eax, ebx
    call AddRunRec_
    push 0
    push -1
    push 2
    {noimm8s} mov ebx, 0x3c
    {disp32} jmp runlist_at_1d0e
runlist_at_2355:
    or byte ptr [esi*2 + _SectFlag + 1], 0x80
runlist_at_235d:
    add esp, 0x5c
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ProcessWallTag_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x28
    mov esi, eax
    xor edi, edi
    mov di, dx
    xor edx, edx
    mov dx, bx
    {noimm8s} mov ebx, 0x3e8
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov eax, edx
    call AllocChannel_
    mov dword ptr [esp + 0x1c], eax
    test eax, eax
    jl runlist_at_239a
    {noimm8s} cmp eax, 0x1000
    jl runlist_at_23b0
runlist_at_239a:
    {noimm8s} mov ecx, 0x616
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1444
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1714
    xor eax, eax
    call __assert_
runlist_at_23b0:
    {noimm8s} mov ebx, 0x3e8
    mov edx, edi
    mov eax, edi
    sar edx, 0x1f
    idiv ebx
    mov ebx, eax
    test eax, eax
    jne runlist_at_23c9
    {noimm8s} mov ebx, 1
runlist_at_23c9:
    {noimm8s} mov ecx, 0x3e8
    mov edx, edi
    mov eax, edi
    sar edx, 0x1f
    idiv ecx
    shl ebx, 2
    mov eax, esi
    mov edi, edx
    shl eax, 5
    cmp edx, 0xe
    jb runlist_at_2437
    {disp32} jbe runlist_at_2630
    cmp edx, 0x15
    jb runlist_at_2414
    {disp32} jbe runlist_at_27a9
    cmp edx, 0x18
    {disp32} jb runlist_at_27a9
    {disp32} jbe runlist_at_278c
    cmp edx, 0x19
    {disp32} jbe runlist_at_2799
    {disp32} jmp runlist_at_27a9
runlist_at_2414:
    cmp edx, 0x10
    {disp32} jb runlist_at_27a9
    {disp32} jbe runlist_at_2683
    cmp edx, 0x13
    {disp32} jb runlist_at_27a9
    {disp32} jbe runlist_at_26ea
    {disp32} jmp runlist_at_273e
runlist_at_2437:
    mov ebp, dword ptr [esp + 0x1c]
    shl ebp, 3
    cmp edx, 8
    jb runlist_at_246c
    {disp32} jbe runlist_at_2570
    cmp edx, 0xa
    {disp32} jb runlist_at_25b0
    {disp32} jbe runlist_at_25b7
    cmp edx, 0xc
    {disp32} jb runlist_at_27a9
    {disp32} jbe runlist_at_25c0
    {disp32} jmp runlist_at_27a9
runlist_at_246c:
    cmp edx, 6
    jb runlist_at_247c
    {disp32} jbe runlist_at_2503
    {disp32} jmp runlist_at_252d
runlist_at_247c:
    cmp edx, 1
    {disp32} jne runlist_at_27a9
    mov eax, esi
    shl eax, 5
    movsx eax, word ptr [eax + _wall + 14]
    add eax, edx
    push eax
    mov eax, esi
    shl eax, 5
    movsx eax, word ptr [eax + _wall + 14]
    push eax
    {noimm8s} mov eax, 2
    push eax
    movsx eax, si
    push eax
    movsx eax, word ptr [esp + 0x2c]
    push eax
    call BuildWallFace_
    add esp, 0x14
    mov edx, eax
    mov eax, dword ptr [esp + 0x1c]
    movsx eax, word ptr [eax*8 + _channel]
    call AddRunRec_
    xor eax, eax
    push eax
    mov eax, edi
    push eax
    {noimm8s} mov eax, 2
    push eax
    movsx ebx, si
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    movsx eax, word ptr [esp + 0x1c]
    call BuildSwPressWall_
    mov edx, eax
    mov eax, dword ptr [esp + 0x1c]
    movsx eax, word ptr [eax*8 + _channel]
    {disp32} jmp runlist_at_2626
runlist_at_2503:
    push 0
runlist_at_2505:
    push 1
runlist_at_2507:
    push 2
    movsx ebx, si
    call BuildLink_
    add esp, 0xc
    movsx edx, ax
    movsx eax, word ptr [esp + 0x1c]
runlist_at_251c:
    call BuildSwPressWall_
    movsx ebx, word ptr [ebp + _channel]
    {disp32} jmp runlist_at_2622
runlist_at_252d:
    movsx eax, word ptr [eax + _wall + 14]
    lea edx, [eax + 1]
    push edx
    push eax
    push 2
    movsx ebx, si
    push ebx
    movsx esi, word ptr [esp + 0x2c]
    push esi
    call BuildWallFace_
    add esp, 0x14
    movsx edi, word ptr [ebp + _channel]
    mov edx, eax
    mov eax, edi
    call AddRunRec_
    push 1
    push 1
    call BuildLink_
    add esp, 8
runlist_at_2569:
    movsx edx, ax
    mov eax, esi
    jmp runlist_at_251c
runlist_at_2570:
    movsx eax, word ptr [eax + _wall + 14]
    lea edx, [eax + 1]
    push edx
    push eax
    push 2
    movsx ebx, si
    push ebx
    movsx esi, word ptr [esp + 0x2c]
    push esi
    call BuildWallFace_
    add esp, 0x14
    movsx edi, word ptr [ebp + _channel]
    mov edx, eax
    mov eax, edi
    call AddRunRec_
    push 0
    push -1
    push 2
    call BuildLink_
    add esp, 0xc
    jmp runlist_at_2569
runlist_at_25b0:
    push 1
    {disp32} jmp runlist_at_2505
runlist_at_25b7:
    push 0
    push -1
    {disp32} jmp runlist_at_2507
runlist_at_25c0:
    mov edx, esi
runlist_at_25c2:
    movsx eax, word ptr [eax + _wall + 8]
    cmp eax, esi
    je runlist_at_25de
    mov ebx, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x20], eax
    shl eax, 5
    mov dword ptr [esp + 0x10], ebx
    jmp runlist_at_25c2
runlist_at_25de:
    mov eax, edx
    shl eax, 5
    movsx ebx, word ptr [eax + _wall + 8]
    mov eax, ebx
    shl eax, 5
    movsx eax, word ptr [eax + _wall + 8]
    mov esi, eax
    shl esi, 5
    movsx esi, word ptr [esi + _wall + 8]
    push esi
    push eax
    mov ecx, dword ptr [esp + 0x18]
    push ebx
    mov eax, dword ptr [esp + 0x28]
    mov ebx, dword ptr [esp + 0x2c]
runlist_at_2611:
    call BuildSlide_
    mov ebx, dword ptr [esp + 0x1c]
    movsx ebx, word ptr [ebx*8 + _channel]
runlist_at_2622:
    mov edx, eax
    mov eax, ebx
runlist_at_2626:
    call AddRunRec_
    {disp32} jmp runlist_at_27a9
runlist_at_2630:
    mov edx, esi
runlist_at_2632:
    movsx eax, word ptr [eax + _wall + 8]
    cmp eax, esi
    je runlist_at_264e
    mov ebx, dword ptr [esp + 0x18]
    mov dword ptr [esp + 0x18], eax
    shl eax, 5
    mov dword ptr [esp + 4], ebx
    jmp runlist_at_2632
runlist_at_264e:
    mov ebx, edx
    shl ebx, 5
    movsx ebx, word ptr [ebx + _wall + 8]
    mov eax, ebx
    shl eax, 5
    movsx eax, word ptr [eax + _wall + 8]
    mov esi, eax
    shl esi, 5
    movsx esi, word ptr [esi + _wall + 8]
    push esi
    push eax
    mov ecx, dword ptr [esp + 0xc]
    push ebx
    mov eax, dword ptr [esp + 0x28]
    mov ebx, dword ptr [esp + 0x24]
    jmp runlist_at_2611
runlist_at_2683:
    mov edx, esi
runlist_at_2685:
    movsx eax, word ptr [eax + _wall + 8]
    cmp eax, esi
    je runlist_at_26a1
    mov ebx, dword ptr [esp + 0x24]
    mov dword ptr [esp + 0x24], eax
    shl eax, 5
    mov dword ptr [esp + 0x14], ebx
    jmp runlist_at_2685
runlist_at_26a1:
    mov eax, edx
    shl eax, 5
    movsx ebx, word ptr [eax + _wall + 8]
    mov eax, ebx
    shl eax, 5
    movsx eax, word ptr [eax + _wall + 8]
    mov esi, eax
    shl esi, 5
    movsx esi, word ptr [esi + _wall + 8]
    push esi
    push eax
    mov ecx, dword ptr [esp + 0x1c]
    push ebx
    mov eax, dword ptr [esp + 0x28]
    mov ebx, dword ptr [esp + 0x30]
    call BuildSlide_
    mov edx, dword ptr [esp + 0x1c]
    movsx ebx, word ptr [edx*8 + _channel]
    {disp32} jmp runlist_at_2622
runlist_at_26ea:
    mov edx, esi
runlist_at_26ec:
    movsx eax, word ptr [eax + _wall + 8]
    cmp eax, esi
    je runlist_at_2706
    mov ebx, dword ptr [esp]
    mov dword ptr [esp], eax
    shl eax, 5
    mov dword ptr [esp + 0xc], ebx
    jmp runlist_at_26ec
runlist_at_2706:
    mov ebx, edx
    shl ebx, 5
    movsx ebx, word ptr [ebx + _wall + 8]
    mov eax, ebx
    shl eax, 5
    movsx esi, word ptr [eax + _wall + 8]
    mov eax, esi
    shl eax, 5
    movsx eax, word ptr [eax + _wall + 8]
    push eax
    push esi
    mov ecx, dword ptr [esp + 0x14]
    push ebx
    mov eax, dword ptr [esp + 0x28]
    mov ebx, dword ptr [esp + 0xc]
    {disp32} jmp runlist_at_2611
runlist_at_273e:
    mov edx, esi
runlist_at_2740:
    movsx eax, word ptr [eax + _wall + 8]
    cmp eax, esi
    je runlist_at_2756
    mov dword ptr [esp + 8], ebp
    mov ebp, eax
    shl eax, 5
    jmp runlist_at_2740
runlist_at_2756:
    mov ebx, edx
    shl ebx, 5
    movsx ebx, word ptr [ebx + _wall + 8]
    mov eax, ebx
    shl eax, 5
    movsx esi, word ptr [eax + _wall + 8]
    mov eax, esi
    shl eax, 5
    movsx eax, word ptr [eax + _wall + 8]
    push eax
    push esi
    mov ecx, dword ptr [esp + 0x10]
    push ebx
    mov eax, dword ptr [esp + 0x28]
    mov ebx, ebp
    {disp32} jmp runlist_at_2611
runlist_at_278c:
    movsx edx, bx
    movsx eax, si
    {noimm8s} mov ebx, 3
    jmp runlist_at_27a4
runlist_at_2799:
    movsx edx, bx
    movsx eax, si
    {noimm8s} mov ebx, 2
runlist_at_27a4:
    call AddFlow_
runlist_at_27a9:
    add esp, 0x28
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
CheckRadialDamage_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    mov dx, word ptr [_nRadialSpr]
    cmp ax, dx
    jne runlist_at_27cd
runlist_at_27c6:
    xor edi, edi
    {disp32} jmp runlist_at_29c5
runlist_at_27cd:
    movsx ebx, ax
    imul esi, ebx, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_sprite
    mov ax, word ptr [esi + 0xc]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    je runlist_at_27c6
    movsx edx, dx
    imul edx, edx, 0x2b
    movsx eax, word ptr [esi + 0x23]
    {noimm8s} add edx, OFFSET FLAT:_sprite
    {noimm8s} cmp eax, 0x400
    jge runlist_at_27c6
    movsx edi, word ptr [edx + 0x23]
    {noimm8s} cmp edi, 0x400
    jge runlist_at_27c6
    cmp eax, 0x64
    je runlist_at_2817
    cmp ebx, dword ptr [_nRadialOwner]
    je runlist_at_27c6
runlist_at_2817:
    mov edi, dword ptr [esi]
    sub edi, dword ptr [edx]
    mov eax, dword ptr [edx + 4]
    mov ebp, edi
    mov edi, dword ptr [esi + 4]
    sub edi, eax
    mov ebx, dword ptr [edx + 8]
    sar edi, 8
    sar ebp, 8
    mov dword ptr [esp + 4], edi
    mov edi, dword ptr [esi + 8]
    mov eax, ebp
    sub edi, ebx
    test eax, eax
    jns runlist_at_283f
    neg eax
runlist_at_283f:
    mov ebx, edi
    mov ecx, dword ptr [_nDamageRadius]
    sar ebx, 0xc
    cmp eax, ecx
    {disp32} jg runlist_at_27c6
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jns runlist_at_285c
    neg eax
runlist_at_285c:
    cmp eax, dword ptr [_nDamageRadius]
    {disp32} jg runlist_at_27c6
    mov eax, ebx
    test eax, eax
    jns runlist_at_2870
    neg eax
runlist_at_2870:
    cmp eax, dword ptr [_nDamageRadius]
    {disp32} jg runlist_at_27c6
    mov ebx, ebp
    imul ebx, ebp
    mov eax, dword ptr [esp + 4]
    imul eax, eax
    add eax, ebx
    xor edi, edi
    call ksqrt_
    mov ebx, dword ptr [_nDamageRadius]
    mov dword ptr [esp + 8], eax
    cmp eax, ebx
    {disp32} jge runlist_at_29b8
    mov ax, word ptr [esi + 0xc]
    {noimm8s} mov ebx, 0x98
    mov dword ptr [esp + 0xc], eax
    movsx eax, word ptr [esi + 0x23]
    sub ebx, eax
    {noimm8s} mov word ptr [esi + 0xc], 0x101
    cmp ebx, 1
    jle runlist_at_2908
    movsx eax, word ptr [esi + 0x21]
    push eax
    mov eax, dword ptr [esi + 8]
    {noimm8s} sub eax, 0x2000
    push eax
    mov ecx, dword ptr [esi + 4]
    push ecx
    mov eax, dword ptr [esi]
    mov ebx, dword ptr [edx + 8]
    push eax
    movsx eax, word ptr [edx + 0x21]
    {noimm8s} sub ebx, 0x200
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [edx + 4]
    mov edx, dword ptr [edx]
    mov ecx, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x10], edx
    mov edx, eax
    mov eax, dword ptr [esp + 0x10]
    call cansee_
    test ax, ax
    {disp32} je runlist_at_29b0
runlist_at_2908:
    mov ebx, dword ptr [esp + 8]
    mov edx, dword ptr [_nDamageRadius]
    mov ecx, dword ptr [_nRadialDamage]
    sub edx, ebx
    imul edx, ecx
    mov edi, dword ptr [_nDamageRadius]
    mov eax, edx
    sar edx, 0x1f
    idiv edi
    mov edi, eax
    test eax, eax
    jge runlist_at_2937
    xor edi, eax
    {disp32} jmp runlist_at_29b0
runlist_at_2937:
    cmp eax, 0x14
    jle runlist_at_29b0
    mov edx, dword ptr [esp + 4]
    mov eax, ebp
    call GetMyAngle_
    movsx ebx, ax
    {noimm8s} add ebx, 0x200
    {noimm8s} and ebx, 0x7ff
    movsx ebx, word ptr [ebx*2 + _sintable]
    imul ebx, edi
    movsx edx, word ptr [esi + 0x19]
    sar ebx, 3
    and ah, 7
    add edx, ebx
    cwde
    mov word ptr [esi + 0x19], dx
    movsx edx, word ptr [eax*2 + _sintable]
    imul edx, edi
    movsx eax, word ptr [esi + 0x1b]
    sar edx, 3
    add eax, edx
    mov edx, edi
    mov word ptr [esi + 0x1b], ax
    mov eax, edi
    shl edx, 5
    shl eax, 3
    mov bx, word ptr [esi + 0x1d]
    sub edx, eax
    sub ebx, edx
    movsx eax, bx
    mov word ptr [esi + 0x1d], bx
    {noimm8s} cmp eax, 0xfffff200
    jge runlist_at_29b0
    {noimm8s} mov word ptr [esi + 0x1d], 0xf200
runlist_at_29b0:
    mov eax, dword ptr [esp + 0xc]
    mov word ptr [esi + 0xc], ax
runlist_at_29b8:
    {noimm8s} cmp edi, 0x7fff
    jle runlist_at_29c5
    {noimm8s} mov edi, 0x7fff
runlist_at_29c5:
    mov eax, edi
    add esp, 0x10
    {disp32} jmp runlist_at_07bc
RadialDamageEnemy_:
    push ecx
    push esi
    push edi
    mov ecx, eax
    test bx, bx
    je runlist_at_2a3e
    mov si, word ptr [_funclist + 156]
    inc esi
    movsx eax, word ptr [_nRadialSpr]
    mov word ptr [_funclist + 156], si
    cmp eax, -1
    jne runlist_at_2a3e
    movsx eax, dx
    shl eax, 2
    mov dword ptr [_nRadialDamage], eax
    movsx eax, bx
    mov dword ptr [_nDamageRadius], eax
    movsx eax, cx
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 31]
    mov word ptr [_nRadialSpr], cx
    mov dword ptr [_nRadialOwner], eax
    call ExplodeSignalRun_
    mov ax, word ptr [_funclist + 156]
    {noimm8s} mov edi, 0xffffffff
    dec eax
    mov word ptr [_nRadialSpr], di
    mov word ptr [_funclist + 156], ax
runlist_at_2a3e:
    pop edi
    pop esi
    pop ecx
    ret
DamageEnemy_:
    push ecx
    push esi
    push edi
    cwde
    imul eax, eax, 0x2b
    movsx ecx, word ptr [eax + _sprite + 35]
    mov si, word ptr [_nCreaturesLeft]
    {noimm8s} cmp ecx, 0x400
    {disp32} jge runlist_at_2b65
    mov ax, word ptr [eax + _sprite + 31]
    cwde
    cmp eax, -1
    {disp32} jle runlist_at_2b65
    movsx ecx, dx
    mov edx, ecx
    movsx ebx, bx
    {noimm8s} and edx, 0xffff
    shl ebx, 2
    {noimm8s} or edx, 0x80000
    call SendMessageToRunRec_
    cmp si, word ptr [_nCreaturesLeft]
    {disp32} jle runlist_at_2b65
    imul eax, ecx, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    cmp eax, 0x64
    {disp32} jne runlist_at_2b65
    mov eax, ecx
    call GetPlayerFromSprite_
    movsx edx, ax
    mov bx, word ptr [edx*2 + _nTauntTimer]
    dec ebx
    mov ecx, eax
    mov word ptr [edx*2 + _nTauntTimer], bx
    test bx, bx
    {disp32} jg runlist_at_2b65
    mov eax, edx
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 6]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    jne runlist_at_2b4b
    mov esi, dword ptr [_nLocalPlayer]
    {noimm8s} mov ebx, 0x4000
    cmp edx, esi
    jne runlist_at_2b14
    {noimm8s} mov ebx, 0x6000
runlist_at_2b14:
    movsx eax, cx
    {noimm8s} mov esi, 5
    mov di, word ptr [eax*2 + _nDoppleSprite]
    {noimm8s} mov eax, 3
    xor edx, edx
    call RandomSize_
    div esi
    or ebx, edi
    movsx ebx, bx
    mov ax, word ptr [edx*2 + _StaticSound + 106]
    {noimm8s} and eax, 0xffff
    mov edx, ebx
    call D3PlayFX_
runlist_at_2b4b:
    {noimm8s} mov eax, 3
    call RandomSize_
    mov edx, eax
    movsx eax, cx
    add edx, 3
    mov word ptr [eax*2 + _nTauntTimer], dx
runlist_at_2b65:
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
