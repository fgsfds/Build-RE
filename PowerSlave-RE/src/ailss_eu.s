# Reconstructed ailss.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.allow_index_reg
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
AILSS_start_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    {disp32} jne ailss_at_00bb
    {noimm8s} push OFFSET FLAT:AILSS_end_
    {noimm8s} push OFFSET FLAT:AILSS_start_
    call _VMM_lock_range
    add esp, 8
    {noimm8s} push 0x80
    {noimm8s} push OFFSET FLAT:_pan_graph
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_entry
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_dig
    call _VMM_lock
    add esp, 8
    push 0xc
    {noimm8s} push OFFSET FLAT:_VDI
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_flags
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_cnt
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_n
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_current
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_S
    call _VMM_lock
    add esp, 8
    call _AILSSA_VMM_lock
    {noimm8s} mov dword ptr [_locked], 1
ailss_at_00bb:
    pop edx
    pop ecx
    pop ebx
    ret
    nop
_SS_start_DIG_driver_playback:
    push esi
    sub esp, 0xc
    mov esi, dword ptr [esp + 0x14]
    mov edx, dword ptr [esi + 0x54]
    test edx, edx
    jne ailss_at_00fe
    mov ax, word ptr [esi + 0x18]
    mov word ptr [esp + 6], ax
    mov ax, word ptr [esi + 0x14]
    push edx
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    {noimm8s} push 0x401
    mov ebx, dword ptr [esi]
    push ebx
    call _AIL_call_driver
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x54], 1
ailss_at_00fe:
    add esp, 0xc
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    nop
_SS_stop_DIG_driver_playback:
    push esi
    mov esi, dword ptr [esp + 8]
    cmp dword ptr [esi + 0x54], 0
    je ailss_at_0136
    push 0
    push 0
    {noimm8s} push 0x402
    mov ebx, dword ptr [esi]
    push ebx
    call _AIL_call_driver
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x54], 0
ailss_at_0136:
    pop esi
    ret
    {disp32} lea eax, [eax]
    {load} mov edx, edx
_SS_build_amplitude_tables:
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    mov ebx, dword ptr [esp + 0x2c]
    mov edx, dword ptr [ebx + 0x40]
    cmp edx, 0x7f
    jle ailss_at_015b
    {noimm8s} mov dword ptr [ebx + 0x40], 0x7f
    jmp ailss_at_0166
ailss_at_015b:
    test edx, edx
    jge ailss_at_0166
    {noimm8s} mov dword ptr [ebx + 0x40], 0
ailss_at_0166:
    mov esi, dword ptr [ebx + 0x44]
    cmp esi, 0x7f
    jle ailss_at_0177
    {noimm8s} mov dword ptr [ebx + 0x44], 0x7f
    jmp ailss_at_0182
ailss_at_0177:
    test esi, esi
    jge ailss_at_0182
    {noimm8s} mov dword ptr [ebx + 0x44], 0
ailss_at_0182:
    mov eax, dword ptr [ebx + 0x40]
    mov ecx, dword ptr [ebx + 0x44]
    mov dword ptr [esp + 0xc], eax
    test eax, eax
    je ailss_at_0195
    inc eax
    mov dword ptr [esp + 0xc], eax
ailss_at_0195:
    mov eax, dword ptr [ebx]
    mov edx, dword ptr [eax + 0x18]
    cmp edx, 2
    je ailss_at_01a8
    cmp edx, 3
    {disp32} jne ailss_at_02fc
ailss_at_01a8:
    {noimm8s} mov esi, 0x7f
    lea eax, [ebx + 0x48]
    sub esi, ecx
    lea edx, [ebx + 0x448]
    movzx esi, byte ptr [esi + _pan_graph]
    mov cl, byte ptr [ecx + _pan_graph]
    mov edi, dword ptr [esp + 0xc]
    shl edi, 8
    {noimm8s} and ecx, 0xff
    mov dword ptr [esp + 8], edi
    test byte ptr [ebx + 0x38], 1
    {disp32} je ailss_at_0298
    mov ebx, dword ptr [esp + 8]
    mov ebp, dword ptr [esp + 0xc]
    xor edi, edi
    mov dword ptr [esp + 0x18], ebx
    imul ebx, ebp, 0
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    {disp8} lea eax, [eax]
ailss_at_0200:
    mov ebp, ebx
    sar ebp, 7
    mov dword ptr [esp], ebp
    imul ebp, esi
    sar ebp, 7
    mov dword ptr [eax], ebp
    mov ebp, dword ptr [esp]
    imul ebp, ecx
    add edx, 4
    sar ebp, 7
    add eax, 4
    mov dword ptr [edx - 4], ebp
    mov ebp, dword ptr [esp + 0x18]
    {noimm8s} add edi, 0x100
    add ebx, ebp
    {noimm8s} cmp edi, 0x8000
    jl ailss_at_0200
    mov ebx, dword ptr [esp + 0xc]
    shl ebx, 8
    mov dword ptr [esp + 0x14], ebx
    mov ebx, dword ptr [esp + 0xc]
    mov dword ptr [esp + 4], ebx
    mov ebp, dword ptr [esp + 4]
    shl ebx, 0x11
    sub ebx, ebp
    {noimm8s} mov edi, 0xffff8000
    shl ebx, 0xf
    {disp32} lea eax, [eax]
ailss_at_0260:
    mov ebp, ebx
    sar ebp, 7
    mov dword ptr [esp], ebp
    imul ebp, esi
    sar ebp, 7
    mov dword ptr [eax], ebp
    mov ebp, dword ptr [esp]
    imul ebp, ecx
    add edx, 4
    sar ebp, 7
    add eax, 4
    mov dword ptr [edx - 4], ebp
    mov ebp, dword ptr [esp + 0x14]
    {noimm8s} add edi, 0x100
    add ebx, ebp
    test edi, edi
    {disp32} jge ailss_at_03ab
    jmp ailss_at_0260
ailss_at_0298:
    mov ebx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x10], ebx
    mov ebx, dword ptr [esp + 0xc]
    mov dword ptr [esp + 4], ebx
    mov ebp, dword ptr [esp + 4]
    shl ebx, 0x11
    sub ebx, ebp
    {noimm8s} mov edi, 0xffff8000
    shl ebx, 0xf
    {disp32} lea eax, [eax]
    nop
ailss_at_02c0:
    mov ebp, ebx
    sar ebp, 7
    mov dword ptr [esp], ebp
    imul ebp, esi
    sar ebp, 7
    mov dword ptr [eax], ebp
    mov ebp, dword ptr [esp]
    imul ebp, ecx
    add edx, 4
    sar ebp, 7
    add eax, 4
    mov dword ptr [edx - 4], ebp
    mov ebp, dword ptr [esp + 0x10]
    {noimm8s} add edi, 0x100
    add ebx, ebp
    {noimm8s} cmp edi, 0x8000
    {disp32} jge ailss_at_03ab
    jmp ailss_at_02c0
ailss_at_02fc:
    mov edx, dword ptr [esp + 0xc]
    lea eax, [ebx + 0x48]
    mov cl, byte ptr [ebx + 0x38]
    shl edx, 8
    test cl, 1
    {disp32} je ailss_at_0379
    mov ebp, dword ptr [esp + 0xc]
    mov ecx, edx
    xor edi, edi
    imul ebx, ebp, 0
    {disp8} lea eax, [eax]
ailss_at_0320:
    mov edx, ebx
    add eax, 4
    {noimm8s} add edi, 0x100
    sar edx, 7
    add ebx, ecx
    mov dword ptr [eax - 4], edx
    {noimm8s} cmp edi, 0x8000
    jl ailss_at_0320
    mov ecx, dword ptr [esp + 0xc]
    mov edx, ecx
    {noimm8s} mov ebx, 0xffff8000
    shl edx, 0x11
    mov esi, dword ptr [esp + 0xc]
    sub edx, ecx
    shl esi, 8
    shl edx, 0xf
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx]
    {load} mov ebx, ebx
ailss_at_0360:
    mov ecx, edx
    add eax, 4
    {noimm8s} add ebx, 0x100
    sar ecx, 7
    add edx, esi
    mov dword ptr [eax - 4], ecx
    test ebx, ebx
    jge ailss_at_03ab
    jmp ailss_at_0360
