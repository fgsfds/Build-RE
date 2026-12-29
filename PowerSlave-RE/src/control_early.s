# Reconstructed control.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
CONTROL_GetMouseDelta_:
    push ebx
    push ecx
    push esi
    sub esp, 0x38
    mov esi, eax
    mov ecx, edx
    cmp dword ptr [_CONTROL_MousePresent], 0
    je control_at_0045
    {noimm8s} mov edx, 0xb
    mov ebx, esp
    {noimm8s} mov eax, 0x33
    mov word ptr [esp + 0x1c], dx
    lea edx, [esp + 0x1c]
    call int386_
    mov edx, dword ptr [esp + 6]
    sar edx, 0x10
    shl edx, 5
    mov dword ptr [esi], edx
    mov edx, dword ptr [esp + 0xa]
    sar edx, 0x10
    shl edx, 6
    mov dword ptr [ecx], edx
control_at_0045:
    add esp, 0x38
    pop esi
    pop ecx
    pop ebx
    ret
CONTROL_GetMouseButtons_:
    push ebx
    push edx
    sub esp, 0x38
    mov edx, dword ptr [_CONTROL_MouseEnabled]
    xor al, al
    test edx, edx
    je control_at_007a
    {noimm8s} mov edx, 3
    lea ebx, [esp + 0x1c]
    {noimm8s} mov eax, 0x33
    mov word ptr [esp], dx
    mov edx, esp
    call int386_
    mov al, byte ptr [esp + 0x20]
control_at_007a:
    add esp, 0x38
    pop edx
    pop ebx
    ret
CONTROL_StartMouse_:
    push ebx
    push edx
    sub esp, 0x38
    mov ebx, esp
    xor edx, edx
    {noimm8s} mov eax, 0x33
    mov word ptr [esp + 0x1c], dx
    lea edx, [esp + 0x1c]
    call int386_
    xor eax, eax
    mov ax, word ptr [esp]
    {noimm8s} cmp eax, 0xffff
    sete al
    {noimm8s} and eax, 0xff
    add esp, 0x38
    pop edx
    pop ebx
    ret
    {disp8} lea eax, [eax]
CONTROL_GetJoyAbs_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov dword ptr [esp], edx
    mov ebp, ebx
    test ax, ax
    je control_at_00fa
    mov bh, 2
    xor ecx, ecx
    mov al, 8
    mov word ptr [_Joy_x], cx
    mov word ptr [_Joy_y], cx
    mov cl, 3
    mov byte ptr [_Joy_xs], bh
    mov byte ptr [_Joy_ys], cl
    mov ch, 4
    mov byte ptr [_Joy_yb], al
    mov byte ptr [_Joy_xb], ch
    jmp control_at_0124
control_at_00fa:
    mov dl, 1
    mov bl, 2
    mov word ptr [_Joy_x], ax
    mov word ptr [_Joy_y], ax
    mov byte ptr [_Joy_ys], dl
    mov byte ptr [_Joy_xb], dl
    xor ah, ah
    mov byte ptr [_Joy_yb], bl
    mov byte ptr [_Joy_xs], ah
control_at_0124:
    call JoyStick_Vals_
    mov edx, dword ptr [esp]
    mov ax, word ptr [_Joy_x]
    mov word ptr [edx], ax
    mov ax, word ptr [_Joy_y]
    {disp8} mov word ptr [ebp], ax
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    nop
CONTROL_GetJoyDelta_:
    push ecx
    push esi
    push edi
    sub esp, 8
    mov esi, edx
    mov ecx, ebx
    xor edi, edi
    lea ebx, [esp + 4]
    mov di, ax
    mov edx, esp
    mov eax, edi
    call CONTROL_GetJoyAbs_
    lea eax, [edi*4]
    sub eax, edi
    {noimm8s} mov edx, OFFSET FLAT:_JoyDefs
    shl eax, 3
    add edx, eax
    mov eax, dword ptr [esp]
    cmp ax, word ptr [edx + 4]
    jae control_at_01b5
    mov di, word ptr [edx]
    cmp ax, di
    jae control_at_018b
    mov dword ptr [esp], edi
control_at_018b:
    mov eax, dword ptr [esp]
    mov bx, word ptr [edx + 4]
    sub eax, ebx
    mov edi, eax
    neg edi
    mov dword ptr [esp], edi
    mov eax, edi
    mov bx, word ptr [edx + 0x10]
    imul eax, ebx
    mov dword ptr [esp], eax
    xor eax, eax
    mov ax, word ptr [esp]
    mov ebx, eax
    neg ebx
    mov dword ptr [esi], ebx
    jmp control_at_01ef
control_at_01b5:
    cmp ax, word ptr [edx + 8]
    jbe control_at_01e9
    mov bx, word ptr [edx + 0xc]
    cmp ax, bx
    jbe control_at_01c7
    mov dword ptr [esp], ebx
control_at_01c7:
    mov edi, dword ptr [esp]
    mov ax, word ptr [edx + 8]
    sub edi, eax
    mov dword ptr [esp], edi
    mov eax, edi
    mov bx, word ptr [edx + 0x14]
    imul eax, ebx
    mov dword ptr [esp], eax
    xor eax, eax
    mov ax, word ptr [esp]
    mov dword ptr [esi], eax
    jmp control_at_01ef
control_at_01e9:
    {noimm8s} mov dword ptr [esi], 0
