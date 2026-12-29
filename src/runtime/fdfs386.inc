__FDFS:
    push ebx
    test edx, 7ff00000h
    jz to_zero
    sub ebx, ebx
    add eax, eax
    adc edx, edx
    rcr ebx, 1

    ; With the sign removed, bit 29 of the low word rounds the result.
    add eax, 20000000h
    adc edx, 0
    jz overflow
    cmp edx, 8fe00000h
    jae overflow
    cmp edx, 70200000h
    jb to_zero
    sub edx, 70000000h         ; (1023 - 127) shifted by 21
    add eax, eax
    adc edx, edx
    add eax, eax
    adc edx, edx
    or edx, ebx
    mov eax, edx
    pop ebx
    ret
overflow:
    mov eax, 7f800000h
    or eax, ebx
    pop ebx
    ret
to_zero:
    sub eax, eax
    pop ebx
    ret
