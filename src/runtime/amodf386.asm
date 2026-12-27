; Watcom software binary64 operations. EAX points at the input and
; EDX at the output. __ModF leaves the fractional part in the input.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global __ModF, __ZBuf2F
segment _TEXT

%macro swap_registers 2
    xchg %1, %2
%endmacro
%include "amodf386.inc"
