#include "voiceio.h"
#include "voiceirq.h"

extern volatile unsigned long lot7p_voice_busy;
extern unsigned short lot7p_voice_status_port;
extern volatile unsigned short lot7p_voice_pending_flags;
void lot7p_process_interrupt(void);
void lot7p_voice_io_delay(void);
void disable_voice_irq(void);
#pragma aux disable_voice_irq = "cli" modify exact []

int lot7p_wait_voice_dma(void)
{
    unsigned ticks;

    lot7p_irq_off();
    /* Recheck pending interrupts with IF clear after each dispatch. */
    ticks = 120000;
    while (lot7p_voice_busy && --ticks) {
        disable_voice_irq();
        if ((lot7p_read_port_byte(lot7p_voice_status_port) & 0x80) ||
            (lot7p_voice_pending_flags & 4)) {
            lot7p_process_interrupt();
            disable_voice_irq();
        }
        while (lot7p_voice_pending_flags & 2) {
            lot7p_voice_pending_flags &= ~2;
            lot7p_process_interrupt();
            disable_voice_irq();
        }
        lot7p_voice_io_delay();
    }
    lot7p_irq_restore();

    if (lot7p_voice_busy && !ticks)
        return 9;
    return 0;
}

/* Keep the original single alignment byte after the return. */
void lot7p_wait_voice_dma_end(void) {}
