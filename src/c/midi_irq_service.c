/* Adapted from Deer-RE GF1WISR. See LICENSES/README.md. */
extern volatile unsigned short lot7p_voice_pending_flags;
extern volatile unsigned char lot7p_midi_irq;
extern volatile int lot7p_midi_service_depth;

extern void lot7p_acknowledge_pic(unsigned short);
extern void lot7p_process_midi_interrupt(void);

/* Match the interrupt prologue's DS before calling C with a flat ES. */
extern void interrupt_es(void);
#pragma aux interrupt_es = "push ds" "pop es" modify exact []

void __interrupt lot7p_midi_irq_service(void)
{
    lot7p_acknowledge_pic(lot7p_midi_irq);
    if (lot7p_midi_service_depth)
        lot7p_voice_pending_flags |= 8;
    else {
        lot7p_midi_service_depth++;
        interrupt_es();
        do {
            lot7p_voice_pending_flags &= ~8;
            lot7p_process_midi_interrupt();
        } while (lot7p_voice_pending_flags & 8);
        lot7p_midi_service_depth--;
    }
}
