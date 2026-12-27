; Adapted from Fate-RE 9ab1b9ed, experiments/conventional/argcv386.asm.
; Argument count and vector populated at startup priority 32.
.386p
name argcv386
_TEXT segment word public use32 'CODE'
extrn __Init_Argv_:near
_TEXT ends
_DATA segment dword public use32 'DATA'
_DATA ends
DGROUP group _DATA
include rtseg.inc

_DATA segment dword public use32 'DATA'
public __argc, __argv
__argc dd 0
__argv dd 0
_DATA ends

XI segment word public use32 'DATA'
    db 0, 32
    dd offset __Init_Argv_
XI ends
end
