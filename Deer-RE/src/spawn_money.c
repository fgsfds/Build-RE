/*
 * Adapted from NBlood/Redneck-Rampage-RE actors1.c, actor update helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/gamedef2.c
 */
#include "WEAPONS.H"
#include "SPAWN.H"

#define MONEY 1310

void spawn_money(struct sprite_record *s, short n)
{
    short i, j;
    for (i = n; i > 0; i--) {
        j = egs(s->sectnum, s->x, s->y, s->z - (krand() % (47 << 8)), MONEY, -32, 8, 8,
                krand() & 2047, 0, 0, 0, 5);
        sprites[j].cstat = krand() & 12;
    }
}
