#include "voiceirq.h"
#include "gfvoice.h"

void lot7p_pan_voice(unsigned short voice, unsigned short position)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    if ((v->state & 3) && !(v->flags & 8))
        lot7p_gf1_set_pan(voice, position);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}
