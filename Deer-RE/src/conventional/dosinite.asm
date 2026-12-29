; Watcom MATH387R. Share the startup and shutdown paths with NASM.
.386p
.387
name dosinite
_TEXT segment word public use32 'CODE'
_TEXT ends
_DATA segment dword public use32 'DATA'
_DATA ends
DGROUP group _DATA

extrn __int7:near, __int7_pl3:near, __hook387:near, __unhook387:near
_DATA segment dword public use32 'DATA'
extender_config db 64 dup(0)
saved_vector_offset dd 0
saved_vector_selector dw 0
saved_msw_bits dw 0
fpu_handler_installed db 0
extrn __8087:byte, __8087cw:word, __Extender:byte, __X32VM:byte
extrn __D16Infoseg:word, __x386_zero_base_selector:word, __GDAptr:dword
_DATA ends

public __sys_init_387_emulator, __sys_fini_387_emulator
assume cs:_TEXT, ds:DGROUP
_TEXT segment word public use32 'CODE'
; WASM infers the operand-size prefix from the word operands.
o16 equ <>

; The original records mark the selector read as data in _TEXT
; at 010Ah..010Ch. MOV CX, CS alone would lose that OMF range.
load_gate_selector macro
    db 66h, 8ch, 0c9h     ; mov cx, cs
endm

include dosinite.inc
_TEXT ends
end
