# Reconstructed netnow.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_hmiNETNOWInitSystem:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 8
    jmp netnow_at_0020
    {disp8} lea eax, [eax]
netnow_dispatch_0010:
    .long netnow_at_004b
netnow_dispatch_0014:
    .long netnow_at_00d5
netnow_dispatch_0018:
    .long netnow_at_00d3
netnow_dispatch_001c:
    .long netnow_at_00e1
netnow_at_0020:
    {noimm8s} push 0x4545
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiIPXInitSystem
    add esp, 8
    mov dword ptr [ebp - 4], eax
    cmp dword ptr [ebp - 4], 3
    {disp32} ja netnow_at_00ed
    mov eax, dword ptr [ebp - 4]
    shl eax, 2
    jmp dword ptr cs:[eax + netnow_dispatch_0010]
netnow_at_004b:
    {noimm8s} mov dword ptr [_wNETNOWType], 4
    {noimm8s} mov dword ptr [_pfnNETNOWSendData], OFFSET FLAT:_hmiIPXSendData
    {noimm8s} mov dword ptr [_pfnNETNOWGetData], OFFSET FLAT:_hmiIPXGetData
    {noimm8s} mov dword ptr [_pfnNETNOWGetConsoleNode], OFFSET FLAT:_hmiIPXGetConsoleNode
    {noimm8s} mov dword ptr [_pfnNETNOWGetActiveNodes], OFFSET FLAT:_hmiIPXGetActiveNodes
    {noimm8s} mov dword ptr [_pfnNETNOWUnInitSystem], OFFSET FLAT:_hmiIPXUnInitSystem
    {noimm8s} mov dword ptr [_pfnNETNOWPostListen], OFFSET FLAT:_hmiIPXPostListen
    {noimm8s} mov dword ptr [_pfnNETNOWSortNodes], OFFSET FLAT:_hmiIPXSortNodes
    {noimm8s} mov dword ptr [_pfnNETNOWAddNode], OFFSET FLAT:_hmiIPXAddNode
    {noimm8s} mov dword ptr [_pfnNETNOWGetNetworkAddr], OFFSET FLAT:_hmiIPXGetNetworkAddr
    {noimm8s} mov dword ptr [_pfnNETNOWGetHeader], OFFSET FLAT:_hmiIPXGetHeader
    {noimm8s} mov eax, OFFSET FLAT:_sNetworkAddr
    push eax
    call _hmiNETNOWGetNetworkAddr
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 8], 0
    {disp32} jmp netnow_at_01c3
netnow_at_00d3:
    jmp netnow_at_00ed
netnow_at_00d5:
    {noimm8s} mov dword ptr [ebp - 8], 3
    {disp32} jmp netnow_at_01c3
netnow_at_00e1:
    {noimm8s} mov dword ptr [ebp - 8], 2
    {disp32} jmp netnow_at_01c3
netnow_at_00ed:
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiNETBIOSInitSystem
    add esp, 4
    mov dword ptr [ebp - 4], eax
    cmp dword ptr [ebp - 4], 1
    jb netnow_at_011b
    cmp dword ptr [ebp - 4], 1
    {disp32} jbe netnow_at_01aa
    cmp dword ptr [ebp - 4], 3
    {disp32} je netnow_at_01b3
    {disp32} jmp netnow_at_01bc
