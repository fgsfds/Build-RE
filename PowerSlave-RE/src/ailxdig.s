# Reconstructed ailxdig.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
# Scaled MIDI pitch reference data; code entry remains at its original address.
midi_note_pitch:
    .include "midi_pitch.generated.inc"
AILXDIG_start_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    jne ailxdig_at_0028
    {noimm8s} push OFFSET FLAT:AILXDIG_end_
    {noimm8s} push OFFSET FLAT:AILXDIG_start_
    call _VMM_lock_range
    add esp, 8
    {noimm8s} mov dword ptr [_locked], 1
ailxdig_at_0028:
    pop edx
    pop ecx
    pop ebx
    ret
_XMI_write_log:
    push esi
    push edi
    mov edi, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 0x14]
    mov ebx, dword ptr [esp + 0x18]
    mov esi, dword ptr [esp + 0x10]
    {noimm8s} and esi, 0xf0
    mov ecx, dword ptr [esp + 0x10]
    and ecx, 0xf
    mov eax, ecx
    shl eax, 2
    add eax, edi
    {noimm8s} cmp esi, 0xc0
    jb ailxdig_at_0067
    jbe ailxdig_at_0072
    {noimm8s} cmp esi, 0xe0
    je ailxdig_at_007d
    pop edi
    pop esi
    ret
ailxdig_at_0067:
    {noimm8s} cmp esi, 0xb0
    je ailxdig_at_0093
    pop edi
    pop esi
    ret
ailxdig_at_0072:
    {noimm8s} and edx, 0xff
    mov dword ptr [eax], edx
    pop edi
    pop esi
    ret
ailxdig_at_007d:
    {noimm8s} and edx, 0xff
    mov dword ptr [eax + 0x40], edx
    xor edx, edx
    mov dl, bl
    mov dword ptr [eax + 0x80], edx
    pop edi
    pop esi
    ret
ailxdig_at_0093:
    cmp edx, 0x5b
    jb ailxdig_at_00e1
    {disp32} jbe ailxdig_at_01b9
    cmp edx, 0x70
    jb ailxdig_at_00cc
    {disp32} jbe ailxdig_at_0140
    cmp edx, 0x73
    jb ailxdig_at_00c0
    {disp32} jbe ailxdig_at_015a
    cmp edx, 0x77
    {disp32} je ailxdig_at_0167
    pop edi
    pop esi
    ret
ailxdig_at_00c0:
    cmp edx, 0x72
    {disp32} je ailxdig_at_014d
    pop edi
    pop esi
    ret
ailxdig_at_00cc:
    cmp edx, 0x6e
    jb ailxdig_at_00d5
    jbe ailxdig_at_0126
    jmp ailxdig_at_0133
ailxdig_at_00d5:
    cmp edx, 0x5d
    {disp32} je ailxdig_at_01c6
    pop edi
    pop esi
    ret
ailxdig_at_00e1:
    cmp edx, 7
    jb ailxdig_at_010f
    {disp32} jbe ailxdig_at_0182
    cmp edx, 0xb
    jb ailxdig_at_0103
    {disp32} jbe ailxdig_at_019e
    cmp edx, 0x40
    {disp32} je ailxdig_at_01ac
    pop edi
    pop esi
    ret
ailxdig_at_0103:
    cmp edx, 0xa
    {disp32} je ailxdig_at_0190
    pop edi
    pop esi
    ret
ailxdig_at_010f:
    cmp edx, 1
    {disp32} jb ailxdig_at_01de
    jbe ailxdig_at_0174
    cmp edx, 6
    {disp32} je ailxdig_at_01d3
    pop edi
    pop esi
    ret
ailxdig_at_0126:
    xor edx, edx
    mov dl, bl
    mov dword ptr [eax + 0xc0], edx
    pop edi
    pop esi
    ret
ailxdig_at_0133:
    xor edx, edx
    mov dl, bl
    mov dword ptr [eax + 0x100], edx
    pop edi
    pop esi
    ret
