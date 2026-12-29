; Duplicate the two source bits across pairs of color planes.
two_plane_color_map:
    db 0, 3, 12, 15

; A length byte precedes each movement or plot fragment.
    db _EGAMoveUpHi_.fragment_end - _EGAMoveUpHi_
_EGAMoveUpHi_:
    sub edi, 80
.fragment_end:
    ret

    db _EGAMoveDownHi_.fragment_end - _EGAMoveDownHi_
_EGAMoveDownHi_:
    add edi, 80
.fragment_end:
    ret

    db _EGAMoveUpLo_.fragment_end - _EGAMoveUpLo_
_EGAMoveUpLo_:
    sub edi, 40
.fragment_end:
    ret

    db _EGAMoveDownLo_.fragment_end - _EGAMoveDownLo_
_EGAMoveDownLo_:
    add edi, 40
.fragment_end:
    ret

    db _EGAMoveLeft_.fragment_end - _EGAMoveLeft_
_EGAMoveLeft_:
    rol ch, 1
    sbb edi, 0
.fragment_end:
    ret

    db _EGAMoveRight_.fragment_end - _EGAMoveRight_
_EGAMoveRight_:
    ror ch, 1
    adc edi, 0
.fragment_end:
    ret

    db _EGARep_.fragment_end - _EGARep_
_EGARep_:
    push edx
    rr mov, cl, al
    mov al, 8
    mov edx, 0x3ce
    rr mov, ah, ch
    out dx, ax
    rr mov, al, cl
    xchg byte es:[edi], cl
    pop edx
.fragment_end:
    ret

_EGAGetDotMono_:
    push ebx
    mov ebx, 0x202
    jmp short _EGAGetDot_.read

_EGAGetDotEO_:
    push ebx
    mov ebx, 0x202
    test edi, 1
    je short .select
    inc bh
.select:
    jmp short _EGAGetDot_.read

_EGAGetDot_:
    push ebx
    mov ebx, 0x301
.read:
    push edx
    mov edx, 0x3ce
    mov ch, 0x80
    shr ch, cl
    mov al, 4
    out dx, al
    inc edx
    rr xor, cl, cl
    rr mov, al, bh
.next:
    shl cl, 1
    out dx, al
    test byte es:[edi], ch
    je short .advance
    or cl, 1
.advance:
    rr sub, al, bl
    jge short .next
    rr mov, al, cl
    rr xor, ah, ah
    pop edx
    pop ebx
    ret
