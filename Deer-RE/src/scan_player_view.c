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
#include "WEAPONS.H"

#define APLAYER 3845
#define CLIPMASK1 0x1000040L

long FindDistance2D(long,long);
#pragma aux FindDistance2D modify exact [eax edx]

long scan_player_view(short i)
{
    long sx, sy, sz;
    short sect, hw, hs;
    long zoff;

    if (sprites[i].picnum == APLAYER)
        zoff = (40 << 8);
    else
        zoff = 0;

    hitscan(sprites[i].x, sprites[i].y, sprites[i].z - zoff, sprites[i].sectnum,
            sintable[(sprites[i].ang + 512) & 2047], sintable[sprites[i].ang & 2047], 0, &sect,
            &hw, &hs, &sx, &sy, &sz, CLIPMASK1);

    return (FindDistance2D(sx - sprites[i].x, sy - sprites[i].y));
}
