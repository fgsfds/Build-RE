# Reconstructed ipx.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_hmiIPXInitSystem:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x18
    call _hmiIPXInstalled
    test eax, eax
    jne ipx_at_0020
    {noimm8s} mov dword ptr [ebp - 0x18], 2
    {disp32} jmp ipx_at_01fa
ipx_at_0020:
    {noimm8s} mov dword ptr [_wActiveNodes], 0
    mov eax, dword ptr [ebp + 0x14]
    shl eax, 8
    xor edx, edx
    mov dx, ax
    mov eax, dword ptr [ebp + 0x14]
    shr eax, 8
    or eax, edx
    mov word ptr [_wIPXSocket], ax
    xor eax, eax
    mov ax, word ptr [_wIPXSocket]
    push eax
    call _hmiIPXOpenSocket
    add esp, 4
    test eax, eax
    je ipx_at_0064
    {noimm8s} mov dword ptr [ebp - 0x18], 3
    {disp32} jmp ipx_at_01fa
ipx_at_0064:
    {noimm8s} mov eax, OFFSET FLAT:_sNetworkAddr
    push eax
    call _hmiIPXGetInternetworkAddr
    add esp, 4
    {noimm8s} mov eax, OFFSET FLAT:_sNetworkAddr
    push eax
    call _hmiIPXGetLocalTarget
    add esp, 4
    {noimm8s} mov ebx, 0x10
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr
    {noimm8s} mov eax, OFFSET FLAT:_sNetNOWAddr
    call memcpy_
    {noimm8s} mov eax, OFFSET FLAT:_sNetNOWAddr
    push eax
    call _hmiIPXAddNode
    add esp, 4
    {noimm8s} mov eax, OFFSET FLAT:_wSendSegment
    push eax
    {noimm8s} mov eax, OFFSET FLAT:_pSendPacketPtr
    push eax
    {noimm8s} push 0x3750
    call _hmiNETNOWAllocateRealMem
    add esp, 0xc
    test eax, eax
    jne ipx_at_00cb
    {noimm8s} mov dword ptr [ebp - 0x18], 1
    {disp32} jmp ipx_at_01fa
ipx_at_00cb:
    {noimm8s} mov eax, OFFSET FLAT:_wListenSegment
    push eax
    {noimm8s} mov eax, OFFSET FLAT:_pListenPacketPtr
    push eax
    {noimm8s} push 0x3750
    call _hmiNETNOWAllocateRealMem
    add esp, 0xc
    test eax, eax
    jne ipx_at_00f4
    {noimm8s} mov dword ptr [ebp - 0x18], 1
    {disp32} jmp ipx_at_01fa
ipx_at_00f4:
    {noimm8s} mov dword ptr [_wSendSequence], 0
    mov eax, dword ptr [ebp + 0x10]
    mov dword ptr [_wMaxNodes], eax
    mov eax, dword ptr [_pSendPacketPtr]
    mov dword ptr [_pSendPacket], eax
    mov eax, dword ptr [_pListenPacketPtr]
    mov dword ptr [_pListenPacket], eax
    {noimm8s} mov dword ptr [ebp - 4], 0
    {noimm8s} mov dword ptr [ebp - 8], 0
    {noimm8s} mov dword ptr [ebp - 0x14], 0
ipx_at_012f:
    cmp dword ptr [ebp - 0x14], 0x18
    jb ipx_at_013f
    jmp ipx_at_0171
ipx_at_0137:
    mov eax, dword ptr [ebp - 0x14]
    inc dword ptr [ebp - 0x14]
    jmp ipx_at_012f
ipx_at_013f:
    imul eax, dword ptr [ebp - 0x14], 0x60
    {noimm8s} mov word ptr [eax + _pSendElements], 0
    imul edx, dword ptr [ebp - 0x14], 0x60
    mov eax, dword ptr [ebp - 4]
    mov word ptr [edx + _pSendElements + 2], ax
    imul eax, dword ptr [ebp - 0x14], 0x60
    {noimm8s} mov dword ptr [eax + _pSendElements + 82], 0
    {noimm8s} add dword ptr [ebp - 4], 0x24e
    jmp ipx_at_0137
ipx_at_0171:
    {noimm8s} mov dword ptr [ebp - 0x14], 0
ipx_at_0178:
    cmp dword ptr [ebp - 0x14], 0x18
    jb ipx_at_0188
    jmp ipx_at_01ba
