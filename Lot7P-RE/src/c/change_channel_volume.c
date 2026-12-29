/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "gf1note.h"
#include "gfscan.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)

void lot7p_change_channel_volume(int channel, int volume)
{
    unsigned i;
    struct note_voice *v;

    /* Preserve both unsigned comparisons. Negative inputs take the
       upper clamp, while zero becomes the minimum nonzero level. */
    if ((unsigned)volume < 1)
        volume = 1;
    else if ((unsigned)volume > 127)
        volume = 127;

    ENTER();
    lot7p_note_channels[channel].volume = volume;
    for (i = 0, v = lot7p_note_voices; i < lot7p_voice_count; ++i, ++v) {
        if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel)
            lot7p_change_voice_volume(i, volume);
        v = current_voice(v);
        i = voice_index(i);
    }
    LEAVE();
}

/* Keep the two-byte alignment after the return. */
void lot7p_channel_volume_end(void) {}
