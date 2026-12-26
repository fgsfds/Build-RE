bits 32

; Watcom ModF. Split the integral part and normalize the fraction in place.
split_floating_fraction:
    push ebp
    push esi
    push edi
    push ecx
    push ebx
    db 0x8b, 0xf2 ; mov esi, edx (load-form encoding)
    db 0x8b, 0xe8 ; mov ebp, eax (load-form encoding)
    mov eax, dword [byte ebp + 0]
    mov edx, dword [ebp + 4]
    db 0x87, 0xf5 ; xchg ebp, esi (load-form encoding)
    mov dword [byte ebp + 0], eax
    mov dword [ebp + 4], edx
    db 0x8b, 0xca ; mov ecx, edx (load-form encoding)
    and ecx, strict dword 0x7ff00000
    je short .branch_1b2
    cmp ecx, strict dword 0x43300000
.branch_1b2:
    jb short .branch_1c4
    db 0x87, 0xee ; xchg esi, ebp (load-form encoding)
.branch_1b6:
    db 0x2b, 0xc0 ; sub eax, eax (load-form encoding)
    mov dword [ebp + 4], eax
    mov dword [byte ebp + 0], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret
.branch_1c4:
    db 0x8b, 0xf9 ; mov edi, ecx (load-form encoding)
    shr ecx, 0x14
    sub cx, 0x3ff
    jb short .branch_1b6
    push edx
    db 0x2b, 0xc0 ; sub eax, eax (load-form encoding)
    mov edx, 0xfff00000
    cmp cl, 0x14
    jbe short .branch_1e9
    sar edx, 0x15
    rcr eax, 1
    sub cl, 0x15
    sar eax, cl
    jmp short .branch_1eb
.branch_1e9:
    sar edx, cl
.branch_1eb:
    and dword [ebp + 4], edx
    and dword [byte ebp + 0], eax
    not edx
    not eax
    db 0x8b, 0xee ; mov ebp, esi (load-form encoding)
    and edx, dword [ebp + 4]
    and eax, dword [byte ebp + 0]
    call FUNCTION_3B7C3
    pop esi
    db 0xb, 0xd2 ; or edx, edx (load-form encoding)
    je short .branch_20f
    and esi, strict dword 0x80000000
    db 0xb, 0xd6 ; or edx, esi (load-form encoding)
.branch_20f:
    mov dword [ebp + 4], edx
    mov dword [byte ebp + 0], eax
    pop ebx
    pop ecx
    pop edi
    pop esi
    pop ebp
    ret
