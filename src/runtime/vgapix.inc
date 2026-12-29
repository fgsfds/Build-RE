; Mode 13h byte pixels. The line drawer copies the movement and plot
; fragments using the length byte before each entry, excluding RET.
    db _And19_.fragment_end - _And19_
_And19_:
    and byte es:[edi], al
.fragment_end:
    ret

    db _Rep19_.fragment_end - _Rep19_
_Rep19_:
    mov byte es:[edi], al
.fragment_end:
    ret

    db _MoveUp19_.fragment_end - _MoveUp19_
_MoveUp19_:
    sub edi, 320
.fragment_end:
    ret

    db _MoveDown19_.fragment_end - _MoveDown19_
_MoveDown19_:
    add edi, 320
.fragment_end:
    ret

    db _MoveLeft19_.fragment_end - _MoveLeft19_
_MoveLeft19_:
    dec edi
.fragment_end:
    ret

    db _MoveRight19_.fragment_end - _MoveRight19_
_MoveRight19_:
    inc edi
.fragment_end:
    ret

_GetDot19_:
    mov al, byte es:[edi]
    rr xor, ah, ah
    ret

pixel_ops:
    dd _Rep19_
    dd _CoXor_
    dd _And19_
    dd _CoOr_

_Zap19_:
    movzx ebx, word ss:[__PlotAct]
    rr or, ebx, ebx
    jne short .select_action
    rep stosb
    jmp short .done
.select_action:
    mov ebx, dword cs:[ebx*4 + pixel_ops]
.draw_next:
    call ebx
    inc edi
    loop .draw_next
.done:
    ret

_Fill19_:
    rr mov, dl, cl
    rr mov, cl, bh
    rol bl, cl
    rr mov, cl, dl
    rr mov, dl, bl
    movzx ebx, word ss:[__PlotAct]
    mov ebx, dword cs:[ebx*4 + pixel_ops]
    test_word __Transparent
    je short .save_color
.transparent_next:
    rol dl, 1
    jae short .advance_transparent
    call ebx
.advance_transparent:
    inc edi
    loop .transparent_next
    jmp short .done
.save_color:
    rr mov, dh, al
.opaque_next:
    rol dl, 1
    jae short .background
    rr mov, al, dh
    jmp short .draw_opaque
.background:
    rr xor, al, al
.draw_opaque:
    call ebx
    inc edi
    loop .opaque_next
.done:
    ret

_PixCopy19_:
    push ds
    mov ds, si
    rr mov, esi, eax
    test_word __PlotAct
    jne short .apply_action
    rep movsb
    jmp short .done
.apply_action:
    push ebx
    movzx ebx, word ss:[__PlotAct]
    mov ebx, dword cs:[ebx*4 + pixel_ops]
.next:
    lodsb
    call ebx
    inc edi
    loop .next
    pop ebx
.done:
    pop ds
    ret

_PixRead19_:
    push ds
    mov ds, si
    rr mov, esi, eax
    rep movsb
    pop ds
    ret

_ScanLeft19_:
    rr mov, ecx, ebx
    rr sub, ecx, esi
    inc ecx
    inc ecx
    std
    rr or, dl, dl
    je short .scan_different
.scan_matching:
    dec ecx
    je short .finish_matching
    scasb
    jne short .finish_matching
    jmp short .scan_matching
.finish_matching:
    jmp short .finish
.scan_different:
    dec ecx
    je short .finish
    scasb
    je short .finish
    jmp short .scan_different
.finish:
    cld
    rr add, esi, ecx
    rr mov, ebx, esi
    ret

_ScanRight19_:
    rr mov, ecx, esi
    rr sub, ecx, ebx
    inc ecx
    inc ecx
    cld
    rr or, dl, dl
    je short .scan_different
    repe scasb
    jmp short .finish
.scan_different:
    repne scasb
.finish:
    rr sub, esi, ecx
    rr mov, ebx, esi
    ret
