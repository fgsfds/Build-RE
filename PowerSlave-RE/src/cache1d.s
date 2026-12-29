# Reconstructed cache1d.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
initcache_:
    push ebx
    mov ebx, eax
    {noimm8s} mov eax, 1
    call uninitcache_
    mov dword ptr [_cachesize], edx
    xor edx, edx
    mov dword ptr [_cachestart], ebx
    mov dword ptr [_cacheplc], edx
    mov dword ptr [_cachelistplc], edx
    mov dword ptr [_cachelistend], edx
    pop ebx
    ret
uninitcache_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 4
    mov byte ptr [esp], al
    mov esi, dword ptr [_cachelistend]
cache1d_at_003f:
    mov edx, dword ptr [_cachelistplc]
    cmp esi, edx
    je cache1d_at_00b4
    shl edx, 2
    mov ebx, dword ptr [edx + _cachelock]
    cmp byte ptr [ebx], 0
    je cache1d_at_005d
    cmp byte ptr [esp], 0
    je cache1d_at_0071
cache1d_at_005d:
    mov eax, dword ptr [_cachelistplc]
    mov eax, dword ptr [eax*4 + _handleptr]
    {noimm8s} mov dword ptr [eax], 0
    jmp cache1d_at_00a2
cache1d_at_0071:
    mov eax, dword ptr [_cachelistend]
    inc eax
    mov ecx, dword ptr [edx + _handleptr]
    mov edx, dword ptr [edx + _cacheleng]
    mov dword ptr [eax*4 + _cacheleng + 16380], ecx
    mov dword ptr [eax*4 + _filepos + 252], ebx
    mov dword ptr [eax*4 + _cachelock + 16380], edx
    {noimm8s} and eax, 0xfff
    mov dword ptr [_cachelistend], eax
cache1d_at_00a2:
    mov eax, dword ptr [_cachelistplc]
    inc eax
    {noimm8s} and eax, 0xfff
    mov dword ptr [_cachelistplc], eax
    jmp cache1d_at_003f
cache1d_at_00b4:
    add esp, 4
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
allocache_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov ebp, eax
    mov ecx, edx
    mov dword ptr [esp], ebx
    mov edx, dword ptr [_cachesize]
    cmp ecx, edx
    jle cache1d_at_00f9
    push ebx
    push eax
    push ecx
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 15144
    call printf_
    add esp, 0x14
    {noimm8s} push OFFSET FLAT:__nullarea + 15212
    call printf_
    add esp, 4
    xor eax, eax
    call exit_
cache1d_at_00f9:
    mov ebx, dword ptr [_cachelistplc]
cache1d_at_00ff:
    mov eax, dword ptr [_cachelistplc]
    cmp eax, dword ptr [_cachelistend]
    {disp32} je cache1d_at_01bb
    mov eax, dword ptr [_cacheplc]
    mov edx, dword ptr [_cachesize]
    add eax, ecx
    cmp eax, edx
    jle cache1d_at_0165
    mov edi, dword ptr [_cachestart]
    mov edx, dword ptr [_cacheplc]
    mov esi, dword ptr [_cachelistend]
cache1d_at_0133:
    mov eax, dword ptr [_cachelistplc]
    cmp eax, esi
    je cache1d_at_015d
    mov eax, dword ptr [eax*4 + _handleptr]
    mov eax, dword ptr [eax]
    sub eax, edi
    cmp eax, edx
    jl cache1d_at_015d
    mov eax, dword ptr [_cachelistplc]
    inc eax
    {noimm8s} and eax, 0xfff
    mov dword ptr [_cachelistplc], eax
    jmp cache1d_at_0133
cache1d_at_015d:
    xor esi, esi
    mov dword ptr [_cacheplc], esi
cache1d_at_0165:
    mov eax, dword ptr [_cachelistplc]
    shl eax, 2
    mov edx, dword ptr [eax + _handleptr]
    mov edi, dword ptr [_cachestart]
    mov edx, dword ptr [edx]
    mov esi, dword ptr [eax + _cacheleng]
    sub edx, edi
    mov edi, dword ptr [_cacheplc]
    add esi, edx
    cmp esi, edi
    jle cache1d_at_01bb
    add edi, ecx
    cmp edx, edi
    jge cache1d_at_01bb
    mov eax, dword ptr [eax + _cachelock]
    cmp byte ptr [eax], 0
    je cache1d_at_01a6
    mov dword ptr [_cacheplc], esi
cache1d_at_01a6:
    mov eax, dword ptr [_cachelistplc]
    inc eax
    {noimm8s} and eax, 0xfff
    mov dword ptr [_cachelistplc], eax
    {disp32} jmp cache1d_at_00ff
cache1d_at_01bb:
    cmp ebx, dword ptr [_cachelistplc]
    {disp32} je cache1d_at_0269
    mov eax, ebx
    shl eax, 2
    mov edx, dword ptr [eax + _handleptr]
    mov esi, dword ptr [_cachestart]
    mov edx, dword ptr [edx]
    sub edx, esi
    mov esi, dword ptr [eax + _cacheleng]
    mov edi, dword ptr [_cacheplc]
    add esi, edx
    cmp esi, edi
    jle cache1d_at_0223
    lea esi, [edi + ecx]
    cmp edx, esi
    jge cache1d_at_0223
    mov eax, dword ptr [eax + _cachelock]
    cmp byte ptr [eax], 0
    je cache1d_at_0214
    {noimm8s} push OFFSET FLAT:__nullarea + 15245
    call printf_
    add esp, 4
    xor eax, eax
    call exit_
cache1d_at_0214:
    mov eax, dword ptr [ebx*4 + _handleptr]
    {noimm8s} mov dword ptr [eax], 0
    jmp cache1d_at_025d
cache1d_at_0223:
    mov eax, dword ptr [_cachelistend]
    inc eax
    mov esi, dword ptr [ebx*4 + _handleptr]
    mov edx, dword ptr [ebx*4 + _cachelock]
    mov dword ptr [eax*4 + _cacheleng + 16380], esi
    mov esi, dword ptr [ebx*4 + _cacheleng]
    mov dword ptr [eax*4 + _filepos + 252], edx
    mov dword ptr [eax*4 + _cachelock + 16380], esi
    {noimm8s} and eax, 0xfff
    mov dword ptr [_cachelistend], eax
cache1d_at_025d:
    inc ebx
    {noimm8s} and ebx, 0xfff
    {disp32} jmp cache1d_at_01bb
cache1d_at_0269:
    mov eax, dword ptr [_cachelistend]
    mov edx, dword ptr [_cacheplc]
    mov dword ptr [eax*4 + _handleptr], ebp
    mov eax, dword ptr [_cachestart]
    add eax, edx
    {disp8} mov dword ptr [ebp], eax
    mov eax, dword ptr [_cachelistend]
    mov ebx, dword ptr [_cacheplc]
    inc eax
    mov edx, dword ptr [esp]
    add ebx, ecx
    mov dword ptr [eax*4 + _cachelock + 16380], ecx
    mov dword ptr [eax*4 + _filepos + 252], edx
    {noimm8s} and eax, 0xfff
    mov dword ptr [_cacheplc], ebx
    mov dword ptr [_cachelistend], eax
cache1d_at_02b4:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
initgroupfile_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 0x10
    mov ebx, eax
    call uninitgroupfile_
    {noimm8s} mov ecx, 0xffffffff
    xor edx, edx
    jmp cache1d_at_02db
cache1d_at_02d3:
    inc edx
    mov dword ptr [edx*4 + _showinvisibility + 50], ecx