ailss_at_0379:
    mov ebx, dword ptr [esp + 0xc]
    mov ecx, edx
    mov edx, ebx
    shl edx, 0x11
    sub edx, ebx
    mov ebx, edx
    {noimm8s} mov edi, 0xffff8000
    shl ebx, 0xf
ailss_at_0390:
    mov edx, ebx
    add eax, 4
    {noimm8s} add edi, 0x100
    sar edx, 7
    add ebx, ecx
    mov dword ptr [eax - 4], edx
    {noimm8s} cmp edi, 0x8000
    jl ailss_at_0390
ailss_at_03ab:
    add esp, 0x1c
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    {load} mov eax, eax
_SS_serve:
    push esi
    push edi
    push ebp
    mov esi, dword ptr [_n]
    cmp dword ptr [_entry], 0
    {disp32} jne ailss_at_057a
    {noimm8s} mov ebx, 1
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [_entry], ebx
    mov dword ptr [_dig], eax
    call _AIL_disable_interrupts
    mov edi, eax
    mov dword ptr [_flags], eax
    mov eax, dword ptr [_dig]
    cmp dword ptr [eax + 0x54], 0
    jne ailss_at_0417
    push edi
    call _AIL_restore_interrupts
    xor ecx, ecx
    add esp, 4
    mov dword ptr [_entry], ecx
    {disp32} jmp ailss_at_057a
ailss_at_0417:
    mov edi, dword ptr [eax + 0x34]
    movsx edi, word ptr [edi]
    mov dword ptr [_current], edi
    cmp edi, -1
    je ailss_at_042d
    cmp edi, dword ptr [eax + 0x38]
    jne ailss_at_044e
ailss_at_042d:
    mov edx, dword ptr [_flags]
    push edx
    call _AIL_restore_interrupts
    xor ebx, ebx
    add esp, 4
    mov dword ptr [_entry], ebx
    mov esi, dword ptr [_n]
    pop ebp
    pop edi
    pop esi
    ret
ailss_at_044e:
    push eax
    mov dword ptr [eax + 0x38], edi
    call _AILSSA_flush_buffer
    xor eax, eax
    mov dword ptr [_cnt], eax
    mov eax, dword ptr [_dig]
    add esp, 4
    mov esi, dword ptr [eax + 0x60]
    mov eax, dword ptr [eax + 0x5c]
    mov dword ptr [_n], esi
    mov dword ptr [_S], eax
    test esi, esi
    je ailss_at_04b8
ailss_at_047b:
    mov eax, dword ptr [_S]
    cmp dword ptr [eax + 4], 4
    jne ailss_at_0495
    push eax
    inc dword ptr [_cnt]
    call _AILSSA_merge
    add esp, 4
ailss_at_0495:
    mov esi, dword ptr [_n]
    mov edi, dword ptr [_S]
    dec esi
    {noimm8s} add edi, 0x894
    mov dword ptr [_n], esi
    mov dword ptr [_S], edi
    test esi, esi
    jne ailss_at_047b
ailss_at_04b8:
    mov eax, dword ptr [_dig]
    mov edi, dword ptr [_cnt]
    mov dword ptr [eax + 0x64], edi
    mov edi, dword ptr [_current]
    xor di, 1
    push edi
    push eax
    call _AILSSA_DMA_copy
    mov eax, dword ptr [_dig]
    mov dl, byte ptr [eax + 0x1c]
    add esp, 8
    test dl, 0x10
    je ailss_at_0518
    push 0
    {noimm8s} push OFFSET FLAT:_VDI
    mov di, word ptr [_current]
    mov ebp, dword ptr [eax]
    {noimm8s} push 0x405
    xor edx, edx
    xor edi, 1
    push ebp
    mov word ptr [_VDI + 4], dx
    mov word ptr [_VDI + 6], di
    call _AIL_call_driver
    add esp, 0x10
ailss_at_0518:
    mov edi, dword ptr [_dig]
    mov eax, dword ptr [edi + 0x64]
    mov esi, dword ptr [_n]
    test eax, eax
    je ailss_at_0534
    {noimm8s} mov dword ptr [edi + 0x58], 0
    jmp ailss_at_0563
ailss_at_0534:
    mov eax, dword ptr [edi + 0x58]
    lea edx, [eax + 1]
    mov dword ptr [edi + 0x58], edx
    cmp eax, 2
    jne ailss_at_0563
    cmp dword ptr [edi + 0x54], 0
    je ailss_at_0563
    push 0
    push 0
    {noimm8s} push 0x402
    mov ebx, dword ptr [edi]
    push ebx
    call _AIL_call_driver
    add esp, 0x10
    {noimm8s} mov dword ptr [edi + 0x54], 0
ailss_at_0563:
    mov ecx, dword ptr [_flags]
    push ecx
    xor edi, edi
    call _AIL_restore_interrupts
    add esp, 4
    mov dword ptr [_entry], edi
ailss_at_057a:
    mov esi, dword ptr [_n]
    pop ebp
    pop edi
    pop esi
    ret
ailss_dispatch_0584:
    .long ailss_at_0661
ailss_dispatch_0588:
    .long ailss_at_0683
ailss_dispatch_058c:
    .long ailss_at_06a5
ailss_dispatch_0590:
    .long ailss_at_06c7
ailss_dispatch_0594:
    .long ailss_at_0831
ailss_dispatch_0598:
    .long ailss_at_0851
ailss_dispatch_059c:
    .long ailss_at_0841
ailss_dispatch_05a0:
    .long ailss_at_085a
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
_SS_configure_buffers:
    push esi
    push edi
    push ebp
    sub esp, 0x28
    mov esi, dword ptr [esp + 0x38]
    mov eax, dword ptr [esi + 0x54]
    mov dword ptr [esp + 0x1c], eax
    test eax, eax
    {disp32} je ailss_at_0641
    mov ecx, dword ptr [esi + 0x60]
    xor ebx, ebx
    test ecx, ecx
    jle ailss_at_0601
    xor eax, eax
ailss_at_05d4:
    mov ecx, dword ptr [esi + 0x5c]
    mov ebp, dword ptr [ecx + eax + 4]
    mov dword ptr [ecx + eax + 0x890], ebp
    mov ecx, dword ptr [esi + 0x5c]
    add ecx, eax
    cmp dword ptr [ecx + 4], 4
    jne ailss_at_05f4
    {noimm8s} mov dword ptr [ecx + 4], 8
ailss_at_05f4:
    inc ebx
    mov edx, dword ptr [esi + 0x60]
    {noimm8s} add eax, 0x894
    cmp ebx, edx
    jl ailss_at_05d4
ailss_at_0601:
    cmp dword ptr [esi + 0x54], 0
    je ailss_at_0622
    push 0
    push 0
    {noimm8s} push 0x402
    mov ecx, dword ptr [esi]
    push ecx
    call _AIL_call_driver
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x54], 0
ailss_at_0622:
    push esi
    call _AILSSA_flush_buffer
    add esp, 4
    push 0
    push esi
    call _AILSSA_DMA_copy
    add esp, 8
    push 1
    push esi
    call _AILSSA_DMA_copy
    add esp, 8
ailss_at_0641:
    mov eax, dword ptr [_AIL_preference + 28]
    mov ebp, dword ptr [_AIL_preference + 32]
    add eax, eax
    or eax, ebp
    cmp eax, 3
    {disp32} ja ailss_at_06e7
    jmp dword ptr cs:[eax*4 + ailss_dispatch_0584]
ailss_at_0661:
    {noimm8s} mov ecx, 1
    {noimm8s} mov ebp, 2
    xor ebx, ebx
    {noimm8s} mov eax, 3
    mov dword ptr [esp], ebx
    mov dword ptr [esp + 4], ecx
    mov dword ptr [esp + 8], ebp
    mov dword ptr [esp + 0xc], eax
    jmp ailss_at_06e7
ailss_at_0683:
    {noimm8s} mov ecx, 1
    {noimm8s} mov eax, 3
    {noimm8s} mov edx, 2
    xor ebp, ebp
    mov dword ptr [esp], ecx
    mov dword ptr [esp + 4], ebp
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp + 0xc], edx
    jmp ailss_at_06e7
ailss_at_06a5:
    {noimm8s} mov ebp, 2
    {noimm8s} mov eax, 3
    {noimm8s} mov ebx, 1
    xor edx, edx
    mov dword ptr [esp], ebp
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp + 0xc], ebx
    jmp ailss_at_06e7
