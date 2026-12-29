; CGA plot, move, read and copy entries. The length immediately before
; each line fragment tells the generator how much to copy, excluding RET.
    db _CoXor__fragment_end - _CoXor_
_CoXor_:
    xor byte ptr es:[edi], al
_CoXor__fragment_end:
    ret

    db _CoAnd__fragment_end - _CoAnd_
_CoAnd_:
    rr or, al, ch
    and byte ptr es:[edi], al
    rr xor, al, ch
_CoAnd__fragment_end:
    ret

    db _CoRep__fragment_end - _CoRep_
_CoRep_:
    mov ah, byte ptr es:[edi]
    rr and, ah, ch
    rr or, ah, al
    mov byte ptr es:[edi], ah
_CoRep__fragment_end:
    ret

    db _CoOr__fragment_end - _CoOr_
_CoOr_:
    or byte ptr es:[edi], al
_CoOr__fragment_end:
    ret

    db _Move2Right__fragment_end - _Move2Right_
_Move2Right_:
    ror al, cl
    ror ch, cl
    sbb edi, -1
_Move2Right__fragment_end:
    ret

    db _Move1Right__fragment_end - _Move1Right_
_Move1Right_:
    ror al, 1
    ror ch, 1
    sbb edi, -1
_Move1Right__fragment_end:
    ret

    db _Move2Left__fragment_end - _Move2Left_
_Move2Left_:
    rol al, cl
    rol ch, cl
    adc edi, -1
_Move2Left__fragment_end:
    ret

    db _Move1Left__fragment_end - _Move1Left_
_Move1Left_:
    rol al, 1
    rol ch, 1
    adc edi, -1
_Move1Left__fragment_end:
    ret

    db _MoveUp__fragment_end - _MoveUp_
_MoveUp_:
    push ebx
    rr mov, bx, di
    and bx, 08000h
    and di, 07fffh
    sub di, 02000h
    jae short _MoveUp__restore_bank
    add di, 03fb0h
_MoveUp__restore_bank:
    rr or, di, bx
    pop ebx
_MoveUp__fragment_end:
    ret

    db _MoveDown__fragment_end - _MoveDown_
_MoveDown_:
    push ebx
    rr mov, bx, di
    and bx, 08000h
    and di, 07fffh
    sub di, 01fb0h
    jae short _MoveDown__restore_bank
    add di, 03fb0h
_MoveDown__restore_bank:
    rr or, di, bx
    pop ebx
_MoveDown__fragment_end:
    ret

_Get1Dot_:
    mov al, byte ptr es:[edi]
    sub cl, 7
    neg cl
    shr al, cl
    and al, 1
    rr xor, ah, ah
    ret

_Get2Dot_:
    mov al, byte ptr es:[edi]
    sub cl, 6
    neg cl
    shr al, cl
    and al, 3
    rr xor, ah, ah
    ret

_Pix2Copy_:
    shl ecx, 1
_Pix1Copy_:
    push ds
    mov ds, esi
    rr mov, esi, eax
    call select_bitmap_action
    call BitCopy
    call BitReplace
    pop ds
    ret

_Pix2Read_:
    shl ecx, 1
_Pix1Read_:
    push ds
    mov ds, esi
    rr mov, esi, eax
    call BitCopy
    pop ds
    ret

; Plot order is replace, XOR, AND, OR in both callback tables.
bitmap_action_table:
    dd offset BitReplace
    dd offset BitXor
    dd offset BitAnd
    dd offset BitOr

select_bitmap_action:
    movzx ebx, word ptr ss:[__PlotAct]
    jmp dword ptr cs:[ebx*4 + bitmap_action_table]

pixel_action_table:
    dd offset _CoRep_
    dd offset _CoXor_
    dd offset _CoAnd_
    dd offset _CoOr_
