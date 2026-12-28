/*
 * Adapted from NBlood/Redneck-Rampage-RE game3.c and PRAGMAS.H, view helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game3.c
 * Fixed-point reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/PRAGMAS.H
 */
#include "USERDEFS.H"

extern int screen_height;
extern char ready2send;

void flushperms(void);
#pragma aux flushperms modify exact []
void draw_menu_background(void);
#pragma aux draw_menu_background modify exact [eax]
int scale_background(int, int, int);
#pragma aux scale_background = "imul edx" "idiv ecx" parm nomemory [eax] [edx] [ecx] value [eax] modify exact [eax edx];

void draw_background(void)
{
    int y1, y2;

    flushperms();
    y1 = 0;
    y2 = screen_height;

    /* The original computes the view limits before drawing the full background. */
    if (ready2send || ud.recstat == 2) {
        if (ud.coop != 1) {
            if (ud.multimode > 1)
                y1 += scale_background(screen_height, 8, 200);
            if (ud.multimode > 4)
                y1 += scale_background(screen_height, 8, 200);
        }
        if (ud.screen_size >= 8)
            y2 = scale_background(screen_height, 166, 200);
    }
    draw_menu_background();
}