ailss_at_06c7:
    {noimm8s} mov eax, 3
    {noimm8s} mov edx, 2
    {noimm8s} mov ebx, 1
    xor ecx, ecx
    mov dword ptr [esp], eax
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 8], ebx
    mov dword ptr [esp + 0xc], ecx
ailss_at_06e7:
    mov ecx, dword ptr [esi + 4]
    xor eax, eax
ailss_at_06ec:
    mov ebx, dword ptr [esp + eax]
    cmp byte ptr [ecx + ebx], 0
    je ailss_at_06fa
    mov dword ptr [esi + 0x18], ebx
    jmp ailss_at_0702
ailss_at_06fa:
    add eax, 4
    cmp eax, 0x10
    jl ailss_at_06ec
ailss_at_0702:
    mov edx, dword ptr [esi + 0x18]
    lea eax, [edx*8]
    mov ebx, dword ptr [esi + 4]
    sub eax, edx
    mov eax, dword ptr [ebx + eax*2 + 0x1a]
    mov dword ptr [esi + 0x1c], eax
    mov eax, dword ptr [_AIL_preference + 4]
    cmp eax, 1
    jb ailss_at_072b
    jbe ailss_at_074d
    cmp eax, 2
    je ailss_at_076b
    jmp ailss_at_0789
ailss_at_072b:
    test eax, eax
    jne ailss_at_0789
    mov edx, dword ptr [esi + 0x18]
    lea eax, [edx*8]
    mov ebx, dword ptr [esi + 4]
    sub eax, edx
    mov ax, word ptr [ebx + eax*2 + 0x10]
    {noimm8s} and eax, 0xffff
    {disp32} jmp ailss_at_081e
ailss_at_074d:
    mov edx, dword ptr [esi + 0x18]
    lea eax, [edx*8]
    mov ebx, dword ptr [esi + 4]
    sub eax, edx
    mov ax, word ptr [ebx + eax*2 + 0x12]
    {noimm8s} and eax, 0xffff
    {disp32} jmp ailss_at_081e
ailss_at_076b:
    mov edx, dword ptr [esi + 0x18]
    lea eax, [edx*8]
    mov ebx, dword ptr [esi + 4]
    sub eax, edx
    mov ax, word ptr [ebx + eax*2 + 0x14]
    {noimm8s} and eax, 0xffff
    {disp32} jmp ailss_at_081e
ailss_at_0789:
    mov edx, dword ptr [esi + 0x18]
    lea eax, [edx*8]
    sub eax, edx
    mov ebx, dword ptr [esi + 4]
    add eax, eax
    add ebx, eax
    xor eax, eax
    mov ax, word ptr [ebx + 0x10]
    mov dword ptr [esp], eax
    mov edx, dword ptr [esi + 0x18]
    lea eax, [edx*8]
    sub eax, edx
    mov ebx, dword ptr [esi + 4]
    add eax, eax
    add ebx, eax
    xor eax, eax
    mov ax, word ptr [ebx + 0x12]
    mov dword ptr [esp + 4], eax
    mov edx, dword ptr [esi + 0x18]
    lea eax, [edx*8]
    mov ebp, dword ptr [_AIL_preference + 4]
    sub eax, edx
    mov ebx, dword ptr [esi + 4]
    add eax, eax
    xor ecx, ecx
    add ebx, eax
    xor eax, eax
    {noimm8s} mov edx, 0x7fffffff
    mov ax, word ptr [ebx + 0x14]
    mov dword ptr [esp + 0x24], edx
    mov dword ptr [esp + 8], eax
    xor ebx, ebx
ailss_at_07f2:
    mov eax, ebp
    sub eax, dword ptr [esp + ebx]
    cdq
    xor eax, edx
    sub eax, edx
    cmp eax, dword ptr [esp + 0x24]
    jg ailss_at_0812
    mov eax, ebp
    sub eax, dword ptr [esp + ebx]
    cdq
    xor eax, edx
    sub eax, edx
    mov dword ptr [esp + 0x24], eax
    mov edi, ecx
ailss_at_0812:
    inc ecx
    add ebx, 4
    cmp ecx, 3
    jl ailss_at_07f2
    mov eax, dword ptr [esp + edi*4]
ailss_at_081e:
    mov dword ptr [esi + 0x14], eax
    mov eax, dword ptr [esi + 0x18]
    cmp eax, 3
    ja ailss_at_0868
    jmp dword ptr cs:[eax*4 + ailss_dispatch_0594]
ailss_at_0831:
    {noimm8s} mov dword ptr [esi + 0x3c], 1
    {noimm8s} mov dword ptr [esi + 0x40], 1
    jmp ailss_at_0868
ailss_at_0841:
    {noimm8s} mov dword ptr [esi + 0x3c], 2
    {noimm8s} mov dword ptr [esi + 0x40], 1
    jmp ailss_at_0868
ailss_at_0851:
    {noimm8s} mov dword ptr [esi + 0x3c], 1
    jmp ailss_at_0861
ailss_at_085a:
    {noimm8s} mov dword ptr [esi + 0x3c], 2
ailss_at_0861:
    {noimm8s} mov dword ptr [esi + 0x40], 2
ailss_at_0868:
    mov ebp, dword ptr [_AIL_preference + 12]
    mov edx, dword ptr [esi + 0x14]
    imul edx, ebp
    {noimm8s} mov ebx, 0x3e8
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov edx, dword ptr [esi + 0x40]
    imul edx, eax
    mov eax, dword ptr [esi + 0x3c]
    imul edx, eax
    mov dword ptr [esi + 0x10], edx
    mov edx, dword ptr [esi + 0x18]
    lea eax, [edx*8]
    sub eax, edx
    mov ebp, dword ptr [esi + 4]
    add eax, eax
    add ebp, eax
    xor eax, eax
    mov ax, word ptr [ebp + 0x16]
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [_AIL_preference + 68]
    movzx ebp, word ptr [ebp + 0x18]
    test eax, eax
    je ailss_at_08eb
    {noimm8s} cmp ebp, 0x800
    jle ailss_at_08c6
    {noimm8s} mov ebp, 0x800
ailss_at_08c6:
    {noimm8s} cmp dword ptr [esp + 0x20], 0x800
    jle ailss_at_08eb
    {noimm8s} mov ecx, 0xa
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23004
    xor eax, eax
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    {disp32} jmp ailss_at_0a26
ailss_at_08eb:
    {noimm8s} mov ebx, 0x7fffffff
    {noimm8s} mov ecx, 8
    jmp ailss_at_0915
ailss_at_08f7:
    mov eax, ecx
    sub eax, dword ptr [esi + 0x10]
    cdq
    xor eax, edx
    sub eax, edx
    cmp eax, ebx
    jg ailss_at_0913
    mov eax, ecx
    sub eax, dword ptr [esi + 0x10]
    mov edi, ecx
    cdq
    xor eax, edx
    sub eax, edx
    mov ebx, eax
ailss_at_0913:
    add ecx, ecx
ailss_at_0915:
    mov eax, dword ptr [_AIL_preference + 8]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    cmp ecx, eax
    jle ailss_at_08f7
    mov ebx, dword ptr [esp + 0x20]
    mov dword ptr [esi + 0x10], edi
    cmp edi, ebx
    jge ailss_at_0935
    mov dword ptr [esi + 0x10], ebx
ailss_at_0935:
    cmp ebp, dword ptr [esi + 0x10]
    jge ailss_at_093d
    mov dword ptr [esi + 0x10], ebp
ailss_at_093d:
    mov edi, dword ptr [_AIL_preference + 68]
    mov eax, dword ptr [esi + 0x20]
    test edi, edi
    je ailss_at_095a
    shr eax, 0xc
    {noimm8s} add eax, 0xfff
    {noimm8s} and eax, 0xff000
    shl eax, 0xc
