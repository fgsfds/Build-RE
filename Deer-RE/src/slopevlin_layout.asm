; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See the included license file "BUILDLIC.TXT" for license info.
; This file has been modified from Ken Silverman's original release

; Whole instruction pairs for the slopevlin2_ columns in raster.asm.
segment _TEXT public align=16 use32 class=CODE
segment CONST public align=4 use32 class=DATA
segment CONST2 public align=4 use32 class=DATA
segment _DATA public align=4 use32 class=DATA
segment _BSS public align=4 use32 class=BSS
group DGROUP CONST CONST2 _DATA _BSS
group FLAT
segment _TEXT

extern _renderer_slope_y1, _renderer_slope_y2

; The two columns have separate setup operands, even when they agree.
mask1       equ 088000088h
mask2       equ 088000088h
rotation1   equ 6
rotation2   equ 6
texture1    equ 088888888h
texture2    equ 088888888h
palette1    equ 088888888h
palette2    equ 088888888h
stride      equ 088888888h

; Watcom keeps the first coordinate in EBP and the second on the stack.
; The placed loop keeps both registers and clears the high bits of ECX.
compiled_frame:
    sub esp, 4
    mov ebp, edx
    mov [esp], esi
original_frame:
    xor ecx, ecx

; Each shift pair is one rotate. Watcom saves EAX before the first
; X step to recover carry by comparison. The original uses CF directly.
compiled_first:
    mov edx, ebp
    and edx, mask1
    mov ecx, edx
    shl edx, rotation1
    shr ecx, 32 - rotation1
    mov esi, eax
    or ecx, edx
original_first:
    mov ebp, edx
    and ebp, mask1
    rol ebp, rotation1

; The first ADD EAX comes from Watcom. Consume its carry, read the
; texel, then start the second index before the shared AL lookup.
compiled_first_step:
    cmp eax, esi
    setb al
    movzx edx, al
    add edx, [_renderer_slope_y1 wrt FLAT]
    sub ecx, (-texture1 & 0ffffffffh)
    add ebp, edx
    movzx ecx, byte [ecx]
original_first_step:
    adc edx, [_renderer_slope_y1 wrt FLAT]
    mov cl, [ebp+texture1]
    mov ebp, esi

; The compiler also advances ECX past the first palette access.
; The next texture load replaces CL in the original loop.
compiled_second:
    sub ecx, (-palette1 & 0ffffffffh)
    mov esi, [esp]
    mov ecx, esi
    and ecx, mask2
    mov edx, ecx
    shl edx, rotation2
    shr ecx, 32 - rotation2
    mov esi, ebx
    or ecx, edx
original_second:
    and ebp, mask2
    rol ebp, rotation2

; MOV CL preserves carry from the shared ADD EBX. The texture read
; precedes the second Y step in both versions.
compiled_second_step:
    cmp ebx, esi
    setb ah
    sub ecx, (-texture2 & 0ffffffffh)
    movzx edx, ah
    movzx ecx, byte [ecx]
    add edx, [_renderer_slope_y2 wrt FLAT]
    add [esp], edx
original_second_step:
    mov cl, [ebp+texture2]
    adc esi, [_renderer_slope_y2 wrt FLAT]

; Watcom advances the destination before DEC BL, then stores one
; stride back. The original advances after the store with LEA.
compiled_advance:
    sub edi, (-stride & 0ffffffffh)
    sub ecx, (-palette2 & 0ffffffffh)
original_advance:

compiled_write:
    mov [edi+(-stride & 0ffffffffh)], ax
    test bl, bl
    jnz near $ - (156 - 9)
original_write:
    mov [edi], ax
    lea edi, [edi+stride]
    jnz short $ - (84 - 3)
    pop ebp

; MOV EAX,EDI and RET are shared.
compiled_unwind:
    add esp, 4
    pop ebp
original_unwind:
