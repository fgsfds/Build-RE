# Reconstructed netbios.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_hmiNETBIOSInitSystem:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x54
    {noimm8s} mov dword ptr [_wActiveNodes], 0
    {noimm8s} mov eax, OFFSET FLAT:_wSendSegment
    push eax
    {noimm8s} mov eax, OFFSET FLAT:_pSendPacketPtr
    push eax
    {noimm8s} push 0x3600
    call _hmiNETNOWAllocateRealMem
    add esp, 0xc
    test eax, eax
    jne netbios_at_003e
    {noimm8s} mov dword ptr [ebp - 0x1c], 1
    {disp32} jmp netbios_at_024b
netbios_at_003e:
    {noimm8s} mov eax, OFFSET FLAT:_wListenSegment
    push eax
    {noimm8s} mov eax, OFFSET FLAT:_pListenPacketPtr
    push eax
    {noimm8s} push 0x3600
    call _hmiNETNOWAllocateRealMem
    add esp, 0xc
    test eax, eax
    jne netbios_at_0067
    {noimm8s} mov dword ptr [ebp - 0x1c], 1
    {disp32} jmp netbios_at_024b
netbios_at_0067:
    {noimm8s} mov dword ptr [_wSendSequence], 0
    mov eax, dword ptr [ebp + 0x10]
    mov dword ptr [_wMaxNodes], eax
    mov eax, dword ptr [_pSendPacketPtr]
    mov dword ptr [_pSendPacket], eax
    mov eax, dword ptr [_pListenPacketPtr]
    mov dword ptr [_pListenPacket], eax
    call _hmiNETBIOSInstalled
    test eax, eax
    jne netbios_at_00a2
    {noimm8s} mov dword ptr [ebp - 0x1c], 2
    {disp32} jmp netbios_at_024b
netbios_at_00a2:
    xor eax, eax
    call time_
    mov dword ptr [ebp - 0x18], eax
    lea edx, [ebp - 0x54]
    lea eax, [ebp - 0x18]
    call _gmtime_
    {noimm8s} mov dword ptr [ebp - 0x14], 0
    {noimm8s} mov ebx, 0x10
    lea edx, [ebp - 0x30]
    mov eax, dword ptr [ebp - 0x4c]
    call _itoa_
    lea eax, [ebp - 0x30]
    call strlen_
    add dword ptr [ebp - 0x14], eax
    {noimm8s} mov ebx, 0x10
    lea edx, [ebp - 0x30]
    add edx, dword ptr [ebp - 0x14]
    mov eax, dword ptr [ebp - 0x50]
    call _itoa_
    mov eax, dword ptr [ebp - 0x14]
    mov al, byte ptr [eax + ebp - 0x30]
    {noimm8s} and eax, 0xff
    call strlen_
    add dword ptr [ebp - 0x14], eax
    {noimm8s} mov ebx, 0x10
    lea edx, [ebp - 0x30]
    add edx, dword ptr [ebp - 0x14]
    mov eax, dword ptr [ebp - 0x54]
    call _itoa_
    lea eax, [ebp - 0x30]
    push eax
    call _hmiNETBIOSAddName
    add esp, 4
    test eax, eax
    jne netbios_at_012f
    {noimm8s} mov dword ptr [ebp - 0x1c], 3
    {disp32} jmp netbios_at_024b
netbios_at_012f:
    call _hmiNETBIOSGetAdapterStatus
    lea eax, [ebp - 0x30]
    push eax
    call _hmiNETBIOSDeleteName
    add esp, 4
    test eax, eax
    jne netbios_at_0150
    {noimm8s} mov dword ptr [ebp - 0x1c], 3
    {disp32} jmp netbios_at_024b
netbios_at_0150:
    {noimm8s} mov ebx, 0x10
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr
    {noimm8s} mov eax, OFFSET FLAT:_sNetNOWAddr
    call memcpy_
    {noimm8s} mov eax, OFFSET FLAT:_sNetNOWAddr
    push eax
    call _hmiNETBIOSAddNode
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 0
    {noimm8s} mov dword ptr [ebp - 8], 0
    {noimm8s} mov dword ptr [ebp - 0x14], 0
netbios_at_0187:
    cmp dword ptr [ebp - 0x14], 0x18
    jb netbios_at_0197
    jmp netbios_at_01c9
netbios_at_018f:
    mov eax, dword ptr [ebp - 0x14]
    inc dword ptr [ebp - 0x14]
    jmp netbios_at_0187
netbios_at_0197:
    imul eax, dword ptr [ebp - 0x14], 0x4e
    {noimm8s} mov word ptr [eax + _pSendElements], 0
    imul edx, dword ptr [ebp - 0x14], 0x4e
    mov eax, dword ptr [ebp - 4]
    mov word ptr [edx + _pSendElements + 2], ax
    imul eax, dword ptr [ebp - 0x14], 0x4e
    {noimm8s} mov dword ptr [eax + _pSendElements + 68], 0
    {noimm8s} add dword ptr [ebp - 4], 0x240
    jmp netbios_at_018f
netbios_at_01c9:
    {noimm8s} mov dword ptr [ebp - 0x14], 0
netbios_at_01d0:
    cmp dword ptr [ebp - 0x14], 0x18
    jb netbios_at_01e0
    jmp netbios_at_0230
