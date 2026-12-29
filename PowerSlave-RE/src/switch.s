# Reconstructed switch.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitLink_:
    {noimm8s} mov word ptr [_LinkCount], 0x400
    ret
BuildLink_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 4
    mov dx, word ptr [_LinkCount]
    {noimm8s} mov esi, 0xffffffff
    test dx, dx
    jle switch_at_006a
    mov ebx, edx
    xor eax, eax
    dec ebx
    lea edx, [esp + 0x1c]
    mov word ptr [_LinkCount], bx
    mov esi, ebx
    jmp switch_at_0062
switch_at_0036:
    cmp ax, word ptr [esp + 0x18]
    jge switch_at_0045
    movsx ebx, byte ptr [edx]
    add edx, 4
    jmp switch_at_004a
switch_at_0045:
    {noimm8s} mov ebx, 0xffffffff
switch_at_004a:
    mov byte ptr [esp], bl
    movsx ebx, si
    movsx ecx, ax
    shl ebx, 3
    add ebx, ecx
    mov cl, byte ptr [esp]
    inc eax
    mov byte ptr [ebx + _LinkMap], cl
switch_at_0062:
    movsx ebx, ax
    cmp ebx, 8
    jl switch_at_0036
switch_at_006a:
    movsx eax, si
    add esp, 4
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
InitSwitch_:
    push ebx
    push edx
    {noimm8s} mov edx, 0x400
    {noimm8s} mov ebx, 0x8000
    {noimm8s} mov eax, OFFSET FLAT:_SwitchData
    mov word ptr [_SwitchCount], dx
    xor edx, edx
    call memset_
    pop edx
    pop ebx
    ret
BuildSwReady_:
    push ebx
    push ecx
    push esi
    mov ecx, eax
    mov bx, word ptr [_SwitchCount]
    test bx, bx
    jle switch_at_00d8
    test dx, dx
    jl switch_at_00d8
    mov esi, ebx
    dec esi
    movsx ebx, si
    mov eax, ebx
    shl eax, 5
    mov word ptr [eax + _SwitchData + 4], cx
    mov word ptr [eax + _SwitchData + 6], dx
    mov eax, ebx
    mov word ptr [_SwitchCount], si
    {noimm8s} or eax, 0x10000
    pop esi
    pop ecx
    pop ebx
    ret
switch_at_00d8:
    {noimm8s} push OFFSET FLAT:__nullarea + 1752
    call bail2dos_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
    pop esi
    pop ecx
    pop ebx
    ret
FuncSwReady_:
    push ecx
    push esi
    push edi
    mov edi, eax
    movsx esi, bx
    mov si, word ptr [esi*8 + _RunData]
    test si, si
    jl switch_at_010d
    movsx eax, si
    {noimm8s} cmp eax, 0x400
    jl switch_at_0123
switch_at_010d:
    {noimm8s} mov ecx, 0x6c
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1777
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1786
    xor eax, eax
    call __assert_
switch_at_0123:
    movsx eax, si
    shl eax, 5
    mov bx, word ptr [eax + _SwitchData + 4]
    mov dx, word ptr [eax + _SwitchData + 6]
    mov eax, edi
    {noimm8s} and eax, 0x7f0000
    {noimm8s} cmp eax, 0x10000
    jb switch_at_0175
    jbe switch_at_0175
    {noimm8s} cmp eax, 0x30000
    jne switch_at_0175
    movsx edx, dx
    movsx ebx, bx
    shl edx, 3
    movsx eax, word ptr [ebx*8 + _channel + 4]
    add eax, edx
    mov dl, byte ptr [eax + _LinkMap]
    test dl, dl
    jl switch_at_0175
    movsx edx, dl
    mov eax, ebx
    call ChangeChannel_
switch_at_0175:
    pop edi
    pop esi
    pop ecx
    ret
BuildSwPause_:
    push ecx
    push esi
    sub esp, 4
    mov ecx, eax
    mov esi, edx
    mov dword ptr [esp], ebx
    {noimm8s} mov edx, 0x3ff
    jmp switch_at_01b1
switch_at_018c:
    movsx ebx, dx
    mov eax, ebx
    shl eax, 5
    cmp cx, word ptr [eax + _SwitchData + 4]
    jne switch_at_01b0
    cmp word ptr [eax + _SwitchData + 2], 0
    je switch_at_01b0
switch_at_01a7:
    mov eax, ebx
    {noimm8s} or eax, 0x20000
    jmp switch_at_020d
switch_at_01b0:
    dec edx
switch_at_01b1:
    mov bx, word ptr [_SwitchCount]
    cmp dx, bx
    jge switch_at_018c
    test bx, bx
    jle switch_at_01fb
    test si, si
    jl switch_at_01fb
    mov eax, ebx
    dec eax
    movsx ebx, ax
    mov word ptr [_SwitchCount], ax
    mov eax, ebx
    shl eax, 5
    mov word ptr [eax + _SwitchData + 4], cx
    mov edx, dword ptr [esp]
    mov word ptr [eax + _SwitchData + 6], si
    mov word ptr [eax + _SwitchData + 2], dx
    {noimm8s} mov word ptr [eax + _SwitchData + 8], 0xffff
    jmp switch_at_01a7
switch_at_01fb:
    {noimm8s} push OFFSET FLAT:__nullarea + 1808
    call bail2dos_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
switch_at_020d:
    add esp, 4
    pop esi
    pop ecx
    ret
FuncSwPause_:
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, eax
    mov edi, ebx
    movsx esi, bx
    mov si, word ptr [esi*8 + _RunData]
    test si, si
    jl switch_at_0235
    movsx eax, si
    {noimm8s} cmp eax, 0x400
    jl switch_at_024b
switch_at_0235:
    {noimm8s} mov ecx, 0xac
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1777
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1786
    xor eax, eax
    call __assert_
switch_at_024b:
    movsx ebx, si
    mov eax, ebp
    shl ebx, 5
    {noimm8s} and eax, 0x7f0000
    mov dx, word ptr [ebx + _SwitchData + 4]
    mov cx, word ptr [ebx + _SwitchData + 6]
    {noimm8s} cmp eax, 0x20000
    jb switch_at_027f
    {disp32} jbe switch_at_0324
    {noimm8s} cmp eax, 0x30000
    je switch_at_02b3
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
switch_at_027f:
    {noimm8s} cmp eax, 0x10000
    {disp32} jne switch_at_0368
    mov dx, word ptr [ebx + _SwitchData + 8]
    test dx, dx
    {disp32} jl switch_at_0368
    movsx eax, dx
    {noimm8s} mov ecx, 0xffffffff
    call SubRunRec_
    mov word ptr [ebx + _SwitchData + 8], cx
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
switch_at_02b3:
    movsx eax, dx
    movsx edx, cx
    movsx eax, word ptr [eax*8 + _channel + 4]
    cmp byte ptr [eax + edx*8 + _LinkMap], 0
    {disp32} jl switch_at_0368
    cmp word ptr [ebx + _SwitchData + 8], 0
    {disp32} jge switch_at_0368
    movsx eax, di
    mov edx, dword ptr [eax*8 + _RunData]
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov cx, word ptr [ebx + _SwitchData + 2]
    mov word ptr [ebx + _SwitchData + 8], ax
    test cx, cx
    jle switch_at_030b
    movsx eax, cx
    jmp switch_at_0310
switch_at_030b:
    {noimm8s} mov eax, 0x64
switch_at_0310:
    mov edx, eax
    movsx eax, si
    shl eax, 5
    mov word ptr [eax + _SwitchData], dx
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
switch_at_0324:
    mov si, word ptr [ebx + _SwitchData]
    dec esi
    mov word ptr [ebx + _SwitchData], si
    test si, si
    jg switch_at_0368
    movsx eax, word ptr [ebx + _SwitchData + 8]
    call SubRunRec_
    {noimm8s} mov word ptr [ebx + _SwitchData + 8], 0xffff
    movsx eax, dx
    movsx edx, cx
    movsx ebx, word ptr [eax*8 + _channel + 4]
    movsx edx, byte ptr [ebx + edx*8 + _LinkMap]
    call ChangeChannel_
switch_at_0368:
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildSwStepOn_:
    push ecx
    push esi
    push edi
    mov ecx, eax
    mov si, word ptr [_SwitchCount]
    test si, si
    jle switch_at_03c3
    test dx, dx
    jl switch_at_03c3
    test bx, bx
    jl switch_at_03c3
    mov edi, esi
    dec edi
    movsx esi, di
    mov eax, esi
    shl eax, 5
    mov word ptr [eax + _SwitchData + 4], cx
    mov word ptr [eax + _SwitchData + 6], dx
    mov word ptr [eax + _SwitchData + 10], bx
    {noimm8s} mov word ptr [eax + _SwitchData + 12], 0xffff
    mov eax, esi
    mov word ptr [_SwitchCount], di
    {noimm8s} or eax, 0x30000
    pop edi
    pop esi
    pop ecx
    ret
switch_at_03c3:
    {noimm8s} push OFFSET FLAT:__nullarea + 1808
    call bail2dos_
    {noimm8s} mov eax, 0xffffffff
switch_at_03d2:
    add esp, 4
    pop edi
    pop esi
    pop ecx
    ret
FuncSwStepOn_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    push eax
    push ebx
    movsx edi, bx
    mov di, word ptr [edi*8 + _RunData]
    test di, di
    jl switch_at_03fc
    movsx eax, di
    {noimm8s} cmp eax, 0x400
    jl switch_at_0412
switch_at_03fc:
    {noimm8s} mov ecx, 0xfe
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1777
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1786
    xor eax, eax
    call __assert_
switch_at_0412:
    movsx edx, di
    shl edx, 5
    mov cx, word ptr [edx + _SwitchData + 4]
    movsx ebp, cx
    mov ax, word ptr [edx + _SwitchData + 6]
    mov esi, ebp
    cwde
    shl esi, 3
    shl eax, 3
    movsx ecx, word ptr [esi + _channel + 4]
    mov dword ptr [esp + 8], eax
    add eax, ecx
    movsx ax, byte ptr [eax + _LinkMap]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 4]
    mov bx, word ptr [edx + _SwitchData + 10]
    {noimm8s} and eax, 0x7f0000
    {noimm8s} cmp eax, 0x10000
    {disp32} jb switch_at_0545
    jbe switch_at_0474
    {noimm8s} cmp eax, 0x50000
    je switch_at_04d7
    {disp32} jmp switch_at_0545
switch_at_0474:
    mov cx, word ptr [edx + _SwitchData + 12]
    test cx, cx
    jl switch_at_0494
    movsx eax, cx
    {noimm8s} mov esi, 0xffffffff
    call SubRunRec_
    mov word ptr [edx + _SwitchData + 12], si
switch_at_0494:
    cmp word ptr [esp + 0xc], 0
    {disp32} jl switch_at_0545
    movsx eax, bx
    mov edx, eax
    shl edx, 3
    add edx, eax
    movsx esi, word ptr [esp]
    mov ax, word ptr [eax + edx*4 + _sector + 31]
    mov esi, dword ptr [esi*8 + _RunData]
    dec eax
    mov edx, esi
    cwde
    call AddRunRec_
    mov edx, eax
    movsx eax, di
    shl eax, 5
    mov word ptr [eax + _SwitchData + 12], dx
    jmp switch_at_0545
switch_at_04d7:
    mov edx, dword ptr [esp + 0xc]
    cmp dx, word ptr [esi + _channel + 4]
    je switch_at_0545
    movsx ebx, bx
    mov edx, ebx
    shl edx, 3
    add edx, ebx
    shl edx, 2
    add edx, ebx
    mov ax, word ptr [edx + _sector]
    mov ecx, dword ptr [edx + _sector + 16]
    movsx edx, ax
    push ebx
    shl edx, 5
    movsx eax, word ptr [_nSwitchSound]
    mov ebx, dword ptr [edx + _wall + 4]
    mov ax, word ptr [eax*2 + _StaticSound]
    mov edx, dword ptr [edx + _wall]
    {noimm8s} and eax, 0xffff
    call PlayFXAtXYZ_
    movsx edx, word ptr [esi + _channel + 4]
    add edx, dword ptr [esp + 8]
    mov eax, ebp
    movsx edx, byte ptr [edx + _LinkMap]
    call ChangeChannel_
switch_at_0545:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildSwNotOnPause_:
    push esi
    push edi
    mov esi, eax
    mov di, word ptr [_SwitchCount]
    test di, di
    jle switch_at_05b1
    test dx, dx
    jl switch_at_05b1
    test bx, bx
    jl switch_at_05b1
    mov eax, edi
    dec eax
    movsx edi, ax
    mov word ptr [_SwitchCount], ax
    mov eax, edi
    shl eax, 5
    mov word ptr [eax + _SwitchData + 4], si
    mov word ptr [eax + _SwitchData + 6], dx
    mov word ptr [eax + _SwitchData + 2], cx
    mov word ptr [eax + _SwitchData + 10], bx
    {noimm8s} mov edx, 0xffffffff
    mov word ptr [eax + _SwitchData + 8], dx
    mov word ptr [eax + _SwitchData + 12], dx
    mov eax, edi
    {noimm8s} or eax, 0x40000
    pop edi
    pop esi
    ret
