# Reconstructed timer.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
inittimer_:
    push ebx
    push ecx
    push edx
    {noimm8s} push OFFSET FLAT:timerhandler_
    call _AIL_register_timer
    add esp, 4
    mov dword ptr [_htimer], eax
    cmp eax, -1
    jne timer_at_0024
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 6628
    call bail2dos_
timer_at_0024:
    push 0x78
    mov edx, dword ptr [_htimer]
    push edx
    call _AIL_set_timer_frequency
    add esp, 8
    mov ebx, dword ptr [_htimer]
    push ebx
    call _AIL_start_timer
    add esp, 4
    pop edx
    pop ecx
    pop ebx
    ret
uninittimer_:
    push ebx
    push ecx
    push edx
    mov edx, dword ptr [_htimer]
    push edx
    call _AIL_stop_timer
    add esp, 4
    mov ebx, dword ptr [_htimer]
    push ebx
    call _AIL_release_timer_handle
    xor ecx, ecx
    add esp, 4
    mov dword ptr [_htimer], ecx
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