cache1d_at_02db:
    cmp edx, 0x40
    jl cache1d_at_02d3
    {noimm8s} push 0x100
    {noimm8s} push 0x202
    push ebx
    call open_
    add esp, 0xc
    mov dword ptr [_groupfil], eax
    cmp eax, -1
    {disp32} je cache1d_at_04b1
    xor edx, edx
    {noimm8s} mov ebx, 0x10
    mov dword ptr [_groupfilpos], edx
    mov edx, esp
    call read_
    xor eax, eax
    mov al, byte ptr [esp]
    cmp eax, 0x4b
    {disp32} jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 1]
    cmp eax, 0x65
    {disp32} jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 2]
    cmp eax, 0x6e
    {disp32} jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 3]
    cmp eax, 0x53
    jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 4]
    cmp eax, 0x69
    jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 5]
    cmp eax, 0x6c
    jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 6]
    cmp eax, 0x76
    jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 7]
    cmp eax, 0x65
    jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 8]
    cmp eax, 0x72
    jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 9]
    cmp eax, 0x6d
    jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 0xa]
    cmp eax, 0x61
    jne cache1d_at_03a4
    xor eax, eax
    mov al, byte ptr [esp + 0xb]
    cmp eax, 0x6e
    je cache1d_at_03c0
cache1d_at_03a4:
    mov eax, dword ptr [_groupfil]
    {noimm8s} mov ebx, 0xffffffff
    call close_
    mov dword ptr [_groupfil], ebx
    mov ecx, ebx
    {disp32} jmp cache1d_at_04b7
cache1d_at_03c0:
    xor eax, eax
    xor edx, edx
    mov al, byte ptr [esp + 0xd]
    mov dl, byte ptr [esp + 0xc]
    shl eax, 8
    add eax, edx
    xor edx, edx
    mov dl, byte ptr [esp + 0xe]
    shl edx, 0x10
    add edx, eax
    xor eax, eax
    mov al, byte ptr [esp + 0xf]
    shl eax, 0x18
    add edx, eax
    mov eax, edx
    shl eax, 4
    mov dword ptr [_numfiles], edx
    call _nmalloc_
    mov dword ptr [_filelist], eax
    test eax, eax
    jne cache1d_at_0414
    {noimm8s} push OFFSET FLAT:__nullarea + 15273
    call printf_
    add esp, 4
    xor eax, eax
    call exit_
cache1d_at_0414:
    mov eax, dword ptr [_numfiles]
    inc eax
    shl eax, 2
    call _nmalloc_
    mov dword ptr [_fileoffs], eax
    test eax, eax
    jne cache1d_at_043f
    {noimm8s} push OFFSET FLAT:__nullarea + 15317
    call printf_
    add esp, 4
    xor eax, eax
    call exit_
cache1d_at_043f:
    mov ebx, dword ptr [_numfiles]
    mov edx, dword ptr [_filelist]
    mov eax, dword ptr [_groupfil]
    shl ebx, 4
    call read_
    xor ebx, ebx
    xor edx, edx
    jmp cache1d_at_049d
cache1d_at_045e:
    mov ecx, edx
    mov eax, dword ptr [_filelist]
    shl ecx, 4
    add eax, ecx
    xor ecx, ecx
    mov cl, byte ptr [eax + 0xd]
    movzx esi, byte ptr [eax + 0xc]
    shl ecx, 8
    add esi, ecx
    xor ecx, ecx
    mov cl, byte ptr [eax + 0xe]
    shl ecx, 0x10
    add esi, ecx
    xor ecx, ecx
    mov cl, byte ptr [eax + 0xf]
    mov byte ptr [eax + 0xc], 0
    shl ecx, 0x18
    mov eax, dword ptr [_fileoffs]
    add ecx, esi
    mov esi, edx
    inc edx
    mov dword ptr [eax + esi*4], ebx
    add ebx, ecx
cache1d_at_049d:
    mov esi, dword ptr [_numfiles]
    cmp edx, esi
    jl cache1d_at_045e
    mov eax, dword ptr [_fileoffs]
    mov edx, esi
    mov dword ptr [eax + edx*4], ebx
cache1d_at_04b1:
    mov ecx, dword ptr [_groupfil]
cache1d_at_04b7:
    mov eax, ecx
    add esp, 0x10
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
uninitgroupfile_:
    push ebx
    cmp dword ptr [_groupfil], -1
    je cache1d_at_04f4
    mov eax, dword ptr [_filelist]
    call _nfree_
    mov eax, dword ptr [_fileoffs]
    call _nfree_
    mov eax, dword ptr [_groupfil]
    {noimm8s} mov ebx, 0xffffffff
    call close_
    mov dword ptr [_groupfil], ebx
cache1d_at_04f4:
    pop ebx
    ret
kopen4load_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov edi, eax
    {noimm8s} mov ebp, 0x3f
cache1d_at_0505:
    mov esi, ebp
    shl esi, 2
    mov ebx, dword ptr [esi + _filehandle]
    cmp ebx, -1
    je cache1d_at_0530
    dec ebp
    test ebp, ebp
    jge cache1d_at_0505
    {noimm8s} push OFFSET FLAT:__nullarea + 15361
    call printf_
    add esp, 4
    xor eax, eax
    call exit_
    jmp cache1d_at_0505
cache1d_at_0530:
    test dl, dl
    jne cache1d_at_0559
    {noimm8s} push 0x200
    push edi
    call open_
    add esp, 8
    cmp eax, ebx
    je cache1d_at_0559
    mov dword ptr [esi + _filehandle], eax
    mov dword ptr [esi + _filepos], ebx
    mov ebx, ebp
    {disp32} jmp cache1d_at_0576
cache1d_at_0559:
    cmp dword ptr [_groupfil], -1
    {disp32} je cache1d_at_0571
    mov esi, dword ptr [_numfiles]
cache1d_at_056c:
    dec esi
    test esi, esi
    jge cache1d_at_0581
cache1d_at_0571:
    {noimm8s} mov ebx, 0xffffffff
cache1d_at_0576:
    mov eax, ebx
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
cache1d_at_0581:
    xor dl, dl
    xor eax, eax
    mov byte ptr [esp], dl
cache1d_at_0588:
    lea edx, [edi + eax]
    mov bl, byte ptr [edx]
    test bl, bl
    je cache1d_at_05d8
    cmp eax, 0xd
    jge cache1d_at_05d8
    mov dh, bl
    xor ebx, ebx
    mov bl, dh
    cmp ebx, 0x61
    jl cache1d_at_05a9
    cmp ebx, 0x7b
    jg cache1d_at_05a9
    sub dh, 0x20
cache1d_at_05a9:
    mov ebx, esi
    shl ebx, 4
    lea ecx, [ebx + eax]
    mov ebx, dword ptr [_filelist]
    mov dl, byte ptr [ecx + ebx]
    xor ebx, ebx
    mov bl, dl
    cmp ebx, 0x61
    jl cache1d_at_05cb
    cmp ebx, 0x7b
    jg cache1d_at_05cb
    sub dl, 0x20
cache1d_at_05cb:
    cmp dh, dl
    je cache1d_at_05d5
    mov byte ptr [esp], 1
    jmp cache1d_at_05d8
cache1d_at_05d5:
    inc eax
    jmp cache1d_at_0588
cache1d_at_05d8:
    cmp byte ptr [esp], 0
    jne cache1d_at_056c
    mov ebx, ebp
    xor edx, edx
    mov dword ptr [ebp*4 + _filehandle], esi
    mov dword ptr [ebp*4 + _filepos], edx
    jmp cache1d_at_0576
kread_:
    push ecx
    push esi
    push edi
    push ebp
    push eax
    mov edi, edx
    mov esi, ebx
    mov ecx, eax
    shl ecx, 2
    mov edx, dword ptr [ecx + _filepos]
    mov ebp, dword ptr [ecx + _filehandle]
    test edx, edx
    jge cache1d_at_061e
    mov edx, edi
    mov eax, ebp
    call read_
    {disp32} jmp cache1d_at_02b4
cache1d_at_061e:
    cmp dword ptr [_groupfil], -1
    {disp32} je cache1d_at_06bf
    mov edx, dword ptr [_fileoffs]
    mov eax, ebp
    mov eax, dword ptr [edx + eax*4]
    mov edx, dword ptr [ecx + _filepos]
    mov ebx, dword ptr [_groupfilpos]
    lea ecx, [eax + edx]
    cmp ecx, ebx
    je cache1d_at_0667
    mov edx, dword ptr [_numfiles]
    inc edx
    mov eax, dword ptr [_groupfil]
    shl edx, 4
    xor ebx, ebx
    add edx, ecx
    call _lseek_
    mov dword ptr [_groupfilpos], ecx
cache1d_at_0667:
    mov edx, dword ptr [_fileoffs]
    mov eax, ebp
    mov ecx, dword ptr [edx + eax*4 + 4]
    mov ebp, dword ptr [edx + eax*4]
    mov edx, ecx
    mov ecx, dword ptr [esp]
    sub edx, ebp
    sub edx, dword ptr [ecx*4 + _filepos]
    mov eax, esi
    call min_
    mov esi, dword ptr [_groupfil]
    mov ebx, eax
    mov edx, edi
    mov eax, esi
    call read_
    mov ebx, dword ptr [_groupfilpos]
    mov edx, dword ptr [ecx*4 + _filepos]
    add ebx, eax
    add edx, eax
    mov dword ptr [_groupfilpos], ebx
    mov dword ptr [ecx*4 + _filepos], edx
    {disp32} jmp cache1d_at_02b4
cache1d_at_06bf:
    xor eax, eax
    {disp32} jmp cache1d_at_02b4
klseek_:
    push ecx
    push esi
    push edi
    mov ecx, eax
    shl eax, 2
    mov esi, dword ptr [eax + _filepos]
    test esi, esi
    jge cache1d_at_06e7
    mov eax, dword ptr [eax + _filehandle]
    call _lseek_
    mov ebx, eax
    jmp cache1d_at_073a
cache1d_at_06e7:
    mov edi, dword ptr [_groupfil]
    cmp edi, -1
    je cache1d_at_0738
    cmp ebx, 1
    jb cache1d_at_0700
    jbe cache1d_at_0726
    cmp ebx, 2
    je cache1d_at_070c
    jmp cache1d_at_072f
cache1d_at_0700:
    test ebx, ebx
    jne cache1d_at_072f
cache1d_at_0704:
    mov dword ptr [eax + _filepos], edx
    jmp cache1d_at_072f
cache1d_at_070c:
    mov esi, dword ptr [eax + _filehandle]
    mov ebx, dword ptr [_fileoffs]
    shl esi, 2
    add ebx, esi
    mov esi, dword ptr [ebx + 4]
    sub esi, dword ptr [ebx]
    add edx, esi
    jmp cache1d_at_0704
cache1d_at_0726:
    lea ebx, [esi + edx]
    mov dword ptr [eax + _filepos], ebx
cache1d_at_072f:
    mov ebx, dword ptr [ecx*4 + _filepos]
    jmp cache1d_at_073a
cache1d_at_0738:
    mov ebx, edi
cache1d_at_073a:
    mov eax, ebx
    pop edi
    pop esi
    pop ecx
    ret
kfilelength_:
    push ebx
    push edx
    shl eax, 2
    cmp dword ptr [eax + _filepos], 0
    jge cache1d_at_075c
    mov eax, dword ptr [eax + _filehandle]
    call filelength_
    pop edx
    pop ebx
    ret
cache1d_at_075c:
    mov edx, dword ptr [eax + _filehandle]
    mov eax, dword ptr [_fileoffs]
    shl edx, 2
    add eax, edx
    mov edx, dword ptr [eax + 4]
    mov ebx, dword ptr [eax]
    mov eax, edx
    sub eax, ebx
    pop edx
    pop ebx
    ret
kclose_:
    push edx
    mov edx, eax
    shl eax, 2
    cmp dword ptr [eax + _filepos], 0
    jge cache1d_at_0792
    mov eax, dword ptr [eax + _filehandle]
    call close_
cache1d_at_0792:
    {noimm8s} mov dword ptr [edx*4 + _filehandle], 0xffffffff
    pop edx
    ret
    # Regenerate the zero-filled module tail to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
