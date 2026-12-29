; Rebase the voice port register array after validating its port range.
lot7p_rebase_voice_ports_:
    push ebx
    push ecx
    push esi
    cmp eax, 210h
    jb short gf1_rebase_invalid
    nop
    nop
    nop
    nop
    cmp eax, 260h
    ja short gf1_rebase_invalid
    nop
    nop
    nop
    nop
    movzx ebx, word ptr [_lot7p_voice_ports]
    db 02bh, 0c3h ; sub eax, ebx (original register encoding)
    je short gf1_rebase_success
    nop
    nop
    nop
    nop
    mov esi, offset _lot7p_voice_ports
    mov ecx, 13
gf1_rebase_adjust:
    add word ptr [esi], ax
    add esi, 2
    loop gf1_rebase_adjust
gf1_rebase_success:
    db 033h, 0c0h ; xor eax, eax (original register encoding)
    jmp short gf1_rebase_done
    nop
    nop
    nop
gf1_rebase_invalid:
    mov eax, 1
gf1_rebase_done:
    pop esi
    pop ecx
    pop ebx
    ret
