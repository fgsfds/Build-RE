; Return the signed correction to the decimal exponent estimate in EAX.
; The candidate is a little-endian integer at EDX. The comparison table
; uses high words first so the common case needs just one comparison.
__CmpBigInt:
    push edi
    push ecx
    call get_powers
    inc eax
    lea edi, [edi + eax*8]
    mov ecx, [edx]
    mov edx, [edx + 4]
    sub eax, eax
big_higher:
    compare_high
    jne big_check_high
    compare_low
big_check_high:
    jb big_down
    add edi, 8
    inc eax
    jmp big_higher
big_down:
    sub edi, 8
big_lower:
    compare_high
    jne big_check_low
    compare_low
big_check_low:
    jae big_done
    sub edi, 8
    dec eax
    jmp big_lower
big_done:
    pop ecx
    pop edi
    ret

; Round a nonnegative double at EAX into the 64-bit integer at EDX.
; 1075 is the exponent bias plus the 52 stored fraction bits.
__Rnd2Int:
    push ebx
    push ecx
    push edx
    push ebp
    push esi
    push edx
    mov ebp, eax
    mov ecx, [ebp]
    mov ebx, [ebp + 4]
    mov ebp, ebx
    and ebp, 0fff00000h
    xor ebx, ebp
    xor ebx, 100000h
    shr ebp, 20
    sub ebp, 1075
    je number_store
    jbe number_fraction
number_left:
    shl ecx, 1
    rcl ebx, 1
    dec ebp
    jne number_left
    jmp number_store
number_fraction:
    sub eax, eax
    sub esi, esi
number_right:
    shr ebx, 1
    rcr ecx, 1
    rcr eax, 1
    adc esi, esi
    inc ebp
    jne number_right
    cmp eax, 80000000h
    jb number_store
    jne number_increment
    or esi, esi
    jne number_increment
    test ecx, 1
    je number_store
number_increment:
    add ecx, 1
    adc ebx, 0
number_store:
    pop ebp
    mov [ebp], ecx
    mov [ebp + 4], ebx
    pop esi
    pop ebp
    pop edx
    pop ecx
    pop ebx
    ret

; Format exactly EBX digits into EDX. Take four digits at a time from
; the integer at EAX and work backwards from the terminating null byte.
__Bin2String:
    push ebp
    push edi
    push ecx
    push ebx
    mov ebp, eax
    mov ecx, [ebp]
    mov eax, [ebp + 4]
    mov ebp, edx
    add ebp, ebx
    mov byte ptr [ebp], 0
    push eax
number_group:
    pop eax
    mov edi, 10000
    sub edx, edx
    or eax, eax
    jne number_high
    or ecx, ecx
    jne number_low
    push eax
    jmp number_digits
number_high:
    div edi
number_low:
    xchg ecx, eax
    div edi
    xchg ecx, eax
    push eax
    mov eax, edx
    mov dl, 100
    div dl
    mov dl, ah
    mov ah, 0
    aam
    xchg edx, eax
    mov ah, 0
    aam
number_digits:
    add ax, 3030h
    add dx, 3030h
    sub ebp, 4
    mov [ebp + 3], al
    dec ebx
    je number_done
    mov [ebp + 2], ah
    dec ebx
    je number_done
    mov [ebp + 1], dl
    dec ebx
    je number_done
    mov [ebp], dh
    dec ebx
    jne number_group
number_done:
    pop eax
    pop ebx
    pop ecx
    pop edi
    pop ebp
    ret

; Recover the CS-relative address from the return stack. Include both
; sentinel values and the twenty powers from 10^0 through 10^19.
get_powers:
    call number_address
    dd 0, 0
    decimal_powers
    dd -1, -1
number_address:
    pop edi
    ret
