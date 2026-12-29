.386p
name error386
_TEXT segment word public use32 'CODE'
extrn __set_errno_dos_:near
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __doserror_
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include error386.inc
_TEXT ends
end