control_at_01ef:
    mov eax, dword ptr [esp + 4]
    cmp ax, word ptr [edx + 6]
    jae control_at_0234
    mov bx, word ptr [edx + 2]
    cmp ax, bx
    jae control_at_0206
    mov dword ptr [esp + 4], ebx
control_at_0206:
    mov eax, dword ptr [esp + 4]
    mov si, word ptr [edx + 6]
    sub eax, esi
    mov edi, eax
    neg edi
    mov dword ptr [esp + 4], edi
    mov eax, edi
    mov bx, word ptr [edx + 0x12]
    imul eax, ebx
    mov dword ptr [esp + 4], eax
    xor eax, eax
    mov ax, word ptr [esp + 4]
    mov esi, eax
    neg esi
    mov dword ptr [ecx], esi
    jmp control_at_0278
control_at_0234:
    cmp ax, word ptr [edx + 0xa]
    jbe control_at_0272
    mov bx, word ptr [edx + 0xe]
    cmp ax, bx
    jbe control_at_0247
    mov dword ptr [esp + 4], ebx
control_at_0247:
    mov esi, dword ptr [esp + 4]
    mov ax, word ptr [edx + 0xa]
    sub esi, eax
    mov dword ptr [esp + 4], esi
    mov eax, esi
    mov di, word ptr [edx + 0x16]
    imul eax, edi
    mov dword ptr [esp + 4], eax
    xor eax, eax
    mov ax, word ptr [esp + 4]
    mov dword ptr [ecx], eax
    add esp, 8
    pop edi
    pop esi
    pop ecx
    ret
control_at_0272:
    {noimm8s} mov dword ptr [ecx], 0
control_at_0278:
    add esp, 8
    pop edi
    pop esi
    pop ecx
    ret
    nop
CONTROL_JoyButtons_:
    push ebx
    push edx
    mov ebx, eax
    {noimm8s} mov edx, 0x201
    sub eax, eax
    in al, dx
    test bx, bx
    je control_at_0296
    shr al, 6
    jmp control_at_0299
control_at_0296:
    shr al, 4
control_at_0299:
    mov edx, dword ptr [_CONTROL_GamePadPresent]
    xor al, 0xf
    test edx, edx
    je control_at_02b1
    test bx, bx
    jne control_at_02b1
    mov ah, 0xf
    and al, ah
    pop edx
    pop ebx
    ret
control_at_02b1:
    mov ah, 3
    and al, ah
    pop edx
    pop ebx
    ret
CONTROL_SetJoyScale_:
    push ebx
    push ecx
    push edx
    {noimm8s} and eax, 0xffff
    lea ebx, [eax*4]
    sub ebx, eax
    shl ebx, 3
    {noimm8s} add ebx, OFFSET FLAT:_JoyDefs
    xor ecx, ecx
    xor eax, eax
    mov cx, word ptr [ebx + 4]
    mov ax, word ptr [ebx]
    sub ecx, eax
    {noimm8s} mov eax, 0x8000
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    xor ecx, ecx
    mov word ptr [ebx + 0x10], ax
    xor eax, eax
    mov cx, word ptr [ebx + 0xc]
    mov ax, word ptr [ebx + 8]
    sub ecx, eax
    {noimm8s} mov eax, 0x8000
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    xor ecx, ecx
    mov word ptr [ebx + 0x14], ax
    xor eax, eax
    mov cx, word ptr [ebx + 6]
    mov ax, word ptr [ebx + 2]
    sub ecx, eax
    {noimm8s} mov eax, 0x8000
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    xor ecx, ecx
    mov word ptr [ebx + 0x12], ax
    xor eax, eax
    mov cx, word ptr [ebx + 0xe]
    mov ax, word ptr [ebx + 0xa]
    sub ecx, eax
    {noimm8s} mov eax, 0x8000
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    mov word ptr [ebx + 0x16], ax
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
CONTROL_SetupJoy_:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov dword ptr [esp + 8], eax
    mov esi, edx
    mov edi, ecx
    mov eax, ebx
    xor ebx, ebx
    mov bx, word ptr [esp + 8]
    lea edx, [ebx*4]
    sub edx, ebx
    {noimm8s} mov ebx, OFFSET FLAT:_JoyDefs
    shl edx, 3
    add ebx, edx
    xor ecx, ecx
    mov word ptr [ebx + 0xc], ax
    sub eax, esi
    mov cx, ax
    {noimm8s} mov ebp, 3
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv ebp
    mov dword ptr [esp + 4], eax
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    xor ecx, ecx
    xor edx, edx
    mov ebp, eax
    mov dx, word ptr [esp + 4]
    mov cx, si
    sub ebp, edx
    mov word ptr [ebx], si
    add ebp, ecx
    add eax, edx
    mov dword ptr [esp], ebp
    add ecx, eax
    mov esi, dword ptr [esp]
    mov eax, dword ptr [esp + 0x1c]
    mov word ptr [ebx + 8], cx
    xor ecx, ecx
    mov word ptr [ebx + 0xe], ax
    sub eax, edi
    mov word ptr [ebx + 4], si
    mov cx, ax
    {noimm8s} mov esi, 3
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv esi
    mov dword ptr [esp + 4], eax
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    xor ecx, ecx
    xor edx, edx
    mov esi, eax
    mov dx, word ptr [esp + 4]
    mov cx, di
    sub esi, edx
    add eax, edx
    add esi, ecx
    add ecx, eax
    xor eax, eax
    mov word ptr [ebx + 0xa], cx
    xor ecx, ecx
    mov ax, word ptr [ebx + 4]
    mov cx, word ptr [ebx]
    sub eax, ecx
    mov ecx, eax
    {noimm8s} mov eax, 0x8000
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    xor edx, edx
    mov word ptr [ebx + 0x10], ax
    mov dx, word ptr [ebx + 0xc]
    xor eax, eax
    mov ecx, edx
    mov ax, word ptr [ebx + 8]
    sub ecx, eax
    {noimm8s} mov eax, 0x8000
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    mov word ptr [ebx + 2], di
    mov word ptr [ebx + 6], si
    xor ecx, ecx
    mov word ptr [ebx + 0x14], ax
    xor eax, eax
    mov cx, word ptr [ebx + 6]
    mov ax, word ptr [ebx + 2]
    sub ecx, eax
    {noimm8s} mov eax, 0x8000
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    xor edx, edx
    mov word ptr [ebx + 0x12], ax
    mov dx, word ptr [ebx + 0xe]
    xor eax, eax
    mov ecx, edx
    mov ax, word ptr [ebx + 0xa]
    sub ecx, eax
    {noimm8s} mov eax, 0x8000
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    mov word ptr [ebx + 0x16], ax
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 4
    {disp8} lea eax, [eax]
