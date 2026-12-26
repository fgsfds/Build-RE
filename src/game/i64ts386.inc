; Watcom CmpBigInt. Compare the high first against CS-relative powers.
lot7p_digit_count_:
    push edi
    push ecx
    call lot7p_get_powers_
    inc eax
    lea edi, [edi + eax*8]
    mov ecx, [edx]
    mov edx, [edx + 4]
    db 02bh, 0c0h ; sub eax, eax (load-form encoding)
compare_higher:
    cmp edx, cs:[edi]
    jne short compare_high
    cmp ecx, cs:[edi + 4]
compare_high:
    jb short compare_down
    add edi, 8
    inc eax
    jmp short compare_higher
compare_down:
    sub edi, 8
compare_lower:
    cmp edx, cs:[edi]
    jne short compare_low
    cmp ecx, cs:[edi + 4]
compare_low:
    jae short compare_done
    sub edi, 8
    dec eax
    jmp short compare_lower
compare_done:
    pop ecx
    pop edi
    ret

; Rnd2Int. Round ties to even, retaining the shifted-out fraction.
lot7p_round_integer_:
    push ebx
    push ecx
    push edx
    push ebp
    push esi
    push edx
    db 08bh, 0e8h ; mov ebp, eax (load-form encoding)
    mov ecx, [ebp]
    mov ebx, [ebp + 4]
    db 08bh, 0ebh ; mov ebp, ebx (load-form encoding)
    and ebp, 0fff00000h
    db 033h, 0ddh ; xor ebx, ebp (load-form encoding)
    xor ebx, 0100000h
    shr ebp, 014h
    sub ebp, 0433h
    je short round_store
    jbe short round_fraction
round_left:
    shl ecx, 1
    rcl ebx, 1
    dec ebp
    jne short round_left
    jmp short round_store
round_fraction:
    db 02bh, 0c0h ; sub eax, eax (load-form encoding)
    db 02bh, 0f6h ; sub esi, esi (load-form encoding)
round_right:
    shr ebx, 1
    rcr ecx, 1
    rcr eax, 1
    db 013h, 0f6h ; adc esi, esi (load-form encoding)
    inc ebp
    jne short round_right
    mov edx, 10
    mul edx
    cmp edx, 5
    jb short round_store
    jne short round_up
    db 0bh, 0c6h ; or eax, esi (load-form encoding)
    jne short round_up
    test ecx, 1
    je short round_store
round_up:
    add ecx, 1
    adc ebx, 0
round_store:
    pop ebp
    mov [ebp], ecx
    mov [ebp + 4], ebx
    pop esi
    pop ebp
    pop edx
    pop ecx
    pop ebx
    ret

; Bin2String. Write up to four digits per division by 10000.
lot7p_digits_string_:
    push ebp
    push edi
    push ecx
    push ebx
    db 08bh, 0e8h ; mov ebp, eax (load-form encoding)
    mov ecx, [ebp]
    mov eax, [ebp + 4]
    db 08bh, 0eah ; mov ebp, edx (load-form encoding)
    db 03h, 0ebh ; add ebp, ebx (load-form encoding)
    mov byte ptr [ebp], 0
    push eax
digit_group:
    pop eax
    mov edi, 10000
    db 02bh, 0d2h ; sub edx, edx (load-form encoding)
    db 0bh, 0c0h ; or eax, eax (load-form encoding)
    jne near ptr digit_high
    db 0bh, 0c9h ; or ecx, ecx (load-form encoding)
    jne near ptr digit_low
    push eax
    jmp short digit_emit
digit_high:
    div edi
digit_low:
    xchg ecx, eax
    div edi
    xchg ecx, eax
    push eax
    db 08bh, 0c2h ; mov eax, edx (load-form encoding)
    mov dl, 100
    div dl
    db 08ah, 0d4h ; mov dl, ah (load-form encoding)
    mov ah, 0
    aam
    xchg edx, eax
    mov ah, 0
    aam
digit_emit:
    add ax, 03030h
    add dx, 03030h
    sub ebp, 4
    mov [ebp + 3], al
    dec ebx
    je short digit_done
    mov [ebp + 2], ah
    dec ebx
    je short digit_done
    mov [ebp + 1], dl
    dec ebx
    je short digit_done
    mov [ebp], dh
    dec ebx
    jne short digit_group
digit_done:
    pop eax
    pop ebx
    pop ecx
    pop edi
    pop ebp
    ret
