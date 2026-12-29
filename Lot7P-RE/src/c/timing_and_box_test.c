// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "serial.h"

extern long lot7p_profile_counts[10], lot7p_frame_count, lot7p_animation_tick;
extern volatile unsigned long lot7p_tick;

void lot7p_reset_timing_counters(void)
{
    long i;

    i = 0;
    do {
        lot7p_profile_counts[i] = 0;
    } while (++i < 10);
    lot7p_frame_count = 0;
    lot7p_tick = 0;
    lot7p_animation_tick = 0;
    lot7p_serial_tick->ticks = 0;
    lot7p_last_receive->ticks = 0;
}

/* Both Watcom register identities are empty. Keep the third cross
   product in EDI until SETLE has materialized its sign in EAX, then
   save the flag in EDX for comparison with the final corner. */
long corner_side(long, long);
#pragma aux corner_side = parm nomemory [eax] [edi] value [eax] modify exact nomemory []
long save_side(long);
#pragma aux save_side = parm nomemory [edx] value [edx] modify exact nomemory []

/* Work modulo 2^32 and inspect the sign of the wrapped result. Points
   on the line belong to the nonpositive side in all three comparisons. */
#define DIFFERENCE(x, y) ((unsigned long)(x) - (y))
#define CORNER(x, y) \
    (long)(DIFFERENCE(x2, x1) * DIFFERENCE(y, y1) - DIFFERENCE(x, x1) * DIFFERENCE(y2, y1))

int lot7p_segment_crosses_box(long x1, long y1, long x2, long y2, long size)
{
    long far_left, near_right, near_left, far_right;

    if (x1 < 0 && x2 < 0)
        return 0;
    if (x1 >= size && x2 >= size)
        return 0;
    if (y1 < 0 && y2 < 0)
        return 0;
    if (y1 >= size && y2 >= size)
        return 0;

    near_left = CORNER(0, 0);
    far_left = CORNER(0, size);
    if ((near_left <= 0) != (far_left <= 0))
        return 1;
    near_right = CORNER(size, 0);
    if ((far_left <= 0) != (near_right <= 0))
        return 1;
    far_right = CORNER(size, size);
    near_right = save_side(corner_side(near_right <= 0, near_right));
    if (near_right != (far_right <= 0))
        return 1;
    return 0;
}
