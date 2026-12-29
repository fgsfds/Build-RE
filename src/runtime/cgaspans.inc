; Packed spans and scan callbacks. Both widths handle partial bytes
; around the run of whole bytes and use ES:EDI for the video buffer.
_Pix1Zap_:
    push ebp
    push esi
    rr or, al, al
    jne short _Pix1Zap__set_color
    rr xor, bl, bl
    jmp short _Pix1Zap__set_write_mask
_Pix1Zap__set_color:
    mov bl, 0ffh
_Pix1Zap__set_write_mask:
    mov bh, 0ffh
    jmp short _Pix1Fill__render

_Pix1Fill_:
    push ebp
    push esi
    test_word __Transparent
    jne short _Pix1Fill__use_pattern_mask
    mov bh, 0ffh
    jmp short _Pix1Fill__filter_color
_Pix1Fill__use_pattern_mask:
    rr mov, bh, bl
_Pix1Fill__filter_color:
    rr or, al, al
    jne short _Pix1Fill__render
    rr mov, bl, al
_Pix1Fill__render:
    movzx esi, word ptr ss:[__PlotAct]
    mov esi, dword ptr cs:[esi*4 + pixel_action_table]
    rr mov, ebp, ecx
    rr or, dh, dh
    je short _Pix1Fill__whole_bytes
    rr mov, cl, dh
    mov ah, 080h
    shr ah, cl
    rr xor, ch, ch
_Pix1Fill__accumulate_first_mask:
    rr or, ch, ah
    dec ebp
    je short _Pix1Fill__draw_first
    shr ah, 1
    jae short _Pix1Fill__accumulate_first_mask
_Pix1Fill__draw_first:
    rr mov, al, bl
    rr and, al, ch
    rr and, ch, bh
    not ch
    call esi
    inc edi
_Pix1Fill__whole_bytes:
    rr mov, edx, ebp
    mov cl, 3
    shr edx, cl
    je short _Pix1Fill__trailing_bits
    rr mov, al, bl
    rr mov, ch, bh
    not ch
    test_word __PlotAct
    jne short _Pix1Fill__draw_next_byte
    rr or, ch, ch
    jne short _Pix1Fill__draw_next_byte
    rr mov, ecx, edx
    cld
    rep stosb
    jmp short _Pix1Fill__trailing_bits
_Pix1Fill__draw_next_byte:
    call esi
    inc edi
    dec edx
    je short _Pix1Fill__trailing_bits
    jmp short _Pix1Fill__draw_next_byte
_Pix1Fill__trailing_bits:
    and ebp, 7
    je short _Pix1Fill__done
    mov ecx, 8
    rr sub, ecx, ebp
    mov ch, 0ffh
    shl ch, cl
    rr mov, al, bl
    rr and, al, ch
    rr and, ch, bh
    not ch
    call esi
_Pix1Fill__done:
    pop esi
    pop ebp
    ret

two_bit_color_expansion:
    db 0, 055h, 0aah, 0ffh

_Pix2Zap_:
    push ebp
    push esi
    rr mov, ebp, ecx
    rr mov, ah, dh
    mov ebx, offset two_bit_color_expansion
    xlat_cs
    rr mov, dl, al
    rr mov, dh, al
    mov ebx, 0ffffh
    jmp32 _Pix2Fill__render

_Pix2Fill_:
    push ebp
    push esi
    rr mov, ebp, ecx
    rr mov, ah, dh
    mov ecx, 8
    rr xor, esi, esi
_Pix2Fill__expand_pattern:
    shr bl, 1
    jae short _Pix2Fill__rotate_mask
    or esi, 3
_Pix2Fill__rotate_mask:
    ror si, 1
    ror si, 1
    loop _Pix2Fill__expand_pattern
    rr mov, cl, bh
    mov ebx, offset two_bit_color_expansion
    xlat_cs
    rr mov, dl, al
    rr mov, dh, al
    rr and, edx, esi
    test_word __Transparent
    jne short _Pix2Fill__use_pattern_mask
    mov ebx, 0ffffh
    jmp short _Pix2Fill__align_pattern
_Pix2Fill__use_pattern_mask:
    rr mov, ebx, esi
_Pix2Fill__align_pattern:
    cmp cl, 3
    jle short _Pix2Fill__render
    xchg dh, dl
    xchg bh, bl
_Pix2Fill__render:
    movzx esi, word ptr ss:[__PlotAct]
    mov esi, dword ptr cs:[esi*4 + pixel_action_table]
    rr or, ah, ah
    je short _Pix2Fill__whole_bytes
    rr mov, cl, ah
    mov ah, 0c0h
    shr ah, cl
    rr xor, ch, ch
_Pix2Fill__accumulate_first_mask:
    rr or, ch, ah
    dec ebp
    je short _Pix2Fill__draw_first
    shr ah, 1
    shr ah, 1
    jae short _Pix2Fill__accumulate_first_mask
_Pix2Fill__draw_first:
    rr mov, al, dh
    rr and, al, ch
    rr and, ch, bh
    not ch
    call esi
    inc edi
    xchg dh, dl
    xchg bh, bl
