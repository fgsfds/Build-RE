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

long FindDistance3D(long,long,long);
#pragma aux FindDistance3D modify exact [eax ebx edx]

long sprite_distance_3d(struct sprite_record *s1, struct sprite_record *s2)
{
    long vx, vy, vz;
    vx = s1->x - s2->x;
    vy = s1->y - s2->y;
    vz = s1->z - s2->z;
    return (FindDistance3D(vx, vy, vz >> 4));
}
