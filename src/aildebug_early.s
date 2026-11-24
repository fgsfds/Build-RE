# Reconstructed aildebug.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
AILDEBUG_start_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    {disp32} jne aildebug_at_00a4
    {noimm8s} push OFFSET FLAT:AILDEBUG_end_
    {noimm8s} push OFFSET FLAT:AILDEBUG_start_
    call _VMM_lock_range
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_debug
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_sys_debug
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_file
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_vhours
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_vmins
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_vsecs
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_vcentisecs
    call _VMM_lock
    add esp, 8
    push 4
    {noimm8s} push OFFSET FLAT:_stamp
    call _VMM_lock
    add esp, 8
    {noimm8s} mov dword ptr [_locked], 1
aildebug_at_00a4:
    pop edx
    pop ecx
    pop ebx
    ret
_TIME_callback:
    mov edx, dword ptr [_vhours]
    cmp edx, 0x63
    jne aildebug_at_00ce
    mov ebx, dword ptr [_vmins]
    cmp ebx, 0x3b
    jne aildebug_at_00ce
    cmp ebx, dword ptr [_vsecs]
    jne aildebug_at_00ce
    cmp edx, dword ptr [_vcentisecs]
    je aildebug_at_0113
aildebug_at_00ce:
    inc dword ptr [_vcentisecs]
    cmp dword ptr [_vcentisecs], 0x64
    jne aildebug_at_0113
    xor eax, eax
    mov dword ptr [_vcentisecs], eax
    inc dword ptr [_vsecs]
    mov ebx, dword ptr [_vsecs]
    cmp ebx, 0x3c
    jne aildebug_at_0113
    mov dword ptr [_vsecs], eax
    inc dword ptr [_vmins]
    cmp ebx, dword ptr [_vmins]
    jne aildebug_at_0113
    mov dword ptr [_vmins], eax
    inc dword ptr [_vhours]
aildebug_at_0113:
    ret
TIME_write_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    call _AIL_API_lock
    mov edx, dword ptr [_vhours]
    mov dword ptr [esp], edx
    mov ebp, dword ptr [_vmins]
    mov edi, dword ptr [_vsecs]
    mov esi, dword ptr [_vcentisecs]
    call _AIL_API_unlock
    cmp dword ptr [_indent], 1
    jne aildebug_at_0169
    push esi
    push edi
    push ebp
    mov ebx, dword ptr [esp + 0xc]
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 20068
    mov ecx, dword ptr [_file]
    push ecx
    call fprintf_
    add esp, 0x18
    jmp aildebug_at_0187
aildebug_at_0169:
    xor edx, edx
    jmp aildebug_at_0182
aildebug_at_016d:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov esi, dword ptr [_file]
    push esi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0182:
    cmp edx, 0xe
    jb aildebug_at_016d
aildebug_at_0187:
    {noimm8s} mov edx, 1
    jmp aildebug_at_01a3
aildebug_at_018e:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_01a3:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_018e
    {noimm8s} mov eax, 1
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
_AIL_startup:
    push esi
    push edi
    push ebp
    sub esp, 4
    call AILDEBUG_start_
    xor edx, edx
    mov dword ptr [_debug], edx
    mov dword ptr [_sys_debug], edx
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 20099
    call getenv_
    mov ebx, eax
    test eax, eax
    jne aildebug_at_01ed
aildebug_at_01e3:
    call _AIL_API_startup
    {disp32} jmp aildebug_at_032f
aildebug_at_01ed:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 20109
    call getenv_
    test eax, eax
    je aildebug_at_0205
    {noimm8s} mov dword ptr [_sys_debug], 1
aildebug_at_0205:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 20123
    mov eax, ebx
    call fopen_
    mov dword ptr [_file], eax
    test eax, eax
    je aildebug_at_01e3
    mov eax, dword ptr [eax + 0x10]
    call isatty_
    test eax, eax
    je aildebug_at_0232
    mov eax, dword ptr [_file]
    xor edx, edx
    call setbuf_
aildebug_at_0232:
    mov eax, esp
    call time_
    mov eax, esp
    call localtime_
    call asctime_
    mov edx, eax
    {noimm8s} mov eax, OFFSET FLAT:_sys_debug + 4
    call strcpy_
    xor ah, ah
    mov byte ptr [_sys_debug + 28], ah
    {noimm8s} push OFFSET FLAT:__nullarea + 20127
    mov esi, dword ptr [_file]
    push esi
    call fprintf_
    add esp, 8
    {noimm8s} push OFFSET FLAT:__nullarea + 20208
    {noimm8s} push OFFSET FLAT:__nullarea + 20213
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 0xc
    {noimm8s} push OFFSET FLAT:_sys_debug + 4
    {noimm8s} push OFFSET FLAT:__nullarea + 20284
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
    {noimm8s} push OFFSET FLAT:__nullarea + 20300
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    call _AIL_API_startup
    xor edx, edx
    mov dword ptr [_vhours], edx
    mov dword ptr [_vmins], edx
    mov dword ptr [_vsecs], edx
    mov dword ptr [_vcentisecs], edx
    {noimm8s} push OFFSET FLAT:_TIME_callback
    call _AIL_API_register_timer
    add esp, 4
    mov dword ptr [_stamp], eax
    push 0x64
    push eax
    call _AIL_API_set_timer_frequency
    add esp, 8
    mov edi, dword ptr [_stamp]
    push edi
    call _AIL_API_start_timer
    add esp, 4
    {noimm8s} mov ebp, 1
    mov dword ptr [_debug], ebp
    mov dword ptr [_indent], ebp
    call TIME_write_
    xor edx, edx
    mov dword ptr [_indent], edx
    {noimm8s} push OFFSET FLAT:__nullarea + 20382
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
aildebug_at_032f:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    ret
_AIL_shutdown:
    push edi
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0374
    cmp edx, 1
    je aildebug_at_035b
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0374
aildebug_at_035b:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0374
    call TIME_write_
    test eax, eax
    je aildebug_at_0374
    {noimm8s} mov eax, 1
    jmp aildebug_at_0376
aildebug_at_0374:
    xor eax, eax
aildebug_at_0376:
    test eax, eax
    je aildebug_at_038e
    {noimm8s} push OFFSET FLAT:__nullarea + 20397
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
aildebug_at_038e:
    call _AIL_API_shutdown
    cmp dword ptr [_debug], 0
    je aildebug_at_03c1
    cmp dword ptr [_indent], 1
    je aildebug_at_03ae
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_03c1
aildebug_at_03ae:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_03c1
    mov eax, dword ptr [_file]
    call fclose_
aildebug_at_03c1:
    dec dword ptr [_indent]
    pop edi
    ret
_AIL_set_preference:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0409
    cmp edx, 1
    je aildebug_at_03f0
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0409
aildebug_at_03f0:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0409
    call TIME_write_
    test eax, eax
    je aildebug_at_0409
    {noimm8s} mov eax, 1
    jmp aildebug_at_040b
aildebug_at_0409:
    xor eax, eax
aildebug_at_040b:
    test eax, eax
    je aildebug_at_042c
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 20413
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_042c:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_set_preference
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_0463
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_0463:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_0488
aildebug_at_0474:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0488:
    cmp edx, 0xe
    jb aildebug_at_0474
    {noimm8s} mov edx, 1
    jmp aildebug_at_04a9
aildebug_at_0494:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_04a9:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_0494
aildebug_at_04b1:
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20440
aildebug_at_04b7:
    mov ecx, dword ptr [_file]
    push ecx
    {disp32} jmp aildebug_at_0844
_AIL_lock:
    {disp32} jmp _AIL_API_lock
_AIL_unlock:
    {disp32} jmp _AIL_API_unlock
_AIL_get_real_vect:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_050d
    cmp edx, 1
    je aildebug_at_04f4
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_050d
aildebug_at_04f4:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_050d
    call TIME_write_
    test eax, eax
    je aildebug_at_050d
    {noimm8s} mov eax, 1
    jmp aildebug_at_050f
aildebug_at_050d:
    xor eax, eax
aildebug_at_050f:
    test eax, eax
    je aildebug_at_052c
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 20453
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_052c:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_get_real_vect
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_055e
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_055e:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_0584
aildebug_at_056f:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0584:
    cmp edx, 0xe
    jb aildebug_at_056f
    {noimm8s} mov edx, 1
    jmp aildebug_at_05a5
aildebug_at_0590:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_05a5:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_0590
aildebug_at_05ad:
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20478
    {disp32} jmp aildebug_at_2144
_AIL_set_real_vect:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_05f7
    cmp edx, 1
    je aildebug_at_05de
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_05f7
aildebug_at_05de:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_05f7
    call TIME_write_
    test eax, eax
    je aildebug_at_05f7
    {noimm8s} mov eax, 1
    jmp aildebug_at_05f9
aildebug_at_05f7:
    xor eax, eax
aildebug_at_05f9:
    test eax, eax
    je aildebug_at_061a
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 20493
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_061a:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_set_real_vect
aildebug_at_0629:
    add esp, 8
    {disp32} jmp aildebug_at_0726
_AIL_set_USE16_ISR:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0671
    cmp edx, 1
    je aildebug_at_0658
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0671
aildebug_at_0658:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0671
    call TIME_write_
    test eax, eax
    je aildebug_at_0671
    {noimm8s} mov eax, 1
    jmp aildebug_at_0673
aildebug_at_0671:
    xor eax, eax
aildebug_at_0673:
    test eax, eax
    je aildebug_at_069a
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 20523
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_069a:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_set_USE16_ISR
aildebug_at_06ae:
    add esp, 0xc
aildebug_at_06b1:
    dec dword ptr [_indent]
    pop ebp
    pop edi
    pop esi
    ret
_AIL_restore_USE16_ISR:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_06fa
    cmp edx, 1
    je aildebug_at_06e1
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_06fa
aildebug_at_06e1:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_06fa
    call TIME_write_
    test eax, eax
    je aildebug_at_06fa
    {noimm8s} mov eax, 1
    jmp aildebug_at_06fc
aildebug_at_06fa:
    xor eax, eax
aildebug_at_06fc:
    test eax, eax
    je aildebug_at_0719
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 20554
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_0719:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_restore_USE16_ISR
aildebug_at_0723:
    add esp, 4
aildebug_at_0726:
    dec dword ptr [_indent]
    pop ebp
    pop edi
    ret
_AIL_disable_interrupts:
    {disp32} jmp _AIL_API_disable_interrupts
_AIL_restore_interrupts:
    mov edx, dword ptr [esp + 4]
    push edx
    call _AIL_API_restore_interrupts
    add esp, 4
    ret
_AIL_call_driver:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0782
    cmp edx, 1
    je aildebug_at_0769
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0782
aildebug_at_0769:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0782
    call TIME_write_
    test eax, eax
    je aildebug_at_0782
    {noimm8s} mov eax, 1
    jmp aildebug_at_0784
aildebug_at_0782:
    xor eax, eax
