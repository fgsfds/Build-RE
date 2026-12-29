#include "gameaud.h"

extern char lot7p_channel_names[4][13];
extern int lot7p_channel_lengths[4];

extern unsigned lot7p_strlen(const char *);
#pragma aux lot7p_strlen parm [eax] value [eax] modify exact [eax]
extern int lot7p_load_sample_file(const char *, unsigned);
#pragma aux lot7p_load_sample_file parm [eax] [edx] value [eax] modify exact [eax edx]

/* All three exits reuse the renderer's 20-byte frame cleanup. */
extern void lot7p_channel_return(void);
#pragma aux lot7p_channel_return aborts modify exact []

extern void copybuf(const void *, void *, unsigned);
#pragma aux copybuf = "rep movsd" parm [esi] [edi] [ecx] modify exact [esi edi ecx]

void lot7p_start_sample_channel(const char *name, int step, int volume)
{
    int channel, i, j, length, mismatch, copied;

    /* Keep the flag assignments and direct exits together. Watcom drops
       the stores on the taken edges but still tests each zero flag on
       fall-through. Replacing the exits with breaks changes both loops. */
    if (!lot7p_audio_device || volume <= 0)
        lot7p_channel_return();

    /* Compare the requested prefix. The last matching idle slot wins. */
    length = lot7p_strlen(name);
    channel = -1;
    for (i = 0; i < 4; i++) {
        if (lot7p_channel_positions[i] < 0) {
            mismatch = 0;
            for (j = 0; j < length; j++) {
                if (lot7p_channel_names[i][j] != name[j]) {
                    mismatch = 1;
                    goto next_cached;
                }
            }
            if (!mismatch)
                channel = i;
        next_cached: ;
        }
    }

    /* Replace the smallest signed position, keeping the first on a tie. */
    if (channel == -1) {
        channel = 0;
        for (i = 1; i < 4; i++) {
            if (lot7p_channel_positions[i] < lot7p_channel_positions[channel])
                channel = i;
        }

        /* An active channel can still supply the entire 32 KiB slot. */
        copied = 0;
        for (i = 0; i < 4; i++) {
            if (i != channel) {
                mismatch = 0;
                for (j = 0; j < length; j++) {
                    if (lot7p_channel_names[i][j] != name[j]) {
                        mismatch = 1;
                        goto next_duplicate;
                    }
                }
                if (!mismatch) {
                    copybuf(lot7p_sample_cache + i * 32768,
                            lot7p_sample_cache + channel * 32768, 8192);
                    lot7p_channel_lengths[channel] = lot7p_channel_lengths[i];
                    copied = 1;
                    goto copy_name;
                }
            next_duplicate: ;
            }
        }
        if (!copied)
            lot7p_channel_lengths[channel] = lot7p_load_sample_file(name, channel * 32768);
copy_name:
        for (j = 0; j < length; j++)
            lot7p_channel_names[channel][j] = name[j];
    }

    /* Silence this channel while rebuilding its signed lookup table. */
    lot7p_channel_positions[channel] = -1;
    if (volume >= 255) {
        for (i = 0; i < 256; i++)
            lot7p_channel_volume_tables[channel][i] = i - 128;
    } else {
        for (i = 0; i < 256; i++)
            lot7p_channel_volume_tables[channel][i] = ((i - 128) * volume) >> 8;
    }
    lot7p_channel_steps[channel] = step;
    lot7p_channel_ends[channel] = channel * 32768U + lot7p_channel_lengths[channel] - 1U;
    lot7p_channel_positions[channel] = (lot7p_channel_lengths[channel] - 1U) << 12;
    lot7p_channel_return();
}