ipx_at_0180:
    mov eax, dword ptr [ebp - 0x14]
    inc dword ptr [ebp - 0x14]
    jmp ipx_at_0178
ipx_at_0188:
    imul eax, dword ptr [ebp - 0x14], 0x60
    {noimm8s} mov word ptr [eax + _pListenElements], 0
    imul edx, dword ptr [ebp - 0x14], 0x60
    mov eax, dword ptr [ebp - 8]
    mov word ptr [edx + _pListenElements + 2], ax
    imul eax, dword ptr [ebp - 0x14], 0x60
    {noimm8s} mov dword ptr [eax + _pListenElements + 82], 0
    {noimm8s} add dword ptr [ebp - 8], 0x24e
    jmp ipx_at_0180
ipx_at_01ba:
    {noimm8s} mov ebx, 6
    {noimm8s} mov edx, 0xff
    {noimm8s} mov eax, OFFSET FLAT:_sNodes + 282
    call memset_
    {noimm8s} mov ebx, 6
    {noimm8s} mov edx, 0xff
    {noimm8s} mov eax, OFFSET FLAT:_sNodes + 276
    call memset_
    {noimm8s} mov ebx, 4
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sNodes + 272
    call memset_
    {noimm8s} mov dword ptr [ebp - 0x18], 0
ipx_at_01fa:
    mov eax, dword ptr [ebp - 0x18]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXUnInitSystem:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    xor eax, eax
    mov ax, word ptr [_wIPXSocket]
    push eax
    call _hmiIPXCloseSocket
    add esp, 4
    {noimm8s} mov dword ptr [ebp - 4], 1
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXGetActiveNodes:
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
_hmiIPXGetConsoleNode:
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
_hmiIPXSortNodes:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x18
ipx_at_0272:
    {noimm8s} mov dword ptr [ebp - 8], 0
    {noimm8s} mov dword ptr [ebp - 4], 0
ipx_at_0280:
    mov eax, dword ptr [_wActiveNodes]
    dec eax
    cmp eax, dword ptr [ebp - 4]
    ja ipx_at_0298
    {disp32} jmp ipx_at_032d
ipx_at_0290:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp ipx_at_0280
ipx_at_0298:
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
    jge ipx_at_0328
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
ipx_at_0328:
    {disp32} jmp ipx_at_0290
ipx_at_032d:
    cmp dword ptr [ebp - 8], 0
    {disp32} jne ipx_at_0272
    {noimm8s} mov dword ptr [ebp - 4], 0
ipx_at_033e:
    mov eax, dword ptr [ebp - 4]
    cmp eax, dword ptr [_wActiveNodes]
    jb ipx_at_0353
    jmp ipx_at_037d
ipx_at_034b:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp ipx_at_033e
ipx_at_0353:
    {noimm8s} mov ebx, 0x10
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr
    mov eax, dword ptr [ebp - 4]
    shl eax, 4
    {noimm8s} mov ecx, OFFSET FLAT:_sNodes
    add eax, ecx
    call memcmp_
    test eax, eax
    jne ipx_at_037b
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [_wConsoleNode], eax
ipx_at_037b:
    jmp ipx_at_034b
ipx_at_037d:
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXGetNetworkAddr:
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
_hmiIPXAddNode:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 8
    cmp dword ptr [_wActiveNodes], 0
    jne ipx_at_03e8
    {noimm8s} mov ebx, 0x10
    mov edx, dword ptr [ebp + 0x10]
    {noimm8s} mov eax, OFFSET FLAT:_sNodes
    call memcpy_
    inc dword ptr [_wActiveNodes]
    {noimm8s} mov dword ptr [ebp - 8], 0
    {disp32} jmp ipx_at_0470
ipx_at_03e8:
    mov eax, dword ptr [_wActiveNodes]
    cmp eax, dword ptr [_wMaxNodes]
    jne ipx_at_0401
    {noimm8s} mov dword ptr [ebp - 8], 2
    {disp32} jmp ipx_at_0470
ipx_at_0401:
    {noimm8s} mov dword ptr [ebp - 4], 0
ipx_at_0408:
    mov eax, dword ptr [ebp - 4]
    cmp eax, dword ptr [_wActiveNodes]
    jb ipx_at_041d
    jmp ipx_at_0446
ipx_at_0415:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp ipx_at_0408
ipx_at_041d:
    {noimm8s} mov ebx, 0x10
    mov edx, dword ptr [ebp + 0x10]
    mov ecx, dword ptr [ebp - 4]
    shl ecx, 4
    {noimm8s} mov eax, OFFSET FLAT:_sNodes
    add eax, ecx
    call memcmp_
    test eax, eax
    jne ipx_at_0444
    {noimm8s} mov dword ptr [ebp - 8], 1
    jmp ipx_at_0470
ipx_at_0444:
    jmp ipx_at_0415
ipx_at_0446:
    {noimm8s} mov ebx, 0x10
    mov edx, dword ptr [ebp + 0x10]
    mov ecx, dword ptr [_wActiveNodes]
    shl ecx, 4
    {noimm8s} mov eax, OFFSET FLAT:_sNodes
    add eax, ecx
    call memcpy_
    inc dword ptr [_wActiveNodes]
    {noimm8s} mov dword ptr [ebp - 8], 0
ipx_at_0470:
    mov eax, dword ptr [ebp - 8]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXGetData:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x14
    {noimm8s} mov dword ptr [ebp - 8], 0xffffffff
    {noimm8s} mov dword ptr [ebp - 0xc], 0xffffffff
    {noimm8s} mov dword ptr [ebp - 4], 0
ipx_at_0499:
    cmp dword ptr [ebp - 4], 0x18
    jb ipx_at_04a9
    jmp ipx_at_04db
ipx_at_04a1:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp ipx_at_0499
ipx_at_04a9:
    imul eax, dword ptr [ebp - 4], 0x60
    mov eax, dword ptr [eax + _pListenElements + 82]
    mov dword ptr [ebp - 0x10], eax
    mov eax, dword ptr [ebp - 0x10]
    cmp byte ptr [eax + 8], 0
    jne ipx_at_04d9
    mov eax, dword ptr [ebp - 0x10]
    mov eax, dword ptr [eax + 0x4e]
    cmp eax, dword ptr [ebp - 8]
    jae ipx_at_04d9
    mov eax, dword ptr [ebp - 0x10]
    mov eax, dword ptr [eax + 0x4e]
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [ebp - 0xc], eax
ipx_at_04d9:
    jmp ipx_at_04a1
ipx_at_04db:
    cmp dword ptr [ebp - 0xc], -1
    jne ipx_at_04ea
    {noimm8s} mov dword ptr [ebp - 0x14], 0
    jmp ipx_at_053b
ipx_at_04ea:
    imul eax, dword ptr [ebp - 0xc], 0x60
    mov eax, dword ptr [eax + _pListenElements + 82]
    mov dword ptr [ebp - 0x10], eax
    mov ebx, dword ptr [ebp + 0x14]
    mov edx, dword ptr [ebp - 0x10]
    add edx, 0x4e
    mov eax, dword ptr [ebp + 0x10]
    call memcpy_
    cmp dword ptr [ebp + 0x1c], 0
    jbe ipx_at_0522
    mov ebx, dword ptr [ebp + 0x1c]
    mov edx, dword ptr [ebp - 0x10]
    add edx, 0x4e
    add edx, dword ptr [ebp + 0x14]
    mov eax, dword ptr [ebp + 0x18]
    call memcpy_
ipx_at_0522:
    imul eax, dword ptr [ebp - 0xc], 0x60
    {noimm8s} mov word ptr [eax + _pListenElements], 0
    call _hmiIPXPostListen
    {noimm8s} mov dword ptr [ebp - 0x14], 1
ipx_at_053b:
    mov eax, dword ptr [ebp - 0x14]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXGetHeader:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x14
    {noimm8s} mov dword ptr [ebp - 8], 0xffffffff
    {noimm8s} mov dword ptr [ebp - 0xc], 0xffffffff
    {noimm8s} mov dword ptr [ebp - 4], 0
ipx_at_0564:
    cmp dword ptr [ebp - 4], 0x18
    jb ipx_at_0574
    jmp ipx_at_05a6
ipx_at_056c:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp ipx_at_0564
ipx_at_0574:
    imul eax, dword ptr [ebp - 4], 0x60
    mov eax, dword ptr [eax + _pListenElements + 82]
    mov dword ptr [ebp - 0x10], eax
    mov eax, dword ptr [ebp - 0x10]
    cmp byte ptr [eax + 8], 0
    jne ipx_at_05a4
    mov eax, dword ptr [ebp - 0x10]
    mov eax, dword ptr [eax + 0x4e]
    cmp eax, dword ptr [ebp - 8]
    jae ipx_at_05a4
    mov eax, dword ptr [ebp - 0x10]
    mov eax, dword ptr [eax + 0x4e]
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [ebp - 0xc], eax
ipx_at_05a4:
    jmp ipx_at_056c
ipx_at_05a6:
    cmp dword ptr [ebp - 0xc], -1
    jne ipx_at_05b5
    {noimm8s} mov dword ptr [ebp - 0x14], 0
    jmp ipx_at_05f7
ipx_at_05b5:
    imul eax, dword ptr [ebp - 0xc], 0x60
    mov eax, dword ptr [eax + _pListenElements + 82]
    mov dword ptr [ebp - 0x10], eax
    mov ebx, dword ptr [ebp + 0x14]
    mov edx, dword ptr [ebp - 0x10]
    add edx, 0x4e
    mov eax, dword ptr [ebp + 0x10]
    call memcpy_
    mov edx, dword ptr [ebp - 0x10]
    add edx, 0x4e
    mov eax, dword ptr [ebp + 0x18]
    mov ebx, dword ptr [ebp + 0x14]
    add ebx, edx
    mov dword ptr [eax], ebx
    imul eax, dword ptr [ebp - 0xc], 0x60
    {noimm8s} mov word ptr [eax + _pListenElements], 0
    {noimm8s} mov dword ptr [ebp - 0x14], 1
ipx_at_05f7:
    mov eax, dword ptr [ebp - 0x14]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXSendData:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x10
    mov eax, dword ptr [ebp + 0x20]
    cmp eax, dword ptr [_wActiveNodes]
    jb ipx_at_061c
    cmp dword ptr [ebp + 0x20], 0x11
    jne ipx_at_061e
ipx_at_061c:
    jmp ipx_at_062a
ipx_at_061e:
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    {disp32} jmp ipx_at_0826
ipx_at_062a:
    {noimm8s} mov dword ptr [ebp - 4], 0
ipx_at_0631:
    cmp dword ptr [ebp - 4], 0x18
    jb ipx_at_0641
    jmp ipx_at_064e
ipx_at_0639:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp ipx_at_0631
ipx_at_0641:
    imul eax, dword ptr [ebp - 4], 0x60
    test byte ptr [eax + _pSendElements + 1], 0x80
    jne ipx_at_0639
ipx_at_064e:
    cmp dword ptr [ebp - 4], 0x18
    jne ipx_at_068d
    {noimm8s} mov dword ptr [ebp - 4], 0
ipx_at_065b:
    cmp dword ptr [ebp - 4], 0x18
    jb ipx_at_066b
    jmp ipx_at_067b
ipx_at_0663:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp ipx_at_065b
ipx_at_066b:
    imul eax, dword ptr [ebp - 4], 0x60
    mov eax, dword ptr [eax + _pSendElements + 82]
    cmp byte ptr [eax + 8], 0
    jne ipx_at_0663
ipx_at_067b:
    cmp dword ptr [ebp - 4], 0x18
    jne ipx_at_068d
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    {disp32} jmp ipx_at_0826
ipx_at_068d:
    imul edx, dword ptr [ebp - 4], 0x60
    {noimm8s} mov eax, OFFSET FLAT:_pSendElements
    add eax, edx
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov word ptr [eax], 0x9000
    mov eax, dword ptr [ebp - 8]
    xor edx, edx
    mov dx, word ptr [eax + 2]
    mov eax, dword ptr [_pSendPacketPtr]
    add edx, eax
    mov dword ptr [_pSendPacket], edx
    mov eax, dword ptr [ebp - 8]
    mov ax, word ptr [eax + 2]
    mov word ptr [_wECBOffset], ax
    {noimm8s} mov ebx, 0x1e
    xor edx, edx
    mov eax, dword ptr [ebp - 8]
    add eax, 4
    call memset_
    {noimm8s} mov ebx, 0x30
    xor edx, edx
    mov eax, dword ptr [ebp - 8]
    add eax, 0x22
    call memset_
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov word ptr [eax + 4], 0xffff
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [eax + 9], 4
    mov dx, word ptr [_wIPXSocket]
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x14], dx
    mov dx, word ptr [_wIPXSocket]
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x20], dx
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr
    mov eax, dword ptr [ebp - 8]
    add eax, 0xa
    call memcpy_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr
    mov eax, dword ptr [ebp - 8]
    add eax, 0x16
    call memcpy_
    {noimm8s} mov ebx, 6
    mov edx, dword ptr [ebp + 0x20]
    shl edx, 4
    {noimm8s} mov eax, OFFSET FLAT:_sNodes
    add eax, edx
    lea edx, [eax + 4]
    mov eax, dword ptr [ebp - 8]
    add eax, 0xe
    call memcpy_
    {noimm8s} mov ebx, 6
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr + 4
    mov eax, dword ptr [ebp - 8]
    add eax, 0x1a
    call memcpy_
    mov dx, word ptr [_wIPXSocket]
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x2c], dx
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov word ptr [eax + 0x44], 2
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [eax + 0x2a], 0x1d
    mov eax, dword ptr [ebp - 8]
    add eax, 4
    mov edx, dword ptr [ebp - 8]
    mov dword ptr [edx + 0x46], eax
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov word ptr [eax + 0x4a], 0x1e
    mov eax, dword ptr [ebp + 0x18]
    mov edx, dword ptr [ebp - 8]
    mov dword ptr [edx + 0x4c], eax
    mov eax, dword ptr [ebp + 0x1c]
    mov edx, dword ptr [ebp - 8]
    mov word ptr [edx + 0x50], ax
    {noimm8s} mov ebx, 6
    mov edx, dword ptr [ebp + 0x20]
    shl edx, 4
    {noimm8s} mov eax, OFFSET FLAT:_sNodes
    add edx, eax
    add edx, 4
    mov eax, dword ptr [ebp - 8]
    add eax, 0x3e
    call memcpy_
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
    add eax, 0x52
    push eax
    mov eax, dword ptr [ebp - 8]
    add eax, 0x22
    push eax
    call _hmiIPXSendPacket
    add esp, 0x10
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [eax + 0x52]
    mov eax, dword ptr [ebp - 8]
    add edx, 0x30
    mov dword ptr [eax + 0x56], edx
    {noimm8s} mov dword ptr [ebp - 0x10], 1
ipx_at_0826:
    mov eax, dword ptr [ebp - 0x10]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXPostListen:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0xc
    {noimm8s} mov dword ptr [ebp - 4], 0
ipx_at_0841:
    cmp dword ptr [ebp - 4], 0x18
    jb ipx_at_0851
    jmp ipx_at_085e
ipx_at_0849:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp ipx_at_0841
ipx_at_0851:
    imul eax, dword ptr [ebp - 4], 0x60
    test byte ptr [eax + _pListenElements + 1], 0x80
    jne ipx_at_0849
ipx_at_085e:
    cmp dword ptr [ebp - 4], 0x18
    jne ipx_at_0870
    {noimm8s} mov dword ptr [ebp - 0xc], 0
    {disp32} jmp ipx_at_09d3
ipx_at_0870:
    imul edx, dword ptr [ebp - 4], 0x60
    {noimm8s} mov eax, OFFSET FLAT:_pListenElements
    add eax, edx
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov word ptr [eax], 0xa000
    mov eax, dword ptr [ebp - 8]
    xor edx, edx
    mov dx, word ptr [eax + 2]
    mov eax, dword ptr [_pListenPacketPtr]
    add eax, edx
    mov dword ptr [_pListenPacket], eax
    mov eax, dword ptr [ebp - 8]
    mov ax, word ptr [eax + 2]
    mov word ptr [_wECBOffset], ax
    {noimm8s} mov ebx, 0x1e
    xor edx, edx
    mov eax, dword ptr [ebp - 8]
    add eax, 4
    call memset_
    {noimm8s} mov ebx, 0x30
    xor edx, edx
    mov eax, dword ptr [ebp - 8]
    add eax, 0x22
    call memset_
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov word ptr [eax + 4], 0xffff
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [eax + 9], 4
    mov dx, word ptr [_wIPXSocket]
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x14], dx
    mov dx, word ptr [_wIPXSocket]
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x20], dx
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr
    mov eax, dword ptr [ebp - 8]
    add eax, 0xa
    call memcpy_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr
    mov eax, dword ptr [ebp - 8]
    add eax, 0x16
    call memcpy_
    {noimm8s} mov ebx, 6
    {noimm8s} mov edx, 0xff
    mov eax, dword ptr [ebp - 8]
    add eax, 0xe
    call memset_
    {noimm8s} mov ebx, 6
    {noimm8s} mov edx, OFFSET FLAT:_sNetworkAddr + 4
    mov eax, dword ptr [ebp - 8]
    add eax, 0x1a
    call memcpy_
    mov dx, word ptr [_wIPXSocket]
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x2c], dx
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov word ptr [eax + 0x44], 2
    mov eax, dword ptr [ebp - 8]
    mov byte ptr [eax + 0x2a], 0x1d
    mov eax, dword ptr [ebp - 8]
    add eax, 4
    mov edx, dword ptr [ebp - 8]
    mov dword ptr [edx + 0x46], eax
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov word ptr [eax + 0x4a], 0x1e
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov dword ptr [eax + 0x4c], 0
    mov eax, dword ptr [ebp - 8]
    {noimm8s} mov word ptr [eax + 0x50], 0x200
    {noimm8s} mov ebx, 6
    {noimm8s} mov edx, 0xff
    mov eax, dword ptr [ebp - 8]
    add eax, 0x3e
    call memset_
    mov eax, dword ptr [ebp - 8]
    add eax, 0x52
    push eax
    mov eax, dword ptr [ebp - 8]
    add eax, 0x22
    push eax
    call _hmiIPXListenForPacket
    add esp, 8
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [eax + 0x52]
    mov eax, dword ptr [ebp - 8]
    add edx, 0x30
    mov dword ptr [eax + 0x56], edx
    {noimm8s} mov dword ptr [ebp - 0xc], 1
ipx_at_09d3:
    mov eax, dword ptr [ebp - 0xc]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXInstalled:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x2c
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x10]
    call memset_
    {noimm8s} mov ebx, 0x1c
    xor edx, edx
    lea eax, [ebp - 0x2c]
    call memset_
    {noimm8s} mov dword ptr [_sRMIRegs + 28], 0x7a00
    {noimm8s} mov word ptr [ebp - 0x2c], 0x300
    {noimm8s} mov word ptr [ebp - 0x28], 0x2f
    {noimm8s} mov word ptr [ebp - 0x24], 0
    call _hmiGetDS
    mov word ptr [ebp - 0x10], ax
    {noimm8s} mov dword ptr [ebp - 0x18], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0x10]
    push eax
    lea eax, [ebp - 0x2c]
    push eax
    lea eax, [ebp - 0x2c]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
    cmp byte ptr [_sRMIRegs + 28], 0xff
    je ipx_at_0a6a
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp ipx_at_0a71
ipx_at_0a6a:
    {noimm8s} mov dword ptr [ebp - 4], 1
ipx_at_0a71:
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXOpenSocket:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x2c
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x10]
    call memset_
    {noimm8s} mov dword ptr [_sRMIRegs + 28], 0xff
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 0
    mov eax, dword ptr [ebp + 0x10]
    mov dword ptr [_sRMIRegs + 20], eax
    {noimm8s} mov word ptr [ebp - 0x2c], 0x300
    {noimm8s} mov word ptr [ebp - 0x28], 0x7a
    {noimm8s} mov word ptr [ebp - 0x24], 0
    call _hmiGetDS
    mov word ptr [ebp - 0x10], ax
    {noimm8s} mov dword ptr [ebp - 0x18], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0x10]
    push eax
    lea eax, [ebp - 0x2c]
    push eax
    lea eax, [ebp - 0x2c]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
    mov al, byte ptr [_sRMIRegs + 28]
    {noimm8s} and eax, 0xff
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXCloseSocket:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x2c
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x10]
    call memset_
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 1
    mov eax, dword ptr [ebp + 0x10]
    mov dword ptr [_sRMIRegs + 20], eax
    {noimm8s} mov word ptr [ebp - 0x2c], 0x300
    {noimm8s} mov word ptr [ebp - 0x28], 0x7a
    {noimm8s} mov word ptr [ebp - 0x24], 0
    call _hmiGetDS
    mov word ptr [ebp - 0x10], ax
    {noimm8s} mov dword ptr [ebp - 0x18], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0x10]
    push eax
    lea eax, [ebp - 0x2c]
    push eax
    lea eax, [ebp - 0x2c]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
    {noimm8s} mov dword ptr [ebp - 4], 1
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXRelinquishControl:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x28
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0xc]
    call memset_
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 0xa
    {noimm8s} mov word ptr [ebp - 0x28], 0x300
    {noimm8s} mov word ptr [ebp - 0x24], 0x7a
    {noimm8s} mov word ptr [ebp - 0x20], 0
    call _hmiGetDS
    mov word ptr [ebp - 0xc], ax
    {noimm8s} mov dword ptr [ebp - 0x14], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0xc]
    push eax
    lea eax, [ebp - 0x28]
    push eax
    lea eax, [ebp - 0x28]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXListenForPacket:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x30
    mov eax, dword ptr [_pListenPacket]
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [_pListenPacket]
    add eax, 0x30
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [ebp + 0x14]
    mov dword ptr [edx], eax
    {noimm8s} mov ebx, 0x30
    mov edx, dword ptr [ebp + 0x10]
    mov eax, dword ptr [ebp - 8]
    call memcpy_
    {noimm8s} mov ebx, 0x1e
    xor edx, edx
    mov eax, dword ptr [ebp - 4]
    call memset_
    mov dx, word ptr [_wECBOffset]
    add edx, 0x30
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x24], dx
    mov dx, word ptr [_wListenSegment]
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x26], dx
    mov dx, word ptr [_wECBOffset]
    add edx, 0x4e
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x2a], dx
    mov dx, word ptr [_wListenSegment]
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x2c], dx
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x14]
    call memset_
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 4
    xor eax, eax
    mov ax, word ptr [_wECBOffset]
    mov dword ptr [_sRMIRegs + 4], eax
    mov ax, word ptr [_wListenSegment]
    mov word ptr [_sRMIRegs + 34], ax
    {noimm8s} mov word ptr [ebp - 0x30], 0x300
    {noimm8s} mov word ptr [ebp - 0x2c], 0x7a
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
_hmiIPXGetListenData:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    xor eax, eax
    mov ax, word ptr [_wECBOffset]
    mov edx, dword ptr [_pListenPacket]
    add eax, edx
    add eax, 0x30
    mov dword ptr [ebp - 4], eax
    cmp dword ptr [ebp + 0x14], 0
    je ipx_at_0d8a
    mov ebx, dword ptr [ebp + 0x18]
    xor eax, eax
    mov ax, word ptr [_wECBOffset]
    mov edx, dword ptr [_pListenPacket]
    add edx, eax
    add edx, 0x4e
    mov eax, dword ptr [ebp + 0x14]
    call memcpy_
    mov eax, dword ptr [ebp + 0x10]
    cmp word ptr [eax + 0x2e], 0
    jbe ipx_at_0d88
    mov eax, dword ptr [ebp + 0x10]
    xor ebx, ebx
    mov bx, word ptr [eax + 0x2e]
    sub ebx, dword ptr [ebp + 0x18]
    mov eax, dword ptr [_pListenPacket]
    mov edx, dword ptr [ebp + 0x18]
    add edx, eax
    xor eax, eax
    mov ax, word ptr [_wECBOffset]
    add eax, edx
    lea edx, [eax + 0x4e]
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x2a]
    call memcpy_
ipx_at_0d88:
    jmp ipx_at_0dbb
ipx_at_0d8a:
    mov eax, dword ptr [ebp + 0x10]
    cmp word ptr [eax + 0x2e], 0
    jbe ipx_at_0dbb
    mov eax, dword ptr [ebp + 0x10]
    xor ebx, ebx
    mov bx, word ptr [eax + 0x2e]
    xor eax, eax
    mov ax, word ptr [_wECBOffset]
    mov edx, dword ptr [_pListenPacket]
    add edx, eax
    add edx, 0x4e
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x2a]
    call memcpy_
ipx_at_0dbb:
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXSendPacket:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x34
    mov eax, dword ptr [_pSendPacket]
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [_pSendPacket]
    add eax, 0x30
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [_pSendPacket]
    add eax, 0x4e
    mov dword ptr [ebp - 0xc], eax
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [ebp + 0x14]
    mov dword ptr [edx], eax
    {noimm8s} mov ebx, 0x30
    mov edx, dword ptr [ebp + 0x10]
    mov eax, dword ptr [ebp - 8]
    call memcpy_
    mov eax, dword ptr [ebp + 0x10]
    xor ebx, ebx
    mov bx, word ptr [eax + 0x28]
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x24]
    mov eax, dword ptr [ebp - 4]
    call memcpy_
    cmp dword ptr [ebp + 0x18], 0
    je ipx_at_0e5d
    mov ebx, dword ptr [ebp + 0x1c]
    mov edx, dword ptr [ebp + 0x18]
    mov eax, dword ptr [ebp - 0xc]
    call memcpy_
    mov eax, dword ptr [ebp + 0x10]
    cmp word ptr [eax + 0x2e], 0
    jbe ipx_at_0e51
    mov eax, dword ptr [ebp + 0x10]
    xor ebx, ebx
    mov bx, word ptr [eax + 0x2e]
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x2a]
    mov eax, dword ptr [ebp - 0xc]
    add eax, dword ptr [ebp + 0x1c]
    call memcpy_