netnow_at_011b:
    cmp dword ptr [ebp - 4], 0
    {disp32} jne netnow_at_01bc
    {noimm8s} mov dword ptr [_wNETNOWType], 5
    {noimm8s} mov dword ptr [_pfnNETNOWSendData], OFFSET FLAT:_hmiNETBIOSSendData
    {noimm8s} mov dword ptr [_pfnNETNOWGetData], OFFSET FLAT:_hmiNETBIOSGetData
    {noimm8s} mov dword ptr [_pfnNETNOWGetConsoleNode], OFFSET FLAT:_hmiNETBIOSGetConsoleNode
    {noimm8s} mov dword ptr [_pfnNETNOWGetActiveNodes], OFFSET FLAT:_hmiNETBIOSGetActiveNodes
    {noimm8s} mov dword ptr [_pfnNETNOWUnInitSystem], OFFSET FLAT:_hmiNETBIOSUnInitSystem
    {noimm8s} mov dword ptr [_pfnNETNOWPostListen], OFFSET FLAT:_hmiNETBIOSPostListen
    {noimm8s} mov dword ptr [_pfnNETNOWSortNodes], OFFSET FLAT:_hmiNETBIOSSortNodes
    {noimm8s} mov dword ptr [_pfnNETNOWAddNode], OFFSET FLAT:_hmiNETBIOSAddNode
    {noimm8s} mov dword ptr [_pfnNETNOWGetNetworkAddr], OFFSET FLAT:_hmiNETBIOSGetNetworkAddr
    {noimm8s} mov dword ptr [_pfnNETNOWGetHeader], OFFSET FLAT:_hmiNETBIOSGetHeader
    {noimm8s} mov eax, OFFSET FLAT:_sNetworkAddr
    push eax
    call _hmiNETNOWGetNetworkAddr
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 8], 0
    jmp netnow_at_01c3
netnow_at_01aa:
    {noimm8s} mov dword ptr [ebp - 8], 3
    jmp netnow_at_01c3
netnow_at_01b3:
    {noimm8s} mov dword ptr [ebp - 8], 2
    jmp netnow_at_01c3
netnow_at_01bc:
    {noimm8s} mov dword ptr [ebp - 8], 1
netnow_at_01c3:
    mov eax, dword ptr [ebp - 8]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWUnInitSystem:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    call dword ptr [_pfnNETNOWUnInitSystem]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWSendData:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [ebp + 0x20]
    push eax
    mov eax, dword ptr [ebp + 0x1c]
    push eax
    mov eax, dword ptr [ebp + 0x18]
    push eax
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call dword ptr [_pfnNETNOWSendData]
    add esp, 0x14
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWGetData:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [ebp + 0x1c]
    push eax
    mov eax, dword ptr [ebp + 0x18]
    push eax
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call dword ptr [_pfnNETNOWGetData]
    add esp, 0x10
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWGetConsoleNode:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    call dword ptr [_pfnNETNOWGetConsoleNode]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWGetActiveNodes:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    call dword ptr [_pfnNETNOWGetActiveNodes]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWFindNodes:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x78
netnow_at_0292:
    call _hmiNETNOWPostListen
    test eax, eax
    jne netnow_at_0292
    {noimm8s} mov dword ptr [ebp - 4], 2
    {noimm8s} mov dword ptr [ebp - 0xc], 1
    {noimm8s} mov dword ptr [ebp - 0x10], 0xffffffff
    {noimm8s} mov dword ptr [ebp - 0x38], 2
netnow_at_02b7:
    call kbhit_
    test eax, eax
    jne netnow_at_02c8
    mov eax, dword ptr [ebp - 0xc]
    cmp eax, dword ptr [ebp + 0x10]
    jb netnow_at_02cd
netnow_at_02c8:
    {disp32} jmp netnow_at_034d
netnow_at_02cd:
    xor eax, eax
    call time_
    mov dword ptr [ebp - 8], eax
    lea edx, [ebp - 0x78]
    lea eax, [ebp - 8]
    call _gmtime_
    mov eax, dword ptr [ebp - 0x78]
    cmp eax, dword ptr [ebp - 0x10]
    je netnow_at_0312
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24420
    call cputs_
    mov eax, dword ptr [ebp - 0x78]
    mov dword ptr [ebp - 0x10], eax
    push 0x11
    push 0x10
    {noimm8s} mov eax, OFFSET FLAT:_sNetworkAddr
    push eax
    push 0x18
    lea eax, [ebp - 0x3c]
    push eax
    call _hmiNETNOWSendData
    add esp, 0x14
