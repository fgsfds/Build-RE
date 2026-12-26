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

extern int max_armour_amount;
extern short numplayers;
extern int coop, m_player_skill, multimode;
extern short ufospawn, ufocnt, hulkspawn;

void reset_inventory(short snum)
{
    struct player_record *p;
    p = &players[snum];
    p->inven_icon = 0;
    p->boot_amount = 0;
    p->scuba_on = 0;
    p->scuba_amount = 0;
    p->heat_amount = 0;
    p->heat_on = 0;
    p->jetpack_on = 0;
    p->jetpack_amount = 0;
    p->holoduke_on = -1;
    p->holoduke_amount = 0;
    p->firstaid_amount = 0;
    p->steroids_amount = 0;
    p->shield_amount = max_armour_amount;
    p->inven_icon = 0;

    if (multimode > 1 && coop != 1) {
        p->keys[0] = 1;
        p->keys[1] = 1;
        p->keys[2] = 1;
        p->keys[3] = 1;
        p->keys[4] = 1;
    } else {
        p->keys[0] = 0;
        p->keys[1] = 0;
        p->keys[2] = 0;
        p->keys[3] = 0;
        p->keys[4] = 0;
    }

    p->at582 = 0;
    p->drunkang = 1647;
    p->eatang = 1647;
    p->drink_amt = 0;
    p->eat = 0;
    p->at58e = 0;
    p->at592 = 0;
    p->at596 = 1;
    p->at597 = 1;
    p->at598 = 0;
    p->at599 = 0;
    p->at59a = 0;
    p->at57c = 0;
    p->at57e = 0;
    p->at59b = 0;
    p->at59d = 0;

    if (numplayers < 2) {
        ufospawn = m_player_skill * 4 + 1;
        if (ufospawn > 32)
            ufospawn = 32;
        ufocnt = 0;
        hulkspawn = m_player_skill + 1;
    } else {
        ufospawn = 32;
        ufocnt = 0;
        hulkspawn = 2;
    }
}
