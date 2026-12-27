; Shared by flat NASM, the menu OMF build and the startup WASM archive.
__init_80x87:
    push ax
    finit
    fld1
    fldz
    fdivp st(1), st(0)
    fld st(0)
    fchs
    fcompp
    fnstsw ax
    mov al, 2
    sahf
    je short set_control
    mov al, 3
set_control:
    finit
    fldcw [esp]
    xchg ax, [esp]
    pop ax
    ret
