; Clear the pending voice flag only after the outer critical section.
; Keep both four-NOP gaps before the loop test and dispatcher call.
lot7p_leave_voice_critical_:
    pushf
    cli
    dec word ptr [_lot7p_voice_critical_depth]
    cmp word ptr [_lot7p_voice_critical_depth], 0
    jne short gf1_leave_done
    nop
    nop
    nop
    nop
gf1_leave_test:
    test byte ptr [_lot7p_voice_pending_flags], 6
    je short gf1_leave_done
    nop
    nop
    nop
    nop
    and byte ptr [_lot7p_voice_pending_flags], 0fdh
    call lot7p_process_interrupt_
    jmp short gf1_leave_test
gf1_leave_done:
    popf
    ret
