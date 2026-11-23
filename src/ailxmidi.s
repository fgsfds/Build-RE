# Reconstructed ailxmidi.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.allow_index_reg
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
AILXMIDI_start_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    {disp32} jne ailxmidi_at_00f3
    {noimm8s} push OFFSET FLAT:AILXMIDI_end_
    {noimm8s} push OFFSET FLAT:AILXMIDI_start_
    call _VMM_lock_range
    add esp, 8
    {noimm8s} push 0x80
    {noimm8s} push OFFSET FLAT:_GTL_prefix
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_entry
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_S
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_i
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_n
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_sequence_done
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_q
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_t
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_channel
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_status
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_type
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_len
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_ptr
    call _VMM_lock
    {noimm8s} mov ebx, 1
    add esp, 8
    mov dword ptr [_locked], ebx
ailxmidi_at_00f3:
    pop edx
    pop ecx
    pop ebx
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx]
_XMI_message_size:
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0xf0
    {noimm8s} cmp eax, 0xb0
    jb ailxmidi_at_012f
    jbe ailxmidi_at_0149
    {noimm8s} cmp eax, 0xd0
    jb ailxmidi_at_0125
    jbe ailxmidi_at_014f
    {noimm8s} cmp eax, 0xe0
    je ailxmidi_at_0149
    xor eax, eax
    ret
ailxmidi_at_0125:
    {noimm8s} cmp eax, 0xc0
    je ailxmidi_at_014f
    xor eax, eax
    ret
ailxmidi_at_012f:
    {noimm8s} cmp eax, 0x90
    jb ailxmidi_at_0142
    jbe ailxmidi_at_0149
    {noimm8s} cmp eax, 0xa0
    je ailxmidi_at_0149
    xor eax, eax
    ret
ailxmidi_at_0142:
    {noimm8s} cmp eax, 0x80
    jne ailxmidi_at_0155
ailxmidi_at_0149:
    {noimm8s} mov eax, 3
    ret
ailxmidi_at_014f:
    {noimm8s} mov eax, 2
    ret
ailxmidi_at_0155:
    xor eax, eax
    ret
    {disp32} lea eax, [eax]
    {load} mov edx, edx
_XMI_flush_buffer:
    push esi
    sub esp, 0xc
    mov esi, dword ptr [esp + 0x14]
    cmp dword ptr [esi + 0x1a8], 0
    jle ailxmidi_at_01a8
    mov ax, word ptr [esi + 0x1a8]
    push 0
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    {noimm8s} push 0x502
    mov ebx, dword ptr [esi]
    push ebx
    call _AIL_call_driver
    {noimm8s} mov dword ptr [esi + 0x1a8], 0
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x1ac], 0
ailxmidi_at_01a8:
    add esp, 0xc
    pop esi
    ret
    {disp8} lea eax, [eax]
_XMI_MIDI_message:
    push esi
    push edi
    sub esp, 0xc
    mov esi, dword ptr [esp + 0x18]
    mov eax, dword ptr [esp + 0x1c]
    {noimm8s} and eax, 0xf0
    {noimm8s} cmp eax, 0xb0
    jb ailxmidi_at_01e6
    jbe ailxmidi_at_01ff
    {noimm8s} cmp eax, 0xd0
    jb ailxmidi_at_01dd
    jbe ailxmidi_at_0206
    {noimm8s} cmp eax, 0xe0
    je ailxmidi_at_01ff
    jmp ailxmidi_at_020d
ailxmidi_at_01dd:
    {noimm8s} cmp eax, 0xc0
    je ailxmidi_at_0206
    jmp ailxmidi_at_020d
ailxmidi_at_01e6:
    {noimm8s} cmp eax, 0x90
    jb ailxmidi_at_01f8
    jbe ailxmidi_at_01ff
    {noimm8s} cmp eax, 0xa0
    je ailxmidi_at_01ff
    jmp ailxmidi_at_020d
ailxmidi_at_01f8:
    {noimm8s} cmp eax, 0x80
    jne ailxmidi_at_020d
ailxmidi_at_01ff:
    {noimm8s} mov eax, 3
    jmp ailxmidi_at_020f
ailxmidi_at_0206:
    {noimm8s} mov eax, 2
    jmp ailxmidi_at_020f
ailxmidi_at_020d:
    xor eax, eax
ailxmidi_at_020f:
    mov edx, dword ptr [esi + 0x1ac]
    mov edi, eax
    add eax, edx
    {noimm8s} cmp eax, 0x200
    jbe ailxmidi_at_0260
    cmp dword ptr [esi + 0x1a8], 0
    jle ailxmidi_at_0260
    mov ax, word ptr [esi + 0x1a8]
    push 0
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    {noimm8s} push 0x502
    mov ecx, dword ptr [esi]
    push ecx
    call _AIL_call_driver
    {noimm8s} mov dword ptr [esi + 0x1a8], 0
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x1ac], 0
ailxmidi_at_0260:
    mov eax, dword ptr [esi + 0x1ac]
    mov edx, dword ptr [esi + 8]
    lea ecx, [eax + 1]
    mov bl, byte ptr [esp + 0x1c]
    mov dword ptr [esi + 0x1ac], ecx
    mov byte ptr [edx + eax + 0x100], bl
    mov eax, dword ptr [esi + 0x1ac]
    mov edx, dword ptr [esi + 8]
    lea ecx, [eax + 1]
    mov bl, byte ptr [esp + 0x20]
    mov dword ptr [esi + 0x1ac], ecx
    mov byte ptr [edx + eax + 0x100], bl
    cmp edi, 3
    jne ailxmidi_at_02bc
    mov eax, dword ptr [esi + 0x1ac]
    mov edx, dword ptr [esi + 8]
    lea ecx, [eax + 1]
    mov bl, byte ptr [esp + 0x24]
    mov dword ptr [esi + 0x1ac], ecx
    mov byte ptr [edx + eax + 0x100], bl
ailxmidi_at_02bc:
    inc dword ptr [esi + 0x1a8]
    add esp, 0xc
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {load} mov edx, edx
_XMI_sysex_message:
    push esi
    push edi
    sub esp, 0x18
    mov esi, dword ptr [esp + 0x24]
    cmp dword ptr [esi + 0x1a8], 0
    jle ailxmidi_at_0319
    mov ax, word ptr [esi + 0x1a8]
    push 0
    mov word ptr [esp + 0x14], ax
    lea eax, [esp + 0x10]
    push eax
    {noimm8s} push 0x502
    mov ebx, dword ptr [esi]
    push ebx
    call _AIL_call_driver
    {noimm8s} mov dword ptr [esi + 0x1a8], 0
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x1ac], 0
ailxmidi_at_0319:
    mov ecx, dword ptr [esp + 0x2c]
    {noimm8s} cmp ecx, 0x200
    jbe ailxmidi_at_032c
    {noimm8s} mov ebx, 0x200
    jmp ailxmidi_at_032e
ailxmidi_at_032c:
    mov ebx, ecx
ailxmidi_at_032e:
    mov eax, dword ptr [esi + 8]
    mov edx, dword ptr [esp + 0x28]
    {noimm8s} add eax, 0x100
    call memmove_
    mov edi, dword ptr [esi + 0x1a8]
    inc edi
    mov dword ptr [esi + 0x1a8], edi
    test edi, edi
    jle ailxmidi_at_0387
    mov ax, word ptr [esi + 0x1a8]
    push 0
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    {noimm8s} push 0x502
    mov eax, dword ptr [esi]
    push eax
    call _AIL_call_driver
    {noimm8s} mov dword ptr [esi + 0x1a8], 0
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x1ac], 0
ailxmidi_at_0387:
    add esp, 0x18
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax]
_XMI_read_VLN:
    push esi
    push edi
    mov edi, dword ptr [esp + 0xc]
    {noimm8s} mov eax, 4
    xor ecx, ecx
ailxmidi_at_039d:
    mov edx, dword ptr [edi]
    xor ebx, ebx
    mov bl, byte ptr [edx]
    shl ecx, 7
    mov esi, ebx
    inc edx
    and esi, 0x7f
    mov dword ptr [edi], edx
    or ecx, esi
    test bl, 0x80
    je ailxmidi_at_03b8
    dec eax
    jne ailxmidi_at_039d
ailxmidi_at_03b8:
    mov eax, ecx
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax]
_XMI_swap:
    mov eax, dword ptr [esp + 4]
    mov ebx, eax
    mov edx, eax
    {noimm8s} and ebx, 0xff
    {noimm8s} and edx, 0xff00
    shl ebx, 0x18
    shl edx, 8
    add edx, ebx
    mov ebx, eax
    {noimm8s} and ebx, 0xff0000
    {noimm8s} and eax, 0xff000000
    shr ebx, 8
    shr eax, 0x18
    add edx, ebx
    add eax, edx
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
_XMI_find_sequence:
    push esi
    push edi
    push ebp
    mov ecx, dword ptr [esp + 0x10]
    mov esi, dword ptr [esp + 0x14]
    xor edi, edi
    {noimm8s} mov ebp, 4
ailxmidi_at_0412:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23860
    add ecx, edi
    mov ebx, ebp
    mov eax, ecx
    call strncmp_
    test eax, eax
    je ailxmidi_at_043c
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23868
    mov ebx, ebp
    mov eax, ecx
    call strncmp_
    test eax, eax
    {disp32} jne ailxmidi_at_050e
ailxmidi_at_043c:
    mov eax, dword ptr [ecx + 4]
    mov edi, eax
    mov edx, eax
    {noimm8s} and edi, 0xff
    {noimm8s} and edx, 0xff00
    shl edi, 0x18
    shl edx, 8
    add edi, edx
    mov edx, eax
    {noimm8s} and edx, 0xff0000
    {noimm8s} and eax, 0xff000000
    shr edx, 8
    shr eax, 0x18
    add edx, edi
    add eax, edx
    mov ebx, ebp
    lea edi, [eax + 8]
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23876
    lea eax, [ecx + 8]
    call strncmp_
    test eax, eax
    jne ailxmidi_at_0412
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23860
    mov eax, ecx
    call strncmp_
    test eax, eax
    jne ailxmidi_at_04a7
    test esi, esi
    {disp32} jne ailxmidi_at_0510
    mov eax, ecx
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_04a7:
    lea ebp, [ecx + edi]
    add ecx, 0xc
    cmp ecx, ebp
    jae ailxmidi_at_050e
ailxmidi_at_04b1:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23876
    lea eax, [ecx + 8]
    call strncmp_
    test eax, eax
    jne ailxmidi_at_04d3
    dec esi
    cmp esi, -1
    jne ailxmidi_at_04d3
    mov eax, ecx
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_04d3:
    mov eax, dword ptr [ecx + 4]
    mov edx, eax
    mov edi, eax
    {noimm8s} and edx, 0xff
    {noimm8s} and edi, 0xff00
    shl edx, 0x18
    shl edi, 8
    add edi, edx
    mov edx, eax
    {noimm8s} and edx, 0xff0000
    {noimm8s} and eax, 0xff000000
    shr edx, 8
    shr eax, 0x18
    add edx, edi
    add eax, edx
    add eax, 8
    add ecx, eax
    cmp ecx, ebp
    jb ailxmidi_at_04b1
ailxmidi_at_050e:
    xor eax, eax
ailxmidi_at_0510:
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
_XMI_read_log:
    push esi
    mov esi, dword ptr [esp + 8]
    mov ebx, dword ptr [esp + 0xc]
    mov eax, dword ptr [esp + 0x10]
    mov ecx, ebx
    and ebx, 0xf
    lea edx, [ebx*4]
    {noimm8s} and ecx, 0xf0
    add edx, esi
    {noimm8s} cmp ecx, 0xc0
    jb ailxmidi_at_0558
    jbe ailxmidi_at_0565
    {noimm8s} cmp ecx, 0xe0
    je ailxmidi_at_0569
    {disp32} jmp ailxmidi_at_0691
ailxmidi_at_0558:
    {noimm8s} cmp ecx, 0xb0
    je ailxmidi_at_0579
    {disp32} jmp ailxmidi_at_0691
ailxmidi_at_0565:
    mov eax, dword ptr [edx]
    pop esi
    ret
ailxmidi_at_0569:
    mov eax, dword ptr [edx + 0x80]
    mov ebx, dword ptr [edx + 0x40]
    shl eax, 7
    or eax, ebx
    pop esi
    ret
ailxmidi_at_0579:
    cmp eax, 0x5b
    jb ailxmidi_at_05d3
    {disp32} jbe ailxmidi_at_0678
    cmp eax, 0x70
    jb ailxmidi_at_05ba
    {disp32} jbe ailxmidi_at_062c
    cmp eax, 0x73
    jb ailxmidi_at_05aa
    {disp32} jbe ailxmidi_at_063c
    cmp eax, 0x77
    {disp32} je ailxmidi_at_0644
    {noimm8s} mov eax, 0xffffffff
    pop esi
    ret
ailxmidi_at_05aa:
    cmp eax, 0x72
    {disp32} je ailxmidi_at_0634
    {noimm8s} mov eax, 0xffffffff
    pop esi
    ret
ailxmidi_at_05ba:
    cmp eax, 0x6e
    jb ailxmidi_at_05c3
    jbe ailxmidi_at_061c
    jmp ailxmidi_at_0624
ailxmidi_at_05c3:
    cmp eax, 0x5d
    {disp32} je ailxmidi_at_0680
    {noimm8s} mov eax, 0xffffffff
    pop esi
    ret
ailxmidi_at_05d3:
    cmp eax, 7
    jb ailxmidi_at_0605
    {disp32} jbe ailxmidi_at_0655
    cmp eax, 0xb
    jb ailxmidi_at_05f9
    {disp32} jbe ailxmidi_at_0667
    cmp eax, 0x40
    {disp32} je ailxmidi_at_0670
    {noimm8s} mov eax, 0xffffffff
    pop esi
    ret
ailxmidi_at_05f9:
    cmp eax, 0xa
    je ailxmidi_at_065e
    {noimm8s} mov eax, 0xffffffff
    pop esi
    ret
ailxmidi_at_0605:
    cmp eax, 1
    {disp32} jb ailxmidi_at_0691
    jbe ailxmidi_at_064c
    cmp eax, 6
    je ailxmidi_at_0688
    {noimm8s} mov eax, 0xffffffff
    pop esi
    ret
ailxmidi_at_061c:
    mov eax, dword ptr [edx + 0xc0]
    pop esi
    ret
ailxmidi_at_0624:
    mov eax, dword ptr [edx + 0x100]
    pop esi
    ret
ailxmidi_at_062c:
    mov eax, dword ptr [edx + 0x140]
    pop esi
    ret
ailxmidi_at_0634:
    mov eax, dword ptr [edx + 0x180]
    pop esi
    ret
ailxmidi_at_063c:
    mov eax, dword ptr [edx + 0x1c0]
    pop esi
    ret
ailxmidi_at_0644:
    mov eax, dword ptr [edx + 0x200]
    pop esi
    ret
ailxmidi_at_064c:
    mov eax, dword ptr [esi + ebx*4 + 0x240]
    pop esi
    ret
ailxmidi_at_0655:
    mov eax, dword ptr [esi + ebx*4 + 0x280]
    pop esi
    ret
ailxmidi_at_065e:
    mov eax, dword ptr [esi + ebx*4 + 0x2c0]
    pop esi
    ret
ailxmidi_at_0667:
    mov eax, dword ptr [esi + ebx*4 + 0x300]
    pop esi
    ret
ailxmidi_at_0670:
    mov eax, dword ptr [edx + 0x340]
    pop esi
    ret
ailxmidi_at_0678:
    mov eax, dword ptr [edx + 0x380]
    pop esi
    ret
ailxmidi_at_0680:
    mov eax, dword ptr [edx + 0x3c0]
    pop esi
    ret
ailxmidi_at_0688:
    mov eax, dword ptr [esi + ebx*4 + 0x400]
    pop esi
    ret
