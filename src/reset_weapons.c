/*
 * Adapted from NBlood/Redneck-Rampage-RE premap.c and DUKE3D.H, player and level helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/premap.c
 */
#include "PLAYER.H"

void reset_weapons(short snum)
{
    short weapon;
    struct player_record *p;
    p = &players[snum];
    for (weapon=1; weapon<17; weapon++) p->gotweapon[weapon]=0;
    for (weapon=1; weapon<17; weapon++) p->ammo_amount[weapon]=0;
    p->raat605=0;
    p->weapon_pos=6;
    p->kickback_pic=5;
    p->curr_weapon=1;
    p->gotweapon[1]=1;
    p->gotweapon[0]=1;
    p->ammo_amount[1]=48;
    p->ammo_amount[0]=1;
    p->gotweapon[15]=1;
    p->ammo_amount[15]=1;
    p->gotweapon[10]=1;
    p->last_weapon=-1;
    p->show_empty_weapon=0;
    p->last_pissed_time=0;
    p->holster_weapon=0;
    p->OnMotorcycle=0;
    p->raat5b9=0;
    p->OnBoat=0;
    p->raat60b=0;
}
