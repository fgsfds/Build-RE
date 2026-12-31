//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment
Copyright (C) 2000, 2003 - Matt Saettler (EDuke Enhancements)

This file is part of Enhanced Duke Nukem 3D version 1.5 - Atomic Edition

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

EDuke enhancements integrated: 04/13/2003 - Matt Saettler

Note: EDuke source was in transition.  Changes are in-progress in the
source as it is released.

*/
//-------------------------------------------------------------------------

/* EPB adaptation of GAME.C floor-over-floor drawing. */
#include "roomview.h"

#define MAXSPRITES 4096
#define SECTOREFFECTOR 1
#define FOFTILE 13

extern long tempsectorz[], tempsectorpicnum[];

/* The status-15 marker selects the first matching pair of 40/41 effectors.
 * Leave the original fallbacks in place if the map lacks one of the pair. */
void SE40_Draw(int spnum, long x, long y, long z, short a, short h, long smoothratio)
{
    int i, j, k;
    int floor1, floor2 = 0, fofmode = 0;
    long offx, offy;

    if (sprite[spnum].ang != 512)
        return;

    i = FOFTILE;
    if (!(gotpic[i >> 3] & (1 << (i & 7))))
        return;
    gotpic[i >> 3] &= ~(1 << (i & 7));

    floor1 = spnum;

    if (sprite[spnum].lotag == 42)
        fofmode = 40;
    if (sprite[spnum].lotag == 43)
        fofmode = 41;
    if (sprite[spnum].lotag == 44)
        fofmode = 40;
    if (sprite[spnum].lotag == 45)
        fofmode = 41;

    for (j = 0; j < MAXSPRITES; j++) {
        if (sprite[j].picnum == SECTOREFFECTOR && sprite[j].lotag == fofmode &&
            sprite[j].hitag == sprite[floor1].hitag) {
            floor1 = j;
            fofmode = sprite[j].lotag;
            break;
        }
    }

    if (fofmode == 40)
        k = 41;
    else
        k = 40;

    for (j = 0; j < MAXSPRITES; j++) {
        if (sprite[j].picnum == SECTOREFFECTOR && sprite[j].lotag == k &&
            sprite[j].hitag == sprite[floor1].hitag) {
            floor2 = j;
            break;
        }
    }

    for (j = 0; j < MAXSPRITES; j++) {
        if (sprite[j].picnum == SECTOREFFECTOR && sprite[j].lotag == k + 2 &&
            sprite[j].hitag == sprite[floor1].hitag) {
            if (k == 40) {
                tempsectorz[sprite[j].sectnum] = sector[sprite[j].sectnum].floorz;
                sector[sprite[j].sectnum].floorz +=
                    (((DELTA(z, sector[sprite[j].sectnum].floorz)) / 32768) + 1) * 32768UL;
                tempsectorpicnum[sprite[j].sectnum] = sector[sprite[j].sectnum].floorpicnum;
                sector[sprite[j].sectnum].floorpicnum = FOFTILE;
            }
            if (k == 41) {
                tempsectorz[sprite[j].sectnum] = sector[sprite[j].sectnum].ceilingz;
                sector[sprite[j].sectnum].ceilingz +=
                    (((DELTA(z, sector[sprite[j].sectnum].ceilingz)) / 32768) - 1) * 32768UL;
                tempsectorpicnum[sprite[j].sectnum] = sector[sprite[j].sectnum].ceilingpicnum;
                sector[sprite[j].sectnum].ceilingpicnum = FOFTILE;
            }
        }
    }

    /* Only the room view moves. Sprite animation uses the original eye. */
    i = floor1;
    offx = DELTA(x, sprite[i].x);
    offy = DELTA(y, sprite[i].y);
    i = floor2;
    drawrooms(SUM(offx, sprite[i].x), SUM(offy, sprite[i].y), z, a, h, sprite[i].sectnum);
    animatesprites(x, y, a, smoothratio);
    drawmasks();

    /* Rescan the markers and restore the temporary floors or ceilings. */

    for (j = 0; j < MAXSPRITES; j++) {
        if (sprite[j].picnum == SECTOREFFECTOR && sprite[j].lotag == k + 2 &&
            sprite[j].hitag == sprite[floor1].hitag) {
            if (k == 40) {
                sector[sprite[j].sectnum].floorz = tempsectorz[sprite[j].sectnum];
                sector[sprite[j].sectnum].floorpicnum = tempsectorpicnum[sprite[j].sectnum];
            }
            if (k == 41) {
                sector[sprite[j].sectnum].ceilingz = tempsectorz[sprite[j].sectnum];
                sector[sprite[j].sectnum].ceilingpicnum = tempsectorpicnum[sprite[j].sectnum];
            }
        }
    }
}

void se40code(long x, long y, long z, long a, long h, long smoothratio)
{
    int i;

    i = headspritestat[15];
    while (i >= 0) {
        switch (sprite[i].lotag) {

        case 42:
        case 43:
        case 44:
        case 45:
            if (ps[screenpeek].cursectnum == sprite[i].sectnum)
                SE40_Draw(i, x, y, z, a, h, smoothratio);
            break;
        }
        i = nextspritestat[i];
    }
}