ipx_at_0e51:
    mov eax, dword ptr [ebp + 0x1c]
    mov edx, dword ptr [ebp - 8]
    add word ptr [edx + 0x2e], ax
    jmp ipx_at_0e7e
ipx_at_0e5d:
    mov eax, dword ptr [ebp + 0x10]
    cmp word ptr [eax + 0x2e], 0
    jbe ipx_at_0e7e
    mov eax, dword ptr [ebp + 0x10]
    xor ebx, ebx
    mov bx, word ptr [eax + 0x2e]
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x2a]
    mov eax, dword ptr [ebp - 0xc]
    call memcpy_
ipx_at_0e7e:
    mov dx, word ptr [_wECBOffset]
    add edx, 0x30
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x24], dx
    mov dx, word ptr [_wSendSegment]
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x26], dx
    mov dx, word ptr [_wECBOffset]
    add edx, 0x4e
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x2a], dx
    mov dx, word ptr [_wSendSegment]
    mov eax, dword ptr [ebp - 8]
    mov word ptr [eax + 0x2c], dx
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0x18]
    call memset_
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 3
    xor eax, eax
    mov ax, word ptr [_wECBOffset]
    mov dword ptr [_sRMIRegs + 4], eax
    mov ax, word ptr [_wSendSegment]
    mov word ptr [_sRMIRegs + 34], ax
    {noimm8s} mov word ptr [ebp - 0x34], 0x300
    {noimm8s} mov word ptr [ebp - 0x30], 0x7a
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
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXGetInternetworkAddr:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x28
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0xc]
    call memset_
    mov ax, word ptr [_wListenSegment]
    mov word ptr [_sRMIRegs + 34], ax
    {noimm8s} mov dword ptr [_sRMIRegs + 4], 0
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 9
    {noimm8s} mov word ptr [ebp - 0x28], 0x300
    {noimm8s} mov word ptr [ebp - 0x24], 0x7a
    {noimm8s} mov word ptr [ebp - 0x20], 0
    call _hmiGetDS
    mov word ptr [ebp - 0xc], ax
    {noimm8s} mov dword ptr [ebp - 0x14], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0xc]
    push eax
    lea eax, [ebp - 0x28]
    push eax
    lea eax, [ebp - 0x28]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
    {noimm8s} mov ebx, 0xa
    mov edx, dword ptr [_pListenPacket]
    mov eax, dword ptr [ebp + 0x10]
    call memcpy_
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiIPXGetLocalTarget:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x28
    {noimm8s} mov ebx, 0x34
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sRMIRegs
    call memset_
    {noimm8s} mov ebx, 0xc
    xor edx, edx
    lea eax, [ebp - 0xc]
    call memset_
    {noimm8s} mov ebx, 0x10
    mov edx, dword ptr [ebp + 0x10]
    mov eax, dword ptr [_pListenPacket]
    call memcpy_
    mov ax, word ptr [_wListenSegment]
    mov word ptr [_sRMIRegs + 34], ax
    {noimm8s} mov dword ptr [_sRMIRegs + 4], 0
    {noimm8s} mov dword ptr [_sRMIRegs], 0xa
    {noimm8s} mov dword ptr [_sRMIRegs + 16], 2
    {noimm8s} mov word ptr [ebp - 0x28], 0x300
    {noimm8s} mov word ptr [ebp - 0x24], 0x7a
    {noimm8s} mov word ptr [ebp - 0x20], 0
    call _hmiGetDS
    mov word ptr [ebp - 0xc], ax
    {noimm8s} mov dword ptr [ebp - 0x14], OFFSET FLAT:_sRMIRegs
    lea eax, [ebp - 0xc]
    push eax
    lea eax, [ebp - 0x28]
    push eax
    lea eax, [ebp - 0x28]
    push eax
    push 0x31
    call _hmiINT386x
    add esp, 0x10
    {noimm8s} mov ebx, 0x10
    mov edx, dword ptr [_pListenPacket]
    mov eax, dword ptr [ebp + 0x10]
    call memcpy_
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
ps_module_end:
