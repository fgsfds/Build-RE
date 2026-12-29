; Watcom ModF. Split the integral part and normalize the fraction in place.
lot7p_split_fraction_:
    push ebp
    push esi
    push edi
    push ecx
    push ebx
    db 08bh, 0f2h ; mov esi, edx (load-form encoding)
    db 08bh, 0e8h ; mov ebp, eax (load-form encoding)
    mov eax, [ebp]
    mov edx, [ebp + 4]
    db 087h, 0f5h ; xchg ebp, esi (load-form encoding)
    mov [ebp], eax
    mov [ebp + 4], edx
    db 08bh, 0cah ; mov ecx, edx (load-form encoding)
    and ecx, 07ff00000h
    je short fraction_check
    cmp ecx, 043300000h
fraction_check:
    jb short fraction_split
    db 087h, 0eeh ; xchg esi, ebp (load-form encoding)
fraction_zero:
    db 02bh, 0c0h ; sub eax, eax (load-form encoding)
    mov [ebp + 4], eax
    mov [ebp], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret
fraction_split:
    db 08bh, 0f9h ; mov edi, ecx (load-form encoding)
    shr ecx, 014h
    sub cx, 03ffh
    jb short fraction_zero
    push edx
    db 02bh, 0c0h ; sub eax, eax (load-form encoding)
    mov edx, 0fff00000h
    cmp cl, 014h
    jbe short fraction_high
    sar edx, 015h
    rcr eax, 1
    sub cl, 015h
    sar eax, cl
    jmp short fraction_mask
fraction_high:
    sar edx, cl
fraction_mask:
    and [ebp + 4], edx
    and [ebp], eax
    not edx
    not eax
    db 08bh, 0eeh ; mov ebp, esi (load-form encoding)
    and edx, [ebp + 4]
    and eax, [ebp]
    call lot7p_normalize_binary64_
    pop esi
    db 0bh, 0d2h ; or edx, edx (load-form encoding)
    je short fraction_store
    and esi, 080000000h
    db 0bh, 0d6h ; or edx, esi (load-form encoding)
fraction_store:
    mov [ebp + 4], edx
    mov [ebp], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret
