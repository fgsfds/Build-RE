//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment
Copyright (C) 2000, 2003 - Matt Saettler (EDuke Enhancements)

This file is part of Enhanced Duke Nukem 3D version 1.5 - Atomic Edition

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

EDuke enhancements integrated: 04/13/2003 - Matt Saettler

Note: EDuke source was in transition.  Changes are in-progress in the
source as it is released.

*/
//-------------------------------------------------------------------------

/* GAMEDEF.C actor steering and script branches, adapted to EPB. */
#include "actors.h"
#include "actabs.h"
#include "actshift.h"

#define TRAND krand()
#define APLAYER 532
#define CLIPMASK1 0x1000040
extern long *g_t, multimode, player_skill;
extern int hitscan(long, long, long, short, long, long, long, short *, short *, short *, long *,
                   long *, long *, unsigned long);
extern int cansee(long, long, long, short, long, long, long, short);

#define face_player 1
#define geth 2
#define getv 4
#define face_player_slow 16
#define spin 32
#define face_player_smart 64
#define fleeenemy 128
#define jumptoplayer 257
#define seekplayer 512
#define furthestdir 1024
#define dodgebullet 4096
#define CLIPMASK0 0x10001
#define MIRROR 560
#define SHARK 1550
#define DRONE 1880
#define COMMANDER 1920
#define ROTATEGUN 2360
#define ORGANTIC 2420
extern short g_i, g_p;
extern long g_x, running_speed, *insptr;
extern spritetype *g_sp;
extern short getincangle(short, short);
extern long hits(short), getflorzofslope(short, long, long), getceilzofslope(short, long, long);
extern short badguy(spritetype *);
extern int movesprite(short, long, long, long, unsigned long);
#ifdef GAME_UPDATE
extern int map_tile_family_a(spritetype *), map_tile_family_b(spritetype *);
extern long sprite_state[];
extern int find_sound_owner_b(int), find_sound_owner_a(int);
#define TRACKED_SPRITE ((spritetype *)sprite_state[g_i])
#define ACTIVE_ACTOR(s) (map_tile_family_a(s) || map_tile_family_b(s))
#else
#define ACTIVE_ACTOR(s) badguy(s)
#endif

/* The dot and cross products wrap at 32 bits. Projectiles on the
 * same side of the actor can still be moving away from it. */
char dodge(spritetype *s)
{
    short i;
    long bx, by, mx, my, bxvect, byvect, mxvect, myvect, d;
    mx = s->x;
    my = s->y;
    mxvect = sintable[(s->ang + 512) & 2047];
    myvect = sintable[s->ang & 2047];
    for (i = headspritestat[4]; i >= 0; i = nextspritestat[i]) {
        if (sprite[i].owner == i || sprite[i].sectnum != s->sectnum)
            continue;
#ifdef GAME_UPDATE
        if (find_sound_owner_b(g_i) && sprite[i].picnum == 639)
            continue;
        if (find_sound_owner_a(g_i) && sprite[i].picnum == 638)
            continue;
#endif
        bx = (unsigned long)sprite[i].x - mx;
        by = (unsigned long)sprite[i].y - my;
        bxvect = sintable[(sprite[i].ang + 512) & 2047];
        byvect = sintable[sprite[i].ang & 2047];
        if ((long)((unsigned long)mxvect * bx + (unsigned long)myvect * by) >= 0 &&
            (long)((unsigned long)bxvect * bx + (unsigned long)byvect * by) < 0) {
            d = (long)((unsigned long)bxvect * by - (unsigned long)byvect * bx);
            if (klabs(d) < 65536 * 64) {
                s->ang -= 512 + (TRAND & 1024);
                return 1;
            }
        }
    }
    return 0;
}

/* The first angle wins ties. The non-player shortcut returns an unmasked half turn. */
short furthestangle(short i, short angs)
{
    short j, hitsect, hitwall, hitspr, furthest_angle, angincs;
    long hx, hy, hz, d, greatestd;
    spritetype *s = &sprite[i];
    greatestd = -(1 << 30);
    angincs = 2048 / angs;
    if (s->picnum != APLAYER && (g_t[0] & 63) > 2)
        return (s->ang + 1024);
    for (j = s->ang; j < (2048 + s->ang); j += angincs) {
        hitscan(s->x, s->y, s->z - (8 << 8), s->sectnum, sintable[(j + 512) & 2047],
                sintable[j & 2047], 0, &hitsect, &hitwall, &hitspr, &hx, &hy, &hz, CLIPMASK1);
        d = klabs((long)((unsigned long)hx - s->x)) +
            (unsigned long)klabs((long)((unsigned long)hy - s->y));
        if (d > greatestd) {
            greatestd = d;
            furthest_angle = j;
        }
    }
    return (furthest_angle & 2047);
}

/* Sample candidate points around the target, then check visibility back to the actor. */
short furthestcanseepoint(short i, spritetype *ts, long *dax, long *day)
{
    short j, hitsect, hitwall, hitspr, angincs;
    long hx, hy, hz, d, da;
    spritetype *s = &sprite[i];
    if ((g_t[0] & 63))
        return -1;
    if (multimode < 2 && player_skill < 3)
        angincs = 2048 / 2;
    else
        angincs = 2048 / (1 + (TRAND & 1));
    for (j = ts->ang; j < (2048 + ts->ang); j += (angincs - (TRAND & 511))) {
        hitscan(ts->x, ts->y, ts->z - (16 << 8), ts->sectnum, sintable[(j + 512) & 2047],
                sintable[j & 2047], 16384 - (TRAND & 32767), &hitsect, &hitwall, &hitspr, &hx, &hy,
                &hz, CLIPMASK1);
        d = klabs((long)((unsigned long)hx - ts->x)) +
            (unsigned long)klabs((long)((unsigned long)hy - ts->y));
        da = klabs((long)((unsigned long)hx - s->x)) +
             (unsigned long)klabs((long)((unsigned long)hy - s->y));
        if (d < da && cansee(hx, hy, hz, hitsect, s->x, s->y, s->z - (16 << 8), s->sectnum)) {
            *dax = hx;
            *day = hy;
            return hitsect;
        }
    }
    return -1;
}

void alterang(short a)
{
    short aang, angdif, goalang, j;
    long ticselapsed, *moveptr;
    moveptr = (long *)g_t[1];
    ticselapsed = (g_t[0]) & 31;
    aang = g_sp->ang;
    g_sp->xvel += (*moveptr - g_sp->xvel) / 5;
    if (g_sp->zvel < 648)
        g_sp->zvel += ((long)((unsigned long)moveptr[1] << 4) - g_sp->zvel) / 5;
#ifndef GAME_UPDATE
    /* Retail alone seeks a player or the player's decoy. */
    if (a & seekplayer) {
        j = ps[g_p].holoduke_on;
        if (j >= 0 && cansee(sprite[j].x, sprite[j].y, sprite[j].z, sprite[j].sectnum, g_sp->x,
                             g_sp->y, g_sp->z, g_sp->sectnum))
            g_sp->owner = j;
        else
            g_sp->owner = ps[g_p].i;
        if (sprite[g_sp->owner].picnum == APLAYER)
            goalang = getangle(hittype[g_i].lastvx - g_sp->x, hittype[g_i].lastvy - g_sp->y);
        else
            goalang = getangle(sprite[g_sp->owner].x - g_sp->x, sprite[g_sp->owner].y - g_sp->y);
        if (g_sp->xvel && g_sp->picnum != DRONE) {
            angdif = getincangle(aang, goalang);
            if (ticselapsed < 2) {
                if (klabs(angdif) < 256) {
                    j = 128 - (TRAND & 256);
                    g_sp->ang += j;
                    if (hits(g_i) < 844)
                        g_sp->ang -= j;
                }
            } else if (ticselapsed > 18 && ticselapsed < 26) {
                if (klabs(angdif >> 2) < 128)
                    g_sp->ang = goalang;
                else
                    g_sp->ang += angdif >> 2;
            }
        } else
            g_sp->ang = goalang;
    }
#endif

    if (ticselapsed < 1) {
        j = 2;
        if (a & furthestdir) {
            goalang = furthestangle(g_i, j);
            g_sp->ang = goalang;
            g_sp->owner = ps[g_p].i;
        }
        if (a & fleeenemy) {
            goalang = furthestangle(g_i, j);
            g_sp->ang = goalang;
        }
    }
}

void move(void)
{
    long l, *moveptr;
    short a, goalang, angdif;
    long daxvel;

    a = g_sp->hitag;
#ifndef GAME_UPDATE
    if (a == -1)
        a = 0;
#endif
    /* This counter wraps before its low bits select movement phases. */
    (*(unsigned long *)g_t)++;
#ifndef GAME_UPDATE
    if (a & face_player) {
        if (ps[g_p].newowner >= 0)
            goalang = getangle(ps[g_p].oposx - g_sp->x, ps[g_p].oposy - g_sp->y);
        else
            goalang = getangle(ps[g_p].posx - g_sp->x, ps[g_p].posy - g_sp->y);
        angdif = getincangle(g_sp->ang, goalang) >> 2;
        if (angdif > -8 && angdif < 0)
            angdif = 0;
        g_sp->ang += angdif;
    }
    if (a & spin)
        g_sp->ang += sintable[(((unsigned long)g_t[0] << 3) & 2047)] >> 6;
    if (a & face_player_slow) {
        if (ps[g_p].newowner >= 0)
            goalang = getangle(ps[g_p].oposx - g_sp->x, ps[g_p].oposy - g_sp->y);
        else
            goalang = getangle(ps[g_p].posx - g_sp->x, ps[g_p].posy - g_sp->y);
        angdif = (unsigned long)ksgn(getincangle(g_sp->ang, goalang)) << 5;
        if (angdif > -32 && angdif < 0) {
            angdif = 0;
            g_sp->ang = goalang;
        }
        g_sp->ang += angdif;
    }
    if ((a & jumptoplayer) == jumptoplayer) {
        if (g_t[0] < 16)
            g_sp->zvel -= (sintable[(512 + ((unsigned long)g_t[0] << 4)) & 2047] >> 5);
    }
    if (a & face_player_smart)
#else
    if (map_tile_family_a(g_sp))
#endif
    {
        long newx, newy;
        newx = ps[g_p].posx + (ps[g_p].posxv / 768);
        newy = ps[g_p].posy + (ps[g_p].posyv / 768);
        goalang = getangle(newx - g_sp->x, newy - g_sp->y);
        angdif = getincangle(g_sp->ang, goalang) >> 2;
        if (angdif > -8 && angdif < 0)
            angdif = 0;
        g_sp->ang += angdif;
    }
#ifdef GAME_UPDATE
    /* Family B still computes a turn increment, then assigns the full angle. */
    if (map_tile_family_b(g_sp) && sprite_state[g_i]) {
        long newx, newy;
        newx = TRACKED_SPRITE->x + (TRACKED_SPRITE->xvel / 768);
        newy = TRACKED_SPRITE->y + (TRACKED_SPRITE->yvel / 768);
        goalang = getangle(newx - g_sp->x, newy - g_sp->y);
        angdif = getincangle(g_sp->ang, goalang) >> 2;
        if (angdif > -8 && angdif < 0)
            angdif = 0;
        g_sp->ang = goalang;
    }
#endif
    if (g_t[1] == 0 || a == 0) {
        if ((ACTIVE_ACTOR(g_sp) && g_sp->extra <= 0) || (hittype[g_i].bposx != g_sp->x) ||
            (hittype[g_i].bposy != g_sp->y)) {
            hittype[g_i].bposx = g_sp->x;
            hittype[g_i].bposy = g_sp->y;
            setsprite(g_i, g_sp->x, g_sp->y, g_sp->z);
        }
        return;
    }
#ifndef GAME_UPDATE
    moveptr = (long *)g_t[1];
    if (a & geth)
        g_sp->xvel += (*moveptr - g_sp->xvel) >> 1;
    if (a & getv)
        g_sp->zvel += ((long)((unsigned long)moveptr[1] << 4) - g_sp->zvel) >> 1;
    if (a & dodgebullet)
        dodge(g_sp);
#endif
    if (g_sp->picnum != APLAYER)
        alterang(a);
    if (g_sp->xvel > -6 && g_sp->xvel < 6)
        g_sp->xvel = 0;
#ifdef GAME_UPDATE
    /* The update clears the actor flag. Preserve the compiled paths below,
     * including the hitag stores in the inactive throttling branches. */
    a = 0;
#else
    a = badguy(g_sp);
#endif
    if (g_sp->xvel || g_sp->zvel) {
        if (a && g_sp->picnum != ROTATEGUN) {
            if ((g_sp->picnum == DRONE || g_sp->picnum == COMMANDER) && g_sp->extra > 0) {
                if (g_sp->picnum == COMMANDER) {
                    hittype[g_i].floorz = l = getflorzofslope(g_sp->sectnum, g_sp->x, g_sp->y);
                    if (g_sp->z > (l - (8 << 8))) {
                        /* The released code retains both comparisons. */
                        if (g_sp->z > (l - (8 << 8)))
                            g_sp->z = l - (8 << 8);
                        g_sp->zvel = 0;
                    }
                    hittype[g_i].ceilingz = l = getceilzofslope(g_sp->sectnum, g_sp->x, g_sp->y);
                    if ((g_sp->z - l) < (80 << 8)) {
                        g_sp->z = l + (80 << 8);
                        g_sp->zvel = 0;
                    }
                } else {
                    if (g_sp->zvel > 0) {
                        hittype[g_i].floorz = l = getflorzofslope(g_sp->sectnum, g_sp->x, g_sp->y);
                        if (g_sp->z > (l - (30 << 8)))
                            g_sp->z = l - (30 << 8);
                    } else {
                        hittype[g_i].ceilingz = l =
                            getceilzofslope(g_sp->sectnum, g_sp->x, g_sp->y);
                        if ((g_sp->z - l) < (50 << 8)) {
                            g_sp->z = l + (50 << 8);
                            g_sp->zvel = 0;
                        }
                    }
                }
            } else if (g_sp->picnum != ORGANTIC) {
                if (g_sp->zvel > 0 && hittype[g_i].floorz < g_sp->z)
                    g_sp->z = hittype[g_i].floorz;
                if (g_sp->zvel < 0) {
                    l = getceilzofslope(g_sp->sectnum, g_sp->x, g_sp->y);
                    if ((g_sp->z - l) < (66 << 8)) {
                        g_sp->z = l + (66 << 8);
                        g_sp->zvel >>= 1;
                    }
                }
            }
        } else if (g_sp->picnum == APLAYER)
            if ((g_sp->z - hittype[g_i].ceilingz) < (32 << 8))
                g_sp->z = hittype[g_i].ceilingz + (32 << 8);
        daxvel = g_sp->xvel;
        angdif = g_sp->ang;
        if (a && g_sp->picnum != ROTATEGUN) {
            if (g_x < 960 && g_sp->xrepeat > 16) {
                daxvel = -(1024 - g_x);
                angdif = getangle(ps[g_p].posx - g_sp->x, ps[g_p].posy - g_sp->y);
                if (g_x < 512) {
                    ps[g_p].posxv = 0;
                    ps[g_p].posyv = 0;
                } else {
                    ps[g_p].posxv = mulscale(ps[g_p].posxv, running_speed - 0x2000, 16);
                    ps[g_p].posyv = mulscale(ps[g_p].posyv, running_speed - 0x2000, 16);
                }
            } else if (g_sp->picnum != DRONE && g_sp->picnum != SHARK &&
                       g_sp->picnum != COMMANDER) {
                if (hittype[g_i].bposz != g_sp->z || (multimode < 2 && player_skill < 2)) {
                    if ((g_t[0] & 1) || ps[g_p].actorsqu == g_i)
                        return;
                    else {
                        daxvel = (unsigned long)daxvel << 1;
#ifdef GAME_UPDATE
                        g_sp->hitag = jumptoplayer;
#endif
                    }
                } else {
                    if ((g_t[0] & 3) || ps[g_p].actorsqu == g_i)
                        return;
                    else {
                        daxvel = (unsigned long)daxvel << 2;
#ifdef GAME_UPDATE
                        g_sp->hitag = jumptoplayer;
#endif
                    }
                }
            }
        }
        hittype[g_i].movflag =
            movesprite(g_i, (daxvel * (sintable[(angdif + 512) & 2047])) >> 14,
                       (daxvel * (sintable[angdif & 2047])) >> 14, g_sp->zvel, CLIPMASK0);
    }
    if (a) {
        if (sector[g_sp->sectnum].ceilingstat & 1)
            g_sp->shade += (sector[g_sp->sectnum].ceilingshade - g_sp->shade) >> 1;
        else
            g_sp->shade += (sector[g_sp->sectnum].floorshade - g_sp->shade) >> 1;
        if (sector[g_sp->sectnum].floorpicnum == MIRROR)
            deletesprite(g_i);
    }
}

char parse(void);

void parseifelse(long condition)
{
    /* A false branch follows the backpatched address. Skip an else header
     * and tail-call parse only when the target really is an else command. */
    if (condition) {
        insptr += 2;
        parse();
    } else {
        insptr = (long *)*(insptr + 1);
        if (*insptr == 10) {
            insptr += 2;
            parse();
        }
    }
}
