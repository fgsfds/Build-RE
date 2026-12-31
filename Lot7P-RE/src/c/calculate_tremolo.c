/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "gf1note.h"

/* Register-only constraints preserve the GF1NOTE calling sequence and
   the order of the accumulator shift and scale increment. */
struct channel *channel_ptr(struct channel *);
#pragma aux channel_ptr = parm nomemory [eax] value [eax] modify exact nomemory []
unsigned in_esi(unsigned);
#pragma aux in_esi = parm nomemory [esi] value [esi] modify exact nomemory []
struct note_voice *voice_ptr(struct note_voice *);
#pragma aux voice_ptr = parm nomemory [ebx] value [ebx] modify exact nomemory []
unsigned char in_dl(unsigned char);
#pragma aux in_dl = parm nomemory [dl] value [dl] modify exact nomemory []
unsigned in_edx(unsigned);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact nomemory []

void lot7p_calculate_tremolo(int voice, int channel)
{
    struct note_voice *v = &lot7p_note_voices[voice];
    struct channel *ch = &lot7p_note_channels[in_edx(channel)];
    unsigned depth, rate, center, span, time;
    unsigned width, range;
    int half, scale;

    ch = channel_ptr(ch);
    depth = ch->tremolo_depth;
    if (depth) {
        rate = ch->tremolo_rate;
    } else {
        depth = v->wave->tremolo_depth;
        rate = v->wave->tremolo_rate;
    }

    /* The third envelope step sets the center. The upper half of an
       odd range takes the extra unit. The lower test wraps as unsigned. */
    center = (unsigned)v->wave->envelope_offset[2] * v->volume / 255;
    range = (depth + 1) >> 3;
    half = (int)range >> 1;
    if (center - half < 5)
        center = 5 + half;
    if (center + half + (range & 1) > 251)
        center = 251 - half - (range & 1);
    v->tremolo_low = center - half;
    v->tremolo_high = center + half + (range & 1);

    /* Scale the ramp by the number of active voice slots. The GF1 rate
       byte combines a two-bit scale with a six-bit increment. */
    width = ((unsigned)v->tremolo_high - v->tremolo_low) << 4;
    span = (lot7p_voice_count << 4) * width;
    time = 5000000 / (rate * 2334 + 5000);
    time *= 100000;

    scale = 0;
    do {
        if (span > time)
            break;
        span <<= 3;
        span = in_esi(span);
        ++scale;
    } while (scale <= 3);
    if (scale > 3)
        scale = 3;
    v = voice_ptr(v);
    v->tremolo_rate = (span + (time >> 1)) / time;
    if (v->tremolo_rate > 63)
        v->tremolo_rate = 63;
    v->tremolo_rate = in_dl(v->tremolo_rate) | (scale << 6);
}

/* Force alignment of the following entry after the final return. */
void lot7p_tremolo_end(void) {}
