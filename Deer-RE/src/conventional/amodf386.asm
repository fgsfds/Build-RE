.386p
name amodf386
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment word public use32 'DATA'
_DATA ends
DGROUP group _DATA

public __ModF, __ZBuf2F
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
; WASM and NASM use opposite register fields for register exchanges.
swap_registers macro dst, src
    xchg src, dst
endm
include amodf386.inc
_TEXT ends
end
