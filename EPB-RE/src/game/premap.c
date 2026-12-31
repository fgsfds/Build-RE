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
//-------------------------------------------------------------------------

/* EPB's start positions, equipment and level resets. Adapted from
 * Duke's PREMAP.C with the two EPB weapon layouts and initial roster. */
#include "player.h"

#define MAX_WEAPONS 17
#define MODE_EOL 8
#define MAXPSKYTILES 256
#ifdef GAME_UPDATE
#define PISTOL_WEAPON 9
#define HANDBOMB_WEAPON 13
#define HANDREMOTE_WEAPON 18
#else
#define PISTOL_WEAPON 6
#define HANDBOMB_WEAPON 10
#define HANDREMOTE_WEAPON 15
#endif

#pragma pack(push, 1)
struct Start {
    long ox, oy, oz;
    short oa, os;
};

/* This roster uses 46-byte members. The launcher uses a separate
 * 71-byte layout. Number stats by source column. Only the ten reserve
 * members receive the sixth column, and names copy ten bytes verbatim. */
struct Member {
    char name[10];
    unsigned char before_stats[12];
    long stat0, stat2, stat5, stat1, stat3, stat4;
};

struct PlayerRoster {
    long balance, unknown, flags[2];
    unsigned char before_members[120];
    struct Member members[8];
};
#pragma pack(pop)
typedef char member_size[sizeof(struct Member) == 46 ? 1 : -1];
typedef char start_size[sizeof(struct Start) == 16 ? 1 : -1];

extern struct Start po[];
extern struct PlayerRoster starting_roster;
extern struct Member reserve_members[10];
extern char *member_names[18];
extern long stat0[18], stat1[18], stat2[18], stat3[18], stat4[18], stat5[18];

extern long multimode, coop, level_number, fricxv, fricyv;
extern unsigned char numplayersprites, show_help, showallmap, status_changed, palette[];
extern short max_armour_amount;
extern short spriteqloc, spriteqamount, spriteq[], myconnectindex, screenpeek;
extern short numanimwalls, numcyclers, pause_on, camerasprite, camsprite, numplayers;
extern long const_visibility, animatecnt, randomseed, tempwallptr, numinterpolations;
extern long startofdynamicinterpolations, parallaxyscale;
extern unsigned char parallaxtype, eog, earthquaketime;
extern short pskyoff[], pskybits;
extern int krand(void);
extern void setpal(struct Player *);

void pickrandomspot(short snum)
{
    struct Player *p;
    short i;

    p = &ps[snum];

    if (multimode > 1 && coop != 1)
        i = krand() % numplayersprites;
    else
        i = snum;

    p->bobposx = p->oposx = p->posx = po[i].ox;
    p->bobposy = p->oposy = p->posy = po[i].oy;
    p->oposz = p->posz = po[i].oz;
    p->ang = po[i].oa;
    p->cursectnum = po[i].os;
}

void init_roster(short snum)
{
    struct Player *p;
    short i, j;

    p = &ps[snum];
    p->roster = &starting_roster;
    p->roster->balance = 9000;
    p->roster->unknown = 0;
    p->roster_index = 0;

    for (i = 0; i < 8; i++) {
        for (j = 0; j < 10; j++)
            p->roster->members[i].name[j] = member_names[i][j];
        p->roster->members[i].stat0 = stat0[i];
        p->roster->members[i].stat1 = stat1[i];
        p->roster->members[i].stat2 = stat2[i];
        p->roster->members[i].stat4 = stat4[i];
        p->roster->members[i].stat3 = stat3[i];
    }
    for (i = 0; i < 10; i++) {
        for (j = 0; j < 10; j++)
            reserve_members[i].name[j] = member_names[i + 8][j];
        reserve_members[i].stat0 = stat0[i + 8];
        reserve_members[i].stat1 = stat1[i + 8];
        reserve_members[i].stat2 = stat2[i + 8];
        reserve_members[i].stat4 = stat4[i + 8];
        reserve_members[i].stat3 = stat3[i + 8];
        reserve_members[i].stat5 = stat5[i + 8];
    }
    for (i = 0; i < 2; i++)
        p->roster->flags[i] = 0;
}

