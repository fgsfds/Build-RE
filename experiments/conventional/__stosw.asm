; Adapted from Deer-RE b587a78. See the startup library notes.
.386p
name __stos
_TEXT segment para public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __STOSB, __STOSD
assume cs:_TEXT, ds:DGROUP
_TEXT segment para public use32 'CODE'
include rtfill.inc
_TEXT ends
end
