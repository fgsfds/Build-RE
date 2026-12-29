#include "gf1xfer.h"
#include "gfvoice.h"

/* Preserve the side selector while BL holds the sample format. */
extern int right_channel(int);
#pragma aux right_channel = parm [ecx] value [ecx] modify exact []
extern unsigned char sample_flags(unsigned char);
#pragma aux sample_flags = parm [bl] value [bl] modify exact []

void lot7p_split_stereo(unsigned short voice, unsigned short count, int right)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];
    unsigned char byte_samples, format;
    unsigned char *dst;
    unsigned long src;
    unsigned short left;

    right = right_channel(right);
    format = sample_flags(v->flags);
    byte_samples = sample_flags(format & 1) == 1;
    dst = v->staging->source;
    /* A right-channel stride may finish beyond the one-past pointer. */
    src = (unsigned long)v->source;
    if (right) {
        ++src;
        if (!byte_samples)
            ++src;
    }
    if (byte_samples) {
        for (left = count; left > 0; --left) {
            *dst++ = *(const unsigned char *)src;
            src += 2;
        }
    } else {
        for (left = count >> 1; left > 0; --left) {
            *dst++ = *(const unsigned char *)src++;
            *dst++ = *(const unsigned char *)src;
            src += 3;
        }
    }
}

/* Retain the original function alignment. */
void lot7p_split_stereo_end(void) {}