switch_at_05b1:
    {noimm8s} push OFFSET FLAT:__nullarea + 1808
    call bail2dos_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
    pop edi
    pop esi
    ret
FuncSwNotOnPause_:
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, eax
    mov edi, ebx
    movsx esi, bx
    mov si, word ptr [esi*8 + _RunData]
    test si, si
    jl switch_at_05e8
    movsx eax, si
    {noimm8s} cmp eax, 0x400
    jl switch_at_05fe
switch_at_05e8:
    {noimm8s} mov ecx, 0x147
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1777
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1786
    xor eax, eax
    call __assert_
switch_at_05fe:
    movsx ebx, si
    mov eax, ebp
    shl ebx, 5
    {noimm8s} and eax, 0x7f0000
    mov dx, word ptr [ebx + _SwitchData + 4]
    mov cx, word ptr [ebx + _SwitchData + 6]
    {noimm8s} cmp eax, 0x20000
    jb switch_at_0643
    {disp32} jbe switch_at_0720
    {noimm8s} cmp eax, 0x30000
    {disp32} jb switch_at_0764
    jbe switch_at_069b
    {noimm8s} cmp eax, 0x50000
    {disp32} je switch_at_0756
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
switch_at_0643:
    {noimm8s} cmp eax, 0x10000
    {disp32} jne switch_at_0764
    mov ax, word ptr [ebx + _SwitchData + 12]
    test ax, ax
    jl switch_at_066c
    cwde
    {noimm8s} mov edx, 0xffffffff
    call SubRunRec_
    mov word ptr [ebx + _SwitchData + 12], dx
switch_at_066c:
    movsx ebx, si
    shl ebx, 5
    mov cx, word ptr [ebx + _SwitchData + 8]
    test cx, cx
    {disp32} jl switch_at_0764
    movsx eax, cx
    {noimm8s} mov esi, 0xffffffff
    call SubRunRec_
    mov word ptr [ebx + _SwitchData + 8], si
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
switch_at_069b:
    movsx eax, dx
    movsx edx, word ptr [eax*8 + _channel + 4]
    movsx eax, cx
    cmp byte ptr [edx + eax*8 + _LinkMap], 0
    {disp32} jl switch_at_0764
    cmp word ptr [ebx + _SwitchData + 8], 0
    {disp32} jge switch_at_0764
    movsx ecx, di
    movsx eax, word ptr [_NewRun]
    mov edx, dword ptr [ecx*8 + _RunData]
    call AddRunRec_
    mov word ptr [ebx + _SwitchData + 8], ax
    mov edx, dword ptr [ecx*8 + _RunData]
    mov ax, word ptr [ebx + _SwitchData + 2]
    movsx ecx, word ptr [ebx + _SwitchData + 10]
    mov word ptr [ebx + _SwitchData], ax
    mov eax, ecx
    shl eax, 3
    add eax, ecx
    mov ax, word ptr [ecx + eax*4 + _sector + 31]
    dec eax
    cwde
    call AddRunRec_
    mov word ptr [ebx + _SwitchData + 12], ax
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
switch_at_0720:
    mov si, word ptr [ebx + _SwitchData]
    sub esi, 4
    mov word ptr [ebx + _SwitchData], si
    test si, si
    jg switch_at_0764
    movsx eax, dx
    movsx edx, cx
    movsx ebx, word ptr [eax*8 + _channel + 4]
    movsx edx, byte ptr [ebx + edx*8 + _LinkMap]
    call ChangeChannel_
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
switch_at_0756:
    mov ax, word ptr [ebx + _SwitchData + 2]
    mov word ptr [ebx + _SwitchData], ax
