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

extern int coop, m_player_skill, multimode, const_visibility;
extern short spriteqloc, spriteqamount, spriteq[1024];
extern short view_player, myconnectindex, numanimwalls, numcyclers, camerasprite, camsprite;
extern int randomseed, tempwallptr;
extern long animatecnt;
extern short pause_on;
extern char end_of_game, earthquaketime;
extern int WindTime, WindDir, interpolation_count, interpolation_fixed_count;
extern short word_119BD8, word_119BE2, BellTime, word_119BE0;
extern short numplayers, ufospawn, ufocnt, hulkspawn;
void reset_weapons(short);
#pragma aux reset_weapons parm [eax] modify exact [eax]
void reset_inventory(short);
#pragma aux reset_inventory parm [eax] modify exact [eax]

void reset_pre_stats(short snum, char g)
{
    struct player_record *p;
    short i;
    p = &players[snum];
    /* Watcom caches spriteqamount across this loop and emits both writebacks. */
    spriteqloc = 0;
    for (i = 0; i < spriteqamount; i++)
        spriteq[i] = -1;
    p->hbomb_on = 0;
    p->cheat_phase = 0;
    p->pals_time = 0;
    p->toggle_key_flag = 0;
    p->secret_rooms = 0;
    p->max_secret_rooms = 0;
    p->actors_killed = 0;
    p->max_actors_killed = 0;
    p->lastrandomspot = 0;
    p->weapon_pos = 6;
    p->kickback_pic = 5;
    p->last_weapon = -1;
    p->weapreccnt = 0;
    p->show_empty_weapon = 0;
    p->holster_weapon = 0;
    p->last_pissed_time = 0;
    p->one_parallax_sectnum = -1;
    p->visibility = const_visibility;
    view_player = myconnectindex;
    numanimwalls = 0;
    numcyclers = 0;
    animatecnt = 0;
    randomseed = 17;
    pause_on = 0;
    camerasprite = -1;
    end_of_game = 0;
    tempwallptr = 0;
    camsprite = -1;
    earthquaketime = 0;
    WindTime = 0;
    WindDir = 0;
    word_119BD8 = 0;
    word_119BE2 = 0;
    BellTime = 0;
    word_119BE0 = 0;
    interpolation_count = 0;
    interpolation_fixed_count = 0;
    if (((g & 8) != 8 && numplayers < 2) || (coop != 1 && numplayers > 1)) {
        reset_weapons(snum);
        reset_inventory(snum);
    } else if (p->curr_weapon == 10) {
        p->ammo_amount[4]++;
        p->curr_weapon = 4;
    }
    p->timebeforeexit = 0;
    p->customexitsound = 0;
    p->at280 = 0;
    p->noise_x = 131072;
    p->noise_y = 131072;
    p->noise = 0;
    p->radius = 0;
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
