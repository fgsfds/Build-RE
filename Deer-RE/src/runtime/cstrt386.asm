; Watcom 10.5 protected-mode startup. Adapted from Fate-RE d5d6f048,
; src/runtime/cstart.asm and getds.asm. This version uses CLIB3R's OMF
; symbols, extender globals, group order and two CODE segments.
bits 32
; Keep the SDK's external declarations, including the unused handler names.
required __CMain, __InitRtns, __FiniRtns, __DOSseg__, _edata, _end
required __dynend, __curbrk, __psp, __osmajor, __osminor, __STACKLOW, __STACKTOP
required __child, __no87, __Extender, __ExtenderSubtype, __Envptr, __Envseg
required __FPE_handler, ___FPE_handler, __LpCmdLine, __LpPgmName

segment _TEXT      public use32 class=CODE    align=4
segment _DATA      public use32 class=DATA    align=4
segment BEGTEXT    public use32 class=CODE    align=16
segment _NULL      public use32 class=BEGDATA align=16
segment _AFTERNULL public use32 class=BEGDATA align=2
segment CONST      public use32 class=DATA    align=2
segment TIB        public use32 class=DATA    align=1
segment TI         public use32 class=DATA    align=1
segment TIE        public use32 class=DATA    align=1
segment XIB        public use32 class=DATA    align=2
segment XI         public use32 class=DATA    align=2
segment XIE        public use32 class=DATA    align=2
segment YIB        public use32 class=DATA    align=2
segment YI         public use32 class=DATA    align=2
segment YIE        public use32 class=DATA    align=2
segment DATA       public use32 class=DATA    align=2
segment _BSS       public use32 class=BSS     align=2
segment STACK      stack  use32 class=STACK   align=16
group DGROUP STACK _BSS YIE YI YIB XIE XI XIB TIE TI TIB DATA CONST _AFTERNULL _NULL _DATA

global ___begtext, __nullarea, __start_TI, __end_TI
global __GDAptr, __D16Infoseg, __x386_zero_base_selector
global _cstart_, __exit_, __do_exit_with_msg__, __GETDS

segment BEGTEXT
null_call:
    int3
    jmp short null_call
___begtext:
    align 16, nop

segment _NULL
__nullarea: db 1, 1, 1, 0

segment TIB
__start_TI:
segment TIE
__end_TI:

segment STACK
    resb 4096

segment _DATA
__GDAptr:                  dd 0
__D16Infoseg:              dw 0x20
__x386_zero_base_selector: dw 0

segment _TEXT
..start:
%define ptr
%define ALIGN_ENTRY lea eax, [byte eax + 0]
%macro LOAD_SEG 2
    o16 mov %1, word %2
%endmacro
%macro STORE_SEG 2
    o16 mov word %1, %2
%endmacro
%macro SAVE_DS 0
    db 0x66                       ; Operand size precedes ES.
    mov word es:[runtime_data_selector], ds
%endmacro
%macro READ_PSP_ENV 0
    db 0x66                       ; Read CX with the size prefix before ES.
    mov ecx, [es:0x2c]
%endmacro
%macro LOAD_BOUND 2
    ds mov %1, %2 wrt DGROUP
%endmacro
%macro LOAD_CONSOLE 1
    mov %1, console_name
%endmacro
%include "crtentry.inc"

__GETDS:
    db 0x66                       ; Prefix order as for ES above.
    mov ds, [cs:runtime_data_selector]
    ret
runtime_data_selector: dw 0
