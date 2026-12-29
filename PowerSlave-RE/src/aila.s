# Reconstructed aila.asm module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_AIL_API_lock:
    push ebx
    push esi
    push edi
    inc dword ptr [_locked + 442]
    pop edi
    pop esi
    pop ebx
    ret
_AIL_API_unlock:
    push ebx
    push esi
    push edi
    dec dword ptr [_locked + 442]
    pop edi
    pop esi
    pop ebx
    ret
_API_timer:
    cmp dword ptr cs:[_locked + 438], 0
    {disp32} ja aila_at_0139
    pushad
    push ds
    push es
    push fs
    push gs
    {load} mov ebp, esp
    cld
    # Keep operand-size prefix before segment override; CPU operation: mov ds, word ptr cs:[_locked + 446]
    data16
    mov ds, word ptr cs:[_locked + 446]
    # Keep operand-size prefix before segment override; CPU operation: mov es, word ptr cs:[_locked + 446]
    data16
    mov es, word ptr cs:[_locked + 446]
    inc dword ptr [_locked + 438]
    mov word ptr [_locked + 3020], ss
    mov dword ptr [_locked + 3024], esp
    mov ax, ds
    data16
    mov ss, ax
    {noimm8s} mov esp, OFFSET FLAT:_locked + 3020
    mov edx, dword ptr [_locked + 434]
    {noimm8s} mov edi, 0
aila_at_006a:
    cmp dword ptr [edi + _locked + 100], 2
    jne aila_at_0095
    mov eax, dword ptr [edi + _locked + 164]
    {load} add eax, edx
    cmp eax, dword ptr [edi + _locked + 228]
    jb aila_at_008f
    sub eax, dword ptr [edi + _locked + 228]
    inc dword ptr [edi + _locked + 292]
aila_at_008f:
    mov dword ptr [edi + _locked + 164], eax
aila_at_0095:
    add edi, 4
    cmp edi, 0x40
    jb aila_at_006a
    mov al, 0x20
    out 0x20, al
    sti
    cmp dword ptr [_locked + 442], 0
    jg aila_at_00da
    {noimm8s} mov edi, 0
aila_at_00b0:
    cmp dword ptr [edi + _locked + 292], 0
    je aila_at_00d2
    dec dword ptr [edi + _locked + 292]
    {load} mov esi, esp
    mov eax, dword ptr [edi + _locked + 356]
    push eax
    call dword ptr [edi + _locked + 36]
    {load} mov esp, esi
    jmp aila_at_00b0
aila_at_00d2:
    add edi, 4
    cmp edi, 0x3c
    jb aila_at_00b0
aila_at_00da:
    cmp dword ptr [_locked + 352], 0
    je aila_at_011d
    dec dword ptr [_locked + 352]
    dec dword ptr [_locked + 438]
    mov ss, word ptr [_locked + 3020]
    mov esp, dword ptr [_locked + 3024]
    mov ecx, dword ptr [_locked + 420]
    movzx eax, word ptr [_locked + 424]
    {load} mov esp, ebp
    xchg dword ptr [ebp + 0x28], ecx
    xchg dword ptr [ebp + 0x2c], eax
    pop gs
    pop fs
    pop es
    pop ds
    pop edi
    pop esi
    pop ebp
    pop ebx
    pop ebx
    pop edx
    retf
aila_at_011d:
    dec dword ptr [_locked + 438]
    mov ss, word ptr [_locked + 3020]
    mov esp, dword ptr [_locked + 3024]
    {load} mov esp, ebp
    pop gs
    pop fs
    pop es
    pop ds
    popad
    iretd
aila_at_0139:
    push eax
    mov al, 0x20
    out 0x20, al
    pop eax
    iretd
_set_PIT_divisor:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    pushfd
    cli
    mov al, 0x36
    out 0x43, al
    mov eax, dword ptr [ebp + 8]
    mov dword ptr [_locked + 430], eax
    jmp aila_at_0156
