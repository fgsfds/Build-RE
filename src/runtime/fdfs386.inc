; Convert EDX:EAX from binary64 to binary32 in EAX, preserving EBX.
; Flush small magnitudes to positive zero and keep the sign on overflow.
_GR__FDFS:
    push ebx
    test edx, 07ff00000h
    jz short narrow_underflow
    sub ebx, ebx
    add eax, eax
    adc edx, edx
    rcr ebx, 1
    add eax, 020000000h
    adc edx, 0
    jz short narrow_infinity
    cmp edx, 08fe00000h
    jae short narrow_infinity
    cmp edx, 070200000h
    jb short narrow_underflow
    sub edx, 070000000h
    add eax, eax
    adc edx, edx
    add eax, eax
    adc edx, edx
    or edx, ebx
    mov eax, edx
    pop ebx
    ret

narrow_infinity:
    mov eax, 07f800000h
    or eax, ebx
    pop ebx
    ret

narrow_underflow:
    sub eax, eax
    pop ebx
    ret