ailss_at_095a:
    mov edx, dword ptr [esi + 8]
    mov dword ptr [edx], eax
    mov ebp, dword ptr [esi + 0x10]
    mov edx, dword ptr [esi + 8]
    add eax, ebp
    mov dword ptr [edx + 4], eax
    mov eax, dword ptr [esi + 8]
    mov edx, dword ptr [eax]
    shr edx, 0x10
    mov eax, dword ptr [eax]
    shl edx, 4
    {noimm8s} and eax, 0xffff
    add edx, eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [esi + 0x2c], edx
    mov edx, dword ptr [eax + 4]
    shr edx, 0x10
    mov eax, dword ptr [eax + 4]
    shl edx, 4
    {noimm8s} and eax, 0xffff
    add edx, eax
    mov eax, dword ptr [esp + 0x1c]
    mov dword ptr [esi + 0x30], edx
    test eax, eax
    {disp32} je ailss_at_0a21
    mov edx, dword ptr [esi + 0x60]
    xor ecx, ecx
    test edx, edx
    jle ailss_at_09cc
    xor eax, eax
ailss_at_09b1:
    mov ebx, dword ptr [esi + 0x5c]
    mov edi, dword ptr [ebx + eax + 0x890]
    mov dword ptr [ebx + eax + 4], edi
    inc ecx
    mov edi, dword ptr [esi + 0x60]
    {noimm8s} add eax, 0x894
    cmp ecx, edi
    jl ailss_at_09b1
ailss_at_09cc:
    push esi
    call _AILSSA_flush_buffer
    add esp, 4
    push 0
    push esi
    call _AILSSA_DMA_copy
    add esp, 8
    push 1
    push esi
    call _AILSSA_DMA_copy
    mov ebp, dword ptr [esi + 0x54]
    add esp, 8
    test ebp, ebp
    jne ailss_at_0a21
    mov ax, word ptr [esi + 0x18]
    mov word ptr [esp + 0x16], ax
    mov ax, word ptr [esi + 0x14]
    push ebp
    mov word ptr [esp + 0x18], ax
    lea eax, [esp + 0x14]
    push eax
    {noimm8s} push 0x401
    mov eax, dword ptr [esi]
    push eax
    call _AIL_call_driver
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x54], 1
ailss_at_0a21:
    {noimm8s} mov eax, 1
ailss_at_0a26:
    add esp, 0x28
    pop ebp
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax]
_SS_attempt_DIG_detection:
    push esi
    push edi
    push ebp
    sub esp, 0x24
    mov ebp, dword ptr [esp + 0x34]
    mov esi, dword ptr [esp + 0x38]
    {noimm8s} mov ecx, 6
    mov edi, esp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {disp8} mov eax, dword ptr [ebp]
    mov eax, dword ptr [eax + 0xc]
    cmp word ptr [eax + 0x10], 0
    {disp32} jbe ailss_at_0ac9
    mov ebx, dword ptr [eax + 0xc]
    shr ebx, 0x10
    mov eax, dword ptr [eax + 0xc]
    shl ebx, 4
    {noimm8s} and eax, 0xffff
    add ebx, eax
    movsx eax, word ptr [esp]
    test eax, eax
    jge ailss_at_0a7a
    mov ax, word ptr [ebx]
    mov word ptr [esp], ax
ailss_at_0a7a:
    movsx eax, word ptr [esp + 2]
    test eax, eax
    jge ailss_at_0a8c
    mov ax, word ptr [ebx + 2]
    mov word ptr [esp + 2], ax
ailss_at_0a8c:
    movsx eax, word ptr [esp + 4]
    test eax, eax
    jge ailss_at_0a9e
    mov ax, word ptr [ebx + 4]
    mov word ptr [esp + 4], ax
ailss_at_0a9e:
    movsx eax, word ptr [esp + 6]
    test eax, eax
    jge ailss_at_0ab0
    mov ax, word ptr [ebx + 6]
    mov word ptr [esp + 6], ax
ailss_at_0ab0:
    xor eax, eax
ailss_at_0ab2:
    cmp dword ptr [esp + eax + 8], 0
    jge ailss_at_0ac1
    mov edx, dword ptr [ebx + eax + 8]
    mov dword ptr [esp + eax + 8], edx
ailss_at_0ac1:
    add eax, 4
    cmp eax, 0x10
    jne ailss_at_0ab2
ailss_at_0ac9:
    {disp8} mov esi, dword ptr [ebp]
    mov esi, dword ptr [esi + 0xc]
    {noimm8s} mov ecx, 6
    lea edi, [esi + 0x16]
    mov esi, esp
    mov ebx, dword ptr [_AIL_preference + 36]
    rep movsd dword ptr es:[edi], dword ptr [esi]
    test ebx, ebx
    jne ailss_at_0b00
    push ebx
    lea eax, [esp + 0x1c]
    {noimm8s} mov ecx, 1
    push eax
    mov word ptr [esp + 0x26], cx
    {noimm8s} push 0x304
    {disp8} mov esi, dword ptr [ebp]
    push esi
    jmp ailss_at_0b1a
ailss_at_0b00:
    push 0
    lea eax, [esp + 0x1c]
    {noimm8s} mov ebx, 3
    push eax
    mov word ptr [esp + 0x26], bx
    {noimm8s} push 0x304
    {disp8} mov ecx, dword ptr [ebp]
    push ecx
ailss_at_0b1a:
    call _AIL_call_driver
    add esp, 0x10
    add esp, 0x24
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    nop
_SS_destroy_DIG_driver:
    push esi
    push edi
    push ebp
    mov esi, dword ptr [esp + 0x10]
    mov edx, dword ptr [esi + 0x54]
    test edx, edx
    je ailss_at_0b84
    je ailss_at_0b5b
    push 0
    push 0
    {noimm8s} push 0x402
    mov ecx, dword ptr [esi]
    push ecx
    call _AIL_call_driver
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x54], 0
ailss_at_0b5b:
    push esi
    call _AILSSA_flush_buffer
    add esp, 4
    push 0
    push esi
    call _AILSSA_DMA_copy
    add esp, 8
    push 1
    push esi
    call _AILSSA_DMA_copy
    add esp, 8
    push 0xa
    call _AIL_delay
    add esp, 4
ailss_at_0b84:
    mov edi, dword ptr [esi + 0xc]
    push edi
    call _AIL_release_timer_handle
    add esp, 4
    mov ebp, dword ptr [esi + 0x24]
    push ebp
    mov eax, dword ptr [esi + 0x20]
    push eax
    mov edx, dword ptr [esi + 0x28]
    push edx
    call _MEM_free_DOS
    {noimm8s} imul eax, dword ptr [esi + 0x60], 0x894
    add esp, 0xc
    push eax
    mov ecx, dword ptr [esi + 0x5c]
    push ecx
    call _MEM_free_lock
    add esp, 8
    mov edi, dword ptr [esi + 0x4c]
    push edi
    mov ebp, dword ptr [esi + 0x50]
    push ebp
    call _MEM_free_lock
    add esp, 8
    {noimm8s} push 0x88
    push esi
    call _MEM_free_lock
    add esp, 8
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
_SS_construct_DIG_driver:
    push esi
    push edi
    push ebp
    sub esp, 0x44
    call AILSS_start_
    {noimm8s} push 0x88
    call _MEM_alloc_lock
    mov ebp, eax
    add esp, 4
    test eax, eax
    jne ailss_at_0c16
    {noimm8s} mov ecx, 9
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23048
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    {disp32} jmp ailss_at_11e7
ailss_at_0c16:
    mov edx, dword ptr [esp + 0x54]
    mov dword ptr [eax], edx
    mov ebx, dword ptr [edx + 0x10]
    mov eax, edx
    test ebx, ebx
    je ailss_at_0c51
    {noimm8s} mov ecx, 5
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23088
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    {noimm8s} push 0x88
    mov edi, ebp
    push edi
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailss_at_0c51:
    lea edx, [esp + 0x18]
    push edx
    push ebx
    {noimm8s} push 0x301
    push eax
    call _AIL_call_driver
    add esp, 0x10
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [esp + 0x1e]
    mov dx, word ptr [esp + 0x18]
    shl eax, 4
    add eax, edx
    mov edx, ebp
    mov dword ptr [edx + 4], eax
    xor eax, eax
    mov ax, word ptr [esp + 0x1c]
    mov edx, eax
    xor eax, eax
    shl edx, 4
    mov ax, word ptr [esp + 0x1a]
    add edx, eax
    mov eax, ebp
    mov dword ptr [eax + 8], edx
    lea eax, [edx + 8]
    mov edx, ebp
    {noimm8s} mov dword ptr [edx + 0x38], 0xffffffff
    {noimm8s} mov dword ptr [edx + 0x54], 0
    {noimm8s} mov ebx, 0x18
    {noimm8s} mov dword ptr [edx + 0x58], 0
    xor ecx, ecx
    {noimm8s} mov dword ptr [edx + 0x64], 0
    mov esi, dword ptr [esp + 0x58]
    mov dword ptr [edx + 0x34], eax
    {noimm8s} mov edx, 0xffffffff
    {noimm8s} mov eax, OFFSET FLAT:_AIL_last_IO_attempt
    mov dword ptr [esp + 0x3c], ecx
    call memset_
    test esi, esi
    je ailss_at_0d13
    {noimm8s} mov ecx, 6
    {noimm8s} mov edi, OFFSET FLAT:_AIL_last_IO_attempt
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov edi, dword ptr [esp + 0x58]
    push edi
    mov eax, ebp
    push eax
    call _SS_attempt_DIG_detection
    add esp, 8
    test eax, eax
    je ailss_at_0d13
    {noimm8s} mov edx, 1
    {noimm8s} mov ecx, 6
    mov edi, esp
    mov esi, dword ptr [esp + 0x58]
    mov dword ptr [esp + 0x3c], edx
    rep movsd dword ptr es:[edi], dword ptr [esi]
