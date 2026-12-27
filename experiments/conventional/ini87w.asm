; Adapted from Deer-RE b587a78. See the startup library notes.
.386p
.387
name ini87386
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __init_80x87
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
include ini87386.inc
_TEXT ends
end
