; Flat-model TASM segment declarations shared by the Gravis .386 modules.
bits 32
segment _TEXT public use32 class=CODE align=4
segment _DATA public use32 class=DATA align=4
group FLAT

%include "../regreg.inc"

; A forward jump of unspecified size reserved the long form in TASM.
; Once the short form fitted, the following bytes remained NOPs.
%macro forward 2
    %1 short %2
    %ifidni %1, jmp
        times 3 nop
    %else
        times 4 nop
    %endif
%endmacro
