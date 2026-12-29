/*
 * Adapted from NBlood/Redneck-Rampage-RE premap.c, vscrn; PRAGMAS.H, scale.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle, Ken Silverman.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/premap.c
 */
#include "USERDEFS.H"

extern long screen_width, screen_height;
extern short connecthead, connectpoint2[16];
extern unsigned char redraw_page, redraw_status;
void flushperms(void);
void setview(int, int, int, int);
long scale_view(long, long, long);
#pragma aux scale_view = "imul edx" "idiv ecx" parm nomemory [eax] [edx] [ecx] value [eax] modify exact [eax edx];

void resize_view(void)
{
    long i, j, size, x1, x2, y1, y2, side;

    if (ud.screen_size < 0)
        ud.screen_size = 0;
    else if (ud.screen_size > 63)
        ud.screen_size = 64;
    if (ud.screen_size == 0)
        flushperms();
    if (ud.screen_size == 12) {
        size = (ud.screen_size - 10) > 0 ? ud.screen_size - 10 : 0;
        side = 0;
    } else {
        size = (ud.screen_size - 8) > 0 ? ud.screen_size - 8 : 0;
    }

    if (ud.screen_size == 12)
        x1 = scale_view(side, screen_width, 160);
    else
        x1 = scale_view(size, screen_width, 160);
    x2 = screen_width - x1;
    if (ud.screen_size == 12)
        y1 = size = 0;
    else
        y1 = size;
    y2 = 200;

    if (ud.screen_size > 0 && ud.coop != 1 && ud.multimode > 1) {
        j = 0;
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            if (i > j)
                j = i;
        if (j >= 1)
            y1 += 8;
        if (j >= 4)
            y1 += 8;
        if (j >= 8)
            y1 += 8;
        if (j >= 12)
            y1 += 8;
    }

    if (ud.screen_size == 8)
        y2 -= size + 34;
    else if (ud.screen_size > 8)
        y2 -= size + 42;
    y1 = scale_view(y1, screen_height, 200);
    y2 = scale_view(y2, screen_height, 200);
    setview(x1, y1, x2 - 1, y2 - 1);
    redraw_page = 1;
    redraw_status = 1;
}
