_dos_getdrive_:
    push ebx
    mov ebx, eax
    sub eax, eax
    mov ah, 19h
    int 21h
    inc ax
    mov ah, 0
    mov [ebx], eax
    sub ax, ax
    pop ebx
    ret

_dos_setdrive_:
    push ebx
    mov ebx, edx
    mov edx, eax
    dec edx
    sub eax, eax
    mov ah, 0eh
    int 21h
    mov ah, 0
    mov [ebx], eax
    sub eax, eax
    pop ebx
    ret
