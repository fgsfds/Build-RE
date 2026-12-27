; Adapted from Fate-RE 9ab1b9ed, experiments/conventional/seg386.asm.
.386p
name seg386
.dosseg
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

; Absolute DOS extender selector marker resolved by WLINK.
public __DOSseg__
__DOSseg__ equ 1234h
end
