; Adapted from Deer-RE b587a78, src/conventional/crwd386.asm.
; Adapted from Fate-RE 9ab1b9ed, experiments/conventional/crwd386.asm.
; Watcom 386 startup state shared by the extender and DOS services.
.386p
name crwd386
_TEXT segment byte public use32 'CODE'
_TEXT ends
_DATA segment dword public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __psp, __osmajor, __osminor, __Extender, __ExtenderSubtype
public __X32VM, __x386_stacklow, __LpCmdLine, __LpPgmName
public __dynend, __curbrk, __STACKLOW, __STACKTOP, __ASTACKSIZ, __ASTACKPTR
public __cbyte, __cbyte2, __child, __Envptr, __Envseg, __no87
public __FPE_handler, ___FPE_handler

_TEXT segment byte public use32 'CODE'
__null_FPE_rtn proc near private
    ret
__null_FPE_rtn endp
_TEXT ends

_DATA segment dword public use32 'DATA'
__dynend  dd 0
__curbrk  dd 0
__LpCmdLine  dd 0
__LpPgmName  dd 0
__psp  dd 0
__x386_stacklow label dword
__STACKLOW  dd 0
__STACKTOP  dd 0
__ASTACKSIZ  dd 0
__ASTACKPTR  dd 0
__cbyte  dd 0
__cbyte2  dd 0
__child  dd 0
__no87  dw 0
__Extender  db 0
__ExtenderSubtype  db 0
__X32VM  db 0
__Envptr  dd 0
__Envseg  dw 0
__osmajor  db 0
__osminor  db 0
__FPE_handler label dword
___FPE_handler  dd offset __null_FPE_rtn
_DATA ends
end
