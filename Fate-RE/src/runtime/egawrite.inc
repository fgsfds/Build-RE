; Select the source and destination planes, then merge the unaligned ends.
_EGAPixCopyEO_:
    push ebp
    push ds
    call prepare_planar_write
    mov ah, 4
.select_first:
    rr mov, al, ah
    test edi, 1
    je short .save_plane_state
    shl al, 1
.save_plane_state:
    push ecx
    push ebp
    push edi
    push esi
    call write_plane_head
    rr mov, ch, dh
.select_next:
    rr mov, al, ah
    test edi, 1
    je short .write_byte
    shl al, 1
.write_byte:
    mov edx, 0x3c5
    out dx, al
    rr mov, dh, ch
    mov dl, byte [esi]
    inc esi
    rr mov, ch, dl
    shl edx, cl
    sub ebp, 8
    cmp ebp, 8
    jl short .finish_plane
    xchg byte es:[edi], dh
    inc edi
    jmp short .select_next
.finish_plane:
    call write_plane_tail
    pop esi
    rr add, esi, ebx
    pop edi
    pop ebp
    pop ecx
    shr ah, 1
    shr ah, 1
    jne short .select_first
.restore_plane_mask:
    mov edx, 0x3c4
    mov ah, 0xf
    mov al, 2
    out dx, ax
    pop ds
    pop ebp
    ret

_EGAPixCopyMono_:
    push ebp
    push ds
    call prepare_planar_write
    mov al, 4
    call write_plane
    mov al, 1
    call write_plane
    jmp short _EGAPixCopyEO_.restore_plane_mask

_EGAPixCopy_:
    push ebp
    push ds
    call prepare_planar_write
    mov ah, 8
.next:
    rr mov, al, ah
    call write_plane
    shr ah, 1
    jae short .next
    jmp short _EGAPixCopyEO_.restore_plane_mask

prepare_planar_write:
    mov ds, si
    rr mov, esi, eax
    rr mov, ebp, ecx
    rr mov, cl, dh
    rr mov, ch, dl
    mov edx, 0x3ce
    mov al, 5
    mov ah, 0
    out dx, ax
    mov al, 8
    out dx, al
    mov edx, 0x3c4
    mov al, 2
    out dx, al
    ret

write_plane:
    push ecx
    push ebp
    push edi
    push esi
    call write_plane_head
    cmp cl, 0
    jne short .shift_byte
    rr mov, ecx, ebp
    and ebp, 7
    shr ecx, 1
    shr ecx, 1
    shr ecx, 1
    dec ecx
    jle short .finish
    dec esi
    test_word __PlotAct
    jne short .exchange_byte
    rep movsb
    jmp short .load_tail
.exchange_byte:
    mov al, byte [esi]
    inc esi
    xchg byte es:[edi], al
    inc edi
    loop .exchange_byte
.load_tail:
    rr or, ebp, ebp
    je short .finish_aligned
    mov dh, byte [esi]
.finish_aligned:
    jmp short .finish
.shift_byte:
    mov al, byte [esi]
    inc esi
    rr mov, dl, al
    shl edx, cl
    sub ebp, 8
    cmp ebp, 8
    jl short .finish
    xchg byte es:[edi], dh
    inc edi
    rr mov, dh, al
    jmp short .shift_byte
.finish:
    call write_plane_tail
    pop esi
    rr add, esi, ebx
    pop edi
    pop ebp
    pop ecx
    ret

write_plane_head:
    mov edx, 0x3c5
    out dx, al
    mov al, 0xff
    shr al, cl
    rr mov, dl, cl
    rr xor, dh, dh
    rr add, ebp, edx
    cmp ebp, 8
    jge short .set_mask
    xchg ecx, ebp
    mov ch, 0xff
    shr ch, cl
    not ch
    rr and, al, ch
    rr mov, ecx, ebp
    mov ebp, 8
.set_mask:
    mov edx, 0x3cf
    out dx, al
    mov dh, byte [esi]
    inc esi
    mov dl, byte [esi]
    push edx
    xchg cl, ch
    shl edx, cl
    xchg cl, ch
    shr edx, cl
    xchg byte es:[edi], dh
    inc edi
    mov edx, 0x3cf
    mov al, 0xff
    out dx, al
    pop edx
    xchg cl, ch
    rr sub, cl, ch
    jge short .advance_source
    add cl, 8
    jmp short .done
.advance_source:
    inc esi
    rr mov, dh, dl
.done:
    ret

write_plane_tail:
    rr or, ebp, ebp
    je short .done
    rr mov, ecx, ebp
    mov al, 0xff
    shr al, cl
    not al
    rr mov, ch, dh
    mov dx, 0x3cf
    out dx, al
    xchg byte es:[edi], ch
.done:
    ret
