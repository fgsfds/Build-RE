; Software binary32 operations. EAX is the left operand and result,
; EDX is the right operand. RR selects the register-destination form.
; Subtraction negates the second operand only when it is nonzero.
_GR__FSS:
    rr or, edx, edx
    jz short add_return
    xor edx, 080000000h

; Both entries share the unpacking, normalization and rounding below.
_GR__FSA:
    rr or, edx, edx
    jz short add_return
    rr or, eax, eax
    jnz short add_unpack
    rr mov, eax, edx
add_return:
    ret

add_unpack:
    push ecx
    push ebx
    rr sub, ecx, ecx
    rr add, eax, eax
    rr adc, cl, cl
    rr mov, ch, cl
    rr add, cl, cl
    rr add, cl, cl
    rr add, cl, ch
    rol eax, 8
    rr add, edx, edx
    adc cl, 0
    rol edx, 8
    rr mov, bl, al
    rr mov, bh, dl
    mov al, 0
    stc
    rcr eax, 1
    mov dl, 0
    stc
    rcr edx, 1
    rr mov, ch, bl
    rr sub, bl, bh
    jz short add_combine
    jae short add_align
    rr mov, ch, bh
    neg bl
    xchg edx, eax
    xor cl, 4
add_align:
    xchg cl, bl
    cmp cl, 020h
    jl short add_shift
    rr sub, edx, edx
    jmp short add_restore_flags
add_shift:
    shr edx, cl
add_restore_flags:
    xchg cl, bl
add_combine:
    shr cl, 1
    jc short add_subtract_magnitudes
    rr add, eax, edx
    jae short add_sum_ready
    rcr eax, 1
    inc ch
    jnz short add_sum_ready
    ror cl, 1
    rcr eax, 1
    jmp short add_overflow
add_sum_ready:
    jmp short add_round
add_subtract_magnitudes:
    shr cl, 1
    rr sub, eax, edx
    jae short add_check_zero
    inc cl
    neg eax
    jmp short add_round
add_check_zero:
    rr or, eax, eax
    jnz short add_round
    pop ebx
    pop ecx
    ret
add_round:
    add eax, 080h
    mov al, 0
    jae short add_normalize
    inc ch
    jmp short add_pack
add_normalize:
    rr add, eax, eax
    jc short add_pack
    dec ch
    jnz short add_normalize
    jmp short add_underflow
add_pack:
    rr mov, al, ch
    ror eax, 8
    ror cl, 1
    rcr eax, 1
    pop ebx
    pop ecx
    ret
add_underflow:
    pop ebx
    pop ecx
    jmp _GRF4UnderFlow
add_overflow:
    pop ebx
    pop ecx
    jmp _GRF4OverFlow

; Multiply the unpacked significands, then normalize the high word.
_GR__FSM:
    rr or, eax, eax
    jz short mul_zero
    rr or, edx, edx
    jz short mul_zero
    jnz32 mul_unpack
mul_zero:
    rr sub, eax, eax
    ret
mul_unpack:
    push ecx
    rr add, eax, eax
    rr adc, ecx, ecx
    rr add, edx, edx
    adc ecx, 0
    ror ecx, 1
    rol eax, 8
    rol edx, 8
    sub al, 07fh
    sub dl, 07fh
    rr add, dl, al
    jno short mul_check_exponent
    js short mul_overflow
    jmp short mul_underflow
mul_check_exponent:
    cmp dl, 081h
    jle short mul_underflow
    add dl, 080h
    rr mov, cl, dl
    mov al, 0
    mov dl, 0
    stc
    rcr eax, 1
    stc
    rcr edx, 1
    mul edx
    rr or, edx, edx
    js short mul_round
    rr add, edx, edx
    dec cl
mul_round:
    sar edx, 8
    adc edx, 0
    adc cl, 0
    jz short mul_overflow
    shl edx, 9
    rr mov, dl, cl
    ror edx, 8
    rr add, ecx, ecx
    rcr edx, 1
    rr mov, eax, edx
    pop ecx
    ret
mul_underflow:
    pop ecx
    jmp _GRF4UnderFlow
mul_overflow:
    rr mov, eax, ecx
    pop ecx
    jmp _GRF4OverFlow

; Route division by zero separately even though DUMMYR shares the exit.
_GR__FSD:
    rr add, edx, edx
    jnz short div_nonzero_divisor
    jmp _GRF4DivZero
div_nonzero_divisor:
    push ecx
    rr adc, ecx, ecx
    rr add, eax, eax
    jnz short div_unpack
    pop ecx
    ret
div_unpack:
    adc ecx, 0
    ror ecx, 1
    rol eax, 8
    rol edx, 8
    sub al, 07fh
    sub dl, 07fh
    rr sub, al, dl
    jno short div_check_exponent
    jns short div_underflow
    rr add, ecx, ecx
    rcr eax, 1
    jmp short div_overflow
div_check_exponent:
    cmp al, 081h
    jle short div_underflow
    add al, 07fh
    rr mov, ch, al
    mov al, 0
    mov dl, 0
    stc
    rcr edx, 1
    stc
    rcr eax, 1
    push ecx
    rr mov, ecx, edx
    rr mov, edx, eax
    rr sub, eax, eax
    shr edx, 1
    div ecx
    pop ecx
    rr or, eax, eax
    js short div_round
    rr add, eax, eax
    dec ch
div_round:
    sar eax, 8
    adc_zero32
    jae short div_pack
    inc ch
    jnz short div_pack
    rr mov, eax, ecx
    jmp short div_overflow
div_pack:
    shl eax, 9
    rr mov, al, ch
    ror eax, 8
    rr add, ecx, ecx
    rcr eax, 1
    pop ecx
    ret
div_underflow:
    pop ecx
    jmp _GRF4UnderFlow
div_overflow:
    pop ecx
    jmp _GRF4OverFlow
