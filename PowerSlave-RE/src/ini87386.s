# Reconstructed ini87386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__init_80x87:
    push ax
    wait
    fninit
    fld1
    fldz
    fdivp st(1)
    fld st(0)
    fchs
    fcompp
    fnstsw ax
    mov al, 2
    sahf
    je ini87386_at_001a
    mov al, 3
ini87386_at_001a:
    wait
    fninit
    fldcw word ptr [esp]
    xchg word ptr [esp], ax
    pop ax
    ret
ps_module_end:
