/*
 * Adapted from NBlood/Redneck-Rampage-RE menus3.c and PRAGMAS.H, overhead map drawing.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/menus3.c
 * Fixed-point helpers: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/PRAGMAS.H
 */

#ifndef DEER_WALL_H
#define DEER_WALL_H

struct wall_record {
    long x, y;
    short point2, nextwall, nextsector, cstat, picnum, overpicnum;
    char shade;
    unsigned char pal, xrepeat, yrepeat, xpanning, ypanning;
    short lotag, hitag, extra;
};
extern struct wall_record walls[8192];

typedef char wall_stride_check[sizeof(struct wall_record) == 32 ? 1 : -1];

#endif
