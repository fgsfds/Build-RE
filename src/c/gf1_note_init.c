/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "gf1note.h"

extern void lot7p_fill_pattern(void *, unsigned, unsigned);
#pragma aux lot7p_fill_pattern parm [eax] [edx] [ecx] modify exact [eax edx ecx]
extern int lot7p_voice_support_35614(unsigned);
extern int lot7p_voice_support_3564c(unsigned);

int lot7p_gf1_note_init(void)
{
    int i;
    struct note_voice *v;
    struct channel *ch;

    lot7p_gf1_note_init_data = 1;
    lot7p_gf1_linear_volumes = 1;
    for (i = 0, v = lot7p_note_voices; i < NVOICE; ++i, ++v) {
        v->flags = 0;
        v->control = 0;
        v->ramp = 64;
        v->velocity = 127;
        v->volume = 255;
        v->period = 1;
        v->resume_step = 0;
    }
    for (i = 0, ch = lot7p_note_channels; i < NCHANNEL; ++i, ++ch) {
        ch->flags = 0;
        ch->volume = 100;
        ch->bend = 1024;
        ch->patch = 0;
        ch->vibrato_depth = 0;
        ch->vibrato_rate = 0;
        ch->vibrato_sweep = 0;
        ch->tremolo_depth = 0;
        ch->tremolo_rate = 0;
        ch->tremolo_sweep = 0;
        ch->balance = 16;
        ch->synth = i >> 4;
    }
    lot7p_vibrato_voice_count = 0;
    /* Initialize both 16-bit synthesizer levels to 255. */
    lot7p_fill_pattern(lot7p_gf1_synth_volume, 0x00ff00ff, sizeof(lot7p_gf1_synth_volume));
    if (lot7p_voice_support_3564c((unsigned)lot7p_note_volume_handler))
        return 8;
    if (lot7p_voice_support_35614((unsigned)lot7p_note_voice_handler))
        return 8;
    return 0;
}

/* Supply the alignment before the next procedure. */
void lot7p_gf1_note_init_end(void) {}
