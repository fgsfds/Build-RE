/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)

/* Empty register identities preserve Watcom's EDX channel displacement
   and ESI voice cursor across the conditional volume update. */
extern unsigned channel_offset(unsigned);
#pragma aux channel_offset = parm nomemory [edx] value [edx] modify exact nomemory []

extern struct note_voice *current_voice(struct note_voice *);
#pragma aux current_voice = parm nomemory [esi] value [esi] modify exact nomemory []

void lot7p_change_synth_volume(int synth, int volume)
{
    unsigned i;
    struct note_voice *v;
    struct channel *ch;
    unsigned words;

    if (volume < 0)
        volume = 0;
    else if (volume > 127)
        volume = 127;
    if (lot7p_gf1_linear_volumes) {
        volume = lot7p_gf1_volume_table[volume];
        lot7p_gf1_synth_volume[(unsigned short)synth] = volume;
    } else {
        lot7p_gf1_synth_volume[(unsigned short)synth] = volume << 1;
    }
    /* The synth setting changes before the protected scan. Only active
       voices routed to this synth must recalculate their channel level. */
    ENTER();
    for (i = 0, v = lot7p_note_voices; i < lot7p_voice_count; ++i, ++v) {
        if (v->flags & ACTIVE) {
            /* A packed channel occupies nine words. */
            words = channel_offset((v->channel << 3) + v->channel);
            ch = (struct channel *)((unsigned char *)&lot7p_note_channels
                                     + channel_offset(words * 2u));
            if (ch->synth == (unsigned short)synth)
                lot7p_change_voice_volume(i, ch->volume);
        }
        v = current_voice(v);
    }
    LEAVE();
}

/* Keep the one-byte alignment after the return. */
void lot7p_synth_volume_end(void) {}