aila_at_0156:
    out 0x40, al
    {load} mov al, ah
    jmp aila_at_015c
aila_at_015c:
    out 0x40, al
    push ebp
    {load} mov ebp, esp
    test byte ptr [ebp + 5], 2
    cli
    je aila_at_0169
    sti
aila_at_0169:
    pop ebp
    popfd
    pop edi
    pop esi
    pop ebx
    leave
    ret
_set_PIT_period:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    {noimm8s} mov eax, 0
    {noimm8s} cmp dword ptr [ebp + 8], 0xd68d
    jae aila_at_0195
    mov eax, dword ptr [ebp + 8]
    {noimm8s} mov ebx, 0x20bc
    {noimm8s} mov ecx, 0x2710
    mul ecx
    div ebx
aila_at_0195:
    push eax
    call _set_PIT_divisor
    add esp, 4
    pop edi
    pop esi
    pop ebx
    leave
    ret
_program_timers:
    push ebx
    push esi
    push edi
    push es
    call _AIL_lock
    push ds
    pop es
    cld
    {noimm8s} mov ecx, 0xffffffff
    {noimm8s} mov edi, 0
aila_at_01b9:
    cmp dword ptr [edi + _locked + 100], 0
    je aila_at_01ce
    mov eax, dword ptr [edi + _locked + 228]
    {load} cmp eax, ecx
    jae aila_at_01ce
    {load} mov ecx, eax
aila_at_01ce:
    add edi, 4
    cmp edi, 0x40
    jb aila_at_01b9
    cmp ecx, dword ptr [_locked + 434]
    je aila_at_01fe
    mov dword ptr [_locked + 434], ecx
    push ecx
    call _set_PIT_period
    add esp, 4
    {noimm8s} mov eax, 0
    {noimm8s} mov edi, OFFSET FLAT:_locked + 164
    {noimm8s} mov ecx, 0x10
    rep stosd dword ptr es:[edi], eax
aila_at_01fe:
    call _AIL_unlock
    pop es
    pop edi
    pop esi
    pop ebx
    ret
_AILA_startup:
    push ebx
    push esi
    push edi
    push es
    pushfd
    cli
    push ds
    pop es
    cld
    data16 mov word ptr [_locked + 446], ds
    data16
    mov es, word ptr [_locked + 446]
    call _AILA_VMM_lock
    {noimm8s} mov dword ptr [_locked + 438], 0
    {noimm8s} mov dword ptr [_locked + 442], 0
    {noimm8s} mov dword ptr [_locked + 434], 0xffffffff
    {noimm8s} mov dword ptr [_locked + 448], 0xffffffff
    {noimm8s} mov eax, 0
    {noimm8s} mov edi, OFFSET FLAT:_locked + 100
    {noimm8s} mov ecx, 0x10
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov edi, OFFSET FLAT:_locked + 164
    {noimm8s} mov ecx, 0x10
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov edi, OFFSET FLAT:_locked + 228
    {noimm8s} mov ecx, 0x10
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov edi, OFFSET FLAT:_locked + 292
    {noimm8s} mov ecx, 0x10
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov eax, 8
    push eax
    {load} mov ebx, eax
    {noimm8s} mov eax, 0x200
    int 0x31
    shl ecx, 0x10
    {load} mov cx, dx
    pop eax
    push ecx
    mov ah, 0x35
    push es
    int 0x21
    mov dx, es
    pop es
    pop ecx
    mov dword ptr [_locked + 420], ebx
    mov word ptr [_locked + 424], dx
    mov dword ptr [_locked + 426], ecx
    {noimm8s} mov eax, 8
    {noimm8s} mov edx, OFFSET FLAT:_API_timer
    mov bx, cs
    mov ah, 0x25
    push ds
    data16
    mov ds, bx
    int 0x21
    pop ds
    {noimm8s} mov dword ptr [_locked + 160], 2
    {noimm8s} push 0xd68d
    push 0x3c
    call _AIL_set_timer_period
    add esp, 8
    push ebp
    {load} mov ebp, esp
    test byte ptr [ebp + 5], 2
    cli
    je aila_at_02ef
    sti
