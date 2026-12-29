; EAX points at the result record. Store day/month/year/weekday from DOS 21h/2Ah and return zero.
get_dos_date:
    push edx
    push ecx
    push ebx
    db 08bh, 0d8h ; mov ebx, eax (load-form encoding)
    mov ah, 02ah
    int 021h
    mov word ptr [ebx + 2], cx
    mov byte ptr [ebx + 1], dh
    mov byte ptr [ebx], dl
    mov byte ptr [ebx + 4], al
    db 02bh, 0c0h ; sub eax, eax (load-form encoding)
    pop ebx
    pop ecx
    pop edx
    ret
