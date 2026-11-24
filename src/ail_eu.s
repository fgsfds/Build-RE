# Reconstructed ail.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
AIL_start_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    jne ail_at_0085
    {noimm8s} push OFFSET FLAT:AIL_end_
    {noimm8s} push OFFSET FLAT:AIL_start_
    call _VMM_lock_range
    add esp, 8
    push 0x40
    {noimm8s} push OFFSET FLAT:_AIL_driver
    call _VMM_lock
    add esp, 8
    push 0x48
    {noimm8s} push OFFSET FLAT:_AIL_preference
    call _VMM_lock
    add esp, 8
    {noimm8s} push 0x100
    {noimm8s} push OFFSET FLAT:_AIL_error
    call _VMM_lock
    add esp, 8
    push 0x18
    {noimm8s} push OFFSET FLAT:_AIL_last_IO_attempt
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_entry
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_flags
    call _VMM_lock
    add esp, 8
    {noimm8s} mov dword ptr [_locked], 1
ail_at_0085:
    pop edx
    pop ecx
    pop ebx
    ret
_AIL_driver_server:
    push esi
    push edi
    cmp dword ptr [_entry], 0
    jne ail_at_00d5
    {noimm8s} mov dword ptr [_entry], 1
    call _AIL_disable_interrupts
    mov dword ptr [_flags], eax
    push 0
    push 0
    {noimm8s} push 0x302
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    call _AIL_call_driver
    add esp, 0x10
    mov esi, dword ptr [_flags]
    push esi
    call _AIL_restore_interrupts
    add esp, 4
    xor edi, edi
    mov dword ptr [_entry], edi
ail_at_00d5:
    pop edi
    pop esi
    ret
_ASC_val:
    push esi
    push edi
    sub esp, 8
    mov esi, dword ptr [esp + 0x14]
    mov edi, dword ptr [esp + 0x18]
    xor edx, edx
    mov dword ptr [esp], edx
    {noimm8s} mov dword ptr [esp + 4], 1
    xor ecx, ecx
    jmp ail_at_0154
ail_at_00f6:
    lea eax, [esi + ecx]
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x2d
    jne ail_at_0108
    neg dword ptr [esp + 4]
    jmp ail_at_0153
ail_at_0108:
    mov al, dl
    inc al
    {noimm8s} and eax, 0xff
    mov al, byte ptr [eax + __IsTable]
    and al, 2
    {noimm8s} and eax, 0xff
    jne ail_at_0153
    xor edx, edx
    jmp ail_at_014b
ail_at_0124:
    xor ebx, ebx
    mov bl, byte ptr [edx + __nullarea + 23892]
    mov al, byte ptr [ecx + esi]
    {noimm8s} and eax, 0xff
    call _toupper_
    cmp eax, ebx
    jne ail_at_014a
    mov eax, dword ptr [esp]
    imul eax, edi
    add eax, edx
    mov dword ptr [esp], eax
    jmp ail_at_014f
ail_at_014a:
    inc edx
ail_at_014b:
    cmp edx, edi
    jl ail_at_0124
ail_at_014f:
    cmp edx, edi
    je ail_at_015f
ail_at_0153:
    inc ecx
ail_at_0154:
    mov eax, esi
    call strlen_
    cmp ecx, eax
    jb ail_at_00f6
ail_at_015f:
    mov eax, dword ptr [esp + 0x1c]
    test eax, eax
    je ail_at_016b
    add esi, ecx
    mov dword ptr [eax], esi
ail_at_016b:
    mov eax, dword ptr [esp]
    imul eax, dword ptr [esp + 4]
    add esp, 8
    pop edi
    pop esi
    ret
_AIL_API_read_INI:
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x168
    {noimm8s} mov ebx, 0x118
    xor edx, edx
    mov eax, esp
    call memset_
    {noimm8s} mov ebx, 0x18
    {noimm8s} mov edx, 0xffffffff
    lea eax, [esp + 0x100]
    call memset_
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23909
    mov eax, dword ptr [esp + 0x17c]
    call fopen_
    mov ebp, eax
    test eax, eax
    {disp32} jne ail_at_02dd
    {disp32} jmp ail_at_0437
ail_at_01c6:
    mov al, byte ptr [esp + ecx + 0x118]
    inc al
    {noimm8s} and eax, 0xff
    mov al, byte ptr [eax + __IsTable]
    and al, 2
    {noimm8s} and eax, 0xff
    je ail_at_01f1
    xor dl, dl
    mov byte ptr [esp + ecx + 0x118], dl
    dec ecx
