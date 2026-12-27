/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "voiceio.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)
#define SELECT(r) lot7p_write_port_byte(lot7p_voice_select_port, (r))
#define WRITE_WORD(r, x) do { SELECT(r); lot7p_write_port_word(lot7p_voice_address_port, (x)); } while (0)

void lot7p_channel_pitch_bend(int channel, int ratio)
{
    unsigned i;
    struct note_voice *v;

    ENTER();
    for (i = 0, v = lot7p_note_voices; i < lot7p_voice_count; ++i, ++v) {
        if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel) {
            v->fc = (long)((unsigned long)v->base_fc * ratio) >> 10;
            if (v->wave->vibrato_depth || lot7p_note_channels[channel].vibrato_depth)
                lot7p_calculate_vibrato(i, 1, channel);
            lot7p_write_port_byte(lot7p_voice_page_port, i);
            WRITE_WORD(1, v->fc << 1);
        }
    }
    lot7p_note_channels[channel].bend = ratio;
    LEAVE();
}

/* Supply the alignment before the next procedure. */
void lot7p_channel_pitch_bend_end(void) {}
