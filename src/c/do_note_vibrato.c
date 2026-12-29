/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1note.h"

#define SELECT(r) lot7p_write_port_byte(lot7p_voice_select_port, (r))
#define WRITE_WORD(r, x) do { SELECT(r); lot7p_write_port_word(lot7p_voice_address_port, (x)); } while (0)

int sweep_product(int);
#pragma aux sweep_product = parm nomemory [edx] value [edx] modify exact []
unsigned sweep_remaining(unsigned);
#pragma aux sweep_remaining = parm nomemory [edi] value [edi] modify exact []
unsigned in_edx(unsigned);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact []

int lot7p_do_note_vibrato(void)
{
    struct note_voice *v;
    unsigned i;
    int delta;

    for (i = 0, v = lot7p_note_voices; i < lot7p_voice_count; ++i, ++v) {
        if ((v->flags & ACTIVE) &&
            (v->wave->vibrato_depth || lot7p_note_channels[v->channel].vibrato_depth)) {
            /* The driver uses an unsigned divide followed by four linear phases. */
            delta = ((unsigned)v->step * v->vibrato) / v->period;
            switch (v->phase) {
            case 0: break;
            case 1: delta = v->vibrato - delta; break;
            case 2: delta = -delta; break;
            case 3: delta = (v->vibrato - delta) * -1; break;
            }
            /* Check the wave before applying the remaining sweep. */
            if (v->sweep && ((volatile struct wave_struct *)v->wave)->vibrato_sweep) {
                delta = sweep_product((v->wave->vibrato_sweep - (int)sweep_remaining(v->sweep--)) * delta);
                delta /= v->wave->vibrato_sweep;
            }
            lot7p_write_port_byte(lot7p_voice_page_port, i);
            WRITE_WORD(1, (in_edx(v->fc) + delta) << 1);
            if (++v->step >= v->period) {
                v->step = 0;
                v->phase = (v->phase + 1) % 4;
            }
        }
    }
    return 0;
}

/* Supply the alignment before the next procedure. */
void lot7p_do_note_vibrato_end(void) {}
