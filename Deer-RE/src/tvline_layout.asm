; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See the included license file "BUILDLIC.TXT" for license info.
; This file has been modified from Ken Silverman's original release

; Whole instruction pairs for the tvlineasm1_ translucent column in raster.asm.
segment _TEXT public align=16 use32 class=CODE
segment CONST public align=4 use32 class=DATA
segment CONST2 public align=4 use32 class=DATA
segment _DATA public align=4 use32 class=DATA
segment _BSS public align=4 use32 class=BSS
group DGROUP CONST CONST2 _DATA _BSS
group FLAT
segment _TEXT

palette_base equ 088888888h
blend_table  equ 088888888h

; The original keeps the increment in EBP.
; Clearing EAX keeps bits 16..31 zero between the AL and AH loads.
compiled_frame:
    mov ebp, esp
    push eax
    push ebx
original_frame:
    mov ebp, eax
    xor eax, eax

; INC ECX and the palette patch store come from the compiler. The jump
; at offset 12 skips the zero alignment before the 16-byte loop boundary.
; Charge the entire aligned entry, including the unchanged MOV EBX,EDX.
entry_offset equ 12
compiled_entry:
    mov ebx, edx
    add edx, [ebp-4]
original_entry:
    jmp short .loop
    times (-(entry_offset + ($ - original_entry)) & 15) db 0
.loop:
    mov ebx, edx
    shr ebx, 32

; A transparent pixel skips both reads and the store. The placed
; palette displacement is the target of the store at offset 6.
compiled_palette:
    je short $ + (42 - 23)
    add ebx, [ebp-8]
    movzx eax, byte [ebx]
original_palette:
    je short $ + (43 - 27) + (original_advance - original_store)
    mov al, [ebx+palette_base]

; The compiler supplies MOV AH,[EDI]. Translucency setup can swap
; the two byte registers by modifying the palette and background reads.
compiled_blend:
    sub eax, (-blend_table & 0ffffffffh)
    mov al, [eax]
original_blend:
    mov al, [eax+blend_table]

; Keep the store and the following phase update together. The skip
; target is the ADD, which runs on transparent pixels as well.
compiled_store:
    mov [edi], al
original_store:
    mov [edi], al
original_advance:
    add edx, ebp

compiled_test:
    compiled_loop equ $ - (49 - 12)
    jnz short compiled_loop
original_test:
    original_loop equ $ - (54 - 16)
    jnz short original_loop
    pop ebp

; The original restores EBP before the compiler's MOV EAX,EDX.
compiled_unwind:
    leave
original_unwind:
