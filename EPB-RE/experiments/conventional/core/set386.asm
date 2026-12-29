.386p
name set386
_TEXT segment para public use32 'CODE'
extrn __STOSB:near
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public memset_
assume cs:_TEXT, ds:DGROUP
_TEXT segment para public use32 'CODE'
include set386.inc
_TEXT ends
end
