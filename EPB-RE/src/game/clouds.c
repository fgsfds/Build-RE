//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is part of Duke Nukem 3D version 1.5 - Atomic Edition

Duke Nukem 3D is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

Original Source: 1996 - Todd Replogle
Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms
*/
//-------------------------------------------------------------------------

/* EPB adaptation of GAME.C. Cloud offsets accumulate in 16 bits.
 * The renderer reads the low byte of the shifted coordinates. */
#include "player.h"

struct Sector {
    unsigned char before_scroll[22];
    unsigned char ceilingxpanning, ceilingypanning;
    unsigned char trailing[16];
};
typedef char sector_size[sizeof(struct Sector) == 40 ? 1 : -1];

extern struct Sector sector[];
extern short screenpeek, sintable[], clouds[], cloudx[], cloudy[], numclouds;
extern volatile unsigned long totalclock;
extern long cloudtotalclock;

void moveclouds(void)
{
    if ((long)totalclock > cloudtotalclock ||
        (long)totalclock < (long)(cloudtotalclock - 7ul)) {
        short i;
        cloudtotalclock = totalclock + 6;
        for (i = 0; i < numclouds; i++) {
            cloudx[i] += (sintable[(ps[screenpeek].ang + 512) & 2047] >> 9);
            cloudy[i] += (sintable[ps[screenpeek].ang & 2047] >> 9);
            sector[clouds[i]].ceilingxpanning = cloudx[i] >> 6;
            sector[clouds[i]].ceilingypanning = cloudy[i] >> 6;
        }
    }
}
