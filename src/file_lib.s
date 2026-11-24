# Reconstructed file_lib.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
SafeOpen_:
    push ecx
    push esi
    push edi
    mov esi, eax
    mov ecx, edx
    mov eax, ebx
    test cl, 0x20
    je file_lib_at_001b
    push ebx
    push edx
    push esi
    call open_
    add esp, 0xc
    jmp file_lib_at_0025
file_lib_at_001b:
    push edx
    push esi
    call open_
    add esp, 8
file_lib_at_0025:
    mov edx, eax
    cmp edx, -1
    jne file_lib_at_0048
    push ecx
    call __get_errno_ptr_
    mov eax, dword ptr [eax]
    call strerror_
    push eax
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 18868
    call Error_
    add esp, 0x10
file_lib_at_0048:
    cmp edx, 0x14
    jge file_lib_at_009c
    lea eax, [edx*4]
    mov ebx, dword ptr [eax + _FileNames]
    test ebx, ebx
    je file_lib_at_0065
    mov eax, ebx
    call SafeFree_
file_lib_at_0065:
    mov edi, esi
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    lea eax, [ecx + 1]
    call SafeMalloc_
    mov edi, eax
    mov dword ptr [edx*4 + _FileNames], eax
    push edi
file_lib_at_0083:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je file_lib_at_009b
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne file_lib_at_0083
file_lib_at_009b:
    pop edi
file_lib_at_009c:
    mov eax, edx
    pop edi
    pop esi
    pop ecx
    ret
    {load} mov eax, eax
SafeOpenWrite_:
    push ebx
    test edx, edx
    jne file_lib_at_00ba
    {noimm8s} mov ebx, 0x180
    {noimm8s} mov edx, 0x262
    call SafeOpen_
    pop ebx
    ret
file_lib_at_00ba:
    cmp edx, 1
    jne file_lib_at_00d0
    {noimm8s} mov ebx, 0x180
    {noimm8s} mov edx, 0x162
    call SafeOpen_
    pop ebx
    ret
file_lib_at_00d0:
    {noimm8s} push OFFSET FLAT:__nullarea + 18900
    call Error_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
    pop ebx
    ret
SafeOpenRead_:
    push ebx
    test edx, edx
    jne file_lib_at_00f7
    {noimm8s} mov edx, 0x200
    xor ebx, ebx
    call SafeOpen_
    pop ebx
    ret
file_lib_at_00f7:
    cmp edx, 1
    jne file_lib_at_010a
    {noimm8s} mov edx, 0x100
    xor ebx, ebx
    call SafeOpen_
    pop ebx
    ret
file_lib_at_010a:
    {noimm8s} push OFFSET FLAT:__nullarea + 18944
    call Error_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
    pop ebx
    ret
    {load} mov eax, eax
SafeOpenAppend_:
    push ebx
    test edx, edx
    jne file_lib_at_0136
    {noimm8s} mov ebx, 0x180
    {noimm8s} mov edx, 0x232
    call SafeOpen_
    pop ebx
    ret
file_lib_at_0136:
    cmp edx, 1
    jne file_lib_at_014c
    {noimm8s} mov ebx, 0x180
    {noimm8s} mov edx, 0x132
    call SafeOpen_
    pop ebx
    ret
file_lib_at_014c:
    {noimm8s} push OFFSET FLAT:__nullarea + 18988
    call Error_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
    pop ebx
    ret
file_lib_at_0160:
    {noimm8s} push OFFSET FLAT:__nullarea + 19060
    call Error_
    add esp, 4
    pop edx
    pop ecx
    pop ebx
    ret
file_lib_at_0171:
    cmp edx, 0x14
    jge file_lib_at_0189
    mov eax, dword ptr [ebx + _FileNames]
    xor edx, edx
    call SafeFree_
    mov dword ptr [ebx + _FileNames], edx
file_lib_at_0189:
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
SafeFileExists_:
    push edx
    xor edx, edx
    call _access_
    test eax, eax
    sete al
    {noimm8s} and eax, 0xff
    pop edx
    ret
SafeFileLength_:
    {disp32} jmp filelength_
    {disp8} lea eax, [eax]
SafeRead_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov dword ptr [esp + 4], eax
    mov edi, edx
    mov esi, ebx
    test ebx, ebx
    je file_lib_at_0208
    shl eax, 2
    mov dword ptr [esp], eax
file_lib_at_01c5:
    {noimm8s} cmp esi, 0x7fff
    jle file_lib_at_01d4
    {noimm8s} mov ecx, 0x7fff
    jmp file_lib_at_01d6
file_lib_at_01d4:
    mov ecx, esi
file_lib_at_01d6:
    mov eax, dword ptr [esp + 4]
    mov ebx, ecx
    mov edx, edi
    mov ebp, ecx
    call read_
    cmp eax, ecx
    je file_lib_at_0202
    mov edx, dword ptr [esp]
    mov ebx, dword ptr [edx + _FileNames]
    push ebx
    push ecx
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 19084
    call Error_
    add esp, 0x10
file_lib_at_0202:
    add edi, ebp
    sub esi, ebp
    jne file_lib_at_01c5
file_lib_at_0208:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
SafeWrite_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov dword ptr [esp + 4], eax
    mov edi, edx
    mov ecx, ebx
    test ebx, ebx
    je file_lib_at_026b
    shl eax, 2
    mov dword ptr [esp], eax
file_lib_at_0229:
    {noimm8s} cmp ecx, 0x7fff
    jle file_lib_at_0238
    {noimm8s} mov esi, 0x7fff
    jmp file_lib_at_023a
file_lib_at_0238:
    mov esi, ecx
file_lib_at_023a:
    mov eax, dword ptr [esp + 4]
    mov ebx, esi
    mov edx, edi
    mov ebp, esi
    call write_
    cmp eax, esi
    je file_lib_at_0265
    mov eax, dword ptr [esp]
    mov edx, dword ptr [eax + _FileNames]
    push edx
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 19148
    call Error_
    add esp, 0xc
file_lib_at_0265:
    add edi, ebp
    sub ecx, ebp
    jne file_lib_at_0229
file_lib_at_026b:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    nop
LoadFile_:
    push ebx
    push ecx
    push esi
    mov ebx, edx
    xor edx, edx
    call SafeOpenRead_
    mov esi, eax
    call filelength_
    mov ecx, eax
    call SafeMalloc_
    mov edx, eax
    mov dword ptr [ebx], eax
    mov ebx, ecx
    mov eax, esi
    call SafeRead_
    mov eax, esi
    call SafeClose_
    mov eax, ecx
    pop esi
    pop ecx
    pop ebx
    ret
SaveFile_:
    push ecx
    push esi
    mov esi, edx
    xor edx, edx
    call SafeOpenWrite_
    mov edx, esi
    mov ecx, eax
    call SafeWrite_
    mov eax, ecx
    call SafeClose_
    pop esi
    pop ecx
    ret
    {load} mov eax, eax
GetPathFromEnvironment_:
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, eax
    mov eax, edx
    call getenv_
    mov esi, eax
    test eax, eax
    {disp32} je file_lib_at_0362
    mov edi, ebp
    push edi
file_lib_at_02e2:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je file_lib_at_02fa
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne file_lib_at_02e2
file_lib_at_02fa:
    pop edi
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    movsx eax, byte ptr [ecx + ebp]
    cmp eax, 0x5c
    je file_lib_at_0337
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 19196
    mov edi, ebp
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
file_lib_at_031e:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je file_lib_at_0336
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne file_lib_at_031e
file_lib_at_0336:
    pop edi
file_lib_at_0337:
    mov esi, ebx
    mov edi, ebp
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
file_lib_at_0344:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je file_lib_at_035c
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne file_lib_at_0344
file_lib_at_035c:
    pop edi
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
file_lib_at_0362:
    mov esi, ebx
    mov edi, ebp
    push edi
file_lib_at_0367:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je file_lib_at_037f
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne file_lib_at_0367
file_lib_at_037f:
    pop edi
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    {disp8} lea eax, [eax]
DefaultExtension_:
    push ebx
    push ecx
    push esi
    push edi
    mov ebx, eax
    mov edi, eax
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    add ecx, ebx
    lea esi, [ecx - 1]
file_lib_at_039f:
    movsx edi, byte ptr [esi]
    cmp edi, 0x5c
    je file_lib_at_03b3
    cmp esi, ebx
    je file_lib_at_03b3
    cmp edi, 0x2e
    je file_lib_at_03d9
    dec esi
    jmp file_lib_at_039f
file_lib_at_03b3:
    mov esi, edx
    mov edi, ebx
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
file_lib_at_03c0:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je file_lib_at_03d8
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne file_lib_at_03c0
file_lib_at_03d8:
    pop edi
file_lib_at_03d9:
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
DefaultPath_:
    push ebx
    push ecx
    push esi
    push edi
    {noimm8s} sub esp, 0x80
    mov ebx, eax
    movsx esi, byte ptr [eax]
    cmp esi, 0x5c
    je file_lib_at_0454
    mov edi, esp
    mov esi, eax
    push edi
file_lib_at_03f9:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je file_lib_at_0411
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne file_lib_at_03f9
file_lib_at_0411:
    pop edi
    mov esi, edx
    mov edi, ebx
    push edi
file_lib_at_0417:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je file_lib_at_042f
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne file_lib_at_0417
file_lib_at_042f:
    pop edi
    mov esi, esp
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
file_lib_at_043b:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je file_lib_at_0453
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne file_lib_at_043b
file_lib_at_0453:
    pop edi
file_lib_at_0454:
    {noimm8s} add esp, 0x80
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    nop
ExtractFileBase_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, eax
    mov esi, edx
    mov edi, eax
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    add ecx, ebp
    dec ecx
    cmp ecx, ebp
    je file_lib_at_048a
file_lib_at_047c:
    movsx eax, byte ptr [ecx - 1]
    cmp eax, 0x5c
    je file_lib_at_048a
    dec ecx
    cmp ecx, ebp
    jne file_lib_at_047c
file_lib_at_048a:
    {noimm8s} mov ebx, 8
    mov eax, esi
    xor edx, edx
    call memset_
    mov ah, byte ptr [ecx]
    xor edx, edx
    test ah, ah
    je file_lib_at_04ce
file_lib_at_04a0:
    movsx eax, byte ptr [ecx]
    cmp eax, 0x2e
    je file_lib_at_04ce
    inc edx
    cmp edx, 9
    jne file_lib_at_04bc
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 19200
    call Error_
    add esp, 8
file_lib_at_04bc:
    movsx eax, byte ptr [ecx]
    inc ecx
    call _toupper_
    mov byte ptr [esi], al
    mov bl, byte ptr [ecx]
    inc esi
    test bl, bl
    jne file_lib_at_04a0
file_lib_at_04ce:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
GetPath_:
    push ebx
    push ecx
    push esi
    mov ebx, eax
    movsx eax, byte ptr [eax]
    xor esi, esi
    xor ecx, ecx
    cmp eax, 0x5c
    jne file_lib_at_04e6
    inc ebx
file_lib_at_04e6:
    test esi, esi
    jne file_lib_at_051a
    mov al, byte ptr [ebx]
    inc ecx
    mov byte ptr [edx], al
    cmp ecx, 8
    jle file_lib_at_0503
    push 8
    {noimm8s} push OFFSET FLAT:__nullarea + 19232
    call Error_
    add esp, 8
file_lib_at_0503:
    movsx eax, byte ptr [ebx + 1]
    inc ebx
    inc edx
    cmp eax, 0x5c
    je file_lib_at_0513
    cmp byte ptr [ebx], 0
    jne file_lib_at_04e6
file_lib_at_0513:
    {noimm8s} mov esi, 1
    jmp file_lib_at_04e6
file_lib_at_051a:
    mov eax, ebx
    mov byte ptr [edx], 0
    pop esi
    pop ecx
    pop ebx
    ret
    nop
OpenSoftwareError_:
    push ebx
    push edx
    cmp dword ptr [_SoftwareErrorStarted], 0
    jne file_lib_at_0551
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 19288
    {noimm8s} mov ebx, 1
    call SafeOpenWrite_
    mov dword ptr [_SoftwareErrorHandle], eax
    mov dword ptr [_SoftwareErrorStarted], ebx
    pop edx
    pop ebx
    ret
file_lib_at_0551:
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 19288
    call SafeOpenAppend_
    mov dword ptr [_SoftwareErrorHandle], eax
    pop edx
    pop ebx
    ret
CloseSoftwareError_:
    mov eax, dword ptr [_SoftwareErrorHandle]
    {disp8} lea eax, [eax]
SafeClose_:
    push ebx
    push ecx
    push edx
    mov edx, eax
    call close_
    lea ebx, [edx*4]
    test eax, eax
    {disp32} je file_lib_at_0171
    cmp edx, 0x14
    {disp32} jge file_lib_at_0160
    mov ecx, dword ptr [ebx + _FileNames]
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 19032
    call Error_
    add esp, 8
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
SoftwareError_:
    push ebx
    push ecx
    push edx
    push edi
    {noimm8s} sub esp, 0x194
    lea eax, [esp + 0x1ac]
    lea ebx, [esp + 0x190]
    mov edx, dword ptr [esp + 0x1a8]
    mov dword ptr [esp + 0x190], eax
    mov eax, esp
    call vsprintf_
    xor edx, edx
    mov edi, esp
    mov dword ptr [esp + 0x190], edx
    call OpenSoftwareError_
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, esp
    mov eax, dword ptr [_SoftwareErrorHandle]
    mov ebx, ecx
    call SafeWrite_
    mov eax, dword ptr [_SoftwareErrorHandle]
    call SafeClose_
    {noimm8s} add esp, 0x194
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
