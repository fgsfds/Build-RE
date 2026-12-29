_dos_read_:
    push 3f00h

transfer:
    push ds
    mov ds, cx
    mov ecx, edx
    mov edx, ebx
    mov ebx, eax
    mov eax, [esp + 4]
    int 21h
    pop ds
    push ds
    jc short translate_status
    mov ebx, [esp + 12]
    mov [ebx], eax

translate_status:
    call __doserror_
    pop ds
    add esp, 4
    ret 4

_dos_write_:
    push 4000h
    jmp short transfer