netbios_at_01d8:
    mov eax, dword ptr [ebp - 0x14]
    inc dword ptr [ebp - 0x14]
    jmp netbios_at_01d0
netbios_at_01e0:
    imul eax, dword ptr [ebp - 0x14], 0x4e
    {noimm8s} mov word ptr [eax + _pListenElements], 0
    imul edx, dword ptr [ebp - 0x14], 0x4e
    mov eax, dword ptr [ebp - 8]
    mov word ptr [edx + _pListenElements + 2], ax
    imul eax, dword ptr [ebp - 0x14], 0x4e
    {noimm8s} mov dword ptr [eax + _pListenElements + 68], 0
    cmp dword ptr [ebp - 0x14], 0xc
    jae netbios_at_021c
    imul eax, dword ptr [ebp - 0x14], 0x4e
    mov byte ptr [eax + _pListenElements + 4], 0xa1
    jmp netbios_at_0227
netbios_at_021c:
    imul eax, dword ptr [ebp - 0x14], 0x4e
    mov byte ptr [eax + _pListenElements + 4], 0xa3
netbios_at_0227:
    {noimm8s} add dword ptr [ebp - 8], 0x240
    jmp netbios_at_01d8
netbios_at_0230:
    {noimm8s} mov ebx, 6
    {noimm8s} mov edx, 0xff
    {noimm8s} mov eax, OFFSET FLAT:_sNodes + 272
    call memset_
    {noimm8s} mov dword ptr [ebp - 0x1c], 0
netbios_at_024b:
    mov eax, dword ptr [ebp - 0x1c]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSUnInitSystem:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    call _hmiNETBIOSCancelAll
    mov eax, dword ptr [_pListenPacketPtr]
    mov dword ptr [_pListenPacket], eax
    {noimm8s} mov word ptr [_wNCBOffset], 0
    {noimm8s} mov eax, OFFSET FLAT:_sNetworkAddr
    push eax
    call _hmiNETBIOSDeleteName
    add esp, 4
    test eax, eax
    jne netbios_at_0292
    {noimm8s} mov dword ptr [ebp - 4], 3
    jmp netbios_at_0299
netbios_at_0292:
    {noimm8s} mov dword ptr [ebp - 4], 1
netbios_at_0299:
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSGetActiveNodes:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [_wActiveNodes]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSGetConsoleNode:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [_wConsoleNode]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSSortNodes:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x18
netbios_at_02e5:
    {noimm8s} mov dword ptr [ebp - 8], 0
    {noimm8s} mov dword ptr [ebp - 4], 0
netbios_at_02f3:
    mov eax, dword ptr [_wActiveNodes]
    dec eax
    cmp eax, dword ptr [ebp - 4]
    ja netbios_at_030b
    {disp32} jmp netbios_at_03a0
netbios_at_0303:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp netbios_at_02f3
netbios_at_030b:
    {noimm8s} mov ebx, 0x10
    mov eax, dword ptr [ebp - 4]
    shl eax, 4
    add eax, 0x10
    {noimm8s} mov edx, OFFSET FLAT:_sNodes
    add edx, eax
    mov eax, dword ptr [ebp - 4]
    shl eax, 4
    {noimm8s} mov ecx, OFFSET FLAT:_sNodes
    add eax, ecx
    call memcmp_
    test eax, eax
    jge netbios_at_039b
    {noimm8s} mov dword ptr [ebp - 8], 1
    {noimm8s} mov ebx, 0x10
    mov edx, dword ptr [ebp - 4]
    shl edx, 4
    {noimm8s} mov eax, OFFSET FLAT:_sNodes
    add edx, eax
    lea eax, [ebp - 0x18]
    call memcpy_
    {noimm8s} mov ebx, 0x10
    mov eax, dword ptr [ebp - 4]
    shl eax, 4
    add eax, 0x10
    {noimm8s} mov edx, OFFSET FLAT:_sNodes
    add edx, eax
    mov eax, dword ptr [ebp - 4]
    shl eax, 4
    {noimm8s} mov ecx, OFFSET FLAT:_sNodes
    add eax, ecx
    call memcpy_
    {noimm8s} mov ebx, 0x10
    lea edx, [ebp - 0x18]
    mov eax, dword ptr [ebp - 4]
    shl eax, 4
    add eax, 0x10
    {noimm8s} mov ecx, OFFSET FLAT:_sNodes
    add eax, ecx
    call memcpy_
netbios_at_039b:
    {disp32} jmp netbios_at_0303
netbios_at_03a0:
    cmp dword ptr [ebp - 8], 0
    {disp32} jne netbios_at_02e5
    {noimm8s} mov dword ptr [ebp - 4], 0
netbios_at_03b1:
    mov eax, dword ptr [ebp - 4]
    cmp eax, dword ptr [_wActiveNodes]
    jb netbios_at_03c6
    jmp netbios_at_03f0
netbios_at_03be:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp netbios_at_03b1
netbios_at_03c6:
    {noimm8s} mov ebx, 0x10
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr
    mov eax, dword ptr [ebp - 4]
    shl eax, 4
    {noimm8s} mov ecx, OFFSET FLAT:_sNodes
    add eax, ecx
    call memcmp_
    test eax, eax
    jne netbios_at_03ee
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [_wConsoleNode], eax
netbios_at_03ee:
    jmp netbios_at_03be