CONTROL_StartJoy_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 8
    xor esi, esi
    lea ebx, [esp + 4]
    mov si, ax
    mov edx, esp
    mov eax, esi
    call CONTROL_GetJoyAbs_
    mov edx, dword ptr [esp]
    test dx, dx
    je control_at_04cd
    xor eax, eax
    mov ax, dx
    {noimm8s} cmp eax, 0x3ff6
    jle control_at_04d1
control_at_04cd:
    xor eax, eax
    jmp control_at_0511
control_at_04d1:
    mov ebx, dword ptr [esp + 4]
    test bx, bx
    je control_at_04e6
    xor eax, eax
    mov ax, bx
    {noimm8s} cmp eax, 0x3ff6
    jle control_at_04f0
control_at_04e6:
    xor eax, eax
    add esp, 8
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
control_at_04f0:
    add eax, ebx
    {noimm8s} and eax, 0xffff
    push eax
    mov eax, edx
    xor ebx, ebx
    add eax, edx
    xor ecx, ecx
    mov bx, ax
    xor edx, edx
    mov eax, esi
    call CONTROL_SetupJoy_
    {noimm8s} mov eax, 1
control_at_0511:
    add esp, 8
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
CONTROL_ShutJoy_:
    push edx
    {noimm8s} and eax, 0xffff
    xor edx, edx
    mov dword ptr [eax*4 + _CONTROL_JoysPresent], edx
    pop edx
    ret
    {disp8} lea eax, [eax]
CONTROL_CheckRange_:
    test eax, eax
    jl control_at_0539
    cmp eax, 0x40
    jl control_at_0549
control_at_0539:
    push 0x40
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 19856
    call Error_
    add esp, 0xc
control_at_0549:
    ret
    {load} mov eax, eax
CONTROL_SetFlag_:
    push ebx
    push ecx
    mov ebx, eax
    call CONTROL_CheckRange_
    mov ah, byte ptr [ebx + _CONTROL_Flags]
    test ah, 4
    jne control_at_0576
    mov al, dl
    and al, 1
    mov ch, ah
    and ch, 0xfe
    mov ah, ch
    or ah, al
    mov byte ptr [ebx + _CONTROL_Flags], ah
    pop ecx
    pop ebx
    ret
control_at_0576:
    test edx, edx
    je control_at_05a9
    test ah, 8
    jne control_at_05b4
    mov cl, byte ptr [ebx + _CONTROL_Flags]
    lea eax, [ebx + _CONTROL_Flags]
    test cl, 1
    sete dl
    mov ch, byte ptr [eax]
    and dl, 1
    and ch, 0xfe
    mov dh, ch
    or dh, dl
    mov byte ptr [eax], dh
    or byte ptr [ebx + _CONTROL_Flags], 8
    pop ecx
    pop ebx
    ret
control_at_05a9:
    mov dl, ah
    and dl, 0xf7
    mov byte ptr [ebx + _CONTROL_Flags], dl
control_at_05b4:
    pop ecx
    pop ebx
    ret
    nop
CONTROL_KeyboardFunctionPressed_:
    push ebx
    push edx
    mov edx, eax
    call CONTROL_CheckRange_
    mov ah, byte ptr [edx + _CONTROL_Flags]
    xor ebx, ebx
    test ah, 2
    je control_at_060a
    mov bl, byte ptr [edx*2 + _CONTROL_KeyMapping]
    {noimm8s} and ebx, 0xff
    cmp byte ptr [ebx + _KB_KeyDown], 0
    setne bl
    {noimm8s} and ebx, 0xff
    mov dl, byte ptr [edx*2 + _CONTROL_KeyMapping + 1]
    {noimm8s} and edx, 0xff
    cmp byte ptr [edx + _KB_KeyDown], 0
    setne dl
    {noimm8s} and edx, 0xff
    or ebx, edx
