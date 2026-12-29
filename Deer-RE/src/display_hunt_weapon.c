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

extern const char invalid_weapon_player[];
void display_pistol(short);
#pragma aux display_pistol modify exact [eax]
void display_rifle(short,int);
#pragma aux display_rifle modify exact [eax edx]
void display_shotgun(short);
#pragma aux display_shotgun modify exact [eax]
void display_bow(short);
#pragma aux display_bow modify exact [eax]

void display_hunt_weapon(short snum)
{
    if (snum < 0 || snum >= numplayers) {
        print_notice(invalid_weapon_player);
        return;
    }
    switch (players[snum].range_weapon) {
        case 0:
            display_pistol(snum);
            break;
        case 1:
            display_rifle(snum, 0);
            break;
        case 2:
            display_rifle(snum, 1);
            break;
        case 3:
            display_shotgun(snum);
            break;
        case 4:
            display_bow(snum);
            break;
    }
}
