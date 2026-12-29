; Capture selected planes and draw solid and patterned spans.
_EGAReadRowEO_:
    push ebp
    push ds
    call prepare_planar_capture
    mov ah, 2
.select_pair:
    push ebp
    push esi
    rr xor, al, al
    ror esi, 1
    rr adc, al, ah
    rol esi, 1
    out dx, al
    mov bh, byte [esi]
    inc esi
.next_byte:
    rr xor, al, al
    ror esi, 1
    rr adc, al, ah
    out dx, al
    rol esi, 1
    mov bl, byte [esi]
    inc esi
    rr mov, ch, bl
    shl ebx, cl
    mov byte es:[edi], bh
    rr mov, bh, ch
    inc edi
    sub ebp, 8
    jg short .next_byte
    pop esi
    pop ebp
    sub ah, 2
    jge short .select_pair
    pop ds
    pop ebp
    ret

_EGAReadRowMono_:
    push ebp
    push ds
    call prepare_planar_capture
    mov al, 2
    call capture_plane
    mov al, 0
    call capture_plane
    pop ds
    pop ebp
    ret

_EGAReadRow_:
    push ebp
    push ds
    call prepare_planar_capture
    mov bl, 3
.next_plane:
    rr mov, al, bl
    call capture_plane
    dec bl
    jge short .next_plane
    pop ds
    pop ebp
    ret

prepare_planar_capture:
    mov ds, esi
    rr mov, esi, eax
    rr mov, ebp, ecx
    rr mov, cl, dl
    mov edx, 0x3ce
    mov al, 4
    out dx, al
    inc edx
    ret

capture_plane:
    push ebp
    push esi
    out dx, al
    rr or, cl, cl
    jne short .load_first
    rr mov, ecx, ebp
    add ecx, 7
    shr ecx, 1
    shr ecx, 1
    shr ecx, 1
    rep movsb
    jmp short .done
.load_first:
    mov ah, byte [esi]
    inc esi
.shift_next:
    mov al, byte [esi]
    inc esi
    rr mov, bh, al
    shl eax, cl
    mov byte es:[edi], ah
    inc edi
    rr mov, ah, bh
    sub ebp, 8
    jg short .shift_next
.done:
    pop esi
    pop ebp
    ret

_EGAZapEO_:
_EGAZapMono_:
    mov ebx, two_plane_color_map
    cs xlatb
_EGAZap_:
    rr mov, bh, dh
    mov edx, 0x3ce
    rr or, bh, bh
    je short .whole_bytes
    xchg bh, cl
    mov bl, 0x80
    shr bl, cl
    rr mov, cl, bh
    rr xor, ah, ah
.accumulate_mask:
    rr or, ah, bl
    shr bl, 1
    loopne .accumulate_mask
    rr mov, bh, al
    mov al, 8
    out dx, ax
    rr mov, al, bh
    xchg byte es:[edi], bh
    inc edi
.whole_bytes:
    rr mov, bh, al
    rr mov, bl, cl
    shr ecx, 1
    shr ecx, 1
    shr ecx, 1
    je short .tail
    mov al, 8
    mov ah, 0xff
    out dx, ax
    test_word __PlotAct
    jne short .exchange_byte
    rr mov, al, bh
    cld
    rep stosb
    jmp short .tail
.exchange_byte:
    rr mov, al, bh
    xchg byte es:[edi], al
    inc edi
    loop .exchange_byte
.tail:
    and bl, 7
    je short .done
    mov al, 8
    mov ah, 0xff
    rr mov, cl, bl
    shr ah, cl
    not ah
    out dx, ax
    xchg byte es:[edi], bh
.done:
    rr mov, dh, bl
    ret

_EGAFillEO_:
_EGAFillMono_:
    push ebx
    mov ebx, two_plane_color_map
    cs xlatb
    pop ebx
_EGAFill_:
    push ebp
    rr mov, ah, dh
    rr mov, bh, al
    rr mov, ebp, ecx
    mov edx, 0x3ce
    rr or, ah, ah
    je short .whole_bytes
    rr mov, cl, ah
    mov al, 0x80
    shr al, cl
    rr xor, ah, ah
.accumulate_mask:
    rr or, ah, al
    dec ebp
    je short .write_head
    shr al, 1
    jae short .accumulate_mask
.write_head:
    rr mov, ch, ah
    mov al, 8
    rr and, ah, bl
    out dx, ax
    rr mov, al, bh
    xchg byte es:[edi], al
    test_word __Transparent
    jne short .advance_head
    mov al, 8
    rr mov, ah, ch
    not ah
    rr or, ah, bl
    not ah
    out dx, ax
    rr xor, al, al
    xchg byte es:[edi], al
.advance_head:
    inc edi
.whole_bytes:
    rr mov, ah, bl
    rr mov, ecx, ebp
    shr ecx, 1
    shr ecx, 1
    shr ecx, 1
    je short .tail
    test_word __Transparent
    jne short .set_pattern_mask
    push edi
    push ecx
    push eax
    not ah
    mov al, 8
    out dx, ax
.clear_byte:
    rr xor, al, al
    xchg byte es:[edi], al
    inc edi
    loop .clear_byte
    pop eax
    pop ecx
    pop edi
.set_pattern_mask:
    mov al, 8
    out dx, ax
.write_byte:
    rr mov, al, bh
    xchg byte es:[edi], al
    inc edi
    loop .write_byte
.tail:
    and ebp, 7
    je short .done
    mov al, 8
    rr mov, ecx, ebp
    mov ch, 0xff
    shr ch, cl
    not ch
    rr and, ah, ch
    out dx, ax
    xchg byte es:[edi], bh
    test_word __Transparent
    jne short .done
    not ah
    rr and, ah, ch
    out dx, ax
    rr xor, al, al
    xchg byte es:[edi], al
.done:
    pop ebp
    ret
