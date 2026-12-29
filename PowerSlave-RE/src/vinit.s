# Reconstructed vinit.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
hmiVCHATInit_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0xb0
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24648
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIOpen
    add esp, 8
    test eax, eax
    jne vinit_at_0033
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_0033:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24659
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINILocateSection
    add esp, 8
    test eax, eax
    jne vinit_at_0067
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_0067:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24666
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetQuery
    add esp, 8
    mov dword ptr [_wNETDebugFlag], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24676
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetQuery
    add esp, 8
    mov dword ptr [_wNETAutoDetectFlag], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24687
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetQuery
    add esp, 8
    mov dword ptr [_wNETAutoSettingsFlag], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24700
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetQuery
    add esp, 8
    mov dword ptr [_wNETQuietFlag], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24706
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetQuery
    add esp, 8
    mov dword ptr [_wNETInfoFlag], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24714
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetQuery
    add esp, 8
    mov dword ptr [_wNETASyncFlag], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24720
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetQuery
    add esp, 8
    mov dword ptr [_wNETRecordEnableFlag], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24733
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINILocateSection
    add esp, 8
    test eax, eax
    jne vinit_at_0151
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_0151:
    {noimm8s} mov eax, OFFSET FLAT:_wNETSocket
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24741
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_018b
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_018b:
    {noimm8s} mov eax, OFFSET FLAT:_wNETNodes
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24748
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_01c5
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_01c5:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24754
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINILocateSection
    add esp, 8
    test eax, eax
    jne vinit_at_01f9
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_01f9:
    {noimm8s} mov eax, OFFSET FLAT:_wNETDMABufferSize
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24764
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_0233
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_0233:
    {noimm8s} mov eax, OFFSET FLAT:_wNETTimerRate
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24774
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_026d
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_026d:
    {noimm8s} mov eax, OFFSET FLAT:_wNETSampleRate
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24784
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_02a7
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_02a7:
    {noimm8s} mov eax, OFFSET FLAT:_wNETVoiceBufferSize
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24795
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_02e1
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_02e1:
    {noimm8s} mov eax, OFFSET FLAT:_wNETVoiceBuffers
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24803
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_031b
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_031b:
    {noimm8s} mov eax, OFFSET FLAT:_wNETRecordBufferSize
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24812
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_0355
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_0355:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24820
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINILocateSection
    add esp, 8
    test eax, eax
    jne vinit_at_0389
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_0389:
    {noimm8s} mov eax, OFFSET FLAT:_wNETPlayDeviceID
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24828
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_03c3
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_03c3:
    {noimm8s} mov eax, OFFSET FLAT:_sNETPlaySettings
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24837
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_03fd
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_03fd:
    {noimm8s} mov eax, OFFSET FLAT:_sNETPlaySettings + 4
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24848
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_0437
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_0437:
    {noimm8s} mov eax, OFFSET FLAT:_sNETPlaySettings + 8
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24858
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_0471
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_0471:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24868
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINILocateSection
    add esp, 8
    test eax, eax
    jne vinit_at_04a5
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_04a5:
    {noimm8s} mov eax, OFFSET FLAT:_wNETRecordDeviceID
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24828
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_04df
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_04df:
    {noimm8s} mov eax, OFFSET FLAT:_sNETRecordSettings
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24837
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_0519
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {disp32} jmp vinit_at_059d
vinit_at_0519:
    {noimm8s} mov eax, OFFSET FLAT:_sNETRecordSettings + 4
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24848
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_0550
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp vinit_at_059d
vinit_at_0550:
    {noimm8s} mov eax, OFFSET FLAT:_sNETRecordSettings + 8
    push eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24858
    push eax
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIGetItemDecimal
    add esp, 0xc
    test eax, eax
    jne vinit_at_0587
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp vinit_at_059d
vinit_at_0587:
    lea eax, [ebp - 0xb0]
    push eax
    call _hmiINIClose
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 1
vinit_at_059d:
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
