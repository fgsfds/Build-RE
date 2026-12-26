; Watcom binary64 to binary32 conversion, EDX:EAX in and EAX out.
; The software helper flushes small results to zero and saturates
; overflows to signed infinity.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global __FDFS
segment _TEXT

__FDFS:
    push ebx
    test edx, 0x7ff00000
    jz .zero
    sub ebx, ebx
    add eax, eax
    adc edx, edx
    rcr ebx, 1

    ; With the sign removed, bit 29 of the low word rounds the result.
    add eax, 0x20000000
    adc edx, 0
    jz .overflow
    cmp edx, 0x8fe00000
    jae .overflow
    cmp edx, 0x70200000
    jb .zero
    sub edx, (1023 - 127) << 21
    add eax, eax
    adc edx, edx
    add eax, eax
    adc edx, edx
    or edx, ebx
    mov eax, edx
    pop ebx
    ret
.overflow:
    mov eax, 0x7f800000
    or eax, ebx
    pop ebx
    ret
.zero:
    sub eax, eax
    pop ebx
    ret
