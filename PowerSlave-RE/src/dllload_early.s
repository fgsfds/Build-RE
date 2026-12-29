# Reconstructed dllload.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
dll_size_lx_signature_buffer_init:
    .asciz "  "
    .zero 1
dll_load_lx_signature_buffer_init:
    .asciz "  "
    .zero 1
_DLL_read:
    push esi
    push edi
    push ebp
    mov ecx, dword ptr [esp + 0x10]
    mov eax, dword ptr [esp + 0x14]
    mov ebp, dword ptr [esp + 0x1c]
    mov edi, dword ptr [esp + 0x20]
    lea esi, [eax + edi]
    test byte ptr [esp + 0x18], 1
    je dllload_at_002b
    lea edx, [ecx + eax]
    mov ebx, edi
    mov eax, ebp
    call memcpy_
    jmp dllload_at_0041
dllload_at_002b:
    xor ebx, ebx
    mov edx, eax
    mov eax, ecx
    call _lseek_
    mov ebx, edi
    mov edx, ebp
    mov eax, ecx
    call read_
dllload_at_0041:
    mov eax, esi
    pop ebp
    pop edi
    pop esi
    ret
_MEM_use_malloc:
    mov eax, dword ptr [_MEM_alloc]
    mov edx, dword ptr [esp + 4]
    mov dword ptr [_MEM_alloc], edx
    ret
_MEM_use_free:
    mov eax, dword ptr [_MEM_free]
    mov edx, dword ptr [esp + 4]
    mov dword ptr [_MEM_free], edx
    ret
_MEM_alloc_lock:
    push esi
    mov edx, dword ptr [esp + 8]
    mov eax, edx
    call dword ptr [_MEM_alloc]
    mov esi, eax
    test eax, eax
    je dllload_at_0084
    push edx
    push eax
    call _VMM_lock
    add esp, 8
dllload_at_0084:
    mov eax, esi
    pop esi
    ret
_MEM_free_lock:
    push esi
    mov esi, dword ptr [esp + 8]
    test esi, esi
    je dllload_at_00a7
    mov edx, dword ptr [esp + 0xc]
    push edx
    push esi
    call _VMM_unlock
    add esp, 8
    mov eax, esi
    call dword ptr [_MEM_free]
dllload_at_00a7:
    pop esi
    ret
_MEM_alloc_DOS:
    push esi
    sub esp, 0x38
    mov ecx, dword ptr [esp + 0x48]
    {noimm8s} mov dword ptr [esp], 0x100
    mov eax, dword ptr [esp + 0x40]
    mov dword ptr [esp + 4], eax
    lea ebx, [esp + 0x1c]
    mov edx, esp
    {noimm8s} mov eax, 0x31
    call int386_
    cmp dword ptr [esp + 0x34], 0
    je dllload_at_00db
    xor esi, esi
    jmp dllload_at_010a
dllload_at_00db:
    mov eax, dword ptr [esp + 0x1c]
    shl eax, 0x10
    mov dword ptr [ecx], eax
    mov eax, dword ptr [esp + 0x1c]
    {noimm8s} and eax, 0xffff
    shl eax, 4
    mov edx, dword ptr [esp + 0x44]
    mov dword ptr [edx], eax
    mov eax, dword ptr [esp + 0x28]
    {noimm8s} and eax, 0xffff
    mov edx, dword ptr [esp + 0x4c]
    mov dword ptr [edx], eax
    {noimm8s} mov esi, 1
dllload_at_010a:
    test esi, esi
    je dllload_at_0127
    mov eax, dword ptr [ecx]
    shr eax, 0xc
    mov edx, dword ptr [esp + 0x40]
    shl edx, 4
    add edx, eax
    dec edx
    push edx
    push eax
    call _VMM_lock_range
    add esp, 8
dllload_at_0127:
    mov eax, esi
    add esp, 0x38
    pop esi
    ret
