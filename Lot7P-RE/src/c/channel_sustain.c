/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)

extern void lot7p_note_off(int, int);

/* Preserve the flag update in DH while clearing the loop counter. */
unsigned char sustain_flags(unsigned char);
#pragma aux sustain_flags = parm nomemory [dh] value [dh] modify exact []

void lot7p_channel_sustain(int channel, int sustain)
{
    unsigned i;

    ENTER();
    if (sustain) {
        lot7p_note_channels[channel].flags |= 1;
    } else {
        lot7p_note_channels[channel].flags = sustain_flags(lot7p_note_channels[channel].flags & ~1);
        for (i = 0; i < lot7p_voice_count; ++i) {
            if (lot7p_note_status[i].channel == (unsigned char)channel &&
                (lot7p_note_status[i].flags & 1) && lot7p_note_status[i].key)
                lot7p_note_off(lot7p_note_status[i].key, lot7p_note_status[i].channel);
        }
    }
    LEAVE();
}

/* Supply the alignment before the next procedure. */
void lot7p_channel_sustain_end(void) {}
