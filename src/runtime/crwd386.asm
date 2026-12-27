; Watcom 386 startup state shared by the extender and DOS services.
bits 32
segment _TEXT public use32 class=CODE align=1
segment _DATA public use32 class=DATA align=4
group DGROUP _DATA
global __psp, __osmajor, __osminor, __Extender, __ExtenderSubtype
global __X32VM, __x386_stacklow, __LpCmdLine, __LpPgmName
global __dynend, __curbrk, __STACKLOW, __STACKTOP, __ASTACKSIZ, __ASTACKPTR
global __cbyte, __cbyte2, __child, __Envptr, __Envseg, __no87
global __FPE_handler, ___FPE_handler

segment _DATA
state_dynend: dd 0
state_curbrk: dd 0
state_lpcmdline: dd 0
state_lppgmname: dd 0
state_psp: dd 0
state_x386_stacklow:
state_stacklow: dd 0
state_stacktop: dd 0
state_astacksiz: dd 0
state_astackptr: dd 0
state_cbyte: dd 0
state_cbyte2: dd 0
state_child: dd 0
state_no87: dw 0
state_extender: db 0
state_extendersubtype: db 0
state_x32vm: db 0
state_envptr: dd 0
state_envseg: dw 0
state_osmajor: db 0
state_osminor: db 0
state_fpe_handler:
state_fp_alias: dd __null_FPE_rtn

; Publish the original names in the order used by the startup module.
__psp equ state_psp
__osmajor equ state_osmajor
__osminor equ state_osminor
__Extender equ state_extender
__ExtenderSubtype equ state_extendersubtype
__X32VM equ state_x32vm
__x386_stacklow equ state_x386_stacklow
__LpCmdLine equ state_lpcmdline
__LpPgmName equ state_lppgmname
__dynend equ state_dynend
__curbrk equ state_curbrk
__STACKLOW equ state_stacklow
__STACKTOP equ state_stacktop
__ASTACKSIZ equ state_astacksiz
__ASTACKPTR equ state_astackptr
__cbyte equ state_cbyte
__cbyte2 equ state_cbyte2
__child equ state_child
__Envptr equ state_envptr
__Envseg equ state_envseg
__no87 equ state_no87
__FPE_handler equ state_fpe_handler
___FPE_handler equ state_fp_alias

segment _TEXT
__null_FPE_rtn:
    ret
