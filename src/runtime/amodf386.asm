; Watcom software binary64 operations. EAX points at the input and
; EDX at the output. __ModF leaves the fractional part in the input.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global __ModF, __ZBuf2F
segment _TEXT

%define EXPONENT  0x7ff00000
%define UNIT      0x00100000
%define BIAS      1023
%define INTEGER   ((BIAS + 52) << 20)
%define SIGN      0x80000000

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
    xchg ebp, esi
    mov [ebp], eax
    mov [ebp + 4], edx
    mov ecx, edx
    and ecx, EXPONENT
    jz .zero
    cmp ecx, INTEGER
    jb .split
    xchg esi, ebp
.zero:
    sub eax, eax
    mov [ebp + 4], eax
    mov [ebp], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret

.split:
    mov edi, ecx
    shr ecx, 20
    sub cx, BIAS
    jb .zero
    push edx

    ; Make a mask for the integral bits in the two significand words.
    sub eax, eax
    mov edx, SIGN | EXPONENT
    cmp cl, 20
    jbe .high
    sar edx, 21
    rcr eax, 1
    sub cl, 21
    sar eax, cl
    jmp .mask
.high:
    sar edx, cl
.mask:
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
    jz .store
    and esi, SIGN
    or edx, esi
.store:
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
.digit:
    mov al, [esi]
    cmp al, 0
    je .done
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
    and al, 0x0f
    add ecx, eax
    adc edx, 0
    inc esi
    jmp .digit
.done:
    mov eax, ecx
    mov edi, INTEGER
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
    jz .done
    test edx, SIGN | EXPONENT
    jnz .wide
.left:
    sub edi, UNIT
    add eax, eax
    adc edx, edx
    test edx, SIGN | EXPONENT
    jz .left
    jmp .pack
.wide:
    test edx, SIGN | (EXPONENT ^ UNIT)
    jz .pack
.right:
    add edi, UNIT
    shr edx, 1
    rcr eax, 1
    rcr esi, 1
    test edx, SIGN | (EXPONENT ^ UNIT)
    jnz .right
    adc esi, esi
    adc eax, 0
    adc edx, 0
.pack:
    and edx, UNIT - 1
    or edx, edi
.done:
    ret