aildebug_at_0784:
    test eax, eax
    je aildebug_at_07b0
    mov edi, dword ptr [esp + 0x1c]
    push edi
    mov ebp, dword ptr [esp + 0x1c]
    push ebp
    mov eax, dword ptr [esp + 0x1c]
    push eax
    mov edx, dword ptr [esp + 0x1c]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 20581
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 0x18
aildebug_at_07b0:
    mov ecx, dword ptr [esp + 0x1c]
    push ecx
    mov esi, dword ptr [esp + 0x1c]
    push esi
    mov edi, dword ptr [esp + 0x1c]
    push edi
    mov ebp, dword ptr [esp + 0x1c]
    push ebp
    call _AIL_API_call_driver
    mov esi, eax
    add esp, 0x10
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_07ed
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_084c
aildebug_at_07ed:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_080f
aildebug_at_07fa:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ecx, dword ptr [_file]
    push ecx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_080f:
    cmp edx, 0xe
    jb aildebug_at_07fa
    {noimm8s} mov edx, 1
    jmp aildebug_at_082f
aildebug_at_081b:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_082f:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_081b
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20440
aildebug_at_083d:
    mov ebp, dword ptr [_file]
    push ebp
aildebug_at_0844:
    call fprintf_
    add esp, 0xc
aildebug_at_084c:
    dec dword ptr [_indent]
    mov eax, esi
    pop ebp
    pop edi
    pop esi
    ret
_AIL_delay:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0897
    cmp edx, 1
    je aildebug_at_087e
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0897
aildebug_at_087e:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0897
    call TIME_write_
    test eax, eax
    je aildebug_at_0897
    {noimm8s} mov eax, 1
    jmp aildebug_at_0899
aildebug_at_0897:
    xor eax, eax
aildebug_at_0899:
    test eax, eax
    je aildebug_at_08b6
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 20619
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_08b6:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_delay
    {disp32} jmp aildebug_at_0723
_AIL_background:
    {disp32} jmp _AIL_API_background
_AIL_read_INI:
    push esi
    push edi
    push ebp
    mov esi, dword ptr [esp + 0x10]
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_090e
    cmp edx, 1
    je aildebug_at_08f5
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_090e
aildebug_at_08f5:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_090e
    call TIME_write_
    test eax, eax
    je aildebug_at_090e
    {noimm8s} mov eax, 1
    jmp aildebug_at_0910
aildebug_at_090e:
    xor eax, eax
aildebug_at_0910:
    test eax, eax
    je aildebug_at_092d
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20634
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_092d:
    mov edx, dword ptr [esp + 0x14]
    push edx
    push esi
    call _AIL_API_read_INI
    add esp, 8
    mov edi, eax
    test eax, eax
    {disp32} je aildebug_at_0b98
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_0c17
    cmp dword ptr [_indent], 1
    je aildebug_at_0968
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_0c17
aildebug_at_0968:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_0c17
    xor edx, edx
    jmp aildebug_at_098d
aildebug_at_0979:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_098d:
    cmp edx, 0xe
    jb aildebug_at_0979
    {noimm8s} mov edx, 1
    jmp aildebug_at_09ae
aildebug_at_0999:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_09ae:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_0999
    lea eax, [esi + 0x80]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 20661
    mov ecx, dword ptr [_file]
    push ecx
    call fprintf_
    add esp, 0xc
    xor edx, edx
    jmp aildebug_at_09e9
aildebug_at_09d5:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_09e9:
    cmp edx, 0xe
    jb aildebug_at_09d5
    {noimm8s} mov edx, 1
    jmp aildebug_at_0a0a
aildebug_at_09f5:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0a0a:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_09f5
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20674
    mov ecx, dword ptr [_file]
    push ecx
    call fprintf_
    add esp, 0xc
    xor edx, edx
    jmp aildebug_at_0a3f
aildebug_at_0a2b:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0a3f:
    cmp edx, 0xe
    jb aildebug_at_0a2b
    {noimm8s} mov edx, 1
    jmp aildebug_at_0a60
aildebug_at_0a4b:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0a60:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_0a4b
    movsx eax, word ptr [esi + 0x100]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 20687
    mov ecx, dword ptr [_file]
    push ecx
    call fprintf_
    add esp, 0xc
    xor edx, edx
    jmp aildebug_at_0a9c
aildebug_at_0a88:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0a9c:
    cmp edx, 0xe
    jb aildebug_at_0a88
    {noimm8s} mov edx, 1
    jmp aildebug_at_0abd
aildebug_at_0aa8:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0abd:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_0aa8
    movsx eax, word ptr [esi + 0x102]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 20700
    mov ecx, dword ptr [_file]
    push ecx
    call fprintf_
    add esp, 0xc
    xor edx, edx
    jmp aildebug_at_0af9
aildebug_at_0ae5:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0af9:
    cmp edx, 0xe
    jb aildebug_at_0ae5
    {noimm8s} mov edx, 1
    jmp aildebug_at_0b1a
aildebug_at_0b05:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0b1a:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_0b05
    movsx eax, word ptr [esi + 0x104]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 20713
    mov ecx, dword ptr [_file]
    push ecx
    call fprintf_
    add esp, 0xc
    xor edx, edx
    jmp aildebug_at_0b56
aildebug_at_0b42:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0b56:
    cmp edx, 0xe
    jb aildebug_at_0b42
    {noimm8s} mov edx, 1
    jmp aildebug_at_0b77
aildebug_at_0b62:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0b77:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_0b62
    movsx eax, word ptr [esi + 0x106]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 20726
    mov ecx, dword ptr [_file]
    push ecx
    {disp32} jmp aildebug_at_0c0f
aildebug_at_0b98:
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_0c17
    cmp dword ptr [_indent], 1
    je aildebug_at_0bb7
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0c17
aildebug_at_0bb7:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0c17
    xor edx, edx
    jmp aildebug_at_0bd9
aildebug_at_0bc4:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0bd9:
    cmp edx, 0xe
    jb aildebug_at_0bc4
    {noimm8s} mov edx, 1
    jmp aildebug_at_0bfa
aildebug_at_0be5:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0bfa:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_0be5
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 20739
    mov esi, dword ptr [_file]
    push esi
aildebug_at_0c0f:
    call fprintf_
    add esp, 0xc
aildebug_at_0c17:
    dec dword ptr [_indent]
    mov eax, edi
    pop ebp
    pop edi
    pop esi
    ret
_AIL_register_timer:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0c63
    cmp edx, 1
    je aildebug_at_0c4a
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0c63
aildebug_at_0c4a:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0c63
    call TIME_write_
    test eax, eax
    je aildebug_at_0c63
    {noimm8s} mov eax, 1
    jmp aildebug_at_0c65
aildebug_at_0c63:
    xor eax, eax
aildebug_at_0c65:
    test eax, eax
    je aildebug_at_0c82
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 20752
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_0c82:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_register_timer
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_0cb4
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_0cb4:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_0cda
aildebug_at_0cc5:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0cda:
    cmp edx, 0xe
    jb aildebug_at_0cc5
    {noimm8s} mov edx, 1
    jmp aildebug_at_0cfb
aildebug_at_0ce6:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0cfb:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_0ce6
aildebug_at_0d03:
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20739
    {disp32} jmp aildebug_at_2144
_AIL_set_timer_user:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0d4e
    cmp edx, 1
    je aildebug_at_0d35
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0d4e
aildebug_at_0d35:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0d4e
    call TIME_write_
    test eax, eax
    je aildebug_at_0d4e
    {noimm8s} mov eax, 1
    jmp aildebug_at_0d50
aildebug_at_0d4e:
    xor eax, eax
aildebug_at_0d50:
    test eax, eax
    je aildebug_at_0d71
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 20778
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_0d71:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_set_timer_user
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_0da8
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_0da8:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_0dcd
aildebug_at_0db9:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0dcd:
    cmp edx, 0xe
    jb aildebug_at_0db9
    {noimm8s} mov edx, 1
    jmp aildebug_at_0dee
aildebug_at_0dd9:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_0dee:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_0dd9
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20739
    {disp32} jmp aildebug_at_04b7
_AIL_set_timer_period:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0e40
    cmp edx, 1
    je aildebug_at_0e27
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0e40
aildebug_at_0e27:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0e40
    call TIME_write_
    test eax, eax
    je aildebug_at_0e40
    {noimm8s} mov eax, 1
    jmp aildebug_at_0e42
aildebug_at_0e40:
    xor eax, eax
aildebug_at_0e42:
    test eax, eax
    je aildebug_at_0e63
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 20805
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_0e63:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_set_timer_period
    {disp32} jmp aildebug_at_0629
_AIL_set_timer_frequency:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0eb6
    cmp edx, 1
    je aildebug_at_0e9d
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0eb6
aildebug_at_0e9d:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0eb6
    call TIME_write_
    test eax, eax
    je aildebug_at_0eb6
    {noimm8s} mov eax, 1
    jmp aildebug_at_0eb8
aildebug_at_0eb6:
    xor eax, eax
aildebug_at_0eb8:
    test eax, eax
    je aildebug_at_0ed9
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 20834
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_0ed9:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_set_timer_frequency
    {disp32} jmp aildebug_at_0629
_AIL_set_timer_divisor:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0f2c
    cmp edx, 1
    je aildebug_at_0f13
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0f2c
aildebug_at_0f13:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0f2c
    call TIME_write_
    test eax, eax
    je aildebug_at_0f2c
    {noimm8s} mov eax, 1
    jmp aildebug_at_0f2e
aildebug_at_0f2c:
    xor eax, eax
aildebug_at_0f2e:
    test eax, eax
    je aildebug_at_0f4f
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 20866
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_0f4f:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_set_timer_divisor
    {disp32} jmp aildebug_at_0629
_AIL_interrupt_divisor:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_0fa3
    cmp edx, 1
    je aildebug_at_0f8a
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_0fa3
aildebug_at_0f8a:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_0fa3
    call TIME_write_
    test eax, eax
    je aildebug_at_0fa3
    {noimm8s} mov eax, 1
    jmp aildebug_at_0fa5
aildebug_at_0fa3:
    xor eax, eax
aildebug_at_0fa5:
    test eax, eax
    je aildebug_at_0fbd
    {noimm8s} push OFFSET FLAT:__nullarea + 20896
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
aildebug_at_0fbd:
    call _AIL_API_interrupt_divisor
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_0fe7
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_0fe7:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_100d
aildebug_at_0ff8:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_100d:
    cmp edx, 0xe
    jb aildebug_at_0ff8
    {noimm8s} mov edx, 1
    jmp aildebug_at_102e
aildebug_at_1019:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_102e:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_1019
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20739
    {disp32} jmp aildebug_at_1add
_AIL_start_timer:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1080
    cmp edx, 1
    je aildebug_at_1067
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1080
aildebug_at_1067:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1080
    call TIME_write_
    test eax, eax
    je aildebug_at_1080
    {noimm8s} mov eax, 1
    jmp aildebug_at_1082
aildebug_at_1080:
    xor eax, eax
aildebug_at_1082:
    test eax, eax
    je aildebug_at_109f
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 20921
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_109f:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_start_timer
    {disp32} jmp aildebug_at_0723