switch_at_0764:
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildSwPressSector_:
    push esi
    push edi
    mov esi, eax
    mov di, word ptr [_SwitchCount]
    test di, di
    jle switch_at_07c3
    test dx, dx
    jl switch_at_07c3
    test bx, bx
    jl switch_at_07c3
    mov eax, edi
    dec eax
    movsx edi, ax
    mov word ptr [_SwitchCount], ax
    mov eax, edi
    shl eax, 5
    mov word ptr [eax + _SwitchData + 4], si
    mov word ptr [eax + _SwitchData + 6], dx
    mov word ptr [eax + _SwitchData + 10], bx
    mov word ptr [eax + _SwitchData + 18], cx
    {noimm8s} mov word ptr [eax + _SwitchData + 12], 0xffff
    mov eax, edi
    {noimm8s} or eax, 0x50000
    pop edi
    pop esi
    ret
switch_at_07c3:
    {noimm8s} push OFFSET FLAT:__nullarea + 1808
    call bail2dos_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
    pop edi
    pop esi
    ret
FuncSwPressSector_:
    push ecx
    push esi
    push edi
    push eax
    mov edi, ebx
    movsx esi, bx
    mov si, word ptr [esi*8 + _RunData]
    test si, si
    jl switch_at_07f8
    movsx eax, si
    {noimm8s} cmp eax, 0x400
    jl switch_at_080e
switch_at_07f8:
    {noimm8s} mov ecx, 0x1aa
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1777
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1786
    xor eax, eax
    call __assert_
switch_at_080e:
    movsx edx, si
    mov eax, dword ptr [esp]
    shl edx, 5
    {noimm8s} and eax, 0x7f0000
    mov cx, word ptr [edx + _SwitchData + 4]
    mov bx, word ptr [edx + _SwitchData + 6]
    {noimm8s} cmp eax, 0x10000
    {disp32} jb switch_at_03d2
    jbe switch_at_0843
    {noimm8s} cmp eax, 0x40000
    je switch_at_08b5
    {disp32} jmp switch_at_03d2
switch_at_0843:
    mov ax, word ptr [edx + _SwitchData + 12]
    test ax, ax
    jl switch_at_085e
    cwde
    call SubRunRec_
    {noimm8s} mov word ptr [edx + _SwitchData + 12], 0xffff
switch_at_085e:
    movsx eax, cx
    movsx edx, bx
    movsx eax, word ptr [eax*8 + _channel + 4]
    cmp byte ptr [eax + edx*8 + _LinkMap], 0
    {disp32} jl switch_at_03d2
    movsx ebx, si
    movsx eax, di
    shl ebx, 5
    mov ecx, dword ptr [eax*8 + _RunData]
    movsx eax, word ptr [ebx + _SwitchData + 10]
    mov edx, eax
    shl edx, 3
    add edx, eax
    mov ax, word ptr [eax + edx*4 + _sector + 31]
    dec eax
    mov edx, ecx
    cwde
    call AddRunRec_
    mov word ptr [ebx + _SwitchData + 12], ax
    {disp32} jmp switch_at_03d2
switch_at_08b5:
    mov esi, dword ptr [esp]
    mov ax, word ptr [edx + _SwitchData + 18]
    movsx edx, si
    shl edx, 6
    mov si, word ptr [edx + _PlayerList + 20]
    and esi, eax
    cmp si, ax
    jne switch_at_08f3
    movsx eax, cx
    movsx edx, bx
    movsx ecx, word ptr [eax*8 + _channel + 4]
    movsx edx, byte ptr [ecx + edx*8 + _LinkMap]
    call ChangeChannel_
    {disp32} jmp switch_at_03d2
switch_at_08f3:
    test ax, ax
    {disp32} je switch_at_03d2
    mov ax, word ptr [edx + _PlayerList + 6]
    movsx edx, ax
    imul edx, edx, 0x2b
    movsx eax, word ptr [edx + _sprite + 33]
    mov ebx, dword ptr [edx + _sprite + 4]
    push eax
    movsx eax, word ptr [_nSwitchSound]
    mov edx, dword ptr [edx + _sprite]
    mov ax, word ptr [eax*2 + _StaticSound]
    {noimm8s} and eax, 0xffff
    xor ecx, ecx
    call PlayFXAtXYZ_
    {noimm8s} push OFFSET FLAT:__nullarea + 1828
    {noimm8s} push 0x12c
    call StatusMessage_
    add esp, 8
    {disp32} jmp switch_at_03d2
