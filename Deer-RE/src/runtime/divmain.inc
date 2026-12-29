; Check a saved pair of extended operands. Only scale a finite
; divisor with a dangerous leading mantissa pattern. Use the
; caller's original precision and rounding mode for the division.
    fld tbyte ptr [esp + 4 + dividend]
    fld tbyte ptr [esp + 4 + divisor]
do_check:
    mov eax, [esp + 4 + divisor + 4]
    add eax, eax
    jnc near ptr do_not_normal
    xor eax, 0e000000h
    test eax, 0e000000h
    jz short do_lookup
    fdivp st(1), st(0)
    ret
do_lookup:
    shr eax, 28
    cmp byte ptr [bad_divisors + eax], 0
    jne short do_candidate
    fdivp st(1), st(0)
    ret
do_candidate:
    mov eax, [esp + 4 + divisor + 8]
    and eax, 7fffh
    jz short do_plain
    cmp eax, 7fffh
    je short do_plain
    extended_precision
    mov eax, [esp + 4 + dividend + 8]
    and eax, 7fffh
    cmp eax, 1
    je short do_small_dividend
    scaled_divide scale_down
do_small_dividend:
    scaled_divide scale_up

do_not_normal:
    mov eax, [esp + 4 + divisor]
    or eax, [esp + 4 + divisor + 4]
    jnz short do_nonzero
do_plain:
    fdivp st(1), st(0)
    ret
do_nonzero:
    mov eax, [esp + 4 + divisor + 8]
    and eax, 7fffh
    jnz short do_plain
    extended_precision
    mov eax, [esp + 4 + dividend + 8]
    and eax, 7fffh
    jz short do_zero_exponent
    cmp eax, 7fffh
    je short do_restore
    mov eax, [esp + 4 + dividend + 4]
    add eax, eax
    jnc short do_restore
    jmp short do_normalize
do_zero_exponent:
    mov eax, [esp + 4 + dividend + 4]
    add eax, eax
    jc short do_restore
do_normalize:
    ; Probe a normalized copy. Keep the original divisor on the x87 stack.
    fxch st(1)
    fstp st(0)
    fld st(0)
    fmul dword ptr [normalize]
    fstp tbyte ptr [esp + 4 + divisor]
    fld tbyte ptr [esp + 4 + dividend]
    fxch st(1)
    fwait
    fldcw word ptr [esp + saved_cw]
    jmp near ptr do_check
do_restore:
    fldcw word ptr [esp + saved_cw]
    fdivp st(1), st(0)
    ret
