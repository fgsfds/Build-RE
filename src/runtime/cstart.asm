; Exact build wrapper. The conventional build resolves these symbols in
; cstrt386.asm and the linker. Here CODE starts at linear 0x10000.
BITS 32
ORG 0x5ff08

___begtext            equ 3
__STACKTOP            equ 0x14480
__curbrk              equ 0x1446c
__psp                 equ 0x14478
__osmajor             equ 0x144a3
__osminor             equ 0x144a4
__GDAptr              equ 0x14194
__D16Infoseg          equ 0x14198
__Extender            equ 0x1449a
__ExtenderSubtype     equ 0x1449b
__Envptr              equ 0x1449d
__Envseg              equ 0x144a1
_end                  equ 0x2892f4
__no87                equ 0x14498
__STACKLOW            equ 0x1447c
__dynend              equ 0x14468
_edata                equ 0x199e4
__LpCmdLine           equ 0x14470
__LpPgmName           equ 0x14474
runtime_data_selector equ 0x501dd
__InitRtns            equ 0x6337a
__CMain               equ 0x6332b
__FiniRtns            equ 0x633c5

%define ptr
%define CRT_YEAR "1994"
%define ALIGN_ENTRY lea eax, [byte eax + 0]

; Match the operand-size prefix before an optional segment override.
%define STORE_SEG LOAD_SEG
%macro LOAD_SEG 2
    db 0x66
    mov %1, %2
%endmacro
%macro SAVE_DS 0
    db 0x66
    mov word es:[runtime_data_selector], ds
%endmacro
%macro READ_PSP_ENV 0
    db 0x66
    mov ecx, [es:0x2c]
%endmacro
%macro LOAD_BOUND 2
    ds mov %1, %2
%endmacro
%macro LOAD_CONSOLE 1
    mov %1, console_name - 0x10000
%endmacro

%include "src/runtime/crtentry.inc"