ailxmidi_at_0691:
    {noimm8s} mov eax, 0xffffffff
    pop esi
    ret
    {disp32} lea eax, [eax]
    {load} mov edx, edx
_XMI_write_log:
    push esi
    push edi
    mov esi, dword ptr [esp + 0xc]
    mov ecx, dword ptr [esp + 0x10]
    mov eax, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x18]
    mov edi, ecx
    and ecx, 0xf
    lea ebx, [ecx*4]
    {noimm8s} and edi, 0xf0
    add ebx, esi
    {noimm8s} cmp edi, 0xc0
    jb ailxmidi_at_06db
    jbe ailxmidi_at_06e6
    {noimm8s} cmp edi, 0xe0
    je ailxmidi_at_06f0
    pop edi
    pop esi
    ret
ailxmidi_at_06db:
    {noimm8s} cmp edi, 0xb0
    je ailxmidi_at_0705
    pop edi
    pop esi
    ret
ailxmidi_at_06e6:
    {noimm8s} and eax, 0xff
    mov dword ptr [ebx], eax
    pop edi
    pop esi
    ret
ailxmidi_at_06f0:
    {noimm8s} and eax, 0xff
    mov dword ptr [ebx + 0x40], eax
    xor eax, eax
    mov al, dl
    mov dword ptr [ebx + 0x80], eax
    pop edi
    pop esi
    ret
ailxmidi_at_0705:
    cmp eax, 0x5b
    jb ailxmidi_at_0753
    {disp32} jbe ailxmidi_at_082b
    cmp eax, 0x70
    jb ailxmidi_at_073e
    {disp32} jbe ailxmidi_at_07b2
    cmp eax, 0x73
    jb ailxmidi_at_0732
    {disp32} jbe ailxmidi_at_07cc
    cmp eax, 0x77
    {disp32} je ailxmidi_at_07d9
    pop edi
    pop esi
    ret
ailxmidi_at_0732:
    cmp eax, 0x72
    {disp32} je ailxmidi_at_07bf
    pop edi
    pop esi
    ret
ailxmidi_at_073e:
    cmp eax, 0x6e
    jb ailxmidi_at_0747
    jbe ailxmidi_at_0798
    jmp ailxmidi_at_07a5
ailxmidi_at_0747:
    cmp eax, 0x5d
    {disp32} je ailxmidi_at_0838
    pop edi
    pop esi
    ret
ailxmidi_at_0753:
    cmp eax, 7
    jb ailxmidi_at_0781
    {disp32} jbe ailxmidi_at_07f4
    cmp eax, 0xb
    jb ailxmidi_at_0775
    {disp32} jbe ailxmidi_at_0810
    cmp eax, 0x40
    {disp32} je ailxmidi_at_081e
    pop edi
    pop esi
    ret
ailxmidi_at_0775:
    cmp eax, 0xa
    {disp32} je ailxmidi_at_0802
    pop edi
    pop esi
    ret
ailxmidi_at_0781:
    cmp eax, 1
    {disp32} jb ailxmidi_at_0850
    jbe ailxmidi_at_07e6
    cmp eax, 6
    {disp32} je ailxmidi_at_0845
    pop edi
    pop esi
    ret
ailxmidi_at_0798:
    xor eax, eax
    mov al, dl
    mov dword ptr [ebx + 0xc0], eax
    pop edi
    pop esi
    ret
ailxmidi_at_07a5:
    xor eax, eax
    mov al, dl
    mov dword ptr [ebx + 0x100], eax
    pop edi
    pop esi
    ret
ailxmidi_at_07b2:
    xor eax, eax
    mov al, dl
    mov dword ptr [ebx + 0x140], eax
    pop edi
    pop esi
    ret
ailxmidi_at_07bf:
    xor eax, eax
    mov al, dl
    mov dword ptr [ebx + 0x180], eax
    pop edi
    pop esi
    ret
ailxmidi_at_07cc:
    xor eax, eax
    mov al, dl
    mov dword ptr [ebx + 0x1c0], eax
    pop edi
    pop esi
    ret
ailxmidi_at_07d9:
    xor eax, eax
    mov al, dl
    mov dword ptr [ebx + 0x200], eax
    pop edi
    pop esi
    ret
ailxmidi_at_07e6:
    xor eax, eax
    mov al, dl
    mov dword ptr [esi + ecx*4 + 0x240], eax
    pop edi
    pop esi
    ret
ailxmidi_at_07f4:
    xor eax, eax
    mov al, dl
    mov dword ptr [esi + ecx*4 + 0x280], eax
    pop edi
    pop esi
    ret
ailxmidi_at_0802:
    xor eax, eax
    mov al, dl
    mov dword ptr [esi + ecx*4 + 0x2c0], eax
    pop edi
    pop esi
    ret
ailxmidi_at_0810:
    xor eax, eax
    mov al, dl
    mov dword ptr [esi + ecx*4 + 0x300], eax
    pop edi
    pop esi
    ret
ailxmidi_at_081e:
    xor eax, eax
    mov al, dl
    mov dword ptr [ebx + 0x340], eax
    pop edi
    pop esi
    ret
ailxmidi_at_082b:
    xor eax, eax
    mov al, dl
    mov dword ptr [ebx + 0x380], eax
    pop edi
    pop esi
    ret
ailxmidi_at_0838:
    xor eax, eax
    mov al, dl
    mov dword ptr [ebx + 0x3c0], eax
    pop edi
    pop esi
    ret
ailxmidi_at_0845:
    xor eax, eax
    mov al, dl
    mov dword ptr [esi + ecx*4 + 0x400], eax
ailxmidi_at_0850:
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    nop
_XMI_send_channel_voice_message:
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov esi, dword ptr [esp + 0x24]
    mov eax, dword ptr [esp + 0x28]
    mov ebp, dword ptr [esp + 0x2c]
    mov edi, dword ptr [esp + 0x30]
    mov edx, dword ptr [esi]
    mov dword ptr [esp + 0xc], edx
    mov edx, eax
    and eax, 0xf
    {noimm8s} and edx, 0xf0
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esi + eax*4 + 0x90]
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp + 4], eax
    {noimm8s} cmp edx, 0xb0
    je ailxmidi_at_08b2
    {noimm8s} cmp edx, 0xc0
    je ailxmidi_at_08b2
    {noimm8s} cmp edx, 0xe0
    jne ailxmidi_at_08ce
ailxmidi_at_08b2:
    push edi
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 0x14]
    push ebp
    or eax, edx
    push eax
    lea eax, [esi + 0xd0]
    push eax
    call _XMI_write_log
    add esp, 0x10
ailxmidi_at_08ce:
    {noimm8s} cmp dword ptr [esp + 8], 0xb0
    {disp32} jne ailxmidi_at_0a14
    cmp dword ptr [esp + 0x34], 0
    je ailxmidi_at_0907
    mov eax, dword ptr [esp + 0x10]
    lea eax, [eax*4]
    add eax, esi
    mov edx, dword ptr [eax + 0x290]
    cmp edx, -1
    je ailxmidi_at_0907
    mov edi, edx
    {noimm8s} mov dword ptr [eax + 0x290], 0xffffffff
ailxmidi_at_0907:
    mov edx, dword ptr [esp + 0x10]
    lea edx, [edx*4]
    mov eax, dword ptr [esp + 4]
    lea ebx, [esi + edx]
    lea eax, [eax*4]
    mov dword ptr [esp], ebx
    mov ebx, dword ptr [esp + 0xc]
    add eax, ebx
    cmp ebp, 0x6f
    jb ailxmidi_at_0966
    {disp32} jbe ailxmidi_at_0b86
    cmp ebp, 0x75
    jb ailxmidi_at_0956
    {disp32} jbe ailxmidi_at_0aff
    cmp ebp, 0x76
    {disp32} jbe ailxmidi_at_0a86
    cmp ebp, 0x77
    {disp32} je ailxmidi_at_0aad
    {disp32} jmp ailxmidi_at_0a14
ailxmidi_at_0956:
    cmp ebp, 0x73
    {disp32} jb ailxmidi_at_0a14
    jbe ailxmidi_at_0994
    {disp32} jmp ailxmidi_at_0acb
ailxmidi_at_0966:
    cmp ebp, 0x6c
    jb ailxmidi_at_097b
    jbe ailxmidi_at_09ad
    cmp ebp, 0x6d
    {disp32} jbe ailxmidi_at_0b75
    {disp32} jmp ailxmidi_at_0bb1
ailxmidi_at_097b:
    cmp ebp, 6
    {disp32} jb ailxmidi_at_0a14
    jbe ailxmidi_at_09d2
    cmp ebp, 7
    {disp32} je ailxmidi_at_0a60
    {disp32} jmp ailxmidi_at_0a14
ailxmidi_at_0994:
    mov eax, dword ptr [esi + 0x18]
    mov al, byte ptr [edi + eax]
    mov edx, dword ptr [esp]
    {noimm8s} and eax, 0xff
    mov dword ptr [edx + 0x290], eax
    {disp32} jmp ailxmidi_at_0a14
ailxmidi_at_09ad:
    cmp dword ptr [esi + 0x1c], 0
    {disp32} je ailxmidi_at_0a14
    push edi
    mov edx, dword ptr [esp + 0x14]
    push edx
    push esi
    call dword ptr [esi + 0x1c]
    add esp, 0xc
    mov edx, dword ptr [esp]
    mov dword ptr [edx + 0x290], eax
    {disp32} jmp ailxmidi_at_0a14
ailxmidi_at_09d2:
    push 0
    push 0
    mov eax, dword ptr [esp + 0x18]
    push 0x64
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
    push 0
    push 0
    mov eax, dword ptr [esp + 0x18]
    push 0x65
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
    push 0
    push 0
    mov eax, dword ptr [esp + 0x18]
    push 0x26
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0a14:
    mov eax, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 0xc]
    lea eax, [eax*4]
    add eax, ebx
    cmp dword ptr [eax + 0x20], 1
    jne ailxmidi_at_0a34
    cmp esi, dword ptr [eax + 0x60]
    {disp32} jne ailxmidi_at_0c9b
ailxmidi_at_0a34:
    mov eax, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 0xc]
    lea eax, [eax*4]
    mov ecx, dword ptr [esp + 8]
    add eax, ebx
    {noimm8s} cmp ecx, 0x90
    {disp32} jne ailxmidi_at_0c35
    inc dword ptr [eax + 0x160]
    {disp32} jmp ailxmidi_at_0c43
ailxmidi_at_0a60:
    mov edx, dword ptr [esi + 0x34]
    imul edx, edi
    {noimm8s} mov edi, 0x7f
    mov eax, edx
    sar edx, 0x1f
    idiv edi
    mov edi, eax
    cmp eax, 0x7f
    jle ailxmidi_at_0a7e
    {noimm8s} mov edi, 0x7f
ailxmidi_at_0a7e:
    test edi, edi
    jge ailxmidi_at_0a14
    xor edi, edi
    jmp ailxmidi_at_0a14
ailxmidi_at_0a86:
    {noimm8s} mov dword ptr [esi + 0x58], 0
    {noimm8s} mov dword ptr [esi + 0x68], 0
    mov eax, dword ptr [esi + 0x64]
    mov ebp, dword ptr [esi + 0x68]
    {noimm8s} mov dword ptr [esi + 0x5c], 0
    sub ebp, eax
    mov dword ptr [esi + 0x68], ebp
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0aad:
    cmp dword ptr [esi + 0x20], 0
    {disp32} je ailxmidi_at_0c9b
    push edi
    mov edi, dword ptr [esp + 0x14]
    push edi
    push esi
    call dword ptr [esi + 0x20]
    add esp, 0xc
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0acb:
    mov edx, esi
    xor eax, eax
ailxmidi_at_0acf:
    cmp dword ptr [edx + 0x80], -1
    je ailxmidi_at_0ae1
    inc eax
    add edx, 4
    cmp eax, 4
    jl ailxmidi_at_0acf
ailxmidi_at_0ae1:
    cmp eax, 4
    {disp32} je ailxmidi_at_0c9b
    mov dword ptr [esi + eax*4 + 0x80], edi
    mov edx, dword ptr [esi + 0x14]
    mov dword ptr [esi + eax*4 + 0x70], edx
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0aff:
    cmp edi, 0x40
    {disp32} jl ailxmidi_at_0c9b
    {noimm8s} mov eax, 3
    lea edx, [esi + 0xc]
ailxmidi_at_0b10:
    cmp dword ptr [edx + 0x80], -1
    jne ailxmidi_at_0b21
    dec eax
    sub edx, 4
    test eax, eax
    jge ailxmidi_at_0b10
ailxmidi_at_0b21:
    cmp eax, -1
    {disp32} je ailxmidi_at_0c9b
    lea eax, [eax*4]
    add eax, esi
    mov ecx, dword ptr [eax + 0x80]
    test ecx, ecx
    jne ailxmidi_at_0b4a
    mov eax, dword ptr [eax + 0x70]
    mov dword ptr [esi + 0x14], eax
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0b4a:
    lea edi, [ecx - 1]
    mov dword ptr [eax + 0x80], edi
    test edi, edi
    je ailxmidi_at_0b64
    mov eax, dword ptr [eax + 0x70]
    mov dword ptr [esi + 0x14], eax
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0b64:
    {noimm8s} mov dword ptr [eax + 0x80], 0xffffffff
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0b75:
    push edi
    push esi
    call _AIL_branch_index
    add esp, 8
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0b86:
    cmp dword ptr [eax + 0x20], 1
    {disp32} je ailxmidi_at_0c9b
    cmp edi, 0x40
    jge ailxmidi_at_0ba3
    {noimm8s} mov dword ptr [eax + 0x20], 0
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0ba3:
    {noimm8s} mov dword ptr [eax + 0x20], 2
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0bb1:
    mov ebp, dword ptr [esp + 0x10]
    inc ebp
    cmp edi, 0x40
    jl ailxmidi_at_0bf8
    cmp dword ptr [eax + 0x20], 1
    {disp32} je ailxmidi_at_0c9b
    push ebx
    call _AIL_lock_channel
    mov edi, eax
    add esp, 4
    test eax, eax
    {disp32} je ailxmidi_at_0c9b
    push eax
    push ebp
    push esi
    call _AIL_map_sequence_channel
    add esp, 0xc
    lea edi, [edi*4]
    add edi, dword ptr [esp + 0xc]
    mov dword ptr [edi + 0x5c], esi
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0bf8:
    cmp dword ptr [eax + 0x20], 1
    {disp32} jne ailxmidi_at_0c9b
    mov ecx, dword ptr [esp + 0x10]
    push ecx
    push esi
    call _XMI_flush_channel_notes
    add esp, 8
    mov eax, dword ptr [esp + 4]
    inc eax
    push eax
    mov edi, dword ptr [esp + 0x10]
    push edi
    call _AIL_release_channel
    add esp, 8
    push ebp
    push ebp
    push esi
    call _AIL_map_sequence_channel
    add esp, 0xc
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_0c35:
    {noimm8s} cmp ecx, 0x80
    jne ailxmidi_at_0c43
    dec dword ptr [eax + 0x160]
ailxmidi_at_0c43:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 0xc]
    lea eax, [eax*4]
    add eax, edx
    mov dword ptr [eax + 0xe0], esi
    cmp dword ptr [edx + 0x1a0], 0
    je ailxmidi_at_0c81
    push edi
    mov eax, dword ptr [esp + 0xc]
    mov ecx, dword ptr [esp + 8]
    push ebp
    or eax, ecx
    push eax
    push esi
    mov eax, edx
    push edx
    call dword ptr [eax + 0x1a0]
    add esp, 0x14
    test eax, eax
    jne ailxmidi_at_0c9b