_MEM_free_DOS:
    sub esp, 0x38
    {noimm8s} mov dword ptr [esp], 0x101
    mov edx, dword ptr [esp + 0x44]
    {noimm8s} and edx, 0xffff
    mov dword ptr [esp + 0xc], edx
    lea ebx, [esp + 0x1c]
    mov edx, esp
    {noimm8s} mov eax, 0x31
    call int386_
    add esp, 0x38
    ret
_VMM_lock_range:
    sub esp, 0x38
    mov edx, dword ptr [esp + 0x3c]
    mov ebx, dword ptr [esp + 0x40]
    cmp edx, ebx
    jae dllload_at_016d
    mov eax, edx
    jmp dllload_at_016f
dllload_at_016d:
    mov eax, ebx
dllload_at_016f:
    jae dllload_at_0173
    mov edx, ebx
dllload_at_0173:
    sub edx, eax
    inc edx
    {noimm8s} mov dword ptr [esp], 0x600
dllload_at_017d:
    mov ebx, eax
    shr ebx, 0x10
    mov dword ptr [esp + 4], ebx
    {noimm8s} and eax, 0xffff
    mov dword ptr [esp + 8], eax
    mov eax, edx
    shr eax, 0x10
    mov dword ptr [esp + 0x10], eax
    {noimm8s} and edx, 0xffff
    mov dword ptr [esp + 0x14], edx
    lea ebx, [esp + 0x1c]
    mov edx, esp
    {noimm8s} mov eax, 0x31
    call int386_
    cmp dword ptr [esp + 0x34], 0
    sete al
    {noimm8s} and eax, 0xff
    add esp, 0x38
    ret
_VMM_unlock_range:
    sub esp, 0x38
    mov edx, dword ptr [esp + 0x3c]
    mov ebx, dword ptr [esp + 0x40]
    cmp edx, ebx
    jae dllload_at_01d6
    mov eax, edx
    jmp dllload_at_01d8
dllload_at_01d6:
    mov eax, ebx
dllload_at_01d8:
    jae dllload_at_01dc
    mov edx, ebx
dllload_at_01dc:
    sub edx, eax
    inc edx
    {noimm8s} mov dword ptr [esp], 0x601
    jmp dllload_at_017d
_VMM_lock:
    mov eax, dword ptr [esp + 4]
    add eax, dword ptr [esp + 8]
    push eax
    mov ebx, dword ptr [esp + 8]
    push ebx
    call _VMM_lock_range
    add esp, 8
    ret
_VMM_unlock:
    mov eax, dword ptr [esp + 4]
    add eax, dword ptr [esp + 8]
    push eax
    mov ebx, dword ptr [esp + 8]
    push ebx
    call _VMM_unlock_range
    add esp, 8
    ret
_DLL_size:
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0xcc
    mov eax, dword ptr [dll_size_lx_signature_buffer_init]
    mov dword ptr [esp + 0xc8], eax
    xor edi, edi
    test byte ptr [esp + 0xe0], 1
    je dllload_at_0240
    mov ebp, dword ptr [esp + 0xdc]
    jmp dllload_at_0263
dllload_at_0240:
    {noimm8s} push 0x200
    mov edx, dword ptr [esp + 0xe0]
    push edx
    call open_
    add esp, 8
    mov ebp, eax
    cmp eax, -1
    jne dllload_at_0263
dllload_at_025c:
    xor eax, eax
    {disp32} jmp dllload_at_033b
dllload_at_0263:
    push 4
    lea eax, [esp + 0xc8]
    push eax
    mov ebx, dword ptr [esp + 0xe8]
    push ebx
    push 0x3c
    push ebp
    call _DLL_read
    add esp, 0x14
    push 2
    lea eax, [esp + 0xcc]
    push eax
    mov ecx, dword ptr [esp + 0xe8]
    push ecx
    mov esi, dword ptr [esp + 0xd0]
    push esi
    push ebp
    call _DLL_read
    add esp, 0x14
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 25180
    lea eax, [esp + 0xc8]
    call strcmp_
    test eax, eax
    je dllload_at_02c1
    mov eax, ebp
    call close_
    jmp dllload_at_025c