netbios_at_03f0:
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSGetNetworkAddr:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    {noimm8s} mov ebx, 0x10
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr
    mov eax, dword ptr [ebp + 0x10]
    call memcpy_
    {noimm8s} mov dword ptr [ebp - 4], 1
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSAddNode:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 8
    cmp dword ptr [_wActiveNodes], 0
    jne netbios_at_045b
    {noimm8s} mov ebx, 0x10
    mov edx, dword ptr [ebp + 0x10]
    {noimm8s} mov eax, OFFSET FLAT:_sNodes
    call memcpy_
    inc dword ptr [_wActiveNodes]
    {noimm8s} mov dword ptr [ebp - 8], 0
    {disp32} jmp netbios_at_04e3
netbios_at_045b:
    mov eax, dword ptr [_wActiveNodes]
    cmp eax, dword ptr [_wMaxNodes]
    jne netbios_at_0474
    {noimm8s} mov dword ptr [ebp - 8], 2
    {disp32} jmp netbios_at_04e3
netbios_at_0474:
    {noimm8s} mov dword ptr [ebp - 4], 0
netbios_at_047b:
    mov eax, dword ptr [ebp - 4]
    cmp eax, dword ptr [_wActiveNodes]
    jb netbios_at_0490
    jmp netbios_at_04b9
netbios_at_0488:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp netbios_at_047b
netbios_at_0490:
    {noimm8s} mov ebx, 0x10
    mov edx, dword ptr [ebp + 0x10]
    mov ecx, dword ptr [ebp - 4]
    shl ecx, 4
    {noimm8s} mov eax, OFFSET FLAT:_sNodes
    add eax, ecx
    call memcmp_
    test eax, eax
    jne netbios_at_04b7
    {noimm8s} mov dword ptr [ebp - 8], 1
    jmp netbios_at_04e3
netbios_at_04b7:
    jmp netbios_at_0488
netbios_at_04b9:
    {noimm8s} mov ebx, 0x10
    mov edx, dword ptr [ebp + 0x10]
    mov ecx, dword ptr [_wActiveNodes]
    shl ecx, 4
    {noimm8s} mov eax, OFFSET FLAT:_sNodes
    add eax, ecx
    call memcpy_
    inc dword ptr [_wActiveNodes]
    {noimm8s} mov dword ptr [ebp - 8], 0
netbios_at_04e3:
    mov eax, dword ptr [ebp - 8]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSInstalled:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x70
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x14]
    call memset_
    {noimm8s} mov ebx, 0x40
    xor edx, edx
    lea eax, [ebp - 0x70]
    call memset_
    mov byte ptr [ebp - 0x70], 0x7f
    mov byte ptr [ebp - 0x3f], 0xff
    {noimm8s} mov ebx, 0x40
    lea edx, [ebp - 0x70]
    mov eax, dword ptr [_pListenPacket]
    call memcpy_
    mov eax, dword ptr [_pListenPacket]
    mov dword ptr [ebp - 8], eax
    mov ax, word ptr [_wListenSegment]
    mov word ptr [_sRMIRegs + 34], ax
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 0
    {noimm8s} mov dword ptr [_sRMIRegs + 28], 0x100
    {noimm8s} mov word ptr [ebp - 0x30], 0x300
    {noimm8s} mov word ptr [ebp - 0x2c], 0x5c
    {noimm8s} mov word ptr [ebp - 0x28], 0
    call _hmiGetDS
    mov word ptr [ebp - 0x14], ax
    {noimm8s} mov dword ptr [ebp - 0x1c], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0x14]
    push eax
    lea eax, [ebp - 0x30]
    push eax
    lea eax, [ebp - 0x30]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
    mov eax, dword ptr [ebp - 8]
    cmp byte ptr [eax + 0x31], 3
    jne netbios_at_05b2
    {noimm8s} mov dword ptr [ebp - 4], 1
    jmp netbios_at_05b9
netbios_at_05b2:
    {noimm8s} mov dword ptr [ebp - 4], 0
netbios_at_05b9:
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSGetData:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x14
    {noimm8s} mov dword ptr [ebp - 8], 0xffffffff
    {noimm8s} mov dword ptr [ebp - 0xc], 0xffffffff
    {noimm8s} mov dword ptr [ebp - 4], 0
netbios_at_05e2:
    cmp dword ptr [ebp - 4], 0x18
    jb netbios_at_05f2
    jmp netbios_at_0624
netbios_at_05ea:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp netbios_at_05e2
netbios_at_05f2:
    imul eax, dword ptr [ebp - 4], 0x4e
    mov eax, dword ptr [eax + _pListenElements + 68]
    mov dword ptr [ebp - 0x10], eax
    mov eax, dword ptr [ebp - 0x10]
    cmp byte ptr [eax + 0x31], 0xff
    je netbios_at_0622
    mov eax, dword ptr [ebp - 0x10]
    mov eax, dword ptr [eax + 0x40]
    cmp eax, dword ptr [ebp - 8]
    jae netbios_at_0622
    mov eax, dword ptr [ebp - 0x10]
    mov eax, dword ptr [eax + 0x40]
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [ebp - 0xc], eax
netbios_at_0622:
    jmp netbios_at_05ea
