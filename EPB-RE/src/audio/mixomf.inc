bits 32
segment _TEXT public use32 class=CODE align=4
segment _DATA public use32 class=DATA align=4
group FLAT
group DGROUP _DATA
segment _TEXT

%include "../regreg.inc"

; The original uses this value to force a four-byte field in each
; instruction the setup code fills before entering a mix loop.
MIX_OPERAND equ 12345678h

; TASM's four-byte loop alignment, including a possible final NOP.
%macro align_loop 0
    times ((-($ - $$)) & 3) / 2 xchg ebx, ebx
    times (($ - $$) & 1) nop
%endmacro
