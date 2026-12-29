; BitCopy advances the DS:ESI and ES:EDI cursors. DL and DH carry
; bit offsets. Keep callback pointers in SS even after DS changes.
BitCopy:
    rr xor, ebx, ebx
    rr mov, bl, dh
    mov bh, byte ptr cs:[ebx + _bitmap_edge_masks]
    rr sub, bl, dl
    add bl, 8
    xchg ebx, ecx
    test dh, dh
    je short bit_whole_bytes
    mov ax, word ptr [esi]
    xchg al, ah
    shr ax, cl
    rr add, bl, dh
    adc bh, 0
    sub ebx, 8
    jae short bit_advance_first
    add ebx, 8
    rr add, dl, bl
    rr sub, dl, dh
    cmp dl, 8
    jb short bit_merge_short_span
    inc esi
    sub dl, 8
bit_merge_short_span:
    rr mov, dh, bl
    and ch, byte ptr cs:[ebx + trailing_masks]
    jmp dword ptr ss:[_masked_byte_op]
bit_advance_first:
    add dl, 8
    rr sub, dl, dh
    cmp dl, 8
    jb short bit_merge_first
    inc esi
    sub dl, 8
bit_merge_first:
    call dword ptr ss:[_masked_byte_op]
    inc edi
bit_whole_bytes:
    mov cl, 8
    rr sub, cl, dl
    rr mov, dh, bl
    shr ebx, 1
    shr ebx, 1
    shr ebx, 1
    je short bit_tail
    call dword ptr ss:[_byte_run_op]
bit_tail:
    and dh, 7
    je short bit_done
    rr mov, bl, dh
    mov ch, byte ptr cs:[ebx + trailing_masks]
    mov ax, word ptr [esi]
    xchg al, ah
    shr ax, cl
    call dword ptr ss:[_masked_byte_op]
    or dl, 0f8h
    rr add, dl, dh
    adc esi, 0
    and dl, 7
    inc edi
bit_done:
    ret
