; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See the included license file "BUILDLIC.TXT" for license info.
; This file has been modified from Ken Silverman's original release

; Whole instruction pairs for the mvlineasm1_ overlay in raster.asm.
; Watcom retains the texture read, transparency test, pixel store and
; writable stride. EAX holds the increment until the return.
segment _TEXT public align=16 use32 class=CODE
segment CONST public align=4 use32 class=DATA
segment CONST2 public align=4 use32 class=DATA
segment _DATA public align=4 use32 class=DATA
segment _BSS public align=4 use32 class=BSS
group DGROUP CONST CONST2 _DATA _BSS
group FLAT
segment _TEXT

; The MOV EBP,EBX between these spills leaves EAX alone.
compiled_frame:
    sub esp, 4
    mov [esp], eax
original_frame:

compiled_reload:
    mov eax, [esp]
original_reload:

; Both loops copy the current phase into EBX. The original delays
; the phase update past the store and keeps A+0517h writable.
compiled_index:
    add edx, eax
original_index:
    shr ebx, 32

; The original palette address uses EBP as the SIB base. Both
; branches skip the following two-byte MOV [EDI],BL as well.
store_size equ 2
compiled_skip:
    je short compiled_store + store_size
    mov bl, [ebx+ebp]
compiled_store:
original_skip:
    je short original_store + store_size
    mov bl, [ebp+ebx]
original_store:

; EDX advances once for both opaque and transparent pixels.
compiled_advance:
    dec ecx
original_advance:
    add edx, eax

; SUB sets CF on underflow. Watcom compares the decremented count
; with -1. Both branch to MOV EBX,EDX to sample the next pixel.
compiled_test:
    compiled_loop equ $ - (36 - 12)
    cmp ecx, -1
    jnz short compiled_loop
original_test:
    original_loop equ $ - (30 - 3)
    sub ecx, 1
    jnc short original_loop
    pop ebp

; EBP is restored before Watcom's MOV EAX,EDX and RET.
compiled_unwind:
    add esp, 4
    pop ebp
original_unwind:
