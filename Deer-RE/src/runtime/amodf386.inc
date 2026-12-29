EXPONENT equ 7ff00000h
UNIT     equ 00100000h
BIAS     equ 1023
INTEGER_BITS  equ (BIAS + 52) * UNIT
SIGN     equ 80000000h

__ModF:
    push ebp
    push esi
    push edi
    push ecx
    push ebx
    mov esi, edx
    mov ebp, eax
    mov eax, [ebp]
    mov edx, [ebp + 4]
    swap_registers ebp, esi
    mov [ebp], eax
    mov [ebp + 4], edx
    mov ecx, edx
    and ecx, EXPONENT
    jz fp_zero
    cmp ecx, INTEGER_BITS
    jb fp_split
    swap_registers esi, ebp
fp_zero:
    sub eax, eax
    mov [ebp + 4], eax
    mov [ebp], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret

fp_split:
    mov edi, ecx
    shr ecx, 20
    sub cx, BIAS
    jb fp_zero
    push edx

    ; Make a mask for the integral bits in the two significand words.
    sub eax, eax
    mov edx, SIGN + EXPONENT
    cmp cl, 20
    jbe fp_high
    sar edx, 21
    rcr eax, 1
    sub cl, 21
    sar eax, cl
    jmp fp_mask
fp_high:
    sar edx, cl
fp_mask:
    and [ebp + 4], edx
    and [ebp], eax
    not edx
    not eax
    mov ebp, esi
    and edx, [ebp + 4]
    and eax, [ebp]
    call normalize
    pop esi
    or edx, edx
    jz fp_store
    and esi, SIGN
    or edx, esi
fp_store:
    mov [ebp + 4], edx
    mov [ebp], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret

; Accumulate the unsigned, zero-terminated decimal digits from strtod.
__ZBuf2F:
    push ebp
    push esi
    push edi
    push ecx
    push ebx
    push edx
    mov esi, eax
    sub edx, edx
    sub ecx, ecx
    sub eax, eax
fp_digit:
    mov al, [esi]
    cmp al, 0
    je fp_done
    ; EDX:ECX = ((4 * n) + n) * 2 + digit.
    mov edi, edx
    mov ebx, ecx
    add ecx, ecx
    adc edx, edx
    add ecx, ecx
    adc edx, edx
    add ecx, ebx
    adc edx, edi
    add ecx, ecx
    adc edx, edx
    and al, 0fh
    add ecx, eax
    adc edx, 0
    inc esi
    jmp fp_digit
fp_done:
    mov eax, ecx
    mov edi, INTEGER_BITS
    call normalize
    pop ebp
    mov [ebp + 4], edx
    mov [ebp], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret

; Bring the leading one of EDX:EAX to bit 52. EDI holds the biased
; exponent in its final position. Use the last lost bit to round.
normalize:
    sub esi, esi
    or esi, eax
    or esi, edx
    jz norm_done
    test edx, SIGN + EXPONENT
    jnz norm_wide
norm_left:
    sub edi, UNIT
    add eax, eax
    adc edx, edx
    test edx, SIGN + EXPONENT
    jz norm_left
    jmp norm_pack
norm_wide:
    test edx, SIGN + EXPONENT - UNIT
    jz norm_pack
norm_right:
    add edi, UNIT
    shr edx, 1
    rcr eax, 1
    rcr esi, 1
    test edx, SIGN + EXPONENT - UNIT
    jnz norm_right
    adc esi, esi
    adc eax, 0
    adc edx, 0
norm_pack:
    and edx, UNIT - 1
    or edx, edi
norm_done:
    ret