control_at_060a:
    mov eax, ebx
    pop edx
    pop ebx
    ret
    nop
CONTROL_ClearKeyboardFunction_:
    push ebx
    push edx
    mov edx, eax
    call CONTROL_CheckRange_
    test byte ptr [edx + _CONTROL_Flags], 2
    je control_at_0642
    xor eax, eax
    mov al, byte ptr [edx*2 + _CONTROL_KeyMapping]
    xor bl, bl
    mov byte ptr [eax + _KB_KeyDown], bl
    xor eax, eax
    mov al, byte ptr [edx*2 + _CONTROL_KeyMapping + 1]
    mov byte ptr [eax + _KB_KeyDown], bl
control_at_0642:
    pop edx
    pop ebx
    ret
    {disp8} lea eax, [eax]
CONTROL_DefineFlag_:
    push ebx
    push ecx
    mov ebx, eax
    call CONTROL_CheckRange_
    mov ah, byte ptr [ebx + _CONTROL_Flags]
    and dl, 1
    and ah, 0xfb
    shl dl, 2
    mov dh, ah
    or dh, dl
    mov cl, dh
    or cl, 2
    mov ch, cl
    and ch, 0xe6
    mov byte ptr [ebx + _CONTROL_Flags], ch
    pop ecx
    pop ebx
    ret
    nop
CONTROL_FlagActive_:
    push edx
    mov edx, eax
    call CONTROL_CheckRange_
    mov al, byte ptr [edx + _CONTROL_Flags]
    shl al, 6
    shr al, 7
    {noimm8s} and eax, 0xff
    pop edx
    ret
    nop
CONTROL_MapKey_:
    push ecx
    mov ecx, eax
    call CONTROL_CheckRange_
    mov byte ptr [ecx*2 + _CONTROL_KeyMapping], dl
    mov byte ptr [ecx*2 + _CONTROL_KeyMapping + 1], bl
    pop ecx
    ret
CONTROL_MapButton_:
    push ecx
    mov ecx, eax
    call CONTROL_CheckRange_
    test edx, edx
    jl control_at_06bd
    cmp edx, 0x10
    jl control_at_06cd
control_at_06bd:
    push 0x10
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 19928
    call Error_
    add esp, 0xc
control_at_06cd:
    shl edx, 3
    test ebx, ebx
    je control_at_06dc
    mov dword ptr [edx + _CONTROL_DeviceButtonMapping + 4], ecx
    pop ecx
    ret
control_at_06dc:
    mov dword ptr [edx + _CONTROL_DeviceButtonMapping], ecx
    pop ecx
    ret
CONTROL_ClearFlags_:
    push edx
    xor eax, eax
control_at_06e7:
    mov dl, byte ptr [eax + _CONTROL_Flags]
    inc eax
    and dl, 0xfd
    mov byte ptr [eax + _CONTROL_DeviceButtonState + 63], dl
    cmp eax, 0x40
    jl control_at_06e7
    pop edx
    ret
    {load} mov eax, eax
CONTROL_ClearAssignments_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x80
    {noimm8s} mov edx, 0x7f
    {noimm8s} mov eax, OFFSET FLAT:_CONTROL_DeviceButtonMapping
    call memset_
    {noimm8s} mov ebx, 0x80
    {noimm8s} mov edx, 0x7f
    {noimm8s} mov eax, OFFSET FLAT:_CONTROL_KeyMapping
    call memset_
    pop edx
    pop ebx
    ret
    {disp8} lea eax, [eax]
CONTROL_GetDeviceButtons_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x38
    call dword ptr [_GetTime]
    mov edx, dword ptr [_CONTROL_MouseEnabled]
    mov esi, eax
    test edx, edx
    je control_at_076e
    xor ch, ch
    test edx, edx
    je control_at_076e
    {noimm8s} mov edx, 3
    lea ebx, [esp + 0x1c]
    {noimm8s} mov eax, 0x33
    mov word ptr [esp], dx
    mov edx, esp
    call int386_
    mov ch, byte ptr [esp + 0x20]
control_at_076e:
    cmp dword ptr [_CONTROL_JoystickEnabled], 0
    je control_at_0785
    xor eax, eax
    mov al, byte ptr [_CONTROL_JoystickPort]
    call CONTROL_JoyButtons_
    mov ch, al
control_at_0785:
    mov edi, dword ptr [_CONTROL_DoubleClickSpeed]
    xor edx, edx
    xor eax, eax
    add edi, esi
control_at_0791:
    xor ebx, ebx
    mov bl, ch
    mov cl, dl
    sar ebx, cl
    xor ebp, ebp
    and ebx, 1
    mov dword ptr [eax + _CONTROL_ButtonClickedState], ebp
    mov dword ptr [eax + _CONTROL_DeviceButtonState], ebx
    test ebx, ebx
    {disp32} je control_at_081c
    cmp dword ptr [eax + _CONTROL_ButtonClicked], 0
    jne control_at_0803
    {noimm8s} mov dword ptr [eax + _CONTROL_ButtonClicked], 1
    cmp byte ptr [edx + _CONTROL_ButtonClickedCount], 0
    je control_at_07d6
    cmp esi, dword ptr [eax + _CONTROL_ButtonClickedTime]
    jl control_at_07e6
control_at_07d6:
    mov bl, 1
    mov dword ptr [eax + _CONTROL_ButtonClickedTime], edi
    mov byte ptr [edx + _CONTROL_ButtonClickedCount], bl
    jmp control_at_0837
control_at_07e6:
    {noimm8s} mov ebx, 1
    mov cl, 2
    xor ebp, ebp
    mov dword ptr [eax + _CONTROL_ButtonClickedState], ebx
    mov dword ptr [eax + _CONTROL_ButtonClickedTime], ebp
    mov byte ptr [edx + _CONTROL_ButtonClickedCount], cl
    jmp control_at_0837
control_at_0803:
    xor ebx, ebx
    mov bl, byte ptr [edx + _CONTROL_ButtonClickedCount]
    cmp ebx, 2
    jne control_at_0837
    {noimm8s} mov dword ptr [eax + _CONTROL_ButtonClickedState], 1
    jmp control_at_0837
control_at_081c:
    mov bl, byte ptr [edx + _CONTROL_ButtonClickedCount]
    cmp ebx, 2
    jne control_at_082f
    xor bl, bl
    mov byte ptr [edx + _CONTROL_ButtonClickedCount], bl
control_at_082f:
    xor ebp, ebp
    mov dword ptr [eax + _CONTROL_ButtonClicked], ebp
control_at_0837:
    inc edx
    add eax, 4
    cmp edx, 0x10
    {disp32} jl control_at_0791
    add esp, 0x38
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
CONTROL_ButtonFunctionPressed_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    call CONTROL_CheckRange_
    mov ah, byte ptr [ecx + _CONTROL_Flags]
    xor edx, edx
    test ah, 2
    je control_at_0892
    xor ebx, ebx
    xor eax, eax
control_at_086b:
    cmp ecx, dword ptr [ebx + _CONTROL_DeviceButtonMapping + 4]
    jne control_at_0879
    or edx, dword ptr [eax + _CONTROL_ButtonClickedState]
control_at_0879:
    cmp ecx, dword ptr [ebx + _CONTROL_DeviceButtonMapping]
    jne control_at_0887
    or edx, dword ptr [eax + _CONTROL_DeviceButtonState]
control_at_0887:
    add eax, 4
    add ebx, 8
    cmp eax, 0x40
    jne control_at_086b
control_at_0892:
    mov eax, edx
    pop edx
    pop ecx
    pop ebx
    ret
CONTROL_GetDeviceMovement_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    {noimm8s} mov dword ptr [eax], 0
    {noimm8s} mov dword ptr [eax + 4], 0
    {noimm8s} mov dword ptr [eax + 8], 0
    {noimm8s} mov dword ptr [eax + 0xc], 0
    {noimm8s} mov dword ptr [eax + 0x10], 0
    mov edx, dword ptr [_CONTROL_MouseEnabled]
    {noimm8s} mov dword ptr [eax + 0x14], 0
    test edx, edx
    je control_at_08db
    lea edx, [eax + 8]
    add eax, 0xc
    call CONTROL_GetMouseDelta_
control_at_08db:
    cmp dword ptr [_CONTROL_JoystickEnabled], 0
    je control_at_08f6
    xor eax, eax
    lea ebx, [ecx + 8]
    mov al, byte ptr [_CONTROL_JoystickPort]
    lea edx, [ecx + 0xc]
    call CONTROL_GetJoyDelta_
control_at_08f6:
    {noimm8s} cmp dword ptr [ecx], 0x7fff
    jle control_at_0904
    {noimm8s} mov dword ptr [ecx], 0x7fff
control_at_0904:
    {noimm8s} cmp dword ptr [ecx], 0xffff8001
    jge control_at_0912
    {noimm8s} mov dword ptr [ecx], 0xffff8001
control_at_0912:
    {noimm8s} cmp dword ptr [ecx + 4], 0x7fff
    jle control_at_0922
    {noimm8s} mov dword ptr [ecx + 4], 0x7fff
control_at_0922:
    {noimm8s} cmp dword ptr [ecx + 4], 0xffff8001
    jge control_at_0932
    {noimm8s} mov dword ptr [ecx + 4], 0xffff8001
control_at_0932:
    {noimm8s} cmp dword ptr [ecx + 8], 0x7fff
    jle control_at_0942
    {noimm8s} mov dword ptr [ecx + 8], 0x7fff
control_at_0942:
    {noimm8s} cmp dword ptr [ecx + 8], 0xffff8001
    jge control_at_0952
    {noimm8s} mov dword ptr [ecx + 8], 0xffff8001
control_at_0952:
    {noimm8s} cmp dword ptr [ecx + 0xc], 0x7fff
    jle control_at_0962
    {noimm8s} mov dword ptr [ecx + 0xc], 0x7fff
control_at_0962:
    {noimm8s} cmp dword ptr [ecx + 0xc], 0xffff8001
    jge control_at_0972
    {noimm8s} mov dword ptr [ecx + 0xc], 0xffff8001
control_at_0972:
    {noimm8s} cmp dword ptr [ecx + 0x10], 0x7fff
    jle control_at_0982
    {noimm8s} mov dword ptr [ecx + 0x10], 0x7fff
control_at_0982:
    {noimm8s} cmp dword ptr [ecx + 0x10], 0xffff8001
    jge control_at_0992
    {noimm8s} mov dword ptr [ecx + 0x10], 0xffff8001
