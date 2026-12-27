; Adapted from Fate-RE 9ab1b9ed, experiments/conventional/stinit.asm.
; Initialize the standard streams and flush open files on termination.
.386p
name stinit
_TEXT segment word public use32 'CODE'
extrn __InitFiles_:near
extrn __full_io_exit_:near
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA
_BSS segment dword public use32 'BSS'
_BSS ends
DGROUP group _BSS
include rtseg.inc

_BSS segment dword public use32 'BSS'
public ___OpenStreams
___OpenStreams dd ?
_BSS ends

XI segment word public use32 'DATA'
    db 0, 32
    dd offset __InitFiles_
XI ends

YI segment word public use32 'DATA'
    db 0, 32
    dd offset __full_io_exit_
YI ends
end