ailss_at_0d13:
    cmp dword ptr [esp + 0x3c], 0
    jne ailss_at_0d60
    {disp8} mov ecx, dword ptr [ebp]
    push ecx
    call _AIL_get_IO_environment
    mov dword ptr [esp + 0x3c], eax
    add esp, 4
    test eax, eax
    je ailss_at_0d60
    {noimm8s} mov ecx, 6
    push eax
    {noimm8s} mov edi, OFFSET FLAT:_AIL_last_IO_attempt
    mov esi, eax
    push ebp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    call _SS_attempt_DIG_detection
    add esp, 8
    test eax, eax
    je ailss_at_0d60
    {noimm8s} mov eax, 1
    {noimm8s} mov ecx, 6
    mov edi, esp
    mov esi, dword ptr [esp + 0x38]
    mov dword ptr [esp + 0x3c], eax
    rep movsd dword ptr es:[edi], dword ptr [esi]
ailss_at_0d60:
    mov edx, dword ptr [esp + 0x3c]
    test edx, edx
    {disp32} jne ailss_at_0e0c
    cmp dword ptr [_AIL_preference + 64], 1
    {disp32} jne ailss_at_0e0c
    mov dword ptr [esp + 0x40], edx
    mov dword ptr [esp + 0x30], edx
    jmp ailss_at_0df4
ailss_at_0d83:
    mov ecx, dword ptr [eax + 0xc]
    shr ecx, 0x10
    mov eax, dword ptr [eax + 0xc]
    shl ecx, 4
    {noimm8s} and eax, 0xffff
    mov edx, dword ptr [esp + 0x30]
    add eax, ecx
    add edx, eax
    mov ebx, dword ptr [esp + 0x40]
    mov dword ptr [esp + 0x34], edx
    test ebx, ebx
    jne ailss_at_0db6
    {noimm8s} mov ecx, 6
    {noimm8s} mov edi, OFFSET FLAT:_AIL_last_IO_attempt
    mov esi, edx
    rep movsd dword ptr es:[edi], dword ptr [esi]
ailss_at_0db6:
    mov ecx, dword ptr [esp + 0x34]
    push ecx
    push ebp
    call _SS_attempt_DIG_detection
    add esp, 8
    test eax, eax
    je ailss_at_0de0
    {noimm8s} mov eax, 1
    {noimm8s} mov ecx, 6
    mov edi, esp
    mov esi, dword ptr [esp + 0x34]
    mov dword ptr [esp + 0x3c], eax
    rep movsd dword ptr es:[edi], dword ptr [esi]
    jmp ailss_at_0e0c
ailss_at_0de0:
    mov esi, dword ptr [esp + 0x30]
    mov edi, dword ptr [esp + 0x40]
    add esi, 0x18
    inc edi
    mov dword ptr [esp + 0x30], esi
    mov dword ptr [esp + 0x40], edi
ailss_at_0df4:
    {disp8} mov eax, dword ptr [ebp]
    mov eax, dword ptr [eax + 0xc]
    xor ecx, ecx
    mov edx, dword ptr [esp + 0x40]
    mov cx, word ptr [eax + 0x10]
    cmp ecx, edx
    {disp32} jg ailss_at_0d83
ailss_at_0e0c:
    cmp dword ptr [esp + 0x3c], 0
    jne ailss_at_0e3d
    {noimm8s} mov ecx, 8
    {noimm8s} push 0x88
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23112
    push ebp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailss_at_0e3d:
    {noimm8s} mov ecx, 6
    mov esi, esp
    {noimm8s} mov edi, OFFSET FLAT:_AIL_last_IO_attempt
    mov ebx, dword ptr [_AIL_preference + 68]
    rep movsd dword ptr es:[edi], dword ptr [esi]
    test ebx, ebx
    je ailss_at_0e5c
    {noimm8s} mov esi, 0x2000
    jmp ailss_at_0e62
ailss_at_0e5c:
    mov esi, dword ptr [_AIL_preference + 8]
ailss_at_0e62:
    lea edx, [esi + 0xf]
    mov eax, edx
    sar edx, 0x1f
    shl edx, 4
    {load} sbb eax, edx
    sar eax, 4
    {noimm8s} mov dword ptr [ebp + 0x28], 0
    mov edi, eax
ailss_at_0e7b:
    lea eax, [esp + 0x24]
    push eax
    lea eax, [esp + 0x2c]
    push eax
    lea eax, [esp + 0x34]
    push eax
    push edi
    call _MEM_alloc_DOS
    add esp, 0x10
    test eax, eax
    jne ailss_at_0ebf
    {noimm8s} mov ecx, 8
    {noimm8s} push 0x88
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23148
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
ailss_at_0ebf:
    mov ecx, dword ptr [ebp + 0x28]
    test ecx, ecx
    je ailss_at_0ed7
    mov eax, dword ptr [ebp + 0x24]
    push eax
    mov edx, dword ptr [ebp + 0x20]
    push edx
    push ecx
    call _MEM_free_DOS
    add esp, 0xc
ailss_at_0ed7:
    mov eax, dword ptr [esp + 0x2c]
    mov dword ptr [ebp + 0x28], eax
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [ebp + 0x20], eax
    mov eax, dword ptr [esp + 0x24]
    mov dword ptr [ebp + 0x24], eax
    mov eax, dword ptr [esp + 0x28]
    shr eax, 0xc
    mov edx, eax
    add eax, esi
    dec eax
    {noimm8s} and edx, 0xf0000
    {noimm8s} and eax, 0xf0000
    cmp edx, eax
    {disp32} jne ailss_at_0e7b
    push ebp
    call _SS_configure_buffers
    add esp, 4
    test eax, eax
    jne ailss_at_0f43
    mov ebx, dword ptr [ebp + 0x24]
    push ebx
    mov ecx, dword ptr [ebp + 0x20]
    push ecx
    mov esi, dword ptr [ebp + 0x28]
    push esi
    call _MEM_free_DOS
    add esp, 0xc
    {noimm8s} push 0x88
    push ebp
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailss_at_0f43:
    push 0
    push 0
    {noimm8s} push 0x305
    {disp8} mov ecx, dword ptr [ebp]
    push ecx
    call _AIL_call_driver
    {disp8} mov eax, dword ptr [ebp]
    {noimm8s} mov dword ptr [eax + 0x14], 1
    mov ecx, dword ptr [ebp + 0x3c]
    imul ecx, dword ptr [ebp + 0x40]
    mov edx, dword ptr [ebp + 0x10]
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov edi, dword ptr [ebp + 0x40]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [ebp + 0x48], eax
    mov eax, edx
    sar edx, 0x1f
    idiv edi
    add esp, 0x10
    mov dword ptr [ebp + 0x44], eax
    lea eax, [eax*4]
    push eax
    mov dword ptr [ebp + 0x4c], eax
    call _MEM_alloc_lock
    add esp, 4
    mov dword ptr [ebp + 0x50], eax
    test eax, eax
    jne ailss_at_1011
    {noimm8s} mov ecx, 8
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23180
    mov eax, dword ptr [esp + 0x54]
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    mov ebx, dword ptr [eax + 0x18]
    cmp ebx, -1
    je ailss_at_0fc7
    push ebx
    call _AIL_restore_USE16_ISR
    add esp, 4
