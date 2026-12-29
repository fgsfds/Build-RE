.386p
name __mtherr
_TEXT segment word public use32 'CODE'
extrn matherr_:near
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __matherr
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include __mtherr.inc
_TEXT ends
end
