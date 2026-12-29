/*
 * Adapted from NBlood/Redneck-Rampage-RE player3.c, Deer player input.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/player3.c
 */
#include "WEAPONS.H"

extern const char shoot_label[];
void trace_player_index(short, const char *);
#pragma aux trace_player_index modify exact [eax]
void fire_hunt_pistol(short);
#pragma aux fire_hunt_pistol modify exact [eax]
void fire_hunt_rifle(short);
#pragma aux fire_hunt_rifle modify exact [eax]
void fire_hunt_shotgun(short);
#pragma aux fire_hunt_shotgun modify exact [eax]
void fire_hunt_bow(short);
#pragma aux fire_hunt_bow modify exact [eax]

void shoot_hunt_weapon(short snum)
{
    trace_player_index(snum, shoot_label);
    switch (players[snum].range_weapon) {
        case 0:
            fire_hunt_pistol(snum);
            break;
        case 1:
        case 2:
            fire_hunt_rifle(snum);
            break;
        case 3:
            fire_hunt_shotgun(snum);
            break;
        case 4:
            fire_hunt_bow(snum);
            break;
    }
}
