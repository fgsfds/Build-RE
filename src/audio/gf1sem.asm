; GF1 interrupt exclusion. Recovered from gf1sem.asm in AUDIO_WF.LIB.
        .386
        .model flat
        .data
        extrn   gf1_add_midi_recv_handler_:near, gf1_add_visr_:near, _visr:dword
        include gfports.inc
        extrn   gf1_add_dma_handler_:near, gf1_add_voice_handler_:near
        extrn   gf1_add_volume_handler_:near, gf1_add_timer_handler_:near
        extrn   process_interrupt_:near, process_midi_interrupt_:near, gf1_isr_init_:near

        public  _num_sems
_num_sems dw    0
        dw      10 dup (0)

        .code
        public  gf1_init_semaphores_, gf1_enter1_, gf1_leave_, gf1_enter_
gf1_init_semaphores_:
        mov     _num_sems,0
        mov     _gf1_semaphore,0
        ret

; Callers of the nested entry already have interrupts disabled.
gf1_enter1_:
        inc     _gf1_semaphore
        ret

gf1_enter_:
        pushf
        cli
        cmp     _gf1_semaphore,0
        jne     short busy
        call    gf1_enter1_
        mov     eax,1
        jmp     short entered
busy:
        xor     eax,eax
entered:
        popf
        ret
        ret

; On the outermost release, service pending interrupts before restoring IF.
gf1_leave_:
        pushf
        cli
        dec     _gf1_semaphore
        cmp     _gf1_semaphore,0
        jne     released
pending:
        test    _gf1_flags,6
        jz      released
        and     _gf1_flags,0fdh
        call    process_interrupt_
        jmp     pending
released:
        popf
        ret
        end