ailss_at_0fc7:
    push 0
    push 0
    {noimm8s} push 0x306
    {disp8} mov esi, dword ptr [ebp]
    push esi
    call _AIL_call_driver
    {disp8} mov eax, dword ptr [ebp]
    {noimm8s} mov dword ptr [eax + 0x14], 0
    add esp, 0x10
    mov edi, dword ptr [ebp + 0x24]
    push edi
    mov eax, dword ptr [ebp + 0x20]
    push eax
    mov edx, dword ptr [ebp + 0x28]
    push edx
    call _MEM_free_DOS
    add esp, 0xc
    {noimm8s} push 0x88
    push ebp
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailss_at_1011:
    mov eax, dword ptr [_AIL_preference + 16]
    mov dword ptr [ebp + 0x60], eax
    {noimm8s} imul eax, eax, 0x894
    push eax
    call _MEM_alloc_lock
    add esp, 4
    mov dword ptr [ebp + 0x5c], eax
    test eax, eax
    {disp32} jne ailss_at_10b5
    {noimm8s} mov ecx, 9
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23216
    mov eax, dword ptr [esp + 0x54]
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    mov edi, dword ptr [eax + 0x18]
    cmp edi, -1
    je ailss_at_105b
    push edi
    call _AIL_restore_USE16_ISR
    add esp, 4
ailss_at_105b:
    push 0
    push 0
    {noimm8s} push 0x306
    {disp8} mov ebx, dword ptr [ebp]
    push ebx
    call _AIL_call_driver
    {disp8} mov eax, dword ptr [ebp]
    {noimm8s} mov dword ptr [eax + 0x14], 0
    add esp, 0x10
    mov ecx, dword ptr [ebp + 0x24]
    push ecx
    mov esi, dword ptr [ebp + 0x20]
    push esi
    mov edi, dword ptr [ebp + 0x28]
    push edi
    call _MEM_free_DOS
    add esp, 0xc
    mov eax, dword ptr [ebp + 0x4c]
    push eax
    mov edx, dword ptr [ebp + 0x50]
    push edx
    call _MEM_free_lock
    add esp, 8
    {noimm8s} push 0x88
    push ebp
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailss_at_10b5:
    mov esi, dword ptr [ebp + 0x60]
    xor ecx, ecx
    test esi, esi
    jle ailss_at_10de
    xor eax, eax
ailss_at_10c0:
    mov edx, dword ptr [ebp + 0x5c]
    {noimm8s} mov dword ptr [edx + eax + 4], 1
    mov edx, dword ptr [ebp + 0x5c]
    mov dword ptr [edx + eax], ebp
    inc ecx
    mov edi, dword ptr [ebp + 0x60]
    {noimm8s} add eax, 0x894
    cmp ecx, edi
    jl ailss_at_10c0
ailss_at_10de:
    {noimm8s} push OFFSET FLAT:_SS_serve
    call _AIL_register_timer
    add esp, 4
    mov dword ptr [ebp + 0xc], eax
    cmp eax, -1
    {disp32} jne ailss_at_118d
    {noimm8s} mov ecx, 5
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23256
    mov eax, dword ptr [esp + 0x54]
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    mov edi, dword ptr [eax + 0x18]
    cmp edi, -1
    je ailss_at_111f
    push edi
    call _AIL_restore_USE16_ISR
    add esp, 4
ailss_at_111f:
    push 0
    push 0
    {noimm8s} push 0x306
    {disp8} mov ebx, dword ptr [ebp]
    push ebx
    call _AIL_call_driver
    {disp8} mov eax, dword ptr [ebp]
    {noimm8s} mov dword ptr [eax + 0x14], 0
    add esp, 0x10
    mov ecx, dword ptr [ebp + 0x24]
    push ecx
    mov esi, dword ptr [ebp + 0x20]
    push esi
    mov edi, dword ptr [ebp + 0x28]
    push edi
    call _MEM_free_DOS
    {noimm8s} imul eax, dword ptr [ebp + 0x60], 0x894
    add esp, 0xc
    push eax
    mov ebx, dword ptr [ebp + 0x5c]
    push ebx
    call _MEM_free_lock
    add esp, 8
    mov ecx, dword ptr [ebp + 0x4c]
    push ecx
    mov esi, dword ptr [ebp + 0x50]
    push esi
    call _MEM_free_lock
    add esp, 8
    {noimm8s} push 0x88
    push ebp
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
ailss_at_118d:
    push ebp
    push eax
    call _AIL_set_timer_user
    add esp, 8
    mov ebx, dword ptr [_AIL_preference]
    push ebx
    mov ecx, dword ptr [ebp + 0xc]
    push ecx
    call _AIL_set_timer_frequency
    add esp, 8
    mov esi, dword ptr [ebp + 0xc]
    push esi
    call _AIL_start_timer
    {disp8} mov eax, dword ptr [ebp]
    {noimm8s} mov dword ptr [eax + 0x20], OFFSET FLAT:_SS_destroy_DIG_driver
    add esp, 4
    {disp8} mov eax, dword ptr [ebp]
    push ebp
    mov dword ptr [eax + 0x24], ebp
    call _AILSSA_flush_buffer
    add esp, 4
    push 0
    push ebp
    call _AILSSA_DMA_copy
    add esp, 8
    push 1
    push ebp
    call _AILSSA_DMA_copy
    add esp, 8
    mov eax, ebp
ailss_at_11e7:
    add esp, 0x44
    pop ebp
    pop edi
    pop esi
    ret
    {load} mov eax, eax
_AIL_API_install_DIG_driver_file:
    push esi
    push edi
    mov edi, dword ptr [esp + 0xc]
    push 0
    push edi
    call _FILE_read
    mov esi, eax
    add esp, 8
    test eax, eax
    jne ailss_at_121e
    {noimm8s} mov ecx, 5
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23280
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    pop edi
    pop esi
    ret
ailss_at_121e:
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
    jne ailss_at_1244
    xor eax, eax
    pop edi
    pop esi
    ret
ailss_at_1244:
    mov edx, dword ptr [esp + 0x10]
    push edx
    push edi
    call _SS_construct_DIG_driver
    add esp, 8
    mov esi, eax
    test eax, eax
    jne ailss_at_1261
    push edi
    call _AIL_uninstall_driver
    add esp, 4
ailss_at_1261:
    mov eax, esi
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
_AIL_API_install_DIG_driver_image:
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
    je ailss_at_12a9
    mov ecx, dword ptr [esp + 0x14]
    push ecx
    push eax
    call _SS_construct_DIG_driver
    add esp, 8
    mov edi, eax
    test eax, eax
    jne ailss_at_12a7
    push esi
    call _AIL_uninstall_driver
    add esp, 4
ailss_at_12a7:
    mov eax, edi
ailss_at_12a9:
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax + eiz*1]
_AIL_API_install_DIG_INI:
    push esi
    push edi
    {noimm8s} sub esp, 0x118
    {noimm8s} push OFFSET FLAT:__nullarea + 23304
    lea eax, [esp + 4]
    push eax
    call _AIL_read_INI
    add esp, 8
    test eax, eax
    jne ailss_at_12e2
    {noimm8s} mov ecx, 7
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23312
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    jmp ailss_at_12fa
ailss_at_12e2:
    lea eax, [esp + 0x100]
    push eax
    lea eax, [esp + 0x84]
    push eax
    call _AIL_install_DIG_driver_file
    add esp, 8
ailss_at_12fa:
    {noimm8s} add esp, 0x118
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    nop
_AIL_API_uninstall_DIG_driver:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [eax]
    push edx
    call _AIL_uninstall_driver
    add esp, 4
    ret
_AIL_API_active_sample_count:
    push esi
    mov ecx, dword ptr [esp + 8]
    mov edx, dword ptr [ecx + 0x60]
    xor ebx, ebx
    xor eax, eax
    test edx, edx
    jle ailss_at_1348
    mov edx, dword ptr [ecx + 0x5c]
ailss_at_1333:
    cmp dword ptr [edx + 4], 4
    jne ailss_at_133a
    inc ebx
ailss_at_133a:
    inc eax
    mov esi, dword ptr [ecx + 0x60]
    {noimm8s} add edx, 0x894
    cmp eax, esi
    jl ailss_at_1333
ailss_at_1348:
    mov eax, ebx
    pop esi
    ret
    {disp8} lea eax, [eax + eiz*1]