ailxmidi_at_0c81:
    push edi
    mov eax, dword ptr [esp + 0xc]
    mov edi, dword ptr [esp + 8]
    push ebp
    or eax, edi
    push eax
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
ailxmidi_at_0c9b:
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    {load} mov eax, eax
_XMI_flush_note_queue:
    push esi
    push edi
    push ebp
    sub esp, 0x10
    mov ebp, dword ptr [esp + 0x20]
    mov esi, ebp
    lea eax, [ebp + 0x80]
    xor edi, edi
    mov dword ptr [esp + 0xc], eax
    {disp32} lea eax, [eax]
    {load} mov edx, edx
ailxmidi_at_0cd0:
    mov eax, dword ptr [esi + 0x514]
    cmp eax, -1
    je ailxmidi_at_0d00
    push 0
    push 0
    mov edx, dword ptr [esi + 0x594]
    push edx
    or al, 0x80
    push eax
    push ebp
    inc edi
    call _XMI_send_channel_voice_message
    add esp, 0x14
    {noimm8s} mov dword ptr [esi + 0x514], 0xffffffff
    {disp8} lea eax, [eax]
ailxmidi_at_0d00:
    mov edx, dword ptr [esp + 0xc]
    add esi, 4
    cmp esi, edx
    jne ailxmidi_at_0cd0
    {disp8} mov esi, dword ptr [ebp]
    {noimm8s} mov dword ptr [ebp + 0x510], 0
    cmp dword ptr [esi + 0x1a8], 0
    jle ailxmidi_at_0d58
    mov ax, word ptr [esi + 0x1a8]
    push 0
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    {noimm8s} push 0x502
    mov ecx, dword ptr [esi]
    push ecx
    call _AIL_call_driver
    {noimm8s} mov dword ptr [esi + 0x1a8], 0
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x1ac], 0
ailxmidi_at_0d58:
    test edi, edi
    je ailxmidi_at_0d6f
    call _AIL_background
    test eax, eax
    jne ailxmidi_at_0d6f
    push 3
    call _AIL_delay
    add esp, 4
ailxmidi_at_0d6f:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
_XMI_flush_channel_notes:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov edi, dword ptr [esp + 0x1c]
    mov esi, edi
    lea ebp, [edi + 0x80]
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    {load} mov eax, eax
ailxmidi_at_0da0:
    mov ecx, dword ptr [esp + 0x20]
    cmp ecx, dword ptr [esi + 0x514]
    jne ailxmidi_at_0de0
    push 0
    push 0
    mov eax, dword ptr [esi + 0x594]
    push eax
    mov eax, dword ptr [esi + 0x514]
    or al, 0x80
    push eax
    push edi
    call _XMI_send_channel_voice_message
    add esp, 0x14
    {noimm8s} mov dword ptr [esi + 0x514], 0xffffffff
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    nop
ailxmidi_at_0de0:
    add esi, 4
    cmp esi, ebp
    jne ailxmidi_at_0da0
    mov esi, dword ptr [edi]
    cmp dword ptr [esi + 0x1a8], 0
    jle ailxmidi_at_0e29
    mov ax, word ptr [esi + 0x1a8]
    push 0
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    {noimm8s} push 0x502
    mov ebx, dword ptr [esi]
    push ebx
    call _AIL_call_driver
    {noimm8s} mov dword ptr [esi + 0x1a8], 0
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x1ac], 0
ailxmidi_at_0e29:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    ret
_XMI_refresh_channel:
    push esi
    push edi
    push ebp
    mov esi, dword ptr [esp + 0x10]
    mov edi, dword ptr [esp + 0x14]
    lea eax, [edi*4]
    add eax, esi
    mov edx, dword ptr [eax + 0x250]
    cmp edx, -1
    je ailxmidi_at_0e62
    push 0
    push edx
    mov eax, edi
    push 0x72
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0e62:
    lea eax, [edi*4]
    add eax, esi
    mov ecx, dword ptr [eax + 0xd0]
    cmp ecx, -1
    je ailxmidi_at_0e89
    push 0
    push 0
    mov eax, edi
    push ecx
    or al, 0xc0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0e89:
    lea eax, [edi*4]
    add eax, esi
    mov edx, dword ptr [eax + 0x150]
    cmp edx, -1
    je ailxmidi_at_0eb5
    push 0
    push edx
    mov ecx, dword ptr [eax + 0x110]
    mov eax, edi
    push ecx
    or al, 0xe0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0eb5:
    lea eax, [edi*4]
    add eax, esi
    mov ebp, dword ptr [eax + 0x1d0]
    cmp ebp, -1
    je ailxmidi_at_0edc
    push 0
    push ebp
    mov eax, edi
    push 0x6f
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0edc:
    lea eax, [edi*4]
    add eax, esi
    mov ebx, dword ptr [eax + 0x210]
    cmp ebx, -1
    je ailxmidi_at_0f03
    push 0
    push ebx
    mov eax, edi
    push 0x70
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0f03:
    lea eax, [edi*4]
    add eax, esi
    mov ebp, dword ptr [eax + 0x310]
    cmp ebp, -1
    je ailxmidi_at_0f2a
    push 0
    push ebp
    mov eax, edi
    push 1
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0f2a:
    lea eax, [edi*4]
    add eax, esi
    mov ebx, dword ptr [eax + 0x350]
    cmp ebx, -1
    je ailxmidi_at_0f51
    push 0
    push ebx
    mov eax, edi
    push 7
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0f51:
    lea eax, [edi*4]
    add eax, esi
    mov ebp, dword ptr [eax + 0x390]
    cmp ebp, -1
    je ailxmidi_at_0f78
    push 0
    push ebp
    mov eax, edi
    push 0xa
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0f78:
    lea eax, [edi*4]
    add eax, esi
    mov ebx, dword ptr [eax + 0x3d0]
    cmp ebx, -1
    je ailxmidi_at_0f9f
    push 0
    push ebx
    mov eax, edi
    push 0xb
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0f9f:
    lea eax, [edi*4]
    add eax, esi
    mov ebp, dword ptr [eax + 0x410]
    cmp ebp, -1
    je ailxmidi_at_0fc6
    push 0
    push ebp
    mov eax, edi
    push 0x40
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0fc6:
    lea eax, [edi*4]
    add eax, esi
    mov ebx, dword ptr [eax + 0x450]
    cmp ebx, -1
    je ailxmidi_at_0fed
    push 0
    push ebx
    mov eax, edi
    push 0x5b
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_0fed:
    lea eax, [edi*4]
    add eax, esi
    mov ebp, dword ptr [eax + 0x490]
    cmp ebp, -1
    je ailxmidi_at_1014
    push 0
    push ebp
    mov eax, edi
    push 0x5d
    or al, 0xb0
    push eax
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_1014:
    lea eax, [edi*4]
    add eax, esi
    mov ebx, dword ptr [eax + 0x4d0]
    cmp ebx, -1
    je ailxmidi_at_103c
    push 0
    push ebx
    push 6
    {noimm8s} or di, 0xb0
    push edi
    push esi
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_103c:
    pop ebp
    pop edi
    pop esi
    ret
_XMI_init_sequence_state:
    mov ecx, dword ptr [esp + 4]
    mov edx, ecx
    xor eax, eax
    {disp32} lea eax, [eax]
    {load} mov edx, edx
ailxmidi_at_1050:
    mov dword ptr [edx + 0x90], eax
    inc eax
    add edx, 4
    cmp eax, 0x10
    jl ailxmidi_at_1050
    {noimm8s} mov ebx, 0x440
    {noimm8s} mov edx, 0xffffffff
    lea eax, [ecx + 0xd0]
    call memset_
    mov eax, ecx
    lea edx, [ecx + 0x10]
ailxmidi_at_1079:
    add eax, 4
    {noimm8s} mov dword ptr [eax + 0x7c], 0xffffffff
    cmp eax, edx
    jne ailxmidi_at_1079
    mov eax, ecx
    lea edx, [ecx + 0x80]
    nop
ailxmidi_at_1090:
    add eax, 4
    {noimm8s} mov dword ptr [eax + 0x510], 0xffffffff
    cmp eax, edx
    jne ailxmidi_at_1090
    {noimm8s} mov dword ptr [ecx + 0x510], 0
    {noimm8s} mov dword ptr [ecx + 0x2c], 0
    {noimm8s} mov dword ptr [ecx + 0x58], 0
    {noimm8s} mov dword ptr [ecx + 0x5c], 0xffffffff
    {noimm8s} mov dword ptr [ecx + 0x68], 0
    {noimm8s} mov dword ptr [ecx + 0x64], 0
    {noimm8s} mov dword ptr [ecx + 0x60], 4
    {noimm8s} mov dword ptr [ecx + 0x6c], 0x7a1200
    {noimm8s} mov dword ptr [ecx + 0x30], 0
    {noimm8s} mov dword ptr [ecx + 0x28], 1
    ret
    {disp8} lea eax, [eax]
    {load} mov ecx, ecx
_XMI_rewind_sequence:
    push esi
    mov esi, dword ptr [esp + 8]
    push esi
    call _XMI_init_sequence_state
    mov eax, dword ptr [esi + 0x10]
    add eax, 8
    add esp, 4
    mov dword ptr [esi + 0x14], eax
    pop esi
    ret
    {disp32} lea eax, [eax]
    nop
_XMI_update_volume:
    push esi
    push edi
    push ebp
    mov ebp, dword ptr [esp + 0x10]
    mov esi, ebp
    xor edi, edi
    {disp8} lea eax, [eax]
    {load} mov ecx, ecx
ailxmidi_at_1120:
    mov edx, dword ptr [esi + 0x350]
    cmp edx, -1
    je ailxmidi_at_1140
    push 0
    push edx
    mov eax, edi
    push 7
    or al, 0xb0
    push eax
    push ebp
    call _XMI_send_channel_voice_message
    add esp, 0x14
    {load} mov eax, eax
ailxmidi_at_1140:
    inc edi
    add esi, 4
    cmp edi, 0x10
    jl ailxmidi_at_1120
    pop ebp
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax]
_XMI_serve:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov eax, dword ptr [esp + 0x1c]
    cmp dword ptr [eax + 0x14], 0
    {disp32} jne ailxmidi_at_1878
    cmp dword ptr [_entry], 0
    {disp32} jne ailxmidi_at_1878
    mov eax, dword ptr [eax + 0x1c]
    {noimm8s} mov ecx, 1
    mov dword ptr [_n], eax
    mov eax, dword ptr [esp + 0x1c]
    mov dword ptr [_entry], ecx
    mov eax, dword ptr [eax + 0x18]
    mov esi, dword ptr [_n]
    mov dword ptr [_S], eax
    test esi, esi
    {disp32} je ailxmidi_at_1824
ailxmidi_at_119e:
    mov eax, dword ptr [_S]
    cmp dword ptr [eax + 4], 4
    {disp32} jne ailxmidi_at_17ff
    mov edx, dword ptr [eax + 0x30]
    mov ebx, dword ptr [eax + 0x44]
    mov ecx, dword ptr [eax + 0x54]
    xor ebp, ebp
    inc edx
    add ecx, ebx
    mov dword ptr [eax + 0x30], edx
    mov dword ptr [_sequence_done], ebp
    mov dword ptr [eax + 0x54], ecx
ailxmidi_at_11c7:
    mov eax, dword ptr [_S]
    mov esi, dword ptr [eax + 0x54]
    cmp esi, 0x64
    {disp32} jl ailxmidi_at_1739
    lea ebx, [esi - 0x64]
    mov ecx, dword ptr [eax + 0x510]
    mov dword ptr [eax + 0x54], ebx
    test ecx, ecx
    {disp32} jle ailxmidi_at_1278
    xor esi, esi
    mov dword ptr [_i], esi
    {noimm8s} mov edi, 0xffffffff
ailxmidi_at_11f9:
    mov eax, dword ptr [_i]
    mov ebx, dword ptr [_S]
    lea eax, [eax*4]
    add eax, ebx
    cmp edi, dword ptr [eax + 0x514]
    je ailxmidi_at_1266
    mov ebp, dword ptr [eax + 0x614]
    add ebp, edi
    mov dword ptr [eax + 0x614], ebp
    cmp esi, ebp
    jl ailxmidi_at_1266
    push esi
    push esi
    mov ecx, dword ptr [eax + 0x594]
    mov eax, dword ptr [eax + 0x514]
    push ecx
    or al, 0x80
    push eax
    push ebx
    call _XMI_send_channel_voice_message
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [_i]
    mov dword ptr [eax + ebx*4 + 0x514], edi
    mov ebp, dword ptr [eax + 0x510]
    add ebp, edi
    add esp, 0x14
    mov dword ptr [eax + 0x510], ebp
    cmp esi, ebp
    je ailxmidi_at_1278
ailxmidi_at_1266:
    mov ebx, dword ptr [_i]
    inc ebx
    mov dword ptr [_i], ebx
    cmp ebx, 0x20
    jl ailxmidi_at_11f9
ailxmidi_at_1278:
    mov eax, dword ptr [_S]
    mov esi, dword ptr [eax + 0x2c]
    dec esi
    mov dword ptr [eax + 0x2c], esi
    test esi, esi
    {disp32} jg ailxmidi_at_16e5
ailxmidi_at_128c:
    mov esi, dword ptr [_S]
    mov ebx, dword ptr [esi + 0x14]
    xor eax, eax
    mov al, byte ptr [ebx]
    mov dword ptr [_status], eax
    {noimm8s} cmp eax, 0x80
    {disp32} jb ailxmidi_at_16c3
    cmp dword ptr [_sequence_done], 0
    {disp32} jne ailxmidi_at_16c3
    mov eax, dword ptr [_status]
    {noimm8s} cmp eax, 0xf7
    jb ailxmidi_at_12d4
    {disp32} jbe ailxmidi_at_149e
    {noimm8s} cmp eax, 0xff
    je ailxmidi_at_12e4
    {disp32} jmp ailxmidi_at_1532
ailxmidi_at_12d4:
    {noimm8s} cmp eax, 0xf0
    {disp32} je ailxmidi_at_149e
    {disp32} jmp ailxmidi_at_1532
ailxmidi_at_12e4:
    add ebx, 2
    xor eax, eax
    add esi, 0x14
    mov al, byte ptr [ebx - 1]
    push esi
    mov dword ptr [_type], eax
    mov dword ptr [esi], ebx
    call _XMI_read_VLN
    mov dword ptr [_len], eax
    mov eax, dword ptr [_type]
    add esp, 4
    cmp eax, 0x51
    jb ailxmidi_at_1322
    {disp32} jbe ailxmidi_at_13bd
    cmp eax, 0x58
    {disp32} je ailxmidi_at_1400
    {disp32} jmp ailxmidi_at_148b
ailxmidi_at_1322:
    cmp eax, 0x2f
    {disp32} jne ailxmidi_at_148b
    {noimm8s} mov dword ptr [_sequence_done], 1
    mov eax, dword ptr [_S]
    mov edx, dword ptr [eax + 0x28]
    test edx, edx
    je ailxmidi_at_134b
    lea ebx, [edx - 1]
    mov dword ptr [eax + 0x28], ebx
    test ebx, ebx
    je ailxmidi_at_1381
ailxmidi_at_134b:
    mov eax, dword ptr [_S]
    {noimm8s} mov dword ptr [eax + 0x58], 0
    {noimm8s} mov dword ptr [eax + 0x5c], 0xffffffff
    mov ebx, dword ptr [eax + 0x10]
    {noimm8s} mov dword ptr [eax + 0x68], 0
    add ebx, 8
    mov dword ptr [eax + 0x14], ebx
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [_len]
    add dword ptr [eax + 0x14], ebx
    {disp32} jmp ailxmidi_at_128c
ailxmidi_at_1381:
    push eax
    call _AIL_stop_sequence
    mov eax, dword ptr [_S]
    add esp, 4
    mov esi, dword ptr [eax + 0x24]
    {noimm8s} mov dword ptr [eax + 4], 2
    test esi, esi
    {disp32} je ailxmidi_at_148b
    mov ebx, eax
    push eax
    call dword ptr [ebx + 0x24]
    add esp, 4
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [_len]
    add dword ptr [eax + 0x14], ebx
    {disp32} jmp ailxmidi_at_128c
