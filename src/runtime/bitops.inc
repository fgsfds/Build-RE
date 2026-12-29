; Partial writes use AL and the high mask in CH. The aligned copy
; exchanges its byte count with ECX and shares the shifted loop's RET.
replace_masked_byte_:
    rr and, al, ch
    mov ah, byte ptr es:[edi]
    rr or, ah, ch
    rr xor, ah, ch
    rr or, al, ah
    mov byte ptr es:[edi], al
    ret

replace_byte_run_:
    cmp cl, 8
    jne short bit_unaligned
    xchg ecx, ebx
    rep movsb
    xchg ecx, ebx
    jmp short aligned_done
bit_unaligned:
    lodsw
    dec esi
    xchg al, ah
    shr ax, cl
    stosb
    dec ebx
    jne short bit_unaligned
aligned_done:
    ret

and_masked_byte_:
    rr and, al, ch
    rr mov, ah, ch
    not ah
    rr or, al, ah
    and byte ptr es:[edi], al
    ret
