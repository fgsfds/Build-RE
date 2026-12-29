/*
 * Adapted from NBlood/Redneck-Rampage-RE actors2.c, actor update loops.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/actors2.c
 */

#include "MOTION.H"

extern short headspritestat[1025], nextspritestat[4096];
int deletesprite(short);
#pragma aux deletesprite modify exact [eax]
int setsprite(short, long, long, long);
#pragma aux setsprite modify exact [eax ebx ecx edx]

void move_dummy_players(void)
{
    short i, p, nexti;

    i = headspritestat[13];
    while (i >= 0) {
        nexti = nextspritestat[i];

        /* The owner sprite carries the player number in yvel. */
        p = sprites[sprites[i].owner].yvel;

        if (sectors[players[p].cursectnum].lotag != 1 || sprites[players[p].i].extra <= 0) {
            players[p].dummyplayersprite = -1;
            deletesprite(i);
            i = nexti;
            continue;
        }
        if (players[p].on_ground && players[p].on_warping_sector == 1 &&
            sectors[players[p].cursectnum].lotag == 1) {
            sprites[i].cstat = 257;
            sprites[i].z = sectors[sprites[i].sectnum].ceilingz + (27 << 8);
            sprites[i].ang = players[p].ang;
            if (hittype[i].temp_data[0] == 8)
                hittype[i].temp_data[0] = 0;
            else
                hittype[i].temp_data[0]++;
        } else {
            if (sectors[sprites[i].sectnum].lotag != 2)
                sprites[i].z = sectors[sprites[i].sectnum].floorz;
            sprites[i].cstat = (short)32768;
        }

        sprites[i].x += (players[p].posx - players[p].oposx);
        sprites[i].y += (players[p].posy - players[p].oposy);
        setsprite(i, sprites[i].x, sprites[i].y, sprites[i].z);

        i = nexti;
    }
}
