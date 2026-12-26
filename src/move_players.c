/*
 * Adapted from NBlood/Redneck-Rampage-RE actors2.c, actor update loops.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/actors2.c
 */
#include "MOTION.H"
#include "USERDEFS.H"

#define MAXSTATUS 1024
#define CLIPMASK0 (((1L)<<16)+1L)
#define    PHEIGHT (40<<8)

extern short headspritestat[1025], nextspritestat[4096];
extern short otherp;
extern long max_player_health;
int deletesprite(short);
#pragma aux deletesprite modify exact [eax]
int setsprite(short,long,long,long);
#pragma aux setsprite modify exact [eax ebx ecx edx]
short getangle(long,long);
#pragma aux getangle modify exact [eax edx]
short get_inc_angle(short,short);
#pragma aux get_inc_angle modify exact [eax edx]
void make_it_fall(short);
#pragma aux make_it_fall modify exact [eax]
int ceiling_space(short);
#pragma aux ceiling_space modify exact [eax]
int floor_space(short);
#pragma aux floor_space modify exact [eax]
void execute_scripts(short,short,long);
#pragma aux execute_scripts modify exact [eax ebx edx]
short find_other_player_distance(short,long *);
#pragma aux find_other_player_distance modify exact [eax edx]
void quickkill(struct player_record *);
#pragma aux quickkill modify exact [eax]
short move_sprite_velocity(short,unsigned long);
#pragma aux move_sprite_velocity modify exact [eax edx]

void move_players(void)
{
    short i, nexti;
    long otherx;
    struct sprite_record *s;
    struct player_record *p;

    i = headspritestat[10];
    while (i >= 0) {
        nexti = nextspritestat[i];

        s = &sprites[i];
        p = &players[s->yvel];
        if (s->owner >= 0) {
            if (p->newowner >= 0) /* Viewing through a camera. */
            {
                s->x = p->oposx;
                s->y = p->oposy;
                hittype[i].bposz = s->z = p->oposz + PHEIGHT;
                s->ang = p->oang;
                setsprite(i, s->x, s->y, s->z);
            } else {
                if (ud.multimode > 1)
                    otherp = find_other_player_distance(s->yvel, &otherx);
                else {
                    otherp = s->yvel;
                    otherx = 0;
                }

                execute_scripts(i, s->yvel, otherx);

                if (ud.multimode > 1)
                    if (sprites[players[otherp].i].extra > 0) {
                        if (s->yrepeat > 32 && sprites[players[otherp].i].yrepeat < 32) {
                            if (otherx < 1400 && p->knee_incs == 0) {
                                p->knee_incs = 1;
                                p->weapon_pos = -1;
                                p->actorsqu = players[otherp].i;
                            }
                        }
                    }
                if (ud.god) {
                    s->extra = max_player_health;
                    s->cstat = 257;
                }

                if (s->extra > 0) {
                    hittype[i].owner = i;

                    if (ud.god == 0)
                        if (ceiling_space(s->sectnum) || floor_space(s->sectnum))
                            quickkill(p);
                } else {

                    p->posx = s->x;
                    p->posy = s->y;
                    p->posz = s->z - (20 << 8);

                    p->newowner = -1;

                    if (p->wackedbyactor >= 0 &&
                        sprites[p->wackedbyactor].statnum < MAXSTATUS) {
                        p->ang +=
                            get_inc_angle(p->ang,
                                        getangle(sprites[p->wackedbyactor].x - p->posx,
                                                 sprites[p->wackedbyactor].y - p->posy)) >>
                            1;
                        p->ang &= 2047;
                    }
                }
                s->ang = p->ang;
            }
        } else {
            if (p->holoduke_on == -1) {
                deletesprite(i);
                goto next_sprite;
            }

            hittype[i].bposx = s->x;
            hittype[i].bposy = s->y;
            hittype[i].bposz = s->z;

            s->cstat = 0;

            if (s->xrepeat < 42) {
                s->xrepeat += 4;
                s->cstat |= 2;
            } else
                s->xrepeat = 42;
            if (s->yrepeat < 36)
                s->yrepeat += 4;
            else {
                s->yrepeat = 36;
                if (sectors[s->sectnum].lotag != 2)
                    make_it_fall(i);
                if (s->zvel == 0 && sectors[s->sectnum].lotag == 1)
                    s->z += (32 << 8);
            }

            if (s->extra < 8) {
                s->xvel = 128;
                s->ang = p->ang;
                s->extra++;
                move_sprite_velocity(i, CLIPMASK0);
            } else {
                s->ang = 2047 - p->ang;
                setsprite(i, s->x, s->y, s->z);
            }
        }

        if (sectors[s->sectnum].ceilingstat & 1)
            s->shade += (sectors[s->sectnum].ceilingshade - s->shade) >> 1;
        else
            s->shade += (sectors[s->sectnum].floorshade - s->shade) >> 1;

next_sprite:
        i = nexti;
    }
}