ailxdig_at_0140:
    xor edx, edx
    mov dl, bl
    mov dword ptr [eax + 0x140], edx
    pop edi
    pop esi
    ret
ailxdig_at_014d:
    xor edx, edx
    mov dl, bl
    mov dword ptr [eax + 0x180], edx
    pop edi
    pop esi
    ret
ailxdig_at_015a:
    xor edx, edx
    mov dl, bl
    mov dword ptr [eax + 0x1c0], edx
    pop edi
    pop esi
    ret
ailxdig_at_0167:
    xor edx, edx
    mov dl, bl
    mov dword ptr [eax + 0x200], edx
    pop edi
    pop esi
    ret
ailxdig_at_0174:
    xor eax, eax
    mov al, bl
    mov dword ptr [edi + ecx*4 + 0x240], eax
    pop edi
    pop esi
    ret
ailxdig_at_0182:
    xor eax, eax
    mov al, bl
    mov dword ptr [edi + ecx*4 + 0x280], eax
    pop edi
    pop esi
    ret
ailxdig_at_0190:
    xor eax, eax
    mov al, bl
    mov dword ptr [edi + ecx*4 + 0x2c0], eax
    pop edi
    pop esi
    ret
ailxdig_at_019e:
    xor eax, eax
    mov al, bl
    mov dword ptr [edi + ecx*4 + 0x300], eax
    pop edi
    pop esi
    ret
ailxdig_at_01ac:
    xor edx, edx
    mov dl, bl
    mov dword ptr [eax + 0x340], edx
    pop edi
    pop esi
    ret
ailxdig_at_01b9:
    xor edx, edx
    mov dl, bl
    mov dword ptr [eax + 0x380], edx
    pop edi
    pop esi
    ret
ailxdig_at_01c6:
    xor edx, edx
    mov dl, bl
    mov dword ptr [eax + 0x3c0], edx
    pop edi
    pop esi
    ret
ailxdig_at_01d3:
    xor eax, eax
    mov al, bl
    mov dword ptr [edi + ecx*4 + 0x400], eax
ailxdig_at_01de:
    pop edi
    pop esi
    ret
WVL_search_:
    push ecx
    push esi
    mov ecx, edx
    xor edx, edx
    jmp ailxdig_at_01fd
ailxdig_at_01e9:
    mov esi, dword ptr [eax]
    cmp esi, -1
    je ailxdig_at_0205
    cmp ecx, esi
    jne ailxdig_at_01f9
    cmp ebx, dword ptr [eax + 4]
    je ailxdig_at_0207
ailxdig_at_01f9:
    inc edx
    add eax, 0x20
ailxdig_at_01fd:
    {noimm8s} cmp edx, 0x200
    jl ailxdig_at_01e9
ailxdig_at_0205:
    xor eax, eax
ailxdig_at_0207:
    pop esi
    pop ecx
    ret
XDIG_set_volume_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    shl edx, 2
    lea esi, [eax + edx]
    mov edx, dword ptr [esi + 0x4d8]
    shl edx, 2
    lea edi, [eax + edx]
    mov edx, dword ptr [edi + 0x294]
    imul edx, dword ptr [edi + 0x314]
    {noimm8s} mov ebx, 0x7f
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov edx, dword ptr [esi + 0x5d8]
    imul edx, eax
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    push eax
    mov ecx, dword ptr [esi + 0x494]
    push ecx
    call _AIL_set_sample_volume
    add esp, 8
    mov ebp, dword ptr [edi + 0x2d4]
    push ebp
    mov eax, dword ptr [esi + 0x494]
    push eax
    call _AIL_set_sample_pan
    add esp, 8
