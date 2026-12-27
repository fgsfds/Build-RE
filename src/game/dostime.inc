; EAX points at the result record. Store hour/minute/second/hundredths from DOS 21h/2Ch and return zero.
get_dos_time:
    push edx
    push ecx
    push ebx
    db 08bh, 0d8h ; mov ebx, eax (load-form encoding)
    mov ah, 02ch
    int 021h
    mov byte ptr [ebx], ch
    mov byte ptr [ebx + 1], cl
    mov byte ptr [ebx + 2], dh
    mov byte ptr [ebx + 3], dl
    db 02bh, 0c0h ; sub eax, eax (load-form encoding)
    pop ebx
    pop ecx
    pop edx
    ret
