; Adapted from Fate-RE 7ed10a02, src/runtime/dosframe.inc.
; The near interrupt wrappers use 32-bit registers and 16-bit selectors.
bits 32

segment _TEXT public use32 class=CODE align=2
global __int386x_, _DoINTR_

%macro vector_address 1
    lea eax, [cs:%1 + interrupt_vectors]
%endmacro
%macro store_segment 2
    o16 mov [ebx + %1], %2
%endmacro
%macro vector_row 1
%assign vector %1
%rep 16
%if vector = 3
    int3
    nop
%else
    int vector
%endif
    ret
%assign vector vector + 1
%endrep
%endmacro
%define ptr
%include "intxa386.inc"

segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