netbios_at_0624:
    cmp dword ptr [ebp - 0xc], -1
    jne netbios_at_0633
    {noimm8s} mov dword ptr [ebp - 0x14], 0
    jmp netbios_at_0684
netbios_at_0633:
    imul eax, dword ptr [ebp - 0xc], 0x4e
    mov eax, dword ptr [eax + _pListenElements + 68]
    mov dword ptr [ebp - 0x10], eax
    mov ebx, dword ptr [ebp + 0x14]
    mov edx, dword ptr [ebp - 0x10]
    add edx, 0x40
    mov eax, dword ptr [ebp + 0x10]
    call memcpy_
    cmp dword ptr [ebp + 0x1c], 0
    jbe netbios_at_066b
    mov ebx, dword ptr [ebp + 0x1c]
    mov edx, dword ptr [ebp - 0x10]
    add edx, 0x40
    add edx, dword ptr [ebp + 0x14]
    mov eax, dword ptr [ebp + 0x18]
    call memcpy_
netbios_at_066b:
    imul eax, dword ptr [ebp - 0xc], 0x4e
    {noimm8s} mov word ptr [eax + _pListenElements], 0
    call _hmiNETBIOSPostListen
    {noimm8s} mov dword ptr [ebp - 0x14], 1
netbios_at_0684:
    mov eax, dword ptr [ebp - 0x14]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSGetHeader:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x14
    {noimm8s} mov dword ptr [ebp - 8], 0xffffffff
    {noimm8s} mov dword ptr [ebp - 0xc], 0xffffffff
    {noimm8s} mov dword ptr [ebp - 4], 0
netbios_at_06ad:
    cmp dword ptr [ebp - 4], 0x18
    jb netbios_at_06bd
    jmp netbios_at_06ef
netbios_at_06b5:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp netbios_at_06ad
netbios_at_06bd:
    imul eax, dword ptr [ebp - 4], 0x4e
    mov eax, dword ptr [eax + _pListenElements + 68]
    mov dword ptr [ebp - 0x10], eax
    mov eax, dword ptr [ebp - 0x10]
    cmp byte ptr [eax + 0x31], 0xff
    je netbios_at_06ed
    mov eax, dword ptr [ebp - 0x10]
    mov eax, dword ptr [eax + 0x40]
    cmp eax, dword ptr [ebp - 8]
    jae netbios_at_06ed
    mov eax, dword ptr [ebp - 0x10]
    mov eax, dword ptr [eax + 0x40]
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [ebp - 0xc], eax
netbios_at_06ed:
    jmp netbios_at_06b5
netbios_at_06ef:
    cmp dword ptr [ebp - 0xc], -1
    jne netbios_at_06fe
    {noimm8s} mov dword ptr [ebp - 0x14], 0
    jmp netbios_at_0740
netbios_at_06fe:
    imul eax, dword ptr [ebp - 0xc], 0x4e
    mov eax, dword ptr [eax + _pListenElements + 68]
    mov dword ptr [ebp - 0x10], eax
    mov ebx, dword ptr [ebp + 0x14]
    mov edx, dword ptr [ebp - 0x10]
    add edx, 0x40
    mov eax, dword ptr [ebp + 0x10]
    call memcpy_
    mov edx, dword ptr [ebp - 0x10]
    add edx, 0x40
    mov eax, dword ptr [ebp + 0x18]
    mov ebx, dword ptr [ebp + 0x14]
    add ebx, edx
    mov dword ptr [eax], ebx
    imul eax, dword ptr [ebp - 0xc], 0x4e
    {noimm8s} mov word ptr [eax + _pListenElements], 0
    {noimm8s} mov dword ptr [ebp - 0x14], 1
netbios_at_0740:
    mov eax, dword ptr [ebp - 0x14]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSSendData:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x10
    mov eax, dword ptr [ebp + 0x20]
    cmp eax, dword ptr [_wActiveNodes]
    jb netbios_at_0765
    cmp dword ptr [ebp + 0x20], 0x11
    jne netbios_at_0767
netbios_at_0765:
    jmp netbios_at_0773
netbios_at_0767:
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    {disp32} jmp netbios_at_08c0
netbios_at_0773:
    {noimm8s} mov dword ptr [ebp - 4], 0
netbios_at_077a:
    cmp dword ptr [ebp - 4], 0x18
    jb netbios_at_078a
    jmp netbios_at_0797
netbios_at_0782:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp netbios_at_077a
netbios_at_078a:
    imul eax, dword ptr [ebp - 4], 0x4e
    test byte ptr [eax + _pSendElements + 1], 0x80
    jne netbios_at_0782
netbios_at_0797:
    cmp dword ptr [ebp - 4], 0x18
    jne netbios_at_07d6
    {noimm8s} mov dword ptr [ebp - 4], 0
netbios_at_07a4:
    cmp dword ptr [ebp - 4], 0x18
    jb netbios_at_07b4
    jmp netbios_at_07c4
netbios_at_07ac:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp netbios_at_07a4
netbios_at_07b4:
    imul eax, dword ptr [ebp - 4], 0x4e
    mov eax, dword ptr [eax + _pSendElements + 68]
    cmp byte ptr [eax + 0x31], 0xff
    je netbios_at_07ac
