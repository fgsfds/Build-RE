.386p
name intxa386
_TEXT segment word public use32 'CODE'
_TEXT ends

vector_address macro index_reg
    lea eax, cs:[index_reg + interrupt_vectors]
endm
store_segment macro disp, selector
    mov word ptr [ebx + disp], selector
endm
vector_stub macro num
    int num
    if num eq 3
        nop
    endif
    ret
endm
vector_four macro first
    vector_stub first
    vector_stub first + 1
    vector_stub first + 2
    vector_stub first + 3
endm
vector_row macro first
    vector_four first
    vector_four first + 4
    vector_four first + 8
    vector_four first + 12
endm

_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __int386x_, _DoINTR_
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include intxa386.inc
_TEXT ends
end
