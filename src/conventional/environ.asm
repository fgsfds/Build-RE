; Adapted from Fate-RE 9ab1b9ed, experiments/conventional/environ.asm.
; The environment vector and ownership mask start empty.
.386p
name environ
_TEXT segment word public use32 'CODE'
extrn __setenvp_:near
_TEXT ends
_DATA segment dword public use32 'DATA'
_DATA ends
DGROUP group _DATA
include rtseg.inc

_DATA segment dword public use32 'DATA'
public _environ, ___env_mask
_environ dd 0
___env_mask dd 0
_DATA ends

XI segment word public use32 'DATA'
    db 0, 32
    dd offset __setenvp_
XI ends
end