_AIL_start_all_timers:
    push edi
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_10ec
    cmp edx, 1
    je aildebug_at_10d3
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_10ec
aildebug_at_10d3:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_10ec
    call TIME_write_
    test eax, eax
    je aildebug_at_10ec
    {noimm8s} mov eax, 1
    jmp aildebug_at_10ee
aildebug_at_10ec:
    xor eax, eax
aildebug_at_10ee:
    test eax, eax
    je aildebug_at_1106
    {noimm8s} push OFFSET FLAT:__nullarea + 20942
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
aildebug_at_1106:
    call _AIL_API_start_all_timers
    {disp32} jmp aildebug_at_03c1
_AIL_stop_timer:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_114f
    cmp edx, 1
    je aildebug_at_1136
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_114f
aildebug_at_1136:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_114f
    call TIME_write_
    test eax, eax
    je aildebug_at_114f
    {noimm8s} mov eax, 1
    jmp aildebug_at_1151
aildebug_at_114f:
    xor eax, eax
aildebug_at_1151:
    test eax, eax
    je aildebug_at_116e
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 20966
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_116e:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_stop_timer
    {disp32} jmp aildebug_at_0723
_AIL_stop_all_timers:
    push edi
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_11bb
    cmp edx, 1
    je aildebug_at_11a2
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_11bb
aildebug_at_11a2:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_11bb
    call TIME_write_
    test eax, eax
    je aildebug_at_11bb
    {noimm8s} mov eax, 1
    jmp aildebug_at_11bd
aildebug_at_11bb:
    xor eax, eax
aildebug_at_11bd:
    test eax, eax
    je aildebug_at_11d5
    {noimm8s} push OFFSET FLAT:__nullarea + 20986
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
aildebug_at_11d5:
    call _AIL_API_stop_all_timers
    {disp32} jmp aildebug_at_03c1
_AIL_release_timer_handle:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_121e
    cmp edx, 1
    je aildebug_at_1205
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_121e
aildebug_at_1205:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_121e
    call TIME_write_
    test eax, eax
    je aildebug_at_121e
    {noimm8s} mov eax, 1
    jmp aildebug_at_1220
aildebug_at_121e:
    xor eax, eax
aildebug_at_1220:
    test eax, eax
    je aildebug_at_123d
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21009
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_123d:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_release_timer_handle
    {disp32} jmp aildebug_at_0723
_AIL_release_all_timers:
    push edi
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_128a
    cmp edx, 1
    je aildebug_at_1271
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_128a
aildebug_at_1271:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_128a
    call TIME_write_
    test eax, eax
    je aildebug_at_128a
    {noimm8s} mov eax, 1
    jmp aildebug_at_128c
aildebug_at_128a:
    xor eax, eax
aildebug_at_128c:
    test eax, eax
    je aildebug_at_12a4
    {noimm8s} push OFFSET FLAT:__nullarea + 21039
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
aildebug_at_12a4:
    call _AIL_API_release_all_timers
    {disp32} jmp aildebug_at_03c1
_AIL_get_IO_environment:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_12ee
    cmp edx, 1
    je aildebug_at_12d5
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_12ee
aildebug_at_12d5:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_12ee
    call TIME_write_
    test eax, eax
    je aildebug_at_12ee
    {noimm8s} mov eax, 1
    jmp aildebug_at_12f0
aildebug_at_12ee:
    xor eax, eax
aildebug_at_12f0:
    test eax, eax
    je aildebug_at_130d
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21065
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_130d:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_get_IO_environment
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_133f
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_133f:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_1365
aildebug_at_1350:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_1365:
    cmp edx, 0xe
    jb aildebug_at_1350
    {noimm8s} mov edx, 1
    jmp aildebug_at_1386
aildebug_at_1371:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_1386:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_1371
    {disp32} jmp aildebug_at_05ad
_AIL_install_driver:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_13d3
    cmp edx, 1
    je aildebug_at_13ba
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_13d3
aildebug_at_13ba:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_13d3
    call TIME_write_
    test eax, eax
    je aildebug_at_13d3
    {noimm8s} mov eax, 1
    jmp aildebug_at_13d5
aildebug_at_13d3:
    xor eax, eax
aildebug_at_13d5:
    test eax, eax
    je aildebug_at_13f6
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 21095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_13f6:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_install_driver
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_142d
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_142d:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_1452
aildebug_at_143e:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_1452:
    cmp edx, 0xe
    jb aildebug_at_143e
    {noimm8s} mov edx, 1
    jmp aildebug_at_1473
aildebug_at_145e:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_1473:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_145e
aildebug_at_147b:
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20478
    {disp32} jmp aildebug_at_04b7
_AIL_uninstall_driver:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_14c5
    cmp edx, 1
    je aildebug_at_14ac
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_14c5
aildebug_at_14ac:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_14c5
    call TIME_write_
    test eax, eax
    je aildebug_at_14c5
    {noimm8s} mov eax, 1
    jmp aildebug_at_14c7
aildebug_at_14c5:
    xor eax, eax
aildebug_at_14c7:
    test eax, eax
    je aildebug_at_14e4
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21124
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_14e4:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_uninstall_driver
    {disp32} jmp aildebug_at_0723
_AIL_install_DIG_INI:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1533
    cmp edx, 1
    je aildebug_at_151a
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1533
aildebug_at_151a:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1533
    call TIME_write_
    test eax, eax
    je aildebug_at_1533
    {noimm8s} mov eax, 1
    jmp aildebug_at_1535
aildebug_at_1533:
    xor eax, eax
aildebug_at_1535:
    test eax, eax
    je aildebug_at_154d
    {noimm8s} push OFFSET FLAT:__nullarea + 21152
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
aildebug_at_154d:
    call _AIL_API_install_DIG_INI
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_1577
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_1577:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_159d
aildebug_at_1588:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_159d:
    cmp edx, 0xe
    jb aildebug_at_1588
    {noimm8s} mov edx, 1
    jmp aildebug_at_15be
aildebug_at_15a9:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_15be:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_15a9
aildebug_at_15c6:
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20478
    {disp32} jmp aildebug_at_1add
_AIL_install_DIG_driver_file:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1611
    cmp edx, 1
    je aildebug_at_15f8
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1611
aildebug_at_15f8:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1611
    call TIME_write_
    test eax, eax
    je aildebug_at_1611
    {noimm8s} mov eax, 1
    jmp aildebug_at_1613
aildebug_at_1611:
    xor eax, eax
aildebug_at_1613:
    test eax, eax
    je aildebug_at_1634
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 21175
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_1634:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_install_DIG_driver_file
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_166b
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_166b:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_1690
aildebug_at_167c:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_1690:
    cmp edx, 0xe
    jb aildebug_at_167c
    {noimm8s} mov edx, 1
    jmp aildebug_at_16b1
aildebug_at_169c:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_16b1:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_169c
    {disp32} jmp aildebug_at_147b
_AIL_uninstall_DIG_driver:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_16fd
    cmp edx, 1
    je aildebug_at_16e4
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_16fd
aildebug_at_16e4:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_16fd
    call TIME_write_
    test eax, eax
    je aildebug_at_16fd
    {noimm8s} mov eax, 1
    jmp aildebug_at_16ff
aildebug_at_16fd:
    xor eax, eax
aildebug_at_16ff:
    test eax, eax
    je aildebug_at_171c
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21213
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_171c:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_uninstall_DIG_driver
    {disp32} jmp aildebug_at_0723
_AIL_allocate_sample_handle:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_176b
    cmp edx, 1
    je aildebug_at_1752
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_176b
aildebug_at_1752:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_176b
    call TIME_write_
    test eax, eax
    je aildebug_at_176b
    {noimm8s} mov eax, 1
    jmp aildebug_at_176d
aildebug_at_176b:
    xor eax, eax
aildebug_at_176d:
    test eax, eax
    je aildebug_at_178a
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21245
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_178a:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_allocate_sample_handle
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_17bc
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_17bc:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_17e2
aildebug_at_17cd:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_17e2:
    cmp edx, 0xe
    jb aildebug_at_17cd
    {noimm8s} mov edx, 1
    jmp aildebug_at_1803
aildebug_at_17ee:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_1803:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_17ee
    {disp32} jmp aildebug_at_05ad
_AIL_allocate_file_sample:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1850
    cmp edx, 1
    je aildebug_at_1837
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1850
aildebug_at_1837:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1850
    call TIME_write_
    test eax, eax
    je aildebug_at_1850
    {noimm8s} mov eax, 1
    jmp aildebug_at_1852
aildebug_at_1850:
    xor eax, eax
aildebug_at_1852:
    test eax, eax
    je aildebug_at_1879
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 21279
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_1879:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_allocate_file_sample
    add esp, 0xc
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_18b5
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_18b5:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_18db
aildebug_at_18c6:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_18db:
    cmp edx, 0xe
    jb aildebug_at_18c6
    {noimm8s} mov edx, 1
    jmp aildebug_at_18fc
aildebug_at_18e7:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_18fc:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_18e7
    {disp32} jmp aildebug_at_15c6
_AIL_release_sample_handle:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1948
    cmp edx, 1
    je aildebug_at_192f
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1948
aildebug_at_192f:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1948
    call TIME_write_
    test eax, eax
    je aildebug_at_1948
    {noimm8s} mov eax, 1
    jmp aildebug_at_194a
aildebug_at_1948:
    xor eax, eax
aildebug_at_194a:
    test eax, eax
    je aildebug_at_1967
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21319
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_1967:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_release_sample_handle
    {disp32} jmp aildebug_at_0723
_AIL_init_sample:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_19b5
    cmp edx, 1
    je aildebug_at_199c
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_19b5
aildebug_at_199c:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_19b5
    call TIME_write_
    test eax, eax
    je aildebug_at_19b5
    {noimm8s} mov eax, 1
    jmp aildebug_at_19b7
aildebug_at_19b5:
    xor eax, eax
aildebug_at_19b7:
    test eax, eax
    je aildebug_at_19d4
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21352
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_19d4:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_init_sample
    {disp32} jmp aildebug_at_0723
_AIL_set_sample_file:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1a23
    cmp edx, 1
    je aildebug_at_1a0a
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1a23
aildebug_at_1a0a:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1a23
    call TIME_write_
    test eax, eax
    je aildebug_at_1a23
    {noimm8s} mov eax, 1
    jmp aildebug_at_1a25
aildebug_at_1a23:
    xor eax, eax
aildebug_at_1a25:
    test eax, eax
    je aildebug_at_1a4c
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 21375
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_1a4c:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_set_sample_file
    add esp, 0xc
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_1a88
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_1a88:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_1aae
aildebug_at_1a99:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_1aae:
    cmp edx, 0xe
    jb aildebug_at_1a99
    {noimm8s} mov edx, 1
    jmp aildebug_at_1acf
aildebug_at_1aba:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_1acf:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_1aba
aildebug_at_1ad7:
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20440
aildebug_at_1add:
    mov edi, dword ptr [_file]
    push edi
    {disp32} jmp aildebug_at_0844
