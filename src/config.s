# Reconstructed config.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
ShutDown_:
    {disp32} jmp KB_Shutdown_
SetupGameButtons_:
    push edx
    xor edx, edx
    xor eax, eax
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 1
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 2
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 3
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 4
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 5
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 6
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 8
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 9
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0xa
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0xb
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0xf
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x10
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0xc
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0xd
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0xe
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 7
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x11
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x12
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x13
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x14
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x15
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x16
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x17
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x18
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x1a
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x1b
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x1e
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x1f
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x20
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x21
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x1c
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x1d
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x23
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x24
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x19
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x22
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x25
    xor edx, edx
    call CONTROL_DefineFlag_
    {noimm8s} mov eax, 0x26
    xor edx, edx
    call CONTROL_DefineFlag_
    pop edx
    ret
CONFIG_GetSetupFilename_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} sub esp, 0x88
    {noimm8s} mov edi, OFFSET FLAT:_setupfilename
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 5281
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    {noimm8s} mov edi, OFFSET FLAT:_setupfilename
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    {noimm8s} add ecx, OFFSET FLAT:_setupfilename
    lea esi, [ecx - 1]
config_at_020a:
    movsx eax, byte ptr [esi]
    cmp eax, 0x2e
    je config_at_0215
    dec esi
    jmp config_at_020a
config_at_0215:
    lea edi, [esp + 0x7d]
    lea ebx, [esp + 0x50]
    push edi
config_at_021e:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je config_at_0236
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne config_at_021e
config_at_0236:
    pop edi
    mov ah, 0x2a
    xor edx, edx
    mov byte ptr [esp + 0x7c], ah
    lea eax, [esp + 0x7c]
    xor ecx, ecx
    call _dos_findfirst_
    test eax, eax
    je config_at_0261
    {noimm8s} mov edi, OFFSET FLAT:_setupfilename
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 5281
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    {disp32} jmp config_at_03ae
config_at_0261:
    xor edx, edx
config_at_0263:
    {noimm8s} mov eax, 0x80
    lea esi, [esp + 0x6e]
    add edx, 4
    call SafeMalloc_
    mov edi, eax
    mov dword ptr [esp + edx - 4], eax
    push edi
config_at_027b:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je config_at_0293
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne config_at_027b
config_at_0293:
    pop edi
    lea eax, [esp + 0x50]
    inc ecx
    call _dos_findnext_
    test eax, eax
    je config_at_0263
    {noimm8s} mov edi, OFFSET FLAT:_setupfilename
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 5281
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    cmp ecx, 1
    {disp32} jle config_at_0398
    {noimm8s} push OFFSET FLAT:__nullarea + 5291
    call printf_
    add esp, 4
    {noimm8s} push OFFSET FLAT:__nullarea + 5334
    call printf_
    add esp, 4
    {noimm8s} push OFFSET FLAT:__nullarea + 5377
    call printf_
    add esp, 4
    {noimm8s} push OFFSET FLAT:__nullarea + 5418
    call printf_
    add esp, 4
    {noimm8s} push OFFSET FLAT:__nullarea + 5455
    call printf_
    add esp, 4
    {noimm8s} push OFFSET FLAT:__nullarea + 5479
    {noimm8s} mov esi, 0x61
    call printf_
    add esp, 4
    mov edi, ecx
    xor edx, edx
    {noimm8s} push OFFSET FLAT:__nullarea + 5526
    shl edi, 2
    call printf_
    add esp, 4
    jmp config_at_0338
config_at_0322:
    mov ebx, dword ptr [esp + edx]
    push ebx
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 5555
    add edx, 4
    call printf_
    inc esi
    add esp, 0xc
config_at_0338:
    cmp edx, edi
    jl config_at_0322
    call KB_FlushKeyboardQueue_
    call KB_ClearKeysDown_
    call clock_
    lea esi, [eax + 0x3e8]
config_at_0351:
    call clock_
    cmp eax, esi
    jae config_at_0398
    call KB_KeyWaiting_
    test eax, eax
    je config_at_0351
    call KB_Getch_
    movsx edx, al
    sub edx, 0x61
    test edx, edx
    jl config_at_0351
    cmp edx, ecx
    jge config_at_0351
    {noimm8s} mov edi, OFFSET FLAT:_setupfilename
    mov esi, dword ptr [esp + edx*4]
    push edi
config_at_037f:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je config_at_0397
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne config_at_037f
config_at_0397:
    pop edi
config_at_0398:
    shl ecx, 2
    xor edx, edx
    jmp config_at_03aa
config_at_039f:
    mov eax, dword ptr [esp + edx]
    call SafeFree_
    add edx, 4
config_at_03aa:
    cmp edx, ecx
    jl config_at_039f
config_at_03ae:
    {noimm8s} add esp, 0x88
config_at_03b4:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
CONFIG_FunctionNameToNum_:
    push ebx
    push ecx
    push edx
    push esi
    mov ecx, eax
    xor esi, esi
    xor ebx, ebx
config_at_03c4:
    mov eax, ecx
    mov edx, dword ptr [ebx + _gamefunctions]
    call _stricmp_
    test eax, eax
    jne config_at_03dc
    mov eax, esi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
config_at_03dc:
    add ebx, 4
    inc esi
    {noimm8s} cmp ebx, 0x9c
    jl config_at_03c4
    {noimm8s} mov eax, 0xffffffff
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
CONFIG_FunctionNumToName_:
    cmp eax, 0x27
    jge config_at_03ff
    mov eax, dword ptr [eax*4 + _gamefunctions]
    ret
config_at_03ff:
    xor eax, eax
    ret
CONFIG_SetMouseDefaults_:
    push ebx
    push ecx
    push edx
    push esi
    xor ecx, ecx
    xor esi, esi
config_at_040a:
    mov eax, dword ptr [esi + _mousedefaults]
    call CONFIG_FunctionNameToNum_
    cmp eax, -1
    je config_at_0423
    mov edx, ecx
    xor ebx, ebx
    call CONTROL_MapButton_
config_at_0423:
    mov eax, dword ptr [esi + _mouseclickeddefaults]
    call CONFIG_FunctionNameToNum_
    cmp eax, -1
    je config_at_043f
    {noimm8s} mov ebx, 1
    mov edx, ecx
    call CONTROL_MapButton_
config_at_043f:
    inc ecx
    add esi, 4
    cmp ecx, 3
    jl config_at_040a
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
CONFIG_SetJoystickDefaults_:
    push ebx
    push ecx
    push edx
    push esi
    xor ecx, ecx
    xor esi, esi
config_at_0455:
    mov eax, dword ptr [esi + _joystickdefaults]
    call CONFIG_FunctionNameToNum_
    cmp eax, -1
    je config_at_046e
    mov edx, ecx
    xor ebx, ebx
    call CONTROL_MapButton_
config_at_046e:
    mov eax, dword ptr [esi + _joystickclickeddefaults]
    call CONFIG_FunctionNameToNum_
    cmp eax, -1
    je config_at_048a
    {noimm8s} mov ebx, 1
    mov edx, ecx
    call CONTROL_MapButton_
config_at_048a:
    inc ecx
    add esi, 4
    cmp ecx, 4
    jl config_at_0455
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
CONFIG_SetDefaultKeys_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 4
    xor ecx, ecx
config_at_04a1:
    mov eax, dword ptr [ecx + _keydefaults]
    call CONFIG_FunctionNameToNum_
    xor bl, bl
    mov esi, eax
    mov eax, dword ptr [ecx + _keydefaults + 4]
    mov byte ptr [esp], bl
    mov bh, byte ptr [eax]
    mov edx, dword ptr [ecx + _keydefaults + 8]
    test bh, bh
    je config_at_04cd
    call KB_StringToScanCode_
    mov byte ptr [esp], al
config_at_04cd:
    cmp byte ptr [edx], 0
    je config_at_04db
    mov eax, edx
    call KB_StringToScanCode_
    mov bl, al
config_at_04db:
    {noimm8s} and ebx, 0xff
    xor edx, edx
    mov eax, esi
    mov dl, byte ptr [esp]
    add ecx, 0xc
    call CONTROL_MapKey_
    {noimm8s} cmp ecx, 0x1d4
    jne config_at_04a1
    add esp, 4
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
CONFIG_SetDefaults_:
    push ecx
    push edx
    push esi
    push edi
    call CONTROL_ClearAssignments_
    call CONFIG_SetMouseDefaults_
    call CONFIG_SetDefaultKeys_
    {noimm8s} mov edx, 0x80
    {noimm8s} mov esi, 1
    {noimm8s} mov edi, 8
    xor ecx, ecx
    mov dword ptr [_FXVolume], edx
    mov dword ptr [_MusicVolume], edx
    mov dword ptr [_ReverseStereo], ecx
    mov dword ptr [_ControllerType], esi
    mov dword ptr [_lMouseSens], edi
    pop edi
    pop esi
    pop edx
    pop ecx
    ret
