.386p
name i64ts386
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __CmpBigInt, __Rnd2Int, __Bin2String
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
compare_high macro
    cmp edx, cs:[edi]
endm
compare_low macro
    cmp ecx, cs:[edi + 4]
endm

; WASM evaluates 32-bit expressions. Carry from the low dword via two halves.
power_step macro
    dd pow_hi, pow_lo
    half_prod = (pow_lo and 0ffffh) * 10
    upper_prod = ((pow_lo shr 16) and 0ffffh) * 10 + (half_prod shr 16)
    pow_hi = pow_hi * 10 + (upper_prod shr 16)
    pow_lo = pow_lo * 10
endm
five_powers macro
    power_step
    power_step
    power_step
    power_step
    power_step
endm
decimal_powers macro
    pow_hi = 0
    pow_lo = 1
    five_powers
    five_powers
    five_powers
    five_powers
endm
include i64ts386.inc
_TEXT ends
end
