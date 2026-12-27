; Selecting floating point formatting registers the priority-32 initializer.
.386p
name fltused
_TEXT segment word public use32 'CODE'
extrn __setEFGfmt_:near
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA
include rtseg.inc

public _fltused_
_fltused_ equ 0

XI segment word public use32 'DATA'
    db 0, 32
    dd offset __setEFGfmt_
XI ends
end