CONFIG_ReadKeys_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0xa0
    call CONFIG_SetDefaultKeys_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5563
    call NumberOfScriptEntries_
    xor esi, esi
    mov ebp, eax
    {disp32} jmp config_at_05f7
config_at_056b:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5563
    mov edx, esi
    call ScriptEntry_
    call CONFIG_FunctionNameToNum_
    mov edi, eax
    cmp eax, -1
    je config_at_05f6
    {noimm8s} mov ebx, 0x50
    mov eax, esp
    xor edx, edx
    call memset_
    {noimm8s} mov ebx, 0x50
    lea eax, [esp + 0x50]
    xor edx, edx
    lea ecx, [esp + 0x50]
    call memset_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5563
    mov edx, esi
    mov ebx, esp
    call ScriptEntry_
    mov edx, eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5563
    call ReadScriptDoubleString_
    xor dl, dl
    mov ah, byte ptr [esp]
    xor dh, dh
    test ah, ah
    je config_at_05d3
    mov eax, esp
    call KB_StringToScanCode_
    mov dl, al
config_at_05d3:
    cmp byte ptr [esp + 0x50], 0
    je config_at_05e5
    lea eax, [esp + 0x50]
    call KB_StringToScanCode_
    mov dh, al
config_at_05e5:
    xor ebx, ebx
    mov bl, dh
    {noimm8s} and edx, 0xff
    mov eax, edi
    call CONTROL_MapKey_
config_at_05f6:
    inc esi
config_at_05f7:
    cmp esi, ebp
    {disp32} jl config_at_056b
    {noimm8s} add esp, 0xa0
    pop ebp
    {disp32} jmp config_at_03b4
CONFIG_ReadButtons_:
    push ebx
    push ecx
    push edx
    {noimm8s} sub esp, 0xa0
    cmp dword ptr [_ControllerType], 1
    {disp32} jne config_at_06c1
    call CONFIG_SetJoystickDefaults_
    xor ecx, ecx
config_at_0628:
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 5578
    lea eax, [esp + 0x58]
    push eax
    {noimm8s} mov ebx, 0x50
    call sprintf_
    add esp, 0xc
    xor edx, edx
    mov eax, esp
    call memset_
    mov ebx, esp
    lea edx, [esp + 0x50]
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5593
    call ReadScriptString_
    mov eax, esp
    call CONFIG_FunctionNameToNum_
    cmp eax, -1
    je config_at_066e
    mov edx, ecx
    xor ebx, ebx
    call CONTROL_MapButton_
config_at_066e:
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 5602
    lea eax, [esp + 0x58]
    push eax
    {noimm8s} mov ebx, 0x50
    call sprintf_
    add esp, 0xc
    xor edx, edx
    mov eax, esp
    call memset_
    mov ebx, esp
    lea edx, [esp + 0x50]
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5593
    call ReadScriptString_
    mov eax, esp
    call CONFIG_FunctionNameToNum_
    cmp eax, -1
    je config_at_06b7
    {noimm8s} mov ebx, 1
    mov edx, ecx
    call CONTROL_MapButton_
config_at_06b7:
    inc ecx
    cmp ecx, 3
    {disp32} jl config_at_0628
config_at_06c1:
    cmp dword ptr [_ControllerType], 2
    {disp32} jne config_at_076e
    call CONFIG_SetJoystickDefaults_
    xor ecx, ecx
config_at_06d5:
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 5624
    lea eax, [esp + 0x58]
    push eax
    {noimm8s} mov ebx, 0x50
    call sprintf_
    add esp, 0xc
    xor edx, edx
    mov eax, esp
    call memset_
    mov ebx, esp
    lea edx, [esp + 0x50]
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5593
    call ReadScriptString_
    mov eax, esp
    call CONFIG_FunctionNameToNum_
    cmp eax, -1
    je config_at_071b
    mov edx, ecx
    xor ebx, ebx
    call CONTROL_MapButton_
config_at_071b:
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 5642
    lea eax, [esp + 0x58]
    push eax
    {noimm8s} mov ebx, 0x50
    call sprintf_
    add esp, 0xc
    xor edx, edx
    mov eax, esp
    call memset_
    mov ebx, esp
    lea edx, [esp + 0x50]
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5593
    call ReadScriptString_
    mov eax, esp
    call CONFIG_FunctionNameToNum_
    cmp eax, -1
    je config_at_0764
    {noimm8s} mov ebx, 1
    mov edx, ecx
    call CONTROL_MapButton_
config_at_0764:
    inc ecx
    cmp ecx, 4
    {disp32} jl config_at_06d5