ailxmidi_at_13bd:
    mov ebx, dword ptr [_S]
    mov eax, dword ptr [ebx + 0x14]
    movzx edi, byte ptr [eax + 1]
    movzx esi, byte ptr [eax]
    shl edi, 8
    shl esi, 0x10
    mov al, byte ptr [eax + 2]
    add esi, edi
    {noimm8s} and eax, 0xff
    add esi, eax
    mov eax, esi
    shl eax, 4
    mov dword ptr [_t], esi
    mov dword ptr [ebx + 0x6c], eax
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [_len]
    add dword ptr [eax + 0x14], ebx
    {disp32} jmp ailxmidi_at_128c
ailxmidi_at_1400:
    mov ebx, dword ptr [_S]
    mov eax, dword ptr [ebx + 0x14]
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
    mov dword ptr [ebx + 0x60], eax
    mov eax, dword ptr [ebx + 0x14]
    mov al, byte ptr [eax + 1]
    {noimm8s} and eax, 0xff
    sub eax, 2
    mov dword ptr [_t], eax
    {noimm8s} mov eax, 0xf42400
    mov edx, eax
    mov esi, dword ptr [_AIL_preference + 40]
    sar edx, 0x1f
    idiv esi
    mov ecx, dword ptr [_t]
    mov dword ptr [_q], eax
    test ecx, ecx
    jge ailxmidi_at_145b
    mov esi, ecx
    neg esi
    mov dword ptr [_t], esi
    mov cl, byte ptr [_t]
    sar eax, cl
    jmp ailxmidi_at_1463
ailxmidi_at_145b:
    mov cl, byte ptr [_t]
    shl eax, cl
ailxmidi_at_1463:
    mov dword ptr [ebx + 0x64], eax
    mov eax, dword ptr [_S]
    {noimm8s} mov dword ptr [eax + 0x68], 0
    {noimm8s} mov dword ptr [eax + 0x58], 0
    mov ebx, dword ptr [eax + 0x64]
    mov ebp, dword ptr [eax + 0x5c]
    mov edi, dword ptr [eax + 0x68]
    inc ebp
    sub edi, ebx
    mov dword ptr [eax + 0x5c], ebp
    mov dword ptr [eax + 0x68], edi
ailxmidi_at_148b:
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [_len]
    add dword ptr [eax + 0x14], ebx
    {disp32} jmp ailxmidi_at_128c
ailxmidi_at_149e:
    mov eax, dword ptr [_S]
    mov eax, dword ptr [eax + 0x14]
    inc eax
    {noimm8s} push OFFSET FLAT:_ptr
    mov dword ptr [_ptr], eax
    call _XMI_read_VLN
    mov esi, dword ptr [_S]
    mov ebx, eax
    add esp, 4
    mov eax, dword ptr [_ptr]
    mov edi, dword ptr [esi + 0x14]
    mov esi, dword ptr [esp + 0x1c]
    sub eax, edi
    mov ebp, edi
    add ebx, eax
    push esi
    mov dword ptr [_len], ebx
    mov edi, ebx
    call _XMI_flush_buffer
    add esp, 4
    {noimm8s} cmp edi, 0x200
    jbe ailxmidi_at_14f3
    {noimm8s} mov ebx, 0x200
    jmp ailxmidi_at_14f5
ailxmidi_at_14f3:
    mov ebx, edi
ailxmidi_at_14f5:
    mov eax, dword ptr [esi + 8]
    mov edx, ebp
    {noimm8s} add eax, 0x100
    call memmove_
    mov edx, dword ptr [esi + 0x1a8]
    inc edx
    push esi
    mov dword ptr [esi + 0x1a8], edx
    call _XMI_flush_buffer
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [_len]
    mov ecx, dword ptr [eax + 0x14]
    add ecx, ebx
    add esp, 4
    mov dword ptr [eax + 0x14], ecx
    {disp32} jmp ailxmidi_at_128c
ailxmidi_at_1532:
    mov eax, dword ptr [_status]
    and eax, 0xf
    mov ebx, dword ptr [_S]
    mov dword ptr [_channel], eax
    mov eax, dword ptr [ebx + 0x14]
    push 1
    mov ebp, dword ptr [_status]
    movzx esi, byte ptr [eax + 2]
    {noimm8s} and ebp, 0xf0
    push esi
    movzx esi, byte ptr [eax + 1]
    mov dword ptr [_status], ebp
    push esi
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
    push eax
    push ebx
    call _XMI_send_channel_voice_message
    mov eax, dword ptr [_status]
    add esp, 0x14
    {noimm8s} cmp eax, 0x90
    {disp32} je ailxmidi_at_15f1
    mov eax, dword ptr [_S]
    mov eax, dword ptr [eax + 0x14]
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xf0
    {noimm8s} cmp eax, 0xb0
    jb ailxmidi_at_15ba
    jbe ailxmidi_at_15d3
    {noimm8s} cmp eax, 0xd0
    jb ailxmidi_at_15b1
    jbe ailxmidi_at_15da
    {noimm8s} cmp eax, 0xe0
    je ailxmidi_at_15d3
    jmp ailxmidi_at_15e1
ailxmidi_at_15b1:
    {noimm8s} cmp eax, 0xc0
    je ailxmidi_at_15da
    jmp ailxmidi_at_15e1
ailxmidi_at_15ba:
    {noimm8s} cmp eax, 0x90
    jb ailxmidi_at_15cc
    jbe ailxmidi_at_15d3
    {noimm8s} cmp eax, 0xa0
    je ailxmidi_at_15d3
    jmp ailxmidi_at_15e1
ailxmidi_at_15cc:
    {noimm8s} cmp eax, 0x80
    jne ailxmidi_at_15e1
ailxmidi_at_15d3:
    {noimm8s} mov eax, 3
    jmp ailxmidi_at_15e3
ailxmidi_at_15da:
    {noimm8s} mov eax, 2
    jmp ailxmidi_at_15e3
ailxmidi_at_15e1:
    xor eax, eax
ailxmidi_at_15e3:
    mov ebx, dword ptr [_S]
    add dword ptr [ebx + 0x14], eax
    {disp32} jmp ailxmidi_at_128c
ailxmidi_at_15f1:
    mov ebx, dword ptr [_S]
    xor edx, edx
    xor eax, eax
    mov dword ptr [_i], edx
ailxmidi_at_1601:
    cmp dword ptr [ebx + eax + 0x514], -1
    je ailxmidi_at_1622
    mov edi, dword ptr [_i]
    inc edi
    add eax, 4
    mov dword ptr [_i], edi
    {noimm8s} cmp eax, 0x80
    jl ailxmidi_at_1601
ailxmidi_at_1622:
    mov ebp, dword ptr [_i]
    cmp ebp, 0x20
    jne ailxmidi_at_1668
    {noimm8s} mov ecx, 7
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23884
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    mov ecx, dword ptr [_S]
    push ecx
    xor esi, esi
    call _AIL_stop_sequence
    mov eax, dword ptr [_S]
    add esp, 4
    mov dword ptr [_entry], esi
    {noimm8s} mov dword ptr [eax + 4], 2
    {disp32} jmp ailxmidi_at_1878
ailxmidi_at_1668:
    mov eax, dword ptr [_S]
    mov edx, dword ptr [eax + 0x510]
    mov ebx, ebp
    inc edx
    mov esi, dword ptr [_channel]
    mov dword ptr [eax + 0x510], edx
    mov dword ptr [eax + ebx*4 + 0x514], esi
    mov esi, dword ptr [eax + 0x14]
    movzx esi, byte ptr [esi + 1]
    mov dword ptr [eax + ebx*4 + 0x594], esi
    mov ebx, dword ptr [eax + 0x14]
    add eax, 0x14
    add ebx, 3
    push eax
    mov dword ptr [eax], ebx
    call _XMI_read_VLN
    mov ebx, dword ptr [_S]
    mov esi, dword ptr [_i]
    add esp, 4
    mov dword ptr [ebx + esi*4 + 0x614], eax
    {disp32} jmp ailxmidi_at_128c
ailxmidi_at_16c3:
    cmp dword ptr [_sequence_done], 0
    jne ailxmidi_at_16e5
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [eax + 0x14]
    lea esi, [ebx + 1]
    mov dword ptr [eax + 0x14], esi
    mov bl, byte ptr [ebx]
    {noimm8s} and ebx, 0xff
    mov dword ptr [eax + 0x2c], ebx
ailxmidi_at_16e5:
    cmp dword ptr [_sequence_done], 0
    {disp32} jne ailxmidi_at_11c7
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [eax + 0x64]
    mov ebp, dword ptr [eax + 0x68]
    add ebp, ebx
    mov edx, dword ptr [eax + 0x6c]
    mov dword ptr [eax + 0x68], ebp
    cmp ebp, edx
    {disp32} jl ailxmidi_at_11c7
    mov ecx, ebp
    sub ecx, edx
    mov esi, dword ptr [eax + 0x58]
    mov dword ptr [eax + 0x68], ecx
    inc esi
    mov edi, dword ptr [eax + 0x60]
    mov dword ptr [eax + 0x58], esi
    cmp esi, edi
    {disp32} jl ailxmidi_at_11c7
    mov ebp, dword ptr [eax + 0x5c]
    {noimm8s} mov dword ptr [eax + 0x58], 0
    inc ebp
    mov dword ptr [eax + 0x5c], ebp
    {disp32} jmp ailxmidi_at_11c7
ailxmidi_at_1739:
    cmp dword ptr [_sequence_done], 0
    {disp32} jne ailxmidi_at_17ff
    mov ebx, dword ptr [eax + 0x34]
    cmp ebx, dword ptr [eax + 0x38]
    je ailxmidi_at_17aa
    mov ebx, dword ptr [eax]
    mov edx, dword ptr [eax + 0x3c]
    mov ebx, dword ptr [ebx + 0x10]
    add edx, ebx
    mov dword ptr [eax + 0x3c], edx
ailxmidi_at_175b:
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [eax + 0x3c]
    mov edi, dword ptr [eax + 0x40]
    cmp ebx, edi
    jl ailxmidi_at_1796
    mov ebp, ebx
    mov edx, dword ptr [eax + 0x34]
    sub ebp, edi
    mov ebx, dword ptr [eax + 0x38]
    mov dword ptr [eax + 0x3c], ebp
    cmp ebx, edx
    jle ailxmidi_at_1783
    lea ecx, [edx + 1]
    mov dword ptr [eax + 0x34], ecx
    jmp ailxmidi_at_1789
ailxmidi_at_1783:
    lea ebx, [edx - 1]
    mov dword ptr [eax + 0x34], ebx
ailxmidi_at_1789:
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [eax + 0x34]
    cmp ebx, dword ptr [eax + 0x38]
    jne ailxmidi_at_175b
ailxmidi_at_1796:
    mov eax, dword ptr [_S]
    test byte ptr [eax + 0x30], 7
    jne ailxmidi_at_17aa
    push eax
    call _XMI_update_volume
    add esp, 4
ailxmidi_at_17aa:
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [eax + 0x44]
    cmp ebx, dword ptr [eax + 0x48]
    je ailxmidi_at_17ff
    mov ebx, dword ptr [eax]
    mov ebp, dword ptr [eax + 0x4c]
    mov ebx, dword ptr [ebx + 0x10]
    add ebp, ebx
    mov dword ptr [eax + 0x4c], ebp
ailxmidi_at_17c4:
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [eax + 0x4c]
    mov edx, dword ptr [eax + 0x50]
    cmp ebx, edx
    jl ailxmidi_at_17ff
    mov ecx, ebx
    mov esi, dword ptr [eax + 0x44]
    sub ecx, edx
    mov ebx, dword ptr [eax + 0x48]
    mov dword ptr [eax + 0x4c], ecx
    cmp ebx, esi
    jle ailxmidi_at_17ec
    lea ebp, [esi + 1]
    mov dword ptr [eax + 0x44], ebp
    jmp ailxmidi_at_17f2
ailxmidi_at_17ec:
    lea edi, [esi - 1]
    mov dword ptr [eax + 0x44], edi
ailxmidi_at_17f2:
    mov eax, dword ptr [_S]
    mov ebx, dword ptr [eax + 0x44]
    cmp ebx, dword ptr [eax + 0x48]
    jne ailxmidi_at_17c4
ailxmidi_at_17ff:
    mov eax, dword ptr [_n]
    mov edx, dword ptr [_S]
    dec eax
    {noimm8s} add edx, 0x6d4
    mov dword ptr [_n], eax
    mov dword ptr [_S], edx
    test eax, eax
    {disp32} jne ailxmidi_at_119e
ailxmidi_at_1824:
    mov eax, dword ptr [esp + 0x1c]
    cmp dword ptr [eax + 0x1a8], 0
    jle ailxmidi_at_1870
    mov ax, word ptr [eax + 0x1a8]
    push 0
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    mov eax, dword ptr [esp + 0x24]
    {noimm8s} push 0x502
    mov esi, dword ptr [eax]
    push esi
    call _AIL_call_driver
    add esp, 0x10
    mov eax, dword ptr [esp + 0x1c]
    {noimm8s} mov dword ptr [eax + 0x1a8], 0
    {noimm8s} mov dword ptr [eax + 0x1ac], 0
ailxmidi_at_1870:
    xor edi, edi
    mov dword ptr [_entry], edi
ailxmidi_at_1878:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    ret
    nop
_XMI_attempt_MDI_detection:
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov ebp, dword ptr [esp + 0x28]
    mov esi, dword ptr [esp + 0x2c]
    {noimm8s} mov ecx, 6
    mov edi, esp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {disp8} mov eax, dword ptr [ebp]
    mov eax, dword ptr [eax + 0xc]
    cmp word ptr [eax + 0x10], 0
    {disp32} jbe ailxmidi_at_191e
    mov edx, dword ptr [eax + 0xc]
    mov ebx, dword ptr [eax + 0xc]
    shr edx, 0x10
    {noimm8s} and ebx, 0xffff
    shl edx, 4
    movsx eax, word ptr [esp]
    add ebx, edx
    cmp eax, 1
    jge ailxmidi_at_18cc
    mov ax, word ptr [ebx]
    mov word ptr [esp], ax
ailxmidi_at_18cc:
    movsx eax, word ptr [esp + 2]
    cmp eax, 1
    jge ailxmidi_at_18df
    mov ax, word ptr [ebx + 2]
    mov word ptr [esp + 2], ax
ailxmidi_at_18df:
    movsx eax, word ptr [esp + 4]
    cmp eax, 1
    jge ailxmidi_at_18f2
    mov ax, word ptr [ebx + 4]
    mov word ptr [esp + 4], ax
ailxmidi_at_18f2:
    movsx eax, word ptr [esp + 6]
    cmp eax, 1
    jge ailxmidi_at_1905
    mov ax, word ptr [ebx + 6]
    mov word ptr [esp + 6], ax
ailxmidi_at_1905:
    xor eax, eax
ailxmidi_at_1907:
    cmp dword ptr [esp + eax + 8], 1
    jge ailxmidi_at_1916
    mov edx, dword ptr [ebx + eax + 8]
    mov dword ptr [esp + eax + 8], edx
ailxmidi_at_1916:
    add eax, 4
    cmp eax, 0x10
    jne ailxmidi_at_1907
ailxmidi_at_191e:
    {disp8} mov eax, dword ptr [ebp]
    mov esi, dword ptr [eax + 0xc]
    {noimm8s} mov ecx, 6
    push 0
    lea edi, [esi + 0x16]
    lea esi, [esp + 4]
    push 0
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} push 0x304
    {disp8} mov ebx, dword ptr [ebp]
    push ebx
    call _AIL_call_driver
    add esp, 0x10
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    ret
    {load} mov eax, eax
_XMI_destroy_MDI_driver:
    push esi
    push edi
    push ebp
    mov ebp, dword ptr [esp + 0x10]
    mov edx, dword ptr [ebp + 0x1c]
    xor edi, edi
    test edx, edx
    jle ailxmidi_at_197e
    xor esi, esi
