# Reconstructed zone.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
Z_GetZonePtr_:
    push edx
    mov edx, eax
    test eax, eax
    jl zone_at_000c
    cmp eax, 8
    jl zone_at_0019
zone_at_000c:
    {noimm8s} push OFFSET FLAT:__nullarea + 15408
    call Error_
    add esp, 4
zone_at_0019:
    mov eax, dword ptr [edx*4 + _MemoryZone]
    pop edx
    ret
    {load} mov eax, eax
Z_SetZonePtr_:
    push ebx
    mov ebx, eax
    test eax, eax
    jl zone_at_0030
    cmp eax, 8
    jl zone_at_003d
zone_at_0030:
    {noimm8s} push OFFSET FLAT:__nullarea + 15444
    call Error_
    add esp, 4
zone_at_003d:
    mov dword ptr [ebx*4 + _MemoryZone], edx
    pop ebx
    ret
    {load} mov eax, eax
Z_ClearZone_:
    push ebx
    push ecx
    mov ebx, eax
    {noimm8s} mov word ptr [edx + 0xa], 1
    lea eax, [edx + 0x20]
    mov word ptr [edx + 8], bx
    mov dword ptr [edx + 0x14], eax
    mov dword ptr [edx + 0x18], eax
    mov dword ptr [edx + 0x10], edx
    mov dword ptr [edx + 0x1c], eax
    lea ecx, [edx + 4]
    {noimm8s} mov dword ptr [eax + 0xc], 0
    mov dword ptr [eax + 0x10], ecx
    mov dword ptr [eax + 0x14], ecx
    mov edx, dword ptr [edx]
    sub edx, 0x20
    mov word ptr [eax + 4], bx
    mov dword ptr [eax + 8], edx
    pop ecx
    pop ebx
    ret
Z_AllocateZone_:
    push ebx
    push ecx
    push esi
    mov esi, eax
    mov ecx, edx
    lea ebx, [edx + 0x20]
    mov eax, ebx
    call _nmalloc_
    mov edx, eax
    test eax, eax
    jne zone_at_00af
    call Z_AvailHeap_
    push eax
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 15480
    call Error_
    add esp, 0xc
zone_at_00af:
    {noimm8s} mov word ptr [edx + 0xa], 1
    mov dword ptr [edx], ecx
    lea eax, [edx + 0x20]
    mov word ptr [edx + 8], si
    mov dword ptr [edx + 0x14], eax
    mov dword ptr [edx + 0x18], eax
    mov dword ptr [edx + 0x10], edx
    mov dword ptr [edx + 0x1c], eax
    lea ebx, [edx + 4]
    {noimm8s} mov dword ptr [eax + 0xc], 0
    mov dword ptr [eax + 0x10], ebx
    mov dword ptr [eax + 0x14], ebx
    mov ebx, dword ptr [edx]
    sub ebx, 0x20
    mov word ptr [eax + 4], si
    mov dword ptr [eax + 8], ebx
    mov eax, edx
    pop esi
    pop ecx
    pop ebx
    ret
Z_GetFreeZone_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0xffffffff
    xor edx, edx
zone_at_00f5:
    mov eax, edx
    call Z_GetZonePtr_
    test eax, eax
    jne zone_at_0104
    mov ebx, edx
    jmp zone_at_010a
zone_at_0104:
    inc edx
    cmp edx, 8
    jl zone_at_00f5
zone_at_010a:
    cmp ebx, -1
    jne zone_at_011c
    {noimm8s} push OFFSET FLAT:__nullarea + 15532
    call Error_
    add esp, 4
zone_at_011c:
    mov eax, ebx
    pop edx
    pop ebx
    ret
    {disp8} lea eax, [eax]
Z_Init_:
    push ebx
    push edx
    mov edx, eax
    call Z_GetFreeZone_
    mov ebx, eax
    call Z_AllocateZone_
    mov edx, eax
    mov eax, ebx
    call Z_SetZonePtr_
    mov eax, ebx
    pop edx
    pop ebx
    ret
    {load} mov eax, eax
Z_ShutDownZone_:
    push ebx
    push edx
    mov ebx, eax
    call Z_GetZonePtr_
    test eax, eax
    je zone_at_016d
    mov eax, ebx
    call Z_FreeZone_
    mov eax, ebx
    xor edx, edx
    call Z_GetZonePtr_
    call _nfree_
    mov eax, ebx
    call Z_SetZonePtr_
zone_at_016d:
    pop edx
    pop ebx
    ret
Z_ShutDown_:
    push ebx
    push edx
    xor ebx, ebx
zone_at_0174:
    mov eax, ebx
    call Z_GetZonePtr_
    test eax, eax
    je zone_at_019b
    mov eax, ebx
    call Z_FreeZone_
    mov eax, ebx
    xor edx, edx
    call Z_GetZonePtr_
    call _nfree_
    mov eax, ebx
    call Z_SetZonePtr_
zone_at_019b:
    inc ebx
    cmp ebx, 8
    jl zone_at_0174
    pop edx
    pop ebx
    ret
Z_GetSize_:
    push edx
    lea edx, [eax - 0x18]
    mov eax, dword ptr [edx + 2]
    sar eax, 0x10
    call Z_GetZonePtr_
    test eax, eax
    jne zone_at_01cb
    mov eax, dword ptr [edx + 2]
    sar eax, 0x10
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15576
    call Error_
    add esp, 8
zone_at_01cb:
    mov eax, dword ptr [edx + 8]
    sub eax, 0x18
    pop edx
    ret
    nop
Z_Free_:
    push ebx
    push ecx
    push edx
    push esi
    lea edx, [eax - 0x18]
    mov eax, dword ptr [edx + 2]
    sar eax, 0x10
    call Z_GetZonePtr_
    mov ebx, eax
    test eax, eax
    jne zone_at_0200
    mov eax, dword ptr [edx + 2]
    sar eax, 0x10
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15628
    call Error_
    add esp, 8
zone_at_0200:
    cmp dword ptr [edx + 0xc], 0
    jne zone_at_0213
    {noimm8s} push OFFSET FLAT:__nullarea + 15684
    call Error_
    add esp, 4
zone_at_0213:
    mov esi, dword ptr [edx + 0xc]
    {noimm8s} cmp esi, 0x100
    jbe zone_at_0224
    {noimm8s} mov dword ptr [esi], 0
zone_at_0224:
    mov eax, dword ptr [edx + 0x14]
    {noimm8s} mov dword ptr [edx + 0xc], 0
    cmp dword ptr [eax + 0xc], 0
    jne zone_at_024d
    mov ecx, dword ptr [edx + 8]
    add dword ptr [eax + 8], ecx
    mov ecx, dword ptr [edx + 0x10]
    mov dword ptr [eax + 0x10], ecx
    mov dword ptr [ecx + 0x14], eax
    cmp edx, dword ptr [ebx + 0x1c]
    jne zone_at_024b
    mov dword ptr [ebx + 0x1c], eax
zone_at_024b:
    mov edx, eax
zone_at_024d:
    mov eax, dword ptr [edx + 0x10]
    cmp dword ptr [eax + 0xc], 0
    jne zone_at_026d
    mov ecx, dword ptr [eax + 8]
    add dword ptr [edx + 8], ecx
    mov ecx, dword ptr [eax + 0x10]
    mov dword ptr [edx + 0x10], ecx
    mov dword ptr [ecx + 0x14], edx
    cmp eax, dword ptr [ebx + 0x1c]
    jne zone_at_026d
    mov dword ptr [ebx + 0x1c], edx
zone_at_026d:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
Z_FreeTags_:
    push ecx
    push esi
    push edi
    mov edi, edx
    mov ecx, ebx
    call Z_GetZonePtr_
    mov esi, eax
    test eax, eax
    je zone_at_02b6
    add esi, 4
    mov eax, dword ptr [eax + 0x14]
    cmp eax, esi
    je zone_at_02b6
zone_at_0290:
    mov ebx, dword ptr [eax + 0xc]
    mov edx, dword ptr [eax + 0x10]
    test ebx, ebx
    je zone_at_02b0
    mov ebx, dword ptr [eax + 4]
    sar ebx, 0x10
    cmp ebx, edi
    jl zone_at_02b0
    cmp ebx, ecx
    jg zone_at_02b0
    add eax, 0x18
    call Z_Free_
zone_at_02b0:
    mov eax, edx
    cmp edx, esi
    jne zone_at_0290
zone_at_02b6:
    pop edi
    pop esi
    pop ecx
    ret
    {load} mov eax, eax
Z_FreeZone_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov esi, eax
    call Z_GetZonePtr_
    mov ecx, eax
    test eax, eax
    jne zone_at_02dc
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 15716
    call Error_
    add esp, 8
zone_at_02dc:
    lea ebx, [ecx + 4]
    mov eax, dword ptr [ecx + 0x14]
    cmp eax, ebx
    je zone_at_02fe
zone_at_02e6:
    mov edi, dword ptr [eax + 0xc]
    mov edx, dword ptr [eax + 0x10]
    test edi, edi
    je zone_at_02f8
    add eax, 0x18
    call Z_Free_
zone_at_02f8:
    mov eax, edx
    cmp eax, ebx
    jne zone_at_02e6
zone_at_02fe:
    {noimm8s} mov word ptr [ecx + 0xa], 1
    lea eax, [ecx + 0x20]
    mov word ptr [ecx + 8], si
    mov dword ptr [ecx + 0x14], eax
    mov dword ptr [ecx + 0x18], eax
    mov dword ptr [ecx + 0x10], ecx
    mov dword ptr [ecx + 0x1c], eax
    {noimm8s} mov dword ptr [eax + 0xc], 0
    mov dword ptr [eax + 0x10], ebx
    mov dword ptr [eax + 0x14], ebx
    mov edx, dword ptr [ecx]
    sub edx, 0x20
    mov word ptr [eax + 4], si
    mov dword ptr [eax + 8], edx
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
Z_Malloc_:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, eax
    mov dword ptr [esp], edx
    mov dword ptr [esp + 8], ebx
    mov ebp, ecx
    mov eax, ebx
    call Z_GetZonePtr_
    mov dword ptr [esp + 4], eax
    test eax, eax
    jne zone_at_0367
    push ebx
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 15760
    call Error_
    add esp, 0xc
zone_at_0367:
    mov ebx, dword ptr [esp + 4]
    mov ebx, dword ptr [ebx + 0x1c]
    mov eax, dword ptr [ebx + 0x14]
    mov ecx, dword ptr [eax + 0xc]
    add esi, 0x18
    test ecx, ecx
    jne zone_at_037d
    mov ebx, eax
zone_at_037d:
    mov ecx, ebx
    mov edi, dword ptr [ebx + 0x14]
    xor edx, edx
zone_at_0384:
    cmp edx, edi
    jne zone_at_03a2
    {noimm8s} mov edx, 0xc8
    xor eax, eax
    call Z_DumpHeap_
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 15820
    call Error_
    add esp, 8
zone_at_03a2:
    mov eax, dword ptr [ecx + 0xc]
    mov edx, ecx
    test eax, eax
    je zone_at_03d0
    mov eax, dword ptr [ecx + 4]
    sar eax, 0x10
    cmp eax, 0x64
    jge zone_at_03bd
    mov ebx, dword ptr [ecx + 0x10]
    mov ecx, ebx
    jmp zone_at_03d3
zone_at_03bd:
    lea eax, [ecx + 0x18]
    mov ebx, dword ptr [ebx + 0x14]
    call Z_Free_
    mov ebx, dword ptr [ebx + 0x10]
    mov ecx, dword ptr [ebx + 0x10]
    jmp zone_at_03d3
zone_at_03d0:
    mov ecx, dword ptr [ecx + 0x10]
zone_at_03d3:
    cmp dword ptr [ebx + 0xc], 0
    jne zone_at_0384
    mov eax, dword ptr [ebx + 8]
    cmp esi, eax
    jg zone_at_0384
    mov edx, eax
    sub edx, esi
    cmp edx, 0x40
    jle zone_at_0416
    lea eax, [ebx + esi]
    {noimm8s} mov dword ptr [eax + 0xc], 0
    {noimm8s} mov word ptr [eax + 6], 0
    mov dword ptr [eax + 8], edx
    mov dword ptr [eax + 0x14], ebx
    mov edx, dword ptr [esp + 8]
    mov word ptr [eax + 4], dx
    mov edx, dword ptr [ebx + 0x10]
    mov dword ptr [eax + 0x10], edx
    mov dword ptr [edx + 0x14], eax
    mov dword ptr [ebx + 0x10], eax
    mov dword ptr [ebx + 8], esi
zone_at_0416:
    test ebp, ebp
    je zone_at_0425
    lea eax, [ebx + 0x18]
    mov dword ptr [ebx + 0xc], ebp
    {disp8} mov dword ptr [ebp], eax
    jmp zone_at_043f
zone_at_0425:
    cmp dword ptr [esp], 0x64
    jl zone_at_0438
    {noimm8s} push OFFSET FLAT:__nullarea + 15864
    call Error_
    add esp, 4
zone_at_0438:
    {noimm8s} mov dword ptr [ebx + 0xc], 2
zone_at_043f:
    mov eax, dword ptr [esp]
    mov word ptr [ebx + 6], ax
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [ebx + 0x10]
    mov dword ptr [edx + 0x1c], eax
    lea eax, [ebx + 0x18]
    {noimm8s} mov dword ptr [ebx], 0x1a2b3c4d
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    ret
Z_Realloc_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, eax
    mov esi, edx
    mov edx, dword ptr [eax]
    mov ebx, dword ptr [edx - 0x16]
    sar ebx, 0x10
    mov eax, ebx
    sub edx, 0x18
    call Z_GetZonePtr_
    test eax, eax
    jne zone_at_0493
    mov eax, dword ptr [edx + 2]
    sar eax, 0x10
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15916
    call Error_
    add esp, 8
zone_at_0493:
    mov edi, dword ptr [edx + 8]
    mov eax, dword ptr [edx + 4]
    mov ecx, dword ptr [edx + 0xc]
    sar eax, 0x10
    cmp ecx, ebp
    je zone_at_04a5
    xor ecx, ecx
zone_at_04a5:
    mov edx, eax
    mov eax, esi
    call Z_Malloc_
    mov ecx, edi
    {disp8} mov esi, dword ptr [ebp]
    mov edi, eax
    mov edx, eax
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    {disp8} mov eax, dword ptr [ebp]
    call Z_Free_
    {disp8} mov dword ptr [ebp], edx
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
Z_ZoneUsed_:
    push ebx
    push edx
    push edi
    mov edx, eax
    call Z_GetZonePtr_
    mov ebx, eax
    test eax, eax
    jne zone_at_04f6
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 15976
    call Error_
    add esp, 8
zone_at_04f6:
    add ebx, 4
    mov eax, dword ptr [ebx + 0x10]
    xor edx, edx
zone_at_04fe:
    cmp word ptr [eax + 6], 0
    jle zone_at_050e
    cmp dword ptr [eax + 0xc], 0
    jbe zone_at_050e
    add edx, dword ptr [eax + 8]
zone_at_050e:
    mov edi, dword ptr [eax + 0x10]
    cmp ebx, edi
    je zone_at_0519
    mov eax, edi
    jmp zone_at_04fe
zone_at_0519:
    mov eax, edx
    pop edi
    pop edx
    pop ebx
    ret
    nop
Z_ZoneFree_:
    push ebx
    push edx
    push esi
    push edi
    mov edx, eax
    call Z_GetZonePtr_
    mov ebx, eax
    test eax, eax
    jne zone_at_053f
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 16008
    call Error_
    add esp, 8
zone_at_053f:
    add ebx, 4
    mov eax, dword ptr [ebx + 0x10]
    xor edx, edx
zone_at_0547:
    cmp dword ptr [eax + 0xc], 0
    jne zone_at_0556
    mov esi, dword ptr [eax + 8]
    cmp edx, esi
    jge zone_at_0556
    mov edx, esi
zone_at_0556:
    mov edi, dword ptr [eax + 0x10]
    cmp ebx, edi
    je zone_at_0561
    mov eax, edi
    jmp zone_at_0547
zone_at_0561:
    mov eax, edx
    pop edi
    pop esi
    pop edx
    pop ebx
    ret
Z_ZoneSize_:
    push ebx
    push edx
    mov edx, eax
    call Z_GetZonePtr_
    mov ebx, eax
    test eax, eax
    jne zone_at_0585
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 16040
    call Error_
    add esp, 8
zone_at_0585:
    mov eax, dword ptr [ebx]
    pop edx
    pop ebx
    ret
    {load} mov eax, eax
Z_ChangeTag_:
    push ebx
    mov ebx, edx
    lea edx, [eax - 0x18]
    mov eax, dword ptr [edx + 2]
    sar eax, 0x10
    call Z_GetZonePtr_
    test eax, eax
    jne zone_at_05b5
    mov eax, dword ptr [edx + 2]
    sar eax, 0x10
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 16072
    call Error_
    add esp, 8
zone_at_05b5:
    mov word ptr [edx + 6], bx
    pop ebx
    ret
    nop
Z_AvailHeap_:
    push ebx
    push ecx
    push edx
    sub esp, 0x28
    {noimm8s} mov ebx, 0xc
    lea eax, [esp + 0x1c]
    xor edx, edx
    lea ecx, [esp + 0x1c]
    call memset_
    {noimm8s} mov edx, 0x500
    {noimm8s} mov eax, OFFSET FLAT:_MemInfo
    mov dword ptr [esp], edx
    mov edx, ds
    {noimm8s} mov ebx, OFFSET FLAT:_MemInfo
    {noimm8s} mov eax, 0x31
    mov word ptr [esp + 0x1c], dx
    mov dword ptr [esp + 0x14], ebx
    mov ebx, esp
    mov edx, esp
    call int386x_
    mov eax, dword ptr [_MemInfo]
    add esp, 0x28
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
Z_DumpHeap_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, eax
    mov ecx, edx
    xor edx, edx
    mov dword ptr [esp], edx
zone_at_0621:
    mov eax, dword ptr [esp]
    call Z_GetZonePtr_
    mov edi, eax
    test eax, eax
    jne zone_at_063d
    mov edx, dword ptr [esp]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 16124
    {disp32} jmp zone_at_06fa
zone_at_063d:
    mov ebp, dword ptr [esp]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 16148
    call SoftwareError_
    add esp, 8
    push edi
    mov eax, dword ptr [edi]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 16160
    call SoftwareError_
    add esp, 0xc
    push ecx
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 16192
    xor ebx, ebx
    add edi, 4
    call SoftwareError_
    add esp, 0xc
    mov edx, dword ptr [edi + 0x10]
zone_at_0676:
    mov eax, dword ptr [edx + 4]
    sar eax, 0x10
    cmp eax, esi
    jl zone_at_06a0
    cmp eax, ecx
    jg zone_at_06a0
    push eax
    mov ebp, dword ptr [edx + 0xc]
    push ebp
    mov eax, dword ptr [edx + 8]
    push eax
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 16216
    call SoftwareError_
    mov ebp, dword ptr [edx + 8]
    add esp, 0x14
    add ebx, ebp
zone_at_06a0:
    cmp edi, dword ptr [edx + 0x10]
    je zone_at_06f4
    mov eax, dword ptr [edx + 8]
    mov ebp, dword ptr [edx + 0x10]
    add eax, edx
    cmp eax, ebp
    je zone_at_06be
    {noimm8s} push OFFSET FLAT:__nullarea + 16260
    call SoftwareError_
    add esp, 4
zone_at_06be:
    mov eax, dword ptr [edx + 0x10]
    cmp edx, dword ptr [eax + 0x14]
    je zone_at_06d3
    {noimm8s} push OFFSET FLAT:__nullarea + 16312
    call SoftwareError_
    add esp, 4
zone_at_06d3:
    cmp dword ptr [edx + 0xc], 0
    jne zone_at_06ef
    mov eax, dword ptr [edx + 0x10]
    cmp dword ptr [eax + 0xc], 0
    jne zone_at_06ef
    {noimm8s} push OFFSET FLAT:__nullarea + 16364
    call SoftwareError_
    add esp, 4
zone_at_06ef:
    mov edx, dword ptr [edx + 0x10]
    jmp zone_at_0676
zone_at_06f4:
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 16400
zone_at_06fa:
    call SoftwareError_
    add esp, 8
    mov ebx, dword ptr [esp]
    inc ebx
    mov dword ptr [esp], ebx
    cmp ebx, 8
    {disp32} jl zone_at_0621
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    nop
Z_CheckHeap_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    xor ecx, ecx
    {noimm8s} mov edi, OFFSET FLAT:__nullarea + 16428
    xor esi, esi
zone_at_072b:
    mov eax, ecx
    call Z_GetZonePtr_
    test eax, eax
    {disp32} je zone_at_07b5
    mov edx, dword ptr [eax + 0x14]
    lea ebx, [eax + 4]
    cmp ebx, dword ptr [edx + 0x10]
    {disp32} je zone_at_07b5
zone_at_0749:
    mov eax, dword ptr [edx + 8]
    mov ebp, dword ptr [edx + 0x10]
    add eax, edx
    cmp eax, ebp
    je zone_at_075e
    push edi
    call Error_
    add esp, 4
zone_at_075e:
    mov eax, dword ptr [edx + 0x10]
    cmp edx, dword ptr [eax + 0x14]
    je zone_at_0773
    {noimm8s} push OFFSET FLAT:__nullarea + 16484
    call Error_
    add esp, 4
zone_at_0773:
    cmp esi, dword ptr [edx + 0xc]
    jne zone_at_078d
    mov eax, dword ptr [edx + 0x10]
    cmp esi, dword ptr [eax + 0xc]
    jne zone_at_078d
    {noimm8s} push OFFSET FLAT:__nullarea + 16540
    call Error_
    add esp, 4
zone_at_078d:
    cmp si, word ptr [edx + 6]
    jge zone_at_07ad
    cmp esi, dword ptr [edx + 0xc]
    jae zone_at_07ad
    {noimm8s} cmp dword ptr [edx], 0x1a2b3c4d
    je zone_at_07ad
    {noimm8s} push OFFSET FLAT:__nullarea + 16584
    call Error_
    add esp, 4
zone_at_07ad:
    mov edx, dword ptr [edx + 0x10]
    cmp ebx, dword ptr [edx + 0x10]
    jne zone_at_0749
zone_at_07b5:
    inc ecx
    cmp ecx, 8
    {disp32} jl zone_at_072b
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    # Regenerate the zero-filled module tail to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
