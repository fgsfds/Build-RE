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

extern int coop, m_player_skill, multimode, level_number;
extern char show_help, byte_bf574, pus;
extern char palette[768];
extern int fricxv, fricyv, wupass, cdromtime;
extern short numplayers, ufospawn, ufocnt, hulkspawn;
void set_player_palette(struct player_record *);
#pragma aux set_player_palette parm [eax] modify exact [eax]

/* Empty identities select the byte and word registers for the reset stores. */
int in_esi(int);
#pragma aux in_esi = parm nomemory [esi] value [esi] modify exact nomemory [];
char in_bh(char);
#pragma aux in_bh = parm nomemory [bh] value [bh] modify exact nomemory [];
int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact nomemory [];
char hold_ah(char);
#pragma aux hold_ah = parm nomemory [ah] value [ah] modify exact [ah];
char hold_bl(char);
#pragma aux hold_bl = parm nomemory [bl] value [bl] modify exact [];
int hold_ecx(int);
#pragma aux hold_ecx = parm nomemory [ecx] value [ecx] modify exact [];

void reset_player_stats(short snum)
{
    struct player_record *p;
    char zero_ah, zero_bl;
    int zero_ecx;

    p = &players[snum];
    p->dead_flag = 0;
    p->wackedbyactor = -1;
    p->quick_kick = 0;
    p->subweapon = 0;
    p->last_full_weapon = 0;
    p->ftq = 0;
    p->fta = 0;
    p->tipincs = 0;
    p->actorsqu = -1;
    p->invdisptime = 0;
    p->last_pissed_time = 0;
    p->pycount = 0;
    p->pyoff = 0;
    p->opyoff = 0;
    p->loogcnt = 0;
    p->angvel = 0;
    p->weapon_sway = 0;
    p->extra_extra8 = 0;
    p->show_empty_weapon = 0;
    p->dummyplayersprite = -1;
    p->crack_time = 0;
    p->hbomb_hold_delay = 0;
    p->transporter_hold = 0;
    p->wantweaponfire = -1;
    p->hurt_delay = 0;
    p->hurt_delay2 = 0;
    p->footprintshade = 0;
    p->horiz = 0x8c;
    p->horizoff = 0;
    p->bobcounter = 0;
    p->player_par = 0;
    p->return_to_center = 9;
    p->airleft = 0x186;
    p->access_spritenum = -1;

    zero_ah = hold_ah(0);
    p->falling_counter = zero_ah;
    p->buttonpalette = zero_ah;
    p->refresh_inventory = zero_ah;
    p->holster_weapon = zero_ah;
    p->footprintcount = zero_ah;
    p->footprintpal = zero_ah;
    p->jumping_toggle = zero_ah;
    zero_bl = hold_bl(0);
    p->on_ground = zero_bl;
    p->rapid_fire_hold = zero_bl;
    p->toggle_key_flag = zero_bl;
    show_help = zero_ah;
    byte_bf574 = hold_ah(zero_ah);
    p->ohoriz = in_eax(p->horiz);

    if (multimode > 1 && coop != 1)
        p->got_access = 7;
    else
        p->got_access = 0;
    p->random_club_frame = 0;
    p->on_warping_sector = 0;
    p->spritebridge = 0;
    pus = in_bh(1);
    p->palette = palette;
    if (p->steroids_amount < 400) {
        p->steroids_amount = 0;
        p->inven_icon = 0;
    }
    p->heat_on = 0;
    p->jetpack_on = 0;
    p->holoduke_on = -1;
    p->rotscrnang = 0;
    p->newowner = -1;
    p->jumping_counter = 0;
    p->hard_landing = 0;
    p->posxv = 0;
    p->posyv = 0;
    p->poszv = 0;
    p->somethingonplayer = -1;
    p->one_eighty_count = 0;
    p->cheat_phase = 0;
    p->on_crane = -1;
    p->curr_weapon = 1;
    p->kickback_pic = 0;
    p->weapon_pos = 6;
    p->walking_snd_toggle = 0;
    p->weapon_ang = 0;
    p->knuckle_incs = 1;
    p->fist_incs = 0;
    p->knee_incs = 0;
    fricxv = 0;
    fricyv = 0;
    p->jetpack_on = 0;
    p->look_ang = 512 - ((level_number & 1) << 10);
    set_player_palette(p);

    p->noise = 0;
    p->at280 = 0;
    p->noise_x = 0;
    p->noise_y = 0;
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

    p->drunkang = 0x66f;
    p->eatang = 0x66f;
    p->drink_amt = 0;
    p->eat = 0;
    p->at58e = 0x1000;
    p->at592 = 0x1000;
    p->at596 = 1;
    p->at597 = 1;
    p->at598 = 0;
    p->at599 = 0;
    p->at59a = 0;
    p->at57c = 0;
    p->at59b = 0;
    p->at59d = 0;

    p->raat605 = 0;
    p->MotoOnGround = 1;
    p->MotoSpeed = 0;
    p->TiltStatus = 0;
    p->raat5c1 = 0;
    p->VBumpTarget = 0;
    p->VBumpNow = 0;
    p->TurbCount = 0;
    p->raat5cd = 0;
    p->raat5cf = 0;
    p->raat5f1 = 0;
    /* Finish the short stores before Watcom clears ECX for the int stores. */
    *(volatile short *)&p->raat5f3 = 0;
    zero_ecx = hold_ecx(0);
    p->at582 = zero_ecx;
    p->at57e = zero_ecx;
    p->raat60b = zero_ecx;
    p->raat5b5 = zero_ecx;
    p->raat5b9 = zero_ecx;
    p->raat5c7 = zero_ecx;
    p->NotOnWater = zero_ecx;
    p->raat5d9 = zero_ecx;
    p->SeaSick = zero_ecx;
    p->raat5e1 = zero_ecx;
    p->nocheat = zero_ecx;
    p->DrugMode = zero_ecx;
    p->raat5f7 = zero_ecx;
    wupass = zero_ecx;
    p->raat5f5 = 0;

    if (numplayers < 2)
        cdromtime = in_esi(0);
    if (numplayers < 2) {
        ufospawn = 3;
        ufocnt = 0;
        hulkspawn = m_player_skill + 1;
    } else {
        ufospawn = 0;
        ufocnt = 0;
        hulkspawn = 0;
    }
}