ailxmidi_at_1962:
    mov eax, dword ptr [ebp + 0x18]
    add eax, esi
    push eax
    inc edi
    call _AIL_end_sequence
    {noimm8s} add esi, 0x6d4
    mov ebx, dword ptr [ebp + 0x1c]
    add esp, 4
    cmp edi, ebx
    jl ailxmidi_at_1962
ailxmidi_at_197e:
    mov ecx, dword ptr [ebp + 0xc]
    push ecx
    call _AIL_release_timer_handle
    {noimm8s} imul eax, dword ptr [ebp + 0x1c], 0x6d4
    add esp, 4
    push eax
    mov edi, dword ptr [ebp + 0x18]
    push edi
    call _MEM_free_lock
    add esp, 8
    {noimm8s} push 0x1d0
    push ebp
    call _MEM_free_lock
    add esp, 8
    pop ebp
    pop edi
    pop esi
    ret
_XMI_construct_MDI_driver:
    push esi
    push edi
    push ebp
    sub esp, 0x44
    call AILXMIDI_start_
    {noimm8s} push 0x1d0
    call _MEM_alloc_lock
    mov ebp, eax
    add esp, 4
    test eax, eax
    jne ailxmidi_at_19e6
    {noimm8s} mov ecx, 9
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23916
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    {disp32} jmp ailxmidi_at_203b
ailxmidi_at_19e6:
    mov edx, dword ptr [esp + 0x54]
    mov dword ptr [eax], edx
    mov ebx, dword ptr [edx + 0x10]
    mov eax, edx
    cmp ebx, 1
    je ailxmidi_at_1a22
    {noimm8s} mov ecx, 5
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23956
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    {noimm8s} push 0x1d0
    mov esi, ebp
    push esi
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_1a22:
    lea edx, [esp + 0x18]
    push edx
    push 0
    {noimm8s} push 0x301
    push eax
    call _AIL_call_driver
    add esp, 0x10
    xor eax, eax
    mov ax, word ptr [esp + 0x1e]
    mov edx, eax
    xor eax, eax
    shl edx, 4
    mov ax, word ptr [esp + 0x18]
    add edx, eax
    mov eax, ebp
    mov dword ptr [eax + 4], edx
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [esp + 0x1c]
    mov dx, word ptr [esp + 0x1a]
    shl eax, 4
    add eax, edx
    mov edx, ebp
    mov dword ptr [edx + 8], eax
    mov eax, dword ptr [edx + 4]
    mov edx, dword ptr [eax]
    shr edx, 0x10
    mov eax, dword ptr [eax]
    shl edx, 4
    {noimm8s} and eax, 0xffff
    add eax, edx
    je ailxmidi_at_1aa5
    cmp byte ptr [eax], 0
    je ailxmidi_at_1aa5
    call getenv_
    test eax, eax
    je ailxmidi_at_1aa5
    cmp byte ptr [eax], 0
    je ailxmidi_at_1aa5
    mov esi, ebp
    {noimm8s} mov ebx, 0x80
    mov esi, dword ptr [esi + 8]
    mov edx, eax
    mov eax, esi
    call strncpy_
ailxmidi_at_1aa5:
    mov eax, dword ptr [ebp + 4]
    mov esi, dword ptr [eax + 4]
    mov edx, dword ptr [eax + 4]
    shr esi, 0x10
    {noimm8s} and edx, 0xffff
    shl esi, 4
    add edx, esi
    je ailxmidi_at_1b1a
    cmp byte ptr [edx], 0
    je ailxmidi_at_1b1a
    mov edi, dword ptr [ebp + 8]
    {noimm8s} mov esi, OFFSET FLAT:_GTL_prefix
    {noimm8s} add edi, 0x80
    push edi
ailxmidi_at_1ad2:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je ailxmidi_at_1aea
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne ailxmidi_at_1ad2
ailxmidi_at_1aea:
    pop edi
    mov edi, dword ptr [ebp + 8]
    mov esi, edx
    {noimm8s} add edi, 0x80
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
ailxmidi_at_1aff:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je ailxmidi_at_1b17
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne ailxmidi_at_1aff
ailxmidi_at_1b17:
    pop edi
    jmp ailxmidi_at_1b24
ailxmidi_at_1b1a:
    mov eax, dword ptr [ebp + 8]
    mov byte ptr [eax + 0x80], 0
ailxmidi_at_1b24:
    {noimm8s} mov ebx, 0x18
    {noimm8s} mov edx, 0xffffffff
    {noimm8s} mov eax, OFFSET FLAT:_AIL_last_IO_attempt
    mov esi, dword ptr [esp + 0x58]
    xor ecx, ecx
    call memset_
    mov dword ptr [esp + 0x38], ecx
    test esi, esi
    je ailxmidi_at_1b7a
    {noimm8s} mov ecx, 6
    {noimm8s} mov edi, OFFSET FLAT:_AIL_last_IO_attempt
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov edi, dword ptr [esp + 0x58]
    push edi
    push ebp
    call _XMI_attempt_MDI_detection
    add esp, 8
    test eax, eax
    je ailxmidi_at_1b7a
    {noimm8s} mov eax, 1
    {noimm8s} mov ecx, 6
    mov edi, esp
    mov esi, dword ptr [esp + 0x58]
    mov dword ptr [esp + 0x38], eax
    rep movsd dword ptr es:[edi], dword ptr [esi]
ailxmidi_at_1b7a:
    cmp dword ptr [esp + 0x38], 0
    jne ailxmidi_at_1bc7
    {disp8} mov ebx, dword ptr [ebp]
    push ebx
    call _AIL_get_IO_environment
    mov dword ptr [esp + 0x38], eax
    add esp, 4
    test eax, eax
    je ailxmidi_at_1bc7
    {noimm8s} mov ecx, 6
    push eax
    {noimm8s} mov edi, OFFSET FLAT:_AIL_last_IO_attempt
    mov esi, eax
    push ebp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    call _XMI_attempt_MDI_detection
    add esp, 8
    test eax, eax
    je ailxmidi_at_1bc7
    {noimm8s} mov edi, 1
    {noimm8s} mov ecx, 6
    mov esi, dword ptr [esp + 0x34]
    mov dword ptr [esp + 0x38], edi
    mov edi, esp
    rep movsd dword ptr es:[edi], dword ptr [esi]
ailxmidi_at_1bc7:
    mov eax, dword ptr [esp + 0x38]
    test eax, eax
    {disp32} jne ailxmidi_at_1c6f
    cmp dword ptr [_AIL_preference + 64], 1
    {disp32} jne ailxmidi_at_1c6f
    mov dword ptr [esp + 0x40], eax
    mov dword ptr [esp + 0x3c], eax
    jmp ailxmidi_at_1c57
ailxmidi_at_1bea:
    mov esi, dword ptr [eax + 0xc]
    shr esi, 0x10
    mov eax, dword ptr [eax + 0xc]
    shl esi, 4
    {noimm8s} and eax, 0xffff
    mov edx, dword ptr [esp + 0x3c]
    add eax, esi
    add edx, eax
    mov dword ptr [esp + 0x30], edx
    test edi, edi
    jne ailxmidi_at_1c19
    {noimm8s} mov ecx, 6
    {noimm8s} mov edi, OFFSET FLAT:_AIL_last_IO_attempt
    mov esi, edx
    rep movsd dword ptr es:[edi], dword ptr [esi]
ailxmidi_at_1c19:
    mov edx, dword ptr [esp + 0x30]
    push edx
    push ebp
    call _XMI_attempt_MDI_detection
    add esp, 8
    test eax, eax
    je ailxmidi_at_1c43
    {noimm8s} mov esi, 1
    {noimm8s} mov ecx, 6
    mov edi, esp
    mov dword ptr [esp + 0x38], esi
    mov esi, dword ptr [esp + 0x30]
    rep movsd dword ptr es:[edi], dword ptr [esi]
    jmp ailxmidi_at_1c6f
ailxmidi_at_1c43:
    mov ebx, dword ptr [esp + 0x3c]
    mov ecx, dword ptr [esp + 0x40]
    add ebx, 0x18
    inc ecx
    mov dword ptr [esp + 0x3c], ebx
    mov dword ptr [esp + 0x40], ecx
ailxmidi_at_1c57:
    {disp8} mov eax, dword ptr [ebp]
    mov eax, dword ptr [eax + 0xc]
    xor esi, esi
    mov edi, dword ptr [esp + 0x40]
    mov si, word ptr [eax + 0x10]
    cmp esi, edi
    {disp32} jg ailxmidi_at_1bea
ailxmidi_at_1c6f:
    cmp dword ptr [esp + 0x38], 0
    jne ailxmidi_at_1c9e
    {noimm8s} mov ecx, 8
    {noimm8s} push 0x1d0
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23980
    push ebp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_1c9e:
    {noimm8s} mov ecx, 6
    push 0
    lea esi, [esp + 4]
    {noimm8s} mov edi, OFFSET FLAT:_AIL_last_IO_attempt
    push 0
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} push 0x305
    {disp8} mov eax, dword ptr [ebp]
    push eax
    call _AIL_call_driver
    {disp8} mov eax, dword ptr [ebp]
    add esp, 0x10
    {noimm8s} mov dword ptr [eax + 0x14], 1
    lea eax, [esp + 0x18]
    push eax
    push 0
    {noimm8s} push 0x501
    {disp8} mov edx, dword ptr [ebp]
    push edx
    call _AIL_call_driver
    add esp, 0x10
    cmp word ptr [esp + 0x18], 0
    jne ailxmidi_at_1d35
    {noimm8s} mov ecx, 0xa
    push 0
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24012
    push 0
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    {noimm8s} push 0x306
    {disp8} mov edx, dword ptr [ebp]
    push edx
    call _AIL_call_driver
    add esp, 0x10
    {noimm8s} push 0x1d0
    {disp8} mov eax, dword ptr [ebp]
    push ebp
    {noimm8s} mov dword ptr [eax + 0x14], 0
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_1d35:
    mov eax, dword ptr [_AIL_preference + 44]
    mov dword ptr [ebp + 0x1c], eax
    {noimm8s} imul eax, eax, 0x6d4
    push eax
    call _MEM_alloc_lock
    add esp, 4
    mov dword ptr [ebp + 0x18], eax
    test eax, eax
    jne ailxmidi_at_1d98
    {noimm8s} mov ecx, 0xa
    push eax
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24056
    push eax
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} push 0x306
    {disp8} mov eax, dword ptr [ebp]
    push eax
    call _AIL_call_driver
    add esp, 0x10
    {noimm8s} push 0x1d0
    {disp8} mov eax, dword ptr [ebp]
    push ebp
    {noimm8s} mov dword ptr [eax + 0x14], 0
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_1d98:
    mov edi, dword ptr [ebp + 0x1c]
    xor esi, esi
    test edi, edi
    jle ailxmidi_at_1dc1
    xor eax, eax
ailxmidi_at_1da3:
    mov edi, dword ptr [ebp + 0x18]
    {noimm8s} mov dword ptr [edi + eax + 4], 1
    mov edi, dword ptr [ebp + 0x18]
    mov dword ptr [edi + eax], ebp
    inc esi
    mov ebx, dword ptr [ebp + 0x1c]
    {noimm8s} add eax, 0x6d4
    cmp esi, ebx
    jl ailxmidi_at_1da3
ailxmidi_at_1dc1:
    {noimm8s} mov eax, 0xf4240
    mov edx, eax
    mov esi, dword ptr [_AIL_preference + 40]
    sar edx, 0x1f
    idiv esi
    {noimm8s} mov dword ptr [ebp + 0x1a0], 0
    {noimm8s} mov dword ptr [ebp + 0x1a4], 0
    {noimm8s} mov dword ptr [ebp + 0x1a8], 0
    {noimm8s} mov dword ptr [ebp + 0x1ac], 0
    {noimm8s} mov dword ptr [ebp + 0x14], 0
    mov esi, ebp
    mov dword ptr [ebp + 0x10], eax
    lea eax, [ebp + 0x40]
    xor edx, edx
    {disp8} lea eax, [eax + eiz*1]
ailxmidi_at_1e10:
    add esi, 4
    mov dword ptr [esi + 0x1c], edx
    mov dword ptr [esi + 0x5c], edx
    mov dword ptr [esi + 0x9c], edx
    mov dword ptr [esi + 0xdc], edx
    mov dword ptr [esi + 0x11c], edx
    mov dword ptr [esi + 0x15c], edx
    cmp esi, eax
    jne ailxmidi_at_1e10
    {noimm8s} push OFFSET FLAT:_XMI_serve
    call _AIL_register_timer
    add esp, 4
    mov dword ptr [ebp + 0xc], eax
    cmp eax, -1
    jne ailxmidi_at_1ea7
    {noimm8s} mov ecx, 5
    push 0
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24096
    push 0
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    {noimm8s} push 0x306
    {disp8} mov edi, dword ptr [ebp]
    push edi
    call _AIL_call_driver
    {disp8} mov eax, dword ptr [ebp]
    {noimm8s} mov dword ptr [eax + 0x14], 0
    {noimm8s} imul eax, dword ptr [ebp + 0x1c], 0x6d4
    add esp, 0x10
    push eax
    mov ebx, dword ptr [ebp + 0x18]
    push ebx
    call _MEM_free_lock
    add esp, 8
    {noimm8s} push 0x1d0
    push ebp
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_1ea7:
    push ebp
    push eax
    call _AIL_set_timer_user
    {disp8} mov eax, dword ptr [ebp]
    {noimm8s} mov dword ptr [eax + 0x20], OFFSET FLAT:_XMI_destroy_MDI_driver
    {disp8} mov eax, dword ptr [ebp]
    xor edi, edi
    add esp, 8
    mov dword ptr [eax + 0x24], ebp
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    nop
ailxmidi_at_1ed0:
    push 0
    mov esi, edi
    push 0x72
    {noimm8s} or si, 0xb0
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0
    mov eax, edi
    push 0
    or al, 0xc0
    push eax
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0x40
    mov eax, edi
    push 0
    or al, 0xe0
    push eax
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0
    push 0x70
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0
    push 1
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    mov eax, dword ptr [_AIL_preference + 48]
    push eax
    push 7
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0x40
    push 0xa
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0x7f
    push 0xb
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0
    push 0x40
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0x28
    push 0x5b
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0
    push 0x5d
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0
    push 0x64
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0
    push 0x65
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    push 0
    push 0x26
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    mov edx, dword ptr [_AIL_preference + 60]
    push edx
    push 6
    push esi
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
    cmp dword ptr [ebp + 0x1a8], 0
    jle ailxmidi_at_1ffb
    mov ax, word ptr [ebp + 0x1a8]
    push 0
    mov word ptr [esp + 0x2c], ax
    lea eax, [esp + 0x28]
    push eax
    {noimm8s} push 0x502
    {disp8} mov ecx, dword ptr [ebp]
    push ecx
    call _AIL_call_driver
    {noimm8s} mov dword ptr [ebp + 0x1a8], 0
    add esp, 0x10
    {noimm8s} mov dword ptr [ebp + 0x1ac], 0
ailxmidi_at_1ffb:
    {noimm8s} test di, 3
    jne ailxmidi_at_2010
    push 3
    call _AIL_delay
    add esp, 4
    {disp8} lea eax, [eax + eiz*1]
ailxmidi_at_2010:
    inc edi
    cmp edi, 0x10
    {disp32} jl ailxmidi_at_1ed0
    mov ecx, dword ptr [_AIL_preference + 40]
    push ecx
    mov esi, dword ptr [ebp + 0xc]
    push esi
    call _AIL_set_timer_frequency
    add esp, 8
    mov edi, dword ptr [ebp + 0xc]
    push edi
    call _AIL_start_timer
    add esp, 4
    mov eax, ebp