control_at_0992:
    {noimm8s} cmp dword ptr [ecx + 0x14], 0x7fff
    jle control_at_09a2
    {noimm8s} mov dword ptr [ecx + 0x14], 0x7fff
control_at_09a2:
    {noimm8s} cmp dword ptr [ecx + 0x14], 0xffff8001
    jge control_at_09b2
    {noimm8s} mov dword ptr [ecx + 0x14], 0xffff8001
control_at_09b2:
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
CONTROL_GetUserInput_:
    push ebx
    push ecx
    push edx
    push esi
    push ebp
    sub esp, 0x18
    mov edx, eax
    call CONTROL_GetButtonInput_
    mov eax, esp
    call CONTROL_GetDeviceMovement_
    mov byte ptr [edx + 8], 8
    mov ebx, dword ptr [esp + 8]
    cmp ebx, -0x3c
    jg control_at_09e1
    mov byte ptr [edx + 8], 0
    jmp control_at_0a04
control_at_09e1:
    cmp ebx, 0x3c
    jl control_at_09ec
    mov byte ptr [edx + 8], 4
    jmp control_at_0a04
control_at_09ec:
    mov esi, dword ptr [esp + 0xc]
    cmp esi, -0x3c
    jg control_at_09fb
    mov byte ptr [edx + 8], 6
    jmp control_at_0a04
control_at_09fb:
    cmp esi, 0x3c
    jl control_at_0a04
    mov byte ptr [edx + 8], 2
control_at_0a04:
    mov eax, dword ptr [_CONTROL_DeviceButtonState]
    mov dword ptr [edx], eax
    mov eax, dword ptr [_CONTROL_DeviceButtonState + 4]
    mov dword ptr [edx + 4], eax
    cmp byte ptr [_KB_KeyDown + 90], 0
    jne control_at_0a25
    cmp byte ptr [_KB_KeyDown + 72], 0
    je control_at_0a2b
control_at_0a25:
    mov byte ptr [edx + 8], 0
    jmp control_at_0a71
control_at_0a2b:
    cmp byte ptr [_KB_KeyDown + 91], 0
    jne control_at_0a3d
    cmp byte ptr [_KB_KeyDown + 80], 0
    je control_at_0a43
control_at_0a3d:
    mov byte ptr [edx + 8], 4
    jmp control_at_0a71
control_at_0a43:
    cmp byte ptr [_KB_KeyDown + 92], 0
    jne control_at_0a55
    cmp byte ptr [_KB_KeyDown + 75], 0
    je control_at_0a5b
control_at_0a55:
    mov byte ptr [edx + 8], 6
    jmp control_at_0a71
control_at_0a5b:
    cmp byte ptr [_KB_KeyDown + 93], 0
    jne control_at_0a6d
    cmp byte ptr [_KB_KeyDown + 77], 0
    je control_at_0a71
control_at_0a6d:
    mov byte ptr [edx + 8], 2
control_at_0a71:
    cmp byte ptr [_KB_KeyDown + 57], 0
    jne control_at_0a83
    cmp byte ptr [_KB_KeyDown + 28], 0
    je control_at_0a89
control_at_0a83:
    {noimm8s} mov dword ptr [edx], 1
control_at_0a89:
    cmp byte ptr [_KB_KeyDown + 1], 0
    je control_at_0a99
    {noimm8s} mov dword ptr [edx + 4], 1
control_at_0a99:
    cmp dword ptr [_CONTROL_UserInputCleared], 0
    je control_at_0ab5
    cmp byte ptr [edx + 8], 8
    jne control_at_0ab1
    xor eax, eax
    mov dword ptr [_CONTROL_UserInputCleared], eax
    jmp control_at_0ab5
control_at_0ab1:
    mov byte ptr [edx + 8], 8
control_at_0ab5:
    cmp dword ptr [_CONTROL_UserInputCleared + 4], 0
    je control_at_0ad2
    mov ecx, dword ptr [edx]
    test ecx, ecx
    jne control_at_0acc
    mov dword ptr [_CONTROL_UserInputCleared + 4], ecx
    jmp control_at_0ad2
control_at_0acc:
    {noimm8s} mov dword ptr [edx], 0
control_at_0ad2:
    cmp dword ptr [_CONTROL_UserInputCleared + 8], 0
    je control_at_0af1
    mov ebp, dword ptr [edx + 4]
    test ebp, ebp
    jne control_at_0aea
    mov dword ptr [_CONTROL_UserInputCleared + 8], ebp
    jmp control_at_0af1
control_at_0aea:
    {noimm8s} mov dword ptr [edx + 4], 0
control_at_0af1:
    add esp, 0x18
    pop ebp
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
control_dispatch_0afc:
    .long control_at_0b2f
control_dispatch_0b00:
    .long control_at_0b39
control_dispatch_0b04:
    .long control_at_0b2f
control_dispatch_0b08:
    .long control_at_0b39
control_dispatch_0b0c:
    .long control_at_0b2f
control_dispatch_0b10:
    .long control_at_0b39
control_dispatch_0b14:
    .long control_at_0b2f
CONTROL_ClearUserInput_:
    push edx
    mov dl, byte ptr [eax + 8]
    cmp dl, 6
    ja control_at_0b39
    {noimm8s} and edx, 0xff
    jmp dword ptr cs:[edx*4 + control_dispatch_0afc]
control_at_0b2f:
    {noimm8s} mov dword ptr [_CONTROL_UserInputCleared], 1