ailxdig_at_0270:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
XDIG_set_pitch_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    mov esi, eax
    mov edi, edx
    mov eax, edx
    mov edx, dword ptr [esi + eax*4 + 0x4d8]
    mov dword ptr [esp + 0xc], edx
    mov edx, dword ptr [esi + eax*4 + 0x558]
    mov dword ptr [esp], edx
    mov ebx, dword ptr [esi + eax*4 + 0x598]
    mov eax, dword ptr [esi + eax*4 + 0x518]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [esi + eax*4 + 0x94]
    shl edx, 7
    mov eax, dword ptr [esi + eax*4 + 0x54]
    or eax, edx
    {noimm8s} cmp eax, 0x2000
    jle ailxdig_at_02d2
    {noimm8s} mov edx, 1
    {noimm8s} sub eax, 0x1fff
    jmp ailxdig_at_02e8
ailxdig_at_02d2:
    jge ailxdig_at_02e4
    {noimm8s} mov edx, 0x2000
    sub edx, eax
    mov eax, edx
    {noimm8s} mov edx, 0xffffffff
    jmp ailxdig_at_02e8
ailxdig_at_02e4:
    xor eax, eax
    xor edx, edx
ailxdig_at_02e8:
    mov ecx, dword ptr [esp + 0xc]
    imul edx, dword ptr [esi + ecx*4 + 0x414]
    add edx, dword ptr [esp + 8]
    test edx, edx
    jge ailxdig_at_02fe
    xor edx, edx
ailxdig_at_02fe:
    cmp edx, 0x7f
    jle ailxdig_at_0308
    {noimm8s} mov edx, 0x7f
ailxdig_at_0308:
    mov ecx, dword ptr [esp]
    mov ecx, dword ptr [ecx*4 + midi_note_pitch]
    mov dword ptr [esp + 4], ecx
    mov ecx, dword ptr [esp + 8]
    mov ecx, dword ptr [ecx*4 + midi_note_pitch]
    mov edx, dword ptr [edx*4 + midi_note_pitch]
    sub edx, ecx
    imul edx, eax
    mov eax, edx
    sar edx, 0x1f
    shl edx, 0xd
    {load} sbb eax, edx
    sar eax, 0xd
    lea ebp, [ecx + eax]
    cmp dword ptr [esp + 0xc], 9
    je ailxdig_at_0359
    mov edx, ebx
    imul edx, ecx
    mov eax, edx
    sar edx, 0x1f
    idiv dword ptr [esp + 4]
    imul eax, ebp
    mov edx, eax
    jmp ailxdig_at_0360
ailxdig_at_0359:
    mov edx, ebx
    imul edx, ebp
    mov eax, edx
ailxdig_at_0360:
    sar edx, 0x1f
    idiv ecx
    mov ebx, eax
    push ebx
    mov ecx, dword ptr [esi + edi*4 + 0x494]
    push ecx
    call _AIL_set_sample_playback_rate
    add esp, 8
    add esp, 0x10
    {disp32} jmp ailxdig_at_0270
_XDIG_TIMB_trap:
    mov eax, dword ptr [esp + 4]
    mov eax, dword ptr [eax + 0x1b0]
    mov eax, dword ptr [eax + 8]
    mov ebx, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 8]
    call WVL_search_
    test eax, eax
    setne al
    {noimm8s} and eax, 0xff
    ret
_XDIG_MIDI_trap:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov eax, dword ptr [esp + 0x20]
    mov edi, dword ptr [esp + 0x18]
    mov edi, dword ptr [edi + 0x1b0]
    mov esi, eax
    {noimm8s} and esi, 0xf0
    mov edx, eax
    and edx, 0xf
    mov dword ptr [esp + 4], edx
    {noimm8s} cmp esi, 0xb0
    je ailxdig_at_03e2
    {noimm8s} cmp esi, 0xc0
    je ailxdig_at_03e2
    {noimm8s} cmp esi, 0xe0
    jne ailxdig_at_03f9
ailxdig_at_03e2:
    mov edx, dword ptr [esp + 0x28]
    push edx
    mov ebx, dword ptr [esp + 0x28]
    push ebx
    push eax
    lea eax, [edi + 0x14]
    push eax
    call _XMI_write_log
    add esp, 0x10
