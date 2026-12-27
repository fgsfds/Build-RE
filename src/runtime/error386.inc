__doserror_:
    jnc dos_success
    and eax, 0ffffh
    push eax
    call __set_errno_dos_
    pop eax
    jmp short dos_done
dos_success:
    sub eax, eax
dos_done:
    ret