netbios_at_07c4:
    cmp dword ptr [ebp - 4], 0x18
    jne netbios_at_07d6
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    {disp32} jmp netbios_at_08c0
netbios_at_07d6:
    imul edx, dword ptr [ebp - 4], 0x4e
    {noimm8s} mov eax, OFFSET FLAT:_pSendElements
    add eax, edx
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov word ptr [eax], 0x9000
    mov eax, dword ptr [ebp - 8]
    mov ax, word ptr [eax + 2]
    {noimm8s} and eax, 0xffff
    mov edx, dword ptr [_pSendPacketPtr]
    add edx, eax
    mov dword ptr [_pSendPacket], edx
    mov eax, dword ptr [ebp - 8]
    mov ax, word ptr [eax + 2]
    mov word ptr [_wNCBOffset], ax
    {noimm8s} mov ebx, 0x40
    xor edx, edx
    mov eax, dword ptr [ebp - 8]
    add eax, 4
    call memset_
    cmp dword ptr [ebp + 0x20], 0x11
    jne netbios_at_0834
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [eax + 4], 0xa2
    jmp netbios_at_083b
netbios_at_0834:
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [eax + 4], 0xa0
netbios_at_083b:
    mov dl, byte ptr [_sNCBAddName + 3]
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [eax + 7], dl
    mov eax, dword ptr [ebp + 0x1c]
    mov edx, dword ptr [ebp - 8]
    mov word ptr [edx + 0xc], ax
    mov eax, dword ptr [ebp + 0x18]
    mov edx, dword ptr [ebp - 8]
    mov dword ptr [edx + 8], eax
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [eax + 0x35], 0xff
    cmp dword ptr [ebp + 0x20], 0x11
    je netbios_at_0884
    {noimm8s} mov ebx, 0x10
    mov edx, dword ptr [ebp + 0x20]
    shl edx, 4
    {noimm8s} mov eax, OFFSET FLAT:_sNodes
    add edx, eax
    mov eax, dword ptr [ebp - 8]
    add eax, 0xe
    call memcpy_
netbios_at_0884:
    mov eax, dword ptr [ebp + 0x10]
    mov dword ptr [ebp - 0xc], eax
    mov edx, dword ptr [_wSendSequence]
    inc dword ptr [_wSendSequence]
    mov eax, dword ptr [ebp - 0xc]
    mov dword ptr [eax], edx
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    mov eax, dword ptr [ebp - 8]
    add eax, 0x44
    push eax
    mov eax, dword ptr [ebp - 8]
    add eax, 4
    push eax
    call _hmiNETBIOSSendPacket
    add esp, 0x10
    {noimm8s} mov dword ptr [ebp - 0x10], 1
netbios_at_08c0:
    mov eax, dword ptr [ebp - 0x10]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSPostListen:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x10
    {noimm8s} mov dword ptr [ebp - 8], 0
netbios_at_08db:
    cmp dword ptr [ebp - 8], 0x18
    jb netbios_at_08eb
    jmp netbios_at_08f8
netbios_at_08e3:
    mov eax, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    jmp netbios_at_08db
netbios_at_08eb:
    imul eax, dword ptr [ebp - 8], 0x4e
    test byte ptr [eax + _pListenElements + 1], 0x80
    jne netbios_at_08e3
netbios_at_08f8:
    cmp dword ptr [ebp - 8], 0x18
    jne netbios_at_090a
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    {disp32} jmp netbios_at_09a9
netbios_at_090a:
    imul eax, dword ptr [ebp - 8], 0x4e
    {noimm8s} mov edx, OFFSET FLAT:_pListenElements
    add edx, eax
    mov dword ptr [ebp - 0xc], edx
    mov eax, dword ptr [ebp - 0xc]
    {noimm8s} mov word ptr [eax], 0xa000
    mov eax, dword ptr [ebp - 0xc]
    mov ax, word ptr [eax + 2]
    {noimm8s} and eax, 0xffff
    mov edx, dword ptr [_pListenPacketPtr]
    add edx, eax
    mov dword ptr [_pListenPacket], edx
    mov eax, dword ptr [ebp - 0xc]
    mov ax, word ptr [eax + 2]
    mov word ptr [_wNCBOffset], ax
    mov eax, dword ptr [ebp - 0xc]
    mov al, byte ptr [eax + 4]
    mov byte ptr [ebp - 4], al
    {noimm8s} mov ebx, 0x40
    xor edx, edx
    mov eax, dword ptr [ebp - 0xc]
    add eax, 4
    call memset_
    mov al, byte ptr [ebp - 4]
    mov edx, dword ptr [ebp - 0xc]
    mov byte ptr [edx + 4], al
    mov eax, dword ptr [ebp - 0xc]
    mov byte ptr [eax + 7], 0xff
    mov eax, dword ptr [ebp - 0xc]
    {noimm8s} mov word ptr [eax + 0xc], 0x200
    mov eax, dword ptr [ebp - 0xc]
    {noimm8s} mov dword ptr [eax + 8], 0
    mov eax, dword ptr [ebp - 0xc]
    mov byte ptr [eax + 0x35], 0xff
    mov eax, dword ptr [ebp - 0xc]
    add eax, 0x44
    push eax
    mov eax, dword ptr [ebp - 0xc]
    add eax, 4
    push eax
    call _hmiNETBIOSListenForPacket
    add esp, 8
    {noimm8s} mov dword ptr [ebp - 0x10], 1
