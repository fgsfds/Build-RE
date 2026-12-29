; Compare sixteen bytes per loop. A dword can contain a terminator when
; (x - 01010101h) AND NOT x AND 80808080h is nonzero. For a mismatching
; dword, compare bytes in address order and stop at the first NUL.
compare_strings_words:
    push ebx
    push ecx
    db 08bh, 0d8h ; mov ebx, eax (load-form encoding)
    db 03bh, 0c2h ; cmp eax, edx (load-form encoding)
    je short compare_equal
compare_scan:
    mov eax, [ebx]
    mov ecx, [edx]
    db 03bh, 0c8h ; cmp ecx, eax (load-form encoding)
    jne short compare_mismatch
    not ecx
    add eax, 0fefefeffh
    db 023h, 0c1h ; and eax, ecx (load-form encoding)
    and eax, 080808080h
    jne short compare_equal
    mov eax, [ebx + 4]
    mov ecx, [edx + 4]
    db 03bh, 0c8h ; cmp ecx, eax (load-form encoding)
    jne short compare_mismatch
    not ecx
    add eax, 0fefefeffh
    db 023h, 0c1h ; and eax, ecx (load-form encoding)
    and eax, 080808080h
    jne short compare_equal
    mov eax, [ebx + 8]
    mov ecx, [edx + 8]
    db 03bh, 0c8h ; cmp ecx, eax (load-form encoding)
    jne short compare_mismatch
    not ecx
    add eax, 0fefefeffh
    db 023h, 0c1h ; and eax, ecx (load-form encoding)
    and eax, 080808080h
    jne short compare_equal
    mov eax, [ebx + 0ch]
    mov ecx, [edx + 0ch]
    db 03bh, 0c8h ; cmp ecx, eax (load-form encoding)
    jne short compare_mismatch
    add ebx, 010h
    add edx, 010h
    not ecx
    add eax, 0fefefeffh
    db 023h, 0c1h ; and eax, ecx (load-form encoding)
    and eax, 080808080h
    je short compare_scan
compare_equal:
    db 02bh, 0c0h ; sub eax, eax (load-form encoding)
    pop ecx
    pop ebx
    ret
compare_mismatch:
    db 03ah, 0c1h ; cmp al, cl (load-form encoding)
    jne short compare_sign
    cmp al, 0
    je short compare_equal
    db 03ah, 0e5h ; cmp ah, ch (load-form encoding)
    jne short compare_sign
    cmp ah, 0
    je short compare_equal
    shr eax, 010h
    shr ecx, 010h
    db 03ah, 0c1h ; cmp al, cl (load-form encoding)
    jne short compare_sign
    cmp al, 0
    je short compare_equal
    db 03ah, 0e5h ; cmp ah, ch (load-form encoding)
compare_sign:
    db 01bh, 0c0h ; sbb eax, eax (load-form encoding)
    or al, 1
    pop ecx
    pop ebx
    ret
