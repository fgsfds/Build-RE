; Adapted from Deer-RE b587a78, src/conventional/_8087386.asm.
; Adapted from Fate-RE 9ab1b9ed, experiments/conventional/_8087386.asm.
; Detect the coprocessor before floating-point initialization.
.386p
name _8087386
_TEXT segment word public use32 'CODE'
extrn __chk8087_:near
_TEXT ends
_DATA segment dword public use32 'DATA'
extrn __no87:word
_DATA ends
DGROUP group _DATA
include rtseg.inc

_DATA segment dword public use32 'DATA'
public __8087, __real87
__8087 db 0
__real87 db 0
_DATA ends

XI segment word public use32 'DATA'
    db 0, 2
    dd offset __chk8087_
XI ends
end
