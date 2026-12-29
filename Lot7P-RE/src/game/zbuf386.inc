; Watcom ZBuf2F. Convert decimal digits to binary64 using a shared normalizer.
lot7p_digits_to_double_:
    push ebp
    push esi
    push edi
    push ecx
    push ebx
    push edx
    db 08bh, 0f0h ; mov esi, eax (load-form encoding)
    db 02bh, 0d2h ; sub edx, edx (load-form encoding)
    db 02bh, 0c9h ; sub ecx, ecx (load-form encoding)
    db 02bh, 0c0h ; sub eax, eax (load-form encoding)
decimal_next:
    mov al, [esi]
    cmp al, 0
    je short decimal_done
    db 08bh, 0fah ; mov edi, edx (load-form encoding)
    db 08bh, 0d9h ; mov ebx, ecx (load-form encoding)
    db 03h, 0c9h ; add ecx, ecx (load-form encoding)
    db 013h, 0d2h ; adc edx, edx (load-form encoding)
    db 03h, 0c9h ; add ecx, ecx (load-form encoding)
    db 013h, 0d2h ; adc edx, edx (load-form encoding)
    db 03h, 0cbh ; add ecx, ebx (load-form encoding)
    db 013h, 0d7h ; adc edx, edi (load-form encoding)
    db 03h, 0c9h ; add ecx, ecx (load-form encoding)
    db 013h, 0d2h ; adc edx, edx (load-form encoding)
    and al, 0fh
    db 03h, 0c8h ; add ecx, eax (load-form encoding)
    adc edx, 0
    inc esi
    jmp short decimal_next
decimal_done:
    db 08bh, 0c1h ; mov eax, ecx (load-form encoding)
    mov edi, 043300000h
    call lot7p_normalize_binary64_
    pop ebp
    mov [ebp + 4], edx
    mov [ebp], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret

; The ModF path also enters here with the biased exponent in EDI.
lot7p_normalize_binary64_:
    db 02bh, 0f6h ; sub esi, esi (load-form encoding)
    db 0bh, 0f0h ; or esi, eax (load-form encoding)
    db 0bh, 0f2h ; or esi, edx (load-form encoding)
    je short normalize_done
    test edx, 0fff00000h
    jne short normalize_wide
normalize_left:
    sub edi, 0100000h
    db 03h, 0c0h ; add eax, eax (load-form encoding)
    db 013h, 0d2h ; adc edx, edx (load-form encoding)
    test edx, 0fff00000h
    je short normalize_left
    jmp short normalize_pack
normalize_wide:
    test edx, 0ffe00000h
    je short normalize_pack
normalize_right:
    add edi, 0100000h
    shr edx, 1
    rcr eax, 1
    rcr esi, 1
    test edx, 0ffe00000h
    jne short normalize_right
    db 013h, 0f6h ; adc esi, esi (load-form encoding)
    db 015h, 0, 0, 0, 0 ; adc eax, 0 (full-width carry)
    adc edx, 0
normalize_pack:
    and edx, 0fffffh
    db 0bh, 0d7h ; or edx, edi (load-form encoding)
normalize_done:
    ret
