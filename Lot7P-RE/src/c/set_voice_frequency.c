#include "voiceirq.h"
#include "gfvoice.h"

void lot7p_set_voice_frequency(unsigned short voice, unsigned short rate)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    if (v->state & 3) {
        v->frequency = rate;
        lot7p_update_frequency(voice, rate);
    }
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Retain the original function alignment. */
void lot7p_set_voice_frequency_end(void) {}
