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
#include "WEAPONS.H"

extern short headspritestat[1025], nextspritestat[4096];

short find_actor_marker(short sect)
{
    short i;
    i = headspritestat[5];
    while (i >= 0) {
        if (sprites[i].picnum == 1441)
            return i;
        if (sprites[i].picnum == 1442 && sprites[i].sectnum == sect)
            return i;
        i = nextspritestat[i];
    }
    return -1;
}
