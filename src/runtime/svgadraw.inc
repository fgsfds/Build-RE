; Split pixel spans at a bank boundary. Each half uses the same
; unbanked byte operation with a different mapped window.
_Zap256_:
    movzx ebx, di
    rr add, bx, cx
    jae short .draw
    je short .draw
    push ebx
    movzx ecx, di
    neg cx
    push edi
    call _Zap19_
    pop edi
    rr xor, di, di
    pop ecx
    push eax
    mov al, byte ss:[__VGAPage]
    inc al
    call dword [__SetVGAPage]
    pop eax
.draw:
    jmp _Zap19_

_Fill256_:
    push esi
    movzx esi, di
    rr add, si, cx
    jae short .draw
    je short .draw
    push esi
    movzx ecx, di
    neg cx
    push edi
    call _Fill19_
    pop edi
    rr xor, di, di
    rr mov, bl, dl
    rr xor, bh, bh
    pop ecx
    push eax
    mov al, byte ss:[__VGAPage]
    inc al
    call dword [__SetVGAPage]
    pop eax
.draw:
    call _Fill19_
    pop esi
    ret

_PixCopy256_:
    push ebx
    movzx ebx, di
    rr add, bx, cx
    jae short .blit
    je short .blit
    push ebx
    movzx ecx, di
    neg cx
    push esi
    push edi
    call _PixCopy19_
    pop edi
    rr xor, di, di
    rr mov, eax, esi
    pop esi
    pop ecx
    push eax
    mov al, byte ss:[__VGAPage]
    inc al
    call dword [__SetVGAPage]
    pop eax
.blit:
    call _PixCopy19_
    pop ebx
    ret

_PixRead256_:
    push ebx
    movzx ebx, ax
    rr add, bx, cx
    jae short .capture
    je short .capture
    push ebx
    movzx ecx, ax
    neg cx
    push esi
    push eax
    call _PixRead19_
    pop eax
    rr xor, ax, ax
    pop esi
    pop ecx
    push eax
    mov al, byte ss:[__VGAPage]
    inc al
    call dword [__SetVGAPage]
    pop eax
.capture:
    call _PixRead19_
    pop ebx
    ret

_ScanLeft256_:
    inc ebx
.compare:
    cmp al, byte es:[edi]
    jne short .different
    rr or, dl, dl
    je short .done
    jmp short .step
.different:
    rr or, dl, dl
    jne short .done
.step:
    dec ebx
    rr cmp, ebx, esi
    jle short .done
    sub di, 1
    jae short .next
    push eax
    mov al, byte ss:[__VGAPage]
    dec al
    call dword [__SetVGAPage]
    pop eax
.next:
    jmp short .compare
.done:
    ret

_ScanRight256_:
    dec ebx
.compare:
    cmp al, byte es:[edi]
    jne short .different
    rr or, dl, dl
    je near .done
    jmp short .step
.different:
    rr or, dl, dl
    jne near .done
.step:
    inc ebx
    rr cmp, ebx, esi
    jge short .done
    add di, 1
    jae short .next
    push eax
    mov al, byte ss:[__VGAPage]
    inc al
    call dword [__SetVGAPage]
    pop eax
.next:
    jmp short .compare
.done:
    ret
