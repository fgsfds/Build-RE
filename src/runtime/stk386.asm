; Stack selector and overflow handling, adapted from Fate-RE 013e1470
; src/runtime/stack_checks.asm. Install the selector at priority 32.
extern __fatal_runtime_error_, __STACKLOW
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=4
%include "rtinit.inc"
group DGROUP YIE YI YIB XIE XI XIB _DATA
global __STK, __CHK, __GRO, __STKOVERFLOW_

; Preserve the original order of published entries.
__STK equ check_space

segment XI
    db 0, 32
    dd save_stack_selector

segment _DATA
initial_stack_selector: dw 0
overflow_message: db "Stack Overflow!", 13, 10, 0

segment _TEXT
%define __STK check_space
%define save_selector o16 mov [initial_stack_selector], ss
%define offset
%define stack_limit __STACKLOW wrt DGROUP
%include "stk.inc"
