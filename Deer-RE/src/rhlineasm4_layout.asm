; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See the included license file "BUILDLIC.TXT" for license info.
; This file has been modified from Ken Silverman's original release

; Whole instruction pairs for the rhlineasm4_ line in raster.asm.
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
palette      equ 088888888h
tail_base    equ 088888888h
quad_base    equ 088888888h
neg_x        equ (-x_step) & 0ffffffffh
neg_y        equ (-y_step) & 0ffffffffh
neg_integer  equ (-integer_step) & 0ffffffffh
neg_palette  equ (-palette) & 0ffffffffh

saved_tail   equ 0
saved_height equ 4
shade        equ 8
borrow       equ 12
frame_size   equ 16

; PUSH EBP and the two destination patch writes come from Watcom.
; The compiled loop holds the X coordinate in ECX and pixels in EDX.
; The original uses EDX for X and EAX for pixels.
compiled_count:
    sub esp, frame_size
    mov [esp+shade], ecx
    mov ecx, edx
    mov edx, eax
    test eax, eax
    jle near $ + (491 - 14)
original_count:
    cmp eax, 0
    jle near $ + (269 - 4)

; EDI now contains the count. Skip six zero bytes before the scalar
; loop. A multiple of four enters the first dword group directly.
entry_offset equ 32
compiled_tail_test:
    mov [esp+saved_tail], ebp
    test al, 3
    jz short $ + (158 - 47)
original_tail_test:
    test edi, 3
    jz short $ + (107 - 38)
    jmp short .tail
    times (-(entry_offset + ($ - original_tail_test)) & 15) db 0
.tail:

; The X borrow becomes a mask in EBP at every stage. All five
; AND EBP,height instructions stay in the compiler output.
%macro sample 0
    mov al, [ebx]
    mov [esp+shade], al
    cmp ecx, x_step
%endmacro

%macro original_x 0
    sub edx, x_step
    sbb ebp, ebp
%endmacro

%macro original_y 0
    sub esi, y_step
    sbb ebx, integer_step
%endmacro

compiled_tail_fetch:
    mov eax, edx
    sample
    setb al
    movzx eax, al
    mov ebp, eax
    neg ebp
original_tail_fetch:
    mov cl, [ebx]
    original_x
    original_y
    mov al, [ecx+palette]

; Watcom saves the height while using EBP for the Y borrow. Its
; SUB EBX,EBP here is a different operation from the original one.
compiled_tail_step:
    add ecx, neg_x
    mov [esp+saved_height], ebp
    cmp esi, y_step
    setb dl
    movzx ebp, dl
    sub ebp, neg_integer
    sub ebx, ebp
    mov ebp, [esp+shade]
    add esi, neg_y
    sub ebx, [esp+saved_height]
    mov dl, [ebp+palette]
    sub ebp, neg_palette
    mov ebp, [esp+saved_tail]
original_tail_step:
    mov [edi+tail_base], al
    sub ebx, ebp

; DEC EDI is shared. Watcom writes at (new count + base + 1).
; The original uses (old count + base) before the decrement.
compiled_tail_repeat:
    mov [edi+ebp+1], dl
    test di, 3
    jnz short $ + (49 - 148)
original_tail_repeat:
    test edi, 3
    jnz short $ + (48 - 97)

; Both paths test EDI and skip the dword loop if the tail was enough.
compiled_group_test:
    jz near $ + (491 - 152)
original_group_test:
    jz near $ + (269 - 101)

%macro compiled_x 1
    sample
    setb %1
    movzx ebp, %1
    neg ebp
    add ecx, neg_x
%endmacro

%macro compiled_y 1
    cmp esi, y_step
    setb %1
    movzx eax, %1
    sub eax, neg_integer
    sub ebx, eax
%endmacro

%macro compiled_color 1
    mov ebp, [esp+shade]
    add esi, neg_y
    mov %1, [ebp+palette]
    mov eax, edx
%endmacro

; Group stages zero and two compute the next X step before reading
; the first color. The next Y step follows the second texture read.
%macro high_lane 0
    mov cl, [ebx]
    original_x
    original_y
%endmacro

%macro low_lane 0
    compiled_color dh
    sub ebp, neg_palette
    compiled_x al
    original_x
    mov ah, [ecx+palette]
    mov cl, [ebx]
    original_y
%endmacro

; Every SUB EBX,EBP in the dword loop still subtracts a masked height.
; The first and third Y steps move to before AND EBP,height.
compiled_stage_0:
    mov eax, edx
    compiled_x dh
original_stage_0:
    high_lane
compiled_y_0:
    compiled_y dh

stage_1:
    low_lane
compiled_y_1:
    compiled_y dl
original_color_1:
    mov al, [ecx+palette]
compiled_color_1:
    compiled_color dl

; SHL EAX,16 keeps the first pair in the upper half of the result.
compiled_stage_2:
    sub ebp, neg_palette
    mov edx, eax
    compiled_x dh
original_stage_2:
    high_lane
compiled_y_2:
    compiled_y dh

stage_3:
    low_lane
compiled_y_3:
    cmp esi, y_step
    setb byte [esp+borrow]
    movzx eax, byte [esp+borrow]
    sub eax, neg_integer
    sub ebx, eax
original_color_3:
    mov al, [ecx+palette]

; Both stores precede the shared SUB EDI,4. The saved byte offset
; exceeds the writable dword offset by three.
compiled_store:
    mov ebp, [esp+shade]
    add esi, neg_y
    mov dl, [ebp+palette]
    sub ebp, neg_palette
    mov ebp, [esp+saved_tail]
    mov [edi+ebp-3], edx
original_store:
    mov [edi+quad_base], eax

compiled_repeat:
    jnz near $ + (158 - 485)
original_repeat:
    jnz near $ + (107 - 263)
compiled_exit:
    mov eax, edx
    add esp, frame_size