netnow_at_0312:
    push 0x10
    lea eax, [ebp - 0x24]
    push eax
    push 0x18
    lea eax, [ebp - 0x54]
    push eax
    call _hmiNETNOWGetData
    add esp, 0x10
    test eax, eax
    je netnow_at_0348
    cmp dword ptr [ebp - 0x50], 2
    jne netnow_at_0346
    lea eax, [ebp - 0x24]
    push eax
    call _hmiNETNOWAddNode
    add esp, 4
    test eax, eax
    jne netnow_at_0346
    mov eax, dword ptr [ebp - 0xc]
    inc dword ptr [ebp - 0xc]
netnow_at_0346:
    jmp netnow_at_0312
netnow_at_0348:
    {disp32} jmp netnow_at_02b7
netnow_at_034d:
    mov eax, dword ptr [ebp - 0xc]
    cmp eax, dword ptr [ebp + 0x10]
    jne netnow_at_03a6
netnow_at_0355:
    xor eax, eax
    call time_
    mov dword ptr [ebp - 8], eax
    lea edx, [ebp - 0x78]
    lea eax, [ebp - 8]
    call _gmtime_
    mov eax, dword ptr [ebp - 0x78]
    cmp eax, dword ptr [ebp - 0x10]
    je netnow_at_03a0
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 24420
    call cputs_
    mov eax, dword ptr [ebp - 0x78]
    mov dword ptr [ebp - 0x10], eax
    push 0x11
    push 0x10
    {noimm8s} mov eax, OFFSET FLAT:_sNetworkAddr
    push eax
    push 0x18
    lea eax, [ebp - 0x3c]
    push eax
    call _hmiNETNOWSendData
    add esp, 0x14
    mov eax, dword ptr [ebp - 4]
    dec dword ptr [ebp - 4]
netnow_at_03a0:
    cmp dword ptr [ebp - 4], 0
    jne netnow_at_0355
netnow_at_03a6:
    call _hmiNETNOWSortNodes
    mov eax, dword ptr [ebp - 0xc]
    cmp eax, dword ptr [ebp + 0x10]
    jne netnow_at_03bc
    {noimm8s} mov dword ptr [ebp - 0x14], 1
    jmp netnow_at_03c3
netnow_at_03bc:
    {noimm8s} mov dword ptr [ebp - 0x14], 0
netnow_at_03c3:
    mov eax, dword ptr [ebp - 0x14]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWAddNode:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call dword ptr [_pfnNETNOWAddNode]
    add esp, 4
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWSortNodes:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0
    call dword ptr [_pfnNETNOWSortNodes]
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWPostListen:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    call dword ptr [_pfnNETNOWPostListen]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWGetNetworkAddr:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call dword ptr [_pfnNETNOWGetNetworkAddr]
    add esp, 4
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWAllocateRealMem:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x34
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x18]
    call memset_
    {noimm8s} mov word ptr [ebp - 0x34], 0x100
    mov eax, dword ptr [ebp + 0x10]
    shr eax, 4
    inc eax
    mov word ptr [ebp - 0x30], ax
    lea eax, [ebp - 0x18]
    push eax
    lea eax, [ebp - 0x34]
    push eax
    lea eax, [ebp - 0x34]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
    xor eax, eax
    mov ax, word ptr [ebp - 0x34]
    mov edx, dword ptr [ebp + 0x18]
    mov dword ptr [edx], eax
    xor edx, edx
    mov dx, word ptr [ebp - 0x34]
    mov eax, dword ptr [ebp + 0x14]
    shl edx, 4
    mov dword ptr [eax], edx
    {noimm8s} mov dword ptr [ebp - 0xc], 1
    mov eax, dword ptr [ebp - 0xc]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWGetNetworkType:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [_wNETNOWType]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWGetBlock:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0
    mov ebx, dword ptr [ebp + 0x18]
    mov edx, dword ptr [ebp + 0x10]
    mov eax, dword ptr [ebp + 0x14]
    call memcpy_
    call _hmiNETNOWPostListen
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETNOWGetHeader:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [ebp + 0x18]
    push eax
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call dword ptr [_pfnNETNOWGetHeader]
    add esp, 0xc
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
ps_module_end:
