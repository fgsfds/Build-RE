; Adapted from Fate-RE 59df3ddd, experiments/conventional/inirt386.asm.
.386p
name inirt386
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA
include rtseg.inc

public __InitRtns, __FiniRtns
assume cs:_TEXT, ds:DGROUP
LOAD_BOUND macro dest, bound_name
    mov dest, offset DGROUP:bound_name
endm
_TEXT segment word public use32 'CODE'
include inirt.inc
_TEXT ends
end
