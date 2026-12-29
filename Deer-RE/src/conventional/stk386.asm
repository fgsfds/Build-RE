; Stack selector and overflow handling. Install the selector at priority 32.
.386p
name stk386
_TEXT segment word public use32 'CODE'
extrn __fatal_runtime_error_:near
_TEXT ends
_DATA segment dword public use32 'DATA'
extrn __STACKLOW:dword
_DATA ends
DGROUP group _DATA
include rtseg.inc

public __STK, __CHK, __GRO, __STKOVERFLOW_
assume cs:_TEXT, ds:DGROUP
_DATA segment dword public use32 'DATA'
initial_stack_selector dw 0
overflow_message db "Stack Overflow!", 13, 10, 0
_DATA ends

XI segment word public use32 'DATA'
    db 0, 32
    dd offset save_stack_selector
XI ends

stack_limit equ __STACKLOW
save_selector macro
    mov word ptr [initial_stack_selector], ss
endm
_TEXT segment word public use32 'CODE'
include stk.inc
_TEXT ends
end
