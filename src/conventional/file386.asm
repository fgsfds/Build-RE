.386p
name file386
_TEXT segment word public use32 'CODE'
extrn __doserror_:near
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public _dos_close_, _dos_commit_, _dos_open_
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include file386.inc
_TEXT ends
end