control_at_0b39:
    cmp dword ptr [eax], 0
    je control_at_0b48
    {noimm8s} mov dword ptr [_CONTROL_UserInputCleared + 4], 1
control_at_0b48:
    cmp dword ptr [eax + 4], 0
    je control_at_0b58
    {noimm8s} mov dword ptr [_CONTROL_UserInputCleared + 8], 1
control_at_0b58:
    pop edx
    ret
    {load} mov eax, eax
CONTROL_ClearButton_:
    push ebx
    push ecx
    push edx
    push esi
    mov edx, eax
    call CONTROL_CheckRange_
    cmp edx, 0x1f
    jle control_at_0b83
    lea ecx, [edx - 0x20]
    xor eax, eax
    mov esi, dword ptr [_CONTROL_ButtonState2]
    shl eax, cl
    or esi, eax
    mov dword ptr [_CONTROL_ButtonState2], esi
    jmp control_at_0b97
control_at_0b83:
    mov cl, dl
    xor eax, eax
    mov ebx, dword ptr [_CONTROL_ButtonState1]
    shl eax, cl
    or ebx, eax
    mov dword ptr [_CONTROL_ButtonState1], ebx
control_at_0b97:
    or byte ptr [edx + _CONTROL_Flags], 0x10
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    nop
CONTROL_GetButtonInput_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    call CONTROL_GetDeviceButtons_
    {noimm8s} mov ecx, 0xffffffe0
    mov eax, dword ptr [_CONTROL_ButtonState1]
    xor edx, edx
    xor ebx, ebx
    mov dword ptr [_CONTROL_ButtonHeldState1], eax
    mov dword ptr [_CONTROL_ButtonState1], edx
    mov eax, dword ptr [_CONTROL_ButtonState2]
    mov dword ptr [esp], ecx
    mov dword ptr [_CONTROL_ButtonHeldState2], eax
    mov dword ptr [_CONTROL_ButtonState2], edx
control_at_0bde:
    mov eax, ebx
    call CONTROL_KeyboardFunctionPressed_
    mov edx, eax
    mov eax, ebx
    call CONTROL_ButtonFunctionPressed_
    or edx, eax
    mov eax, ebx
    call CONTROL_SetFlag_
    mov ah, byte ptr [ebx + _CONTROL_Flags]
    test ah, 0x10
    je control_at_0c14
    test ah, 1
    jne control_at_0c52
    mov dh, ah
    and dh, 0xef
    mov byte ptr [ebx + _CONTROL_Flags], dh
    jmp control_at_0c52
control_at_0c14:
    cmp ebx, 0x1f
    jle control_at_0c37
    mov al, ah
    and al, 1
    mov cl, byte ptr [esp]
    {noimm8s} and eax, 0xff
    mov ebp, dword ptr [_CONTROL_ButtonState2]
    shl eax, cl
    or ebp, eax
    mov dword ptr [_CONTROL_ButtonState2], ebp
    jmp control_at_0c52
control_at_0c37:
    mov al, ah
    and al, 1
    {noimm8s} and eax, 0xff
    mov cl, bl
    mov edi, dword ptr [_CONTROL_ButtonState1]
    shl eax, cl
    or edi, eax
    mov dword ptr [_CONTROL_ButtonState1], edi
control_at_0c52:
    mov esi, dword ptr [esp]
    inc esi
    inc ebx
    mov dword ptr [esp], esi
    cmp ebx, 0x40
    {disp32} jl control_at_0bde
    mov eax, dword ptr [_CONTROL_ButtonState1]
    mov edx, dword ptr [_CONTROL_ButtonHeldState1]
    mov ebx, dword ptr [_CONTROL_ButtonHeldState2]
    and edx, eax
    and ebx, dword ptr [_CONTROL_ButtonState2]
    mov dword ptr [_CONTROL_ButtonHeldState1], edx
    mov dword ptr [_CONTROL_ButtonHeldState2], ebx
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
CONTROL_GetGameInput_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    {noimm8s} mov ebx, 0x18
    xor edx, edx
    call memset_
    mov eax, ecx
    call CONTROL_GetDeviceMovement_
    call CONTROL_GetButtonInput_
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
CONTROL_WaitRelease_:
    sub esp, 0xc
control_at_0cbb:
    mov eax, esp
    call CONTROL_GetUserInput_
    cmp byte ptr [esp + 8], 8
    jne control_at_0cbb
    cmp dword ptr [esp], 0
    jne control_at_0cbb
    cmp dword ptr [esp + 4], 0
    jne control_at_0cbb
    add esp, 0xc
    ret
    {load} mov eax, eax
CONTROL_Ack_:
    push ebx
    push ecx
    push edx
    push esi
    push ebp
    sub esp, 0x18
    lea eax, [esp + 0xc]
    call CONTROL_GetUserInput_
    xor ebx, ebx
control_at_0cef:
    mov eax, esp
    call CONTROL_GetUserInput_
    mov edx, dword ptr [esp]
    cmp ebx, edx
    jne control_at_0d01
    mov dword ptr [esp + 0xc], edx
control_at_0d01:
    mov ecx, dword ptr [esp + 4]
    cmp ebx, ecx
    jne control_at_0d0d
    mov dword ptr [esp + 0x10], ecx
