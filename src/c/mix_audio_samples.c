#include "gameaud.h"

extern unsigned char *mix_cache(unsigned char *);
#pragma aux mix_cache = parm [ebx] value [ebx] modify exact []

/* Fetch through EBX, replacing just its low byte. The table lookup
   below explicitly masks off the remaining address bits. */
extern unsigned mix_octet(unsigned);
#pragma aux mix_octet = "mov bl,[ebx]" parm [ebx] value [ebx] modify exact [ebx]

void lot7p_mix_audio_samples(unsigned char *destination, volatile int count)
{
    int i, channel, sample;

    /* Positions count down in 12-bit fractional steps from the last
       sample. Negative values silence the channel. */
    for (i = 0; i < count; ++i) {
        sample = 128;
        for (channel = 0; channel < 4; ++channel) {
            if (lot7p_channel_positions[channel] >= 0) {
                unsigned offset = (unsigned)lot7p_channel_ends[channel] -
                                  (lot7p_channel_positions[channel] >> 12);
                int value = mix_octet((unsigned)mix_cache(lot7p_sample_cache) + offset) & 255;
                sample += (unsigned)lot7p_channel_volume_tables[channel][value];
                lot7p_channel_positions[channel] -= (unsigned)lot7p_channel_steps[channel];
            }
        }
        if (sample < 0)
            sample = 0;
        else if (sample > 255)
            sample = 255;
        *destination++ = sample;
    }
}