_AIL_API_allocate_sample_handle:
    push esi
    push edi
    mov esi, dword ptr [esp + 0xc]
    call _AIL_lock
    mov edx, dword ptr [esi + 0x60]
    xor eax, eax
    test edx, edx
    jle ailss_at_137b
    mov edx, dword ptr [esi + 0x5c]
ailss_at_1367:
    cmp dword ptr [edx + 4], 1
    je ailss_at_137b
    inc eax
    mov ebx, dword ptr [esi + 0x60]
    {noimm8s} add edx, 0x894
    cmp eax, ebx
    jl ailss_at_1367
ailss_at_137b:
    cmp eax, dword ptr [esi + 0x60]
    jne ailss_at_139e
    {noimm8s} mov ecx, 5
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23344
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    call _AIL_unlock
    xor eax, eax
    pop edi
    pop esi
    ret
ailss_at_139e:
    {noimm8s} imul eax, eax, 0x894
    mov esi, dword ptr [esi + 0x5c]
    add esi, eax
    push esi
    call _AIL_init_sample
    add esp, 4
    call _AIL_unlock
    mov eax, esi
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax + eiz*1]
_AIL_API_release_sample_handle:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    je ailss_at_13cf
    {noimm8s} mov dword ptr [eax + 4], 1
ailss_at_13cf:
    ret
_AIL_API_init_sample:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    {disp32} je ailss_at_147c
    {noimm8s} mov dword ptr [eax + 4], 2
    {noimm8s} mov dword ptr [eax + 8], 0
    {noimm8s} mov dword ptr [eax + 0x10], 0
    {noimm8s} mov dword ptr [eax + 0x18], 0
    {noimm8s} mov dword ptr [eax + 0x20], 0
    {noimm8s} mov dword ptr [eax + 0xc], 0
    {noimm8s} mov dword ptr [eax + 0x14], 0
    {noimm8s} mov dword ptr [eax + 0x1c], 0
    {noimm8s} mov dword ptr [eax + 0x24], 1
    {noimm8s} mov dword ptr [eax + 0x28], 0
    {noimm8s} mov dword ptr [eax + 0x2c], 0xfffffffe
    {noimm8s} mov dword ptr [eax + 0x30], 1
    {noimm8s} mov dword ptr [eax + 0x34], 0
    {noimm8s} mov dword ptr [eax + 0x38], 0
    {noimm8s} mov dword ptr [eax + 0x3c], 0x2b11
    {noimm8s} mov dword ptr [eax + 0x44], 0x40
    {noimm8s} mov dword ptr [eax + 0x848], 0
    {noimm8s} mov dword ptr [eax + 0x84c], 0
    mov edx, dword ptr [_AIL_preference + 20]
    {noimm8s} mov dword ptr [eax + 0x850], 0
    push eax
    mov dword ptr [eax + 0x40], edx
    call _SS_build_amplitude_tables
    add esp, 4
ailss_at_147c:
    ret
    {disp8} lea eax, [eax]
_AIL_API_sample_status:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailss_at_1489
    ret
ailss_at_1489:
    mov eax, dword ptr [eax + 4]
    ret
    {disp8} lea eax, [eax]
_AIL_API_set_sample_address:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    je ailss_at_14b4
    {noimm8s} mov dword ptr [eax + 0xc], 0
    mov edx, dword ptr [esp + 8]
    {noimm8s} mov dword ptr [eax + 0x14], 0
    mov dword ptr [eax + 8], edx
    mov edx, dword ptr [esp + 0xc]
    mov dword ptr [eax + 0x10], edx
ailss_at_14b4:
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx]
    {load} mov ebx, ebx
_AIL_API_set_sample_type:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov ebx, dword ptr [esp + 0xc]
    test eax, eax
    je ailss_at_14e9
    cmp edx, dword ptr [eax + 0x34]
    jne ailss_at_14da
    cmp ebx, dword ptr [eax + 0x38]
    je ailss_at_14e9
ailss_at_14da:
    mov dword ptr [eax + 0x34], edx
    push eax
    mov dword ptr [eax + 0x38], ebx
    call _SS_build_amplitude_tables
    add esp, 4
ailss_at_14e9:
    ret
    {disp32} lea eax, [eax]
_AIL_API_sample_playback_rate:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailss_at_14f9
    ret
ailss_at_14f9:
    mov eax, dword ptr [eax + 0x3c]
    ret
    {disp8} lea eax, [eax]
_AIL_API_set_sample_playback_rate:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    je ailss_at_150f
    mov edx, dword ptr [esp + 8]
    mov dword ptr [eax + 0x3c], edx
ailss_at_150f:
    ret
_AIL_API_sample_volume:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailss_at_1519
    ret
ailss_at_1519:
    mov eax, dword ptr [eax + 0x40]
    ret
    {disp8} lea eax, [eax]
_AIL_API_set_sample_volume:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    test eax, eax
    je ailss_at_153d
    cmp edx, dword ptr [eax + 0x40]
    je ailss_at_153d
    push eax
    mov dword ptr [eax + 0x40], edx
    call _SS_build_amplitude_tables
    add esp, 4
ailss_at_153d:
    ret
    {load} mov eax, eax
_AIL_API_sample_pan:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailss_at_1549
    ret
ailss_at_1549:
    mov eax, dword ptr [eax + 0x44]
    ret
    {disp8} lea eax, [eax]
_AIL_API_set_sample_pan:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    test eax, eax
    je ailss_at_156d
    cmp edx, dword ptr [eax + 0x44]
    je ailss_at_156d
    push eax
    mov dword ptr [eax + 0x44], edx
    call _SS_build_amplitude_tables
    add esp, 4
ailss_at_156d:
    ret
    {load} mov eax, eax
_AIL_API_sample_position:
    mov edx, dword ptr [esp + 4]
    test edx, edx
    jne ailss_at_157b
    xor eax, eax
    ret
ailss_at_157b:
    mov eax, dword ptr [edx + 0x28]
    mov eax, dword ptr [edx + eax*4 + 0x18]
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    nop
_AIL_API_set_sample_position:
    mov edx, dword ptr [esp + 4]
    test edx, edx
    je ailss_at_15ab
    mov eax, dword ptr [edx + 0x28]
    lea eax, [eax*4]
    add eax, edx
    mov edx, dword ptr [esp + 8]
    mov dword ptr [eax + 0x18], edx
ailss_at_15ab:
    ret
    {disp8} lea eax, [eax + eiz*1]
_AIL_API_sample_loop_count:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailss_at_15be
    {noimm8s} mov eax, 0xffffffff
    ret
ailss_at_15be:
    mov eax, dword ptr [eax + 0x30]
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
    {load} mov eax, eax
_AIL_API_set_sample_loop_count:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    je ailss_at_15df
    mov edx, dword ptr [esp + 8]
    mov dword ptr [eax + 0x30], edx
ailss_at_15df:
    ret
_AIL_API_start_sample:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, dword ptr [esp + 0x1c]
    test esi, esi
    je ailss_at_1652
    cmp dword ptr [esi + 4], 1
    je ailss_at_1652
    mov eax, dword ptr [esi + 0x28]
    lea eax, [eax*4]
    add eax, esi
    cmp dword ptr [eax + 0x10], 0
    je ailss_at_1652
    cmp dword ptr [eax + 8], 0
    je ailss_at_1652
    {noimm8s} mov dword ptr [eax + 0x18], 0
    {noimm8s} mov dword ptr [esi + 4], 4
    mov esi, dword ptr [esi]
    mov edi, dword ptr [esi + 0x54]
    test edi, edi
    jne ailss_at_1652
    mov ax, word ptr [esi + 0x18]
    mov word ptr [esp + 6], ax
    mov ax, word ptr [esi + 0x14]
    push edi
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    {noimm8s} push 0x401
    mov ebp, dword ptr [esi]
    push ebp
    call _AIL_call_driver
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x54], 1
ailss_at_1652:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    nop
_AIL_API_stop_sample:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    je ailss_at_1675
    cmp dword ptr [eax + 4], 4
    jne ailss_at_1675
    {noimm8s} mov dword ptr [eax + 4], 8
ailss_at_1675:
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
_AIL_API_resume_sample:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    je ailss_at_1695
    cmp dword ptr [eax + 4], 8
    jne ailss_at_1695
    {noimm8s} mov dword ptr [eax + 4], 4