void resetplayerstats(short snum)
{
    struct Player *p;
#ifndef GAME_UPDATE
    short i;
#endif

    p = &ps[snum];
    init_roster(snum);
    show_help = 0;
    showallmap = 0;
    p->initial_status = 100;
    p->dead_flag = 0;
    p->wackedbyactor = -1;
    p->falling_counter = 0;
    p->quick_kick = 0;
    p->subweapon = 0;
    p->last_full_weapon = 0;
    p->ftq = 0;
    p->fta = 0;
    p->tipincs = 0;
    p->buttonpalette = 0;
    p->actorsqu = -1;
    p->invdisptime = 0;
    p->refresh_inventory = 0;
    p->last_pissed_time = 0;
    p->holster_weapon = 0;
    p->pycount = 0;
    p->pyoff = 0;
    p->opyoff = 0;
    p->loogcnt = 0;
    p->angvel = 0;
    p->weapon_sway = 0;
    p->extra_extra8 = 0;
    p->show_empty_weapon = 0;
    p->dummyplayersprite = -1;
    p->crack_time = 777;
    p->hbomb_hold_delay = 0;
    p->transporter_hold = 0;
    p->wantweaponfire = -1;
    p->hurt_delay = 0;
    p->footprintcount = 0;
    p->footprintpal = 0;
    p->footprintshade = 0;
    p->jumping_toggle = 0;
    p->ohoriz = p->horiz = 140;
    p->horizoff = 0;
    p->bobcounter = 0;
    p->on_ground = 0;
    p->player_par = 0;
    p->return_to_center = 9;
    p->airleft = 15 * 26;
    p->rapid_fire_hold = 0;
    p->toggle_key_flag = 0;
    p->access_spritenum = -1;
    if (multimode > 1 && coop != 1)
        p->got_access = 7;
    else
        p->got_access = 0;
    p->random_club_frame = 0;
    status_changed = 1;
    p->on_warping_sector = 0;
    p->spritebridge = 0;
    p->palette = palette;

    if (p->steroids_amount < 400) {
        p->steroids_amount = 0;
        p->inven_icon = 0;
    }
    p->heat_on = 0;
    p->jetpack_on = 0;
    p->holoduke_on = -1;

    p->look_ang = 512 - ((level_number & 1) << 10);

    p->rotscrnang = 0;
    p->newowner = -1;
    p->jumping_counter = 0;
    p->hard_landing = 0;
    p->posxv = 0;
    p->posyv = 0;
    p->poszv = 0;
    fricxv = 0;
    fricyv = 0;
    p->somethingonplayer = -1;
    p->one_eighty_count = 0;
    p->cheat_phase = 0;

    p->on_crane = -1;

    if (p->curr_weapon == PISTOL_WEAPON)
        p->kickback_pic = 5;
    else
        p->kickback_pic = 0;

    p->weapon_pos = 6;
    p->walking_snd_toggle = 0;
    p->weapon_ang = 0;

    p->knuckle_incs = 0;
    p->fist_incs = 0;
    p->knee_incs = 0;
    p->jetpack_on = 0;
    setpal(p);

    /* Retail fills the magazines after setting the palette. The update
     * moves the fill and the reload clock reset to resetweapons. */
#ifndef GAME_UPDATE
    for (i = 0; i < MAX_WEAPONS; i++) {
        switch (i) {
        case 1:
            p->loaded[i] = 12;
            break;
        case 2:
            p->loaded[i] = 40;
            break;
        case 3:
        case 4:
            p->loaded[i] = 75;
            break;
        case 5:
            p->loaded[i] = 100;
            break;
        }
        p->reload[i] = 0;
    }
#endif
}

void resetweapons(short snum)
{
    short weapon;
    struct Player *p;

    p = &ps[snum];

    for (weapon = PISTOL_WEAPON; weapon < MAX_WEAPONS; weapon++)
        p->gotweapon[weapon] = 0;
    for (weapon = PISTOL_WEAPON; weapon < MAX_WEAPONS; weapon++)
        p->ammo_amount[weapon] = 0;

    p->weapon_pos = 6;
    p->kickback_pic = 5;
    p->curr_weapon = 1;
#ifdef GAME_UPDATE
    p->gotweapon[4] = 1;
    p->gotweapon[1] = 1;
    p->gotweapon[5] = 1;
    p->gotweapon[7] = 1;
    p->gotweapon[2] = 1;
    p->gotweapon[6] = 1;
    p->gotweapon[8] = 1;
    p->gotweapon[3] = 1;
    p->ammo_amount[4] = 320;
    p->ammo_amount[1] = 200;
    p->ammo_amount[2] = 200;
    p->ammo_amount[5] = 400;
    p->ammo_amount[6] = 400;
    p->ammo_amount[7] = 400;
    p->ammo_amount[8] = 400;
    p->ammo_amount[3] = 400;
#else
    p->gotweapon[3] = 1;
    p->gotweapon[1] = 1;
    p->gotweapon[4] = 1;
    p->gotweapon[5] = 1;
    p->gotweapon[2] = 1;
    p->ammo_amount[3] = 320;
    p->ammo_amount[1] = 200;
    p->ammo_amount[4] = 400;
    p->ammo_amount[5] = 400;
    p->ammo_amount[2] = 400;
#endif
    p->gotweapon[0] = 0;
    /* In the update slot 18 clears the low byte of the palette pointer. */
    p->gotweapon[HANDREMOTE_WEAPON] = 0;
    p->last_weapon = -1;

    p->show_empty_weapon = 0;
    p->last_pissed_time = 0;
    p->holster_weapon = 0;
#ifdef GAME_UPDATE
    for (weapon = 0; weapon < MAX_WEAPONS; weapon++) {
        switch (weapon) {
        case 1:
            p->loaded[weapon] = 12;
            break;
        case 2:
            p->loaded[weapon] = 20;
            break;
        case 3:
            p->loaded[weapon] = 40;
            break;
        case 4:
        case 5:
        case 6:
            p->loaded[weapon] = 75;
            break;
        case 7:
        case 8:
            p->loaded[weapon] = 100;
            break;
        }
        p->reload[weapon] = 0;
    }
#endif
}

void resetinventory(short snum)
{
    struct Player *p = &ps[snum];

    p->inven_icon = 0;
    p->boot_amount = 0;
    p->scuba_on = 0;
    p->scuba_amount = 0;
    p->heat_amount = 0;
    p->heat_on = 0;
    p->jetpack_on = 0;
    p->jetpack_amount = 0;
    p->shield_amount = max_armour_amount;
    p->holoduke_on = -1;
    p->holoduke_amount = 0;
    p->firstaid_amount = 0;
    p->steroids_amount = 0;
    p->inven_icon = 0;
}

void resetprestat(short snum, char g)
{
    struct Player *p;
    short i;

    p = &ps[snum];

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

    screenpeek = myconnectindex;
    numanimwalls = 0;
    numcyclers = 0;
    animatecnt = 0;
    parallaxtype = 0;
    randomseed = 17L;
    pause_on = 0;
    camerasprite = -1;
    eog = 0;
    tempwallptr = 0;
    camsprite = -1;
    earthquaketime = 0;

    numinterpolations = 0;
    startofdynamicinterpolations = 0;

    /* Retaining a remote returns one bomb to inventory. */
    if (((g & MODE_EOL) != MODE_EOL && numplayers < 2) || (coop != 1 && numplayers > 1)) {
        resetweapons(snum);
        resetinventory(snum);
    } else if (p->curr_weapon == HANDREMOTE_WEAPON) {
        p->ammo_amount[HANDBOMB_WEAPON]++;
        p->curr_weapon = HANDBOMB_WEAPON;
    }

    p->timebeforeexit = 0;
    p->customexitsound = 0;
}

void setupbackdrop(short sky)
{
    short i;

    for (i = 0; i < MAXPSKYTILES; i++)
        pskyoff[i] = 0;

    /* A full-height sky carries over even on an unlisted tile. */
    if (parallaxyscale != 65536L)
        parallaxyscale = 32768;

    switch (sky) {
    case 80:
    case 84:
    case 88:
        parallaxyscale = 65536L;
        break;
    }
    pskybits = 3;
}