netbios_at_09a9:
    mov eax, dword ptr [ebp - 0x10]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSSendPacket:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x30
    mov eax, dword ptr [_pSendPacket]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [_pSendPacket]
    add eax, 0x40
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x14]
    mov dword ptr [edx], eax
    {noimm8s} mov ebx, 0x40
    mov edx, dword ptr [ebp + 0x10]
    mov eax, dword ptr [ebp - 4]
    call memcpy_
    cmp dword ptr [ebp + 0x18], 0
    je netbios_at_0a2c
    mov ebx, dword ptr [ebp + 0x1c]
    mov edx, dword ptr [ebp + 0x18]
    mov eax, dword ptr [ebp - 8]
    call memcpy_
    mov eax, dword ptr [ebp + 0x10]
    cmp word ptr [eax + 8], 0
    jbe netbios_at_0a20
    mov eax, dword ptr [ebp + 0x10]
    xor ebx, ebx
    mov bx, word ptr [eax + 8]
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [ebp - 8]
    add eax, dword ptr [ebp + 0x1c]
    call memcpy_
netbios_at_0a20:
    mov eax, dword ptr [ebp + 0x1c]
    mov edx, dword ptr [ebp - 4]
    add word ptr [edx + 8], ax
    jmp netbios_at_0a4d
netbios_at_0a2c:
    mov eax, dword ptr [ebp + 0x10]
    cmp word ptr [eax + 8], 0
    jbe netbios_at_0a4d
    mov eax, dword ptr [ebp + 0x10]
    xor ebx, ebx
    mov bx, word ptr [eax + 8]
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [ebp - 8]
    call memcpy_
netbios_at_0a4d:
    mov dx, word ptr [_wNCBOffset]
    add edx, 0x40
    mov eax, dword ptr [ebp - 4]
    mov word ptr [eax + 4], dx
    mov dx, word ptr [_wSendSegment]
    mov eax, dword ptr [ebp - 4]
    mov word ptr [eax + 6], dx
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x14]
    call memset_
    mov ax, word ptr [_wSendSegment]
    mov word ptr [_sRMIRegs + 34], ax
    xor eax, eax
    mov ax, word ptr [_wNCBOffset]
    mov dword ptr [_sRMIRegs + 16], eax
    {noimm8s} mov dword ptr [_sRMIRegs + 28], 0x100
    {noimm8s} mov word ptr [ebp - 0x30], 0x300
    {noimm8s} mov word ptr [ebp - 0x2c], 0x5c
    {noimm8s} mov word ptr [ebp - 0x28], 0
    call _hmiGetDS
    mov word ptr [ebp - 0x14], ax
    {noimm8s} mov dword ptr [ebp - 0x1c], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0x14]
    push eax
    lea eax, [ebp - 0x30]
    push eax
    lea eax, [ebp - 0x30]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSListenForPacket:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x30
    mov eax, dword ptr [_pListenPacket]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [_pListenPacket]
    add eax, 0x40
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x14]
    mov dword ptr [edx], eax
    {noimm8s} mov ebx, 0x40
    mov edx, dword ptr [ebp + 0x10]
    mov eax, dword ptr [ebp - 4]
    call memcpy_
    mov dx, word ptr [_wNCBOffset]
    add edx, 0x40
    mov eax, dword ptr [ebp - 4]
    mov word ptr [eax + 4], dx
    mov dx, word ptr [_wListenSegment]
    mov eax, dword ptr [ebp - 4]
    mov word ptr [eax + 6], dx
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x14]
    call memset_
    mov ax, word ptr [_wListenSegment]
    mov word ptr [_sRMIRegs + 34], ax
    xor eax, eax
    mov ax, word ptr [_wNCBOffset]
    mov dword ptr [_sRMIRegs + 16], eax
    {noimm8s} mov dword ptr [_sRMIRegs + 28], 0x100
    {noimm8s} mov word ptr [ebp - 0x30], 0x300
    {noimm8s} mov word ptr [ebp - 0x2c], 0x5c
    {noimm8s} mov word ptr [ebp - 0x28], 0
    call _hmiGetDS
    mov word ptr [ebp - 0x14], ax
    {noimm8s} mov dword ptr [ebp - 0x1c], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0x14]
    push eax
    lea eax, [ebp - 0x30]
    push eax
    lea eax, [ebp - 0x30]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSAddName:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x80
    mov edx, dword ptr [ebp + 0x10]
    lea eax, [ebp - 0x24]
    call strcpy_
netbios_at_0bd9:
    lea eax, [ebp - 0x24]
    call strlen_
    cmp eax, 0xf
    jae netbios_at_0bf5
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 24908
    lea eax, [ebp - 0x24]
    call strcat_
    jmp netbios_at_0bd9