config_at_076e:
    {noimm8s} add esp, 0xa0
    pop edx
    pop ecx
    pop ebx
    ret
CONFIG_ReadSetup_:
    push ebx
    push ecx
    push edx
    sub esp, 4
    call CONFIG_SetDefaults_
    {noimm8s} mov eax, OFFSET FLAT:_setupfilename
    call SafeFileExists_
    test eax, eax
    {disp32} je config_at_0a37
    {noimm8s} mov eax, OFFSET FLAT:_setupfilename
    xor edx, edx
    {noimm8s} mov ebx, OFFSET FLAT:_FXDevice
    call LoadScript_
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5667
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_MusicDevice
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5688
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_FXVolume
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5700
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_MusicVolume
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5709
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_NumVoices
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5721
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_NumChannels
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5731
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_NumBits
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5743
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_MixRate
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5751
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_MidiPort
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5759
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5768
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5783
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5795
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5812
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5824
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5837
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_ReverseStereo
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5848
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5676
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_ControllerType
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5862
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5593
    call ReadScriptNumber_
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5877
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5889
    call ReadScriptNumber_
    {noimm8s} cmp dword ptr [esp], 0x280
    jne config_at_0902
    call SetHiRes_
config_at_0902:
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5902
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5910
    call ReadScriptNumber_
    mov eax, dword ptr [esp]
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5921
    mov word ptr [_nCommPort], ax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5910
    call ReadScriptNumber_
    mov eax, dword ptr [esp]
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5931
    mov dword ptr [_nBaud], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5910
    call ReadScriptNumber_
    mov word ptr [_nIRQ], ax
    test ax, ax
    je config_at_097b
    mov ax, word ptr [_nCommPort]
    {noimm8s} cmp ax, 1
    jb config_at_0970
    jbe config_at_0965
    {noimm8s} cmp ax, 3
    jne config_at_0970
config_at_0965:
    {noimm8s} mov word ptr [_nIRQ], 4
    jmp config_at_0984
config_at_0970:
    {noimm8s} mov word ptr [_nIRQ], 3
    jmp config_at_0984
config_at_097b:
    mov eax, dword ptr [esp]
    mov word ptr [_nIRQ], ax
config_at_0984:
    {noimm8s} mov ebx, OFFSET FLAT:_szPhoneNumber
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5941
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5910
    call ReadScriptString_
    {noimm8s} mov ebx, OFFSET FLAT:_init_string
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5953
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5910
    call ReadScriptString_
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5964
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5910
    call ReadScriptNumber_
    mov eax, dword ptr [esp]
    {noimm8s} mov ebx, 0xffffffff
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5978
    mov word ptr [_nCfgNetPlayers], ax
    mov dword ptr [_nStartLevel], ebx
    {noimm8s} mov ebx, OFFSET FLAT:_nStartLevel
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5910
    call ReadScriptNumber_
    {noimm8s} mov ebx, OFFSET FLAT:_nTimeLimit
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5989
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5910
    call ReadScriptNumber_
    mov ebx, esp
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 5999
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 5910
    call ReadScriptNumber_
    mov eax, dword ptr [esp]
    mov ecx, dword ptr [esp]
    mov word ptr [_nConnectType], ax
    {noimm8s} cmp ecx, 0x280
    jne config_at_0a23
    call SetHiRes_
config_at_0a23:
    call CONTROL_ClearAssignments_
    call CONFIG_ReadKeys_
    call CONFIG_ReadButtons_
    call FreeScript_
config_at_0a37:
    add esp, 4
    pop edx
    pop ecx
    pop ebx
    ret
GetTime_:
    push edx
    mov eax, dword ptr [_timert]
    lea edx, [eax + 1]
    mov dword ptr [_timert], edx
    pop edx
    ret
SetupInput_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x5dc
    xor eax, eax
    {noimm8s} mov edx, OFFSET FLAT:GetTime_
    mov al, byte ptr [_ControllerType]
    call CONTROL_Startup_
    call SetupGameButtons_
    pop edx
    pop ebx
    ret
LoadConfig_:
    push edx
    call CONFIG_GetSetupFilename_
    call CONFIG_ReadSetup_
    xor edx, edx
    mov ah, 1
    mov word ptr [_Joy_x], dx
    mov word ptr [_Joy_y], dx
    mov byte ptr [_Joy_xs], ah
    mov dh, 2
    mov byte ptr [_Joy_ys], ah
    mov byte ptr [_Joy_xb], dh
    mov byte ptr [_Joy_yb], dh
    pop edx
    ret
ps_module_end:
