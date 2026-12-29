bits 32

; Set EDOM, ERANGE or the errno supplied in EAX.
math_errno:
    mov eax, 0xd
    jmp short lot7p_set_error_number
lot7p_range_errno:
    mov eax, 0xe
lot7p_set_error_number:
    push edx
    mov edx, eax
    call FUNCTION_26546
    mov dword [eax], edx
    pop edx
    ret