ail_at_01ed:
    test ecx, ecx
    jge ail_at_01c6
ail_at_01f1:
    xor ecx, ecx
    jmp ail_at_0213
ail_at_01f5:
    mov al, byte ptr [esp + ecx + 0x118]
    inc al
    {noimm8s} and eax, 0xff
    mov al, byte ptr [eax + __IsTable]
    and al, 2
    {noimm8s} and eax, 0xff
    je ail_at_0223
    inc ecx
ail_at_0213:
    lea eax, [esp + 0x118]
    call strlen_
    cmp ecx, eax
    jb ail_at_01f5
ail_at_0223:
    lea esi, [esp + 0x118]
    add esi, ecx
    jmp ail_at_024c
ail_at_022e:
    mov al, byte ptr [esp + ecx + 0x118]
    inc al
    {noimm8s} and eax, 0xff
    mov al, byte ptr [eax + __IsTable]
    and al, 2
    {noimm8s} and eax, 0xff
    jne ail_at_025c
    inc ecx
ail_at_024c:
    lea eax, [esp + 0x118]
    call strlen_
    cmp ecx, eax
    jb ail_at_022e
ail_at_025c:
    lea edx, [esp + 0x118]
    add edx, ecx
    jmp ail_at_0285
ail_at_0267:
    mov al, byte ptr [esp + ecx + 0x118]
    inc al
    {noimm8s} and eax, 0xff
    mov al, byte ptr [eax + __IsTable]
    and al, 2
    {noimm8s} and eax, 0xff
    je ail_at_0295
    inc ecx
ail_at_0285:
    lea eax, [esp + 0x118]
    call strlen_
    cmp ecx, eax
    jb ail_at_0267
ail_at_0295:
    lea edi, [esp + 0x118]
    add edi, ecx
    lea eax, [esp + 0x118]
    call strlen_
    cmp ecx, eax
    jae ail_at_02dd
    mov byte ptr [edx], 0
    xor eax, eax
    mov al, byte ptr [esi]
    cmp eax, 0x3b
    je ail_at_02dd
    {noimm8s} mov ebx, 7
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23912
    mov eax, esi
    call _strnicmp_
    test eax, eax
    jne ail_at_0316
    mov edx, edi
    lea eax, [esp + 0x80]
ail_at_02d8:
    call strcpy_
ail_at_02dd:
    mov ebx, ebp
    {noimm8s} mov edx, 0x50
    lea eax, [esp + 0x118]
    call fgets_
    test eax, eax
    {disp32} je ail_at_03ea
    test byte ptr [ebp + 0xc], 0x10
    {disp32} jne ail_at_03ea
    lea eax, [esp + 0x118]
    call strlen_
    lea ecx, [eax - 1]
    {disp32} jmp ail_at_01ed
ail_at_0316:
    {noimm8s} mov ebx, 7
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23919
    mov eax, esi
    call _strnicmp_
    test eax, eax
    jne ail_at_0331
    mov edx, edi
    mov eax, esp
    jmp ail_at_02d8
ail_at_0331:
    {noimm8s} mov ebx, 8
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23926
    mov eax, esi
    call _strnicmp_
    test eax, eax
    jne ail_at_035c
    push eax
    push 0x10
    push edi
    call _ASC_val
    add esp, 0xc
    mov word ptr [esp + 0x100], ax
    jmp ail_at_02dd
ail_at_035c:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23934
    mov eax, esi
    call _strnicmp_
    test eax, eax
    jne ail_at_038a
    push eax
    push 0xa
    push edi
    call _ASC_val
    add esp, 0xc
    mov word ptr [esp + 0x102], ax
    {disp32} jmp ail_at_02dd
ail_at_038a:
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23938
    mov eax, esi
    call _strnicmp_
    test eax, eax
    jne ail_at_03b8
    push eax
    push 0xa
    push edi
    call _ASC_val
    add esp, 0xc
    mov word ptr [esp + 0x104], ax
    {disp32} jmp ail_at_02dd
ail_at_03b8:
    {noimm8s} mov ebx, 0xb
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 23948
    mov eax, esi
    call _strnicmp_
    test eax, eax
    {disp32} jne ail_at_02dd
    push eax
    push 0xa
    push edi
    call _ASC_val
    add esp, 0xc
    mov word ptr [esp + 0x106], ax
    {disp32} jmp ail_at_02dd
