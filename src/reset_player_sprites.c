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

#include "MOTION.H"

struct statusbar {
    short frag[16], got_access, last_extra, shield_amount, curr_weapon;
    short ammo_amount[17], holoduke_on;
    char gotweapon[17], inven_icon, jetpack_on, heat_on;
    short firstaid_amount, steroids_amount, holoduke_amount, jetpack_amount, heat_amount,
        scuba_amount, boot_amount;
    short last_weapon, weapon_pos, kickback_pic;
};

struct player_origin {
    int ox, oy, oz;
    short oa, os;
};

struct settings {
    char prefix[267];
    short last_level;
    char gap[74];
    int coop;
    char gap2[1116];
    int recstat;
    char gap3[52];
    int multimode;
};
extern struct settings settings;
extern struct player_origin origins[16];
extern short headspritestat[1025], nextspritestat[4096], which_palookup;
extern unsigned char numplayersprites, user_palette[16];
extern int max_player_health;
extern const char source_name[], too_many_sprites[];
int insert_game_sprite(short, int, int, int, short, short, short, short, short, short, short,
                       short, short);
#pragma aux insert_game_sprite modify exact [eax ebx ecx edx]
void reset_player_stats(short);
#pragma aux reset_player_stats modify exact [eax]
void *debug_copy(void *, const void *, unsigned, const char *, int, int);
#pragma aux debug_copy modify exact [eax ebx ecx edx]
void game_exit(const char *);
#pragma aux game_exit modify exact [eax]
void update_sector(int, int, short *);
#pragma aux update_sector modify exact [eax ebx edx]
void delete_sprite(short);
#pragma aux delete_sprite modify exact [eax]

void reset_player_sprites(char g)
{
    short i, j, nexti;
    struct sprite_record *s;
    char aimmode[16];
    struct statusbar tsbar[16];
    insert_game_sprite(players[0].cursectnum, players[0].posx, players[0].posy, players[0].posz,
                       3845, 0, 0, 0, players[0].ang, 0, 0, 0, 10);
    if (settings.recstat != 2)
        for (i = 0; i < 16; i++) {
            aimmode[i] = players[i].aim_mode;
            if (settings.multimode > 1 && settings.coop == 1 && settings.last_level >= 0) {
                for (j = 0; j < 17; j++) {
                    tsbar[i].ammo_amount[j] = players[i].ammo_amount[j];
                    tsbar[i].gotweapon[j] = players[i].gotweapon[j];
                }
                tsbar[i].shield_amount = players[i].shield_amount;
                tsbar[i].curr_weapon = players[i].curr_weapon;
                tsbar[i].inven_icon = players[i].inven_icon;
                tsbar[i].firstaid_amount = players[i].firstaid_amount;
                tsbar[i].steroids_amount = players[i].steroids_amount;
                tsbar[i].holoduke_amount = players[i].holoduke_amount;
                tsbar[i].jetpack_amount = players[i].jetpack_amount;
                tsbar[i].heat_amount = players[i].heat_amount;
                tsbar[i].scuba_amount = players[i].scuba_amount;
                tsbar[i].boot_amount = players[i].boot_amount;
            }
        }
    reset_player_stats(0);
    for (i = 1; i < 16; i++)
        debug_copy(&players[i], &players[0], sizeof(players[0]), source_name, 0x335, 4);
    if (settings.recstat != 2)
        for (i = 0; i < 16; i++) {
            players[i].aim_mode = aimmode[i];
            if (settings.multimode > 1 && settings.coop == 1 && settings.last_level >= 0) {
                for (j = 0; j < 17; j++) {
                    players[i].ammo_amount[j] = tsbar[i].ammo_amount[j];
                    players[i].gotweapon[j] = tsbar[i].gotweapon[j];
                }
                players[i].shield_amount = tsbar[i].shield_amount;
                players[i].curr_weapon = tsbar[i].curr_weapon;
                players[i].inven_icon = tsbar[i].inven_icon;
                players[i].firstaid_amount = tsbar[i].firstaid_amount;
                players[i].steroids_amount = tsbar[i].steroids_amount;
                players[i].holoduke_amount = tsbar[i].holoduke_amount;
                players[i].jetpack_amount = tsbar[i].jetpack_amount;
                players[i].heat_amount = tsbar[i].heat_amount;
                players[i].scuba_amount = tsbar[i].scuba_amount;
                players[i].boot_amount = tsbar[i].boot_amount;
            }
        }
    numplayersprites = 0;
    which_palookup = 9;
    j = connecthead;
    i = headspritestat[10];
    while (i >= 0) {
        nexti = nextspritestat[i];
        s = &sprites[i];
        if (numplayersprites == 16)
            game_exit(too_many_sprites);
        origins[numplayersprites].ox = s->x;
        origins[numplayersprites].oy = s->y;
        origins[numplayersprites].oz = s->z;
        origins[numplayersprites].oa = s->ang;
        origins[numplayersprites].os = s->sectnum;
        numplayersprites++;
        if (j >= 0) {
            s->owner = i;
            s->shade = 0;
            s->xrepeat = 24;
            s->yrepeat = 17;
            s->cstat = 257;
            s->xoffset = 0;
            s->clipdist = 64;
            if ((g & 8) != 8 || players[j].last_extra == 0) {
                players[j].last_extra = max_player_health;
                s->extra = max_player_health;
            } else
                s->extra = players[j].last_extra;
            s->yvel = j;
            if (settings.last_level == -1) {
                if (s->pal == 0) {
                    s->pal = players[j].palookup = which_palookup;
                    user_palette[j] = which_palookup;
                    which_palookup++;
                    if (which_palookup == 17)
                        which_palookup = 9;
                } else
                    user_palette[j] = players[j].palookup = s->pal;
            } else
                s->pal = players[j].palookup = user_palette[j];
            players[j].i = i;
            players[j].frag_ps = j;
            hittype[i].owner = i;
            hittype[i].bposx = players[j].bobposx = players[j].oposx = players[j].posx = s->x;
            hittype[i].bposy = players[j].bobposy = players[j].oposy = players[j].posy = s->y;
            hittype[i].bposz = players[j].oposz = players[j].posz = s->z;
            players[j].oang = players[j].ang = s->ang;
            update_sector(s->x, s->y, &players[j].cursectnum);
            j = connectpoint2[j];
        } else
            delete_sprite(i);
        i = nexti;
    }
}