ailxdig_at_03f9:
    {noimm8s} cmp esi, 0x90
    jne ailxdig_at_040d
    cmp dword ptr [esp + 0x28], 0
    jne ailxdig_at_040d
    {noimm8s} mov esi, 0x80
ailxdig_at_040d:
    mov ebp, dword ptr [esp + 4]
    shl ebp, 2
    add ebp, edi
    {noimm8s} cmp esi, 0xb0
    jb ailxdig_at_0443
    jbe ailxdig_at_0466
    {noimm8s} cmp esi, 0xc0
    {disp32} jb ailxdig_at_0790
    {disp32} jbe ailxdig_at_0563
    {noimm8s} cmp esi, 0xe0
    {disp32} je ailxdig_at_0580
    {disp32} jmp ailxdig_at_0790
ailxdig_at_0443:
    {noimm8s} cmp esi, 0x80
    {disp32} jb ailxdig_at_0790
    {disp32} jbe ailxdig_at_073b
    {noimm8s} cmp esi, 0x90
    {disp32} je ailxdig_at_05c2
    {disp32} jmp ailxdig_at_0790
ailxdig_at_0466:
    mov esi, dword ptr [esp + 0x24]
    cmp esi, 7
    jb ailxdig_at_048d
    jbe ailxdig_at_0497
    cmp esi, 0xa
    {disp32} jb ailxdig_at_0790
    cmp esi, 0xb
    jbe ailxdig_at_0497
    cmp esi, 0x7b
    {disp32} je ailxdig_at_051b
    {disp32} jmp ailxdig_at_0790
ailxdig_at_048d:
    cmp esi, 6
    je ailxdig_at_04d9
    {disp32} jmp ailxdig_at_0790
ailxdig_at_0497:
    xor esi, esi
    jmp ailxdig_at_04cc
ailxdig_at_049b:
    mov eax, esi
    shl eax, 2
    add eax, edi
    mov edx, dword ptr [eax + 0x4d8]
    cmp edx, dword ptr [esp + 4]
    jne ailxdig_at_04cb
    mov ecx, dword ptr [eax + 0x494]
    push ecx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne ailxdig_at_04cb
    mov edx, esi
    mov eax, edi
    call XDIG_set_volume_
ailxdig_at_04cb:
    inc esi
ailxdig_at_04cc:
    cmp esi, dword ptr [edi + 0x4d4]
    jl ailxdig_at_049b
    {disp32} jmp ailxdig_at_0790
ailxdig_at_04d9:
    xor esi, esi
    jmp ailxdig_at_050e
ailxdig_at_04dd:
    mov eax, esi
    shl eax, 2
    add eax, edi
    mov edx, dword ptr [eax + 0x4d8]
    cmp edx, dword ptr [esp + 4]
    jne ailxdig_at_050d
    mov ecx, dword ptr [eax + 0x494]
    push ecx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne ailxdig_at_050d
    mov edx, esi
    mov eax, edi
    call XDIG_set_pitch_
ailxdig_at_050d:
    inc esi
ailxdig_at_050e:
    cmp esi, dword ptr [edi + 0x4d4]
    jl ailxdig_at_04dd
    {disp32} jmp ailxdig_at_0790
ailxdig_at_051b:
    xor esi, esi
    jmp ailxdig_at_0556
ailxdig_at_051f:
    mov ebp, esi
    shl ebp, 2
    add ebp, edi
    mov eax, dword ptr [ebp + 0x4d8]
    cmp eax, dword ptr [esp + 4]
    jne ailxdig_at_0555
    mov ebx, dword ptr [ebp + 0x494]
    push ebx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne ailxdig_at_0555
    mov ecx, dword ptr [ebp + 0x494]
    push ecx
    call _AIL_end_sample
    add esp, 4
ailxdig_at_0555:
    inc esi
ailxdig_at_0556:
    cmp esi, dword ptr [edi + 0x4d4]
    jl ailxdig_at_051f
    {disp32} jmp ailxdig_at_0790
ailxdig_at_0563:
    mov edx, dword ptr [ebp + 0x194]
    mov eax, dword ptr [edi + 8]
    mov ebx, dword ptr [esp + 0x24]
    call WVL_search_
    mov dword ptr [ebp + 0x454], eax
    {disp32} jmp ailxdig_at_0790
ailxdig_at_0580:
    xor esi, esi
    jmp ailxdig_at_05b5
ailxdig_at_0584:
    mov eax, esi
    shl eax, 2
    add eax, edi
    mov edx, dword ptr [eax + 0x4d8]
    cmp edx, dword ptr [esp + 4]
    jne ailxdig_at_05b4
    mov ecx, dword ptr [eax + 0x494]
    push ecx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne ailxdig_at_05b4
    mov edx, esi
    mov eax, edi
    call XDIG_set_pitch_
ailxdig_at_05b4:
    inc esi
ailxdig_at_05b5:
    cmp esi, dword ptr [edi + 0x4d4]
    jl ailxdig_at_0584
    {disp32} jmp ailxdig_at_0790
ailxdig_at_05c2:
    cmp dword ptr [esp + 4], 9
    jne ailxdig_at_05e0
    mov eax, dword ptr [edi + 8]
    mov ebx, dword ptr [esp + 0x24]
    {noimm8s} mov edx, 0x7f
    call WVL_search_
    mov dword ptr [ebp + 0x454], eax
ailxdig_at_05e0:
    mov eax, dword ptr [esp + 4]
    cmp dword ptr [edi + eax*4 + 0x454], 0
    {disp32} je ailxdig_at_0790
    xor esi, esi
    jmp ailxdig_at_060e
ailxdig_at_05f6:
    mov eax, esi
    mov edx, dword ptr [edi + eax*4 + 0x494]
    push edx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 2
    je ailxdig_at_0616
    inc esi
ailxdig_at_060e:
    cmp esi, dword ptr [edi + 0x4d4]
    jl ailxdig_at_05f6
ailxdig_at_0616:
    cmp esi, dword ptr [edi + 0x4d4]
    jne ailxdig_at_0657
    {noimm8s} mov edx, 0xffffffff
    xor eax, eax
    jmp ailxdig_at_063d
ailxdig_at_0627:
    mov ebp, eax
    shl ebp, 2
    add ebp, edi
    mov ebx, dword ptr [ebp + 0x618]
    cmp edx, ebx
    jb ailxdig_at_063c
    mov edx, ebx
    mov esi, eax
ailxdig_at_063c:
    inc eax
ailxdig_at_063d:
    cmp eax, dword ptr [edi + 0x4d4]
    jl ailxdig_at_0627
    mov eax, esi
    mov ebp, dword ptr [edi + eax*4 + 0x494]
    push ebp
    call _AIL_end_sample
    add esp, 4
ailxdig_at_0657:
    mov ebp, esi
    mov eax, dword ptr [esp + 4]
    mov dword ptr [edi + ebp*4 + 0x4d8], eax
    mov eax, dword ptr [esp + 0x24]
    mov dword ptr [edi + ebp*4 + 0x518], eax
    mov eax, dword ptr [esp + 4]
    shl eax, 2
    lea edx, [edi + eax]
    mov dword ptr [esp], edx
    mov eax, dword ptr [edx + 0x454]
    mov eax, dword ptr [eax + 8]
    mov dword ptr [edi + ebp*4 + 0x558], eax
    mov eax, dword ptr [edx + 0x454]
    mov eax, dword ptr [eax + 0x1c]
    mov dword ptr [edi + ebp*4 + 0x598], eax
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [edi + ebp*4 + 0x5d8], eax
    mov eax, dword ptr [edi + 0x658]
    lea edx, [eax + 1]
    mov dword ptr [edi + 0x658], edx
    mov dword ptr [edi + ebp*4 + 0x618], eax
    mov ecx, dword ptr [edi + ebp*4 + 0x494]
    push ecx
    call _AIL_init_sample
    add esp, 4
    mov eax, dword ptr [esp]
    mov eax, dword ptr [eax + 0x454]
    mov edx, dword ptr [eax + 0x18]
    push edx
    mov ebx, dword ptr [eax + 0x14]
    push ebx
    mov ecx, dword ptr [edi + ebp*4 + 0x494]
    push ecx
    call _AIL_set_sample_type
    add esp, 0xc
    mov eax, dword ptr [esp]
    mov eax, dword ptr [eax + 0x454]
    mov edx, dword ptr [eax + 0x10]
    push edx
    mov edx, dword ptr [edi + 8]
    add edx, dword ptr [eax + 0xc]
    push edx
    mov ecx, dword ptr [edi + ebp*4 + 0x494]
    push ecx
    call _AIL_set_sample_address
    add esp, 0xc
    mov edx, esi
    mov eax, edi
    call XDIG_set_pitch_
    mov edx, esi
    mov eax, edi
    call XDIG_set_volume_
    mov esi, dword ptr [edi + ebp*4 + 0x494]
    push esi
    call _AIL_start_sample
