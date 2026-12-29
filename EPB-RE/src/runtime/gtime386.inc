; DOS date and time, adapted from PowerSlave-RE 17bb5665.
; EAX points to the caller's packed _dosdate_t or _dostime_t.
_dos_getdate_:
    push edx
    push ecx
    push ebx
    mov ebx, eax
    mov ah, 2ah
    int 21h
    mov [ebx + 2], cx
    mov [ebx + 1], dh
    mov [ebx], dl
    mov [ebx + 4], al
    sub eax, eax
    pop ebx
    pop ecx
    pop edx
    ret

_dos_gettime_:
    push edx
    push ecx
    push ebx
    mov ebx, eax
    mov ah, 2ch
    int 21h
    mov [ebx], ch
    mov [ebx + 1], cl
    mov [ebx + 2], dh
    mov [ebx + 3], dl
    sub eax, eax
    pop ebx
    pop ecx
    pop edx
    ret