ailxmidi_at_203b:
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    {load} mov eax, eax
_AIL_API_install_MDI_driver_file:
    push esi
    push edi
    mov edi, dword ptr [esp + 0xc]
    push 0
    push edi
    call _FILE_read
    mov esi, eax
    add esp, 8
    test eax, eax
    jne ailxmidi_at_207e
    {noimm8s} mov ecx, 5
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24120
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    pop edi
    pop esi
    ret
ailxmidi_at_207e:
    push edi
    call _FILE_size
    add esp, 4
    push eax
    push esi
    call _AIL_install_driver
    add esp, 8
    mov edi, eax
    mov eax, esi
    call dword ptr [_MEM_free]
    test edi, edi
    jne ailxmidi_at_20a4
    xor eax, eax
    pop edi
    pop esi
    ret
ailxmidi_at_20a4:
    mov edx, dword ptr [esp + 0x10]
    push edx
    push edi
    call _XMI_construct_MDI_driver
    add esp, 8
    mov esi, eax
    test eax, eax
    jne ailxmidi_at_20c1
    push edi
    call _AIL_uninstall_driver
    add esp, 4
ailxmidi_at_20c1:
    mov eax, esi
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
_AIL_API_install_MDI_driver_image:
    push esi
    push edi
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_install_driver
    mov esi, eax
    add esp, 8
    test eax, eax
    je ailxmidi_at_2109
    mov ecx, dword ptr [esp + 0x14]
    push ecx
    push eax
    call _XMI_construct_MDI_driver
    add esp, 8
    mov edi, eax
    test eax, eax
    jne ailxmidi_at_2107
    push esi
    call _AIL_uninstall_driver
    add esp, 4
ailxmidi_at_2107:
    mov eax, edi
ailxmidi_at_2109:
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax + eiz*1]
_AIL_API_install_MDI_INI:
    push esi
    push edi
    {noimm8s} sub esp, 0x118
    {noimm8s} push OFFSET FLAT:__nullarea + 24144
    lea eax, [esp + 4]
    push eax
    call _AIL_read_INI
    add esp, 8
    test eax, eax
    jne ailxmidi_at_2142
    {noimm8s} mov ecx, 7
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24152
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    jmp ailxmidi_at_215a
ailxmidi_at_2142:
    lea eax, [esp + 0x100]
    push eax
    lea eax, [esp + 0x84]
    push eax
    call _AIL_install_MDI_driver_file
    add esp, 8
ailxmidi_at_215a:
    {noimm8s} add esp, 0x118
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    nop
_AIL_API_uninstall_MDI_driver:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [eax]
    push edx
    call _AIL_uninstall_driver
    add esp, 4
    ret
_AIL_API_set_GTL_filename_prefix:
    push esi
    push edi
    mov esi, dword ptr [esp + 0xc]
    {noimm8s} mov edi, OFFSET FLAT:_GTL_prefix
    push edi
ailxmidi_at_218c:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je ailxmidi_at_21a4
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne ailxmidi_at_218c
ailxmidi_at_21a4:
    pop edi
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    lea edx, [ecx - 1]
    test edx, edx
    je ailxmidi_at_21f5
ailxmidi_at_21b6:
    xor eax, eax
    mov al, byte ptr [edx + _GTL_prefix]
    cmp eax, 0x5c
    jne ailxmidi_at_21e2
    {noimm8s} mov edi, OFFSET FLAT:_GTL_prefix
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    dec ecx
    cmp edx, ecx
    jne ailxmidi_at_21f5
    xor bl, bl
    mov byte ptr [ecx + _GTL_prefix], bl
    pop edi
    pop esi
    ret
ailxmidi_at_21e2:
    cmp eax, 0x2e
    jne ailxmidi_at_21f2
    xor ah, ah
    mov byte ptr [edx + _GTL_prefix], ah
    pop edi
    pop esi
    ret
ailxmidi_at_21f2:
    dec edx
    jne ailxmidi_at_21b6
ailxmidi_at_21f5:
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {load} mov edx, edx
_AIL_API_allocate_sequence_handle:
    push esi
    push edi
    mov esi, dword ptr [esp + 0xc]
    call _AIL_lock
    mov edx, dword ptr [esi + 0x1c]
    xor eax, eax
    test edx, edx
    jle ailxmidi_at_222b
    mov edx, dword ptr [esi + 0x18]
ailxmidi_at_2217:
    cmp dword ptr [edx + 4], 1
    je ailxmidi_at_222b
    inc eax
    mov ebx, dword ptr [esi + 0x1c]
    {noimm8s} add edx, 0x6d4
    cmp eax, ebx
    jl ailxmidi_at_2217
ailxmidi_at_222b:
    cmp eax, dword ptr [esi + 0x1c]
    jne ailxmidi_at_224c
    {noimm8s} mov ecx, 6
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24184
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    call _AIL_unlock
    xor eax, eax
    pop edi
    pop esi
    ret
ailxmidi_at_224c:
    {noimm8s} imul eax, eax, 0x6d4
    mov esi, dword ptr [esi + 0x18]
    add esi, eax
    push esi
    {noimm8s} mov dword ptr [esi + 4], 2
    call _XMI_init_sequence_state
    add esp, 4
    call _AIL_unlock
    mov eax, esi
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    {disp8} lea eax, [eax]
_AIL_API_release_sequence_handle:
    push esi
    mov esi, dword ptr [esp + 8]
    test esi, esi
    je ailxmidi_at_2299
    push esi
    call _AIL_stop_sequence
    add esp, 4
    {noimm8s} mov dword ptr [esi + 4], 1
ailxmidi_at_2299:
    pop esi
    ret
    {disp8} lea eax, [eax]
    {load} mov ecx, ecx
_AIL_API_init_sequence:
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov edx, dword ptr [esp + 0x28]
    test edx, edx
    jne ailxmidi_at_22b5
    xor eax, eax
    {disp32} jmp ailxmidi_at_2644
ailxmidi_at_22b5:
    mov ebx, dword ptr [esp + 0x30]
    push ebx
    mov ecx, dword ptr [esp + 0x30]
    push ecx
    {noimm8s} mov dword ptr [edx + 4], 2
    call _XMI_find_sequence
    add esp, 8
    test eax, eax
    jne ailxmidi_at_22ea
    {noimm8s} mov ecx, 6
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24212
    rep movsd dword ptr es:[edi], dword ptr [esi]
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_22ea:
    mov edx, dword ptr [eax + 4]
    mov esi, edx
    mov ebx, edx
    {noimm8s} and esi, 0xff
    {noimm8s} and ebx, 0xff00
    shl esi, 0x18
    shl ebx, 8
    add esi, ebx
    mov ebx, edx
    {noimm8s} and ebx, 0xff0000
    {noimm8s} and edx, 0xff000000
    shr ebx, 8
    shr edx, 0x18
    add ebx, esi
    add edx, ebx
    add edx, 8
    lea edi, [eax + edx]
    mov edx, dword ptr [esp + 0x28]
    {noimm8s} mov dword ptr [edx + 8], 0
    {noimm8s} mov dword ptr [edx + 0xc], 0
    lea esi, [eax + 0xc]
    {noimm8s} mov dword ptr [edx + 0x10], 0
    cmp esi, edi
    {disp32} jae ailxmidi_at_23da
ailxmidi_at_2347:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 24236
    mov eax, esi
    call strncmp_
    test eax, eax
    jne ailxmidi_at_2363
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [eax + 8], esi
ailxmidi_at_2363:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 24244
    mov eax, esi
    call strncmp_
    test eax, eax
    jne ailxmidi_at_237f
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [eax + 0xc], esi
ailxmidi_at_237f:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 24252
    mov eax, esi
    call strncmp_
    test eax, eax
    jne ailxmidi_at_239b
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [eax + 0x10], esi
ailxmidi_at_239b:
    mov eax, dword ptr [esi + 4]
    mov ebx, eax
    mov edx, eax
    {noimm8s} and ebx, 0xff
    {noimm8s} and edx, 0xff00
    shl ebx, 0x18
    shl edx, 8
    add ebx, edx
    mov edx, eax
    {noimm8s} and edx, 0xff0000
    {noimm8s} and eax, 0xff000000
    shr edx, 8
    shr eax, 0x18
    add edx, ebx
    add eax, edx
    add eax, 8
    add esi, eax
    cmp esi, edi
    {disp32} jb ailxmidi_at_2347
ailxmidi_at_23da:
    mov eax, dword ptr [esp + 0x28]
    cmp dword ptr [eax + 0x10], 0
    jne ailxmidi_at_23fe
    {noimm8s} mov ecx, 6
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24212
    xor eax, eax
    rep movsd dword ptr es:[edi], dword ptr [esi]
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_23fe:
    {noimm8s} mov dword ptr [eax + 0x18], 0
    {noimm8s} mov dword ptr [eax + 0x1c], 0
    {noimm8s} mov dword ptr [eax + 0x20], 0
    push eax
    {noimm8s} mov dword ptr [eax + 0x24], 0
    mov edi, eax
    {noimm8s} mov dword ptr [eax + 0x28], 1
    call _XMI_init_sequence_state
    mov eax, edi
    mov edx, edi
    mov eax, dword ptr [eax + 0x10]
    {noimm8s} mov dword ptr [edx + 0x40], 0
    {noimm8s} mov dword ptr [edx + 0x3c], 0
    {noimm8s} mov dword ptr [edx + 0x44], 0x64
    {noimm8s} mov dword ptr [edx + 0x48], 0x64
    {noimm8s} mov dword ptr [edx + 0x50], 0
    {noimm8s} mov dword ptr [edx + 0x4c], 0
    add eax, 8
    {noimm8s} mov dword ptr [edx + 0x54], 0
    mov dword ptr [edx + 0x14], eax
    mov eax, dword ptr [_AIL_preference + 48]
    mov dword ptr [edx + 0x34], eax
    add esp, 4
    mov ebp, dword ptr [edx + 8]
    mov dword ptr [edx + 0x38], eax
    test ebp, ebp
    {disp32} je ailxmidi_at_263f
    {noimm8s} mov ebx, 0x200
    {noimm8s} mov eax, OFFSET FLAT:_type + 4
    mov edx, ebp
    call memmove_
    mov eax, edi
    mov eax, dword ptr [eax]
    mov edx, dword ptr [eax + 0x1a4]
    {noimm8s} mov ebp, OFFSET FLAT:_type + 4
    test edx, edx
    {disp32} je ailxmidi_at_2547
    mov edi, ebp
    xor esi, esi
ailxmidi_at_24ac:
    xor eax, eax
    mov ax, word ptr [ebp + 8]
    cmp esi, eax
    {disp32} jae ailxmidi_at_2547
    xor eax, eax
    mov ax, word ptr [edi + 0xa]
    mov edx, eax
    mov ebx, eax
    {noimm8s} and edx, 0xff
    {noimm8s} and ebx, 0xff00
    push edx
    shr ebx, 8
    mov eax, dword ptr [esp + 0x2c]
    push ebx
    mov eax, dword ptr [eax]
    push eax
    call dword ptr [eax + 0x1a4]
    add esp, 0xc
    lea ebx, [esi + 1]
    test eax, eax
    jne ailxmidi_at_24f3
    add edi, 2
    mov esi, ebx
    jmp ailxmidi_at_24ac
ailxmidi_at_24f3:
    mov edx, ebx
    lea eax, [ebx*2]
    {noimm8s} add eax, OFFSET FLAT:_type + 4
    jmp ailxmidi_at_250f
ailxmidi_at_2503:
    add eax, 2
    mov bx, word ptr [eax + 8]
    inc edx
    mov word ptr [eax + 6], bx
ailxmidi_at_250f:
    xor ebx, ebx
    mov bx, word ptr [ebp + 8]
    cmp edx, ebx
    jb ailxmidi_at_2503
    mov edx, ebx
    xor eax, eax
    dec edx
    mov al, byte ptr [ebp + 5]
    mov word ptr [ebp + 8], dx
    cmp eax, 2
    jge ailxmidi_at_253a
    mov dl, al
    sub dl, 2
    mov byte ptr [ebp + 5], dl
    dec byte ptr [ebp + 4]
    {disp32} jmp ailxmidi_at_24ac
ailxmidi_at_253a:
    mov ah, al
    sub ah, 2
    mov byte ptr [ebp + 5], ah
    {disp32} jmp ailxmidi_at_24ac
ailxmidi_at_2547:
    cmp word ptr [ebp + 8], 0
    {disp32} je ailxmidi_at_263f
    call _AIL_background
    test eax, eax
    je ailxmidi_at_2578
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24260
    {noimm8s} mov eax, 0xffffffff
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_2578:
    mov eax, dword ptr [esp + 0x28]
    mov eax, dword ptr [eax]
    mov ebx, dword ptr [eax + 0x14]
    inc ebx
    mov esi, dword ptr [esp + 0x28]
    mov dword ptr [eax + 0x14], ebx
    mov esi, dword ptr [esi]
    cmp dword ptr [esi + 0x1a8], 0
    jle ailxmidi_at_25cb
    mov ax, word ptr [esi + 0x1a8]
    push 0
    mov word ptr [esp + 0x14], ax
    lea eax, [esp + 0x10]
    push eax
    {noimm8s} push 0x502
    mov edi, dword ptr [esi]
    push edi
    call _AIL_call_driver
    {noimm8s} mov dword ptr [esi + 0x1a8], 0
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x1ac], 0
ailxmidi_at_25cb:
    mov eax, dword ptr [esp + 0x28]
    mov eax, dword ptr [eax]
    {noimm8s} mov ebx, 0x200
    mov eax, dword ptr [eax + 8]
    mov edx, ebp
    {noimm8s} add eax, 0x100
    call memmove_
    mov eax, esp
    push eax
    mov eax, dword ptr [esp + 0x2c]
    push 0
    mov eax, dword ptr [eax]
    {noimm8s} push 0x503
    mov ebp, dword ptr [eax]
    push ebp
    call _AIL_call_driver
    add esp, 0x10
    mov eax, dword ptr [esp + 0x28]
    mov eax, dword ptr [eax]
    dec dword ptr [eax + 0x14]
    cmp word ptr [esp], 0
    jne ailxmidi_at_263f
    mov eax, dword ptr [esp + 2]
    xor ah, ah
    cwde
    push eax
    movsx eax, word ptr [esp + 6]
    sar eax, 8
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 24280
    {noimm8s} push OFFSET FLAT:_AIL_error
    call sprintf_
    {noimm8s} mov eax, 0xffffffff
    add esp, 0x10
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    ret
ailxmidi_at_263f:
    {noimm8s} mov eax, 1
ailxmidi_at_2644:
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax]
    {load} mov ecx, ecx
_AIL_API_start_sequence:
    push esi
    mov esi, dword ptr [esp + 8]
    test esi, esi
    je ailxmidi_at_2681
    cmp dword ptr [esi + 4], 1
    je ailxmidi_at_2681
    push esi
    call _AIL_stop_sequence
    add esp, 4
    push esi
    call _XMI_init_sequence_state
    mov eax, dword ptr [esi + 0x10]
    {noimm8s} mov dword ptr [esi + 4], 4
    add eax, 8
    add esp, 4
    mov dword ptr [esi + 0x14], eax
ailxmidi_at_2681:
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    nop
_AIL_API_stop_sequence:
    push esi
    push edi
    push ebp
    sub esp, 4
    mov edi, dword ptr [esp + 0x14]
    test edi, edi
    {disp32} je ailxmidi_at_274a
    cmp dword ptr [edi + 4], 4
    {disp32} jne ailxmidi_at_274a
    push edi
    mov esi, edi
    {noimm8s} mov dword ptr [edi + 4], 8
    add edi, 0x40
    call _XMI_flush_note_queue
    add esp, 4
    mov ebp, dword ptr [edi - 0x40]
    mov dword ptr [esp], edi
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx]
ailxmidi_at_26d0:
    mov ecx, dword ptr [esi + 0x410]
    mov edi, dword ptr [esi + 0x90]
    cmp ecx, 0x40
    jl ailxmidi_at_26f3
    push 0
    mov eax, edi
    push 0x40
    or al, 0xb0
    push eax
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
ailxmidi_at_26f3:
    cmp dword ptr [esi + 0x1d0], 0x40
    jl ailxmidi_at_2704
    {noimm8s} mov dword ptr [ebp + edi*4 + 0x20], 0
