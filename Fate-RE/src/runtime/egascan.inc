; Search either direction using the graphics controller comparison registers.
_EGAScanLeftEO_:
    rr mov, cl, dl
    mov edx, 0x3ce
    rr mov, ah, al
    mov al, 2
    out dx, ax
    mov ah, 0x1a
    mov al, 5
    out dx, ax
    mov al, 7
    out dx, al
    inc edx
    mov al, 5
    test edi, 1
    je short .set_plane_mask
    shl al, 1
.set_plane_mask:
    out dx, al
    inc ebx
    mov ah, byte es:[edi]
.compare_pixel:
    test ch, ah
    jne short .check_matching_pixel
    rr or, cl, cl
    jne short .done
    jmp short .step
.check_matching_pixel:
    rr or, cl, cl
    je short .done
.step:
    dec ebx
    rr cmp, esi, ebx
    jge short .done
    rol ch, 1
    jae short .compare_next
    dec edi
    not al
    and al, 0x0f
    out dx, al
    mov ah, byte es:[edi]
.compare_next:
    jmp short .compare_pixel
.done:
    ret

_EGAScanLeftMono_:
    mov cl, 5
    jmp short _EGAScanLeft_.configure_compare

_EGAScanLeft_:
    mov cl, 0x0f
.configure_compare:
    push edx
    mov edx, 0x3ce
    rr mov, ah, al
    mov al, 2
    out dx, ax
    mov ah, 0x0a
    mov al, 5
    out dx, ax
    rr mov, ah, cl
    mov al, 7
    out dx, ax
    pop eax
    inc ebx
    mov ah, byte es:[edi]
.compare_pixel:
    test ch, ah
    jne short .check_matching_pixel
    rr or, al, al
    jne short .done
    jmp short .step
.check_matching_pixel:
    rr or, al, al
    je short .done
.step:
    dec ebx
    rr cmp, esi, ebx
    jge short .done
    rol ch, 1
    jae short .compare_next
    dec edi
    mov ah, byte es:[edi]
.compare_next:
    jmp short .compare_pixel
.done:
    ret

_EGAScanRightEO_:
    rr mov, cl, dl
    mov edx, 0x3ce
    rr mov, ah, al
    mov al, 2
    out dx, ax
    mov ah, 0x1a
    mov al, 5
    out dx, ax
    mov al, 7
    out dx, al
    inc edx
    mov al, 5
    test edi, 1
    je short .set_plane_mask
    shl al, 1
.set_plane_mask:
    out dx, al
    rr mov, al, ch
    shl ch, 1
    neg ch
    not ch
.align_start:
    dec ebx
    shl al, 1
    jae short .align_start
    rr xor, al, al
    rr or, cl, cl
    je short .compare_head
    not al
.compare_head:
    mov ah, byte es:[edi]
    rr xor, ah, al
    rr and, ah, ch
    jne short .find_bit
    rr mov, ch, al
    rr xor, ah, ch
    sub esi, 8
    mov cl, 0x55
    test edi, 1
    je short .scan_byte
    shl cl, 1
.scan_byte:
    rr cmp, esi, ebx
    jl short .finish_byte_scan
    add ebx, 8
    inc edi
    rol cl, 1
    rr mov, al, cl
    and al, 0x0f
    out dx, al
    mov ah, byte es:[edi]
    rr cmp, ch, ah
    je short .scan_byte
.finish_byte_scan:
    add esi, 8
    rr xor, ah, ch
.find_bit:
    jmp short _EGAScanRight_.find_bit

_EGAScanRightMono_:
    mov cl, 5
    jmp short _EGAScanRight_.configure_compare

_EGAScanRight_:
    mov cl, 0x0f
.configure_compare:
    push edx
    mov edx, 0x3ce
    rr mov, ah, al
    mov al, 2
    out dx, ax
    mov ah, 0x1a
    mov al, 5
    out dx, ax
    rr mov, ah, cl
    mov al, 7
    out dx, ax
    pop edx
    rr mov, dh, ch
    shl dh, 1
    neg dh
    not dh
.align_start:
    dec ebx
    shl ch, 1
    jae short .align_start
    mov ah, byte es:[edi]
    rr xor, al, al
    rr or, dl, dl
    je short .compare_head
    not ax
.compare_head:
    rr and, ah, dh
    jne short .find_bit
    rr mov, ecx, esi
    rr sub, ecx, ebx
    dec ecx
    and cl, 0xf8
    rr add, ebx, ecx
    shr ecx, 1
    shr ecx, 1
    shr ecx, 1
    jle short .find_bit
    inc edi
    repe scasb
    shl ecx, 1
    shl ecx, 1
    shl ecx, 1
    rr sub, ebx, ecx
    dec edi
    mov ah, byte es:[edi]
    rr or, dl, dl
    je short .find_bit
    not ah
.find_bit:
    shl ah, 1
    jb short .done
    rr cmp, esi, ebx
    jle short .done
    inc ebx
    jmp short .find_bit
.done:
    ret
