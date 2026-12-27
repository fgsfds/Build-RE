_dos_close_:
    push ebx
    mov bx, ax
    mov ah, 3eh
    int 21h
    call __doserror_
    pop ebx
    ret

_dos_commit_:
    push ebx
    mov bx, ax
    mov ah, 68h
    clc
    int 21h
    call __doserror_
    pop ebx
    ret

; Path in EAX, mode in DL, address of the returned handle in EBX.
_dos_open_:
    xchg eax, edx
    mov ah, 3dh
    int 21h
    jc open_status
    mov [ebx], eax
open_status:
    call __doserror_
    ret
