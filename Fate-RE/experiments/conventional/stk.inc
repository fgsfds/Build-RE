; Install the startup selector before the first overflow check.
save_stack_selector:
    save_selector
    ret

__CHK:
    xchg [esp + 4], eax
    call __STK
    mov eax, [esp + 4]
    ret 4

__GRO:
    ret 4

__STK:
    cmp eax, esp
    jae short check_selector
    sub eax, esp
    neg eax
    cmp eax, [stack_limit]
    jbe short check_selector
    ret
check_selector:
    mov ax, ss
    cmp ax, [initial_stack_selector]
    je short __STKOVERFLOW_
    ret

__STKOVERFLOW_:
    mov eax, offset overflow_message
    mov edx, 1
    call __fatal_runtime_error_