BuildSwPressWall_:
    push ecx
    push esi
    push edi
    mov ecx, eax
    mov si, word ptr [_SwitchCount]
    test si, si
    jle switch_at_09b1
    test dx, dx
    jl switch_at_09b1
    test bx, bx
    jl switch_at_09b1
    mov edi, esi
    dec edi
    movsx esi, di
    mov eax, esi
    shl eax, 5
    mov word ptr [eax + _SwitchData + 4], cx
    mov word ptr [eax + _SwitchData + 6], dx
    mov word ptr [eax + _SwitchData + 14], bx
    {noimm8s} mov edx, 0xffffffff
    xor ebx, ebx
    mov word ptr [eax + _SwitchData + 16], dx
    mov word ptr [eax + _SwitchData + 20], bx
    mov eax, esi
    mov word ptr [_SwitchCount], di
    {noimm8s} or eax, 0x60000
    pop edi
    pop esi
    pop ecx
    ret
switch_at_09b1:
    {noimm8s} push OFFSET FLAT:__nullarea + 1808
    call bail2dos_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
    pop edi
    pop esi
    pop ecx
    ret
FuncSwPressWall_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov ebp, eax
    mov edi, ebx
    movsx esi, bx
    mov si, word ptr [esi*8 + _RunData]
    test si, si
    jl switch_at_09ec
    movsx eax, si
    {noimm8s} cmp eax, 0x400
    jl switch_at_0a02
switch_at_09ec:
    {noimm8s} mov ecx, 0x1f4
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1777
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1786
    xor eax, eax
    call __assert_
switch_at_0a02:
    movsx edx, si
    mov ebx, ebp
    shl edx, 5
    {noimm8s} and ebx, 0x7f0000
    mov ax, word ptr [edx + _SwitchData + 4]
    mov cx, word ptr [edx + _SwitchData + 6]
    mov dword ptr [esp], eax
    {noimm8s} cmp ebx, 0x30000
    {disp32} jb switch_at_0b42
    jbe switch_at_0a3c
    {noimm8s} cmp ebx, 0x40000
    je switch_at_0aab
    {disp32} jmp switch_at_0b42
switch_at_0a3c:
    mov ax, word ptr [edx + _SwitchData + 16]
    test ax, ax
    jl switch_at_0a5a
    cwde
    {noimm8s} mov ebx, 0xffffffff
    call SubRunRec_
    mov word ptr [edx + _SwitchData + 16], bx
switch_at_0a5a:
    movsx eax, word ptr [esp]
    movsx edx, word ptr [eax*8 + _channel + 4]
    movsx eax, cx
    cmp byte ptr [edx + eax*8 + _LinkMap], 0
    {disp32} jl switch_at_0b42
    movsx ebx, si
    movsx eax, di
    shl ebx, 5
    mov edx, dword ptr [eax*8 + _RunData]
    movsx eax, word ptr [ebx + _SwitchData + 14]
    shl eax, 5
    mov ax, word ptr [eax + _wall + 26]
    dec eax
    cwde
    call AddRunRec_
    mov word ptr [ebx + _SwitchData + 16], ax
    {disp32} jmp switch_at_0b42
switch_at_0aab:
    movsx ebx, cx
    cwde
    shl ebx, 3
    movsx edx, word ptr [eax*8 + _channel + 4]
    movsx cx, byte ptr [edx + ebx + _LinkMap]
    movsx edx, byte ptr [edx + ebx + _LinkMap]
    call ChangeChannel_
    test cx, cx
    jl switch_at_0ae2
    movsx eax, cx
    cmp byte ptr [ebx + eax + _LinkMap], 0
    jge switch_at_0b00
switch_at_0ae2:
    movsx edx, si
    shl edx, 5
    movsx eax, word ptr [edx + _SwitchData + 16]
    {noimm8s} mov ebx, 0xffffffff
    call SubRunRec_
    mov word ptr [edx + _SwitchData + 16], bx
switch_at_0b00:
    movsx edx, si
    shl edx, 5
    mov bx, word ptr [edx + _SwitchData + 14]
    movsx eax, word ptr [edx + _SwitchData + 10]
    movsx edx, bx
    push eax
    shl edx, 5
    movsx eax, word ptr [_nSwitchSound]
    mov ebx, dword ptr [edx + _wall + 4]
    mov ax, word ptr [eax*2 + _StaticSound]
    mov edx, dword ptr [edx + _wall]
    {noimm8s} and eax, 0xffff
    xor ecx, ecx
    call PlayFXAtXYZ_
switch_at_0b42:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