ail_at_03ea:
    mov eax, ebp
    call fclose_
    lea eax, [esp + 0x80]
    call strlen_
    test eax, eax
    je ail_at_040c
    mov eax, esp
    call strlen_
    test eax, eax
    jne ail_at_0422
ail_at_040c:
    {noimm8s} mov ecx, 5
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23959
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    xor eax, eax
    jmp ail_at_0437
ail_at_0422:
    {noimm8s} mov ecx, 0x46
    mov edi, dword ptr [esp + 0x178]
    mov esi, esp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} mov eax, 1
ail_at_0437:
    {noimm8s} add esp, 0x168
    pop ebp
    pop edi
    pop esi
    ret
_AIL_API_set_preference:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [eax*4 + _AIL_preference]
    mov ebx, dword ptr [esp + 8]
    mov dword ptr [eax*4 + _AIL_preference], ebx
    mov eax, edx
    ret
_AIL_API_install_driver:
    push esi
    push edi
    push ebp
    push 0x28
    call _MEM_alloc_lock
    add esp, 4
    mov ebp, eax
    test eax, eax
    jne ail_at_0485
    {noimm8s} mov ecx, 0xa
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 23980
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    pop ebp
    pop edi
    pop esi
    ret
ail_at_0485:
    add eax, 4
    push eax
    mov ebx, ebp
    push ebx
    lea eax, [ebx + 8]
    push eax
    mov eax, dword ptr [esp + 0x20]
    add eax, 0xf
    shr eax, 4
    push eax
    call _MEM_alloc_DOS
    add esp, 0x10
    test eax, eax
    jne ail_at_04c3
    {noimm8s} mov ecx, 6
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24023
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    push 0x28
    mov eax, ebp
    push eax
    {disp32} jmp ail_at_0537
ail_at_04c3:
    mov eax, ebp
    mov eax, dword ptr [eax + 8]
    mov ebx, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x10]
    call memmove_
    mov eax, ebp
    mov eax, dword ptr [eax + 8]
    mov ecx, ebp
    mov dword ptr [ecx + 0xc], eax
    {noimm8s} mov ebx, 7
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 24048
    call _strnicmp_
    test eax, eax
    jne ail_at_04f7
    mov dword ptr [ecx + 0x10], eax
    jmp ail_at_054c
ail_at_04f7:
    mov eax, dword ptr [ecx + 0xc]
    {noimm8s} mov ebx, 7
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 24056
    call _strnicmp_
    test eax, eax
    je ail_at_0545
    {noimm8s} mov ecx, 5
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24064
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    mov eax, ebp
    mov ecx, dword ptr [eax + 4]
    push ecx
    mov esi, dword ptr [eax]
    push esi
    mov edi, dword ptr [eax + 8]
    push edi
ail_at_052c:
    call _MEM_free_DOS
    add esp, 0xc
    push 0x28
    push ebp
ail_at_0537:
    call _MEM_free_lock
    add esp, 8
    xor eax, eax
    pop ebp
    pop edi
    pop esi
    ret
ail_at_0545:
    {noimm8s} mov dword ptr [ecx + 0x10], 1
ail_at_054c:
    xor ecx, ecx
    jmp ail_at_056e
ail_at_0550:
    mov eax, ecx
    shl eax, 2
    cmp dword ptr [eax + _AIL_driver], 0
    jne ail_at_056d
    mov dword ptr [eax + _AIL_driver], ebp
    mov eax, dword ptr [ebp + 0xc]
    mov word ptr [eax + 0x32], cx
    jmp ail_at_0573
ail_at_056d:
    inc ecx
ail_at_056e:
    cmp ecx, 0x10
    jb ail_at_0550
ail_at_0573:
    cmp ecx, 0x10
    jne ail_at_059a
    {noimm8s} mov ecx, 5
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24085
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    mov edi, dword ptr [ebp + 4]
    push edi
    {disp8} mov eax, dword ptr [ebp]
    push eax
    mov edx, dword ptr [ebp + 8]
    push edx
    jmp ail_at_052c
ail_at_059a:
    mov eax, dword ptr [ebp + 0xc]
    {noimm8s} mov word ptr [eax + 0x30], 0
    {noimm8s} mov dword ptr [ebp + 0x14], 0
    {noimm8s} mov dword ptr [ebp + 0x18], 0xffffffff
    push 0x66
    call _AIL_get_real_vect
    mov ecx, eax
    add esp, 4
    mov eax, dword ptr [ebp + 0xc]
    mov dword ptr [eax + 0x36], ecx
    mov eax, dword ptr [ebp + 0xc]
    mov ax, word ptr [eax + 0x34]
    {noimm8s} and eax, 0xffff
    {disp8} add eax, dword ptr [ebp]
    push eax
    push 0x66
    call _AIL_set_real_vect
    add esp, 8
    {noimm8s} mov dword ptr [ebp + 0x20], 0
    {noimm8s} mov dword ptr [ebp + 0x24], 0
    push 0
    push 0
    {noimm8s} push 0x300
    push ebp
    call _AIL_call_driver
    add esp, 0x10
    mov eax, dword ptr [ebp + 0xc]
    cmp word ptr [eax + 0x2e], 0
    jg ail_at_0610
    {noimm8s} mov dword ptr [ebp + 0x1c], 0xffffffff
    jmp ail_at_0684
ail_at_0610:
    {noimm8s} push OFFSET FLAT:_AIL_driver_server
    call _AIL_register_timer
    add esp, 4
    mov dword ptr [ebp + 0x1c], eax
    cmp eax, -1
    jne ail_at_065a
    {noimm8s} mov ecx, 5
    {noimm8s} mov edi, OFFSET FLAT:_AIL_error
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 24108
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    mov eax, dword ptr [ebp + 0xc]
    mov edx, dword ptr [eax + 0x36]
    push edx
    push 0x66
    call _AIL_set_real_vect
    add esp, 8
    mov ebx, dword ptr [ebp + 4]
    push ebx
    {disp8} mov ecx, dword ptr [ebp]
    push ecx
    mov esi, dword ptr [ebp + 8]
    push esi
    {disp32} jmp ail_at_052c
ail_at_065a:
    push ebp
    push eax
    call _AIL_set_timer_user
    add esp, 8
    mov eax, dword ptr [ebp + 0xc]
    movsx eax, word ptr [eax + 0x2e]
    push eax
    mov edi, dword ptr [ebp + 0x1c]
    push edi
    call _AIL_set_timer_frequency
    add esp, 8
    mov eax, dword ptr [ebp + 0x1c]
    push eax
    call _AIL_start_timer
    add esp, 4
ail_at_0684:
    mov eax, ebp
    pop ebp
    pop edi
    pop esi
    ret
_AIL_API_uninstall_driver:
    push esi
    push edi
    push ebp
    mov esi, dword ptr [esp + 0x10]
    cmp dword ptr [esi + 0x20], 0
    je ail_at_06a1
    mov ebx, dword ptr [esi + 0x24]
    push ebx
    call dword ptr [esi + 0x20]
    add esp, 4
ail_at_06a1:
    mov ecx, dword ptr [esi + 0x1c]
    cmp ecx, -1
    je ail_at_06b2
    push ecx
    call _AIL_release_timer_handle
    add esp, 4
ail_at_06b2:
    cmp dword ptr [esi + 0x14], 0
    je ail_at_06db
    mov eax, dword ptr [esi + 0x18]
    cmp eax, -1
    je ail_at_06c9
    push eax
    call _AIL_restore_USE16_ISR
    add esp, 4
ail_at_06c9:
    push 0
    push 0
    {noimm8s} push 0x306
    push esi
    call _AIL_call_driver
    add esp, 0x10
ail_at_06db:
    mov eax, dword ptr [esi + 0xc]
    mov ebx, dword ptr [eax + 0x36]
    push ebx
    push 0x66
    call _AIL_set_real_vect
    add esp, 8
    mov ecx, dword ptr [esi + 4]
    push ecx
    mov edi, dword ptr [esi]
    push edi
    mov ebp, dword ptr [esi + 8]
    push ebp
    call _MEM_free_DOS
    add esp, 0xc
    push 0x28
    push esi
    call _MEM_free_lock
    add esp, 8
    xor edx, edx
    jmp ail_at_0724
ail_at_070e:
    mov eax, edx
    shl eax, 2
    cmp esi, dword ptr [eax + _AIL_driver]
    jne ail_at_0723
    xor ecx, ecx
    mov dword ptr [eax + _AIL_driver], ecx
ail_at_0723:
    inc edx
ail_at_0724:
    cmp edx, 0x10
    jl ail_at_070e
    pop ebp
    pop edi
    pop esi
    ret
