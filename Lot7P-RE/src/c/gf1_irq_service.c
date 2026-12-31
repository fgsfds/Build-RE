/* Adapted from Deer-RE GF1WISR. See LICENSES/README.md. */
extern volatile unsigned short lot7p_voice_pending_flags;
extern volatile unsigned char lot7p_gf1_irq;
extern volatile unsigned short lot7p_voice_critical_depth;

extern void lot7p_acknowledge_pic(unsigned short);
extern void lot7p_process_interrupt(void);

/* Keep the deferred write in BX. This register contract emits no code. */
extern unsigned short pending(unsigned short);
#pragma aux pending = parm nomemory [bx] value [bx] modify exact nomemory []

/* Match the interrupt prologue's DS before calling C with a flat ES. */
extern void interrupt_es(void);
#pragma aux interrupt_es = "push ds" "pop es" modify exact []

/* The hardware interrupt path must clear and sample bit 1 in memory.
 * The dispatcher preserves EBX, ECX, EDX, ESI, EDI and EBP. */
extern void service_pending(void);
#pragma aux service_pending = \
    "service_again:" \
    "and word ptr lot7p_voice_pending_flags, -3" \
    "call lot7p_process_interrupt" \
    "test word ptr lot7p_voice_pending_flags, 2" \
    "jnz short service_again" \
    modify exact [eax]

void __interrupt lot7p_gf1_irq_service(void)
{
    lot7p_acknowledge_pic(lot7p_gf1_irq);
    if (lot7p_voice_critical_depth)
        lot7p_voice_pending_flags = pending(lot7p_voice_pending_flags | 2);
    else {
        lot7p_voice_critical_depth++;
        interrupt_es();
        service_pending();
        lot7p_voice_critical_depth--;
    }
}

/* Match the three bytes of alignment before the MIDI vector. */
void lot7p_gf1_irq_service_end(void) {}