_AIL_set_sample_address:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1b29
    cmp edx, 1
    je aildebug_at_1b10
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1b29
aildebug_at_1b10:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1b29
    call TIME_write_
    test eax, eax
    je aildebug_at_1b29
    {noimm8s} mov eax, 1
    jmp aildebug_at_1b2b
aildebug_at_1b29:
    xor eax, eax
aildebug_at_1b2b:
    test eax, eax
    je aildebug_at_1b52
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 21410
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_1b52:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_set_sample_address
    {disp32} jmp aildebug_at_06ae
_AIL_set_sample_type:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1bab
    cmp edx, 1
    je aildebug_at_1b92
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1bab
aildebug_at_1b92:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1bab
    call TIME_write_
    test eax, eax
    je aildebug_at_1bab
    {noimm8s} mov eax, 1
    jmp aildebug_at_1bad
aildebug_at_1bab:
    xor eax, eax
aildebug_at_1bad:
    test eax, eax
    je aildebug_at_1bd4
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 21448
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_1bd4:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_set_sample_type
    {disp32} jmp aildebug_at_06ae
_AIL_start_sample:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1c2c
    cmp edx, 1
    je aildebug_at_1c13
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1c2c
aildebug_at_1c13:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1c2c
    call TIME_write_
    test eax, eax
    je aildebug_at_1c2c
    {noimm8s} mov eax, 1
    jmp aildebug_at_1c2e
aildebug_at_1c2c:
    xor eax, eax
aildebug_at_1c2e:
    test eax, eax
    je aildebug_at_1c4b
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21481
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_1c4b:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_start_sample
    {disp32} jmp aildebug_at_0723
_AIL_stop_sample:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1c99
    cmp edx, 1
    je aildebug_at_1c80
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1c99
aildebug_at_1c80:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1c99
    call TIME_write_
    test eax, eax
    je aildebug_at_1c99
    {noimm8s} mov eax, 1
    jmp aildebug_at_1c9b
aildebug_at_1c99:
    xor eax, eax
aildebug_at_1c9b:
    test eax, eax
    je aildebug_at_1cb8
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21505
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_1cb8:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_stop_sample
    {disp32} jmp aildebug_at_0723
_AIL_resume_sample:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1d06
    cmp edx, 1
    je aildebug_at_1ced
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1d06
aildebug_at_1ced:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1d06
    call TIME_write_
    test eax, eax
    je aildebug_at_1d06
    {noimm8s} mov eax, 1
    jmp aildebug_at_1d08
aildebug_at_1d06:
    xor eax, eax
aildebug_at_1d08:
    test eax, eax
    je aildebug_at_1d25
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21528
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_1d25:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_resume_sample
    {disp32} jmp aildebug_at_0723
_AIL_end_sample:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1d73
    cmp edx, 1
    je aildebug_at_1d5a
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1d73
aildebug_at_1d5a:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1d73
    call TIME_write_
    test eax, eax
    je aildebug_at_1d73
    {noimm8s} mov eax, 1
    jmp aildebug_at_1d75
aildebug_at_1d73:
    xor eax, eax
aildebug_at_1d75:
    test eax, eax
    je aildebug_at_1d92
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21553
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_1d92:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_end_sample
    {disp32} jmp aildebug_at_0723
_AIL_set_sample_playback_rate:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1de0
    cmp edx, 1
    je aildebug_at_1dc7
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1de0
aildebug_at_1dc7:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1de0
    call TIME_write_
    test eax, eax
    je aildebug_at_1de0
    {noimm8s} mov eax, 1
    jmp aildebug_at_1de2
aildebug_at_1de0:
    xor eax, eax
aildebug_at_1de2:
    test eax, eax
    je aildebug_at_1e03
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 21575
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_1e03:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_set_sample_playback_rate
    {disp32} jmp aildebug_at_0629
_AIL_set_sample_volume:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1e56
    cmp edx, 1
    je aildebug_at_1e3d
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1e56
aildebug_at_1e3d:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1e56
    call TIME_write_
    test eax, eax
    je aildebug_at_1e56
    {noimm8s} mov eax, 1
    jmp aildebug_at_1e58
aildebug_at_1e56:
    xor eax, eax
aildebug_at_1e58:
    test eax, eax
    je aildebug_at_1e79
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 21614
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_1e79:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_set_sample_volume
    {disp32} jmp aildebug_at_0629
_AIL_set_sample_pan:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1ecc
    cmp edx, 1
    je aildebug_at_1eb3
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1ecc
aildebug_at_1eb3:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1ecc
    call TIME_write_
    test eax, eax
    je aildebug_at_1ecc
    {noimm8s} mov eax, 1
    jmp aildebug_at_1ece
aildebug_at_1ecc:
    xor eax, eax
aildebug_at_1ece:
    test eax, eax
    je aildebug_at_1eef
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 21646
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_1eef:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_set_sample_pan
    {disp32} jmp aildebug_at_0629
_AIL_set_sample_loop_count:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1f42
    cmp edx, 1
    je aildebug_at_1f29
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1f42
aildebug_at_1f29:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1f42
    call TIME_write_
    test eax, eax
    je aildebug_at_1f42
    {noimm8s} mov eax, 1
    jmp aildebug_at_1f44
aildebug_at_1f42:
    xor eax, eax
aildebug_at_1f44:
    test eax, eax
    je aildebug_at_1f65
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 21675
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_1f65:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_set_sample_loop_count
    {disp32} jmp aildebug_at_0629
_AIL_sample_status:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_1fb9
    cmp edx, 1
    je aildebug_at_1fa0
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_1fb9
aildebug_at_1fa0:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_1fb9
    call TIME_write_
    test eax, eax
    je aildebug_at_1fb9
    {noimm8s} mov eax, 1
    jmp aildebug_at_1fbb
aildebug_at_1fb9:
    xor eax, eax
aildebug_at_1fbb:
    test eax, eax
    je aildebug_at_1fd8
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21711
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_1fd8:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sample_status
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_200a
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_200a:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_2030
aildebug_at_201b:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2030:
    cmp edx, 0xe
    jb aildebug_at_201b
    {noimm8s} mov edx, 1
    jmp aildebug_at_2051
aildebug_at_203c:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2051:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_203c
    {disp32} jmp aildebug_at_0d03
_AIL_sample_playback_rate:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_209e
    cmp edx, 1
    je aildebug_at_2085
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_209e
aildebug_at_2085:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_209e
    call TIME_write_
    test eax, eax
    je aildebug_at_209e
    {noimm8s} mov eax, 1
    jmp aildebug_at_20a0
aildebug_at_209e:
    xor eax, eax
aildebug_at_20a0:
    test eax, eax
    je aildebug_at_20bd
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21736
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_20bd:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sample_playback_rate
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_20ef
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_20ef:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_2115
aildebug_at_2100:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2115:
    cmp edx, 0xe
    jb aildebug_at_2100
    {noimm8s} mov edx, 1
    jmp aildebug_at_2136
aildebug_at_2121:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2136:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_2121
aildebug_at_213e:
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20440
aildebug_at_2144:
    mov eax, dword ptr [_file]
    push eax
    {disp32} jmp aildebug_at_0844
_AIL_sample_volume:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_218f
    cmp edx, 1
    je aildebug_at_2176
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_218f
aildebug_at_2176:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_218f
    call TIME_write_
    test eax, eax
    je aildebug_at_218f
    {noimm8s} mov eax, 1
    jmp aildebug_at_2191
aildebug_at_218f:
    xor eax, eax
aildebug_at_2191:
    test eax, eax
    je aildebug_at_21ae
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21768
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_21ae:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sample_volume
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_21e0
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_21e0:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_2206
aildebug_at_21f1:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2206:
    cmp edx, 0xe
    jb aildebug_at_21f1
    {noimm8s} mov edx, 1
    jmp aildebug_at_2227
aildebug_at_2212:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2227:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_2212
    {disp32} jmp aildebug_at_213e
_AIL_sample_pan:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2274
    cmp edx, 1
    je aildebug_at_225b
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2274
aildebug_at_225b:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2274
    call TIME_write_
    test eax, eax
    je aildebug_at_2274
    {noimm8s} mov eax, 1
    jmp aildebug_at_2276
aildebug_at_2274:
    xor eax, eax
aildebug_at_2276:
    test eax, eax
    je aildebug_at_2293
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21793
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_2293:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sample_pan
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_22c5
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_22c5:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_22eb
aildebug_at_22d6:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_22eb:
    cmp edx, 0xe
    jb aildebug_at_22d6
    {noimm8s} mov edx, 1
    jmp aildebug_at_230c
aildebug_at_22f7:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_230c:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_22f7
    {disp32} jmp aildebug_at_213e
_AIL_sample_loop_count:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2359
    cmp edx, 1
    je aildebug_at_2340
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2359
aildebug_at_2340:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2359
    call TIME_write_
    test eax, eax
    je aildebug_at_2359
    {noimm8s} mov eax, 1
    jmp aildebug_at_235b
aildebug_at_2359:
    xor eax, eax
aildebug_at_235b:
    test eax, eax
    je aildebug_at_2378
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21815
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_2378:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sample_loop_count
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_23aa
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_23aa:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_23d0
aildebug_at_23bb:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_23d0:
    cmp edx, 0xe
    jb aildebug_at_23bb
    {noimm8s} mov edx, 1
    jmp aildebug_at_23f1
aildebug_at_23dc:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_23f1:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_23dc
    {disp32} jmp aildebug_at_213e
_AIL_install_DIG_driver_image:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_243e
    cmp edx, 1
    je aildebug_at_2425
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_243e
aildebug_at_2425:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_243e
    call TIME_write_
    test eax, eax
    je aildebug_at_243e
    {noimm8s} mov eax, 1
    jmp aildebug_at_2440
aildebug_at_243e:
    xor eax, eax
aildebug_at_2440:
    test eax, eax
    je aildebug_at_2467
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 21844
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_2467:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_install_DIG_driver_image
    add esp, 0xc
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_24a3
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_24a3:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_24c9
aildebug_at_24b4:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_24c9:
    cmp edx, 0xe
    jb aildebug_at_24b4
    {noimm8s} mov edx, 1
    jmp aildebug_at_24ea
aildebug_at_24d5:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_24ea:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_24d5
    {disp32} jmp aildebug_at_15c6
_AIL_minimum_sample_buffer_size:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2537
    cmp edx, 1
    je aildebug_at_251e
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2537
aildebug_at_251e:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2537
    call TIME_write_
    test eax, eax
    je aildebug_at_2537
    {noimm8s} mov eax, 1
    jmp aildebug_at_2539
aildebug_at_2537:
    xor eax, eax
aildebug_at_2539:
    test eax, eax
    je aildebug_at_2560
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 21888
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_2560:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_minimum_sample_buffer_size
    add esp, 0xc
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_259c
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_259c:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_25c2
aildebug_at_25ad:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_25c2:
    cmp edx, 0xe
    jb aildebug_at_25ad
    {noimm8s} mov edx, 1
    jmp aildebug_at_25e3
aildebug_at_25ce:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_25e3:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_25ce
    {disp32} jmp aildebug_at_1ad7
