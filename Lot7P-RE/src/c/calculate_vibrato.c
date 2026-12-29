/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "gf1note.h"

extern unsigned long lot7p_gf1_log_table[12];

unsigned in_eax(unsigned);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact []
unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact []
unsigned in_ecx(unsigned);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact []
unsigned in_edx(unsigned);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact []
unsigned in_edi(unsigned);
#pragma aux in_edi = parm nomemory [edi] value [edi] modify exact []

void lot7p_calculate_vibrato(int voice, int reset, int channel)
{
    struct note_voice *v;
    unsigned sweep;
    struct channel *ch;
    struct wave_struct *wave;
    unsigned depth, rate;
    unsigned frequency;
    unsigned note, next, index, next_index, octave, next_octave;
    unsigned long low, high, ratio;
    unsigned fraction;
    unsigned divisor;

    channel = in_edx(channel);
    voice = in_ebx(voice);
    v = &lot7p_note_voices[voice];
    ch = &lot7p_note_channels[channel];
    wave = v->wave;
    depth = ch->vibrato_depth;
    if (depth) {
        rate = ch->vibrato_rate;
        sweep = ch->vibrato_sweep;
    } else {
        depth = wave->vibrato_depth;
        rate = wave->vibrato_rate;
        sweep = wave->vibrato_sweep;
    }
    /* Each cycle has four phases. Round up when the remainder exceeds half. */
    frequency = (in_edi(rate) * 2334 + 5000) / 100;
    divisor = frequency * 4;
    v->period = 45289 / divisor;
    v->period += (unsigned char)(((45289 % divisor) > frequency * 2) ? 1 : 0);
    if (!v->period)
        v->period = 1;
    /* The table covers one octave. Interpolate 21 steps per semitone. */
    note = depth / 21;
    index = note % 12;
    next = note + 1;
    next_index = next % 12;
    octave = note / 12;
    next_octave = next / 12;
    low = lot7p_gf1_log_table[index] << octave;
    high = in_ecx(lot7p_gf1_log_table[in_edx(next_index)] << next_octave);
    fraction = depth % 21;
    ratio = low + (fraction * (high - low)) / 21;
    v->vibrato = (((ratio * in_eax(v->fc)) >> 10) - v->fc) >> 1;
    if (reset) {
        v->step = 0;
        v->phase = 0;
        v->sweep = sweep;
    }
}

/* Supply the alignment before the next procedure. */
void lot7p_calculate_vibrato_end(void) {}
