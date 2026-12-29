; Adapter-specific page selectors.
_PageATI_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    rr mov, ah, al
    cli
    push edx
    mov edx, 1ceh
    mov al, 0b2h
    out dx, al
    inc dl
    in al, dx
    and al, 0e1h
    shl ah, 1
    rr or, ah, al
    mov al, 0b2h
    dec dl
    out dx, ax
    pop edx
    sti
.done:
    ret

_PageTseng3_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    rr mov, ah, al
    shl ah, 1
    shl ah, 1
    shl ah, 1
    rr or, al, ah
    or al, 40h
    push edx
    mov dx, 3cdh
    out dx, al
    pop edx
.done:
    ret

_PageTseng4_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    rr mov, ah, al
    shl ah, 1
    shl ah, 1
    shl ah, 1
    shl ah, 1
    rr or, al, ah
    push edx
    mov dx, 3cdh
    out dx, al
    pop edx
.done:
    ret

_PageOak_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    rr mov, ah, al
    shl ah, 1
    shl ah, 1
    shl ah, 1
    shl ah, 1
    rr or, al, ah
    push edx
    mov dx, 3dfh
    out dx, al
    pop edx
.done:
    ret

_PageTrident_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    rr mov, ah, al
    xor ah, 2
    push edx
    mov dx, 3c4h
    mov al, 0eh
    out dx, al
    inc dx
    in al, dx
    and al, 0f0h
    rr or, al, ah
    out dx, al
    pop edx
.done:
    ret

_PageChips_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    push ecx
    mov cl, byte ss:[__VGAGran]
    shl al, cl
    rr mov, ah, al
    push edx
    mov dx, 3d6h
    mov al, 10h
    out dx, al
    inc dx
    in al, dx
    and al, 0c0h
    rr or, al, ah
    out dx, al
    pop edx
    pop ecx
.done:
    ret

_PageGenoa_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    rr mov, ah, al
    shl al, 1
    shl al, 1
    shl al, 1
    rr or, ah, al
    push edx
    mov dx, 3c4h
    mov al, 6
    out dx, al
    inc dx
    in al, dx
    and al, 80h
    or al, 40h
    rr or, al, ah
    out dx, al
    pop edx
.done:
    ret

_PageS3_:
    cmp al, byte ss:[__VGAPage]
    je short .done
    mov byte ss:[__VGAPage], al
    rr mov, ah, al
    cmp byte ss:[__VGAGran], 10h
    jne short .write_register
    shl ah, 1
    shl ah, 1
.write_register:
    mov al, 35h
    push edx
    mov dx, 3d4h
    out dx, al
    inc dx
    in al, dx
    and ax, 0ff0h
    rr or, al, ah
    out dx, al
    pop edx
.done:
    ret
