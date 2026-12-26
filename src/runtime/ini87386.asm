; Distinguish 287 and 387 infinity behavior, then install the caller's control word.
bits 32

segment _TEXT public use32 class=CODE align=2
global __init_80x87

__init_80x87:
    push ax
    finit
    fld1
    fldz
    fdivp st1, st0
    fld st0
    fchs
    fcompp
    fnstsw ax
    mov al, 2
    sahf
    je short .set_control
    mov al, 3
.set_control:
    finit
    fldcw [esp]
    xchg ax, [esp]
    pop ax
    ret

segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