ailxmidi_at_2704:
    cmp dword ptr [esi + 0x210], 0x40
    jl ailxmidi_at_271f
    push 0
    mov eax, edi
    push 0x70
    or al, 0xb0
    push eax
    push ebp
    call _XMI_MIDI_message
    add esp, 0x10
ailxmidi_at_271f:
    cmp dword ptr [esi + 0x190], 0x40
    jl ailxmidi_at_2740
    inc edi
    push edi
    push ebp
    call _AIL_release_channel
    add esp, 8
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    nop
ailxmidi_at_2740:
    mov ebx, dword ptr [esp]
    add esi, 4
    cmp esi, ebx
    jne ailxmidi_at_26d0
ailxmidi_at_274a:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    {disp8} lea eax, [eax]
_AIL_API_resume_sequence:
    push esi
    push edi
    push ebp
    sub esp, 4
    mov ebp, dword ptr [esp + 0x14]
    test ebp, ebp
    {disp32} je ailxmidi_at_27e7
    cmp dword ptr [ebp + 4], 8
    {disp32} jne ailxmidi_at_27e7
    mov edi, ebp
    {disp8} mov eax, dword ptr [ebp]
    xor esi, esi
    mov dword ptr [esp], eax
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
ailxmidi_at_2790:
    cmp dword ptr [edi + 0x190], 0x40
    jl ailxmidi_at_27c0
    mov ecx, dword ptr [esp]
    push ecx
    call _AIL_lock_channel
    dec eax
    add esp, 4
    cmp eax, -1
    jne ailxmidi_at_27ad
    mov eax, esi
ailxmidi_at_27ad:
    mov dword ptr [edi + 0x90], eax
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    nop
ailxmidi_at_27c0:
    inc esi
    add edi, 4
    cmp esi, 0x10
    jl ailxmidi_at_2790
    xor esi, esi
    {disp8} lea eax, [eax]
    {load} mov ecx, ecx
ailxmidi_at_27d0:
    push esi
    push ebp
    call _XMI_refresh_channel
    inc esi
    add esp, 8
    cmp esi, 0x10
    jl ailxmidi_at_27d0
    {noimm8s} mov dword ptr [ebp + 4], 4
ailxmidi_at_27e7:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    ret
    {load} mov eax, eax
_AIL_API_end_sequence:
    push esi
    mov esi, dword ptr [esp + 8]
    test esi, esi
    je ailxmidi_at_280f
    cmp dword ptr [esi + 4], 1
    je ailxmidi_at_280f
    push esi
    call _AIL_stop_sequence
    add esp, 4
    {noimm8s} mov dword ptr [esi + 4], 2
ailxmidi_at_280f:
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    {disp8} lea eax, [eax]
_AIL_API_set_sequence_loop_count:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    je ailxmidi_at_282f
    mov edx, dword ptr [esp + 8]
    mov dword ptr [eax + 0x28], edx
ailxmidi_at_282f:
    ret
_AIL_API_set_sequence_tempo:
    push esi
    mov ebx, dword ptr [esp + 8]
    mov ecx, dword ptr [esp + 0x10]
    test ebx, ebx
    je ailxmidi_at_2897
    mov eax, dword ptr [ebx]
    inc dword ptr [eax + 0x14]
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [ebx + 0x48], eax
    mov eax, dword ptr [ebx + 0x44]
    mov esi, dword ptr [ebx + 0x48]
    cmp eax, esi
    je ailxmidi_at_2892
    test ecx, ecx
    jne ailxmidi_at_285c
    mov dword ptr [ebx + 0x44], esi
    jmp ailxmidi_at_2892
ailxmidi_at_285c:
    mov eax, ecx
    shl eax, 5
    sub eax, ecx
    lea eax, [eax*4]
    add ecx, eax
    mov eax, dword ptr [ebx + 0x44]
    sub eax, esi
    lea ecx, [ecx*8]
    cdq
    xor eax, edx
    sub eax, edx
    mov esi, eax
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv esi
    {noimm8s} mov dword ptr [ebx + 0x4c], 0
    mov dword ptr [ebx + 0x50], eax
ailxmidi_at_2892:
    mov eax, dword ptr [ebx]
    dec dword ptr [eax + 0x14]
ailxmidi_at_2897:
    pop esi
    ret
    {disp32} lea eax, [eax]
    nop
_AIL_API_set_sequence_volume:
    push esi
    push ebp
    mov esi, dword ptr [esp + 0xc]
    mov ebx, dword ptr [esp + 0x14]
    test esi, esi
    je ailxmidi_at_291d
    mov eax, dword ptr [esi]
    inc dword ptr [eax + 0x14]
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esi + 0x38], eax
    mov eax, dword ptr [esi + 0x34]
    mov ecx, dword ptr [esi + 0x38]
    cmp eax, ecx
    jne ailxmidi_at_28cc
    mov eax, dword ptr [esi]
    dec dword ptr [eax + 0x14]
    pop ebp
    pop esi
    ret
ailxmidi_at_28cc:
    test ebx, ebx
    jne ailxmidi_at_28d5
    mov dword ptr [esi + 0x34], ecx
    jmp ailxmidi_at_290b
ailxmidi_at_28d5:
    mov eax, ebx
    shl eax, 5
    sub eax, ebx
    lea eax, [eax*4]
    add ebx, eax
    mov eax, dword ptr [esi + 0x34]
    sub eax, ecx
    lea ebx, [ebx*8]
    cdq
    xor eax, edx
    sub eax, edx
    mov ecx, eax
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv ecx
    {noimm8s} mov dword ptr [esi + 0x3c], 0
    mov dword ptr [esi + 0x40], eax
ailxmidi_at_290b:
    push esi
    call _XMI_update_volume
    mov eax, dword ptr [esi]
    mov ebp, dword ptr [eax + 0x14]
    dec ebp
    add esp, 4
    mov dword ptr [eax + 0x14], ebp
ailxmidi_at_291d:
    pop ebp
    pop esi
    ret
_AIL_API_sequence_status:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailxmidi_at_2929
    ret
ailxmidi_at_2929:
    mov eax, dword ptr [eax + 4]
    ret
    {disp8} lea eax, [eax]
_AIL_API_sequence_loop_count:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailxmidi_at_293e
    {noimm8s} mov eax, 0xffffffff
    ret
ailxmidi_at_293e:
    mov eax, dword ptr [eax + 0x28]
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    {load} mov eax, eax
_AIL_API_sequence_tempo:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailxmidi_at_2959
    ret
ailxmidi_at_2959:
    mov eax, dword ptr [eax + 0x44]
    ret
    {disp8} lea eax, [eax]
_AIL_API_sequence_volume:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailxmidi_at_2969
    ret
ailxmidi_at_2969:
    mov eax, dword ptr [eax + 0x34]
    ret
    {disp8} lea eax, [eax]
_AIL_API_timbre_status:
    sub esp, 0xc
    mov eax, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x18]
    shl eax, 8
    push 0
    or edx, eax
    lea eax, [esp + 4]
    push eax
    mov eax, dword ptr [esp + 0x18]
    mov word ptr [esp + 0xc], dx
    {noimm8s} push 0x504
    mov edx, dword ptr [eax]
    push edx
    call _AIL_call_driver
    add esp, 0x10
    add esp, 0xc
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
_AIL_API_install_timbre:
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov esi, dword ptr [esp + 0x28]
    cmp dword ptr [esi + 0x1a4], 0
    je ailxmidi_at_29e5
    mov ebx, dword ptr [esp + 0x30]
    push ebx
    mov ecx, dword ptr [esp + 0x30]
    push ecx
    push esi
    call dword ptr [esi + 0x1a4]
    add esp, 0xc
    test eax, eax
    je ailxmidi_at_29e5
    {noimm8s} mov eax, 1
    {disp32} jmp ailxmidi_at_2aa4
ailxmidi_at_29e5:
    mov al, byte ptr [esp + 0x30]
    mov edi, dword ptr [esi + 0x14]
    mov ebp, dword ptr [esi + 0x1a8]
    mov byte ptr [_locked + 14], al
    mov al, byte ptr [esp + 0x2c]
    inc edi
    mov byte ptr [_locked + 15], al
    mov dword ptr [esi + 0x14], edi
    test ebp, ebp
    jle ailxmidi_at_2a3f
    mov ax, word ptr [esi + 0x1a8]
    push 0
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    {noimm8s} push 0x502
    mov eax, dword ptr [esi]
    push eax
    call _AIL_call_driver
    {noimm8s} mov dword ptr [esi + 0x1a8], 0
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x1ac], 0
ailxmidi_at_2a3f:
    {noimm8s} mov ebx, 0xc
    mov eax, dword ptr [esi + 8]
    {noimm8s} mov edx, OFFSET FLAT:_locked + 4
    {noimm8s} add eax, 0x100
    call memmove_
    lea eax, [esp + 0xc]
    push eax
    push 0
    {noimm8s} push 0x503
    mov edx, dword ptr [esi]
    push edx
    call _AIL_call_driver
    mov ebx, dword ptr [esi + 0x14]
    dec ebx
    add esp, 0x10
    mov dword ptr [esi + 0x14], ebx
    cmp word ptr [esp + 0xc], 0
    jne ailxmidi_at_2a9f
    mov eax, dword ptr [esp + 0xe]
    xor ah, ah
    cwde
    push eax
    movsx eax, word ptr [esp + 0x12]
    sar eax, 8
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 24332
    {noimm8s} push OFFSET FLAT:_AIL_error
    call sprintf_
    add esp, 0x10
ailxmidi_at_2a9f:
    movsx eax, word ptr [esp + 0xc]
ailxmidi_at_2aa4:
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax]
    {load} mov ecx, ecx
_AIL_API_protect_timbre:
    sub esp, 0xc
    mov eax, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x18]
    shl eax, 8
    push 0
    or edx, eax
    lea eax, [esp + 4]
    mov word ptr [esp + 8], dx
    {noimm8s} mov edx, 1
    push eax
    mov eax, dword ptr [esp + 0x18]
    mov word ptr [esp + 0xe], dx
    {noimm8s} push 0x505
    mov edx, dword ptr [eax]
    push edx
    call _AIL_call_driver
    add esp, 0x10
    add esp, 0xc
    ret
    {load} mov eax, eax
_AIL_API_unprotect_timbre:
    sub esp, 0xc
    mov eax, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x18]
    shl eax, 8
    push 0
    or edx, eax
    lea eax, [esp + 4]
    mov word ptr [esp + 8], dx
    push eax
    xor edx, edx
    mov eax, dword ptr [esp + 0x18]
    mov word ptr [esp + 0xe], dx
    {noimm8s} push 0x505
    mov edx, dword ptr [eax]
    push edx
    call _AIL_call_driver
    add esp, 0x10
    add esp, 0xc
    ret
    {disp8} lea eax, [eax]
    {load} mov ecx, ecx
_AIL_API_active_sequence_count:
    push esi
    mov ecx, dword ptr [esp + 8]
    mov edx, dword ptr [ecx + 0x1c]
    xor ebx, ebx
    xor eax, eax
    test edx, edx
    jle ailxmidi_at_2b58
    mov edx, dword ptr [ecx + 0x18]
ailxmidi_at_2b43:
    cmp dword ptr [edx + 4], 4
    jne ailxmidi_at_2b4a
    inc ebx
ailxmidi_at_2b4a:
    inc eax
    mov esi, dword ptr [ecx + 0x1c]
    {noimm8s} add edx, 0x6d4
    cmp eax, esi
    jl ailxmidi_at_2b43
ailxmidi_at_2b58:
    mov eax, ebx
    pop esi
    ret
    {disp8} lea eax, [eax + eiz*1]
_AIL_API_controller_value:
    mov edx, dword ptr [esp + 4]
    test edx, edx
    jne ailxmidi_at_2b6e
    {noimm8s} mov eax, 0xffffffff
    ret
ailxmidi_at_2b6e:
    mov eax, dword ptr [esp + 8]
    mov ebx, dword ptr [esp + 0xc]
    dec eax
    push ebx
    or al, 0xb0
    push eax
    lea eax, [edx + 0xd0]
    push eax
    call _XMI_read_log
    add esp, 0xc
    ret
    {disp8} lea eax, [eax]
    {load} mov ecx, ecx
_AIL_API_channel_notes:
    mov ecx, dword ptr [esp + 4]
    test ecx, ecx
    jne ailxmidi_at_2b9b
    xor eax, eax
    ret
ailxmidi_at_2b9b:
    mov ebx, dword ptr [esp + 8]
    mov eax, ecx
    xor edx, edx
    dec ebx
    add ecx, 0x40
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx]
ailxmidi_at_2bb0:
    cmp ebx, dword ptr [eax + 0x514]
    jne ailxmidi_at_2bc0
    inc edx
    {disp32} lea eax, [eax]
    nop
ailxmidi_at_2bc0:
    add eax, 4
    cmp eax, ecx
    jne ailxmidi_at_2bb0
    mov eax, edx
    ret
    {disp32} lea eax, [eax]
_AIL_API_sequence_position:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [esp + 0x10]
    test edx, edx
    je ailxmidi_at_2c3a
    mov eax, dword ptr [edx]
    mov ebx, dword ptr [eax + 0x14]
    inc ebx
    mov edi, dword ptr [_AIL_preference + 52]
    mov dword ptr [eax + 0x14], ebx
    xor ecx, ecx
    mov ebx, dword ptr [edx + 0x58]
    mov esi, dword ptr [edx + 0x5c]
    mov eax, dword ptr [edx + 0x68]
    test edi, edi
    jle ailxmidi_at_2c1b
ailxmidi_at_2bf9:
    mov edi, dword ptr [edx + 0x64]
    mov ebp, dword ptr [edx + 0x6c]
    add eax, edi
    cmp eax, ebp
    jl ailxmidi_at_2c10
    inc ebx
    sub eax, ebp
    cmp ebx, dword ptr [edx + 0x60]
    jl ailxmidi_at_2c10
    inc esi
    xor ebx, ebx
ailxmidi_at_2c10:
    mov ebp, dword ptr [_AIL_preference + 52]
    inc ecx
    cmp ecx, ebp
    jl ailxmidi_at_2bf9
ailxmidi_at_2c1b:
    test esi, esi
    jge ailxmidi_at_2c21
    xor esi, esi
ailxmidi_at_2c21:
    mov eax, dword ptr [esp + 0x18]
    test eax, eax
    je ailxmidi_at_2c2b
    mov dword ptr [eax], esi
ailxmidi_at_2c2b:
    mov ecx, dword ptr [esp + 0x14]
    test ecx, ecx
    je ailxmidi_at_2c35
    mov dword ptr [ecx], ebx
ailxmidi_at_2c35:
    mov eax, dword ptr [edx]
    dec dword ptr [eax + 0x14]
ailxmidi_at_2c3a:
    pop ebp
    pop edi
    pop esi
    ret
    {load} mov eax, eax
_AIL_API_branch_index:
    push esi
    push edi
    push ebp
    mov edi, dword ptr [esp + 0x10]
    mov esi, dword ptr [esp + 0x14]
    test edi, edi
    {disp32} je ailxmidi_at_2cc5
    mov edx, dword ptr [edi + 0xc]
    test edx, edx
    {disp32} je ailxmidi_at_2cc5
    mov eax, edx
    lea ebp, [edx + 0xa]
    movsx ecx, word ptr [edx + 8]
    xor eax, edx
    test ecx, ecx
    jle ailxmidi_at_2c80
    mov edx, ebp
ailxmidi_at_2c6f:
    xor ebx, ebx
    mov bx, word ptr [edx]
    cmp ebx, esi
    je ailxmidi_at_2c80
    inc eax
    add edx, 6
    cmp eax, ecx
    jl ailxmidi_at_2c6f
ailxmidi_at_2c80:
    cmp eax, ecx
    je ailxmidi_at_2cc5
    mov edx, eax
    lea eax, [eax*4]
    sub eax, edx
    add eax, eax
    add ebp, eax
    mov eax, dword ptr [edi + 0x10]
    mov edx, dword ptr [ebp + 2]
    add eax, 8
    {noimm8s} mov dword ptr [edi + 0x2c], 0
    add eax, edx
    mov ebx, dword ptr [_AIL_preference + 56]
    mov dword ptr [edi + 0x14], eax
    test ebx, ebx
    jne ailxmidi_at_2cc5
    mov eax, edi
    lea edx, [edi + 0x10]
ailxmidi_at_2cb7:
    add eax, 4
    {noimm8s} mov dword ptr [eax + 0x7c], 0xffffffff
    cmp eax, edx
    jne ailxmidi_at_2cb7
ailxmidi_at_2cc5:
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    nop
_AIL_API_register_prefix_callback:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailxmidi_at_2cd9
    ret
ailxmidi_at_2cd9:
    mov ebx, dword ptr [esp + 8]
    mov edx, dword ptr [eax + 0x1c]
    mov dword ptr [eax + 0x1c], ebx
    mov eax, edx
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
_AIL_API_register_trigger_callback:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailxmidi_at_2cf9
    ret
ailxmidi_at_2cf9:
    mov ebx, dword ptr [esp + 8]
    mov edx, dword ptr [eax + 0x20]
    mov dword ptr [eax + 0x20], ebx
    mov eax, edx
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
_AIL_API_register_sequence_callback:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailxmidi_at_2d19
    ret
ailxmidi_at_2d19:
    mov ebx, dword ptr [esp + 8]
    mov edx, dword ptr [eax + 0x24]
    mov dword ptr [eax + 0x24], ebx
    mov eax, edx
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
_AIL_API_register_event_callback:
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 8]
    mov eax, dword ptr [edx + 0x1a0]
    mov dword ptr [edx + 0x1a0], ebx
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx]
    {load} mov ebx, ebx
_AIL_API_register_timbre_callback:
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 8]
    mov eax, dword ptr [edx + 0x1a4]
    mov dword ptr [edx + 0x1a4], ebx
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx]
    {load} mov ebx, ebx
_AIL_API_set_sequence_user_data:
    mov edx, dword ptr [esp + 4]
    test edx, edx
    je ailxmidi_at_2d8f
    mov eax, dword ptr [esp + 8]
    lea eax, [eax*4]
    add eax, edx
    mov edx, dword ptr [esp + 0xc]
    mov dword ptr [eax + 0x694], edx
ailxmidi_at_2d8f:
    ret
_AIL_API_sequence_user_data:
    mov edx, dword ptr [esp + 4]
    test edx, edx
    jne ailxmidi_at_2d9b
    xor eax, eax
    ret
ailxmidi_at_2d9b:
    mov eax, dword ptr [esp + 8]
    mov eax, dword ptr [edx + eax*4 + 0x694]
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx]
_AIL_API_register_ICA_array:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    je ailxmidi_at_2dbf
    mov edx, dword ptr [esp + 8]
    mov dword ptr [eax + 0x18], edx
ailxmidi_at_2dbf:
    ret
_AIL_API_lock_channel:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov eax, dword ptr [esp + 0x1c]
    {noimm8s} mov ebp, 0xffffffff
    {noimm8s} mov edi, 0x7fffffff
    mov edx, dword ptr [eax + 0x14]
    add eax, 0x20
    inc edx
    {noimm8s} mov esi, 8
    mov dword ptr [eax - 0xc], edx
    {noimm8s} mov edx, 1
ailxmidi_at_2de8:
    cmp esi, 9
    je ailxmidi_at_2e07
    mov ebx, dword ptr [eax + 0x20]
    cmp edx, ebx
    je ailxmidi_at_2e07
    cmp ebx, 2
    je ailxmidi_at_2e07
    mov ebx, dword ptr [eax + 0x160]
    cmp edi, ebx
    jle ailxmidi_at_2e07
    mov edi, ebx
    mov ebp, esi
ailxmidi_at_2e07:
    dec esi
    sub eax, 4
    cmp esi, 1
    jge ailxmidi_at_2de8
    cmp ebp, -1
    jne ailxmidi_at_2e47
    mov eax, dword ptr [esp + 0x1c]
    {noimm8s} mov esi, 8
    add eax, 0x20
    {noimm8s} mov edx, 1
ailxmidi_at_2e26:
    cmp esi, 9
    je ailxmidi_at_2e3e
    cmp edx, dword ptr [eax + 0x20]
    je ailxmidi_at_2e3e
    mov ebx, dword ptr [eax + 0x160]
    cmp edi, ebx
    jle ailxmidi_at_2e3e
    mov edi, ebx
    mov ebp, esi
ailxmidi_at_2e3e:
    dec esi
    sub eax, 4
    cmp esi, 1
    jge ailxmidi_at_2e26
ailxmidi_at_2e47:
    cmp ebp, -1
    jne ailxmidi_at_2e5e
    mov esi, dword ptr [esp + 0x1c]
    mov edi, dword ptr [esi + 0x14]
    dec edi
    xor eax, eax
    mov dword ptr [esi + 0x14], edi
    {disp32} jmp ailxmidi_at_2f58
ailxmidi_at_2e5e:
    push 0
    mov eax, ebp
    push 0x40
    or al, 0xb0
    push eax
    mov ecx, dword ptr [esp + 0x28]
    push ecx
    call _XMI_MIDI_message
    add esp, 0x10
    mov eax, dword ptr [esp + 0x1c]
    mov edi, dword ptr [esp + 0x1c]
    mov eax, dword ptr [eax + 0x1c]
    mov edi, dword ptr [edi + 0x18]
    mov dword ptr [esp + 4], eax
    test eax, eax
    {disp32} je ailxmidi_at_2f1e
    lea eax, [edi + 0x80]
    mov dword ptr [esp], eax
ailxmidi_at_2e97:
    cmp dword ptr [edi + 4], 1
    je ailxmidi_at_2efb
    mov eax, dword ptr [esp]
    mov esi, edi
    mov dword ptr [esp + 8], eax
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
ailxmidi_at_2eb0:
    mov ebx, dword ptr [esi + 0x514]
    cmp ebx, -1
    je ailxmidi_at_2ef0
    mov eax, ebx
    cmp ebp, dword ptr [edi + eax*4 + 0x90]
    jne ailxmidi_at_2ef0
    push 0
    push 0
    mov eax, dword ptr [esi + 0x594]
    push eax
    mov eax, ebx
    or al, 0x80
    push eax
    push edi
    call _XMI_send_channel_voice_message
    add esp, 0x14
    {noimm8s} mov dword ptr [esi + 0x514], 0xffffffff
    {disp32} lea eax, [eax]
    nop
ailxmidi_at_2ef0:
    mov edx, dword ptr [esp + 8]
    add esi, 4
    cmp esi, edx
    jne ailxmidi_at_2eb0
ailxmidi_at_2efb:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [esp]
    {noimm8s} add edi, 0x6d4
    dec eax
    {noimm8s} add edx, 0x6d4
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp], edx
    test eax, eax
    {disp32} jne ailxmidi_at_2e97
ailxmidi_at_2f1e:
    mov ecx, dword ptr [esp + 0x1c]
    lea eax, [ebp*4]
    add eax, ecx
    {noimm8s} mov dword ptr [eax + 0x60], 0
    mov esi, dword ptr [eax + 0x20]
    {noimm8s} mov dword ptr [eax + 0x20], 1
    mov dword ptr [eax + 0x120], esi
    mov esi, dword ptr [eax + 0xe0]
    mov dword ptr [eax + 0xa0], esi
    mov esi, dword ptr [ecx + 0x14]
    dec esi
    lea eax, [ebp + 1]
    mov dword ptr [ecx + 0x14], esi
ailxmidi_at_2f58:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    ret
    nop
_AIL_API_release_channel:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov eax, dword ptr [esp + 0x20]
    dec eax
    mov edx, dword ptr [esp + 0x1c]
    mov dword ptr [esp + 8], eax
    lea eax, [eax*4]
    add eax, edx
    mov ebx, dword ptr [eax + 0x20]
    cmp ebx, 1
    {disp32} jne ailxmidi_at_3080
    add dword ptr [edx + 0x14], ebx
    mov esi, dword ptr [eax + 0x120]
    mov dword ptr [eax + 0x20], esi
    mov esi, dword ptr [eax + 0xa0]
    push 0
    mov dword ptr [eax + 0xe0], esi
    mov eax, dword ptr [esp + 0xc]
    push 0x40
    or al, 0xb0
    push eax
    push edx
    mov esi, edx
    call _XMI_MIDI_message
    mov eax, esi
    mov edi, esi
    add esp, 0x10
    mov eax, dword ptr [eax + 0x1c]
    mov edi, dword ptr [edi + 0x18]
    mov dword ptr [esp + 4], eax
    test eax, eax
    {disp32} je ailxmidi_at_3046
    lea eax, [edi + 0x80]
    mov dword ptr [esp], eax
ailxmidi_at_2fd5:
    cmp dword ptr [edi + 4], 1
    je ailxmidi_at_3027
    mov ebp, dword ptr [esp]
    mov esi, edi
ailxmidi_at_2fe0:
    mov ecx, dword ptr [esi + 0x514]
    cmp ecx, -1
    je ailxmidi_at_3020
    mov eax, ecx
    mov edx, dword ptr [esp + 8]
    cmp edx, dword ptr [edi + eax*4 + 0x90]
    jne ailxmidi_at_3020
    push 0
    push 0
    mov ebx, dword ptr [esi + 0x594]
    mov eax, ecx
    push ebx
    or al, 0x80
    push eax
    push edi
    call _XMI_send_channel_voice_message
    add esp, 0x14
    {noimm8s} mov dword ptr [esi + 0x514], 0xffffffff
    {disp8} lea eax, [eax]
ailxmidi_at_3020:
    add esi, 4
    cmp esi, ebp
    jne ailxmidi_at_2fe0
ailxmidi_at_3027:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [esp]
    {noimm8s} add edi, 0x6d4
    dec eax
    {noimm8s} add edx, 0x6d4
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp], edx
    test eax, eax
    jne ailxmidi_at_2fd5
ailxmidi_at_3046:
    mov eax, dword ptr [esp + 8]
    mov ecx, dword ptr [esp + 0x1c]
    lea eax, [eax*4]
    add eax, ecx
    mov esi, dword ptr [eax + 0xa0]
    test esi, esi
    je ailxmidi_at_3079
    mov edi, dword ptr [esi + 4]
    mov eax, esi
    cmp edi, 1
    je ailxmidi_at_3079
    mov ebp, dword ptr [esp + 8]
    push ebp
    push esi
    call _XMI_refresh_channel
    add esp, 8
ailxmidi_at_3079:
    mov eax, dword ptr [esp + 0x1c]
    dec dword ptr [eax + 0x14]
ailxmidi_at_3080:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx]
_AIL_API_map_sequence_channel:
    mov eax, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 0xc]
    test eax, eax
    je ailxmidi_at_30c3
    mov edx, dword ptr [esp + 8]
    lea ecx, [ebx - 1]
    mov dword ptr [eax + edx*4 + 0x8c], ecx
    lea edx, [ebx*4]
    mov ebx, dword ptr [eax]
    add edx, ebx
    cmp dword ptr [edx + 0x1c], 1
    jne ailxmidi_at_30c3
    cmp eax, dword ptr [edx + 0x5c]
    je ailxmidi_at_30c3
    mov dword ptr [edx + 0x5c], eax
ailxmidi_at_30c3:
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
_AIL_API_true_sequence_channel:
    mov edx, dword ptr [esp + 4]
    test edx, edx
    jne ailxmidi_at_30db
    xor eax, eax
    ret
ailxmidi_at_30db:
    mov eax, dword ptr [esp + 8]
    mov eax, dword ptr [edx + eax*4 + 0x8c]
    inc eax
    ret
    {disp32} lea eax, [eax]
    {load} mov edx, edx
_AIL_API_send_channel_voice_message:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, dword ptr [esp + 0x1c]
    mov eax, dword ptr [esp + 0x20]
    mov ebp, dword ptr [esp + 0x28]
    mov edi, dword ptr [esp + 0x2c]
    inc dword ptr [esi + 0x14]
    test eax, eax
    jne ailxmidi_at_313f
    cmp dword ptr [esi + 0x1a0], 0
    je ailxmidi_at_312d
    push edi
    push ebp
    mov eax, dword ptr [esp + 0x2c]
    push eax
    push 0
    push esi
    call dword ptr [esi + 0x1a0]
    add esp, 0x14
    test eax, eax
    jne ailxmidi_at_3151
ailxmidi_at_312d:
    push edi
    push ebp
    mov edx, dword ptr [esp + 0x2c]
    push edx
    push esi
    call _XMI_MIDI_message
    add esp, 0x10
    jmp ailxmidi_at_3151
ailxmidi_at_313f:
    push 0
    push edi
    push ebp
    mov ebx, dword ptr [esp + 0x30]
    push ebx
    push eax
    call _XMI_send_channel_voice_message
    add esp, 0x14
ailxmidi_at_3151:
    cmp dword ptr [esi + 0x1a8], 0
    jle ailxmidi_at_3191
    mov ax, word ptr [esi + 0x1a8]
    push 0
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    {noimm8s} push 0x502
    mov ecx, dword ptr [esi]
    push ecx
    call _AIL_call_driver
    {noimm8s} mov dword ptr [esi + 0x1a8], 0
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x1ac], 0
ailxmidi_at_3191:
    dec dword ptr [esi + 0x14]
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax]
    {load} mov ecx, ecx
_AIL_API_send_sysex_message:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, dword ptr [esp + 0x18]
    mov edx, dword ptr [esi + 0x14]
    mov eax, dword ptr [esp + 0x1c]
    inc edx
    inc eax
    mov dword ptr [esi + 0x14], edx
    mov dword ptr [esp], eax
    mov eax, esp
    push eax
    call _XMI_read_VLN
    add esp, 4
    mov edi, esi
    mov ebp, dword ptr [esp]
    mov ebx, dword ptr [esp + 0x1c]
    push esi
    sub ebp, ebx
    mov dword ptr [esp + 8], ebx
    add ebp, eax
    call _XMI_flush_buffer
    add esp, 4
    {noimm8s} cmp ebp, 0x200
    jbe ailxmidi_at_31ed
    {noimm8s} mov ebx, 0x200
    jmp ailxmidi_at_31ef
ailxmidi_at_31ed:
    mov ebx, ebp
ailxmidi_at_31ef:
    mov eax, dword ptr [edi + 8]
    mov edx, dword ptr [esp + 4]
    {noimm8s} add eax, 0x100
    call memmove_
    mov ecx, dword ptr [edi + 0x1a8]
    inc ecx
    push edi
    mov dword ptr [edi + 0x1a8], ecx
    call _XMI_flush_buffer
    mov edi, dword ptr [esi + 0x14]
    dec edi
    add esp, 4
    mov dword ptr [esi + 0x14], edi
    add esp, 8
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
AILXMIDI_end_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    {disp32} je ailxmidi_at_3320
    {noimm8s} push OFFSET FLAT:AILXMIDI_end_
    {noimm8s} push OFFSET FLAT:AILXMIDI_start_
    call _VMM_unlock_range
    add esp, 8
    {noimm8s} push 0x80
    {noimm8s} push OFFSET FLAT:_GTL_prefix
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_entry
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_S
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_i
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_n
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_sequence_done
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_q
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_t
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_channel
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_status
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_type
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_len
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_ptr
    call _VMM_unlock
    xor ebx, ebx
    add esp, 8
    mov dword ptr [_locked], ebx
ailxmidi_at_3320:
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
