# Reconstructed wad.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
WAD_AddFile_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, esp
    sub esp, 0x30
    mov dword ptr [ebp - 0xc], eax
    xor edx, edx
    call SafeOpenRead_
    mov dword ptr [ebp - 0x14], eax
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [_numlumps]
    mov edi, dword ptr [ebp - 0xc]
    mov dword ptr [ebp - 0x10], eax
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov eax, dword ptr [ebp - 0xc]
    add eax, ecx
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 16616
    sub eax, 3
    call _stricmp_
    test eax, eax
    je wad_at_0085
    mov esi, dword ptr [ebp - 0xc]
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 16620
    lea edx, [ebp - 0x28]
    xor edi, edi
    call printf_
    add esp, 8
    mov eax, dword ptr [ebp - 0x14]
    mov dword ptr [ebp - 0x30], edi
    call filelength_
    mov dword ptr [ebp - 0x2c], eax
    mov eax, dword ptr [ebp - 0xc]
    call ExtractFileBase_
    mov eax, dword ptr [_numlumps]
    inc eax
    lea esi, [ebp - 0x30]
    mov dword ptr [_numlumps], eax
    {disp32} jmp wad_at_0137
wad_at_0085:
    mov edx, dword ptr [ebp - 0xc]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 16648
    {noimm8s} mov ebx, 0xc
    call printf_
    add esp, 8
    lea edx, [ebp - 0x20]
    mov eax, dword ptr [ebp - 0x14]
    call read_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 16664
    lea eax, [ebp - 0x20]
    call strncmp_
    test eax, eax
    je wad_at_00cd
    mov ebx, dword ptr [ebp - 0xc]
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 16672
    call Error_
    add esp, 8
wad_at_00cd:
    mov eax, dword ptr [ebp - 0x1c]
    call IntelLong_
    mov dword ptr [ebp - 0x1c], eax
    mov eax, dword ptr [ebp - 0x18]
    call IntelLong_
    mov edi, dword ptr [ebp - 0x1c]
    shl edi, 4
    lea ecx, [edi + 3]
    mov dword ptr [ebp - 0x18], eax
    and cl, 0xfc
    call stackavail_
    cmp ecx, eax
    jae wad_at_0100
    mov eax, ecx
    sub esp, eax
    mov eax, esp
    jmp wad_at_0102
wad_at_0100:
    xor eax, eax
wad_at_0102:
    mov esi, eax
    test eax, eax
    jne wad_at_0115
    {noimm8s} push OFFSET FLAT:__nullarea + 16708
    call Error_
    add esp, 4
wad_at_0115:
    mov edx, dword ptr [ebp - 0x18]
    mov eax, dword ptr [ebp - 8]
    xor ebx, ebx
    call _lseek_
    mov eax, dword ptr [ebp - 8]
    mov ebx, edi
    mov edx, esi
    call read_
    mov eax, dword ptr [ebp - 0x1c]
    add dword ptr [_numlumps], eax
wad_at_0137:
    mov ecx, dword ptr [_numlumps]
    lea eax, [ecx*4]
    add ecx, eax
    shl ecx, 2
    mov eax, dword ptr [_lumpinfo]
    mov edx, ecx
    call _nrealloc_
    mov dword ptr [_lumpinfo], eax
    test eax, eax
    jne wad_at_016c
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 16760
    call Error_
    add esp, 8
wad_at_016c:
    mov ecx, dword ptr [ebp - 0x10]
    lea eax, [ecx*4]
    add eax, ecx
    mov ecx, dword ptr [_lumpinfo]
    shl eax, 2
    add ecx, eax
    mov eax, dword ptr [ebp - 0x10]
    mov edx, dword ptr [_numlumps]
    mov dword ptr [ebp - 4], eax
    cmp eax, edx
    jge wad_at_01d9
    lea edi, [esi + 8]
wad_at_0196:
    mov eax, dword ptr [ebp - 8]
    mov dword ptr [ecx + 8], eax
    mov eax, dword ptr [esi]
    {noimm8s} mov ebx, 8
    call IntelLong_
    mov dword ptr [ecx + 0xc], eax
    mov edx, edi
    mov eax, dword ptr [esi + 4]
    add esi, 0x10
    call IntelLong_
    mov dword ptr [ecx + 0x10], eax
    mov eax, ecx
    add edi, 0x10
    call strncpy_
    mov ebx, dword ptr [ebp - 4]
    mov edx, dword ptr [_numlumps]
    inc ebx
    add ecx, 0x14
    mov dword ptr [ebp - 4], ebx
    cmp ebx, edx
    jl wad_at_0196
wad_at_01d9:
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
WAD_GetWADCRC_:
    push edx
    mov edx, dword ptr [_numlumps]
    lea eax, [edx*4]
    add edx, eax
    mov eax, dword ptr [_lumpinfo]
    shl edx, 2
    call CalculateCRC_
    pop edx
    ret
    nop
WAD_InitMultipleFiles_:
    push ebx
    push ecx
    push edx
    push esi
    push ebp
    mov edx, eax
    xor ebx, ebx
    {noimm8s} mov eax, 5
    mov dword ptr [_numlumps], ebx
    call SafeMalloc_
    mov ecx, dword ptr [edx]
    mov dword ptr [_lumpinfo], eax
    test ecx, ecx
    je wad_at_0239
wad_at_0228:
    mov eax, dword ptr [edx]
    call WAD_AddFile_
    mov esi, dword ptr [edx + 4]
    add edx, 4
    test esi, esi
    jne wad_at_0228
wad_at_0239:
    cmp dword ptr [_numlumps], 0
    jne wad_at_024f
    {noimm8s} push OFFSET FLAT:__nullarea + 16804
    call Error_
    add esp, 4
wad_at_024f:
    {noimm8s} mov edx, 4
    mov eax, dword ptr [_numlumps]
    call calloc_
    mov dword ptr [_lumpcache], eax
    test eax, eax
    jne wad_at_027d
    mov eax, dword ptr [_numlumps]
    shl eax, 2
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 16836
    call Error_
    add esp, 8
wad_at_027d:
    mov ebp, dword ptr [_numlumps]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 16888
    call printf_
    add esp, 8
    mov eax, dword ptr [_numlumps]
    {noimm8s} mov edx, 0xff
    call SafeMalloc_
    mov ebx, dword ptr [_numlumps]
    mov dword ptr [_lumpcheck], eax
    call memset_
    pop ebp
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
WAD_InitFile_:
    push edx
    sub esp, 8
    mov dword ptr [esp], eax
    xor edx, edx
    mov eax, esp
    mov dword ptr [esp + 4], edx
    call WAD_InitMultipleFiles_
    add esp, 8
    pop edx
    ret
    {disp8} lea eax, [eax]
WAD_NumLumps_:
    mov eax, dword ptr [_numlumps]
    ret
    {load} mov eax, eax
WAD_CheckNumForName_:
    push ebx
    push ecx
    push edx
    push esi
    push ebp
    sub esp, 0xc
    mov ecx, eax
    {noimm8s} mov ebx, 9
    mov eax, esp
    xor edx, edx
    call memset_
    {noimm8s} mov ebx, 8
    mov eax, esp
    mov edx, ecx
    call strncpy_
    mov eax, esp
    call _strupr_
    mov edx, dword ptr [_numlumps]
    lea eax, [edx*4]
    add eax, edx
    mov esi, dword ptr [_lumpinfo]
    shl eax, 2
    mov ecx, dword ptr [esp]
    lea edx, [esi + eax]
    mov ebx, dword ptr [esp + 4]
    mov eax, esi
    cmp esi, edx
    jae wad_at_0359
wad_at_0331:
    cmp ecx, dword ptr [eax]
    jne wad_at_0352
    cmp ebx, dword ptr [eax + 4]
    jne wad_at_0352
    mov ebp, dword ptr [_lumpinfo]
    mov edx, eax
    sub edx, ebp
    {noimm8s} mov ebx, 0x14
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    jmp wad_at_035e
wad_at_0352:
    add eax, 0x14
    cmp eax, edx
    jb wad_at_0331
wad_at_0359:
    {noimm8s} mov eax, 0xffffffff
wad_at_035e:
    add esp, 0xc
    pop ebp
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    nop
WAD_GetNumForName_:
    push ebx
    push edx
    mov edx, eax
    call WAD_CheckNumForName_
    mov ebx, eax
    cmp eax, -1
    jne wad_at_0386
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 16928
    call Error_
    add esp, 8
wad_at_0386:
    mov eax, ebx
    pop edx
    pop ebx
    ret
    nop
WAD_LumpLength_:
    push edx
    mov edx, eax
    cmp eax, dword ptr [_numlumps]
    jl wad_at_03a5
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 16964
    call Error_
    add esp, 8
wad_at_03a5:
    lea eax, [edx*4]
    add edx, eax
    mov eax, dword ptr [_lumpinfo]
    shl edx, 2
    mov eax, dword ptr [edx + eax + 0x10]
    pop edx
    ret
WAD_GetNameForNum_:
    push edx
    mov edx, eax
    cmp eax, dword ptr [_numlumps]
    jl wad_at_03d5
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 16996
    call Error_
    add esp, 8
wad_at_03d5:
    lea eax, [edx*4]
    add eax, edx
    mov edx, dword ptr [_lumpinfo]
    shl eax, 2
    add eax, edx
    pop edx
    ret
    nop
WAD_ReadLump_:
    push ebx
    push ecx
    push esi
    mov ecx, eax
    mov esi, edx
    cmp eax, dword ptr [_numlumps]
    jl wad_at_0409
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 17032
    call Error_
    add esp, 8
wad_at_0409:
    lea eax, [ecx*4]
    add eax, ecx
    mov ecx, dword ptr [_lumpinfo]
    shl eax, 2
    add ecx, eax
    xor ebx, ebx
    mov edx, dword ptr [ecx + 0xc]
    mov eax, dword ptr [ecx + 8]
    call _lseek_
    mov edx, esi
    mov ebx, dword ptr [ecx + 0x10]
    mov eax, dword ptr [ecx + 8]
    call SafeRead_
    pop esi
    pop ecx
    pop ebx
    ret
    nop
WAD_WriteLump_:
    push ebx
    push ecx
    push esi
    mov ecx, eax
    mov esi, edx
    cmp eax, dword ptr [_numlumps]
    jl wad_at_0459
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 17064
    call Error_
    add esp, 8
wad_at_0459:
    lea eax, [ecx*4]
    add eax, ecx
    mov ecx, dword ptr [_lumpinfo]
    shl eax, 2
    add ecx, eax
    xor ebx, ebx
    mov edx, dword ptr [ecx + 0xc]
    mov eax, dword ptr [ecx + 8]
    call _lseek_
    mov edx, esi
    mov ebx, dword ptr [ecx + 0x10]
    mov eax, dword ptr [ecx + 8]
    call SafeWrite_
    pop esi
    pop ecx
    pop ebx
    ret
    nop
WAD_DataCorruptionTest_:
    push ebx
    push ecx
    mov ebx, eax
    mov eax, dword ptr [_lumpcheck]
    mov al, byte ptr [ebx + eax]
    {noimm8s} and eax, 0xff
    {noimm8s} cmp eax, 0xff
    jne wad_at_04b2
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 17096
    call Error_
    add esp, 8
wad_at_04b2:
    mov eax, dword ptr [_lumpcheck]
    add eax, ebx
    mov cl, byte ptr [eax]
    dec cl
    mov byte ptr [eax], cl
    jne wad_at_04e8
    mov byte ptr [eax], 0x14
    mov eax, dword ptr [_lumpcache]
    mov eax, dword ptr [eax + ebx*4]
    mov cx, word ptr [edx + eax]
    call CalculateCRC_
    cmp ax, cx
    je wad_at_04e8
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 17140
    call Error_
    add esp, 8
wad_at_04e8:
    pop ecx
    pop ebx
    ret
    nop
WAD_CalcDataCorruptionInfo_:
    push ebx
    push ecx
    mov ebx, edx
    mov ecx, dword ptr [_lumpcheck]
    mov byte ptr [ecx + eax], 0x14
    lea ecx, [eax*4]
    mov eax, dword ptr [_lumpcache]
    mov eax, dword ptr [ecx + eax]
    call CalculateCRC_
    mov edx, dword ptr [_lumpcache]
    mov ecx, dword ptr [ecx + edx]
    mov word ptr [ecx + ebx], ax
    pop ecx
    pop ebx
    ret
wad_at_051e:
    mov eax, ecx
    call Z_ChangeTag_
    mov edx, edi
    mov eax, esi
    call WAD_DataCorruptionTest_
    mov eax, dword ptr [_lumpcache]
    mov eax, dword ptr [eax + esi*4]
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    {load} mov eax, eax
WAD_CacheLumpName_:
    call WAD_GetNumForName_
    {disp8} lea eax, [eax]
WAD_CacheLumpNum_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, eax
    mov dword ptr [esp], edx
    mov edx, ebx
    cmp eax, dword ptr [_numlumps]
    jl wad_at_056c
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 17168
    call Error_
    add esp, 8
wad_at_056c:
    mov eax, esi
    call WAD_LumpLength_
    mov edi, eax
    lea ebp, [esi*4]
    mov eax, dword ptr [_lumpcache]
    add eax, ebp
    mov ecx, dword ptr [eax]
    test ecx, ecx
    jne wad_at_051e
    mov ebx, dword ptr [esp]
    mov ecx, eax
    mov eax, edi
    call Z_Malloc_
    mov eax, dword ptr [_lumpcache]
    mov edx, dword ptr [eax + ebp]
    mov eax, esi
    call WAD_ReadLump_
    mov eax, dword ptr [_lumpcheck]
    mov byte ptr [esi + eax], 0x14
    mov eax, dword ptr [_lumpcache]
    mov edx, edi
    mov eax, dword ptr [eax + ebp]
    call CalculateCRC_
    mov edx, dword ptr [_lumpcache]
    mov edx, dword ptr [edx + ebp]
    mov word ptr [edx + edi], ax
    mov eax, dword ptr [_lumpcache]
    mov eax, dword ptr [eax + esi*4]
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    {disp8} lea eax, [eax]
WAD_CacheLumpDec_:
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    mov ebp, edx
    mov dword ptr [esp + 0x14], ebx
    mov dword ptr [esp + 0x18], ecx
    lea edi, [esp + 0xc]
    {noimm8s} mov ebx, 0xa
    mov esi, eax
    mov edx, esp
    push edi
wad_at_05fa:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je wad_at_0612
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne wad_at_05fa
wad_at_0612:
    pop edi
    mov eax, ebp
    mov edi, esp
    call ultoa_
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    lea edi, [esp + 0xc]
    mov esi, ecx
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    add ecx, esi
    cmp ecx, 8
    jbe wad_at_0656
    push 8
    lea eax, [esp + 4]
    push eax
    lea eax, [esp + 0x14]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 17204
    call Error_
    add esp, 0x10
wad_at_0656:
    mov esi, esp
    lea edi, [esp + 0xc]
    mov ebx, dword ptr [esp + 0x18]
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
wad_at_0669:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je wad_at_0681
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne wad_at_0669
wad_at_0681:
    pop edi
    lea eax, [esp + 0xc]
    mov edx, dword ptr [esp + 0x14]
    call WAD_GetNumForName_
    call WAD_CacheLumpNum_
    add esp, 0x1c
    pop ebp
    pop edi
    pop esi
    ret
    nop
WAD_CacheLumpHex_:
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    mov ebp, edx
    mov dword ptr [esp + 0x14], ebx
    mov dword ptr [esp + 0x18], ecx
    lea edi, [esp + 0xc]
    {noimm8s} mov ebx, 0x10
    mov esi, eax
    mov edx, esp
    push edi
wad_at_06ba:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je wad_at_06d2
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne wad_at_06ba
wad_at_06d2:
    pop edi
    mov eax, ebp
    mov edi, esp
    call ultoa_
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    lea edi, [esp + 0xc]
    mov esi, ecx
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    add ecx, esi
    cmp ecx, 8
    jbe wad_at_0716
    push 8
    lea eax, [esp + 4]
    push eax
    lea eax, [esp + 0x14]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 17264
    call Error_
    add esp, 0x10
wad_at_0716:
    mov esi, esp
    lea edi, [esp + 0xc]
    mov ebx, dword ptr [esp + 0x18]
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
wad_at_0729:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je wad_at_0741
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne wad_at_0729
wad_at_0741:
    pop edi
    lea eax, [esp + 0xc]
    mov edx, dword ptr [esp + 0x14]
    call WAD_GetNumForName_
    call WAD_CacheLumpNum_
    add esp, 0x1c
    pop ebp
    pop edi
    pop esi
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
