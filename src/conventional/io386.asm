.386p
name io386
_TEXT segment word public use32 'CODE'
extrn __doserror_:near
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public _dos_read_, _dos_write_
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include io386.inc
_TEXT ends
end