_AIL_API_get_IO_environment:
    push esi
    push edi
    mov esi, dword ptr [esp + 0xc]
    mov eax, dword ptr [esi + 0xc]
    mov ecx, dword ptr [eax + 0x12]
    shr ecx, 0x10
    shl ecx, 4
    mov eax, dword ptr [eax + 0x12]
    {noimm8s} and eax, 0xffff
    add eax, ecx
    je ail_at_079b
    call getenv_
    test eax, eax
    je ail_at_079b
    mov ecx, dword ptr [esi + 0xc]
    add ecx, 0x3a
    {noimm8s} mov ebx, 0x80
    mov edx, eax
    mov eax, ecx
    call strncpy_
    push 0
    push 0
    {noimm8s} push 0x303
    push esi
    call _AIL_call_driver
    add esp, 0x10
    cmp eax, -1
    jne ail_at_0784
    xor eax, eax
    pop edi
    pop esi
    ret
ail_at_0784:
    mov esi, dword ptr [esi + 0xc]
    {noimm8s} mov ecx, 6
    {noimm8s} mov edi, OFFSET FLAT:_flags + 4
    lea esi, [esi + 0x16]
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} mov eax, OFFSET FLAT:_flags + 4
ail_at_079b:
    pop edi
    pop esi
    ret
_AIL_API_startup:
    call AIL_start_
    {noimm8s} push 0xc8
    push 0
    call _AIL_set_preference
    add esp, 8
    push 1
    push 1
    call _AIL_set_preference
    add esp, 8
    {noimm8s} push 0x8000
    push 2
    call _AIL_set_preference
    add esp, 8
    push 0x64
    push 3
    call _AIL_set_preference
    add esp, 8
    push 0x10
    push 4
    call _AIL_set_preference
    add esp, 8
    push 0x64
    push 5
    call _AIL_set_preference
    add esp, 8
    {noimm8s} push 0x28f
    push 6
    call _AIL_set_preference
    add esp, 8
    push 0
    push 7
    call _AIL_set_preference
    add esp, 8
    push 0
    push 8
    call _AIL_set_preference
    add esp, 8
    push 1
    push 9
    call _AIL_set_preference
    add esp, 8
    push 0x78
    push 0xa
    call _AIL_set_preference
    add esp, 8
    push 8
    push 0xb
    call _AIL_set_preference
    add esp, 8
    push 0x7f
    push 0xc
    call _AIL_set_preference
    add esp, 8
    push 1
    push 0xd
    call _AIL_set_preference
    add esp, 8
    push 0
    push 0xe
    call _AIL_set_preference
    add esp, 8
    push 2
    push 0xf
    call _AIL_set_preference
    add esp, 8
    push 1
    push 0x10
    call _AIL_set_preference
    add esp, 8
    push 1
    push 0x11
    call _AIL_set_preference
    add esp, 8
    xor eax, eax
    jmp ail_at_0892
ail_at_0888:
    xor ebx, ebx
    mov dword ptr [eax*4 + _AIL_driver], ebx
    inc eax
ail_at_0892:
    cmp eax, 0x10
    jl ail_at_0888
    xor ah, ah
    mov byte ptr [_AIL_error], ah
    {disp32} jmp _AILA_startup
_AIL_API_shutdown:
    push esi
    {noimm8s} mov esi, 0xf
    jmp ail_at_08c1
ail_at_08ac:
    mov eax, dword ptr [esi*4 + _AIL_driver]
    test eax, eax
    je ail_at_08c0
    push eax
    call _AIL_uninstall_driver
    add esp, 4
ail_at_08c0:
    dec esi
ail_at_08c1:
    test esi, esi
    jge ail_at_08ac
    call _AIL_release_all_timers
    call _AILA_shutdown
    pop esi
    ret
AIL_end_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    je ail_at_0954
    {noimm8s} push OFFSET FLAT:AIL_end_
    {noimm8s} push OFFSET FLAT:AIL_start_
    call _VMM_unlock_range
    add esp, 8
    push 0x40
    {noimm8s} push OFFSET FLAT:_AIL_driver
    call _VMM_unlock
    add esp, 8
    push 0x48
    {noimm8s} push OFFSET FLAT:_AIL_preference
    call _VMM_unlock
    add esp, 8
    {noimm8s} push 0x100
    {noimm8s} push OFFSET FLAT:_AIL_error
    call _VMM_unlock
    add esp, 8
    push 0x18
    {noimm8s} push OFFSET FLAT:_AIL_last_IO_attempt
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_entry
    call _VMM_unlock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_flags
    call _VMM_unlock
    add esp, 8
    xor ebx, ebx
    mov dword ptr [_locked], ebx
ail_at_0954:
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
