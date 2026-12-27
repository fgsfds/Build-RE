.386p
name fdfs386
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __FDFS
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include fdfs386.inc
_TEXT ends
end
