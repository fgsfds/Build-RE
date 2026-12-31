; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See the included license file "BUILDLIC.TXT" for license info.
; This file has been modified from Ken Silverman's original release

; Whole instruction pairs for the vlineasm1_ overlay in raster.asm.
; Empty placed ranges remove Watcom's spills. The other instructions
; stay in the compiler object, including the two writable stride operands.
segment _TEXT public align=16 use32 class=CODE
segment CONST public align=4 use32 class=DATA
segment CONST2 public align=4 use32 class=DATA
segment _DATA public align=4 use32 class=DATA
segment _BSS public align=4 use32 class=BSS
group DGROUP CONST CONST2 _DATA _BSS
group FLAT
segment _TEXT

; EAX holds the increment throughout the original loop.
compiled_frame:
    sub esp, 8
    mov [esp+4], eax
original_frame:

; Watcom folds the default shift (32 & 31). setupvlineasm_ later
; writes the count at A+04eeh. EBX already holds the current phase.
compiled_index:
    mov [esp], edx
original_index:
    shr ebx, 32

; MOV BL has already replaced just the low byte in EBX.
compiled_increment:
    mov [esp], bl
    mov ebx, [esp]
    add edx, [esp+4]
original_increment:
    add edx, eax

; Preserve the original SIB base and its zero displacement.
compiled_palette:
    mov bl, [ebx+ebp]
original_palette:
    mov bl, [ebp+ebx]

; The branches in the two loops target MOV EBX,EDX. DEC ECX sets
; ZF before the two MOVs, which leave it unchanged.
compiled_test:
    compiled_loop equ $ - (47 - 17)
    test ecx, ecx
    jnz short compiled_loop
original_test:
    original_loop equ $ - (33 - 10)
    jnz short original_loop
    pop ebp

; EBP is restored before Watcom's MOV EAX,EDX and RET.
compiled_unwind:
    add esp, 8
    pop ebp
original_unwind:
