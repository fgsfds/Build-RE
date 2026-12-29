.386p
name stjmp386
extrn ___longjmp_handler:dword
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

store_selector macro disp, selector
    mov word ptr [eax + disp], selector
endm
public _setjmp_, longjmp_
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include stjmp386.inc
_TEXT ends
end
