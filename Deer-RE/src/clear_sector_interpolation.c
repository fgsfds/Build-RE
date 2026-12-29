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
#include "INTERPOL.H"
#include "WEAPONS.H"
#include "WALL.H"

#define SECT sprites[i].sectnum

void clear_sector_interpolation(short i)
{
    short j, startwall, endwall;

    startwall = sectors[SECT].wallptr;
    endwall = startwall + sectors[SECT].wallnum;
    for (j = startwall; j < endwall; j++) {
        stop_interpolation(&walls[j].x);
        stop_interpolation(&walls[j].y);
        if (walls[j].nextwall >= 0) {
            stop_interpolation(&walls[walls[j].nextwall].x);
            stop_interpolation(&walls[walls[j].nextwall].y);
        }
    }
}