ailxdig_at_0731:
    add esp, 4
    {noimm8s} mov eax, 1
    jmp ailxdig_at_0792
ailxdig_at_073b:
    cmp dword ptr [esp + 4], 9
    je ailxdig_at_0790
    xor esi, esi
    jmp ailxdig_at_0788
ailxdig_at_0746:
    mov ebp, esi
    shl ebp, 2
    add ebp, edi
    mov eax, dword ptr [ebp + 0x4d8]
    cmp eax, dword ptr [esp + 4]
    jne ailxdig_at_0787
    mov eax, dword ptr [ebp + 0x518]
    cmp eax, dword ptr [esp + 0x24]
    jne ailxdig_at_0787
    mov ecx, dword ptr [ebp + 0x494]
    push ecx
    call _AIL_sample_status
    add esp, 4
    cmp eax, 4
    jne ailxdig_at_0787
    mov esi, dword ptr [ebp + 0x494]
    push esi
    call _AIL_end_sample
    jmp ailxdig_at_0731
ailxdig_at_0787:
    inc esi
ailxdig_at_0788:
    cmp esi, dword ptr [edi + 0x4d4]
    jl ailxdig_at_0746
ailxdig_at_0790:
    xor eax, eax
ailxdig_at_0792:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    ret
_AIL_API_create_wave_synthesizer:
    push esi
    push edi
    push ebp
    mov edi, dword ptr [esp + 0x1c]
    call AILXDIG_start_
    {noimm8s} push 0x65c
    call _MEM_alloc_lock
    mov ebp, eax
    add esp, 4
    mov esi, eax
    test eax, eax
    jne ailxdig_at_07d1
    {noimm8s} mov ecx, 0xa
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23288
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    pop ebp
    pop edi
    pop esi
    ret
ailxdig_at_07d1:
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [ebp + 4], eax
    mov eax, dword ptr [esp + 0x14]
    {disp8} mov dword ptr [ebp], eax
    mov eax, dword ptr [esp + 0x18]
    mov dword ptr [ebp + 8], eax
    {noimm8s} push OFFSET FLAT:_XDIG_MIDI_trap
    mov edx, dword ptr [esp + 0x18]
    push edx
    call _AIL_register_event_callback
    add esp, 8
    mov dword ptr [ebp + 0xc], eax
    {noimm8s} push OFFSET FLAT:_XDIG_TIMB_trap
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    call _AIL_register_timbre_callback
    add esp, 8
    mov dword ptr [ebp + 0x10], eax
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [eax + 0x1b0], ebp
    xor ecx, ecx
    jmp ailxdig_at_0875