netbios_at_0bf5:
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x14]
    call memset_
    {noimm8s} mov ebx, 0x40
    xor edx, edx
    lea eax, [ebp - 0x80]
    call memset_
    mov byte ptr [ebp - 0x80], 0xb0
    mov byte ptr [ebp - 0x4f], 0xff
    lea edx, [ebp - 0x24]
    lea eax, [ebp - 0x66]
    call strcpy_
    {noimm8s} mov ebx, 0x40
    lea edx, [ebp - 0x80]
    mov eax, dword ptr [_pListenPacket]
    call memcpy_
    mov eax, dword ptr [_pListenPacket]
    mov dword ptr [ebp - 4], eax
    mov ax, word ptr [_wListenSegment]
    mov word ptr [_sRMIRegs + 34], ax
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 0
    {noimm8s} mov dword ptr [_sRMIRegs + 28], 0x100
    {noimm8s} mov word ptr [ebp - 0x40], 0x300
    {noimm8s} mov word ptr [ebp - 0x3c], 0x5c
    {noimm8s} mov word ptr [ebp - 0x38], 0
    call _hmiGetDS
    mov word ptr [ebp - 0x14], ax
    {noimm8s} mov dword ptr [ebp - 0x2c], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0x14]
    push eax
    lea eax, [ebp - 0x40]
    push eax
    lea eax, [ebp - 0x40]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
netbios_at_0ca9:
    mov eax, dword ptr [ebp - 4]
    mov al, byte ptr [eax + 0x31]
    {noimm8s} and eax, 0xff
    {noimm8s} cmp eax, 0xff
    je netbios_at_0ca9
    {noimm8s} mov ebx, 0x40
    mov edx, dword ptr [_pListenPacket]
    {noimm8s} mov eax, OFFSET FLAT:_sNCBAddName
    call memcpy_
    cmp byte ptr [_sNCBAddName + 49], 0
    je netbios_at_0ce2
    {noimm8s} mov dword ptr [ebp - 8], 0
    jmp netbios_at_0ce9
netbios_at_0ce2:
    {noimm8s} mov dword ptr [ebp - 8], 1
netbios_at_0ce9:
    mov eax, dword ptr [ebp - 8]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSDeleteName:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x80
    mov edx, dword ptr [ebp + 0x10]
    lea eax, [ebp - 0x24]
    call strcpy_
netbios_at_0d08:
    lea eax, [ebp - 0x24]
    call strlen_
    cmp eax, 0xf
    jae netbios_at_0d24
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 24908
    lea eax, [ebp - 0x24]
    call strcat_
    jmp netbios_at_0d08
netbios_at_0d24:
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x14]
    call memset_
    {noimm8s} mov ebx, 0x40
    xor edx, edx
    lea eax, [ebp - 0x80]
    call memset_
    mov byte ptr [ebp - 0x80], 0xb1
    mov byte ptr [ebp - 0x4f], 0xff
    lea edx, [ebp - 0x24]
    lea eax, [ebp - 0x66]
    call strcpy_
    {noimm8s} mov ebx, 0x40
    lea edx, [ebp - 0x80]
    mov eax, dword ptr [_pListenPacket]
    call memcpy_
    mov eax, dword ptr [_pListenPacket]
    mov dword ptr [ebp - 4], eax
    mov ax, word ptr [_wListenSegment]
    mov word ptr [_sRMIRegs + 34], ax
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 0
    {noimm8s} mov dword ptr [_sRMIRegs + 28], 0x100
    {noimm8s} mov word ptr [ebp - 0x40], 0x300
    {noimm8s} mov word ptr [ebp - 0x3c], 0x5c
    {noimm8s} mov word ptr [ebp - 0x38], 0
    call _hmiGetDS
    mov word ptr [ebp - 0x14], ax
    {noimm8s} mov dword ptr [ebp - 0x2c], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0x14]
    push eax
    lea eax, [ebp - 0x40]
    push eax
    lea eax, [ebp - 0x40]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
netbios_at_0dd8:
    mov eax, dword ptr [ebp - 4]
    mov al, byte ptr [eax + 0x31]
    {noimm8s} and eax, 0xff
    {noimm8s} cmp eax, 0xff
    je netbios_at_0dd8
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax + 0x31], 0
    je netbios_at_0dfc
    {noimm8s} mov dword ptr [ebp - 8], 0
    jmp netbios_at_0e03
netbios_at_0dfc:
    {noimm8s} mov dword ptr [ebp - 8], 1
netbios_at_0e03:
    mov eax, dword ptr [ebp - 8]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSGetAdapterStatus:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x74
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x18]
    call memset_
    {noimm8s} mov ebx, 0x40
    xor edx, edx
    lea eax, [ebp - 0x74]
    call memset_
    mov byte ptr [ebp - 0x74], 0xb3
    mov byte ptr [ebp - 0x43], 0xff
    {noimm8s} mov word ptr [ebp - 0x6c], 0x1a4
    mov ax, word ptr [_wListenSegment]
    mov word ptr [ebp - 0x6e], ax
    {noimm8s} mov word ptr [ebp - 0x70], 0x40
    {noimm8s} mov edx, OFFSET FLAT:_sNCBAddName + 26
    lea eax, [ebp - 0x6a]
    call strcpy_
    {noimm8s} mov ebx, 0x40
    lea edx, [ebp - 0x74]
    mov eax, dword ptr [_pListenPacket]
    call memcpy_
    mov eax, dword ptr [_pListenPacket]
    mov dword ptr [ebp - 4], eax
    mov ax, word ptr [_wListenSegment]
    mov word ptr [_sRMIRegs + 34], ax
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 0
    {noimm8s} mov dword ptr [_sRMIRegs + 28], 0x100
    {noimm8s} mov word ptr [ebp - 0x34], 0x300
    {noimm8s} mov word ptr [ebp - 0x30], 0x5c
    {noimm8s} mov word ptr [ebp - 0x2c], 0
    call _hmiGetDS
    mov word ptr [ebp - 0x18], ax
    {noimm8s} mov dword ptr [ebp - 0x20], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0x18]
    push eax
    lea eax, [ebp - 0x34]
    push eax
    lea eax, [ebp - 0x34]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
