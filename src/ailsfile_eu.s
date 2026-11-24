# Reconstructed ailsfile.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
AILSFILE_start_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    jne ailsfile_at_0028
    {noimm8s} push OFFSET FLAT:AILSFILE_end_
    {noimm8s} push OFFSET FLAT:AILSFILE_start_
    call _VMM_lock_range
    add esp, 8
    {noimm8s} mov dword ptr [_locked], 1
ailsfile_at_0028:
    pop edx
    pop ecx
    pop ebx
    ret
_AIL_VOC_block_len:
    mov eax, dword ptr [esp + 4]
    mov eax, dword ptr [eax]
    shr eax, 8
    ret
_AIL_VOC_terminate:
    push esi
    mov esi, dword ptr [esp + 8]
    cmp dword ptr [esi + 0x874], 0
    je ailsfile_at_004e
    push esi
    call dword ptr [esi + 0x874]
    add esp, 4
ailsfile_at_004e:
    cmp dword ptr [esi + 0x88c], 0
    jle ailsfile_at_0060
    push esi
    call _AIL_release_sample_handle
    add esp, 4
ailsfile_at_0060:
    {noimm8s} mov dword ptr [esi + 0x88c], 0xffffffff
    pop esi
    ret
ailsfile_dispatch_006c:
    .long ailsfile_at_00c2
ailsfile_dispatch_0070:
    .long ailsfile_at_00cf
ailsfile_dispatch_0074:
    .long ailsfile_at_02e8
ailsfile_dispatch_0078:
    .long ailsfile_at_02e8
ailsfile_dispatch_007c:
    .long ailsfile_at_013b
ailsfile_dispatch_0080:
    .long ailsfile_at_02e8
ailsfile_dispatch_0084:
    .long ailsfile_at_016c
ailsfile_dispatch_0088:
    .long ailsfile_at_0183
ailsfile_dispatch_008c:
    .long ailsfile_at_01ad
ailsfile_dispatch_0090:
    .long ailsfile_at_0237
_AIL_process_VOC_block:
    push esi
    push edi
    push ebp
    mov esi, dword ptr [esp + 0x10]
    xor ebp, ebp
ailsfile_at_009d:
    test ebp, ebp
    {disp32} jne ailsfile_at_00cb
    mov edi, dword ptr [esi + 0x878]
    mov al, byte ptr [edi]
    cmp al, 9
    {disp32} ja ailsfile_at_02e8
    {noimm8s} and eax, 0xff
    jmp dword ptr cs:[eax*4 + ailsfile_dispatch_006c]
ailsfile_at_00c2:
    push esi
    call _AIL_VOC_terminate
    add esp, 4
ailsfile_at_00cb:
    pop ebp
    pop edi
    pop esi
    ret
ailsfile_at_00cf:
    cmp dword ptr [esi + 0x888], 0
    {disp32} je ailsfile_at_02e8
    push edi
    call _AIL_VOC_block_len
    add esp, 4
    sub eax, 2
    push eax
    lea eax, [edi + 6]
    push eax
    push esi
    call _AIL_set_sample_address
    add esp, 0xc
    xor eax, eax
    mov al, byte ptr [edi + 4]
    {noimm8s} mov ebp, 0x100
    sub ebp, eax
    xor edx, edx
    {noimm8s} mov eax, 0xf4240
    div ebp
    push eax
    push esi
    call _AIL_set_sample_playback_rate
    add esp, 8
    push 0
    push 0
    push esi
    call _AIL_set_sample_type
ailsfile_at_011f:
    add esp, 0xc
    cmp dword ptr [esp + 0x14], 0
    {disp32} je ailsfile_at_02e3
    push esi
    call _AIL_start_sample
    add esp, 4
    {disp32} jmp ailsfile_at_02e3
ailsfile_at_013b:
    mov ecx, dword ptr [esi + 0x884]
    cmp ecx, -1
    {disp32} je ailsfile_at_02e8
    movsx eax, word ptr [edi + 4]
    cmp eax, ecx
    jne ailsfile_at_0161
    {noimm8s} mov dword ptr [esi + 0x888], 1
    {disp32} jmp ailsfile_at_02e8
ailsfile_at_0161:
    mov dword ptr [esi + 0x888], ebp
    {disp32} jmp ailsfile_at_02e8
