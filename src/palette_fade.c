/*
 * Adapted from NBlood/Redneck-Rampage-RE sector1.c / player1.c / menus3.c, sector and view helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/tree/main
 */

#include "PLAYER.H"

extern short myconnectindex;
extern long brightness;
extern char vidoption, vgacompatible;

void setbrightness(long, char *);
#pragma aux setbrightness modify exact [eax ebx ecx edx]

/* Wait for the start of vertical retrace on VGA. */
void limitrate(void);
#pragma aux limitrate = "mov dx,0x3da" "wait1: in al,dx" "test al,8" "jnz wait1" "wait2: in al,dx" "test al,8" "jz wait2" modify exact [eax edx];

void palette_fade(char r, char g, char b, long fade)
{
    int i;
    char result[768];

    for (i = 0; i < 768; i += 3) {
        result[i] = players[myconnectindex].palette[i] +
                    (((r - players[myconnectindex].palette[i]) * (fade & 127)) >> 6);
        result[i + 1] = players[myconnectindex].palette[i + 1] +
                        (((g - players[myconnectindex].palette[i + 1]) * (fade & 127)) >> 6);
        result[i + 2] = players[myconnectindex].palette[i + 2] +
                        (((b - players[myconnectindex].palette[i + 2]) * (fade & 127)) >> 6);
    }
    if (!(fade & 128) && (vidoption != 1 || vgacompatible == 1))
        limitrate();
    setbrightness(brightness >> 2, result);
}
