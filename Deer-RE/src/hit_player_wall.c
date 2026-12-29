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

#define CLIPMASK0 (((1L)<<16)+1L)

void hit_player_wall(struct player_record *p, short *hitw)
{
    long sx, sy, sz;
    short sect, hs;

    hitscan(p->posx, p->posy, p->posz, p->cursectnum, sintable[(p->ang + 512) & 2047],
            sintable[p->ang & 2047], 0, &sect, hitw, &hs, &sx, &sy, &sz, CLIPMASK0);
}