dllload_at_02c1:
    {noimm8s} push 0xac
    lea eax, [esp + 4]
    push eax
    mov eax, dword ptr [esp + 0xe8]
    push eax
    mov edx, dword ptr [esp + 0xd0]
    push edx
    push ebp
    call _DLL_read
    add esp, 0x14
    mov eax, dword ptr [esp + 0xc4]
    add eax, dword ptr [esp + 0x40]
    xor esi, esi
    jmp dllload_at_0317
dllload_at_02f3:
    push 0x18
    lea edx, [esp + 0xb0]
    push edx
    mov edx, dword ptr [esp + 0xe8]
    push edx
    push eax
    push ebp
    call _DLL_read
    add esp, 0x14
    add edi, dword ptr [esp + 0xac]
    inc esi
dllload_at_0317:
    cmp esi, dword ptr [esp + 0x44]
    jb dllload_at_02f3
    test byte ptr [esp + 0xe0], 1
    jne dllload_at_032e
    mov eax, ebp
    call close_
dllload_at_032e:
    mov edx, dword ptr [esp + 0x44]
    mov eax, edx
    shl eax, 4
    sub eax, edx
    add eax, edi
dllload_at_033b:
    {noimm8s} add esp, 0xcc
    pop ebp
    pop edi
    pop esi
    ret
_DLL_load:
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x2c0
    mov edx, dword ptr [esp + 0x2d0]
    mov eax, dword ptr [dll_load_lx_signature_buffer_init]
    mov dword ptr [esp + 0x290], eax
    xor ebx, ebx
    mov dword ptr [esp + 0x2a4], ebx
    test byte ptr [esp + 0x2d4], 1
    je dllload_at_0378
    mov esi, edx
    jmp dllload_at_0391
dllload_at_0378:
    {noimm8s} push 0x200
    push edx
    call open_
    add esp, 8
    mov esi, eax
    cmp eax, -1
    {disp32} je dllload_at_0441
dllload_at_0391:
    mov ecx, dword ptr [esp + 0x2d4]
    push ecx
    push edx
    call _DLL_size
    add esp, 8
    mov ebx, eax
    mov dl, byte ptr [esp + 0x2d4]
    test dl, 4
    je dllload_at_03c6
    call dword ptr [_MEM_alloc]
    mov dword ptr [esp + 0x2d8], eax
    test eax, eax
    jne dllload_at_03c6
    test dl, 1
    jmp dllload_at_0438
dllload_at_03c6:
    xor edx, edx
    mov eax, dword ptr [esp + 0x2d8]
    call memset_
    mov eax, dword ptr [esp + 0x2d8]
    mov dword ptr [esp + 0x298], eax
    push 4
    lea eax, [esp + 0x288]
    push eax
    mov edi, dword ptr [esp + 0x2dc]
    push edi
    push 0x3c
    push esi
    call _DLL_read
    add esp, 0x14
    push 2
    lea eax, [esp + 0x294]
    push eax
    push edi
    mov eax, dword ptr [esp + 0x290]
    push eax
    push esi
    call _DLL_read
    add esp, 0x14
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 25180
    lea eax, [esp + 0x290]
    call strcmp_
    test eax, eax
    je dllload_at_0448
dllload_at_0430:
    test byte ptr [esp + 0x2d4], 1
dllload_at_0438:
    jne dllload_at_0441
    mov eax, esi
    call close_
dllload_at_0441:
    xor eax, eax
    {disp32} jmp dllload_at_07c3
dllload_at_0448:
    {noimm8s} push 0xac
    lea eax, [esp + 0x194]
    push eax
    push edi
    mov ebx, dword ptr [esp + 0x290]
    push ebx
    push esi
    call _DLL_read
    add esp, 0x14
    mov ecx, dword ptr [esp + 0x284]
    add ecx, dword ptr [esp + 0x1d0]
    xor edi, edi
    {disp32} jmp dllload_at_05d7
dllload_at_047c:
    push 0x18
    lea eax, [esp + 0x268]
    push eax
    mov ebx, dword ptr [esp + 0x2dc]
    push ebx
    push ecx
    push esi
    call _DLL_read
    add esp, 0x14
    mov dword ptr [esp + 0x29c], eax
    mov ecx, dword ptr [esp + 0x284]
    add ecx, dword ptr [esp + 0x1d8]
    xor ebp, ebp
    {disp32} jmp dllload_at_05c2
dllload_at_04b4:
    push 8
    lea eax, [esp + 0x280]
    push eax
    mov edx, dword ptr [esp + 0x2dc]
    push edx
    push ecx
    push esi
    call _DLL_read
    add esp, 0x14
    mov ecx, eax
    test ebp, ebp
    jne dllload_at_051b
    mov bh, byte ptr [esp + 0x26c]
    test bh, 2
    je dllload_at_050d
    test bh, 1
    je dllload_at_050d
    test byte ptr [esp + 0x298], 0xf
    je dllload_at_050d
    test edi, edi
    je dllload_at_050d
    mov eax, dword ptr [esp + 0x2d8]
    and eax, 0xf
    {noimm8s} mov edx, 0x10
    sub edx, eax
    add dword ptr [esp + 0x298], edx
dllload_at_050d:
    mov edx, dword ptr [esp + 0x298]
    mov dword ptr [esp + edi*4 + 0x240], edx
dllload_at_051b:
    mov eax, dword ptr [esp + 0x2a4]
    mov edx, dword ptr [esp + 0x298]
    mov dword ptr [esp + eax*4], edx
    mov dword ptr [esp + 0x294], ecx
    lea ecx, [eax + 1]
    mov dword ptr [esp + 0x2a4], ecx
    mov ebx, dword ptr [esp + edi*4 + 0x240]
    mov eax, edx
    sub eax, ebx
    mov edx, dword ptr [esp + 0x264]
    sub edx, eax
    mov eax, edx
    xor ecx, ecx
    mov cx, word ptr [esp + 0x280]
    cmp edx, ecx
    jae dllload_at_056a
    mov dword ptr [esp + 0x2a8], edx
    jmp dllload_at_0571
dllload_at_056a:
    mov dword ptr [esp + 0x2a8], ecx
dllload_at_0571:
    mov cl, byte ptr [esp + 0x1bc]
    mov eax, dword ptr [esp + 0x27c]
    shl eax, cl
    mov ecx, eax
    add ecx, dword ptr [esp + 0x210]
    mov edx, dword ptr [esp + 0x2a8]
    push edx
    mov ebx, dword ptr [esp + 0x29c]
    push ebx
    mov eax, dword ptr [esp + 0x2dc]
    push eax
    push ecx
    push esi
    call _DLL_read
    add esp, 0x14
    mov eax, dword ptr [esp + 0x2a8]
    add dword ptr [esp + 0x298], eax
    mov ecx, dword ptr [esp + 0x294]
    inc ebp
dllload_at_05c2:
    cmp ebp, dword ptr [esp + 0x274]
    {disp32} jb dllload_at_04b4
    mov ecx, dword ptr [esp + 0x29c]
    inc edi
dllload_at_05d7:
    cmp edi, dword ptr [esp + 0x1d4]
    {disp32} jb dllload_at_047c
    mov ecx, dword ptr [esp + 0x284]
    add ecx, dword ptr [esp + 0x1f8]
    push 4
    lea eax, [esp + 0x290]
    push eax
    mov edx, dword ptr [esp + 0x2dc]
    push edx
    push ecx
    push esi
    call _DLL_read
    add esp, 0x14
    mov ecx, eax
    xor edi, edi
    {disp32} jmp dllload_at_079e