ailsfile_at_016c:
    mov dword ptr [esi + 0x87c], edi
    xor eax, eax
    mov ax, word ptr [edi + 4]
    mov dword ptr [esi + 0x880], eax
    {disp32} jmp ailsfile_at_02e8
ailsfile_at_0183:
    mov ebx, dword ptr [esi + 0x880]
    {noimm8s} cmp ebx, 0xffff
    je ailsfile_at_01a2
    lea edx, [ebx - 1]
    mov dword ptr [esi + 0x880], edx
    test ebx, ebx
    {disp32} je ailsfile_at_02e8
ailsfile_at_01a2:
    mov edi, dword ptr [esi + 0x87c]
    {disp32} jmp ailsfile_at_02e8
ailsfile_at_01ad:
    cmp dword ptr [esi + 0x888], 0
    {disp32} je ailsfile_at_02e8
    cmp byte ptr [edi + 7], 0
    je ailsfile_at_01e2
    push ebp
    push 2
    push esi
    call _AIL_set_sample_type
    add esp, 0xc
    xor eax, eax
    mov ax, word ptr [edi + 4]
    {noimm8s} mov ebp, 0x10000
    sub ebp, eax
    xor edx, edx
    {noimm8s} mov eax, 0x7a12000
    jmp ailsfile_at_0201
ailsfile_at_01e2:
    push ebp
    push ebp
    push esi
    call _AIL_set_sample_type
    add esp, 0xc
    movzx ebp, word ptr [edi + 4]
    {noimm8s} mov eax, 0x10000
    sub eax, ebp
    mov ebp, eax
    xor edx, edx
    {noimm8s} mov eax, 0xf424000
ailsfile_at_0201:
    div ebp
    push eax
    push esi
    call _AIL_set_sample_playback_rate
    add esp, 8
    push edi
    call _AIL_VOC_block_len
    add esp, 4
    add edi, eax
    add edi, 4
    push edi
    call _AIL_VOC_block_len
    add esp, 4
    sub eax, 2
    push eax
    lea eax, [edi + 6]
    push eax
    push esi
    call _AIL_set_sample_address
    {disp32} jmp ailsfile_at_011f
ailsfile_at_0237:
    cmp dword ptr [esi + 0x888], 0
    {disp32} je ailsfile_at_02e8
    push edi
    call _AIL_VOC_block_len
    add esp, 4
    sub eax, 0xc
    push eax
    lea eax, [edi + 0x10]
    push eax
    push esi
    call _AIL_set_sample_address
    add esp, 0xc
    mov ebx, dword ptr [edi + 4]
    push ebx
    push esi
    call _AIL_set_sample_playback_rate
    add esp, 8
    xor eax, eax
    mov al, byte ptr [edi + 9]
    cmp eax, 1
    jne ailsfile_at_0280
    cmp word ptr [edi + 0xa], 0
    jne ailsfile_at_0280
    push ebp
    push ebp
    jmp ailsfile_at_02ca
ailsfile_at_0280:
    xor eax, eax
    mov al, byte ptr [edi + 9]
    cmp eax, 2
    jne ailsfile_at_0296
    cmp word ptr [edi + 0xa], 0
    jne ailsfile_at_0296
    push 0
    push eax
    jmp ailsfile_at_02ca
ailsfile_at_0296:
    xor eax, eax
    mov al, byte ptr [edi + 9]
    cmp eax, 1
    jne ailsfile_at_02b1
    xor eax, eax
    mov ax, word ptr [edi + 0xa]
    cmp eax, 4
    jne ailsfile_at_02b1
    push 1
    push 1
    jmp ailsfile_at_02ca
ailsfile_at_02b1:
    xor eax, eax
    mov al, byte ptr [edi + 9]
    cmp eax, 2
    jne ailsfile_at_02d3
    xor eax, eax
    mov ax, word ptr [edi + 0xa]
    cmp eax, 4
    jne ailsfile_at_02d3
    push 1
    push 3
ailsfile_at_02ca:
    push esi
    call _AIL_set_sample_type
    add esp, 0xc
ailsfile_at_02d3:
    cmp dword ptr [esp + 0x14], 0
    je ailsfile_at_02e3
    push esi
    call _AIL_start_sample
    add esp, 4
ailsfile_at_02e3:
    {noimm8s} mov ebp, 1
