bits 32

%macro vector_four 1
    %assign %%vector %1
    %rep 4
        int %%vector
        ret
        %assign %%vector %%vector + 1
    %endrep
%endmacro

%macro vector_row 1
    vector_four %1
    vector_four %1 + 4
    vector_four %1 + 8
    vector_four %1 + 12
%endmacro

%include "intslot.inc"
