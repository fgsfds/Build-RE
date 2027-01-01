//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is part of Duke Nukem 3D version 1.5 - Atomic Edition

Duke Nukem 3D is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

Original Source: 1996 - Todd Replogle
Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms
*/

/* Pickup scores from Duke's PLAYER.C with EPB's weapon slots. The
 * update shifts the ammo tests up three slots. Only a valid player
 * index and its associated sprite may be passed. */
#include "actors.h"

extern long max_player_health, max_ammo_amount[];

#ifdef GAME_UPDATE
#define SLOT_SHIFT 3
#else
#define SLOT_SHIFT 0
#endif

#define SHOTGUN_WEAPON (7 + SLOT_SHIFT)
#define CHAINGUN_WEAPON (8 + SLOT_SHIFT)
#define RPG_WEAPON (9 + SLOT_SHIFT)
#define HANDBOMB_WEAPON (10 + SLOT_SHIFT)
#define SHRINKER_WEAPON (11 + SLOT_SHIFT)
#define DEVISTATOR_WEAPON (12 + SLOT_SHIFT)
#define FREEZE_WEAPON (14 + SLOT_SHIFT)

#define FIRSTGUNSPRITE 21
#define CHAINGUNSPRITE 22
#define RPGSPRITE 23
#define FREEZESPRITE 24
#define SHRINKERSPRITE 25
#define HEAVYHBOMB 26
#define TRIPBOMBSPRITE 27
#define SHOTGUNSPRITE 28
#define DEVISTATORSPRITE 29
#define FREEZEAMMO 37
#define AMMO 40
#define BATTERYAMMO 41
#define DEVISTATORAMMO 42
#define RPGAMMO 44
#define CRYSTALAMMO 46
#define HBOMBAMMO 47
#define SHOTGUNAMMO 49
#define COLA 51
#define SIXPAK 52
#define FIRSTAID 53
#define SHIELD 54
#define STEROIDS 55
#define AIRTANK 56
#define JETPACK 57
#define HEATSENSOR 59
#define ACCESSCARD 60
#define BOOTS 61
#define ATOMICHEALTH 100
#define HOLODUKE 1348
int getspritescore(long snum, long dapicnum)
{
    switch (dapicnum) {
    case FIRSTGUNSPRITE:
        return 5;
    case CHAINGUNSPRITE:
        return 50;
    case RPGSPRITE:
        return 200;
    case FREEZESPRITE:
        return 25;
    case SHRINKERSPRITE:
        return 80;
    case HEAVYHBOMB:
        return 60;
    case TRIPBOMBSPRITE:
        return 50;
    case SHOTGUNSPRITE:
        return 120;
    case DEVISTATORSPRITE:
        return 120;

    case FREEZEAMMO:
        if (ps[snum].ammo_amount[FREEZE_WEAPON] < max_ammo_amount[FREEZE_WEAPON])
            return 10;
        return 0;
    case AMMO:
        if (ps[snum].ammo_amount[SHOTGUN_WEAPON] < max_ammo_amount[SHOTGUN_WEAPON])
            return 10;
        return 0;
    case BATTERYAMMO:
        if (ps[snum].ammo_amount[CHAINGUN_WEAPON] < max_ammo_amount[CHAINGUN_WEAPON])
            return 20;
        return 0;
    case DEVISTATORAMMO:
        if (ps[snum].ammo_amount[DEVISTATOR_WEAPON] < max_ammo_amount[DEVISTATOR_WEAPON])
            return 25;
        return 0;
    case RPGAMMO:
        if (ps[snum].ammo_amount[RPG_WEAPON] < max_ammo_amount[RPG_WEAPON])
            return 50;
        return 0;
    case CRYSTALAMMO:
        if (ps[snum].ammo_amount[SHRINKER_WEAPON] < max_ammo_amount[SHRINKER_WEAPON])
            return 10;
        return 0;
    case HBOMBAMMO:
        if (ps[snum].ammo_amount[HANDBOMB_WEAPON] < max_ammo_amount[HANDBOMB_WEAPON])
            return 30;
        return 0;
    case SHOTGUNAMMO:
        if (ps[snum].ammo_amount[SHOTGUN_WEAPON] < max_ammo_amount[SHOTGUN_WEAPON])
            return 25;
        return 0;

    case COLA:
        if (sprite[ps[snum].i].extra < 100)
            return 10;
        return 0;
    case SIXPAK:
        if (sprite[ps[snum].i].extra < 100)
            return 30;
        return 0;
    case FIRSTAID:
        if (ps[snum].firstaid_amount < 100)
            return 100;
        return 0;
    case SHIELD:
        if (ps[snum].shield_amount < 100)
            return 50;
        return 0;
    case STEROIDS:
        if (ps[snum].steroids_amount < 400)
            return 30;
        return 0;
    case AIRTANK:
        if (ps[snum].scuba_amount < 6400)
            return 30;
        return 0;
    case JETPACK:
        if (ps[snum].jetpack_amount < 1600)
            return 100;
        return 0;
    case HEATSENSOR:
        if (ps[snum].heat_amount < 1200)
            return 10;
        return 0;
    case ACCESSCARD:
        return 1;
    case BOOTS:
        if (ps[snum].boot_amount < 200)
            return 50;
        return 0;
    case ATOMICHEALTH:
        if (sprite[ps[snum].i].extra < max_player_health)
            return 50;
        return 0;
    case HOLODUKE:
        if (ps[snum].holoduke_amount < 2400)
            return 30;
        return 0;
    }
    return 0;
}