ailsfile_at_02e8:
    push edi
    call _AIL_VOC_block_len
    add esp, 4
    add eax, edi
    add eax, 4
    mov dword ptr [esi + 0x878], eax
    {disp32} jmp ailsfile_at_009d
_AIL_VOC_EOS:
    push 1
    mov edx, dword ptr [esp + 8]
    push edx
    call _AIL_process_VOC_block
    add esp, 8
    ret
_AIL_process_WAV_image:
    push esi
    push edi
    mov edi, dword ptr [esp + 0x10]
    mov esi, dword ptr [esp + 0xc]
    add esi, 0xc
ailsfile_at_031e:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 22840
    mov eax, esi
    call _strnicmp_
    test eax, eax
    je ailsfile_at_0345
    mov eax, dword ptr [esi + 4]
    add eax, esi
    mov esi, dword ptr [esi + 4]
    and esi, 1
    add eax, 8
    add esi, eax
    jmp ailsfile_at_031e
ailsfile_at_0345:
    movsx eax, word ptr [esi + 0xa]
    cmp eax, 1
    jne ailsfile_at_035d
    movsx eax, word ptr [esi + 0x16]
    cmp eax, 8
    jne ailsfile_at_035d
    push 0
    push 0
    jmp ailsfile_at_03a3
ailsfile_at_035d:
    movsx eax, word ptr [esi + 0xa]
    cmp eax, 2
    jne ailsfile_at_0375
    movsx eax, word ptr [esi + 0x16]
    cmp eax, 8
    jne ailsfile_at_0375
    push 0
    push 2
    jmp ailsfile_at_03a3
ailsfile_at_0375:
    movsx eax, word ptr [esi + 0xa]
    cmp eax, 1
    jne ailsfile_at_038d
    movsx eax, word ptr [esi + 0x16]
    cmp eax, 0x10
    jne ailsfile_at_038d
    push 1
    push 1
    jmp ailsfile_at_03a3
ailsfile_at_038d:
    movsx eax, word ptr [esi + 0xa]
    cmp eax, 2
    jne ailsfile_at_03ac
    movsx eax, word ptr [esi + 0x16]
    cmp eax, 0x10
    jne ailsfile_at_03ac
    push 1
    push 3
ailsfile_at_03a3:
    push edi
    call _AIL_set_sample_type
    add esp, 0xc
ailsfile_at_03ac:
    mov edx, dword ptr [esi + 0xc]
    push edx
    push edi
    call _AIL_set_sample_playback_rate
    add esp, 8
    mov esi, dword ptr [esp + 0xc]
    add esi, 0xc
ailsfile_at_03c0:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 22845
    mov eax, esi
    call _strnicmp_
    test eax, eax
    je ailsfile_at_03e7
    mov eax, dword ptr [esi + 4]
    add eax, esi
    mov esi, dword ptr [esi + 4]
    and esi, 1
    add eax, 8
    add esi, eax
    jmp ailsfile_at_03c0
ailsfile_at_03e7:
    mov ebx, dword ptr [esi + 4]
    push ebx
    add esi, 8
    push esi
    push edi
    call _AIL_set_sample_address
    add esp, 0xc
    pop edi
    pop esi
    ret
_AIL_API_allocate_file_sample:
    push esi
    push edi
    push ebp
    call AILSFILE_start_
    {noimm8s} mov ebx, 8
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 22850
    mov eax, dword ptr [esp + 0x14]
    call _strnicmp_
    test eax, eax
    jne ailsfile_at_041e
    xor ebp, ebp
    jmp ailsfile_at_0456
ailsfile_at_041e:
    mov eax, dword ptr [esp + 0x14]
    add eax, 8
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 22859
    call _strnicmp_
    test eax, eax
    je ailsfile_at_0451
    {noimm8s} mov ecx, 9
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 22864
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
ailsfile_at_044b:
    xor eax, eax
    pop ebp
    pop edi
    pop esi
    ret
ailsfile_at_0451:
    {noimm8s} mov ebp, 1
ailsfile_at_0456:
    mov edx, dword ptr [esp + 0x10]
    push edx
    call _AIL_allocate_sample_handle
    mov esi, eax
    add esp, 4
    mov edi, eax
    test eax, eax
    {disp32} je ailsfile_at_0522
    push eax
    call _AIL_init_sample
    add esp, 4
    {noimm8s} mov dword ptr [esi + 0x874], 0
    test ebp, ebp
    jbe ailsfile_at_048d
    cmp ebp, 1
    je ailsfile_at_04dc
    jmp ailsfile_at_04fe
ailsfile_at_048d:
    xor eax, eax
    mov ebp, dword ptr [esp + 0x14]
    mov ax, word ptr [ebp + 0x14]
    add ebp, eax
    mov dword ptr [esi + 0x878], ebp
    mov eax, dword ptr [esp + 0x18]
    mov dword ptr [esi + 0x884], eax
    cmp eax, -1
    sete al
    {noimm8s} and eax, 0xff
    mov dword ptr [esi + 0x888], eax
    {noimm8s} mov dword ptr [esi + 0x88c], 1
    {noimm8s} push OFFSET FLAT:_AIL_VOC_EOS
    push esi
    call _AIL_register_EOS_callback
    add esp, 8
    push 0
    push esi
    call _AIL_process_VOC_block
    jmp ailsfile_at_04fb
ailsfile_at_04dc:
    mov dword ptr [esi + 0x88c], ebp
    {noimm8s} push OFFSET FLAT:_AIL_VOC_terminate
    push esi
    call _AIL_register_EOS_callback
    add esp, 8
    push esi
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    call _AIL_process_WAV_image
ailsfile_at_04fb:
    add esp, 8
ailsfile_at_04fe:
    cmp dword ptr [edi + 0x88c], -1
    jne ailsfile_at_0520
    {noimm8s} mov ecx, 7
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 22902
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    {disp32} jmp ailsfile_at_044b
ailsfile_at_0520:
    mov eax, edi
ailsfile_at_0522:
    pop ebp
    pop edi
    pop esi
    ret
_AIL_API_set_sample_file:
    push esi
    push edi
    mov esi, dword ptr [esp + 0xc]
    mov ecx, dword ptr [esp + 0x10]
    {noimm8s} mov ebx, 8
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 22850
    mov eax, ecx
    call _strnicmp_
    test eax, eax
    je ailsfile_at_0578
    lea eax, [ecx + 8]
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 22859
    call _strnicmp_
    test eax, eax
    je ailsfile_at_0573
    {noimm8s} mov ecx, 9
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 22933
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
ailsfile_at_056e:
    xor eax, eax
    pop edi
    pop esi
    ret
ailsfile_at_0573:
    {noimm8s} mov eax, 1
ailsfile_at_0578:
    test eax, eax
    jbe ailsfile_at_0583
    cmp eax, 1
    je ailsfile_at_05c0
    jmp ailsfile_at_05d4
ailsfile_at_0583:
    xor eax, eax
    mov ax, word ptr [ecx + 0x14]
    add ecx, eax
    mov dword ptr [esi + 0x878], ecx
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [esi + 0x884], eax
    cmp eax, -1
    sete al
    {noimm8s} and eax, 0xff
    mov dword ptr [esi + 0x888], eax
    {noimm8s} mov dword ptr [esi + 0x88c], 0
    push 0
    push esi
    call _AIL_process_VOC_block
    jmp ailsfile_at_05d1
ailsfile_at_05c0:
    {noimm8s} mov dword ptr [esi + 0x88c], 0
    push esi
    push ecx
    call _AIL_process_WAV_image
ailsfile_at_05d1:
    add esp, 8
ailsfile_at_05d4:
    cmp dword ptr [esi + 0x88c], -1
    jne ailsfile_at_05f6
    {noimm8s} mov ecx, 7
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 22971
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    {disp32} jmp ailsfile_at_056e
ailsfile_at_05f6:
    {noimm8s} mov eax, 1
    pop edi
    pop esi
    ret
_AIL_API_register_EOF_callback:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailsfile_at_0607
    ret
ailsfile_at_0607:
    mov edx, dword ptr [eax + 0x874]
    mov ebx, dword ptr [esp + 8]
    mov dword ptr [eax + 0x874], ebx
    mov eax, edx
    ret
AILSFILE_end_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    je ailsfile_at_0640
    {noimm8s} push OFFSET FLAT:AILSFILE_end_
    {noimm8s} push OFFSET FLAT:AILSFILE_start_
    call _VMM_unlock_range
    add esp, 8
    xor ebx, ebx
    mov dword ptr [_locked], ebx
ailsfile_at_0640:
    pop edx
    pop ecx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
