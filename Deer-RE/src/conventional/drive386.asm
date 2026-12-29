.386p
name drive386
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public _dos_getdrive_, _dos_setdrive_
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include drive386.inc
_TEXT ends
end
