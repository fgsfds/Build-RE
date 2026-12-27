#include "voiceirq.h"
#include "gfvoice.h"

void lot7p_set_voice_volume(unsigned short voice, unsigned short level)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    if (v->state & 3) {
        v->volume = level;
        lot7p_apply_volume(v, voice, level);
        if (v->flags & 8)
            lot7p_apply_volume(v, v->partner.parts.index, level);
    }
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Retain the original function alignment. */
void lot7p_set_voice_volume_end(void) {}
