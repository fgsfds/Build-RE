; Common storage for the Pentium division check and the division helpers.
.386p
name chipvar
_TEXT segment word public use32 'CODE'
extrn verify_pentium_fdiv_bug_:near
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public ___chipbug, __chipbug
_DATA segment word public use32 'DATA'
___chipbug label dword
__chipbug dd 0
_DATA ends
end
