; Watcom decimal conversion primitives for the 386, MATH387R.LIB.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global __CmpBigInt, __Rnd2Int, __Bin2String
segment _TEXT

%define ptr
%define compare_high cmp edx, [cs:edi]
%define compare_low cmp ecx, [cs:edi + 4]
%macro decimal_powers 0
%assign power 1
%rep 20
    dd (power >> 32), (power & 0xffffffff)
%assign power power * 10
%endrep
%endmacro
%include "i64ts386.inc"
