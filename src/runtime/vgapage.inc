; Set the video window only on a bank change. The page and shift
; live in SS even when DS is a source surface.
_PageVESA_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    push ebx
    push ecx
    push edx
    mov cl, byte ss:[__VGAGran]
    shl al, cl
    rr xor, ah, ah
    rr mov, dx, ax
    mov ax, 4f05h
    rr xor, bx, bx
    int 10h
    pop edx
    pop ecx
    pop ebx
.done:
    ret

_PageVideo7_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    rr mov, ah, al
    push edx
    cmp byte ss:[__VGAGran], 10h
    jne short .extended_bank
    mov dx, 3c4h
    mov al, 0f6h
    out dx, al
    inc dx
    in al, dx
    and al, 0f0h
    rr or, al, ah
    shl ah, 1
    shl ah, 1
    rr or, al, ah
    out dx, al
    jmp short .restore
.extended_bank:
    mov dx, 3cch
    in al, dx
    and al, 0dfh
    and ah, 2
    shl ah, 1
    shl ah, 1
    shl ah, 1
    shl ah, 1
    rr or, al, ah
    mov dx, 3c2h
    out dx, al
    mov dx, 3c4h
    mov al, 0f9h
    mov ah, byte ss:[__VGAPage]
    and ah, 1
    out dx, ax
    mov al, 0f6h
    out dx, al
    inc dx
    in al, dx
    and al, 0f0h
    mov ah, byte ss:[__VGAPage]
    and ah, 0ch
    rr or, al, ah
    shr ah, 1
    shr ah, 1
    rr or, al, ah
    out dx, al
.restore:
    pop edx
.done:
    ret

_PageCirrus_:
_PageParadise_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    rr mov, ah, al
    shl ah, 1
    shl ah, 1
    shl ah, 1
    shl ah, 1
    mov al, 9
    push edx
    mov dx, 3ceh
    out dx, ax
    pop edx
.done:
    ret
