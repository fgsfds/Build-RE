; Layout differences in move_actor_. Watcom 10.5 emits the first half
; of each pair. The second half preserves the original register selection.
; Both sides name the same external operands, in the same order.
segment _TEXT public align=16 use32 class=CODE
segment CONST public align=4 use32 class=DATA
segment CONST2 public align=4 use32 class=DATA
segment _DATA public align=4 use32 class=DATA
segment _BSS public align=4 use32 class=BSS
group DGROUP CONST CONST2 _DATA _BSS
group FLAT
segment _TEXT
extern _sintable, _g_p, _players, _rdnk_friction
; Name the preceding word separately to retain the scaled index without a base.
previous_word equ _sintable - 2

; These branches cross one resized block. Destinations and sites are
; offsets in the unlinked function. Both instructions retain the width.
%macro retarget 5
    %1 %2 $ + %4 - %3
    %1 %2 $ + %4 - %3 + %5
%endmacro

alternate_jump equ 0x343
next_jump      equ 0x389
retarget je,  near,  0x2fe, next_jump,      phase_delta
retarget jne, short, 0x313, alternate_jump, phase_delta
retarget jge, short, 0x31f, next_jump,      phase_delta

; The signed table load includes the preceding word. The common tail
; sign-extends its upper half, then replaces EAX from EDX before IDIV.
%macro jump_phase 1
    mov %1, ebx
    shl %1, 4
    add %1, 512
    and %1, 2047
    mov edx, [nosplit %1*2 + previous_word wrt FLAT]
%endmacro
compiled_phase:
    jump_phase edx
original_phase:
    jump_phase eax
end_phase:
phase_delta equ (end_phase - original_phase) - (original_phase - compiled_phase)

finish        equ 0xc9b
shade         equ 0xc11
after_damping equ 0x9b2
far_player    equ 0x8eb
retarget je,  near, 0x50f, finish,        damping_delta
retarget jg,  near, 0x51f, finish,        damping_delta
retarget jmp, near, 0x55d, finish,        damping_delta
retarget jmp, near, 0x57a, finish,        damping_delta
retarget je,  near, 0x63d, shade,         damping_delta
retarget je,  near, 0x7ef, after_damping, damping_delta
retarget jge, near, 0x7ff, far_player,    damping_delta
retarget jbe, near, 0x809, far_player,    damping_delta
retarget jmp, near, 0x875, after_damping, damping_delta

player_size equ 0x623
posxv       equ 0x24c
posyv       equ 0x250
; EBP - 32 belongs to the frame. After the load, the common movement
; path overwrites this slot with the sector index before its next read.
saved_y     equ -0x20

; EAX arrives with the first mulscale result. Both versions store X
; before reading friction and Y, leaving EAX, EDX and CL for mulscale.
compiled_damping:
    mov edx, eax
    mov eax, [_g_p - 2 wrt FLAT]
    sar eax, 16
    imul eax, eax, player_size
    mov [_players + eax + posxv wrt FLAT], edx
    mov edx, [_rdnk_friction wrt FLAT]
    mov eax, [_players + eax + posyv wrt FLAT]
    sub edx, 0x2000
original_damping:
    mov edx, [_g_p - 2 wrt FLAT]
    sar edx, 16
    imul edx, edx, player_size
    mov [_players + edx + posxv wrt FLAT], eax
    mov eax, [_rdnk_friction wrt FLAT]
    mov edx, [_players + edx + posyv wrt FLAT]
    sub eax, 0x2000
    mov [ebp + saved_y], edx
    mov edx, eax
    mov eax, [ebp + saved_y]
end_damping:
damping_delta equ (end_damping - original_damping) - (original_damping - compiled_damping)
