; GF1 interrupt exclusion. NASM port of the recovered GF1SEM.ASM.
; See SOURCE.md for provenance and the 16-bit FLAGS convention.
%include "gf1omf.inc"
group DGROUP _DATA
required gf1_add_midi_recv_handler_:wrt FLAT
required gf1_add_visr_:wrt FLAT
required _visr:wrt FLAT
%include "gfports.inc"
required gf1_add_dma_handler_:wrt FLAT
required gf1_add_voice_handler_:wrt FLAT
required gf1_add_volume_handler_:wrt FLAT
required gf1_add_timer_handler_:wrt FLAT
required process_interrupt_:wrt FLAT
required process_midi_interrupt_:wrt FLAT
required gf1_isr_init_:wrt FLAT

global _num_sems
_num_sems:
    dw      0
    times 10 dw 0

segment _TEXT
global gf1_init_semaphores_, gf1_enter1_, gf1_leave_, gf1_enter_

gf1_init_semaphores_:
    mov     word [_num_sems wrt FLAT], 0
    mov     word [_gf1_semaphore], 0
    ret

; Nested entry assumes the caller already masked interrupts.
gf1_enter1_:
    inc     word [_gf1_semaphore]
    ret

gf1_enter_:
    pushfw
    cli
    cmp     word [_gf1_semaphore], 0
    jne     short .busy
    call    gf1_enter1_
    mov     eax, 1
    jmp     short .entered
.busy:
    rr      xor, eax, eax
.entered:
    popfw
    ret
    ret

; Service pending interrupts on the outermost release before restoring IF.
gf1_leave_:
    pushfw
    cli
    dec     word [_gf1_semaphore]
    cmp     word [_gf1_semaphore], 0
    forward jne, .released
.pending:
    test    byte [_gf1_flags], 6
    forward jz, .released
    and     byte [_gf1_flags], 0fdh
    call    process_interrupt_
    jmp     .pending
.released:
    popfw
    ret