ailss_at_1695:
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
_AIL_API_end_sample:
    push esi
    mov esi, dword ptr [esp + 8]
    test esi, esi
    je ailss_at_16e4
    mov edx, dword ptr [esi + 4]
    cmp edx, 1
    je ailss_at_16e4
    cmp edx, 2
    je ailss_at_16e4
    mov ecx, dword ptr [esi + 0x84c]
    {noimm8s} mov dword ptr [esi + 4], 2
    test ecx, ecx
    je ailss_at_16d1
    push esi
    call dword ptr [esi + 0x84c]
    add esp, 4
ailss_at_16d1:
    cmp dword ptr [esi + 0x850], 0
    je ailss_at_16e4
    push esi
    call dword ptr [esi + 0x850]
    add esp, 4
ailss_at_16e4:
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp8} lea edx, [edx + eiz*1]
_AIL_API_register_SOB_callback:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailss_at_16f9
    ret
ailss_at_16f9:
    mov ebx, dword ptr [esp + 8]
    mov edx, dword ptr [eax + 0x848]
    mov dword ptr [eax + 0x848], ebx
    mov eax, edx
    ret
    {disp8} lea eax, [eax + eiz*1]
_AIL_API_register_EOB_callback:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailss_at_1719
    ret
ailss_at_1719:
    mov ebx, dword ptr [esp + 8]
    mov edx, dword ptr [eax + 0x84c]
    mov dword ptr [eax + 0x84c], ebx
    mov eax, edx
    ret
    {disp8} lea eax, [eax + eiz*1]
_AIL_API_register_EOS_callback:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailss_at_1739
    ret
ailss_at_1739:
    mov ebx, dword ptr [esp + 8]
    mov edx, dword ptr [eax + 0x850]
    mov dword ptr [eax + 0x850], ebx
    mov eax, edx
    ret
    {disp8} lea eax, [eax + eiz*1]
_AIL_API_set_sample_user_data:
    mov edx, dword ptr [esp + 4]
    test edx, edx
    je ailss_at_176f
    mov eax, dword ptr [esp + 8]
    lea eax, [eax*4]
    add eax, edx
    mov edx, dword ptr [esp + 0xc]
    mov dword ptr [eax + 0x854], edx
ailss_at_176f:
    ret
_AIL_API_sample_user_data:
    mov edx, dword ptr [esp + 4]
    test edx, edx
    jne ailss_at_177b
    xor eax, eax
    ret
ailss_at_177b:
    mov eax, dword ptr [esp + 8]
    mov eax, dword ptr [edx + eax*4 + 0x854]
    ret
    nop
ailss_dispatch_1788:
    .long ailss_at_17bc
ailss_dispatch_178c:
    .long ailss_at_17c3
ailss_dispatch_1790:
    .long ailss_at_17c3
ailss_dispatch_1794:
    .long ailss_at_17ca
    {disp32} lea eax, [eax]
    {load} mov edx, edx
_AIL_API_minimum_sample_buffer_size:
    push esi
    push edi
    push ebp
    mov ecx, dword ptr [esp + 0x10]
    mov esi, dword ptr [esp + 0x14]
    mov eax, dword ptr [esp + 0x18]
    cmp eax, 3
    ja ailss_at_17cf
    jmp dword ptr cs:[eax*4 + ailss_dispatch_1788]
ailss_at_17bc:
    {noimm8s} mov edx, 1
    jmp ailss_at_17cf
ailss_at_17c3:
    {noimm8s} mov edx, 2
    jmp ailss_at_17cf
ailss_at_17ca:
    {noimm8s} mov edx, 4
ailss_at_17cf:
    mov ebx, dword ptr [ecx + 0x3c]
    imul ebx, dword ptr [ecx + 0x40]
    mov ebp, dword ptr [ecx + 0x10]
    imul edx, ebp
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    imul eax, esi
    mov edx, eax
    mov ebx, dword ptr [ecx + 0x14]
    sar edx, 0x1f
    idiv ebx
    mov edx, dword ptr [_AIL_preference + 24]
    imul edx, eax
    mov ebx, eax
    mov eax, edx
    sar edx, 0x1f
    shl edx, 0xf
    {load} sbb eax, edx
    sar eax, 0xf
    mov edi, dword ptr [ecx + 0x14]
    add ebx, eax
    cmp esi, edi
    je ailss_at_182a
    lea eax, [esi*2]
    cmp eax, edi
    je ailss_at_182a
    lea esi, [esi*4]
    cmp esi, edi
    je ailss_at_182a
    add ebx, 4
ailss_at_182a:
    {noimm8s} add ebx, 0xff
    xor bl, bl
    mov eax, ebx
    pop ebp
    pop edi
    pop esi
    ret
    {disp32} lea eax, [eax]
    {load} mov edx, edx
_AIL_API_load_sample_buffer:
    push esi
    sub esp, 0xc
    mov eax, dword ptr [esp + 0x14]
    mov ebx, dword ptr [esp + 0x20]
    test eax, eax
    je ailss_at_18bf
    test ebx, ebx
    sete dl
    movzx esi, dl
    mov edx, esi
    mov esi, dword ptr [esp + 0x18]
    {noimm8s} mov dword ptr [eax + esi*4 + 0x18], 0
    mov dword ptr [eax + esi*4 + 0x20], edx
    mov dword ptr [eax + esi*4 + 0x10], ebx
    mov edx, dword ptr [esp + 0x1c]
    mov dword ptr [eax + esi*4 + 8], edx
    test ebx, ebx
    je ailss_at_18bf
    cmp dword ptr [eax + 4], 4
    je ailss_at_18bf
    mov esi, dword ptr [eax]
    {noimm8s} mov dword ptr [eax + 4], 4
    mov ebx, dword ptr [esi + 0x54]
    test ebx, ebx
    jne ailss_at_18bf
    mov ax, word ptr [esi + 0x18]
    mov word ptr [esp + 6], ax
    mov ax, word ptr [esi + 0x14]
    push ebx
    mov word ptr [esp + 8], ax
    lea eax, [esp + 4]
    push eax
    {noimm8s} push 0x401
    mov ecx, dword ptr [esi]
    push ecx
    call _AIL_call_driver
    add esp, 0x10
    {noimm8s} mov dword ptr [esi + 0x54], 1
ailss_at_18bf:
    add esp, 0xc
    pop esi
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
_AIL_API_sample_buffer_ready:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jne ailss_at_18de
    {noimm8s} mov eax, 0xffffffff
    ret
ailss_at_18de:
    mov edx, dword ptr [eax + 0x2c]
    cmp edx, -2
    jb ailss_at_190c
    jbe ailss_at_18ef
    cmp edx, -1
    je ailss_at_1900
    jmp ailss_at_190c
ailss_at_18ef:
    {noimm8s} mov dword ptr [eax + 0x24], 0
    {noimm8s} mov dword ptr [eax + 0x2c], 0xffffffff
    xor eax, eax
    ret
ailss_at_1900:
    mov edx, dword ptr [eax + 0x28]
    mov dword ptr [eax + 0x2c], edx
    {noimm8s} mov eax, 1
    ret
ailss_at_190c:
    mov edx, dword ptr [eax + 0x2c]
    mov ebx, dword ptr [eax + 0x28]
    cmp edx, ebx
    jne ailss_at_191c
    {noimm8s} mov eax, 0xffffffff
    ret
ailss_at_191c:
    mov dword ptr [eax + 0x2c], ebx
    mov eax, ebx
    xor al, 1
    ret
    {disp32} lea eax, [eax]
    {disp32} lea edx, [edx]
AILSS_end_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    {disp32} je ailss_at_19e4
    {noimm8s} push OFFSET FLAT:AILSS_end_
    {noimm8s} push OFFSET FLAT:AILSS_start_
    call _VMM_unlock_range
    add esp, 8
    {noimm8s} push 0x80
    {noimm8s} push OFFSET FLAT:_pan_graph
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_entry
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_dig
    call _VMM_unlock
    add esp, 8
    push 0xc
    {noimm8s} push OFFSET FLAT:_VDI
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_flags
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_cnt
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_n
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_current
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_S
    call _VMM_unlock
    xor ebx, ebx
    add esp, 8
    mov dword ptr [_locked], ebx
ailss_at_19e4:
    pop edx
    pop ecx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
