#include "voiceirq.h"
#include "gfvoice.h"

extern unsigned char lot7p_voice_runtime_flag_0;
extern void lot7p_advance_voice(int);

void lot7p_resume_voice(int voice)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    v->flags &= ~2;
    /* Only the low status byte is written while interrupts are off. */
    *(unsigned char *)&v->state |= 4;
    lot7p_update_frequency(voice, v->frequency);
    lot7p_apply_volume(v, (unsigned short)voice, v->volume);
    if (v->flags & 8)
        lot7p_apply_volume(v, v->partner.parts.index, v->volume);
    if (!(v->state & 8) || !lot7p_voice_runtime_flag_0)
        lot7p_advance_voice(voice);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Retain the original function alignment. */
void lot7p_resume_voice_end(void) {}
