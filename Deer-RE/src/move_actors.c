/*
 * Adapted from NBlood/Redneck-Rampage-RE actors4.c, simplified Deer actor update loop.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/actors4.c
 */
#include "MOTION.H"
#include "USERDEFS.H"

#define MAXSECTORS 1024

extern short headspritestat[1025], nextspritestat[4096];
extern short view_player;
extern char actor_tog;
short badguy(struct sprite_record *);
#pragma aux badguy modify exact [eax]
int deletesprite(short);
#pragma aux deletesprite modify exact [eax]
void execute_scripts(short,short,long);
#pragma aux execute_scripts modify exact [eax ebx edx]
short find_player_distance(struct sprite_record *,long *);
#pragma aux find_player_distance modify exact [eax edx]

void move_actors(void)
{
    short i, nexti, sect, p;
    long x;
    struct sprite_record *s;
    /* Opcode 141 sets the local timer. The actor loop checks the viewed player. */
    if (players[view_player].level_exit_ticks > 0) {
        players[view_player].level_exit_ticks--;
        if (players[view_player].level_exit_ticks == 0) {
            players[view_player].game_mode = 8;
            ud.eog = 1;
            ud.level_number++;
            if (ud.level_number > 6)
                ud.level_number = 0;
            ud.m_level_number = ud.level_number;
        }
    }
    i = headspritestat[1];
    while (i >= 0) {
        nexti = nextspritestat[i];
        s = &sprites[i];
        sect = s->sectnum;
        if (s->xrepeat == 0 || sect < 0 || sect >= MAXSECTORS) {
            deletesprite(i);
            goto next_sprite;
        }
        hittype[i].bposx = s->x;
        hittype[i].bposy = s->y;
        hittype[i].bposz = s->z;
        if (ud.multimode < 2 && badguy(s)) {
            if (actor_tog == 1) {
                s->cstat = 32768;
                goto next_sprite;
            }
            if (actor_tog == 2)
                s->cstat = 257;
        }
        p = find_player_distance(s, &x);
        execute_scripts(i, p, x);
next_sprite:
        i = nexti;
    }
}