dllload_at_0617:
    push 4
    lea eax, [esp + 0x28c]
    push eax
    mov ebp, dword ptr [esp + 0x2dc]
    push ebp
    push ecx
    push esi
    call _DLL_read
    mov edx, eax
    add esp, 0x14
    mov ecx, eax
    mov eax, dword ptr [esp + 0x28c]
    cmp eax, dword ptr [esp + 0x288]
    {disp32} je dllload_at_078f
    mov dword ptr [esp + 0x2a0], edx
    mov ebp, dword ptr [esp + 0x284]
    lea ecx, [eax + ebp]
    add ecx, dword ptr [esp + 0x1fc]
dllload_at_0663:
    push 1
    lea eax, [esp + 0x2b8]
    push eax
    mov edx, dword ptr [esp + 0x2dc]
    push edx
    push ecx
    push esi
    call _DLL_read
    add esp, 0x14
    push 1
    lea edx, [esp + 0x2c0]
    push edx
    mov ebx, dword ptr [esp + 0x2dc]
    push ebx
    push eax
    push esi
    call _DLL_read
    add esp, 0x14
    mov ecx, eax
    mov al, byte ptr [esp + 0x2b4]
    and al, 7
    {noimm8s} and eax, 0xff
    {disp32} je dllload_at_0430
    mov al, byte ptr [esp + 0x2bc]
    and al, 4
    {noimm8s} and eax, 0xff
    je dllload_at_06d5
    mov al, byte ptr [esp + 0x2bc]
    and al, 0x20
    {noimm8s} and eax, 0xff
    {disp32} je dllload_at_0430
dllload_at_06d5:
    mov al, byte ptr [esp + 0x2b4]
    and al, 0x20
    {noimm8s} and eax, 0xff
    {disp32} jne dllload_at_0430
    push 2
    lea eax, [esp + 0x2b0]
    push eax
    mov ebp, dword ptr [esp + 0x2dc]
    push ebp
    push ecx
    push esi
    call _DLL_read
    add esp, 0x14
    push 1
    lea ecx, [esp + 0x2bc]
    push ecx
    push ebp
    push eax
    push esi
    call _DLL_read
    add esp, 0x14
    push 2
    lea edx, [esp + 0x2b4]
    push edx
    push ebp
    push eax
    push esi
    call _DLL_read
    add esp, 0x14
    mov ecx, eax
    xor eax, eax
    mov ax, word ptr [esp + 0x2ac]
    cmp eax, dword ptr [esp + 0x1b8]
    ja dllload_at_076b
    xor edx, edx
    mov dx, ax
    mov eax, dword ptr [esp + edi*4]
    add eax, edx
    movzx ebp, byte ptr [esp + 0x2b8]
    xor edx, edx
    mov dx, word ptr [esp + 0x2b0]
    mov ebp, dword ptr [esp + ebp*4 + 0x23c]
    add ebp, edx
    mov dword ptr [eax], ebp
dllload_at_076b:
    mov eax, dword ptr [esp + 0x288]
    add eax, dword ptr [esp + 0x284]
    add eax, dword ptr [esp + 0x1fc]
    cmp ecx, eax
    {disp32} jb dllload_at_0663
    mov ecx, dword ptr [esp + 0x2a0]
dllload_at_078f:
    mov eax, dword ptr [esp + 0x288]
    mov dword ptr [esp + 0x28c], eax
    inc edi
dllload_at_079e:
    cmp edi, dword ptr [esp + 0x1a4]
    {disp32} jb dllload_at_0617
    test byte ptr [esp + 0x2d4], 1
    jne dllload_at_07bc
    mov eax, esi
    call close_
dllload_at_07bc:
    mov eax, dword ptr [esp + 0x2d8]
dllload_at_07c3:
    {noimm8s} add esp, 0x2c0
    pop ebp
    pop edi
    pop esi
    ret
_FILE_error:
    mov eax, dword ptr [_disk_err]
    ret
_FILE_size:
    xor edx, edx
    mov dword ptr [_disk_err], edx
    {noimm8s} push 0x200
    mov ebx, dword ptr [esp + 8]
    push ebx
    call open_
    add esp, 8
    mov edx, eax
    cmp eax, -1
    jne dllload_at_07ff
    {noimm8s} mov dword ptr [_disk_err], 3
    ret
