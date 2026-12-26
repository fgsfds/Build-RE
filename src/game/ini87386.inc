; __init_80x87 distinguishes the 287 and 387 by comparing +/- infinity.
; Install the caller's control word and return the generation in AL.
__init_80x87:
    push ax
    wait
    fninit
    fld1
    fldz
    fdivp st(1), st(0)
    fld st(0)
    fchs
    fcompp
    wait
    fnstsw ax
    mov al, 2
    sahf
    je near ptr set_control
    mov al, 3
set_control:
    wait
    fninit
    wait
    fldcw [esp]
    xchg ax, [esp]
    pop ax
    ret
