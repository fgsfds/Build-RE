; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See the included license file "BUILDLIC.TXT" for license info.
; This file has been modified from Ken Silverman's original release

; Whole instruction pairs for the rmhlineasm4_ masked line in raster.asm.
segment _TEXT public align=16 use32 class=CODE
segment CONST public align=4 use32 class=DATA
segment CONST2 public align=4 use32 class=DATA
segment _DATA public align=4 use32 class=DATA
segment _BSS public align=4 use32 class=BSS
group DGROUP CONST CONST2 _DATA _BSS
group FLAT
segment _TEXT

x_step       equ 088888888h
y_step       equ 088888888h
integer_step equ 088888888h
height       equ 088888888h
palette      equ 088888888h
destination  equ 088888888h

; EAX starts with the count. Nonpositive counts return it unchanged.
; The placed loop needs neither the saved result nor the two spill slots.
compiled_count:
    sub esp, 12
    mov [esp+4], eax
    test eax, eax
    jle near $ + (140 - 10)
original_count:
    cmp eax, 0
    jle short $ + (82 - 4)

; Watcom computes the base, patches the destination and copies the
; count to EDI. The original leaves the count there, skipping eleven
; zero bytes to reach the 16-byte loop boundary.
entry_offset equ 19
compiled_entry:
    mov [esp+8], eax
    lea edi, [eax+ebp]
original_entry:
    jmp short .loop
    times (-(entry_offset + ($ - original_entry)) & 15) db 0
.loop:

; Both sides fetch the texel into CL. The original folds both borrows
; into SBB before the shared AND EBP,height. EBP is zero or all ones.
compiled_borrow:
    cmp edx, x_step
    setb al
    mov ebp, eax
    and ebp, 255
    neg ebp
original_borrow:
    sub edx, x_step
    sbb ebp, ebp
    sub esi, y_step
    sbb ebx, integer_step

; Watcom spills the masked height and computes the Y borrow separately.
; All three phase updates have already happened in the placed code.
compiled_phase:
    add edx, (-x_step & 0ffffffffh)
    mov [esp], ebp
    cmp esi, y_step
    setb al
    mov ebp, eax
    and ebp, 255
    sub ebp, (-integer_step & 0ffffffffh)
    add esi, (-y_step & 0ffffffffh)
    sub ebx, ebp
original_phase:

; CMP CL,255 comes from Watcom. On a hit both loops skip the palette
; and destination. The patched destination operand starts at offset 73.
compiled_pixel:
    je short .skip
    lea ebp, [ecx+palette]
    mov al, [ebp]
    mov [esp+4], al
    mov [edi], al
.skip:
original_pixel:
    je short .skip
    mov al, [ecx+palette]
    mov [edi+destination], al
.skip:

; Restore the horizontal borrow and the count for every texel. The
; placed code already has them in EBP and EDI at SUB EBX,EBP.
compiled_restore:
    mov ebp, [esp]
    mov eax, [esp+8]
    dec edi
original_restore:

; The original decrements its count in EDI, updating the effective
; address at the same time. EAX holds the latest nontransparent result.
compiled_test:
    dec eax
    mov [esp+8], eax
    jnz short $ - (138 - 36)
original_test:
    dec edi
    jnz short $ - (80 - 32)

; Both the skip and the final fall-through restore EBP directly.
compiled_unwind:
    mov eax, [esp+4]
    add esp, 12
original_unwind:
