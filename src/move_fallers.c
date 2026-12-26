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
#include "SPAWN.H"

#define CLIPMASK0 (((1L)<<16)+1L)
#define FOURSLEIGHT (1<<8)
#define RPG 1774
#define RPG2 1781
#define RADIUSEXPLOSION 1426
#define SEENINE 1324
#define OOZFILTER 1273
#define STEAM 1327
#define CEILINGSTEAM 1332
#define SCRAP6 1595

extern short headspritestat[1025], nextspritestat[4096];
extern long gc;
int deletesprite(short);
#pragma aux deletesprite modify exact [eax]
int ceiling_space(short);
#pragma aux ceiling_space modify exact [eax]
int floor_space(short);
#pragma aux floor_space modify exact [eax]
short ifhitbyweapon(short);
#pragma aux ifhitbyweapon modify exact [eax]
short move_sprite_velocity(short,unsigned long);
#pragma aux move_sprite_velocity modify exact [eax edx]

void move_fallers(void)
{
    short i, nexti, sect, j;
    struct sprite_record *s;
    long x;

    i = headspritestat[12];
    while (i >= 0) {
        nexti = nextspritestat[i];
        s = &sprites[i];

        sect = s->sectnum;

        if (hittype[i].temp_data[0] == 0) {
            s->z -= (16 << 8);
            hittype[i].temp_data[1] = s->ang;
            x = s->extra;
            j = ifhitbyweapon(i);
            if (j >= 0) {
                if (j == RPG || j == RPG2 || j == RADIUSEXPLOSION || j == SEENINE ||
                    j == OOZFILTER) {
                    if (s->extra <= 0) {
                        hittype[i].temp_data[0] = 1;
                        j = headspritestat[12];
                        while (j >= 0) {
                            if (sprites[j].hitag == sprites[i].hitag) {
                                hittype[j].temp_data[0] = 1;
                                sprites[j].cstat &= (65535 - 64);
                                if (sprites[j].picnum == CEILINGSTEAM ||
                                    sprites[j].picnum == STEAM)
                                    sprites[j].cstat |= 32768;
                            }
                            j = nextspritestat[j];
                        }
                    }
                } else {
                    hittype[i].extra = 0;
                    s->extra = x;
                }
            }
            s->ang = hittype[i].temp_data[1];
            s->z += (16 << 8);
        } else if (hittype[i].temp_data[0] == 1) {
            if (s->lotag > 0) {
                s->lotag -= 3;
                s->xvel = ((64 + krand()) & 127);
                s->zvel = -(1024 + (krand() & 1023));
            } else {
                if (s->xvel > 0) {
                    s->xvel -= 2;
                    move_sprite_velocity(i, CLIPMASK0);
                }

                if (floor_space(s->sectnum))
                    x = 0;
                else {
                    if (ceiling_space(s->sectnum))
                        x = gc / 6;
                    else
                        x = gc;
                }

                if (s->z < (sectors[sect].floorz - FOURSLEIGHT)) {
                    s->zvel += x;
                    if (s->zvel > 6144)
                        s->zvel = 6144;
                    s->z += s->zvel;
                }
                if ((sectors[sect].floorz - s->z) < (16 << 8)) {
                    j = 1 + (krand() & 7);
                    for (x = 0; x < j; x++)
                        egs(s->sectnum, s->x + (krand() & 255) - 128,
                            s->y + (krand() & 255) - 128, s->z - (8 << 8) - (krand() & 8191),
                            SCRAP6 + (krand() & 15), -8, 16, 16, krand() & 2047,
                            (krand() & 63) + 64, -512 - (krand() & 2047), i, 5);
                    {
                        deletesprite(i);
                        goto next_sprite;
                    }
                }
            }
        }

next_sprite:
        i = nexti;
    }
}