control_at_0d0d:
    mov esi, dword ptr [esp + 0xc]
    cmp ebx, esi
    jne control_at_0d21
    cmp esi, dword ptr [esp]
    je control_at_0d21
    {noimm8s} mov eax, 1
    jmp control_at_0d23
control_at_0d21:
    mov eax, ebx
control_at_0d23:
    mov ebp, dword ptr [esp + 0x10]
    mov edx, eax
    cmp ebx, ebp
    jne control_at_0d3a
    cmp ebp, dword ptr [esp + 4]
    je control_at_0d3a
    {noimm8s} mov eax, 1
    jmp control_at_0d3c
control_at_0d3a:
    mov eax, ebx
control_at_0d3c:
    test edx, edx
    jne control_at_0d44
    test eax, eax
    je control_at_0cef
control_at_0d44:
    add esp, 0x18
    pop ebp
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
CONTROL_Startup_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x38
    mov cl, al
    cmp dword ptr [_CONTROL_Started], 1
    {disp32} je control_at_0ebf
    mov dword ptr [_GetTime], edx
    mov dword ptr [_ticrate], ebx
    lea edx, [ebx*8]
    sub edx, ebx
    shl edx, 3
    add edx, ebx
    {noimm8s} mov ebx, 0x64
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov dword ptr [_CONTROL_DoubleClickSpeed], eax
    cmp eax, 1
    jge control_at_0da0
    {noimm8s} mov dword ptr [_CONTROL_DoubleClickSpeed], 1
control_at_0da0:
    xor eax, eax
    xor esi, esi
    cmp cl, 1
    jb control_at_0dbe
    jbe control_at_0db2
    cmp cl, 2
    je control_at_0db9
    jmp control_at_0dbe
control_at_0db2:
    {noimm8s} mov eax, 1
    jmp control_at_0dbe
control_at_0db9:
    {noimm8s} mov esi, 1
control_at_0dbe:
    xor edx, edx
    mov dword ptr [_CONTROL_MousePresent], edx
    test eax, eax
    je control_at_0df9
    mov ebx, esp
    xor edx, edx
    {noimm8s} mov eax, 0x33
    mov word ptr [esp + 0x1c], dx
    lea edx, [esp + 0x1c]
    call int386_
    xor eax, eax
    mov ax, word ptr [esp]
    {noimm8s} cmp eax, 0xffff
    sete al
    {noimm8s} and eax, 0xff
    mov dword ptr [_CONTROL_MousePresent], eax
control_at_0df9:
    mov ebx, dword ptr [_CONTROL_MousePresent]
    test ebx, ebx
    jne control_at_0e0b
    mov dword ptr [_CONTROL_MouseEnabled], ebx
    jmp control_at_0e23
control_at_0e0b:
    {noimm8s} push OFFSET FLAT:__nullarea + 19996
    {noimm8s} mov ecx, 1
    call printf_
    add esp, 4
    mov dword ptr [_CONTROL_MouseEnabled], ecx
control_at_0e23:
    xor ebp, ebp
    xor ecx, ecx
    mov dword ptr [_CONTROL_JoyPresent], ebp
    {noimm8s} mov ebp, 1
    jmp control_at_0e6d
control_at_0e34:
    lea edx, [ebx*4]
    xor edi, edi
    mov dword ptr [edx + _CONTROL_JoysPresent], edi
    test esi, esi
    je control_at_0e6c
    mov eax, ebx
    mov dword ptr [_CONTROL_JoyPresent], ebp
    call CONTROL_StartJoy_
    mov dword ptr [edx + _CONTROL_JoysPresent], eax
    test eax, eax
    je control_at_0e6c
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 20028
    call printf_
    add esp, 8
control_at_0e6c:
    inc ecx
control_at_0e6d:
    xor ebx, ebx
    mov bx, cx
    cmp ebx, 2
    jl control_at_0e34
    {noimm8s} mov ebx, 0xc
    xor eax, eax
    xor edx, edx
    mov dword ptr [_CONTROL_ButtonState1], eax
    mov dword ptr [_CONTROL_ButtonState2], eax
    mov dword ptr [_CONTROL_ButtonHeldState1], eax
    mov dword ptr [_CONTROL_ButtonHeldState2], eax
    {noimm8s} mov eax, OFFSET FLAT:_CONTROL_UserInputCleared
    call memset_
    xor eax, eax
control_at_0ea0:
    mov dl, byte ptr [eax + _CONTROL_Flags]
    inc eax
    and dl, 0xfd
    mov byte ptr [eax + _CONTROL_DeviceButtonState + 63], dl
    cmp eax, 0x40
    jl control_at_0ea0
    {noimm8s} mov dword ptr [_CONTROL_Started], 1
control_at_0ebf:
    add esp, 0x38
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    nop
CONTROL_Shutdown_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_CONTROL_Started], 0
    je control_at_0ef4
    xor eax, eax
    jmp control_at_0ee2
control_at_0ed8:
    xor ecx, ecx
    inc eax
    mov dword ptr [edx*4 + _CONTROL_JoysPresent], ecx
control_at_0ee2:
    xor edx, edx
    mov dx, ax
    cmp edx, 2
    jl control_at_0ed8
    xor ebx, ebx
    mov dword ptr [_CONTROL_Started], ebx
control_at_0ef4:
    pop edx
    pop ecx
    pop ebx
    ret
    # Regenerate the zero-filled module tail to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
