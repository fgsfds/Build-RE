; Adapted from Deer-RE b587a78. See the startup library notes.
.386p
.387
name fchop
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
extrn __8087:byte
_DATA ends
DGROUP group _DATA

public __CHP
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include fchop.inc
_TEXT ends
end
