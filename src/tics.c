/*
 * Adapted from NBlood/Redneck-Rampage-RE game2.c, helpers.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game2.c
 */
#include "DBGTEXT.H"

extern volatile long totalclock;
extern long frame_values[16], frame_count, window_x1, window_y1;
extern const char game_source_name[], tics_format[];

/* The frame counter is indexed through EAX. Watcom divides by the
 * elapsed ticks in EBX and loads ECX before pushing the buffer.
 * These register constraints emit no instructions. */
long frame_index(long);
#pragma aux frame_index = parm nomemory [eax] value [eax] modify exact nomemory [];
long frame_delta(long);
#pragma aux frame_delta = parm nomemory [ebx] value [ebx] modify exact nomemory [];
int text_shade(int);
#pragma aux text_shade = parm nomemory [ecx] value [ecx] modify exact nomemory [];

void tics(void)
{
    int shade;
    long elapsed, now;
    char buffer[10];

    now = totalclock;
    if (now != frame_values[frame_count]) {
        debug_location((unsigned)game_source_name, 0x11c);
        elapsed = frame_delta(now - frame_values[frame_index(frame_count)]);
        sprintf(buffer, tics_format, 1920 / elapsed);
        shade = text_shade(-21);
        print_text(window_x1, window_y1, 31, shade, buffer, 1);
        frame_values[frame_count] = now;
    }
    frame_count = (frame_count + 1) & 15;
}