ailxdig_at_081e:
    mov eax, ecx
    {noimm8s} mov dword ptr [esi + eax*4 + 0x14], 0
    {noimm8s} mov dword ptr [esi + eax*4 + 0x54], 0
    {noimm8s} mov dword ptr [esi + eax*4 + 0x94], 0x40
    {noimm8s} mov dword ptr [esi + eax*4 + 0x194], 0
    {noimm8s} mov dword ptr [esi + eax*4 + 0x294], 0x7f
    {noimm8s} mov dword ptr [esi + eax*4 + 0x2d4], 0x40
    {noimm8s} mov dword ptr [esi + eax*4 + 0x314], 0x7f
    mov edx, dword ptr [_AIL_preference + 60]
    mov dword ptr [esi + eax*4 + 0x414], edx
    inc ecx
ailxdig_at_0875:
    cmp ecx, 0x10
    jl ailxdig_at_081e
    {noimm8s} mov dword ptr [esi + 0x4d4], 0
    jmp ailxdig_at_08ba
ailxdig_at_0886:
    mov ebp, dword ptr [esi + 4]
    push ebp
    call _AIL_allocate_sample_handle
    mov ecx, eax
    add esp, 4
    mov eax, dword ptr [esi + 0x4d4]
    mov dword ptr [esi + eax*4 + 0x494], ecx
    mov eax, dword ptr [esi + 0x4d4]
    cmp dword ptr [esi + eax*4 + 0x494], 0
    je ailxdig_at_08d0
    lea ebx, [eax + 1]
    mov dword ptr [esi + 0x4d4], ebx
ailxdig_at_08ba:
    cmp edi, 0x10
    jle ailxdig_at_08c6
    {noimm8s} mov eax, 0x10
    jmp ailxdig_at_08c8
ailxdig_at_08c6:
    mov eax, edi
ailxdig_at_08c8:
    cmp eax, dword ptr [esi + 0x4d4]
    jg ailxdig_at_0886
ailxdig_at_08d0:
    xor ecx, ecx
    jmp ailxdig_at_08e2
ailxdig_at_08d4:
    mov eax, ecx
    {noimm8s} mov dword ptr [esi + eax*4 + 0x454], 0
    inc ecx
ailxdig_at_08e2:
    cmp ecx, 0x10
    jl ailxdig_at_08d4
    xor ecx, ecx
    jmp ailxdig_at_08f9
ailxdig_at_08eb:
    mov eax, ecx
    {noimm8s} mov dword ptr [esi + eax*4 + 0x4d8], 0xffffffff
    inc ecx
ailxdig_at_08f9:
    cmp ecx, dword ptr [esi + 0x4d4]
    jl ailxdig_at_08eb
    {noimm8s} mov dword ptr [esi + 0x658], 0
    mov eax, esi
    pop ebp
    pop edi
    pop esi
    ret
_AIL_API_destroy_wave_synthesizer:
    push esi
    push edi
    push ebp
    mov edi, dword ptr [esp + 0x10]
    xor esi, esi
    jmp ailxdig_at_092f
ailxdig_at_091c:
    mov eax, esi
    mov ebx, dword ptr [edi + eax*4 + 0x494]
    push ebx
    call _AIL_release_sample_handle
    add esp, 4
    inc esi
ailxdig_at_092f:
    cmp esi, dword ptr [edi + 0x4d4]
    jl ailxdig_at_091c
    mov ecx, dword ptr [edi + 0xc]
    push ecx
    mov esi, dword ptr [edi]
    push esi
    call _AIL_register_event_callback
    add esp, 8
    mov ebp, dword ptr [edi + 0x10]
    push ebp
    mov eax, dword ptr [edi]
    push eax
    call _AIL_register_timbre_callback
    add esp, 8
    {noimm8s} push 0x65c
    push edi
    call _MEM_free_lock
    {disp32} jmp ailxdig_at_0792
AILXDIG_end_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    je ailxdig_at_098b
    {noimm8s} push OFFSET FLAT:AILXDIG_end_
    {noimm8s} push OFFSET FLAT:AILXDIG_start_
    call _VMM_unlock_range
    add esp, 8
    xor ebx, ebx
    mov dword ptr [_locked], ebx
ailxdig_at_098b:
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
