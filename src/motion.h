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

#ifndef DEER_MOTION_H
#define DEER_MOTION_H

#include "WEAPONS.H"

struct hit_state {
    char cgg;
    short picnum, ang, extra, owner, movflag, tempang, actorstayput, dispicnum, timetosleep;
    long floorz, ceilingz;
    int lastvx, lastvy, bposx, bposy, bposz, temp_data[6];
};
typedef char hit_state_stride_check[sizeof(struct hit_state) == 71 ? 1 : -1];
extern struct hit_state hittype[4096];
extern short connecthead, connectpoint2[16];

void getzrange(long, long, long, short, long *, long *, long *, long *, long, unsigned long);
#pragma aux getzrange modify exact [eax ebx ecx edx]

int move_sprite_engine(short, long, long, long, unsigned long);
#pragma aux move_sprite_engine modify exact [eax ebx ecx edx]

#endif
