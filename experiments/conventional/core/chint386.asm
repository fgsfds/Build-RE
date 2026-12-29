.386p
name chint386
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public _chain_intr_
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include chint386.inc
_TEXT ends
end
