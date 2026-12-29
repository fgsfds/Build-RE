/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)

void lot7p_silence_channel(int channel)
{
    unsigned i;
    struct note_voice *v;

    /* Ramp all selected voices down before waiting for individual stops. */
    ENTER();
    for (i = 0, v = lot7p_note_voices; i < lot7p_voice_count; ++i, ++v) {
        if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel)
            lot7p_stop_note_voice(i);
    }
    for (i = 0, v = lot7p_note_voices; i < lot7p_voice_count; ++i, ++v) {
        if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel)
            lot7p_wait_note_voice(i);
    }
    LEAVE();
}
