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
#include "WALL.H"

#define APLAYER 3845
#define CLIPMASK1 0x1000040L

long FindDistance2D(long,long);
#pragma aux FindDistance2D modify exact [eax edx]
short badguy(struct sprite_record *);
#pragma aux badguy modify exact [eax]

long hit_sprite_distance(short i, short *hitsp)
{
    long sx, sy, sz, zoff;
    short sect, hw;

    if (badguy(&sprites[i]))
        zoff = (42 << 8);
    else if (sprites[i].picnum == APLAYER)
        zoff = (39 << 8);
    else
        zoff = 0;

    hitscan(sprites[i].x, sprites[i].y, sprites[i].z - zoff, sprites[i].sectnum,
            sintable[(sprites[i].ang + 512) & 2047], sintable[sprites[i].ang & 2047], 0, &sect,
            &hw, hitsp, &sx, &sy, &sz, CLIPMASK1);

    if (hw >= 0 && (walls[hw].cstat & 16) && badguy(&sprites[i]))
        return ((1 << 30));

    return (FindDistance2D(sx - sprites[i].x, sy - sprites[i].y));
}