aila_at_02ef:
    pop ebp
    popfd
    pop es
    pop edi
    pop esi
    pop ebx
    ret
_AILA_shutdown:
    push ebx
    push esi
    push edi
    pushfd
    cli
    push 0
    call _set_PIT_divisor
    add esp, 4
    {noimm8s} mov eax, 8
    mov edx, dword ptr [_locked + 420]
    movzx ebx, word ptr [_locked + 424]
    mov ah, 0x25
    push ds
    data16
    mov ds, bx
    int 0x21
    pop ds
    push ebp
    {load} mov ebp, esp
    test byte ptr [ebp + 5], 2
    cli
    je aila_at_032b
    sti
aila_at_032b:
    pop ebp
    popfd
    pop edi
    pop esi
    pop ebx
    ret
_AIL_API_get_real_vect:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    mov eax, dword ptr [ebp + 8]
    push eax
    {load} mov ebx, eax
    {noimm8s} mov eax, 0x200
    int 0x31
    shl ecx, 0x10
    {load} mov cx, dx
    pop eax
    push ecx
    mov ah, 0x35
    push es
    int 0x21
    mov dx, es
    pop es
    pop ecx
    {load} mov eax, ecx
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_set_real_vect:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    mov eax, dword ptr [ebp + 8]
    mov ebx, dword ptr [ebp + 0xc]
    {load} mov ecx, ebx
    shr ecx, 0x10
    {load} mov edx, ebx
    {noimm8s} and edx, 0xffff
    {load} mov ebx, eax
    {noimm8s} mov eax, 0x201
    int 0x31
    pop edi
    pop esi
    pop ebx
    leave
    ret
_thunk_proc:
    push ds
    push es
    push eax
    push ebx
    push ecx
    .set thunk_data_selector, . + 2
    {noimm8s} mov ax, 0x9999
    data16
    mov ds, ax
    data16
    mov es, ax
    mov bx, ss
    {load} mov ecx, esp
    .set thunk_stack_selector, . + 2
    {noimm8s} mov ax, 0x9999
    data16
    mov ss, ax
    .set thunk_stack_top, . + 1
    {noimm8s} mov esp, 0x99999999
    pushfw
    pop ax
    mov word ptr [esp - 2], ax
    mov word ptr [esp - 4], cs
    .set thunk_return_ip, . + 5
    {noimm8s} mov word ptr [esp - 6], 0x9999
    sub esp, 6
    .set thunk_handler_selector, . + 5
    {noimm8s} mov word ptr [esp - 2], 0x9999
    .set thunk_handler_ip, . + 5
    {noimm8s} mov word ptr [esp - 4], 0x9999
    sub esp, 4
    data16 retf
thunk_interrupt_return:
    data16
    mov ss, bx
    {load} mov esp, ecx
    pop ecx
    pop ebx
    pop eax
    pop es
    pop ds
    iretd