netbios_at_0ee3:
    mov eax, dword ptr [ebp - 4]
    mov al, byte ptr [eax + 0x31]
    {noimm8s} and eax, 0xff
    {noimm8s} cmp eax, 0xff
    je netbios_at_0ee3
    {noimm8s} mov ebx, 0x1a4
    mov edx, dword ptr [_pListenPacket]
    add edx, 0x40
    {noimm8s} mov eax, OFFSET FLAT:_sAdapterStatus
    call memcpy_
    {noimm8s} mov ebx, 6
    {noimm8s} mov edx, OFFSET FLAT:_sAdapterStatus
    {noimm8s} mov eax, OFFSET FLAT:_sNetworkAddr
    call memcpy_
    {noimm8s} mov dword ptr [ebp - 8], 0
netbios_at_0f28:
    cmp dword ptr [ebp - 8], 6
    jb netbios_at_0f38
    jmp netbios_at_0f50
netbios_at_0f30:
    mov eax, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    jmp netbios_at_0f28
netbios_at_0f38:
    mov eax, dword ptr [ebp - 8]
    cmp byte ptr [eax + _sNetworkAddr], 0
    jne netbios_at_0f4e
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [eax + _sNetworkAddr], 1
netbios_at_0f4e:
    jmp netbios_at_0f30
netbios_at_0f50:
    {noimm8s} mov dword ptr [ebp - 8], 6
netbios_at_0f57:
    cmp dword ptr [ebp - 8], 0x10
    jb netbios_at_0f67
    jmp netbios_at_0f73
netbios_at_0f5f:
    mov eax, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    jmp netbios_at_0f57
netbios_at_0f67:
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [eax + _sNetworkAddr], 0x20
    jmp netbios_at_0f5f
netbios_at_0f73:
    {noimm8s} mov eax, OFFSET FLAT:_sNetworkAddr
    push eax
    call _hmiNETBIOSAddName
    add esp, 4
    test eax, eax
    je netbios_at_0f8e
    {noimm8s} mov dword ptr [ebp - 0xc], 1
    jmp netbios_at_0f95
netbios_at_0f8e:
    {noimm8s} mov dword ptr [ebp - 0xc], 0
netbios_at_0f95:
    mov eax, dword ptr [ebp - 0xc]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiNETBIOSCancelAll:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x74
    {noimm8s} mov dword ptr [ebp - 4], 0
netbios_at_0fb0:
    cmp dword ptr [ebp - 4], 0x18
    jb netbios_at_0fc3
    {disp32} jmp netbios_at_10a4
netbios_at_0fbb:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp netbios_at_0fb0
netbios_at_0fc3:
    imul eax, dword ptr [ebp - 4], 0x4e
    cmp dword ptr [eax + _pListenElements + 68], 0
    je netbios_at_0fe0
    imul eax, dword ptr [ebp - 4], 0x4e
    mov eax, dword ptr [eax + _pListenElements + 68]
    cmp byte ptr [eax + 0x31], 0xff
    je netbios_at_0fe5
netbios_at_0fe0:
    {disp32} jmp netbios_at_109f
netbios_at_0fe5:
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x18]
    call memset_
    {noimm8s} mov ebx, 0x40
    xor edx, edx
    lea eax, [ebp - 0x74]
    call memset_
    mov byte ptr [ebp - 0x74], 0x35
    mov byte ptr [ebp - 0x43], 0xff
    mov ax, word ptr [_wListenSegment]
    mov word ptr [ebp - 0x6e], ax
    imul eax, dword ptr [ebp - 4], 0x4e
    mov ax, word ptr [eax + _pListenElements + 2]
    mov word ptr [ebp - 0x70], ax
    {noimm8s} mov ebx, 0x40
    lea edx, [ebp - 0x74]
    mov eax, dword ptr [_pSendPacketPtr]
    call memcpy_
    mov ax, word ptr [_wSendSegment]
    mov word ptr [_sRMIRegs + 34], ax
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 0
    {noimm8s} mov dword ptr [_sRMIRegs + 28], 0x100
    {noimm8s} mov word ptr [ebp - 0x34], 0x300
    {noimm8s} mov word ptr [ebp - 0x30], 0x5c
    {noimm8s} mov word ptr [ebp - 0x2c], 0
    call _hmiGetDS
    mov word ptr [ebp - 0x18], ax
    {noimm8s} mov dword ptr [ebp - 0x20], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0x18]
    push eax
    lea eax, [ebp - 0x34]
    push eax
    lea eax, [ebp - 0x34]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
netbios_at_109f:
    {disp32} jmp netbios_at_0fbb
netbios_at_10a4:
    {noimm8s} mov dword ptr [ebp - 0xc], 1
    mov eax, dword ptr [ebp - 0xc]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
ps_module_end:
