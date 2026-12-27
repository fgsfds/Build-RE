.386p
name clockxib
_TEXT segment word public use32 'CODE'
extrn __clock_init_:near, __clock_:near
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA
include rtseg.inc

XI segment word public use32 'DATA'
    db 0, 32
    dd offset __clock_init_
XI ends

public clock_
_TEXT segment word public use32 'CODE'
include clockxib.inc
_TEXT ends
end
