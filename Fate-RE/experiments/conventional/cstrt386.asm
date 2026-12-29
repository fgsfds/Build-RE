; Complete relocatable Watcom entry. OMF declarations and segment layout
; adapted from Deer-RE 5cba31cb src/runtime/cstrt386.asm, itself derived
; from Fate-RE d5d6f048. The older CRT uses word-aligned TI segments.
.386p
name cstrt386

ifdef CRT105
TI_SEG macro segname
    segname segment byte public use32 'DATA'
endm
CRT_YEAR equ <1995>
else
TI_SEG macro segname
    segname segment word public use32 'DATA'
endm
CRT_YEAR equ <1994>
endif

_TEXT segment dword public use32 'CODE'
_TEXT ends
_DATA segment dword public use32 'DATA'
_DATA ends
DGROUP group _DATA
BEGTEXT segment para public use32 'CODE'
BEGTEXT ends
_NULL segment para public use32 'BEGDATA'
_NULL ends
_AFTERNULL segment word public use32 'BEGDATA'
_AFTERNULL ends
CONST segment word public use32 'DATA'
CONST ends
TI_SEG TIB
TIB ends
TI_SEG TI
TI ends
TI_SEG TIE
TIE ends
XIB segment word public use32 'DATA'
XIB ends
XI segment word public use32 'DATA'
XI ends
XIE segment word public use32 'DATA'
XIE ends
YIB segment word public use32 'DATA'
YIB ends
YI segment word public use32 'DATA'
YI ends
YIE segment word public use32 'DATA'
YIE ends
DATA segment word public use32 'DATA'
DATA ends
_BSS segment word public use32 'BSS'
_BSS ends
STACK segment para stack use32 'STACK'
STACK ends
; WASM prepends each segment to the group.
DGROUP group _NULL, _AFTERNULL, CONST, DATA, TIB, TI, TIE, XIB, XI, XIE, YIB, YI, YIE, _BSS, STACK

public ___begtext
public __nullarea
public __start_TI
public __end_TI
public __GDAptr
public __D16Infoseg
public __x386_zero_base_selector
public _cstart_
public __exit_
public __do_exit_with_msg__
public __GETDS

; Retain the CRT declarations even when no code refers to them.
extrn __CMain:near
extrn __InitRtns:near
extrn __FiniRtns:near
extrn __DOSseg__:abs
extrn _edata:abs
extrn _end:abs
extrn __dynend:abs
extrn __curbrk:abs
extrn __psp:abs
extrn __osmajor:abs
extrn __osminor:abs
extrn __STACKLOW:abs
extrn __STACKTOP:abs
extrn __child:abs
extrn __no87:abs
extrn __Extender:abs
extrn __ExtenderSubtype:abs
extrn __Envptr:abs
extrn __Envseg:abs
extrn __FPE_handler:abs
extrn ___FPE_handler:abs
extrn __LpCmdLine:abs
extrn __LpPgmName:abs

assume cs:_TEXT, ds:DGROUP

BEGTEXT segment para public use32 'CODE'
trap:
    int 3
    jmp short trap
___begtext label near
    ; Thirteen one-byte NOPs keep the trap executable through the paragraph.
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
BEGTEXT ends

_NULL segment para public use32 'BEGDATA'
__nullarea db 1,1,1,0
_NULL ends

TI_SEG TIB
__start_TI label byte
TIB ends
TI_SEG TIE
__end_TI label byte
TIE ends

STACK segment para stack use32 'STACK'
    db 4096 dup (?)
STACK ends

_DATA segment dword public use32 'DATA'
__GDAptr dd 0
__D16Infoseg dw 20h
__x386_zero_base_selector dw 0
_DATA ends

; WASM generates a three-byte LEA at both entry alignment sites.
ALIGN_ENTRY macro
    align 4
endm
LOAD_SEG macro dest, source
    mov dest, word ptr source
endm
STORE_SEG macro dest, selector
    mov word ptr dest, selector
endm
SAVE_DS macro
    mov word ptr es:[runtime_data_selector], ds
endm
READ_PSP_ENV macro
    mov cx, es:[02ch]
endm
LOAD_BOUND macro dest, bound_name
    mov dest, offset DGROUP:bound_name
endm
LOAD_CONSOLE macro dest
    mov dest, offset console_name
endm

_TEXT segment dword public use32 'CODE'
include crtentry.inc

__GETDS:
    mov ds, word ptr cs:[runtime_data_selector]
    ret
runtime_data_selector dw 0
_TEXT ends
end _cstart_
