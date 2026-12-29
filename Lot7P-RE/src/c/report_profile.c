// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

extern long lot7p_profile_counts[10], lot7p_frame_count;
extern volatile unsigned long lot7p_tick;
extern const char lot7p_profile_labels[10][20], lot7p_profile_format[];
extern int lot7p_print_formatted(const char *, ...);
#pragma aux lot7p_print_formatted parm caller [] modify exact [eax]
extern void lot7p_return_six(void);
#pragma aux lot7p_return_six aborts modify exact []

#define FORMAT lot7p_profile_format
/* The timer can change between the zero check and the signed division. */
#define TICKS ((long)lot7p_tick)
#define FRAMES lot7p_frame_count

void lot7p_report_profile(void)
{
    short i, j, bars;
    long sum, share, elapsed;

    sum = 0;
    i = 0;
    do {
        sum = (unsigned long)sum + lot7p_profile_counts[i];
    } while (++i < 10);
    if (sum != 0 && FRAMES != 0) {
        i = 0;
        do {
            share = (long)(10000UL * lot7p_profile_counts[i]) / sum;
            lot7p_print_formatted(FORMAT, i, (short)(share / 100),
                                  (short)((share / 10) % 10), (short)(share % 10),
                                  lot7p_profile_labels[i]);
            elapsed = (long)((unsigned long)share * (TICKS / 12)) / FRAMES;
            lot7p_print_formatted(FORMAT + 23, (unsigned short)(elapsed / 100),
                                  (unsigned short)((elapsed / 10) % 10), (unsigned short)(elapsed % 10));
            bars = (short)((long)((unsigned long)share + 50) / 100);
            for (j = 0; j < (bars >> 1); ++j)
                lot7p_print_formatted(FORMAT + 39);
            if ((bars & 1) > 0)
                lot7p_print_formatted(FORMAT + 41);
            lot7p_print_formatted(FORMAT + 43);
        } while (++i < 10);
    }
    if (TICKS == 0)
        lot7p_return_six();
    share = (long)(12000UL * FRAMES) / TICKS;
    lot7p_print_formatted(FORMAT + 45, (short)(share / 100),
                          (short)((share / 10) % 10), (short)(share % 10));
    lot7p_return_six();
}