_AIL_sample_buffer_ready:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2630
    cmp edx, 1
    je aildebug_at_2617
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2630
aildebug_at_2617:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2630
    call TIME_write_
    test eax, eax
    je aildebug_at_2630
    {noimm8s} mov eax, 1
    jmp aildebug_at_2632
aildebug_at_2630:
    xor eax, eax
aildebug_at_2632:
    test eax, eax
    je aildebug_at_264f
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 21932
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_264f:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sample_buffer_ready
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_2681
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_2681:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_26a7
aildebug_at_2692:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_26a7:
    cmp edx, 0xe
    jb aildebug_at_2692
    {noimm8s} mov edx, 1
    jmp aildebug_at_26c8
aildebug_at_26b3:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_26c8:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_26b3
    {disp32} jmp aildebug_at_213e
_AIL_load_sample_buffer:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2715
    cmp edx, 1
    je aildebug_at_26fc
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2715
aildebug_at_26fc:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2715
    call TIME_write_
    test eax, eax
    je aildebug_at_2715
    {noimm8s} mov eax, 1
    jmp aildebug_at_2717
aildebug_at_2715:
    xor eax, eax
aildebug_at_2717:
    test eax, eax
    je aildebug_at_2743
    mov edi, dword ptr [esp + 0x1c]
    push edi
    mov ebp, dword ptr [esp + 0x1c]
    push ebp
    mov eax, dword ptr [esp + 0x1c]
    push eax
    mov edx, dword ptr [esp + 0x1c]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 21963
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 0x18
aildebug_at_2743:
    mov ecx, dword ptr [esp + 0x1c]
    push ecx
    mov esi, dword ptr [esp + 0x1c]
    push esi
    mov edi, dword ptr [esp + 0x1c]
    push edi
    mov ebp, dword ptr [esp + 0x1c]
    push ebp
    call _AIL_API_load_sample_buffer
aildebug_at_275c:
    add esp, 0x10
    {disp32} jmp aildebug_at_06b1
_AIL_set_sample_position:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_27a3
    cmp edx, 1
    je aildebug_at_278a
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_27a3
aildebug_at_278a:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_27a3
    call TIME_write_
    test eax, eax
    je aildebug_at_27a3
    {noimm8s} mov eax, 1
    jmp aildebug_at_27a5
aildebug_at_27a3:
    xor eax, eax
aildebug_at_27a5:
    test eax, eax
    je aildebug_at_27c6
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 22004
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_27c6:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_set_sample_position
    {disp32} jmp aildebug_at_0629
_AIL_sample_position:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_281a
    cmp edx, 1
    je aildebug_at_2801
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_281a
aildebug_at_2801:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_281a
    call TIME_write_
    test eax, eax
    je aildebug_at_281a
    {noimm8s} mov eax, 1
    jmp aildebug_at_281c
aildebug_at_281a:
    xor eax, eax
aildebug_at_281c:
    test eax, eax
    je aildebug_at_2839
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22038
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_2839:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sample_position
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_286b
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_286b:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_2891
aildebug_at_287c:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2891:
    cmp edx, 0xe
    jb aildebug_at_287c
    {noimm8s} mov edx, 1
    jmp aildebug_at_28b2
aildebug_at_289d:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_28b2:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_289d
    {disp32} jmp aildebug_at_0d03
_AIL_register_SOB_callback:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_28ff
    cmp edx, 1
    je aildebug_at_28e6
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_28ff
aildebug_at_28e6:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_28ff
    call TIME_write_
    test eax, eax
    je aildebug_at_28ff
    {noimm8s} mov eax, 1
    jmp aildebug_at_2901
aildebug_at_28ff:
    xor eax, eax
aildebug_at_2901:
    test eax, eax
    je aildebug_at_2922
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 22065
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_2922:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_register_SOB_callback
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_2959
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_2959:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_297e
aildebug_at_296a:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_297e:
    cmp edx, 0xe
    jb aildebug_at_296a
    {noimm8s} mov edx, 1
    jmp aildebug_at_299f
aildebug_at_298a:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_299f:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_298a
    {disp32} jmp aildebug_at_147b
_AIL_register_EOB_callback:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_29ec
    cmp edx, 1
    je aildebug_at_29d3
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_29ec
aildebug_at_29d3:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_29ec
    call TIME_write_
    test eax, eax
    je aildebug_at_29ec
    {noimm8s} mov eax, 1
    jmp aildebug_at_29ee
aildebug_at_29ec:
    xor eax, eax
aildebug_at_29ee:
    test eax, eax
    je aildebug_at_2a0f
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 22103
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_2a0f:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_register_EOB_callback
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_2a46
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_2a46:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_2a6b
aildebug_at_2a57:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2a6b:
    cmp edx, 0xe
    jb aildebug_at_2a57
    {noimm8s} mov edx, 1
    jmp aildebug_at_2a8c
aildebug_at_2a77:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2a8c:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_2a77
    {disp32} jmp aildebug_at_147b
_AIL_register_EOS_callback:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2ad9
    cmp edx, 1
    je aildebug_at_2ac0
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2ad9
aildebug_at_2ac0:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2ad9
    call TIME_write_
    test eax, eax
    je aildebug_at_2ad9
    {noimm8s} mov eax, 1
    jmp aildebug_at_2adb
aildebug_at_2ad9:
    xor eax, eax
aildebug_at_2adb:
    test eax, eax
    je aildebug_at_2afc
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 22141
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_2afc:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_register_EOS_callback
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_2b33
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_2b33:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_2b58
aildebug_at_2b44:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2b58:
    cmp edx, 0xe
    jb aildebug_at_2b44
    {noimm8s} mov edx, 1
    jmp aildebug_at_2b79
aildebug_at_2b64:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2b79:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_2b64
    {disp32} jmp aildebug_at_147b
_AIL_register_EOF_callback:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2bc6
    cmp edx, 1
    je aildebug_at_2bad
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2bc6
aildebug_at_2bad:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2bc6
    call TIME_write_
    test eax, eax
    je aildebug_at_2bc6
    {noimm8s} mov eax, 1
    jmp aildebug_at_2bc8
aildebug_at_2bc6:
    xor eax, eax
aildebug_at_2bc8:
    test eax, eax
    je aildebug_at_2be9
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 22179
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_2be9:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_register_EOF_callback
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_2c20
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_2c20:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_2c45
aildebug_at_2c31:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2c45:
    cmp edx, 0xe
    jb aildebug_at_2c31
    {noimm8s} mov edx, 1
    jmp aildebug_at_2c66
aildebug_at_2c51:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2c66:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_2c51
    {disp32} jmp aildebug_at_147b
_AIL_set_sample_user_data:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2cb3
    cmp edx, 1
    je aildebug_at_2c9a
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2cb3
aildebug_at_2c9a:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2cb3
    call TIME_write_
    test eax, eax
    je aildebug_at_2cb3
    {noimm8s} mov eax, 1
    jmp aildebug_at_2cb5
aildebug_at_2cb3:
    xor eax, eax
aildebug_at_2cb5:
    test eax, eax
    je aildebug_at_2cdc
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 22217
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_2cdc:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_set_sample_user_data
    {disp32} jmp aildebug_at_06ae
_AIL_sample_user_data:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2d35
    cmp edx, 1
    je aildebug_at_2d1c
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2d35
aildebug_at_2d1c:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2d35
    call TIME_write_
    test eax, eax
    je aildebug_at_2d35
    {noimm8s} mov eax, 1
    jmp aildebug_at_2d37
aildebug_at_2d35:
    xor eax, eax
aildebug_at_2d37:
    test eax, eax
    je aildebug_at_2d58
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 22255
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_2d58:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_sample_user_data
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_2d8f
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_2d8f:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_2db4
aildebug_at_2da0:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2db4:
    cmp edx, 0xe
    jb aildebug_at_2da0
    {noimm8s} mov edx, 1
    jmp aildebug_at_2dd5
aildebug_at_2dc0:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2dd5:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_2dc0
    {disp32} jmp aildebug_at_04b1
_AIL_active_sample_count:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2e22
    cmp edx, 1
    je aildebug_at_2e09
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2e22
aildebug_at_2e09:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2e22
    call TIME_write_
    test eax, eax
    je aildebug_at_2e22
    {noimm8s} mov eax, 1
    jmp aildebug_at_2e24
aildebug_at_2e22:
    xor eax, eax
aildebug_at_2e24:
    test eax, eax
    je aildebug_at_2e41
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22286
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_2e41:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_active_sample_count
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_2e73
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_2e73:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_2e99
aildebug_at_2e84:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2e99:
    cmp edx, 0xe
    jb aildebug_at_2e84
    {noimm8s} mov edx, 1
    jmp aildebug_at_2eba
aildebug_at_2ea5:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2eba:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_2ea5
    {disp32} jmp aildebug_at_213e
_AIL_install_MDI_INI:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2f07
    cmp edx, 1
    je aildebug_at_2eee
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2f07
aildebug_at_2eee:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2f07
    call TIME_write_
    test eax, eax
    je aildebug_at_2f07
    {noimm8s} mov eax, 1
    jmp aildebug_at_2f09
aildebug_at_2f07:
    xor eax, eax
aildebug_at_2f09:
    test eax, eax
    je aildebug_at_2f21
    {noimm8s} push OFFSET FLAT:__nullarea + 22317
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
aildebug_at_2f21:
    call _AIL_API_install_MDI_INI
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_2f4b
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_2f4b:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_2f71
aildebug_at_2f5c:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2f71:
    cmp edx, 0xe
    jb aildebug_at_2f5c
    {noimm8s} mov edx, 1
    jmp aildebug_at_2f92
aildebug_at_2f7d:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_2f92:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_2f7d
    {disp32} jmp aildebug_at_15c6
_AIL_install_MDI_driver_file:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_2fdf
    cmp edx, 1
    je aildebug_at_2fc6
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_2fdf
aildebug_at_2fc6:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_2fdf
    call TIME_write_
    test eax, eax
    je aildebug_at_2fdf
    {noimm8s} mov eax, 1
    jmp aildebug_at_2fe1
aildebug_at_2fdf:
    xor eax, eax
aildebug_at_2fe1:
    test eax, eax
    je aildebug_at_3002
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 22340
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_3002:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_install_MDI_driver_file
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_3039
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_3039:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_305e
aildebug_at_304a:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_305e:
    cmp edx, 0xe
    jb aildebug_at_304a
    {noimm8s} mov edx, 1
    jmp aildebug_at_307f
aildebug_at_306a:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_307f:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_306a
    {disp32} jmp aildebug_at_147b
_AIL_uninstall_MDI_driver:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_30cb
    cmp edx, 1
    je aildebug_at_30b2
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_30cb
aildebug_at_30b2:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_30cb
    call TIME_write_
    test eax, eax
    je aildebug_at_30cb
    {noimm8s} mov eax, 1
    jmp aildebug_at_30cd
aildebug_at_30cb:
    xor eax, eax
aildebug_at_30cd:
    test eax, eax
    je aildebug_at_30ea
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22378
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_30ea:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_uninstall_MDI_driver
    {disp32} jmp aildebug_at_0723
_AIL_allocate_sequence_handle:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3139
    cmp edx, 1
    je aildebug_at_3120
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3139
aildebug_at_3120:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3139
    call TIME_write_
    test eax, eax
    je aildebug_at_3139
    {noimm8s} mov eax, 1
    jmp aildebug_at_313b
aildebug_at_3139:
    xor eax, eax
aildebug_at_313b:
    test eax, eax
    je aildebug_at_3158
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22410
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_3158:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_allocate_sequence_handle
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_318a
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_318a:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_31b0
aildebug_at_319b:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_31b0:
    cmp edx, 0xe
    jb aildebug_at_319b
    {noimm8s} mov edx, 1
    jmp aildebug_at_31d1
aildebug_at_31bc:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_31d1:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_31bc
    {disp32} jmp aildebug_at_05ad
_AIL_release_sequence_handle:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_321d
    cmp edx, 1
    je aildebug_at_3204
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_321d
aildebug_at_3204:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_321d
    call TIME_write_
    test eax, eax
    je aildebug_at_321d
    {noimm8s} mov eax, 1
    jmp aildebug_at_321f
aildebug_at_321d:
    xor eax, eax
aildebug_at_321f:
    test eax, eax
    je aildebug_at_323c
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22446
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_323c:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_release_sequence_handle
    {disp32} jmp aildebug_at_0723
_AIL_init_sequence:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_328b
    cmp edx, 1
    je aildebug_at_3272
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_328b
aildebug_at_3272:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_328b
    call TIME_write_
    test eax, eax
    je aildebug_at_328b
    {noimm8s} mov eax, 1
    jmp aildebug_at_328d
aildebug_at_328b:
    xor eax, eax
aildebug_at_328d:
    test eax, eax
    je aildebug_at_32b4
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 22481
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_32b4:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_init_sequence
    add esp, 0xc
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_32f0
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_32f0:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_3316
aildebug_at_3301:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3316:
    cmp edx, 0xe
    jb aildebug_at_3301
    {noimm8s} mov edx, 1
    jmp aildebug_at_3337
aildebug_at_3322:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3337:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_3322
    {disp32} jmp aildebug_at_1ad7
_AIL_start_sequence:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3383
    cmp edx, 1
    je aildebug_at_336a
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3383
aildebug_at_336a:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3383
    call TIME_write_
    test eax, eax
    je aildebug_at_3383
    {noimm8s} mov eax, 1
    jmp aildebug_at_3385
aildebug_at_3383:
    xor eax, eax
aildebug_at_3385:
    test eax, eax
    je aildebug_at_33a2
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22514
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_33a2:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_start_sequence
    {disp32} jmp aildebug_at_0723
_AIL_stop_sequence:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_33f0
    cmp edx, 1
    je aildebug_at_33d7
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_33f0
aildebug_at_33d7:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_33f0
    call TIME_write_
    test eax, eax
    je aildebug_at_33f0
    {noimm8s} mov eax, 1
    jmp aildebug_at_33f2
aildebug_at_33f0:
    xor eax, eax
aildebug_at_33f2:
    test eax, eax
    je aildebug_at_340f
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22540
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_340f:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_stop_sequence
    {disp32} jmp aildebug_at_0723
_AIL_resume_sequence:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_345d
    cmp edx, 1
    je aildebug_at_3444
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_345d
aildebug_at_3444:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_345d
    call TIME_write_
    test eax, eax
    je aildebug_at_345d
    {noimm8s} mov eax, 1
    jmp aildebug_at_345f
aildebug_at_345d:
    xor eax, eax
aildebug_at_345f:
    test eax, eax
    je aildebug_at_347c
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22565
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_347c:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_resume_sequence
    {disp32} jmp aildebug_at_0723
_AIL_end_sequence:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_34ca
    cmp edx, 1
    je aildebug_at_34b1
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_34ca
aildebug_at_34b1:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_34ca
    call TIME_write_
    test eax, eax
    je aildebug_at_34ca
    {noimm8s} mov eax, 1
    jmp aildebug_at_34cc
aildebug_at_34ca:
    xor eax, eax
aildebug_at_34cc:
    test eax, eax
    je aildebug_at_34e9
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22592
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_34e9:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_end_sequence
    {disp32} jmp aildebug_at_0723
_AIL_set_sequence_tempo:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3538
    cmp edx, 1
    je aildebug_at_351f
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3538
aildebug_at_351f:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3538
    call TIME_write_
    test eax, eax
    je aildebug_at_3538
    {noimm8s} mov eax, 1
    jmp aildebug_at_353a
aildebug_at_3538:
    xor eax, eax
aildebug_at_353a:
    test eax, eax
    je aildebug_at_3561
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 22616
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_3561:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_set_sequence_tempo
    {disp32} jmp aildebug_at_06ae
_AIL_set_sequence_volume:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_35ba
    cmp edx, 1
    je aildebug_at_35a1
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_35ba
aildebug_at_35a1:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_35ba
    call TIME_write_
    test eax, eax
    je aildebug_at_35ba
    {noimm8s} mov eax, 1
    jmp aildebug_at_35bc
aildebug_at_35ba:
    xor eax, eax
aildebug_at_35bc:
    test eax, eax
    je aildebug_at_35e3
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 22652
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_35e3:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_set_sequence_volume
    {disp32} jmp aildebug_at_06ae
_AIL_set_sequence_loop_count:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_363b
    cmp edx, 1
    je aildebug_at_3622
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_363b
aildebug_at_3622:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_363b
    call TIME_write_
    test eax, eax
    je aildebug_at_363b
    {noimm8s} mov eax, 1
    jmp aildebug_at_363d
aildebug_at_363b:
    xor eax, eax
aildebug_at_363d:
    test eax, eax
    je aildebug_at_365e
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 22689
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_365e:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_set_sequence_loop_count
    {disp32} jmp aildebug_at_0629
_AIL_sequence_status:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_36b2
    cmp edx, 1
    je aildebug_at_3699
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_36b2
aildebug_at_3699:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_36b2
    call TIME_write_
    test eax, eax
    je aildebug_at_36b2
    {noimm8s} mov eax, 1
    jmp aildebug_at_36b4
aildebug_at_36b2:
    xor eax, eax
aildebug_at_36b4:
    test eax, eax
    je aildebug_at_36d1
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22727
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_36d1:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sequence_status
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_3703
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_3703:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_3729
aildebug_at_3714:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3729:
    cmp edx, 0xe
    jb aildebug_at_3714
    {noimm8s} mov edx, 1
    jmp aildebug_at_374a
aildebug_at_3735:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_374a:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_3735
    {disp32} jmp aildebug_at_0d03
_AIL_sequence_tempo:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3797
    cmp edx, 1
    je aildebug_at_377e
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3797
aildebug_at_377e:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3797
    call TIME_write_
    test eax, eax
    je aildebug_at_3797
    {noimm8s} mov eax, 1
    jmp aildebug_at_3799
aildebug_at_3797:
    xor eax, eax
aildebug_at_3799:
    test eax, eax
    je aildebug_at_37b6
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22754
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_37b6:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sequence_tempo
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_37e8
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_37e8:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_380e
aildebug_at_37f9:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_380e:
    cmp edx, 0xe
    jb aildebug_at_37f9
    {noimm8s} mov edx, 1
    jmp aildebug_at_382f
aildebug_at_381a:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_382f:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_381a
    {disp32} jmp aildebug_at_213e
_AIL_sequence_volume:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_387c
    cmp edx, 1
    je aildebug_at_3863
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_387c
aildebug_at_3863:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_387c
    call TIME_write_
    test eax, eax
    je aildebug_at_387c
    {noimm8s} mov eax, 1
    jmp aildebug_at_387e
aildebug_at_387c:
    xor eax, eax
aildebug_at_387e:
    test eax, eax
    je aildebug_at_389b
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22780
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_389b:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sequence_volume
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_38cd
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_38cd:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_38f3
aildebug_at_38de:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_38f3:
    cmp edx, 0xe
    jb aildebug_at_38de
    {noimm8s} mov edx, 1
    jmp aildebug_at_3914
aildebug_at_38ff:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3914:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_38ff
    {disp32} jmp aildebug_at_213e
_AIL_sequence_loop_count:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3961
    cmp edx, 1
    je aildebug_at_3948
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3961
aildebug_at_3948:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3961
    call TIME_write_
    test eax, eax
    je aildebug_at_3961
    {noimm8s} mov eax, 1
    jmp aildebug_at_3963
aildebug_at_3961:
    xor eax, eax
aildebug_at_3963:
    test eax, eax
    je aildebug_at_3980
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22807
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_3980:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_sequence_loop_count
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_39b2
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_39b2:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_39d8
aildebug_at_39c3:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_39d8:
    cmp edx, 0xe
    jb aildebug_at_39c3
    {noimm8s} mov edx, 1
    jmp aildebug_at_39f9
aildebug_at_39e4:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_39f9:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_39e4
    {disp32} jmp aildebug_at_213e
_AIL_install_MDI_driver_image:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3a46
    cmp edx, 1
    je aildebug_at_3a2d
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3a46
aildebug_at_3a2d:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3a46
    call TIME_write_
    test eax, eax
    je aildebug_at_3a46
    {noimm8s} mov eax, 1
    jmp aildebug_at_3a48
aildebug_at_3a46:
    xor eax, eax
aildebug_at_3a48:
    test eax, eax
    je aildebug_at_3a6f
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 22838
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_3a6f:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_install_MDI_driver_image
    add esp, 0xc
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_3aab
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_3aab:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_3ad1
aildebug_at_3abc:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3ad1:
    cmp edx, 0xe
    jb aildebug_at_3abc
    {noimm8s} mov edx, 1
    jmp aildebug_at_3af2
aildebug_at_3add:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3af2:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_3add
    {disp32} jmp aildebug_at_15c6
_AIL_set_GTL_filename_prefix:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3b3e
    cmp edx, 1
    je aildebug_at_3b25
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3b3e
aildebug_at_3b25:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3b3e
    call TIME_write_
    test eax, eax
    je aildebug_at_3b3e
    {noimm8s} mov eax, 1
    jmp aildebug_at_3b40
aildebug_at_3b3e:
    xor eax, eax
aildebug_at_3b40:
    test eax, eax
    je aildebug_at_3b5d
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 22882
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_3b5d:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_set_GTL_filename_prefix
    {disp32} jmp aildebug_at_0723
_AIL_timbre_status:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3bac
    cmp edx, 1
    je aildebug_at_3b93
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3bac
aildebug_at_3b93:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3bac
    call TIME_write_
    test eax, eax
    je aildebug_at_3bac
    {noimm8s} mov eax, 1
    jmp aildebug_at_3bae
aildebug_at_3bac:
    xor eax, eax
aildebug_at_3bae:
    test eax, eax
    je aildebug_at_3bd5
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 22915
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_3bd5:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_timbre_status
    add esp, 0xc
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_3c11
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_3c11:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_3c37
aildebug_at_3c22:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3c37:
    cmp edx, 0xe
    jb aildebug_at_3c22
    {noimm8s} mov edx, 1
    jmp aildebug_at_3c58
aildebug_at_3c43:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3c58:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_3c43
    {disp32} jmp aildebug_at_1ad7
_AIL_install_timbre:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3ca5
    cmp edx, 1
    je aildebug_at_3c8c
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3ca5
aildebug_at_3c8c:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3ca5
    call TIME_write_
    test eax, eax
    je aildebug_at_3ca5
    {noimm8s} mov eax, 1
    jmp aildebug_at_3ca7
aildebug_at_3ca5:
    xor eax, eax
aildebug_at_3ca7:
    test eax, eax
    je aildebug_at_3cce
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 22946
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_3cce:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_install_timbre
    add esp, 0xc
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_3d0a
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_3d0a:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_3d30
aildebug_at_3d1b:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3d30:
    cmp edx, 0xe
    jb aildebug_at_3d1b
    {noimm8s} mov edx, 1
    jmp aildebug_at_3d51
aildebug_at_3d3c:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3d51:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_3d3c
    {disp32} jmp aildebug_at_1ad7
_AIL_protect_timbre:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3d9e
    cmp edx, 1
    je aildebug_at_3d85
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3d9e
aildebug_at_3d85:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3d9e
    call TIME_write_
    test eax, eax
    je aildebug_at_3d9e
    {noimm8s} mov eax, 1
    jmp aildebug_at_3da0
aildebug_at_3d9e:
    xor eax, eax
aildebug_at_3da0:
    test eax, eax
    je aildebug_at_3dc7
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 22978
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_3dc7:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_protect_timbre
    {disp32} jmp aildebug_at_06ae
_AIL_unprotect_timbre:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3e20
    cmp edx, 1
    je aildebug_at_3e07
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3e20
aildebug_at_3e07:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3e20
    call TIME_write_
    test eax, eax
    je aildebug_at_3e20
    {noimm8s} mov eax, 1
    jmp aildebug_at_3e22
aildebug_at_3e20:
    xor eax, eax
aildebug_at_3e22:
    test eax, eax
    je aildebug_at_3e49
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 23010
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_3e49:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_unprotect_timbre
    {disp32} jmp aildebug_at_06ae
_AIL_active_sequence_count:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3ea2
    cmp edx, 1
    je aildebug_at_3e89
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3ea2
aildebug_at_3e89:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3ea2
    call TIME_write_
    test eax, eax
    je aildebug_at_3ea2
    {noimm8s} mov eax, 1
    jmp aildebug_at_3ea4
aildebug_at_3ea2:
    xor eax, eax
aildebug_at_3ea4:
    test eax, eax
    je aildebug_at_3ec1
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 23044
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_3ec1:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_active_sequence_count
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_3ef3
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_3ef3:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_3f19
aildebug_at_3f04:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3f19:
    cmp edx, 0xe
    jb aildebug_at_3f04
    {noimm8s} mov edx, 1
    jmp aildebug_at_3f3a
aildebug_at_3f25:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_3f3a:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_3f25
    {disp32} jmp aildebug_at_213e
_AIL_controller_value:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_3f87
    cmp edx, 1
    je aildebug_at_3f6e
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_3f87
aildebug_at_3f6e:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_3f87
    call TIME_write_
    test eax, eax
    je aildebug_at_3f87
    {noimm8s} mov eax, 1
    jmp aildebug_at_3f89
aildebug_at_3f87:
    xor eax, eax
aildebug_at_3f89:
    test eax, eax
    je aildebug_at_3fb0
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 23077
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_3fb0:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_controller_value
    add esp, 0xc
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_3fec
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_3fec:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_4012
aildebug_at_3ffd:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4012:
    cmp edx, 0xe
    jb aildebug_at_3ffd
    {noimm8s} mov edx, 1
    jmp aildebug_at_4033
aildebug_at_401e:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4033:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_401e
    {disp32} jmp aildebug_at_1ad7
_AIL_channel_notes:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4080
    cmp edx, 1
    je aildebug_at_4067
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4080
aildebug_at_4067:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4080
    call TIME_write_
    test eax, eax
    je aildebug_at_4080
    {noimm8s} mov eax, 1
    jmp aildebug_at_4082
aildebug_at_4080:
    xor eax, eax
aildebug_at_4082:
    test eax, eax
    je aildebug_at_40a3
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23111
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_40a3:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_channel_notes
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_40da
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_40da:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_40ff
aildebug_at_40eb:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_40ff:
    cmp edx, 0xe
    jb aildebug_at_40eb
    {noimm8s} mov edx, 1
    jmp aildebug_at_4120
aildebug_at_410b:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4120:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_410b
    {disp32} jmp aildebug_at_04b1
_AIL_sequence_position:
    push esi
    push edi
    push ebp
    mov edi, dword ptr [esp + 0x14]
    mov esi, dword ptr [esp + 0x18]
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4175
    cmp edx, 1
    je aildebug_at_415c
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4175
aildebug_at_415c:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4175
    call TIME_write_
    test eax, eax
    je aildebug_at_4175
    {noimm8s} mov eax, 1
    jmp aildebug_at_4177
aildebug_at_4175:
    xor eax, eax
aildebug_at_4177:
    test eax, eax
    je aildebug_at_4196
    push esi
    push edi
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 23139
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_4196:
    push esi
    push edi
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    call _AIL_API_sequence_position
    add esp, 0xc
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_06b1
    cmp dword ptr [_indent], 1
    je aildebug_at_41c8
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_06b1
aildebug_at_41c8:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_06b1
    xor edx, edx
    jmp aildebug_at_41ee
aildebug_at_41d9:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_41ee:
    cmp edx, 0xe
    jb aildebug_at_41d9
    {noimm8s} mov edx, 1
    jmp aildebug_at_420f
aildebug_at_41fa:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_420f:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_41fa
    mov eax, dword ptr [edi]
    inc eax
    push eax
    mov eax, dword ptr [esi]
    inc eax
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 23178
    mov esi, dword ptr [_file]
    push esi
    call fprintf_
    {disp32} jmp aildebug_at_275c
_AIL_branch_index:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4274
    cmp edx, 1
    je aildebug_at_425b
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4274
aildebug_at_425b:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4274
    call TIME_write_
    test eax, eax
    je aildebug_at_4274
    {noimm8s} mov eax, 1
    jmp aildebug_at_4276
aildebug_at_4274:
    xor eax, eax
aildebug_at_4276:
    test eax, eax
    je aildebug_at_4297
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23194
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_4297:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_branch_index
    {disp32} jmp aildebug_at_0629
_AIL_register_prefix_callback:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_42eb
    cmp edx, 1
    je aildebug_at_42d2
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_42eb
aildebug_at_42d2:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_42eb
    call TIME_write_
    test eax, eax
    je aildebug_at_42eb
    {noimm8s} mov eax, 1
    jmp aildebug_at_42ed
aildebug_at_42eb:
    xor eax, eax
aildebug_at_42ed:
    test eax, eax
    je aildebug_at_430e
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23221
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_430e:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_register_prefix_callback
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_4345
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_4345:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_436a
aildebug_at_4356:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_436a:
    cmp edx, 0xe
    jb aildebug_at_4356
    {noimm8s} mov edx, 1
    jmp aildebug_at_438b
aildebug_at_4376:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_438b:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_4376
    {disp32} jmp aildebug_at_147b
_AIL_register_trigger_callback:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_43d8
    cmp edx, 1
    je aildebug_at_43bf
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_43d8
aildebug_at_43bf:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_43d8
    call TIME_write_
    test eax, eax
    je aildebug_at_43d8
    {noimm8s} mov eax, 1
    jmp aildebug_at_43da
aildebug_at_43d8:
    xor eax, eax
aildebug_at_43da:
    test eax, eax
    je aildebug_at_43fb
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23262
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_43fb:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_register_trigger_callback
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_4432
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_4432:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_4457
aildebug_at_4443:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4457:
    cmp edx, 0xe
    jb aildebug_at_4443
    {noimm8s} mov edx, 1
    jmp aildebug_at_4478
aildebug_at_4463:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4478:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_4463
    {disp32} jmp aildebug_at_147b
_AIL_register_sequence_callback:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_44c5
    cmp edx, 1
    je aildebug_at_44ac
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_44c5
aildebug_at_44ac:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_44c5
    call TIME_write_
    test eax, eax
    je aildebug_at_44c5
    {noimm8s} mov eax, 1
    jmp aildebug_at_44c7
aildebug_at_44c5:
    xor eax, eax
aildebug_at_44c7:
    test eax, eax
    je aildebug_at_44e8
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23304
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_44e8:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_register_sequence_callback
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_451f
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_451f:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_4544
aildebug_at_4530:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4544:
    cmp edx, 0xe
    jb aildebug_at_4530
    {noimm8s} mov edx, 1
    jmp aildebug_at_4565
aildebug_at_4550:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4565:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_4550
    {disp32} jmp aildebug_at_147b
_AIL_register_event_callback:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_45b2
    cmp edx, 1
    je aildebug_at_4599
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_45b2
aildebug_at_4599:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_45b2
    call TIME_write_
    test eax, eax
    je aildebug_at_45b2
    {noimm8s} mov eax, 1
    jmp aildebug_at_45b4
aildebug_at_45b2:
    xor eax, eax
aildebug_at_45b4:
    test eax, eax
    je aildebug_at_45d5
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23347
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_45d5:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_register_event_callback
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_460c
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_460c:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_4631
aildebug_at_461d:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4631:
    cmp edx, 0xe
    jb aildebug_at_461d
    {noimm8s} mov edx, 1
    jmp aildebug_at_4652
aildebug_at_463d:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4652:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_463d
    {disp32} jmp aildebug_at_147b
_AIL_register_timbre_callback:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_469f
    cmp edx, 1
    je aildebug_at_4686
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_469f
aildebug_at_4686:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_469f
    call TIME_write_
    test eax, eax
    je aildebug_at_469f
    {noimm8s} mov eax, 1
    jmp aildebug_at_46a1
aildebug_at_469f:
    xor eax, eax
aildebug_at_46a1:
    test eax, eax
    je aildebug_at_46c2
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23387
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_46c2:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_register_timbre_callback
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_46f9
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_46f9:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_471e
aildebug_at_470a:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_471e:
    cmp edx, 0xe
    jb aildebug_at_470a
    {noimm8s} mov edx, 1
    jmp aildebug_at_473f
aildebug_at_472a:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_473f:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_472a
    {disp32} jmp aildebug_at_147b
_AIL_set_sequence_user_data:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_478c
    cmp edx, 1
    je aildebug_at_4773
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_478c
aildebug_at_4773:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_478c
    call TIME_write_
    test eax, eax
    je aildebug_at_478c
    {noimm8s} mov eax, 1
    jmp aildebug_at_478e
aildebug_at_478c:
    xor eax, eax
aildebug_at_478e:
    test eax, eax
    je aildebug_at_47b5
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 23428
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_47b5:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_set_sequence_user_data
    {disp32} jmp aildebug_at_06ae
