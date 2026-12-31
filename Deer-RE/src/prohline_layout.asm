; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See the included license file "BUILDLIC.TXT" for license info.
; This file has been modified from Ken Silverman's original release

; Whole instruction pairs for the prohlineasm4_ row in raster.asm.
segment _TEXT public align=16 use32 class=CODE
segment CONST public align=4 use32 class=DATA
segment CONST2 public align=4 use32 class=DATA
segment _DATA public align=4 use32 class=DATA
segment _BSS public align=4 use32 class=BSS
group DGROUP CONST CONST2 _DATA _BSS
group FLAT
segment _TEXT

palette_base equ 088888888h
texture_base equ 088888888h

; LEA includes the palette displacement before ECX takes the X phase.
compiled_palette:
    mov ebp, ecx
original_palette:
    lea ebp, [ecx+palette_base]

; Watcom applies the equivalent displacement after setting up ESI.
compiled_offset:
    sub ebp, (-palette_base & 0ffffffffh)
original_offset:

; The original MOVZX combines the masked X, shifted Y and patchable
; texture base in one address. Both versions clear the high 24 bits.
compiled_texture:
    add eax, ebx
    sub eax, (-texture_base & 0ffffffffh)
    movzx eax, byte [eax]
original_texture:
    movzx eax, byte [eax+ebx+texture_base]

; The loop starts at MOV EAX,ECX in both versions.
compiled_test:
    compiled_loop equ $ - (60 - 16)
    jnz short compiled_loop
original_test:
    original_loop equ $ - (56 - 14)
    jnz short original_loop
