; Enter the voice critical section only when its nesting depth is zero.
lot7p_try_enter_voice_:
    pushf
    cli
    cmp word ptr [_lot7p_voice_critical_depth], 0
    jne short gf1_enter_busy
    call lot7p_increment_voice_critical_depth_
    mov eax, 1
    jmp short gf1_enter_done
gf1_enter_busy:
    db 033h, 0c0h ; xor eax, eax (original register encoding)
gf1_enter_done:
    popf
    ret