dllload_at_07ff:
    call filelength_
    mov ebx, eax
    cmp eax, -1
    jne dllload_at_0815
    {noimm8s} mov dword ptr [_disk_err], 5
dllload_at_0815:
    mov eax, edx
    call close_
    mov eax, ebx
    ret
_FILE_read:
    push esi
    push edi
    xor edx, edx
    mov dword ptr [_disk_err], edx
    mov ebx, dword ptr [esp + 0xc]
    push ebx
    call _FILE_size
    add esp, 4
    mov edi, eax
    cmp eax, -1
    jne dllload_at_084c
dllload_at_083d:
    {noimm8s} mov dword ptr [_disk_err], 3
dllload_at_0847:
    xor eax, eax
    pop edi
    pop esi
    ret
dllload_at_084c:
    mov ecx, dword ptr [esp + 0x10]
    test ecx, ecx
    jne dllload_at_085c
    call dword ptr [_MEM_alloc]
    mov ecx, eax
dllload_at_085c:
    test ecx, ecx
    jne dllload_at_086c
    {noimm8s} mov dword ptr [_disk_err], 2
    jmp dllload_at_0847
dllload_at_086c:
    {noimm8s} push 0x200
    mov esi, dword ptr [esp + 0x10]
    push esi
    call open_
    mov esi, eax
    add esp, 8
    cmp eax, -1
    jne dllload_at_088f
    mov eax, ecx
    call dword ptr [_MEM_free]
    jmp dllload_at_083d
dllload_at_088f:
    mov ebx, edi
    mov edx, ecx
    call read_
    cmp eax, edi
    je dllload_at_08b0
    mov eax, ecx
    call dword ptr [_MEM_free]
    {noimm8s} mov dword ptr [_disk_err], 5
    jmp dllload_at_0847
dllload_at_08b0:
    mov eax, esi
    call close_
    mov eax, ecx
    pop edi
    pop esi
    ret
_FILE_write:
    xor edx, edx
    mov dword ptr [_disk_err], edx
    {noimm8s} push 0x180
    {noimm8s} push 0x262
    mov ebx, dword ptr [esp + 0xc]
    push ebx
    call open_
    mov ecx, eax
    add esp, 0xc
    cmp eax, -1
    jne dllload_at_08ef
dllload_at_08e2:
    {noimm8s} mov dword ptr [_disk_err], 4
    xor eax, eax
    ret
dllload_at_08ef:
    mov ebx, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 8]
    call write_
    cmp eax, -1
    je dllload_at_08e2
    cmp eax, dword ptr [esp + 0xc]
    je dllload_at_0914
    {noimm8s} mov dword ptr [_disk_err], 6
    xor eax, eax
    ret
dllload_at_0914:
    mov eax, ecx
    call close_
    {noimm8s} mov eax, 1
    ret
_FILE_append:
    xor edx, edx
    mov dword ptr [_disk_err], edx
    {noimm8s} push 0x212
    mov ebx, dword ptr [esp + 8]
    push ebx
    call open_
    mov ecx, eax
    add esp, 8
    cmp eax, -1
    jne dllload_at_094f
    {noimm8s} mov dword ptr [_disk_err], 3
    xor eax, eax
    ret
dllload_at_094f:
    mov ebx, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 8]
    call write_
    cmp eax, -1
    jne dllload_at_096e
    {noimm8s} mov dword ptr [_disk_err], 4
    xor eax, eax
    ret
dllload_at_096e:
    cmp eax, dword ptr [esp + 0xc]
    je dllload_at_0981
    {noimm8s} mov dword ptr [_disk_err], 6
    xor eax, eax
    ret
dllload_at_0981:
    mov eax, ecx
    call close_
    {noimm8s} mov eax, 1
    ret
    # Regenerate zero-filled link alignment to the next 4-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
ps_module_end:
