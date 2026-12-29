__sys_init_387_emulator:
runtime_init:
    push es
    push ecx
    push ebx
    push edx
    fninit
    push eax
    fnstcw word ptr [esp]
    pop eax
    cmp ah, 3
    je short check_init_request
    inc ebp

check_init_request:
    or ebp, ebp
    je short reset_fpu
    call install_fpu_handler

reset_fpu:
    wait
    fninit
    fldcw word ptr [__8087cw]
    fldz
    fldz
    fldz
    fldz
    pop edx
    pop ebx
    pop ecx
    pop es
    ret

install_fpu_handler:
    mov byte ptr [__8087], 3
    mov byte ptr [fpu_handler_installed], 1
    o16 smsw word ptr [saved_msw_bits]
    and word ptr [saved_msw_bits], 6
    sub esp, 8
    sidt [esp]
    mov ebx, dword ptr [esp + 2]
    add ebx, 38h
    add esp, 8
    cmp byte ptr [__X32VM], 0
    je short check_native_dos
    call build_interrupt_gate
    o16 mov es, [__x386_zero_base_selector]
    mov dword ptr es:[ebx], edx
    mov dword ptr es:[ebx + 4], ecx
    call enable_extender_emulation
    jmp short return_from_install

check_native_dos:
    cmp byte ptr [__Extender], 0
    jne short check_extender_type_9
    mov ax, 2507h
    push ds
    mov cx, cs
    mov ds, cx
    lea edx, [__int7]
    int 21h
    pop ds
    mov al, 4
    mov ah, 0f3h
    int 21h
    jmp short return_from_install

check_extender_type_9:
    cmp byte ptr [__Extender], 9
    jne short check_extender_type_1
    call build_interrupt_gate
    mov dword ptr [ebx], edx
    mov dword ptr [ebx + 4], ecx
    mov eax, 0e02h
    mov ebx, 4
    mov ecx, dword ptr [__GDAptr]
    call dword ptr [ecx + 30h]
    jmp short return_from_install

check_extender_type_1:
    cmp byte ptr [__Extender], 1
    jne short install_default_emulator
    mov dx, word ptr [__D16Infoseg]
    sub eax, eax
    call __hook387
    jmp short return_from_install

install_default_emulator:
    sub dx, dx
    sub eax, eax
    call __hook387
    cmp al, 1
    je short return_from_install
    call install_extender_vector

return_from_install:
    ret

build_interrupt_gate:
    lea ecx, [__int7]
    mov dx, cs
    shl edx, 10h
    mov dx, cx
    load_gate_selector
    and cl, 3
    shl cx, 0dh
    or ch, 8eh
    ret

install_extender_vector:
    mov cl, 7
    mov ax, 2502h
    int 21h
    mov dword ptr [saved_vector_offset], ebx
    o16 mov [saved_vector_selector], es
    cmp byte ptr [__Extender], 3
    mov cl, 7
    mov ax, 2504h
    push ds
    push cs
    pop ds
    jl short install_legacy_vector
    lea edx, [__int7_pl3]
    int 21h
    pop ds
    call enable_extender_emulation
    jmp short return_from_vector_install

install_legacy_vector:
    lea edx, [__int7]
    int 21h
    pop ds
    mov ecx, cr0
    or ecx, 4
    and ecx, 0fffffffdh
    mov cr0, ecx

return_from_vector_install:
    ret

enable_extender_emulation:
    xor ebx, ebx
    lea edx, [extender_config]
    mov ax, 2535h
    int 21h
    or dword ptr [extender_config], 4
    and dword ptr [extender_config], 0fffffffdh
    inc ebx
    int 21h
    ret

__sys_fini_387_emulator:
runtime_fini:
    cmp byte ptr [fpu_handler_installed], 1
    je short restore_handler
    ret

restore_handler:
    push ecx
    push ebx
    push edx
    mov al, byte ptr [__Extender]
    cmp byte ptr [__X32VM], 0
    je short check_restore_type_9
    call restore_extender_emulation
    jmp short clear_installed_flag

check_restore_type_9:
    cmp al, 9
    jne short check_restore_native_dos
    mov eax, 0e02h
    mov ebx, 0
    mov ecx, dword ptr [__GDAptr]
    call dword ptr [ecx + 30h]
    jmp short clear_installed_flag

check_restore_native_dos:
    cmp al, 0
    jne short check_restore_type_1
    mov ax, word ptr [saved_msw_bits]
    mov ah, 0f3h
    int 21h
    jmp short clear_installed_flag

check_restore_type_1:
    cmp al, 1
    jne short remove_default_emulator
    mov dx, word ptr [__D16Infoseg]
    sub eax, eax
    call __unhook387
    jmp short clear_installed_flag

remove_default_emulator:
    sub edx, edx
    call __unhook387
    cmp al, 1
    je short clear_installed_flag
    call restore_extender_vector

clear_installed_flag:
    mov byte ptr [fpu_handler_installed], 0
    pop edx
    pop ebx
    pop ecx
    ret

restore_extender_vector:
    mov cl, 7
    mov ax, 2504h
    mov edx, dword ptr [saved_vector_offset]
    push ds
    o16 mov ds, [saved_vector_selector]
    int 21h
    pop ds
    cmp byte ptr [__Extender], 3
    jl short restore_cr0
    call restore_extender_emulation
    jmp short return_from_vector_restore

restore_cr0:
    mov ecx, cr0
    and ecx, 0fffffff9h
    mov dx, word ptr [saved_msw_bits]
    or cx, dx
    mov cr0, ecx

return_from_vector_restore:
    ret

restore_extender_emulation:
    xor ebx, ebx
    lea edx, [extender_config]
    mov ax, 2535h
    int 21h
    xor ecx, ecx
    mov cx, word ptr [saved_msw_bits]
    mov dword ptr [extender_config], ecx
    inc ebx
    int 21h
    ret
