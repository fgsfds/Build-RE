; Detect a zero byte with (word - 01010101h) & ~word & 80808080h.
strcmp_:
    push ebx
    push ecx
    mov ebx, eax
    cmp eax, edx
    je short compare_equal
compare_loop:
    mov eax, [ebx]
    mov ecx, [edx]
    cmp ecx, eax
    jne short compare_bytes
    not ecx
    add eax, 0fefefeffh
    and eax, ecx
    and eax, 80808080h
    jne short compare_equal
    mov eax, [ebx + 4]
    mov ecx, [edx + 4]
    cmp ecx, eax
    jne short compare_bytes
    not ecx
    add eax, 0fefefeffh
    and eax, ecx
    and eax, 80808080h
    jne short compare_equal
    mov eax, [ebx + 8]
    mov ecx, [edx + 8]
    cmp ecx, eax
    jne short compare_bytes
    not ecx
    add eax, 0fefefeffh
    and eax, ecx
    and eax, 80808080h
    jne short compare_equal
    mov eax, [ebx + 12]
    mov ecx, [edx + 12]
    cmp ecx, eax
    jne short compare_bytes
    add ebx, 16
    add edx, 16
    not ecx
    add eax, 0fefefeffh
    and eax, ecx
    and eax, 80808080h
    je short compare_loop
compare_equal:
    sub eax, eax
    pop ecx
    pop ebx
    ret

; Compare in address order. A terminator can precede the first unequal byte.
compare_bytes:
    cmp al, cl
    jne short compare_sign
    cmp al, 0
    je short compare_equal
    cmp ah, ch
    jne short compare_sign
    cmp ah, 0
    je short compare_equal
    shr eax, 16
    shr ecx, 16
    cmp al, cl
    jne short compare_sign
    cmp al, 0
    je short compare_equal
    cmp ah, ch
compare_sign:
    sbb eax, eax
    or al, 1
    pop ecx
    pop ebx
    ret
