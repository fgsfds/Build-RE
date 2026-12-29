; Adapted from Deer-RE b587a78, src/conventional/modf387.asm.
.386p
.387
name modf387
_TEXT segment word public use32 'CODE'
extrn __CHP:near
_TEXT ends
_DATA segment word public use32 'DATA'
extrn __8087:byte
_DATA ends
DGROUP group _DATA

public modf_
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include modf387.inc
_TEXT ends
end
