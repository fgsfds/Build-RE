; Watcom near setjmp and longjmp. Store the stack position above
; the caller's return address and make that address a separate field.
bits 32
; Declare the external before DGROUP to retain its target-relative frame.
extern ___longjmp_handler
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global _setjmp_, longjmp_
segment _TEXT

%macro store_selector 2
    o16 mov [eax + %1], %2
%endmacro
%define ptr
%include "stjmp386.inc"
