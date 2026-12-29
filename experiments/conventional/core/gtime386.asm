.386p
name gtime386
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public _dos_getdate_, _dos_gettime_
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include gtime386.inc
_TEXT ends
end
