# Reconstructed keyboard.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
KB_Isr_:
    pushad
    push ds
    push es
    push fs
    push gs
    mov ebp, esp
    cld
    call __GETDS
    {noimm8s} mov edx, 0x60
    sub eax, eax
    in al, dx
    {noimm8s} mov edx, 0x61
    mov esi, eax
    mov ebx, eax
    sub eax, eax
    in al, dx
    mov ecx, eax
    or al, 0x80
    out dx, al
    mov al, cl
    out dx, al
    {noimm8s} mov eax, 1
    mov ecx, dword ptr [_PauseCount]
    mov cl, byte ptr [ecx + _PauseScanCode]
    {noimm8s} and ecx, 0xff
    cmp esi, ecx
    jne keyboard_at_007a
    mov ecx, dword ptr [_PauseCount]
    add dword ptr [_PauseCount], eax
    cmp dword ptr [_PauseCount], 6
    jne keyboard_at_0078
    {noimm8s} mov ebx, 0x59
    cmp byte ptr [_KB_KeyDown + 89], 0
    je keyboard_at_006e
    {noimm8s} mov ebx, 0xd9
keyboard_at_006e:
    xor esi, esi
    mov dword ptr [_PauseCount], esi
    jmp keyboard_at_007a
keyboard_at_0078:
    xor eax, eax
keyboard_at_007a:
    test eax, eax
    {disp32} je keyboard_at_01b3
    xor edi, edi
    mov dword ptr [_PauseCount], edi
    {noimm8s} cmp ebx, 0xe0
    jne keyboard_at_00a1
    {noimm8s} mov dword ptr [_ExtendedKeyFlag], 1
    {disp32} jmp keyboard_at_01b3
keyboard_at_00a1:
    mov ecx, ebx
    mov eax, ebx
    {noimm8s} and ecx, 0x80
    and eax, 0x7f
    cmp dword ptr [_ExtendedKeyFlag], 0
    je keyboard_at_00d0
    cmp eax, 0x2a
    je keyboard_at_00c1
    cmp eax, 0x36
    jne keyboard_at_00c5
keyboard_at_00c1:
    xor ebx, ebx
    jmp keyboard_at_00d0
keyboard_at_00c5:
    mov al, byte ptr [eax + _ExtendedScanCodes]
    {noimm8s} and eax, 0xff
keyboard_at_00d0:
    test ebx, ebx
    {disp32} je keyboard_at_01ab
    test ecx, ecx
    je keyboard_at_00e9
    xor dh, dh
    mov byte ptr [eax + _KB_KeyDown], dh
    {disp32} jmp keyboard_at_01ab
keyboard_at_00e9:
    mov byte ptr [eax + _KB_KeyDown], 1
    mov byte ptr [_KB_LastScan], al
    mov ebx, dword ptr [_KeyPadActive]
    test ebx, ebx
    jne keyboard_at_011c
    cmp eax, 0x47
    jl keyboard_at_0109
    cmp eax, 0x53
    jle keyboard_at_0118
keyboard_at_0109:
    cmp eax, 0x67
    jl keyboard_at_0113
    cmp eax, 0x68
    jle keyboard_at_0118
keyboard_at_0113:
    cmp eax, 0x37
    jne keyboard_at_011c
keyboard_at_0118:
    xor bl, bl
    jmp keyboard_at_013c
keyboard_at_011c:
    cmp byte ptr [_KB_KeyDown + 54], 0
    jne keyboard_at_012e
    cmp byte ptr [_KB_KeyDown + 42], 0
    je keyboard_at_0136
keyboard_at_012e:
    mov bl, byte ptr [eax + _ShiftNames]
    jmp keyboard_at_013c
keyboard_at_0136:
    mov bl, byte ptr [eax + _ASCIINames]
keyboard_at_013c:
    mov ecx, dword ptr [_Keytail]
    inc ecx
    {noimm8s} and ecx, 0xff
    test bl, bl
    jne keyboard_at_0192
    cmp ecx, dword ptr [_Keyhead]
    je keyboard_at_0169
    mov ebx, dword ptr [_Keytail]
    xor dl, dl
    mov byte ptr [ebx + _KeyboardQueue], dl
    mov dword ptr [_Keytail], ecx
keyboard_at_0169:
    mov ebx, dword ptr [_Keytail]
    inc ebx
    {noimm8s} and ebx, 0xff
    cmp ebx, dword ptr [_Keyhead]
    je keyboard_at_01ab
    mov ecx, dword ptr [_Keytail]
    mov byte ptr [ecx + _KeyboardQueue], al
    mov dword ptr [_Keytail], ebx
    jmp keyboard_at_01ab
keyboard_at_0192:
    cmp ecx, dword ptr [_Keyhead]
    je keyboard_at_01ab
    mov eax, dword ptr [_Keytail]
    mov byte ptr [eax + _KeyboardQueue], bl
    mov dword ptr [_Keytail], ecx
keyboard_at_01ab:
    xor ebx, ebx
    mov dword ptr [_ExtendedKeyFlag], ebx
keyboard_at_01b3:
    mov al, 0x20
    {noimm8s} mov edx, 0x20
    out dx, al
    pop gs
    pop fs
    pop es
    pop ds
    popad
    iretd
    nop
KB_KeyWaiting_:
    mov eax, dword ptr [_Keyhead]
    cmp eax, dword ptr [_Keytail]
    setne al
    {noimm8s} and eax, 0xff
    ret
KB_Getch_:
    push edx
keyboard_at_01d9:
    mov eax, dword ptr [_Keyhead]
    cmp eax, dword ptr [_Keytail]
    setne al
    {noimm8s} and eax, 0xff
    je keyboard_at_01d9
    mov eax, dword ptr [_Keyhead]
    mov al, byte ptr [eax + _KeyboardQueue]
    mov edx, dword ptr [_Keyhead]
    inc edx
    {noimm8s} and edx, 0xff
    mov dword ptr [_Keyhead], edx
    pop edx
    ret
    {load} mov eax, eax
KB_Addch_:
    push ebx
    push edx
    mov edx, dword ptr [_Keytail]
    inc edx
    {noimm8s} and edx, 0xff
    cmp edx, dword ptr [_Keyhead]
    je keyboard_at_0239
    mov ebx, dword ptr [_Keytail]
    mov byte ptr [ebx + _KeyboardQueue], al
    mov dword ptr [_Keytail], edx
keyboard_at_0239:
    pop edx
    pop ebx
    ret
KB_TurnKeypadOn_:
    {noimm8s} mov dword ptr [_KeyPadActive], 1
    ret
    nop
KB_TurnKeypadOff_:
    push edx
    xor edx, edx
    mov dword ptr [_KeyPadActive], edx
    pop edx
    ret
    nop
KB_KeypadActive_:
    mov eax, dword ptr [_KeyPadActive]
    ret
    {load} mov eax, eax
KB_FlushKeyboardQueue_:
    push edx
    xor edx, edx
    mov dword ptr [_Keyhead], edx
    mov dword ptr [_Keytail], edx
    pop edx
    ret
    {disp8} lea eax, [eax]
KB_ClearKeysDown_:
    push ebx
    push edx
    xor ah, ah
    mov byte ptr [_KB_LastScan], ah
    {noimm8s} mov ebx, 0x80
    {noimm8s} mov eax, OFFSET FLAT:_KB_KeyDown
    xor edx, edx
    call memset_
    pop edx
    pop ebx
    ret
    {load} mov eax, eax
KB_ScanCodeToString_:
    push edx
    xor edx, edx
    mov dl, al
    cmp edx, 0x6a
    jl keyboard_at_029c
    xor al, al
keyboard_at_029c:
    {noimm8s} and eax, 0xff
    mov eax, dword ptr [eax*4 + _ScanStrings]
    pop edx
    ret
    {load} mov eax, eax
KB_StringToScanCode_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    xor bl, bl
    xor eax, eax
    mov al, bl
    cmp eax, 0x6a
    jl keyboard_at_02c2
    xor al, bl
    pop edx
    pop ecx
    pop ebx
    ret
keyboard_at_02c2:
    mov edx, ecx
    mov eax, dword ptr [eax*4 + _ScanStrings]
    call _stricmp_
    test eax, eax
    jne keyboard_at_02da
    mov al, bl
    pop edx
    pop ecx
    pop ebx
    ret
keyboard_at_02da:
    inc bl
    xor eax, eax
    mov al, bl
    cmp eax, 0x6a
    jl keyboard_at_02c2
    xor al, bl
    pop edx
    pop ecx
    pop ebx
    ret
    nop
KB_Startup_:
    push ebx
    push ecx
    push edx
    mov edx, dword ptr [_KeyboardStarted]
    test edx, edx
    jne keyboard_at_036e
    {noimm8s} mov dword ptr [_KeyboardStarted], 1
    mov dword ptr [_PauseCount], edx
    mov dword ptr [_ExtendedKeyFlag], edx
    mov dword ptr [_KeyPadActive], edx
    mov dword ptr [_Keyhead], edx
    xor eax, eax
    mov dword ptr [_Keytail], edx
    xor ah, dh
    mov byte ptr [_KB_LastScan], ah
    {noimm8s} mov ebx, 0x80
    {noimm8s} mov eax, OFFSET FLAT:_KB_KeyDown
    call memset_
    mov ecx, cs
    {noimm8s} mov eax, 9
    {noimm8s} mov ebx, OFFSET FLAT:KB_Isr_
    call _dos_getvect_
    mov dword ptr [_oldkeyboardisr], eax
    {noimm8s} mov eax, 0x8009
    mov word ptr [_oldkeyboardisr + 4], dx
    call _dos_setvect_
    {noimm8s} push OFFSET FLAT:__nullarea + 19392
    call printf_
    add esp, 4
keyboard_at_036e:
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
KB_Shutdown_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_KeyboardStarted], 0
    je keyboard_at_03e0
    {noimm8s} mov eax, 9
    mov cx, word ptr [_oldkeyboardisr + 4]
    mov ebx, dword ptr [_oldkeyboardisr]
    call _dos_setvect_
    xor ebx, ebx
    mov dword ptr [_KeyboardStarted], ebx
    mov dword ptr [_PauseCount], ebx
    mov dword ptr [_ExtendedKeyFlag], ebx
    mov dword ptr [_Keyhead], ebx
    mov dword ptr [_Keytail], ebx
    xor ah, ah
    mov byte ptr [_KB_LastScan], ah
    {noimm8s} mov ebx, 0x80
    {noimm8s} mov eax, OFFSET FLAT:_KB_KeyDown
    xor edx, edx
    call memset_
    {noimm8s} mov ebx, 0x41a
    {noimm8s} mov eax, 0x41c
    mov bx, word ptr [ebx]
    mov word ptr [eax], bx
keyboard_at_03e0:
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
