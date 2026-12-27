#include "voiceio.h"

extern unsigned short lot7p_voice_status_port;
extern volatile unsigned char lot7p_gf1_irq, lot7p_midi_irq;
extern void lot7p_process_midi_interrupt(void);
extern void disable_voice_irq(void);
#pragma aux disable_voice_irq = "cli" modify exact []

unsigned lot7p_poll_voice_irq(void)
{
    unsigned status;

    disable_voice_irq();
    status = lot7p_read_port_byte(lot7p_voice_status_port);
    /* Bits 0 and 1 belong to the MIDI handler on a separate IRQ. */
    if (lot7p_midi_irq != lot7p_gf1_irq)
        status &= ~3;
    if (status & 3)
        lot7p_process_midi_interrupt();
    return status;
}

/* The companion supplies the original two-byte alignment. */
void lot7p_poll_voice_irq_end(void) {}
