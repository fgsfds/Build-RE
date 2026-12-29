.386p
name cmp386
_TEXT segment para public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public strcmp_
assume cs:_TEXT, ds:DGROUP
_TEXT segment para public use32 'CODE'
include cmp386.inc
_TEXT ends
end