_AIL_API_set_USE16_ISR:
    push ebp
    {load} mov ebp, esp
    add esp, -0x1c
    push ebx
    push esi
    push edi
    push es
    cmp dword ptr [_locked + 448], -1
    {disp32} jne aila_at_05e9
    mov edx, dword ptr [ebp + 0xc]
    {load} mov eax, edx
    {noimm8s} and edx, 0xffff
    shr eax, 0x10
    shl eax, 4
    {load} add eax, edx
    mov dword ptr [ebp - 4], eax
    {noimm8s} mov eax, 0
    {noimm8s} mov ecx, 1
    int 0x31
    {noimm8s} and eax, 0xffff
    mov dword ptr [ebp - 8], eax
    {noimm8s} mov eax, 7
    mov ebx, dword ptr [ebp - 8]
    mov cx, word ptr [ebp - 2]
    mov dx, word ptr [ebp - 4]
    int 0x31
    {noimm8s} mov eax, 8
    mov ebx, dword ptr [ebp - 8]
    {noimm8s} mov ecx, 0
    {noimm8s} mov edx, 0xffff
    int 0x31
    {noimm8s} mov eax, 9
    mov ebx, dword ptr [ebp - 8]
    mov edx, ds
    lar ecx, edx
    shr ecx, 8
    or cl, 8
    mov ch, 0
    int 0x31
    {noimm8s} mov eax, 0
    {noimm8s} mov ecx, 1
    int 0x31
    {noimm8s} and eax, 0xffff
    mov dword ptr [ebp - 0xc], eax
    {noimm8s} mov eax, 7
    mov ebx, dword ptr [ebp - 0xc]
    mov cx, word ptr [ebp - 2]
    mov dx, word ptr [ebp - 4]
    int 0x31
    {noimm8s} mov eax, 8
    mov ebx, dword ptr [ebp - 0xc]
    {noimm8s} mov ecx, 0
    {noimm8s} mov edx, 0xffff
    int 0x31
    {noimm8s} mov eax, 9
    mov ebx, dword ptr [ebp - 0xc]
    mov edx, ds
    lar ecx, edx
    shr ecx, 8
    mov ch, 0
    int 0x31
    {noimm8s} mov eax, 0
    {noimm8s} mov ecx, 1
    int 0x31
    {noimm8s} and eax, 0xffff
    mov dword ptr [ebp - 0x10], eax
    {noimm8s} mov ecx, OFFSET FLAT:_locked + 460
    and ecx, 0xfffffff0
    {noimm8s} mov eax, OFFSET FLAT:_locked + 460
    {load} sub eax, ecx
    mov dword ptr [ebp - 0x14], eax
    {noimm8s} mov eax, 7
    mov ebx, dword ptr [ebp - 0x10]
    {load} mov edx, ecx
    {noimm8s} and edx, 0xffff
    shr ecx, 0x10
    int 0x31
    {noimm8s} mov eax, 8
    mov ebx, dword ptr [ebp - 0x10]
    {noimm8s} mov ecx, 0
    {noimm8s} mov edx, 0xffff
    int 0x31
    {noimm8s} mov eax, 9
    mov ebx, dword ptr [ebp - 0x10]
    mov edx, ds
    lar ecx, edx
    shr ecx, 8
    mov ch, 0
    int 0x31
    {noimm8s} mov eax, 0
    {noimm8s} mov ecx, 1
    int 0x31
    {noimm8s} and eax, 0xffff
    mov dword ptr [ebp - 0x18], eax
    {noimm8s} mov ecx, OFFSET FLAT:_thunk_proc
    and ecx, 0xfffffff0
    {noimm8s} mov eax, OFFSET FLAT:_thunk_proc
    {load} sub eax, ecx
    mov dword ptr [ebp - 0x1c], eax
    {noimm8s} mov eax, 7
    mov ebx, dword ptr [ebp - 0x18]
    {load} mov edx, ecx
    {noimm8s} and edx, 0xffff
    shr ecx, 0x10
    int 0x31
    {noimm8s} mov eax, 8
    mov ebx, dword ptr [ebp - 0x18]
    {noimm8s} mov ecx, 0xffff
    {noimm8s} mov edx, 0xffff
    int 0x31
    {noimm8s} mov eax, 9
    mov ebx, dword ptr [ebp - 0x18]
    mov edx, ds
    lar ecx, edx
    shr ecx, 8
    or cl, 8
    mov ch, 0xc0
    int 0x31
    mov eax, dword ptr [ebp - 0x14]
    {noimm8s} add eax, 0x200
    mov dword ptr [thunk_stack_top], eax
    mov eax, dword ptr [ebp - 0x10]
    mov word ptr [thunk_stack_selector], ax
    mov eax, dword ptr [ebp - 0xc]
    mov word ptr [thunk_data_selector], ax
    mov eax, dword ptr [ebp - 8]
    mov word ptr [thunk_handler_selector], ax
    mov eax, dword ptr [ebp + 0x10]
    mov word ptr [thunk_handler_ip], ax
    {noimm8s} mov eax, OFFSET FLAT:thunk_interrupt_return - _thunk_proc
    add eax, dword ptr [ebp - 0x1c]
    mov word ptr [thunk_return_ip], ax
    mov ebx, dword ptr [ebp + 8]
    mov dword ptr [_locked + 448], ebx
    cmp ebx, 8
    jb aila_at_05be
    add ebx, 0x60
aila_at_05be:
    add ebx, 8
    push ebx
    {noimm8s} mov eax, 0x204
    int 0x31
    {noimm8s} and ecx, 0xffff
    mov dword ptr [_locked + 452], ecx
    mov dword ptr [_locked + 456], edx
    pop ebx
    {noimm8s} mov eax, 0x205
    mov ecx, dword ptr [ebp - 0x18]
    mov edx, dword ptr [ebp - 0x1c]
    int 0x31
aila_at_05e9:
    pop es
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_restore_USE16_ISR:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    push es
    mov ebx, dword ptr [ebp + 8]
    cmp ebx, -1
    je aila_at_062e
    cmp ebx, dword ptr [_locked + 448]
    jne aila_at_062e
    cmp ebx, 8
    jb aila_at_060e
    add ebx, 0x60
aila_at_060e:
    add ebx, 8
    {noimm8s} mov eax, 0x205
    mov ecx, dword ptr [_locked + 452]
    mov edx, dword ptr [_locked + 456]
    int 0x31
    {noimm8s} mov dword ptr [_locked + 448], 0xffffffff
aila_at_062e:
    pop es
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_disable_interrupts:
    pushfd
    pop eax
    cli
    ret
_AIL_API_restore_interrupts:
    push ebp
    {load} mov ebp, esp
    push dword ptr [ebp + 8]
    push ebp
    {load} mov ebp, esp
    test byte ptr [ebp + 5], 2
    cli
    je aila_at_0649
    sti
aila_at_0649:
    pop ebp
    popfd
    leave
    ret
_AIL_switch_stack:
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [eax], esp
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [eax], ebp
    mov eax, dword ptr [esp + 0xc]
    mov word ptr [eax], ss
    mov eax, dword ptr [esp + 4]
    add eax, dword ptr [esp + 8]
    and eax, 0xfffffffb
    mov edx, dword ptr [esp]
    add esp, 0x18
    {load} sub ebp, esp
    mov ecx, ds
    mov ss, ecx
    {load} mov esp, eax
    {load} mov eax, ebp
    {load} mov ebp, esp
    {load} sub esp, eax
    sub esp, 0x14
    jmp edx
_AIL_restore_stack:
    push ebp
    {load} mov ebp, esp
    mov ecx, dword ptr [esp + 4]
    mov eax, dword ptr [ebp + 8]
    mov edx, dword ptr [ebp + 0xc]
    mov ebp, dword ptr [ebp + 0x10]
    add edx, 0x18
    mov ss, eax
    {load} mov esp, edx
    sub esp, 0xc
    jmp ecx
_AIL_API_call_driver:
    push ebp
    {load} mov ebp, esp
    add esp, -0x3c
    push ebx
    push esi
    push edi
    push ds
    push es
    call _AIL_lock
    cld
    {noimm8s} mov ecx, 0x32
    push ds
    pop es
    lea edi, [ebp - 0x3a]
    {noimm8s} mov eax, 0
    push ecx
    and ecx, 3
    rep stosb byte ptr es:[edi], al
    pop ecx
    shr ecx, 2
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov word ptr [ebp - 0x16], 0
    {noimm8s} mov word ptr [ebp - 0x18], 0
    pushfw
    pop ax
    mov word ptr [ebp - 0x1a], ax
    mov eax, dword ptr [ebp + 0xc]
    mov word ptr [ebp - 0x1e], ax
    mov ebx, dword ptr [ebp + 0x10]
    cmp ebx, 0
    je aila_at_070e
    mov cx, word ptr [ebx + 4]
    mov dx, word ptr [ebx + 6]
    mov si, word ptr [ebx + 8]
    mov di, word ptr [ebx + 0xa]
    mov word ptr [ebp - 0x22], cx
    mov word ptr [ebp - 0x26], dx
    mov word ptr [ebp - 0x36], si
    mov word ptr [ebp - 0x3a], di
aila_at_070e:
    mov ebx, dword ptr [ebp + 8]
    mov ebx, dword ptr [ebx + 8]
    movsx ebx, word ptr [ebx + 0x32]
    mov word ptr [ebp - 0x2a], bx
    {noimm8s} mov eax, 0x300
    {noimm8s} mov ebx, 0x66
    {noimm8s} mov ecx, 0
    lea edi, [ebp - 0x3a]
    int 0x31
    mov ebx, dword ptr [ebp + 0x14]
    cmp ebx, 0
    je aila_at_0767
    mov ax, word ptr [ebp - 0x1e]
    mov cx, word ptr [ebp - 0x22]
    mov dx, word ptr [ebp - 0x26]
    mov si, word ptr [ebp - 0x36]
    mov di, word ptr [ebp - 0x3a]
    mov word ptr [ebx], ax
    mov word ptr [ebx + 4], cx
    mov word ptr [ebx + 6], dx
    mov word ptr [ebx + 8], si
    mov word ptr [ebx + 0xa], di
    mov ax, word ptr [ebp - 0x2a]
    mov word ptr [ebx + 2], ax
aila_at_0767:
    movsx eax, word ptr [ebp - 0x1e]
    push eax
    call _AIL_unlock
    pop eax
    pop es
    pop ds
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_delay:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push esi
    {noimm8s} mov bx, 0x63
    push ds
    {noimm8s} and ebx, 0xffff
    {noimm8s} mov eax, 0x40
    data16
    mov ds, ax
    mov eax, dword ptr [ebx]
    pop ds
    {load} mov edx, eax
    add edx, 6
    mov ecx, dword ptr [ebp + 8]
    jecxz aila_at_07b1
aila_at_079f:
    in al, dx
    {noimm8s} test eax, 8
    je aila_at_079f
aila_at_07a7:
    in al, dx
    {noimm8s} test eax, 8
    jne aila_at_07a7
    loop aila_at_079f
aila_at_07b1:
    pop esi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_background:
    push ebx
    push esi
    push esi
    mov eax, dword ptr [_locked + 438]
    pop esi
    pop esi
    pop ebx
    ret
_AIL_API_register_timer:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    call _AIL_lock
    {noimm8s} mov eax, 0
aila_at_07d2:
    cmp dword ptr [eax + _locked + 100], 0
    je aila_at_07ea
    add eax, 4
    cmp eax, 0x3c
    jb aila_at_07d2
    {noimm8s} mov eax, 0xffffffff
    jmp aila_at_07fd
aila_at_07ea:
    {noimm8s} mov dword ptr [eax + _locked + 100], 1
    mov esi, dword ptr [ebp + 8]
    mov dword ptr [eax + _locked + 36], esi
aila_at_07fd:
    push eax
    call _AIL_unlock
    pop eax
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_set_timer_user:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    call _AIL_lock
    mov ebx, dword ptr [ebp + 8]
    cmp ebx, -1
    je aila_at_0825
    mov eax, dword ptr [ebp + 0xc]
    xchg dword ptr [ebx + _locked + 356], eax
aila_at_0825:
    push eax
    call _AIL_unlock
    pop eax
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_release_timer_handle:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    call _AIL_lock
    mov eax, dword ptr [ebp + 8]
    cmp eax, -1
    je aila_at_084e
    {noimm8s} mov dword ptr [eax + _locked + 100], 0
aila_at_084e:
    call _AIL_unlock
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_release_all_timers:
    push ebx
    push esi
    push edi
    call _AIL_lock
    {noimm8s} mov esi, 0x38
aila_at_0865:
    push esi
    call _AIL_release_timer_handle
    add esp, 4
    sub esi, 4
    jge aila_at_0865
    call _AIL_unlock
    pop edi
    pop esi
    pop ebx
    ret
_AIL_API_start_timer:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    call _AIL_lock
    mov ebx, dword ptr [ebp + 8]
    cmp ebx, -1
    je aila_at_08a2
    cmp dword ptr [ebx + _locked + 100], 1
    jne aila_at_08a2
    {noimm8s} mov dword ptr [ebx + _locked + 100], 2
aila_at_08a2:
    call _AIL_unlock
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_start_all_timers:
    push ebx
    push esi
    push edi
    call _AIL_lock
    {noimm8s} mov esi, 0x38
aila_at_08b9:
    push esi
    call _AIL_start_timer
    add esp, 4
    sub esi, 4
    jge aila_at_08b9
    call _AIL_unlock
    pop edi
    pop esi
    pop ebx
    ret
_AIL_API_stop_timer:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    call _AIL_lock
    mov ebx, dword ptr [ebp + 8]
    cmp ebx, -1
    je aila_at_08f6
    cmp dword ptr [ebx + _locked + 100], 2
    jne aila_at_08f6
    {noimm8s} mov dword ptr [ebx + _locked + 100], 1
aila_at_08f6:
    call _AIL_unlock
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_stop_all_timers:
    push ebx
    push esi
    push edi
    call _AIL_lock
    {noimm8s} mov esi, 0x38
aila_at_090d:
    push esi
    call _AIL_stop_timer
    add esp, 4
    sub esi, 4
    jge aila_at_090d
    call _AIL_unlock
    pop edi
    pop esi
    pop ebx
    ret
_AIL_API_set_timer_period:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    call _AIL_lock
    mov ebx, dword ptr [ebp + 8]
    mov eax, dword ptr [ebp + 0xc]
    mov dword ptr [ebx + _locked + 228], eax
    {noimm8s} mov dword ptr [ebx + _locked + 164], 0
    call _program_timers
    call _AIL_unlock
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_set_timer_frequency:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    call _AIL_lock
    {noimm8s} mov edx, 0
    {noimm8s} mov eax, 0xf4240
    mov ebx, dword ptr [ebp + 0xc]
    div ebx
    push eax
    push dword ptr [ebp + 8]
    call _AIL_set_timer_period
    add esp, 8
    call _AIL_unlock
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_set_timer_divisor:
    push ebp
    {load} mov ebp, esp
    push ebx
    push esi
    push edi
    call _AIL_lock
    cmp dword ptr [ebp + 0xc], 0
    jne aila_at_099c
    {noimm8s} mov eax, 0xd68d
    jmp aila_at_09b0
aila_at_099c:
    {noimm8s} mov eax, 0x2710
    {noimm8s} mov edx, 0
    {noimm8s} mov ebx, 0x2e9c
    mul dword ptr [ebp + 0xc]
    div ebx
aila_at_09b0:
    push eax
    push dword ptr [ebp + 8]
    call _AIL_set_timer_period
    add esp, 8
    call _AIL_unlock
    pop edi
    pop esi
    pop ebx
    leave
    ret
_AIL_API_interrupt_divisor:
    push ebx
    push esi
    push edi
    mov eax, dword ptr [_locked + 430]
    pop edi
    pop esi
    pop ebx
    ret
_AILA_VMM_lock:
    {noimm8s} push OFFSET FLAT:_disk_err
    {noimm8s} push OFFSET FLAT:_locked + 36
    call _VMM_lock_range
    add esp, 8
    {noimm8s} push OFFSET FLAT:_AILA_VMM_lock
    {noimm8s} push OFFSET FLAT:_AIL_API_lock
    call _VMM_lock_range
    add esp, 8
    ret
ps_module_end:
