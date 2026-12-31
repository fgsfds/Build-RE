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

/* EPB's status 4 handler from ACTORS.C. Both releases save the list
 * successor before any collision, deletion or owner handoff.
 * This is the last part of actors.c. Retail shares the ms return. */
#include "actors.h"

#define PAINT_A 639
#define PAINT_B 638
#define SPLAT_A 635
#define SPLAT_B 637
#define MIRROR 560
#define SPIT 1636
#define WATERBUBBLE 661
#define HIT_SPRITE 0xc000
#define HIT_WALL 0x8000
#define HIT_SECTOR 0x4000
#define CLIPMASK1 0x1000040
#define TEAM_SIZE 8

extern long FindDistance2D(long, long);
extern void checkhitsprite(short, short);
extern char checkhitceiling(short);
extern void checkhitwall(short, short, long, long, long, short);
extern long results[5], tagged_b;
extern int find_sound_owner_a(int), find_sound_owner_b(int);
extern int next_player(void);
extern void switch_to_player(int, short, int);
extern void draw_tag_tile(int, int, int, int, int, int);

#ifdef GAME_UPDATE
#define SLOT_BYTES 44
extern long tagged_a, angle_delta[];
extern void draw_player_overlay(short, int);
extern void tag_line(int, int, int, int, const char *);
extern void tag_number(int, int, int, int);
extern void nextpage(void), KB_FlushKeyboardQueue(void);
extern char KB_Getch(void);
extern void match_message(int);
extern char tagged[], switching[], press_key[];
#else
#define SLOT_BYTES 16
extern void trigger_handler(const char *);
extern char lose[], nice[];
#endif

/* The two lookup functions in sound_owner.c read the owner one dword
 * after the active flag. Retail and the B path can use -1 directly.
 * Include the preceding record in each view to keep that access in range. */
struct TeamSlot {
    long active, owner;
    unsigned char other[SLOT_BYTES - 8];
};
typedef char slot_size[sizeof(struct TeamSlot) == SLOT_BYTES ? 1 : -1];
extern struct TeamSlot slots_a[TEAM_SIZE + 1], slots_b[TEAM_SIZE + 1];
#define SLOT_A(n) (slots_a + 1)[n]
#define SLOT_B(n) (slots_b + 1)[n]

void moveweapons(void)
{
    /* Watcom uses different register and stack orders in these two builds. */
#ifdef GAME_UPDATE
    short i, speed, nexti, hit;
    long dz, oldz, oldy, oldx, delay, replacement;
#else
    short i, hit, speed, nexti;
    long dz, oldx, oldz, oldy, replacement, delay;
#endif
    spritetype *s;

    i = headspritestat[4];
    while (i >= 0) {
        nexti = nextspritestat[i];
        s = &sprite[i];
        if (s->sectnum < 0) {
            deletesprite(i);
            goto next_weapon;
        }
        hittype[i].bposx = s->x;
        hittype[i].bposy = s->y;
        hittype[i].bposz = s->z;
        switch (s->picnum) {
        case PAINT_A:
        case PAINT_B:
            s->zvel += 250;
#ifdef GAME_UPDATE
            s->ang += (unsigned long)angle_delta[i];
#endif
            speed = s->xvel;
            dz = s->zvel;
            oldx = s->x;
            oldy = s->y;
            oldz = s->z;
            getglobalz(i);
            hit = movesprite(i, (speed * sintable[(s->ang + 512) & 2047]) >> 14,
                             (speed * sintable[s->ang & 2047]) >> 14, dz, CLIPMASK1);

            if ((s->picnum == PAINT_B || s->picnum == PAINT_A) && s->yvel >= 0)
                if (FindDistance2D(s->x - (unsigned long)sprite[s->yvel].x,
                                   s->y - (unsigned long)sprite[s->yvel].y) < 256)
                    hit = HIT_SPRITE | s->yvel;
            if (s->sectnum < 0) {
                deletesprite(i);
                goto next_weapon;
            }
            if ((hit & HIT_SPRITE) != HIT_SPRITE) {
                if (s->z < hittype[i].ceilingz ||
                    (s->z > hittype[i].floorz && sector[s->sectnum].lotag != 1) ||
                    (s->z > (long)(hittype[i].floorz + 4096ul) && sector[s->sectnum].lotag == 1))
                    hit = HIT_SECTOR | s->sectnum;
            }

            if (hit) {
                if ((hit & HIT_SPRITE) == HIT_SPRITE) {
                    hit &= 4095;
#ifndef GAME_UPDATE
                    badguy(&sprite[hit]);
#endif
                    checkhitsprite(hit, i);
                    switch (sprite[hit].picnum) {
                    case APLAYER:
#ifdef GAME_UPDATE
                        replacement = next_player();
                        play_sprite_sound(404, hit);
                        if (s->picnum == PAINT_A) {
                            results[2] += 100ul;
                            if (replacement >= 0 && tagged_a < TEAM_SIZE) {
                                draw_player_overlay(myconnectindex, 65536);
                                draw_tag_tile(160, 100, SPLAT_A, 1, 0, 8);
                                tag_line(150, 20, 0, 0, tagged);
                                tag_line(150, 30, 0, 0, switching);
                                tag_number(215, 30, replacement + 1, 1);
                                tag_line(150, 40, 0, 0, press_key);
                                nextpage();
                                KB_FlushKeyboardQueue();
                                delay = 0;
                                do {
                                    delay++;
                                } while (delay < 500);
                                KB_Getch();
                                SLOT_A(replacement).active = 1;
                                SLOT_A(ps[myconnectindex].team_slot).active = 1;
                                tagged_a += 1ul;
                                switch_to_player(replacement, myconnectindex, 1);
                            } else {
                                match_message(498);
                                ps[myconnectindex].gm = 1;
                            }
                        }
                        deletesprite(i);
                        goto next_weapon;
#endif
                    case 0x23c: case 0x33c: case 0x93c: case 0xa3c:
                    case 0xb3c: case 0xc3c: case 0xd3c:
#ifdef GAME_UPDATE
                        play_sprite_sound(404, hit);
                        if (s->picnum == PAINT_A) {
                            if (find_sound_owner_a(hit) >= 0 &&
                                SLOT_A(find_sound_owner_a(hit)).active) {
                                results[2] += 100ul;
                                SLOT_A(find_sound_owner_a(hit)).active = 0;
                                tagged_a += 1ul;
                            }
                            deletesprite(i);
                            goto next_weapon;
                        }
                        break;
#else
                        if (s->picnum == PAINT_A && SLOT_A(find_sound_owner_a(hit)).active) {
                            results[2] += 100ul;
                            SLOT_A(find_sound_owner_a(hit)).active = 0;
                            if (sprite[hit].picnum == APLAYER) {
                                replacement = next_player();
                                if (replacement >= 0) {
                                    draw_tag_tile(150, 100, SPLAT_A, 1, 0, 4);
                                    delay = 0;
                                    do {
                                        delay++;
                                    } while (delay < 100);
                                    switch_to_player(replacement, myconnectindex, 1);
                                } else
                                    trigger_handler(lose);
                            }
                        }
                        deletesprite(i);
                        goto next_weapon;
#endif
                    case 0x23a: case 0x33a: case 0x93a: case 0xa3a:
                    case 0xb3a: case 0xc3a: case 0xd3a:
#ifdef GAME_UPDATE
                        play_sprite_sound(404, hit);
#endif
                        play_sprite_sound(2, hit);
                        if (s->picnum == PAINT_B && SLOT_B(find_sound_owner_b(hit)).active) {
                            results[1] += 100ul;
                            results[0] += 75ul;
                            SLOT_B(find_sound_owner_b(hit)).active = 0;
                            tagged_b += 1ul;
                            if (tagged_b >= TEAM_SIZE) {
#ifdef GAME_UPDATE
                                match_message(499);
                                ps[myconnectindex].gm = 1;
#else
                                trigger_handler(nice);
#endif
                            }
                        }
                        deletesprite(i);
                        goto next_weapon;
                    }
                } else if ((hit & HIT_SPRITE) == HIT_WALL) {
                    hit &= 8191;
                    if (s->picnum != PAINT_B && s->picnum != FREEZEBLAST && s->picnum != SPIT &&
                        (wall[hit].overpicnum == MIRROR || wall[hit].picnum == MIRROR)) {
                        /* The velocity slot now holds the wall angle. */
                        speed = getangle(wall[wall[hit].point2].x - (unsigned long)wall[hit].x,
                                         wall[wall[hit].point2].y - (unsigned long)wall[hit].y);
                        s->ang = (speed * 2 - s->ang) & 2047;
                        s->owner = i;
                        goto next_weapon;
                    }
                    checkhitwall(i, hit, s->x, s->y, s->z, s->picnum);
                } else if ((hit & HIT_SPRITE) == HIT_SECTOR) {
                    setsprite(i, oldx, oldy, oldz);
                    if (s->zvel < 0) {
                        if ((sector[s->sectnum].ceilingstat & 1) &&
                            sector[s->sectnum].ceilingpal == 0) {
                            deletesprite(i);
                            goto next_weapon;
                        }
                        if (checkhitceiling(s->sectnum))
                            s->cstat = 32;
                    }
                }
                play_sprite_sound(400, i);
                if (checkhitceiling(s->sectnum))
                    s->cstat = 32;
                if (s->picnum == PAINT_B)
                    s->picnum = SPLAT_B;
                else
                    s->picnum = SPLAT_A;
                s->xrepeat *= 2;
                s->yrepeat *= 2;
            } else if (s->picnum == PAINT_B && sector[s->sectnum].lotag == 2 &&
                       s->xrepeat >= 10 && (krand() >> 8) >= 115)
                spawn(i, WATERBUBBLE);
            goto next_weapon;

        case SPLAT_A:
        case SPLAT_B:
            if ((krand() & 1) && (krand() & 1) && (krand() & 1) &&
                (krand() & 1) && (krand() & 1) && (krand() & 1) &&
                (krand() & 1) && (krand() & 1) && (krand() & 1)) {
                deletesprite(i);
                goto next_weapon;
            }
        }
next_weapon:
        i = nexti;
    }
}