_Pix2Fill__whole_bytes:
    push ebp
    shr ebp, 1
    shr ebp, 1
    je short _Pix2Fill__trailing_pixels
    rr mov, al, dh
    rr mov, ch, bh
    not ch
    test_word __PlotAct
    jne short _Pix2Fill__draw_next_byte
    cmp ebx, 0ffffh
    jne short _Pix2Fill__draw_next_byte
    rr cmp, dl, dh
    jne short _Pix2Fill__draw_next_byte
    rr mov, ecx, ebp
    cld
    rep stosb
    jmp short _Pix2Fill__trailing_pixels
_Pix2Fill__draw_next_byte:
    call esi
    inc edi
    xchg dh, dl
    xchg bh, bl
    dec ebp
    je short _Pix2Fill__trailing_pixels
    rr mov, al, dh
    rr mov, ch, bh
    not ch
    jmp short _Pix2Fill__draw_next_byte
_Pix2Fill__trailing_pixels:
    pop ebp
    and ebp, 3
    je short _Pix2Fill__done
    mov ecx, 8
    rr sub, ecx, ebp
    rr sub, ecx, ebp
    mov ch, 0ffh
    shl ch, cl
    rr mov, al, dh
    rr and, al, ch
    rr and, ch, bh
    not ch
    call esi
_Pix2Fill__done:
    pop esi
    pop ebp
    ret

_CGAScanLeft_:
    rr mov, ah, dl
    inc ebx
    not ch
    mov dl, byte ptr es:[edi]
_CGAScanLeft__compare_pixel:
    rr mov, dh, dl
    rr and, dh, ch
    rr cmp, dh, al
    jne short _CGAScanLeft__different
    rr or, ah, ah
    je short _CGAScanLeft__done
    jmp short _CGAScanLeft__step
_CGAScanLeft__different:
    rr or, ah, ah
    jne short _CGAScanLeft__done
_CGAScanLeft__step:
    dec ebx
    rr cmp, esi, ebx
    jge short _CGAScanLeft__done
    rol al, cl
    rol ch, cl
    jae short _CGAScanLeft__compare_next
    dec edi
    mov dl, byte ptr es:[edi]
_CGAScanLeft__compare_next:
    jmp short _CGAScanLeft__compare_pixel
_CGAScanLeft__done:
    ret

_CGAScan1Right_:
    not ch
    rr mov, dh, ch
    shl dh, 1
    neg dh
    not dh
_CGAScan1Right__align_start:
    dec ebx
    shl ch, 1
    jae short _CGAScan1Right__align_start
    rr or, al, al
    je short _CGAScan1Right__prepare_color
    mov al, 0ffh
_CGAScan1Right__prepare_color:
    not al
    mov ah, byte ptr es:[edi]
    rr xor, ah, al
    rr or, dl, dl
    je short _CGAScan1Right__test_first
    not ax
_CGAScan1Right__test_first:
    rr and, ah, dh
    jne short _CGAScan1Right__find_bit
    rr mov, ecx, esi
    rr sub, ecx, ebx
    dec ecx
    and cl, 0f8h
    rr add, ebx, ecx
    shr ecx, 1
    shr ecx, 1
    shr ecx, 1
    jle short _CGAScan1Right__find_bit
    inc edi
    repe scasb
    shl ecx, 1
    shl ecx, 1
    shl ecx, 1
    rr sub, ebx, ecx
    dec edi
    mov ah, byte ptr es:[edi]
    rr xor, ah, al
_CGAScan1Right__find_bit:
    shl ah, 1
    jb short _CGAScan1Right__done
    rr cmp, esi, ebx
    jle short _CGAScan1Right__done
    inc ebx
    jmp short _CGAScan1Right__find_bit
_CGAScan1Right__done:
    ret

_CGAScan2Right_:
    rr mov, ah, al
    rol ah, cl
    rr or, al, ah
    rr mov, ah, al
    rol ah, cl
    rol ah, cl
    rr or, al, ah
    rr mov, ecx, ebx
    and ecx, 3
    rr sub, ebx, ecx
    dec ebx
    shl cl, 1
    mov dh, 0ffh
    shr dh, cl
    rr or, dl, dl
    je short _CGAScan2Right__compare_byte
    mov ch, 0aah
_CGAScan2Right__compare_byte:
    mov ah, byte ptr es:[edi]
    rr xor, ah, al
    not ah
    rr mov, cl, ah
    and cl, 0aah
    and ah, 055h
    shl ah, 1
    rr and, ah, cl
    rr xor, ah, ch
    rr and, ah, dh
    jne short _CGAScan2Right__find_pixel
    rr cmp, ebx, esi
    jl short _CGAScan2Right__next_byte
    rr mov, ebx, esi
    ret
_CGAScan2Right__next_byte:
    inc edi
    add ebx, 4
    mov dh, 0ffh
    jmp short _CGAScan2Right__compare_byte
_CGAScan2Right__find_pixel:
    add esi, 4
_CGAScan2Right__next_pixel:
    shl ah, 1
    jb short _CGAScan2Right__done
    shl ah, 1
    rr cmp, esi, ebx
    jle short _CGAScan2Right__done
    inc ebx
    jmp short _CGAScan2Right__next_pixel
_CGAScan2Right__done:
    ret