_AIL_sequence_user_data:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_480e
    cmp edx, 1
    je aildebug_at_47f5
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_480e
aildebug_at_47f5:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_480e
    call TIME_write_
    test eax, eax
    je aildebug_at_480e
    {noimm8s} mov eax, 1
    jmp aildebug_at_4810
aildebug_at_480e:
    xor eax, eax
aildebug_at_4810:
    test eax, eax
    je aildebug_at_4831
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23468
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_4831:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_sequence_user_data
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_4868
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_4868:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_488d
aildebug_at_4879:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_488d:
    cmp edx, 0xe
    jb aildebug_at_4879
    {noimm8s} mov edx, 1
    jmp aildebug_at_48ae
aildebug_at_4899:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_48ae:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_4899
    {disp32} jmp aildebug_at_04b1
_AIL_register_ICA_array:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_48fa
    cmp edx, 1
    je aildebug_at_48e1
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_48fa
aildebug_at_48e1:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_48fa
    call TIME_write_
    test eax, eax
    je aildebug_at_48fa
    {noimm8s} mov eax, 1
    jmp aildebug_at_48fc
aildebug_at_48fa:
    xor eax, eax
aildebug_at_48fc:
    test eax, eax
    je aildebug_at_491d
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23501
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_491d:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_register_ICA_array
    {disp32} jmp aildebug_at_0629
_AIL_lock_channel:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4971
    cmp edx, 1
    je aildebug_at_4958
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4971
aildebug_at_4958:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4971
    call TIME_write_
    test eax, eax
    je aildebug_at_4971
    {noimm8s} mov eax, 1
    jmp aildebug_at_4973
aildebug_at_4971:
    xor eax, eax
aildebug_at_4973:
    test eax, eax
    je aildebug_at_4990
    mov edi, dword ptr [esp + 0x10]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 23536
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_4990:
    mov eax, dword ptr [esp + 0x10]
    push eax
    call _AIL_API_lock_channel
    add esp, 4
    mov esi, eax
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_49c2
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_49c2:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_49e8
aildebug_at_49d3:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_49e8:
    cmp edx, 0xe
    jb aildebug_at_49d3
    {noimm8s} mov edx, 1
    jmp aildebug_at_4a09
aildebug_at_49f4:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4a09:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_49f4
    {disp32} jmp aildebug_at_213e
_AIL_release_channel:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4a55
    cmp edx, 1
    je aildebug_at_4a3c
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4a55
aildebug_at_4a3c:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4a55
    call TIME_write_
    test eax, eax
    je aildebug_at_4a55
    {noimm8s} mov eax, 1
    jmp aildebug_at_4a57
aildebug_at_4a55:
    xor eax, eax
aildebug_at_4a57:
    test eax, eax
    je aildebug_at_4a78
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23560
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_4a78:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_release_channel
    {disp32} jmp aildebug_at_0629
_AIL_map_sequence_channel:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4acc
    cmp edx, 1
    je aildebug_at_4ab3
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4acc
aildebug_at_4ab3:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4acc
    call TIME_write_
    test eax, eax
    je aildebug_at_4acc
    {noimm8s} mov eax, 1
    jmp aildebug_at_4ace
aildebug_at_4acc:
    xor eax, eax
aildebug_at_4ace:
    test eax, eax
    je aildebug_at_4af5
    mov edi, dword ptr [esp + 0x18]
    push edi
    mov ebp, dword ptr [esp + 0x18]
    push ebp
    mov eax, dword ptr [esp + 0x18]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 23590
    mov edx, dword ptr [_file]
    push edx
    call fprintf_
    add esp, 0x14
aildebug_at_4af5:
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    mov ecx, dword ptr [esp + 0x18]
    push ecx
    mov esi, dword ptr [esp + 0x18]
    push esi
    call _AIL_API_map_sequence_channel
    {disp32} jmp aildebug_at_06ae
_AIL_true_sequence_channel:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4b4e
    cmp edx, 1
    je aildebug_at_4b35
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4b4e
aildebug_at_4b35:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4b4e
    call TIME_write_
    test eax, eax
    je aildebug_at_4b4e
    {noimm8s} mov eax, 1
    jmp aildebug_at_4b50
aildebug_at_4b4e:
    xor eax, eax
aildebug_at_4b50:
    test eax, eax
    je aildebug_at_4b71
    mov edi, dword ptr [esp + 0x14]
    push edi
    mov ebp, dword ptr [esp + 0x14]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23628
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_4b71:
    mov edx, dword ptr [esp + 0x14]
    push edx
    mov ebx, dword ptr [esp + 0x14]
    push ebx
    call _AIL_API_true_sequence_channel
    mov esi, eax
    add esp, 8
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_4ba8
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_4ba8:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_4bcd
aildebug_at_4bb9:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4bcd:
    cmp edx, 0xe
    jb aildebug_at_4bb9
    {noimm8s} mov edx, 1
    jmp aildebug_at_4bee
aildebug_at_4bd9:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov edi, dword ptr [_file]
    push edi
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4bee:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_4bd9
    {disp32} jmp aildebug_at_04b1
_AIL_send_channel_voice_message:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4c3b
    cmp edx, 1
    je aildebug_at_4c22
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4c3b
aildebug_at_4c22:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4c3b
    call TIME_write_
    test eax, eax
    je aildebug_at_4c3b
    {noimm8s} mov eax, 1
    jmp aildebug_at_4c3d
aildebug_at_4c3b:
    xor eax, eax
aildebug_at_4c3d:
    test eax, eax
    je aildebug_at_4c6e
    mov edi, dword ptr [esp + 0x20]
    push edi
    mov ebp, dword ptr [esp + 0x20]
    push ebp
    mov eax, dword ptr [esp + 0x20]
    push eax
    mov edx, dword ptr [esp + 0x20]
    push edx
    mov ebx, dword ptr [esp + 0x20]
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 23664
    mov ecx, dword ptr [_file]
    push ecx
    call fprintf_
    add esp, 0x1c
aildebug_at_4c6e:
    mov esi, dword ptr [esp + 0x20]
    push esi
    mov edi, dword ptr [esp + 0x20]
    push edi
    mov ebp, dword ptr [esp + 0x20]
    push ebp
    mov eax, dword ptr [esp + 0x20]
    push eax
    mov edx, dword ptr [esp + 0x20]
    push edx
    call _AIL_API_send_channel_voice_message
    add esp, 0x14
    {disp32} jmp aildebug_at_06b1
_AIL_send_sysex_message:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4cd3
    cmp edx, 1
    je aildebug_at_4cba
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4cd3
aildebug_at_4cba:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4cd3
    call TIME_write_
    test eax, eax
    je aildebug_at_4cd3
    {noimm8s} mov eax, 1
    jmp aildebug_at_4cd5
aildebug_at_4cd3:
    xor eax, eax
aildebug_at_4cd5:
    test eax, eax
    je aildebug_at_4cf6
    mov edi, dword ptr [esp + 0x10]
    push edi
    mov ebp, dword ptr [esp + 0x10]
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 23722
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 0x10
aildebug_at_4cf6:
    mov edx, dword ptr [esp + 0x10]
    push edx
    mov ebx, dword ptr [esp + 0x10]
    push ebx
    call _AIL_API_send_sysex_message
    {disp32} jmp aildebug_at_0629
_AIL_create_wave_synthesizer:
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4d4a
    cmp edx, 1
    je aildebug_at_4d31
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4d4a
aildebug_at_4d31:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4d4a
    call TIME_write_
    test eax, eax
    je aildebug_at_4d4a
    {noimm8s} mov eax, 1
    jmp aildebug_at_4d4c
aildebug_at_4d4a:
    xor eax, eax
aildebug_at_4d4c:
    test eax, eax
    je aildebug_at_4d78
    mov edi, dword ptr [esp + 0x1c]
    push edi
    mov ebp, dword ptr [esp + 0x1c]
    push ebp
    mov eax, dword ptr [esp + 0x1c]
    push eax
    mov edx, dword ptr [esp + 0x1c]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 23757
    mov ebx, dword ptr [_file]
    push ebx
    call fprintf_
    add esp, 0x18
aildebug_at_4d78:
    mov ecx, dword ptr [esp + 0x1c]
    push ecx
    mov esi, dword ptr [esp + 0x1c]
    push esi
    mov edi, dword ptr [esp + 0x1c]
    push edi
    mov ebp, dword ptr [esp + 0x1c]
    push ebp
    call _AIL_API_create_wave_synthesizer
    mov esi, eax
    add esp, 0x10
    cmp dword ptr [_debug], 0
    {disp32} je aildebug_at_084c
    cmp dword ptr [_indent], 1
    je aildebug_at_4db9
    cmp dword ptr [_sys_debug], 0
    {disp32} je aildebug_at_084c
aildebug_at_4db9:
    call _AIL_API_background
    test eax, eax
    {disp32} jne aildebug_at_084c
    xor edx, edx
    jmp aildebug_at_4ddf
aildebug_at_4dca:
    {noimm8s} push OFFSET FLAT:__nullarea + 20095
    mov ecx, dword ptr [_file]
    push ecx
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4ddf:
    cmp edx, 0xe
    jb aildebug_at_4dca
    {noimm8s} mov edx, 1
    jmp aildebug_at_4dff
aildebug_at_4deb:
    {noimm8s} push OFFSET FLAT:__nullarea + 20097
    mov eax, dword ptr [_file]
    push eax
    call fprintf_
    add esp, 8
    inc edx
aildebug_at_4dff:
    cmp edx, dword ptr [_indent]
    jb aildebug_at_4deb
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 20478
    {disp32} jmp aildebug_at_083d
_AIL_destroy_wave_synthesizer:
    push edi
    push ebp
    mov edx, dword ptr [_indent]
    inc edx
    mov dword ptr [_indent], edx
    cmp dword ptr [_debug], 0
    je aildebug_at_4e51
    cmp edx, 1
    je aildebug_at_4e38
    cmp dword ptr [_sys_debug], 0
    je aildebug_at_4e51
aildebug_at_4e38:
    call _AIL_API_background
    test eax, eax
    jne aildebug_at_4e51
    call TIME_write_
    test eax, eax
    je aildebug_at_4e51
    {noimm8s} mov eax, 1
    jmp aildebug_at_4e53
aildebug_at_4e51:
    xor eax, eax
aildebug_at_4e53:
    test eax, eax
    je aildebug_at_4e70
    mov edi, dword ptr [esp + 0xc]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 23805
    mov ebp, dword ptr [_file]
    push ebp
    call fprintf_
    add esp, 0xc
aildebug_at_4e70:
    mov eax, dword ptr [esp + 0xc]
    push eax
    call _AIL_API_destroy_wave_synthesizer
    {disp32} jmp aildebug_at_0723
AILDEBUG_end_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_locked], 0
    je aildebug_at_4ea5
    {noimm8s} push OFFSET FLAT:AILDEBUG_end_
    {noimm8s} push OFFSET FLAT:AILDEBUG_start_
    call _VMM_unlock_range
    add esp, 8
    xor ebx, ebx
    mov dword ptr [_locked], ebx
aildebug_at_4ea5:
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
